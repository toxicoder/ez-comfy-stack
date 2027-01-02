#!/usr/bin/env bash
#
# ## manage
#
# Operator CLI for the ez-comfy-stack unified Visual Generative AI demo
# (ComfyUI US-safe local studio on a single NVIDIA DGX Spark).
#
# Purpose:
#   Single entrypoint for day-to-day stack lifecycle: preflight (doctor), status,
#   start/stop/restart, logs, model downloads (bandwidth-limited by default), and
#   cleanup of the Comfy state volume. Keeps heavy GPU work explicit and safe for
#   remote-SSH operation.
#
# Usage:
#   bazelisk run //:manage -- help|doctor|status|logs|cleanup
#   ./scripts/manage.sh setup
#   ./scripts/manage.sh start
#   ./scripts/manage.sh stop
#   ./scripts/manage.sh restart
#   ./scripts/manage.sh download-models [--limit auto|N|off] [--drop-incomplete]|download-podcast [--tier analog|acestep|chatterbox|qwen3tts|all] [--limit auto|N|off]|download-dub [--tier asr|clone|all] [--limit auto|N|off]|download-music [--tier turbo|xl|all] [--limit auto|N|off]|download-llm [--tier enhance|qwen36-35b-a3b|all] [--limit auto|N|off]
#   bazelisk run //:manage -- reset-hf-partials [--yes] [--force]
#   ./scripts/manage.sh download-limit status|run|clear|wrap ...
#
# Safety:
#   - Manual start only (compose restart: "no")
#   - Heavy confirmation for start/restart
#   - Host free-memory/disk headroom checks before start
#   - Model downloads default to bandwidth-limited (download-limit auto @ 85%)
#   - Always stop before node reboot
#   - setup may use sudo only to create/chown MODELS_DIR#
# Environment:
#   See .env.example - MODELS_DIR, HF_TOKEN, MEM_LIMIT, DOWNLOAD_LIMIT,
#   LAB_NON_INTERACTIVE, LAB_CONFIRM_TOKEN, MIN_HOST_FREE_GIB, etc.
#   BUILD_WORKSPACE_DIRECTORY - set by `bazel run`; names the git checkout used
#   as REPO_ROOT so compose bind mounts never come from bazel-out.
#
# Exit codes:
#   0 - success or interactive user abort on confirm
#   1 - hard failure (preflight, docker, missing confirm token, unknown command)
#
# @command manage

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"

# shellcheck source=lib/paths.sh disable=SC1091
source "${SCRIPT_DIR}/lib/paths.sh"
# shellcheck source=lib/check_tool.sh disable=SC1091
source "${SCRIPT_DIR}/lib/check_tool.sh"
# SCRIPT_DIR is the tree the launcher exec'd (the bazel runfiles tree under
# `bazel run`); REPO_ROOT is the operator's git checkout, which owns .env,
# docker/, and scripts/utilities/. Deriving REPO_ROOT from SCRIPT_DIR would
# hand docker bind mounts out of bazel-out.
REPO_ROOT="$(bazel_checkout_root)"
export REPO_ROOT

# shellcheck source=lib/common.sh disable=SC1091
source "${SCRIPT_DIR}/lib/common.sh"
# shellcheck source=lib/safety.sh disable=SC1091
source "${SCRIPT_DIR}/lib/safety.sh"
# shellcheck source=lib/compose.sh disable=SC1091
source "${SCRIPT_DIR}/lib/compose.sh"

load_dotenv "${REPO_ROOT}"
MODELS_DIR=${MODELS_DIR:-/mnt/models}
export MODELS_DIR
COMFY_OUTPUT_DIR=${COMFY_OUTPUT_DIR:-/mnt/comfy-output}
export COMFY_OUTPUT_DIR
DOWNLOAD_LIMIT=${DOWNLOAD_LIMIT:-auto}
# Chatterbox V3 pin + clone extras (setuptools<82 for PerTh / pkg_resources).
# shellcheck source=../../docker/install-comfy/chatterbox-tts.sh disable=SC1091
source "${REPO_ROOT}/docker/install-comfy/chatterbox-tts.sh"
# Optional qwen-tts extras + --no-deps (never unconstrained; transformers pin).
# shellcheck source=../../docker/install-comfy/qwen-tts.sh disable=SC1091
source "${REPO_ROOT}/docker/install-comfy/qwen-tts.sh"

#######################################
# Relink the prompt-enhance GGUF into MODELS_DIR/comfy/llm/ if the snapshot
# is already on disk. Warns with download-models when the file is absent.
# Does not download. Does not fail the caller.
# Globals:
#   MODELS_DIR, REPO_ROOT
# Arguments:
#   None
# Outputs:
#   log/warn
# Returns:
#   0
#######################################
ensure_prompt_enhance_gguf() {
  local dest
  dest="${MODELS_DIR}/comfy/llm/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
  bash "${REPO_ROOT}/scripts/utilities/download-llm.sh" link || true
  if [[ -e ${dest} ]]; then
    log "Prompt Enhance GGUF ready: ${dest}"
    return 0
  fi
  warn "Prompt Enhance GGUF missing at ${dest} - Enhance will pass through until:"
  warn "  ./scripts/manage.sh download-models"
  return 0
}

#######################################
# Pip-install dub wheels into the running Comfy venv. ASR first, then the
# llama-cpp-python CPU wheel, then clone from the Chatterbox V3 GitHub zip
# with --no-deps so it cannot pin torch==2.6.0. No-op when stopped.
# Globals:
#   None (uses compose_is_running / compose_run)
# Arguments:
#   None
# Outputs:
#   log/warn
# Returns:
#   0
#######################################
install_dub_runtime_wheels() {
  local py zip pin
  local -a extras=()
  py="$(comfy_volume_python)"
  zip="$(chatterbox_tts_zip_url)"
  if ! compose_is_running; then
    log "dub wheels: stack stopped - start, then re-run download-dub, or rebuild the image"
    return 0
  fi
  log "dub wheels: pip install faster-whisper, llama-cpp-python CPU wheel, then chatterbox V3 zip --no-deps"
  if compose_run exec -T comfyui "${py}" -m pip install \
    --upgrade-strategy only-if-needed faster-whisper; then
    log "dub wheels: faster-whisper installed"
  else
    warn "dub wheels: faster-whisper pip failed - Queue writes empty mix until WhisperModel imports"
  fi
  install_llama_cpp_runtime_wheel "${py}"
  pin="$(chatterbox_setuptools_pin)"
  while IFS= read -r tok; do
    extras+=("${tok}")
  done < <(chatterbox_clone_extra_packages)
  compose_run exec -T comfyui "${py}" -m pip install "${pin}" ||
    warn "dub wheels: setuptools pin pip failed - PerTh watermarker may be missing"
  compose_run exec -T comfyui "${py}" -m pip install \
    --upgrade-strategy only-if-needed "${extras[@]}" ||
    warn "dub wheels: chatterbox extras pip failed"
  if compose_run exec -T comfyui "${py}" -m pip install \
    --upgrade --force-reinstall --no-deps "${zip}"; then
    log "dub wheels: chatterbox-tts V3 installed --no-deps (did not pin torch)"
  else
    warn "dub wheels: chatterbox-tts --no-deps failed - clone will fail-soft"
  fi
  check_dub_runtime_wheels
  return 0
}

#######################################
# Pip-install qwen-tts extras then the wheel --no-deps into a running venv.
# Fail-soft. Never installs unconstrained qwen-tts (transformers==4.57.3).
# No-op when compose is stopped. Opt-in from download-podcast --tier qwen3tts.
# Globals:
#   None (uses compose_is_running / compose_run)
# Arguments:
#   None
# Outputs:
#   log/warn
# Returns:
#   0
#######################################
install_qwen3tts_runtime_wheel() {
  local py wheel
  local -a extras=()
  py="$(comfy_volume_python)"
  wheel="$(qwen_tts_wheel)"
  if ! compose_is_running; then
    log "qwen3tts wheel: stack stopped - start, then re-run download-podcast --tier qwen3tts"
    return 0
  fi
  while IFS= read -r tok; do
    extras+=("${tok}")
  done < <(qwen_tts_extra_packages)
  log "qwen3tts wheel: extras then ${wheel} --no-deps (skip transformers pin)"
  if [[ ${#extras[@]} -gt 0 ]]; then
    compose_run exec -T comfyui "${py}" -m pip install \
      --upgrade-strategy only-if-needed "${extras[@]}" ||
      warn "qwen3tts extras pip failed - wheel may still miss"
  fi
  if compose_run exec -T comfyui "${py}" -m pip install --no-deps "${wheel}"; then
    log "qwen3tts wheel: ${wheel} installed --no-deps (did not pin transformers)"
  else
    warn "qwen3tts --no-deps failed - Queue writes empty mix until the extra imports"
  fi
  return 0
}

#######################################
# Interpreter Comfy execs after entrypoint activates the volume venv.
# Globals:
#   None
# Arguments:
#   None
# Outputs:
#   Absolute container python path on stdout
# Returns:
#   0
#######################################
comfy_volume_python() {
  printf '%s\n' "/comfy-state/ComfyUI/.venv/bin/python"
}

#######################################
# pip-install llama-cpp-python CPU wheel into the running Comfy venv.
# CPU extra-index as --index-url, then the arch GitHub wheel URL.
# Globals:
#   REPO_ROOT
# Arguments:
#   $1  container python path
# Outputs:
#   log/warn
# Returns:
#   0 always (soft-fail)
#######################################
install_llama_cpp_runtime_wheel() {
  local py="${1:?}"
  local -a args=()
  # shellcheck source=../../docker/install-comfy/llama-cpp-cpu.sh disable=SC1091
  source "${REPO_ROOT}/docker/install-comfy/llama-cpp-cpu.sh"
  if compose_run exec -T comfyui "${py}" -c 'from llama_cpp import Llama'; then
    log "dub wheels: llama-cpp-python Llama already importable"
    return 0
  fi
  while IFS= read -r tok; do
    args+=("${tok}")
  done < <(llama_cpp_cpu_pip_index_args)
  log "dub wheels: pip install llama-cpp-python CPU wheel"
  if compose_run exec -T comfyui "${py}" -m pip install "${args[@]}"; then
    if compose_run exec -T comfyui "${py}" -c 'from llama_cpp import Llama'; then
      log "dub wheels: llama-cpp-python CPU wheel installed"
      return 0
    fi
  fi
  args=()
  while IFS= read -r tok; do
    args+=("${tok}")
  done < <(llama_cpp_direct_wheel_pip_args)
  if [[ ${#args[@]} -gt 0 ]] &&
    compose_run exec -T comfyui "${py}" -m pip install "${args[@]}"; then
    if compose_run exec -T comfyui "${py}" -c 'from llama_cpp import Llama'; then
      log "dub wheels: llama-cpp-python CPU wheel installed from GitHub release"
      return 0
    fi
  fi
  warn "dub wheels: llama-cpp-python CPU wheel pip failed - Queue will retry; status names the pip command"
  return 0
}

#######################################
# Soft-check that dub ASR/clone/llama.cpp wheels import in the volume venv.
# ASR, llama.cpp, and clone are checked separately so one miss does not hide
# the others.
# Globals:
#   None
# Arguments:
#   None
# Outputs:
#   log/warn
# Returns:
#   0
#######################################
check_dub_runtime_wheels() {
  local py t3_check perth_check
  if ! compose_is_running; then
    log "dub wheel import: skipped (stack stopped)"
    return 0
  fi
  py="$(comfy_volume_python)"
  if ! compose_run exec -T comfyui test -x "${py}"; then
    py="/opt/comfy-prebuilt/.venv/bin/python"
  fi
  log "dub wheel import: python=${py}"
  if compose_run exec -T comfyui "${py}" -c \
    'from faster_whisper import WhisperModel'; then
    log "dub wheels: faster-whisper WhisperModel import ok"
  else
    warn "dub ASR wheel missing - download-dub --tier asr (stack up) or restart"
  fi
  if compose_run exec -T comfyui "${py}" -c 'from llama_cpp import Llama'; then
    log "dub wheels: llama-cpp-python Llama import ok"
  else
    warn "dub llama.cpp wheel missing - download-dub (stack up) or Queue self-heals"
  fi
  t3_check="from inspect import signature; "
  t3_check+="from chatterbox.mtl_tts import ChatterboxMultilingualTTS; "
  t3_check+="assert 't3_model' in signature("
  t3_check+="ChatterboxMultilingualTTS.from_local).parameters"
  if compose_run exec -T comfyui "${py}" -c "${t3_check}"; then
    log "dub wheels: chatterbox.mtl_tts t3_model=v3 import ok"
  else
    warn "dub clone wheel missing t3_model=v3 - V3 zip --no-deps (do not pin torch)"
  fi
  perth_check="import perth; assert callable(perth.PerthImplicitWatermarker)"
  if compose_run exec -T comfyui "${py}" -c "${perth_check}"; then
    log "dub wheels: resemble-perth PerthImplicitWatermarker import ok"
  else
    warn "dub PerTh watermarker missing - pip install 'setuptools<82' (do not disable PerTh)"
  fi
  return 0
}

# @command help
#######################################
# Print the human-facing command list and environment pointer to stdout.
# Globals:
#   See file header / caller environment.
# Arguments:
#   None
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   Always 0.
#######################################
cmd_help() {
  cat <<'EOF'
ez-comfy-stack manage - unified Visual Generative AI (local US-safe studio via ComfyUI)

Commands:
  help              Show this help
  setup [--install-docker] [--yes]
                    Host bootstrap: .env, MODELS_DIR + COMFY_OUTPUT_DIR (sudo), Docker CE install, hf CLI, doctor
  setup-client [--host H] [--user U] [--port N]
                    Laptop: git/ssh/python3, SSH key, Host ez-spark LocalForward. Does not start Comfy
  onboard [--download]
                    Spark: setup. Laptop: setup-client then remote clone/setup/doctor. Never auto-start
  spark-ui          ssh -N -L to Host ez-spark; open http://127.0.0.1:COMFY_PORT after start (type yes)
  doctor            Preflight: docker, GPU, free RAM/disk, attention, models, output dir, license policy
  status [--json]   Stack status (attention + host_free_gib when --json)
  start             Start studio stack detached (requires yes; not tied to this shell)
  stop              Stop stack (keep models, outputs, and comfy volume)
  restart           stop + start
  update-stack [--dry-run] [--branch B] [--yes] [flags]
                    Redeploy from the checked-out branch: ff-only pull, branch-matched
                    image lane, then restart/recreate via start. Refuses dirty tree,
                    detached HEAD, and an image lane that does not match the branch.
                    --yes is the only way past the start confirm when there is no TTY.
  logs              Follow compose logs
  download-models [--limit auto|N|off] [--drop-incomplete]
                    Download Apache still + Wan 2.2 5B + LTX distilled (bandwidth limited)
                    --limit N is a fixed Mbps cap (overrides DOWNLOAD_LIMIT for this run)
                    --drop-incomplete  delete *.incomplete then download (stuck resume)
                    Refuses MiniMax H3 (US Excluded Territory)
                    Does not pull podcast, dub, or music weights (use download-podcast / download-dub / download-music)
  download-podcast [--tier analog|acestep|chatterbox|qwen3tts|all] [--limit auto|N|off]
                    Opt-in Kokoro / ACE-Step / optional TTS (bandwidth limited)
                    analog = Kokoro-82M ONNX only. Missing pack is not a doctor failure.
  download-dub [--tier asr|clone|all] [--limit auto|N|off]
                    Opt-in Silero VAD + faster-whisper + Chatterbox Multilingual V3
                    When the stack is up, pip-installs faster-whisper, the
                    llama-cpp-python CPU wheel, then Chatterbox V3 --no-deps.
                    Missing pack is not a doctor failure.
  download-music [--tier turbo|xl|all] [--limit auto|N|off]
                    Opt-in ACE-Step 1.5 music AIO (bandwidth limited)
                    turbo = ace_step_1.5_turbo_aio.safetensors (~10 GB). Shares dest with download-podcast --tier acestep.
                    Missing pack is not a doctor failure. Not part of download-models.
  download-llm [--tier enhance|qwen36-35b-a3b|all] [--limit auto|N|off]
                    enhance (default) = Qwen3-4B GGUF (already in download-models).
                    qwen36-35b-a3b = opt-in ~23 GB UD-Q4_K_XL for occupancy llm-desk.
                    Missing 35B pack is not a doctor failure. Not part of download-models.
  download-limit    Proxy to utilities/download-limit.sh
  clear-hf-locks    Remove stale Hugging Face .lock files under MODELS_DIR
  reset-hf-partials [--yes] [--force]
                    Delete *.incomplete under MODELS_DIR (finished weights kept)
  cleanup           Remove comfy-state volume only (type DELETE; keeps COMFY_OUTPUT_DIR)
  print-shot <film> <id> [--quality RUNG]
                    Queue one compiled shot (01-18) into films/<slug>/shots/
                    (the rung resolves --quality, then EZ_QUALITY, then the graph)
  film-resume <film> [--quality RUNG]
                    Reprint failed/crashed shots only (skip ok with 5.00 +/- 0.05s)
  film-export-otio <film>
                    Write films/<slug>/publish/<slug>.otio from jobstore
  film-proxies <film>
                    960x528 h264 NVENC proxies (refuse if compose is up; never rewrite masters)
  take-promote <film> <id> <take>
                    Copy takes/<id>/tNNN.mp4 to shots/<id>.mp4 and mark ok
  promote-workflow --from PATH --lane LANE --id STEM [--subdir REL]
                    Copy a live _user graph into workflows/_lab/<lane>/ (does not commit)
  album-render --album ARTIST/SLUG [--art skip|upload|generate] [--quality RUNG]
                    Queue one shipped album then zip (compose must already be up)
  download-restore [--tier seedvr2-3b]
                    Opt-in SeedVR2-3B Apache restore pack (post-concat; not download-models)
  download-pack list|status|run|cleanup --pack ID [--accept-license ID] [--json]
                    Opt-in locked model pack from config/model-packs.json. Dependencies
                    first. capped needs --accept-license; deferred is refused. No --all.
  download-3d [--tier trellis2|da3-base|birefnet|all]
                    Opt-in Comfy-Org TRELLIS.2 INT8 (MIT, no nvdiffrast) + DA3-BASE (Apache)
                    + BiRefNet matte (MIT, the EZCutout input-prep weights)
  nvidia-lab VERB [args]
                    Opt-in NVIDIA lab tier (off by default, downloads nothing):
                    list | status | plan ID | install ID | uninstall ID |
                    run ID --input PATH [--params JSON] | check.
                    Refuses any row that is not opt-in, and refuses install/run
                    while a heavy occupancy mode holds the GPU.
  occupancy status|enter MODE [--yes] [--json]
                    Occupancy desk: park Comfy (POST /free) for blender-desk or
                    llm-desk, or enter klein|trellis|wan|ltx|idle. Does not start Compose.
                    Graph occupancy label llm is not a CLI mode.
  llm-sidecar       Host llama-server for occupancy llm-desk (127.0.0.1). Never in Dockerfile.
  blender-mcp       In-tree Blender MCP (typed tools; bpy needs blender-desk)
  research-mcp      In-tree research MCP (chat, web search, lab-app list; CPU GGUF)
  studio-mcp        In-tree studio MCP (clone _lab graphs into _user/; no Queue)
  edit-mcp          In-tree editing MCP (typed timeline tools; drives /ez_edit routes)
  agent-model       Host Qwen3.8-Flash-Next agent sidecar (127.0.0.1:30001; opt-in)
  blender-llm       Optional host Qwen3-4B CPU client; Path D if llama.cpp missing
  blender           Host Blender sidecar (Workbench in blender-desk; dies if Comfy is heavy)
  blender-install   Host apt install of Ubuntu blender (never in Dockerfile)
  export-guides     Dump a 1280x704 (or 768x1280) / 120f guide pack (dies if Comfy is heavy)
                    --print ltx-iclora-depth|ltx-iclora-canny|wan-flf. Dumps clay+depth+canny.
  blender-stills    Dump a single-frame clay/depth/canny still (dies if Comfy is heavy)
                    --size 1280x704|768x1280|1024x1280|1024x1024|1280x720
                    --install-inputs copies first.png into COMFY_OUTPUT_DIR/input
                    (no Blender; compose may stay up)
  house-views       Dump 1024x1280 Instagram 4:5 clay stills + GLB (dies if Comfy is heavy)
                    --install-inputs copies an existing dump into COMFY_OUTPUT_DIR/input
                    (no Blender; compose may stay up)
                    --seed-inputs copies a pack or renders layout into input/ (no Blender;
                    compose may stay up). start also seeds missing plates.
  asset-ls [--json] [--output-dir DIR]
                    Read-only Asset Bible catalog (COMFY_OUTPUT_DIR/assets)
                    Coming later: asset-new / asset-iterate / asset-promote
  shot-sheet status|run --film SLUG
                    Write films/<slug>/shots.yaml (shot-card defaults). No Docker.
  overlay-qc --film SLUG --shot ID --look PATH
                    50% clay/look overlay (host ffmpeg; compose may stay up)
  film-animatic --film SLUG
                    Cheap 90s animatic from clay.mp4 or stills (host ffmpeg)
  stem-mix --film SLUG --shot ID --bg PATH
                    Picture-lock stem mix; duck -15 dB; YouTube loudnorm
  audio-still-video --audio FILE --image FILE
                    Mux a still + audio master to YouTube MP4 (host ffmpeg)
  export-song AUDIO OUT_DIR
                    DAW hand-off bundle: MIDI + MusicXML + timeline JSON +
                    per-lane MIDI/WAV stems + project.md (host ffmpeg, CPU only)
                    [--title NAME] [--beats-per-bar N] [--no-stems] [--no-quantize]
  icon-pack --out DIR
                    Sellable Android adaptive icon pack from the catalog
                    [--catalog FILE] [--icon SLUG] [--category NAME]
                    [--validate-only] [--dry-run]
                    [--scaffold SLUG --name LABEL --package PKG --glyph ID]
                    (adds one new app)
  watch-face --out DIR
                    Submittable Wear OS watch face project + compliance gate
                    [--face SLUG] [--style NAME] [--wff-version N]
                    [--validate-only] [--dry-run]
  tones-pack [--out DIR]
                    Android ringtone / notification / alarm pack (WAV+M4A+OGG)
                    [--kind K] [--tone SLUG] [--catalog FILE] [--template FILE]
                    [--sample-rate 44100|48000] [--dry-run]
  film-accept <film>
                    Fail-closed gate before concat (5.00s, 1280x704, LTX audio)
  download-longcat run [--tier video|avatar|all]
                    Opt-in LongCat-Video MIT (no NCCL; context-parallel flag only)
  download-dreamx [--tier creator]
                    Opt-in DreamX-Creator 1.0 Apache joint AV (not DreamX-World)
  spark-timing show|record --klein N --wan N --ltx N
                    Kitchen wall-clock table (writes COMFY_OUTPUT_DIR/spark-timing.json)
  models-status     Disk bible: keep-set, refuse list, research lane + its license (does not delete)
  reap-models       Plan/apply model cache cleanup (default --plan; never cleanup)
  disk-wizard       Guided host reclaim (default --plan; never cleanup / never docker prune -a --volumes)
  report-bug        Print, save, and link a bug report for a CLI or bazelisk failure
                    --surface S --command CMD --exit N [--log FILE] [--title T]

Environment: see .env.example (MODELS_DIR, COMFY_OUTPUT_DIR, HF_TOKEN, MEM_LIMIT, DOWNLOAD_LIMIT)
EOF
}

# @command setup
#######################################
# Bootstrap host prerequisites for doctor/download/start.
# Creates .env from example if missing; prepares MODELS_DIR (sudo mkdir/chown);
# installs Docker CE when missing (confirm / --install-docker); installs hf CLI
# when missing; soft-checks GPU; then runs doctor.
# Side effects: May write .env; may sudo for MODELS_DIR and package install.
# Globals:
#   REPO_ROOT, MODELS_DIR, LAB_NO_SUDO, SETUP_INSTALL_DOCKER, SETUP_YES
# Arguments:
#   Optional: --install-docker  force docker install path
#             --yes             skip install confirmation
# Outputs:
#   Status via log/warn/err on stderr
# Returns:
#   0 when doctor passes; 1 when host still not ready
#######################################
cmd_setup() {
  log "Host setup / bootstrap"
  local ok=0
  local force_docker=0
  local arg

  for arg in "$@"; do
    case "${arg}" in
      --install-docker)
        force_docker=1
        SETUP_INSTALL_DOCKER=1
        export SETUP_INSTALL_DOCKER
        ;;
      --yes | -y)
        SETUP_YES=1
        export SETUP_YES
        force_docker=1
        ;;
      -h | --help)
        cat <<'EOF' >&2
Usage: manage.sh setup [--install-docker] [--yes]
  --install-docker  Install Docker CE if missing (sudo)
  --yes             Skip install confirmation (still needs sudo)
EOF
        return 0
        ;;
      *)
        err "Unknown setup flag: ${arg}"
        return 1
        ;;
    esac
  done

  if [[ ! -f ${REPO_ROOT}/.env ]]; then
    if [[ -f ${REPO_ROOT}/.env.example ]]; then
      cp "${REPO_ROOT}/.env.example" "${REPO_ROOT}/.env"
      log "Created .env from .env.example (set HF_TOKEN if models are gated)"
    else
      warn ".env.example missing; skipping .env create"
    fi
  else
    log ".env already present"
  fi
  load_dotenv "${REPO_ROOT}"
  MODELS_DIR=${MODELS_DIR:-/mnt/models}
  export MODELS_DIR

  log "MODELS_DIR=${MODELS_DIR}"
  if prepare_comfy_layout "${MODELS_DIR}"; then
    log "models dir ready: ${MODELS_DIR}"
  else
    ok=1
  fi
  COMFY_OUTPUT_DIR=${COMFY_OUTPUT_DIR:-/mnt/comfy-output}
  export COMFY_OUTPUT_DIR
  log "COMFY_OUTPUT_DIR=${COMFY_OUTPUT_DIR}"
  if prepare_comfy_output_dir "${COMFY_OUTPUT_DIR}"; then
    log "output dir ready: ${COMFY_OUTPUT_DIR}"
  else
    ok=1
  fi

  # Run install path when docker is missing, --install-docker/--yes, or hermetic mock.
  # (CI has host docker; tests still need LAB_MOCK_DOCKER_INSTALL to create bindir.)
  local need_docker_install=0
  if ! check_docker_preflight; then
    need_docker_install=1
  elif [[ ${force_docker} -eq 1 || ${LAB_MOCK_DOCKER_INSTALL:-} == "1" ]]; then
    need_docker_install=1
    log "docker preflight: ok - still running install path (--install-docker or mock)"
  else
    log "docker preflight: ok"
  fi

  if [[ ${need_docker_install} -eq 1 ]]; then
    local conf_rc=0
    confirm_docker_install "${force_docker}" || conf_rc=$?
    if [[ ${conf_rc} -eq 0 ]]; then
      if install_docker_engine; then
        if check_docker_preflight; then
          log "docker preflight: ok after install"
        else
          warn "Docker installed but preflight still failing - try: newgrp docker"
          ok=1
        fi
      else
        ok=1
      fi
    else
      print_docker_install_hints
      ok=1
    fi
  fi

  if command -v nvidia-smi >/dev/null 2>&1; then
    log "nvidia-smi: present"
  else
    warn "nvidia-smi not found (required on Spark for GPU workloads)"
  fi
  if command -v wondershaper >/dev/null 2>&1; then
    log "wondershaper: present"
  else
    warn "wondershaper not found (download-limit will try to install or soft-fail)"
  fi
  if resolve_hf_on_path; then
    log "hf: $(command -v hf)"
  elif install_hf_cli && resolve_hf_on_path; then
    log "hf CLI installed: $(command -v hf)"
  else
    warn "hf CLI missing - download-models will attempt install"
  fi

  log "Re-running doctor..."
  if ! cmd_doctor; then
    ok=1
  fi
  if [[ ${ok} -ne 0 ]]; then
    local st=0
    docker_daemon_status || st=$?
    if [[ ${st} -eq 1 ]]; then
      err "Setup incomplete - run: newgrp docker   # then ./scripts/manage.sh doctor"
      return 1
    fi
    err "Setup incomplete - fix errors above, then re-run: ./scripts/manage.sh setup --install-docker"
    return 1
  fi
  log "Setup OK - next: ./scripts/manage.sh download-models"
  return 0
}

# @command doctor
#######################################
# Run operator preflight checks without starting the stack.
# Validates Docker + Compose, optional nvidia-smi, hf CLI presence (soft),
# MEM_LIMIT budget warning, host free RAM/disk headroom, MODELS_DIR presence,
# flux/ltx readiness JSON, and existence of the compose file.
# Side effects: May invoke docker, nvidia-smi, download-*-status (no network pull).
# Globals:
#   See file header / caller environment.
# Arguments:
#   None
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   0 when all hard checks pass; 1 if any hard check fails.
#######################################
cmd_doctor() {
  log "Doctor / preflight"
  local ok=0
  local docker_failed=0 docker_st=0
  if ! check_docker_preflight; then
    docker_failed=1
    docker_daemon_status || docker_st=$?
    if command -v sudo >/dev/null 2>&1 && sudo -n docker --version >/dev/null 2>&1; then
      warn "sudo docker works - add your user to the docker group and re-login (newgrp docker)"
    fi
    ok=1
  fi
  if command -v nvidia-smi >/dev/null 2>&1; then
    log "nvidia-smi: present"
    nvidia-smi -L 2>/dev/null | head -5 || true
  else
    warn "nvidia-smi not found (ok for offline tests; required on Spark)"
  fi
  if resolve_hf_on_path; then
    log "hf: $(command -v hf)"
  else
    warn "hf CLI not found - setup / download-models will auto-install"
  fi
  check_mem_limit_vs_headroom || true
  if ! check_host_headroom; then
    ok=1
  fi
  log "MODELS_DIR=${MODELS_DIR}"
  if ensure_models_dir "${MODELS_DIR}"; then
    log "models dir exists and is writable"
    warn_unwritable_comfy_layout "${MODELS_DIR}"
  else
    ok=1
  fi
  log "COMFY_OUTPUT_DIR=${COMFY_OUTPUT_DIR:-/mnt/comfy-output}"
  if ensure_writable_host_dir COMFY_OUTPUT_DIR "${COMFY_OUTPUT_DIR:-/mnt/comfy-output}"; then
    log "output dir exists and is writable"
    warn_unwritable_comfy_output_layout "${COMFY_OUTPUT_DIR:-/mnt/comfy-output}"
  else
    ok=1
  fi
  local attn
  attn="$(stack_attention_backend)"
  log "attention: ${attn}"
  if [[ ${attn} == "unknown" ]]; then
    log "attention flags: --use-ck-attention (Kitchen XOR Sage; stack stopped or logs not yet classified)"
  elif [[ ${attn} == "pytorch-fallback" ]]; then
    warn "attention is pytorch-fallback - 10-20x slow vs Kitchen. See docs/troubleshooting.md"
  fi
  local timing_file
  timing_file="${COMFY_OUTPUT_DIR:-/mnt/comfy-output}/spark-timing.json"
  if [[ -f ${timing_file} ]]; then
    log "spark-timing: $(tr -d '\n' <"${timing_file}")"
  else
    log "spark-timing: none - Queue klein-still-draft / wan-i2v-5s / ltx-i2v-5s then spark-timing record --klein N --wan N --ltx N"
  fi
  local image_json wan_json ltx_json llm_json podcast_json dub_json dub_clone_json music_json
  image_json=$(MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-image.sh" status --tier fast --json 2>/dev/null || echo '{}')
  wan_json=$(MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-wan.sh" status --tier 5b --json 2>/dev/null || echo '{}')
  ltx_json=$(MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-ltx.sh" status --tier 2.5 --json 2>/dev/null || echo '{}')
  llm_json=$(MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-llm.sh" status --json 2>/dev/null || echo '{}')
  podcast_json=$(MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-podcast.sh" status --tier analog --json 2>/dev/null || echo '{}')
  dub_json=$(MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-dub.sh" status --tier asr --json 2>/dev/null || echo '{}')
  dub_clone_json=$(MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-dub.sh" status --tier clone --json 2>/dev/null || echo '{}')
  music_json=$(MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-music.sh" status --tier turbo --json 2>/dev/null || echo '{}')
  log "MODELS_DIR pack disk:"
  log "  image status: ${image_json}"
  log "  wan status: ${wan_json}"
  log "  ltx status: ${ltx_json}"
  log "  llm status: ${llm_json}"
  log "podcast status: ${podcast_json} (opt-in; missing pack is not a doctor failure)"
  log "dub status asr: ${dub_json} clone: ${dub_clone_json} (opt-in; missing pack is not a doctor failure)"
  check_dub_runtime_wheels
  log "music status: ${music_json} (opt-in; missing pack is not a doctor failure)"
  ensure_prompt_enhance_gguf
  # Soft: missing lab weights do not fail doctor (download may be intentional later)
  check_lab_models_ready "${MODELS_DIR}" || warn "lab workflow models incomplete (not a hard doctor failure)"
  warn_banned_minimax_weights "${MODELS_DIR}"
  bash "${REPO_ROOT}/scripts/utilities/models-manifest.sh" status >/dev/null || true
  log "models-status: see manage.sh models-status / reap-models --plan (doctor does not reap)"
  log "License policy: Apache Klein 4B still + Apache Wan 2.2 5B silent + LTX-2.5 AV (Community, under 10M company USD). Not legal advice. See docs/licenses.md"
  if [[ ! -f $(lab_compose_file) ]]; then
    err "compose file missing: $(lab_compose_file)"
    ok=1
  else
    log "compose file: $(lab_compose_file)"
  fi
  # Soft: show which GHCR channel start would pull (branch-aligned; no network)
  log "default image: $(stack_default_image) (branch=$(stack_git_branch))"
  if [[ ${ok} -ne 0 ]]; then
    if [[ ${docker_failed} -eq 1 ]]; then
      err "Doctor found problems - try: $(doctor_next_step_hint "${docker_st}")"
    else
      err "Doctor found problems - see errors above (headroom, MODELS_DIR, COMFY_OUTPUT_DIR, or compose)"
    fi
    return 1
  fi
  log "Doctor OK"
  return 0
}

# @command status
#######################################
# Show human-readable or JSON status of the Compose project.
# Globals:
#   See file header / caller environment.
# Arguments:
#   $1  Optional `--json` for machine-readable compose_status_json on stdout.
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   0 after printing; docker failures are warned, not always fatal.
#######################################
cmd_status() {
  local json=0
  if [[ ${1:-} == "--json" ]]; then
    json=1
  fi
  if [[ ${json} -eq 1 ]]; then
    compose_status_json
    return 0
  fi
  log "Stack status (project ez-comfy)"
  if resolve_docker_on_path; then
    # -a shows Exited containers (restart: no hides them from default ps)
    compose_run ps -a 2>/dev/null || warn "compose ps failed (stack may be stopped)"
    if ! compose_is_running; then
      warn "comfyui is not running. Logs: ./scripts/manage.sh logs --tail 100"
    elif ! stack_port_open "${COMFY_PORT:-8188}"; then
      warn "container running but :${COMFY_PORT:-8188} not open yet (cold install?). ./scripts/manage.sh logs"
    else
      log "ComfyUI port open - http://localhost:${COMFY_PORT:-8188}"
    fi
  else
    warn "docker not available"
  fi
  log "attention: $(stack_attention_backend)"
  log "MODELS_DIR=${MODELS_DIR} COMFY_OUTPUT_DIR=${COMFY_OUTPUT_DIR:-/mnt/comfy-output} COMFY_PORT=${COMFY_PORT:-8188} MEM_LIMIT=${MEM_LIMIT:-90g}"
}

# @command start
#######################################
# Confirm, check headroom, then start the unified studio Compose stack.
# Returns after compose up -d + verify; the stack is not tied to this shell.
# Side effects: May build/start containers; requires operator confirmation.
# Globals:
#   See file header / caller environment.
# Arguments:
#   None
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   0 on success or interactive abort; 1 on failed confirm/headroom/compose.
#######################################
cmd_start() {
  require_heavy_confirm "us-safe-studio (ComfyUI unified stack)" \
    "90Gi-class memory limit; exclusive GPU; manual start only." || {
      local rc=$?
      if [[ ${rc} -eq 2 ]]; then
        exit 0
      fi
      exit 1
    }
  bash "${REPO_ROOT}/scripts/utilities/llm-sidecar.sh" stop || true
  bash "${REPO_ROOT}/scripts/utilities/agent-model.sh" stop || true
  check_mem_limit_vs_headroom
  check_host_headroom || exit 1
  ensure_prompt_enhance_gguf
  stack_start
}

# @command stop
#######################################
# Stop stack containers while retaining volumes and the host model cache.
# Globals:
#   See file header / caller environment.
# Arguments:
#   None
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   Exit status of stack_stop.
#######################################
cmd_stop() {
  stack_stop
}

# @command restart
#######################################
# Stop then start (re-runs full start confirmation and headroom checks).
# Globals:
#   See file header / caller environment.
# Arguments:
#   None
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   Exit status of the final start path.
#######################################
cmd_restart() {
  cmd_stop
  cmd_start
}

# @command update-stack
#######################################
# Redeploy the stack from the branch currently checked out.
# Fetches and fast-forwards the checkout, resolves the GHCR image lane that belongs
# to this branch (main -> us-safe-studio, anything else -> the development lane),
# then restarts or recreates through the normal start path so the heavy confirm and
# the headroom preflight still run. Refuses a dirty tree, a detached HEAD, and an
# image lane that does not match the branch, unless the operator opts in.
# Globals:
#   REPO_ROOT, EZ_COMFY_IMAGE, LAB_STACK_FORCE_BUILD, LAB_NON_INTERACTIVE,
#   LAB_CONFIRM_TOKEN, LAB_GIT_BRANCH
# Arguments:
#   $@  update-stack flags (see scripts/utilities/update-stack.sh header)
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   0 ok or nothing to do; 1 failure; 2 usage; 3 guardrail refusal; 5 no repo root.
#######################################
cmd_update_stack() {
  bash "${REPO_ROOT}/scripts/utilities/update-stack.sh" "$@"
}

# @command logs
#######################################
# Follow Docker Compose logs for the stack.
# Globals:
#   See file header / caller environment.
# Arguments:
#   $@  Extra args for `compose logs -f` (service filter, --tail, etc.).
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   0 on success; non-zero on failure where applicable.
#######################################
cmd_logs() {
  stack_logs "$@"
}

# @command clear-hf-locks
#######################################
# Clear stale Hugging Face download locks under MODELS_DIR.
# Globals:
#   MODELS_DIR
# Arguments:
#   None
# Outputs:
#   Status via log/warn
# Returns:
#   0
#######################################
cmd_clear_hf_locks() {
  ensure_models_dir "${MODELS_DIR}" || return 1
  clear_stale_hf_locks "${MODELS_DIR}"
}

# @command reset-hf-partials
#######################################
# Delete HF *.incomplete partials so a hung resume can start that file fresh.
# Refuses while hf download is running unless --force.
# Globals:
#   MODELS_DIR, LAB_NON_INTERACTIVE, LAB_MOCK_HF_RUNNING
# Arguments:
#   Optional: --yes  skip confirm; --force  allow while hf is running
# Outputs:
#   Status via log/warn/err
# Returns:
#   0 on success or abort; 1 on usage error or running hf without --force
#######################################
cmd_reset_hf_partials() {
  local yes=0 force=0 reply
  while [[ $# -gt 0 ]]; do
    case "${1}" in
      --yes | -y)
        yes=1
        shift
        ;;
      --force)
        force=1
        shift
        ;;
      -h | --help)
        cat <<'EOF' >&2
Usage: manage.sh reset-hf-partials [--yes] [--force]
  Deletes *.incomplete under MODELS_DIR. Finished weights are kept.
  Ctrl+C a hung download first. Then re-run download-models.
  --force  allow while hf download is still running (unsafe)
EOF
        return 0
        ;;
      *)
        err "Unknown reset-hf-partials flag: ${1}"
        return 1
        ;;
    esac
  done
  ensure_models_dir "${MODELS_DIR}" || return 1
  if hf_download_pids_running && [[ ${force} -eq 0 ]]; then
    err "hf download is still running. Ctrl+C that job first, or pass --force (unsafe)."
    return 1
  fi
  if [[ ${yes} -eq 0 && ${LAB_NON_INTERACTIVE:-0} != "1" ]]; then
    log "Deletes *.incomplete under ${MODELS_DIR} (finished weights kept)."
    read -r -p "Type yes to continue: " reply
    if [[ ${reply} != "yes" ]]; then
      log "Aborted"
      return 0
    fi
  fi
  remove_hf_incomplete "${MODELS_DIR}" >/dev/null
  clear_stale_hf_locks "${MODELS_DIR}" "locks_only"
}

# @command download-models
#######################################
# Download lab weights under MODELS_DIR with bandwidth limits.
# DOWNLOAD_LIMIT (auto|N|off) is the default; --limit overrides for this run.
# wrap always clears shaping on exit. off|0 skips throttle (SSH risk).
# Globals:
#   DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
# Arguments:
#   Optional: --limit auto|N|off
# Outputs:
#   Status via log/warn/err on stderr
# Returns:
#   0 when lab files are ready; 1 on usage error or incomplete weights
#######################################
cmd_download_models() {
  local limit="${DOWNLOAD_LIMIT}"
  local rc=0
  local drop_incomplete=0
  while [[ $# -gt 0 ]]; do
    case "${1}" in
      --with-h3)
        refuse_minimax_h3
        return 1
        ;;
      --drop-incomplete)
        drop_incomplete=1
        shift
        ;;
      --limit)
        if [[ $# -lt 2 || -z ${2} || ${2} == -* ]]; then
          err "download-models --limit requires auto|N|off"
          return 1
        fi
        limit="${2}"
        shift 2
        ;;
      --limit=*)
        limit="${1#--limit=}"
        if [[ -z ${limit} ]]; then
          err "download-models --limit requires auto|N|off"
          return 1
        fi
        shift
        ;;
      -h | --help)
        cat <<'EOF' >&2
Usage: manage.sh download-models [--limit auto|N|off] [--drop-incomplete]
  Default: Apache still (Klein 4B) + Wan 2.2 5B + LTX distilled AV.
  --limit auto  speedtest then 85% (default, or DOWNLOAD_LIMIT in .env)
  --limit N     fixed cap in Mbps (e.g. 40 ~ 5 MB/s); overrides DOWNLOAD_LIMIT
  --limit off   no throttle (not recommended over remote SSH)
  --drop-incomplete  delete *.incomplete then download (stuck 0 MiB/s resume)
  MiniMax H3 is banned (US Excluded Territory). See docs/licenses.md
  Does not pull podcast, dub, or music weights (download-podcast / download-dub / download-music).
  Do not prefix with sudo (download-limit uses sudo internally; hf CLI is auto-installed).
EOF
        return 0
        ;;
      *)
        err "Unknown download-models flag: ${1}"
        return 1
        ;;
    esac
  done
  case "${limit}" in
    auto | off | 0) ;;
    *)
      if [[ ! ${limit} =~ ^[0-9]+$ || ${limit} -le 0 ]]; then
        err "Invalid --limit '${limit}' (use auto, off, or a positive integer Mbps)"
        return 1
      fi
      ;;
  esac
  prepare_comfy_layout "${MODELS_DIR}" || return 1
  check_hf_cli
  if [[ ${drop_incomplete} -eq 1 ]]; then
    log "dropping incomplete HF partials under ${MODELS_DIR} (--drop-incomplete)"
    remove_hf_incomplete "${MODELS_DIR}" >/dev/null
  fi
  clear_stale_hf_locks "${MODELS_DIR}"
  local image_cmd wan_cmd ltx_cmd llm_cmd
  image_cmd=(bash "${REPO_ROOT}/scripts/utilities/download-image.sh" run --tier fast)
  wan_cmd=(bash "${REPO_ROOT}/scripts/utilities/download-wan.sh" run --tier 5b)
  ltx_cmd=(bash "${REPO_ROOT}/scripts/utilities/download-ltx.sh" run --tier 2.5)
  llm_cmd=(bash "${REPO_ROOT}/scripts/utilities/download-llm.sh" run)
  log "download-models: 4 packs (Klein 4B, Wan 5B, LTX 2.5, prompt-enhance GGUF) limit=${limit}"
  if [[ ${limit} == "off" || ${limit} == "0" ]]; then
    warn "DOWNLOAD_LIMIT=off - saturating the link may lock remote SSH"
    log_step 1 4 "Klein 4B still pack (download-image --tier fast)"
    "${image_cmd[@]}" || rc=$?
    if [[ ${rc} -eq 0 ]]; then
      log_step 2 4 "Wan 2.2 5B"
      "${wan_cmd[@]}" || rc=$?
    fi
    if [[ ${rc} -eq 0 ]]; then
      log_step 3 4 "LTX-2.5 distilled AV"
      "${ltx_cmd[@]}" || rc=$?
    fi
    if [[ ${rc} -eq 0 ]]; then
      log_step 4 4 "prompt-enhance 4B GGUF"
      "${llm_cmd[@]}" || rc=$?
    fi
  else
    local dl="${REPO_ROOT}/scripts/utilities/download-limit.sh"
    local inner
    inner="echo '[ez-comfy] ══ 1/4 ══ Klein 4B still pack' >&2 && \
       MODELS_DIR='${MODELS_DIR}' bash '${REPO_ROOT}/scripts/utilities/download-image.sh' run --tier fast && \
       echo '[ez-comfy] ══ 2/4 ══ Wan 2.2 5B' >&2 && \
       MODELS_DIR='${MODELS_DIR}' bash '${REPO_ROOT}/scripts/utilities/download-wan.sh' run --tier 5b && \
       echo '[ez-comfy] ══ 3/4 ══ LTX-2.5 distilled AV' >&2 && \
       MODELS_DIR='${MODELS_DIR}' bash '${REPO_ROOT}/scripts/utilities/download-ltx.sh' run --tier 2.5 && \
       echo '[ez-comfy] ══ 4/4 ══ prompt-enhance 4B GGUF' >&2 && \
       MODELS_DIR='${MODELS_DIR}' bash '${REPO_ROOT}/scripts/utilities/download-llm.sh' run"
    bash "${dl}" wrap --limit "${limit}" -- bash -c "${inner}" ||
      rc=$?
  fi
  # Lab workflows need the full basename set under MODELS_DIR/comfy (not size-only tiers)
  if ! check_lab_models_ready "${MODELS_DIR}"; then
    err "download-models: lab workflow weights incomplete under ${MODELS_DIR}/comfy"
    if [[ ! -e ${MODELS_DIR}/comfy/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors ]]; then
      err "LTX-2.5 is gated. HF_TOKEN set is not enough - Agree at https://huggingface.co/Lightricks/LTX-2.5 as that token's user."
    else
      err "Re-run after fixing HF_TOKEN / network, or download tiers individually."
    fi
    return 1
  fi
  if [[ ${rc} -ne 0 ]]; then
    warn "download-models: download reported errors (rc=${rc}) but lab files are present"
  fi
  log "download-models: lab workflow weights ready under ${MODELS_DIR}/comfy"
  return 0
}

# @command download-podcast
#######################################
# Opt-in podcast weights under MODELS_DIR with the same download-limit wrap.
# Missing analog pack is not a doctor failure. Does not change download-models.
# Globals:
#   DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
# Arguments:
#   Optional: --tier analog|acestep|chatterbox|qwen3tts|all
#             --limit auto|N|off
# Outputs:
#   Status via log/warn/err
# Returns:
#   0 on success; 1 on usage or download failure
#######################################
cmd_download_podcast() {
  local limit="${DOWNLOAD_LIMIT}"
  local tier="analog"
  local rc=0
  while [[ $# -gt 0 ]]; do
    case "${1}" in
      --tier)
        tier="${2:?}"
        shift 2
        ;;
      --tier=*)
        tier="${1#--tier=}"
        shift
        ;;
      --limit)
        if [[ $# -lt 2 || -z ${2} || ${2} == -* ]]; then
          err "download-podcast --limit requires auto|N|off"
          return 1
        fi
        limit="${2}"
        shift 2
        ;;
      --limit=*)
        limit="${1#--limit=}"
        if [[ -z ${limit} ]]; then
          err "download-podcast --limit requires auto|N|off"
          return 1
        fi
        shift
        ;;
      analog | acestep | chatterbox | qwen3tts | all)
        tier="${1}"
        shift
        ;;
      -h | --help)
        cat <<'EOF' >&2
Usage: manage.sh download-podcast [--tier analog|acestep|chatterbox|qwen3tts|all] [--limit auto|N|off]
  Opt-in. Default analog = Kokoro-82M ONNX only.
  qwen3tts = complete 0.6B Base snapshot + nested 12Hz tokenizer (~3 GB).
  With compose up, extras then pip install --no-deps qwen-tts (never unconstrained).
  Does not run as part of download-models.
  --limit auto|N|off  same wrap as download-models (always clears on exit)
EOF
        return 0
        ;;
      *)
        err "Unknown download-podcast flag: ${1}"
        return 1
        ;;
    esac
  done
  case "${limit}" in
    auto | off | 0) ;;
    *)
      if [[ ! ${limit} =~ ^[0-9]+$ || ${limit} -le 0 ]]; then
        err "Invalid --limit '${limit}' (use auto, off, or a positive integer Mbps)"
        return 1
      fi
      ;;
  esac
  prepare_comfy_layout "${MODELS_DIR}" || return 1
  clear_stale_hf_locks "${MODELS_DIR}"
  if [[ ${limit} == "off" || ${limit} == "0" ]]; then
    warn "DOWNLOAD_LIMIT=off - saturating the link may lock remote SSH"
    MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-podcast.sh" run --tier "${tier}" || rc=$?
  else
    local dl="${REPO_ROOT}/scripts/utilities/download-limit.sh"
    local inner
    inner="MODELS_DIR='${MODELS_DIR}' bash '${REPO_ROOT}/scripts/utilities/download-podcast.sh' run --tier '${tier}'"
    bash "${dl}" wrap --limit "${limit}" -- bash -c "${inner}" || rc=$?
  fi
  if [[ ${rc} -ne 0 ]]; then
    err "download-podcast: tier ${tier} incomplete under ${MODELS_DIR}"
    return 1
  fi
  log "download-podcast: tier ${tier} ready under ${MODELS_DIR}/comfy"
  if [[ ${tier} == qwen3tts || ${tier} == all ]]; then
    install_qwen3tts_runtime_wheel
  fi
  return 0
}

# @command download-dub
#######################################
# Opt-in dub weights under MODELS_DIR with the same download-limit wrap.
# Missing ASR/clone pack is not a doctor failure. Does not change download-models.
# With compose up, pip-installs faster-whisper, the llama-cpp-python CPU
# wheel, then the Chatterbox V3 zip.
# Globals:
#   DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
# Arguments:
#   Optional: --tier asr|clone|all
#             --limit auto|N|off
# Outputs:
#   Status via log/warn/err
# Returns:
#   0 on success; 1 on usage or download failure
#######################################
cmd_download_dub() {
  local limit="${DOWNLOAD_LIMIT}"
  local tier="asr"
  local rc=0
  while [[ $# -gt 0 ]]; do
    case "${1}" in
      --tier)
        tier="${2:?}"
        shift 2
        ;;
      --tier=*)
        tier="${1#--tier=}"
        shift
        ;;
      --limit)
        if [[ $# -lt 2 || -z ${2} || ${2} == -* ]]; then
          err "download-dub --limit requires auto|N|off"
          return 1
        fi
        limit="${2}"
        shift 2
        ;;
      --limit=*)
        limit="${1#--limit=}"
        if [[ -z ${limit} ]]; then
          err "download-dub --limit requires auto|N|off"
          return 1
        fi
        shift
        ;;
      asr | clone | all)
        tier="${1}"
        shift
        ;;
      -h | --help)
        cat <<'EOF' >&2
Usage: manage.sh download-dub [--tier asr|clone|all] [--limit auto|N|off]
  Opt-in. Default asr = Silero VAD + faster-whisper large-v3.
  clone = Chatterbox Multilingual V3 (MIT, PerTh on).
  When compose is up, pip-installs faster-whisper, the llama-cpp-python
  CPU wheel, setuptools<82 (PerTh / pkg_resources), then the Chatterbox V3
  GitHub zip --no-deps --force-reinstall (does not pin torch==2.6.0;
  PyPI 0.1.7 has no t3_model=v3).
  Does not run as part of download-models.
  --limit auto|N|off  same wrap as download-models (always clears on exit)
EOF
        return 0
        ;;
      *)
        err "Unknown download-dub flag: ${1}"
        return 1
        ;;
    esac
  done
  case "${limit}" in
    auto | off | 0) ;;
    *)
      if [[ ! ${limit} =~ ^[0-9]+$ || ${limit} -le 0 ]]; then
        err "Invalid --limit '${limit}' (use auto, off, or a positive integer Mbps)"
        return 1
      fi
      ;;
  esac
  prepare_comfy_layout "${MODELS_DIR}" || return 1
  clear_stale_hf_locks "${MODELS_DIR}"
  if [[ ${limit} == "off" || ${limit} == "0" ]]; then
    warn "DOWNLOAD_LIMIT=off - saturating the link may lock remote SSH"
    MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-dub.sh" run --tier "${tier}" || rc=$?
  else
    local dl="${REPO_ROOT}/scripts/utilities/download-limit.sh"
    local inner
    inner="MODELS_DIR='${MODELS_DIR}' bash '${REPO_ROOT}/scripts/utilities/download-dub.sh' run --tier '${tier}'"
    bash "${dl}" wrap --limit "${limit}" -- bash -c "${inner}" || rc=$?
  fi
  if [[ ${rc} -ne 0 ]]; then
    err "download-dub: tier ${tier} incomplete under ${MODELS_DIR}"
    return 1
  fi
  log "download-dub: tier ${tier} ready under ${MODELS_DIR}/comfy"
  install_dub_runtime_wheels
  return 0
}

# @command download-music
#######################################
# Opt-in ACE-Step music weights under MODELS_DIR with the same download-limit wrap.
# Missing turbo AIO is not a doctor failure. Does not change download-models.
# turbo dest is the podcast acestep snapshot (do not pull the 10 GB AIO twice).
# Globals:
#   DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
# Arguments:
#   Optional: --tier turbo|xl|all
#             --limit auto|N|off
# Outputs:
#   Status via log/warn/err
# Returns:
#   0 on success; 1 on usage or download failure
#######################################
cmd_download_music() {
  local limit="${DOWNLOAD_LIMIT}"
  local tier="turbo"
  local rc=0
  while [[ $# -gt 0 ]]; do
    case "${1}" in
      --tier)
        tier="${2:?}"
        shift 2
        ;;
      --tier=*)
        tier="${1#--tier=}"
        shift
        ;;
      --limit)
        if [[ $# -lt 2 || -z ${2} || ${2} == -* ]]; then
          err "download-music --limit requires auto|N|off"
          return 1
        fi
        limit="${2}"
        shift 2
        ;;
      --limit=*)
        limit="${1#--limit=}"
        if [[ -z ${limit} ]]; then
          err "download-music --limit requires auto|N|off"
          return 1
        fi
        shift
        ;;
      turbo | xl | all)
        tier="${1}"
        shift
        ;;
      -h | --help)
        cat <<'EOF' >&2
Usage: manage.sh download-music [--tier turbo|xl|all] [--limit auto|N|off]
  Opt-in. Default turbo = ACE-Step 1.5 turbo AIO (~10 GB).
  Shares dest with download-podcast --tier acestep.
  Does not run as part of download-models.
  --limit auto|N|off  same wrap as download-models (always clears on exit)
EOF
        return 0
        ;;
      *)
        err "Unknown download-music flag: ${1}"
        return 1
        ;;
    esac
  done
  case "${limit}" in
    auto | off | 0) ;;
    *)
      if [[ ! ${limit} =~ ^[0-9]+$ || ${limit} -le 0 ]]; then
        err "Invalid --limit '${limit}' (use auto, off, or a positive integer Mbps)"
        return 1
      fi
      ;;
  esac
  prepare_comfy_layout "${MODELS_DIR}" || return 1
  clear_stale_hf_locks "${MODELS_DIR}"
  if [[ ${limit} == "off" || ${limit} == "0" ]]; then
    warn "DOWNLOAD_LIMIT=off - saturating the link may lock remote SSH"
    MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-music.sh" run --tier "${tier}" || rc=$?
  else
    local dl="${REPO_ROOT}/scripts/utilities/download-limit.sh"
    local inner
    inner="MODELS_DIR='${MODELS_DIR}' bash '${REPO_ROOT}/scripts/utilities/download-music.sh' run --tier '${tier}'"
    bash "${dl}" wrap --limit "${limit}" -- bash -c "${inner}" || rc=$?
  fi
  if [[ ${rc} -ne 0 ]]; then
    err "download-music: tier ${tier} incomplete under ${MODELS_DIR}"
    return 1
  fi
  log "download-music: tier ${tier} ready under ${MODELS_DIR}/comfy"
  return 0
}

# @command download-limit
#######################################
# Proxy remaining argv to scripts/utilities/download-limit.sh.
# Globals:
#   See file header / caller environment.
# Arguments:
#   $@  Forwarded subcommand and flags (status|run|clear|wrap ...).
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   0 on success; non-zero on failure where applicable.
#######################################
cmd_download_limit() {
  bash "${REPO_ROOT}/scripts/utilities/download-limit.sh" "$@"
}

# @command print-shot
#######################################
# Dispatch print-shot to utilities/print-shot.sh.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  film id [shot id] [--quality RUNG]
# Outputs:
#   print-shot logs
# Returns:
#   print-shot status
#######################################
cmd_print_shot() {
  bash "${REPO_ROOT}/scripts/utilities/print-shot.sh" "$@"
}

# @command film-resume
#######################################
# Resume a film (skip ok shots with valid duration).
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  film id [--quality RUNG]
# Outputs:
#   print-shot logs
# Returns:
#   print-shot status
#######################################
cmd_film_resume() {
  bash "${REPO_ROOT}/scripts/utilities/print-shot.sh" --resume "$@"
}

# @command film-export-otio
#######################################
# Export OTIO timeline from a film jobstore.
# Globals:
#   REPO_ROOT
# Arguments:
#   $1  film id
# Returns:
#   film-export-otio status
#######################################
cmd_film_export_otio() {
  bash "${REPO_ROOT}/scripts/utilities/film-export-otio.sh" "$@"
}

# @command film-proxies
#######################################
# NVENC proxies for a film (refuse if compose is up).
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  film id and flags
# Returns:
#   film-proxies status
#######################################
cmd_film_proxies() {
  bash "${REPO_ROOT}/scripts/utilities/film-proxies.sh" "$@"
}

# @command take-promote
#######################################
# Promote a take into shots/NN.mp4.
# Globals:
#   REPO_ROOT
# Arguments:
#   $1  film
#   $2  shot id
#   $3  take number
#######################################
cmd_take_promote() {
  bash "${REPO_ROOT}/scripts/utilities/take-promote.sh" "$@"
}

# @command promote-workflow
#######################################
# Copy a live user graph into the repo lab tree. Does not commit.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  promote-workflow flags
# Returns:
#   promote-workflow status
#######################################
cmd_promote_workflow() {
  bash "${REPO_ROOT}/scripts/utilities/promote-workflow.sh" "$@"
}

# @command nvidia-lab
#######################################
# Query or install one opt-in NVIDIA lab row. Never pulls into the image.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  nvidia-lab flags
# Returns:
#   nvidia-lab status
#######################################
cmd_nvidia_lab() {
  bash "${REPO_ROOT}/scripts/utilities/nvidia-lab.sh" "$@"
}

# @command album-render
#######################################
# Queue a shipped music album then zip the output folder.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  album-render flags
# Returns:
#   album-render status
#######################################
cmd_album_render() {
  bash "${REPO_ROOT}/scripts/utilities/album-render.sh" "$@"
}

# @command download-restore
#######################################
# Opt-in restore pack download (SeedVR2-3B). Does not reap. Not download-models.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  download-restore flags
# Returns:
#   download-restore status
#######################################
cmd_download_restore() {
  bash "${REPO_ROOT}/scripts/utilities/download-restore.sh" "$@"
}

# @command download-pack
#######################################
# Opt-in locked model pack fetch. Never part of download-models.
# Globals:
#   REPO_ROOT, MODELS_DIR, DOWNLOAD_LIMIT
# Arguments:
#   $@  download-pack subcommand, --pack, --accept-license, --json
# Outputs:
#   Pack status, then the fetch under the download-limit wrap when set
# Returns:
#   0 on success; non-zero on a gate refusal or a digest mismatch
#######################################
cmd_download_pack() {
  local limit="${DOWNLOAD_LIMIT:-auto}"
  local verb=""
  local arg
  local skip=0
  # Read the subcommand position only. A value such as `--pack run` is not a
  # subcommand, and wrapping it would put the bandwidth limit on a read.
  for arg in "$@"; do
    if [[ ${skip} -eq 1 ]]; then
      skip=0
      continue
    fi
    case "${arg}" in
      --pack | --accept-license) skip=1 ;;
      --pack=* | --accept-license=*) ;;
      list | status | run | cleanup)
        verb="${arg}"
        break
        ;;
    esac
  done
  case "${limit}" in
    auto | off | 0) ;;
    *)
      if [[ ! ${limit} =~ ^[0-9]+$ || ${limit} -le 0 ]]; then
        err "Invalid DOWNLOAD_LIMIT '${limit}' (use auto, off, or a positive integer Mbps)"
        return 1
      fi
      ;;
  esac
  local -a inner=("${REPO_ROOT}/scripts/utilities/download-pack.sh")
  for arg in "$@"; do
    inner+=("${arg}")
  done
  local rc=0
  if [[ ${verb} == "run" && ${limit} != "off" && ${limit} != "0" ]]; then
    local -a wrap=("${REPO_ROOT}/scripts/utilities/download-limit.sh" wrap --limit "${limit}" --)
    wrap+=("${inner[@]}")
    bash "${wrap[@]}" || rc=$?
  else
    if [[ ${limit} == "off" || ${limit} == "0" ]]; then
      warn "DOWNLOAD_LIMIT=off - saturating the link may lock remote SSH"
    fi
    MODELS_DIR="${MODELS_DIR}" bash "${inner[@]}" || rc=$?
  fi
  if [[ ${rc} -ne 0 ]]; then
    err "download-pack: subcommand did not complete under ${MODELS_DIR}"
    return 1
  fi
  return 0
}

# @command download-3d
#######################################
# Opt-in 3D packs (TRELLIS.2 native, DA3-BASE, BiRefNet matte).
#######################################
cmd_download_3d() {
  bash "${REPO_ROOT}/scripts/utilities/download-3d.sh" "$@"
}

# @command download-llm
#######################################
# Opt-in / default LLM GGUF packs with the same download-limit wrap.
# enhance is already in download-models. qwen36-35b-a3b is occupancy llm-desk.
# Missing 35B pack is not a doctor failure.
# Globals:
#   DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
# Arguments:
#   Optional: --tier enhance|qwen36-35b-a3b|all
#             --limit auto|N|off
# Outputs:
#   Status via log/warn/err
# Returns:
#   0 on success; 1 on usage or download failure
#######################################
cmd_download_llm() {
  local limit="${DOWNLOAD_LIMIT}"
  local tier="enhance"
  local rc=0
  while [[ $# -gt 0 ]]; do
    case "${1}" in
      --tier)
        tier="${2:?}"
        shift 2
        ;;
      --tier=*)
        tier="${1#--tier=}"
        shift
        ;;
      --limit)
        if [[ $# -lt 2 || -z ${2} || ${2} == -* ]]; then
          err "download-llm --limit requires auto|N|off"
          return 1
        fi
        limit="${2}"
        shift 2
        ;;
      --limit=*)
        limit="${1#--limit=}"
        if [[ -z ${limit} ]]; then
          err "download-llm --limit requires auto|N|off"
          return 1
        fi
        shift
        ;;
      enhance | qwen36-35b-a3b | all)
        tier="${1}"
        shift
        ;;
      -h | --help)
        cat <<'EOF' >&2
Usage: manage.sh download-llm [--tier enhance|qwen36-35b-a3b|all] [--limit auto|N|off]
  Default enhance = Qwen3-4B-Instruct-2507 Q4_K_M (already in download-models).
  qwen36-35b-a3b = opt-in ~23 GB UD-Q4_K_XL for occupancy llm-desk.
  Does not add the 35B pack to download-models.
  --limit auto|N|off  same wrap as download-models (always clears on exit)
EOF
        return 0
        ;;
      *)
        err "Unknown download-llm flag: ${1}"
        return 1
        ;;
    esac
  done
  case "${limit}" in
    auto | off | 0) ;;
    *)
      if [[ ! ${limit} =~ ^[0-9]+$ || ${limit} -le 0 ]]; then
        err "Invalid --limit '${limit}' (use auto, off, or a positive integer Mbps)"
        return 1
      fi
      ;;
  esac
  prepare_comfy_layout "${MODELS_DIR}" || return 1
  clear_stale_hf_locks "${MODELS_DIR}"
  if [[ ${limit} == "off" || ${limit} == "0" ]]; then
    warn "DOWNLOAD_LIMIT=off - saturating the link may lock remote SSH"
    MODELS_DIR="${MODELS_DIR}" bash "${REPO_ROOT}/scripts/utilities/download-llm.sh" run --tier "${tier}" || rc=$?
  else
    local dl="${REPO_ROOT}/scripts/utilities/download-limit.sh"
    local inner
    inner="MODELS_DIR='${MODELS_DIR}' bash '${REPO_ROOT}/scripts/utilities/download-llm.sh' run --tier '${tier}'"
    bash "${dl}" wrap --limit "${limit}" -- bash -c "${inner}" || rc=$?
  fi
  if [[ ${rc} -ne 0 ]]; then
    err "download-llm: tier ${tier} incomplete under ${MODELS_DIR}"
    return 1
  fi
  log "download-llm: tier ${tier} ready under ${MODELS_DIR}/comfy"
  return 0
}

# @command occupancy
#######################################
# Occupancy desk (park / enter / status).
#######################################
cmd_occupancy() {
  bash "${REPO_ROOT}/scripts/utilities/occupancy.sh" "$@"
}

# @command llm-sidecar
#######################################
# Host llama-server sidecar (occupancy llm-desk).
#######################################
cmd_llm_sidecar() {
  bash "${REPO_ROOT}/scripts/utilities/llm-sidecar.sh" "$@"
}

# @command blender-mcp
#######################################
# In-tree Blender MCP (typed tools, occupancy-aware).
#######################################
cmd_blender_mcp() {
  bash "${REPO_ROOT}/scripts/utilities/blender-mcp.sh" "$@"
}

# @command research-mcp
#######################################
# In-tree creative research MCP (typed tools, occupancy-aware).
#######################################
cmd_research_mcp() {
  bash "${REPO_ROOT}/scripts/utilities/research-mcp.sh" "$@"
}

# @command studio-mcp
#######################################
# In-tree studio MCP (clone lab graphs into _user/; no Queue).
#######################################
cmd_studio_mcp() {
  bash "${REPO_ROOT}/scripts/utilities/studio-mcp.sh" "$@"
}

# @command edit-mcp
#######################################
# In-tree editing MCP (typed timeline tools; drives the /ez_edit routes).
#######################################
cmd_edit_mcp() {
  bash "${REPO_ROOT}/scripts/utilities/edit-mcp.sh" "$@"
}

# @command agent-model
#######################################
# Host Qwen3.8-Flash-Next agent sidecar for the editing lane (127.0.0.1).
#######################################
cmd_agent_model() {
  bash "${REPO_ROOT}/scripts/utilities/agent-model.sh" "$@"
}

# @command blender-llm
#######################################
# Optional on-box Qwen3-4B CPU client for blender-mcp.
#######################################
cmd_blender_llm() {
  bash "${REPO_ROOT}/scripts/utilities/blender-llm.sh" "$@"
}

# @command blender
#######################################
# Host Blender sidecar (refuses if Comfy is a heavy job).
#######################################
cmd_blender() {
  bash "${REPO_ROOT}/scripts/utilities/blender.sh" "$@"
}

# @command blender-install
#######################################
# Host apt install of Ubuntu blender (never in docker/Dockerfile).
#######################################
cmd_blender_install() {
  bash "${REPO_ROOT}/scripts/utilities/blender-install.sh" "$@"
}

# @command export-guides
#######################################
# Occupancy-gated Blender guide-pack dump (P0). Godot is P2.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  blender-guide.sh flags
# Returns:
#   blender-guide status (2 if compose is up)
#######################################
cmd_export_guides() {
  bash "${REPO_ROOT}/scripts/utilities/blender-guide.sh" "$@"
}

# @command blender-stills
#######################################
# Occupancy-gated Blender still-pack dump (P0). Godot is P2.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  blender-stills.sh flags
# Returns:
#   blender-stills status (2 if compose is up)
#######################################
cmd_blender_stills() {
  bash "${REPO_ROOT}/scripts/utilities/blender-stills.sh" "$@"
}

# @command house-views
#######################################
# Occupancy-gated Blender Instagram clay dump (P0). Godot is P2.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  house-views.sh flags
# Returns:
#   house-views status (2 if compose is up)
#######################################
cmd_house_views() {
  bash "${REPO_ROOT}/scripts/utilities/house-views.sh" "$@"
}

# @command asset-ls
#######################################
# Read-only Asset Bible catalog (outputs under COMFY_OUTPUT_DIR/assets).
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  asset-ls.sh flags (--json, --output-dir DIR)
# Outputs:
#   Catalog listing or JSON on stdout
# Returns:
#   asset-ls.sh status
#######################################
cmd_asset_ls() {
  bash "${REPO_ROOT}/scripts/utilities/asset-ls.sh" "$@"
}

# @command film-accept
#######################################
# Fail-closed accept gate before 90s concat.
#######################################
cmd_film_accept() {
  bash "${REPO_ROOT}/scripts/utilities/film-accept.sh" "$@"
}

# @command shot-sheet
#######################################
# Write films/<slug>/shots.yaml with shot-card defaults.
#######################################
cmd_shot_sheet() {
  bash "${REPO_ROOT}/scripts/utilities/shot-sheet.sh" "$@"
}

# @command overlay-qc
#######################################
# Clay vs look overlay QC (host ffmpeg, no GPU).
#######################################
cmd_overlay_qc() {
  bash "${REPO_ROOT}/scripts/utilities/overlay-qc.sh" "$@"
}

# @command film-animatic
#######################################
# Cheap 90s animatic from clay or held stills.
#######################################
cmd_film_animatic() {
  bash "${REPO_ROOT}/scripts/utilities/film-animatic.sh" "$@"
}

# @command stem-mix
#######################################
# Picture-lock stem mix (CPU ffmpeg).
#######################################
cmd_stem_mix() {
  bash "${REPO_ROOT}/scripts/utilities/stem-mix.sh" "$@"
}

# @command audio-still-video
#######################################
# Mux a still + audio master to YouTube MP4 (CPU ffmpeg).
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  audio-still-video.sh flags (--audio, --image, --out, --size, --fit)
# Outputs:
#   Status on stderr; MP4 on disk
# Returns:
#   audio-still-video.sh status
#######################################
cmd_audio_still_video() {
  bash "${REPO_ROOT}/scripts/utilities/audio-still-video.sh" "$@"
}

# @command export-song
#######################################
# DAW hand-off bundle for one song: MIDI, MusicXML, timeline JSON, stems.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  export-song.sh flags (AUDIO, OUT_DIR, --title, --beats-per-bar,
#       --no-stems, --no-quantize)
# Outputs:
#   Bundle summary on stdout; files under OUT_DIR/<slug>/
# Returns:
#   export-song.sh status (1 on a bad path or a failed ffprobe)
#######################################
cmd_export_song() {
  bash "${REPO_ROOT}/scripts/utilities/export-song.sh" "$@"
}

# @command icon-pack
#######################################
# Sellable Android adaptive icon pack from the in-tree catalog.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  icon-pack.sh flags (--out, --catalog, --icon, --category, --art-dir,
#       --pack-name, --pack-version, --validate-only, --scaffold, --name,
#       --package, --glyph, --dry-run)
# Outputs:
#   Build report on stdout; project under --out
# Returns:
#   icon-pack.sh status (1 on a usage error or a failed compliance gate)
#######################################
cmd_icon_pack() {
  bash "${REPO_ROOT}/scripts/utilities/icon-pack.sh" "$@"
}

# @command watch-face
#######################################
# Submittable Wear OS watch face project plus the compliance gate.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  watch-face.sh flags (--out, --face, --style, --catalog, --wff-version,
#       --preview-edge, --size-variants, --validate-only, --dry-run)
# Outputs:
#   One line per face plus every finding on stdout; project under --out
# Returns:
#   watch-face.sh status (1 on a usage error or any error-severity finding)
#######################################
cmd_watch_face() {
  bash "${REPO_ROOT}/scripts/utilities/watch-face.sh" "$@"
}

# @command tones-pack
#######################################
# Android ringtone, notification, and alarm pack from the tone catalog.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  tones-pack.sh flags (--out, --kind, --tone, --catalog, --template,
#       --pack-name, --version, --sample-rate, --dry-run)
# Outputs:
#   Build report on stdout; pack under --out
# Returns:
#   tones-pack.sh status (1 on a usage error or a failed encode)
#######################################
cmd_tones_pack() {
  bash "${REPO_ROOT}/scripts/utilities/tones-pack.sh" "$@"
}

# @command download-longcat
#######################################
# Opt-in LongCat-Video (MIT, no NCCL).
#######################################
cmd_download_longcat() {
  bash "${REPO_ROOT}/scripts/utilities/download-longcat.sh" "$@"
}

# @command download-dreamx
#######################################
# Opt-in DreamX-Creator 1.0 (Apache; not World).
#######################################
cmd_download_dreamx() {
  bash "${REPO_ROOT}/scripts/utilities/download-dreamx.sh" "$@"
}

# @command spark-timing
#######################################
# Kitchen smoke wall-clock table (operator-measured; CI has no GPU).
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  show|record --klein N --wan N --ltx N [--json]
# Outputs:
#   Status on stderr; JSON on stdout with --json
# Returns:
#   spark-timing.sh status
#######################################
cmd_spark_timing() {
  bash "${REPO_ROOT}/scripts/utilities/spark-timing.sh" "$@"
}

# @command models-status
#######################################
# Print keep-set / refuse from the disk bible (does not delete).
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  models-manifest.sh args
# Outputs:
#   status logs
# Returns:
#   0
#######################################
cmd_models_status() {
  bash "${REPO_ROOT}/scripts/utilities/models-manifest.sh" status "$@"
}

# @command reap-models
#######################################
# Dispatch reap-models (default --plan).
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  reap-models flags
# Outputs:
#   plan/apply logs
# Returns:
#   reap-models status
#######################################
cmd_reap_models() {
  bash "${REPO_ROOT}/scripts/utilities/reap-models.sh" "$@"
}

# @command disk-wizard
#######################################
# Dispatch disk-wizard (default --plan / TTY wizard).
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  disk-wizard flags
# Outputs:
#   plan/apply logs
# Returns:
#   disk-wizard status
#######################################
cmd_disk_wizard() {
  bash "${REPO_ROOT}/scripts/utilities/disk-wizard.sh" "$@"
}

# @command setup-client
#######################################
# Operator laptop bootstrap (tools + SSH Host ez-spark). Does not start Comfy.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  setup-client.sh flags
# Outputs:
#   Status via log
# Returns:
#   setup-client.sh status
#######################################
cmd_setup_client() {
  bash "${REPO_ROOT}/scripts/utilities/setup-client.sh" "$@"
}

# @command onboard
#######################################
# Spark setup locally, or laptop client plus remote doctor. Never auto-start.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  --download and setup-client flags
# Outputs:
#   Status via log
# Returns:
#   setup-client.sh status
#######################################
cmd_onboard() {
  bash "${REPO_ROOT}/scripts/utilities/setup-client.sh" --onboard "$@"
}

# @command spark-ui
#######################################
# Foreground SSH LocalForward to Host ez-spark. Stack must already be started.
# Globals:
#   REPO_ROOT
# Arguments:
#   $@  unused
# Outputs:
#   Status via log; may exec ssh
# Returns:
#   setup-client.sh status
#######################################
cmd_spark_ui() {
  bash "${REPO_ROOT}/scripts/utilities/setup-client.sh" --ui "$@"
}

# @command cleanup
#######################################
# After DELETE confirmation, remove Compose volumes (Comfy install state only).
# Globals:
#   See file header / caller environment.
# Arguments:
#   None
# Outputs:
#   Status via log/warn/err
# Returns:
#   0 on success/abort; 1 on hard confirm failure
#######################################
cmd_cleanup() {
  require_delete_confirm || {
    local rc=$?
    if [[ ${rc} -eq 2 ]]; then
      exit 0
    fi
    exit 1
  }
  stack_cleanup_state
}

# @command report-bug
#######################################
# Print, save, and link a bug report for a CLI or bazelisk failure.
#
# The host twin of the browser pack's Report a bug button: the same section
# headings, filled from what the operator can name instead of from a live
# graph. Nothing is submitted here - the markdown goes to stdout so it can be
# redirected, and the saved path plus the prefilled GitHub URL go to stderr.
# Globals:
#   EZ_BUG_REPO, EZ_BUG_REPORT_DIR (see lib/bug_report.sh)
# Arguments:
#   --surface NAME  cli (default) | bazel | compose | download | tui
#   --command CMD   the failing command line, quoted
#   --exit N        the status it returned (default 1)
#   --log FILE      log whose tail is attached as ## Command output
#   --title TEXT    summary; a [cli:<surface>] prefix is added when absent
# Outputs:
#   Markdown template on stdout; saved path and URL on stderr
# Returns:
#   0 on success; 2 on a bad flag or a non-numeric --exit
#######################################
cmd_report_bug() {
  local surface="cli" command_text="" code="1" log_file="" title=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --surface)
        [[ $# -ge 2 ]] || {
          err "report-bug --surface needs a value"
          return 2
        }
        surface="$2"
        shift 2
        ;;
      --command)
        [[ $# -ge 2 ]] || {
          err "report-bug --command needs a value"
          return 2
        }
        command_text="$2"
        shift 2
        ;;
      --exit)
        [[ $# -ge 2 ]] || {
          err "report-bug --exit needs a value"
          return 2
        }
        code="$2"
        shift 2
        ;;
      --log)
        [[ $# -ge 2 ]] || {
          err "report-bug --log needs a value"
          return 2
        }
        log_file="$2"
        shift 2
        ;;
      --title)
        [[ $# -ge 2 ]] || {
          err "report-bug --title needs a value"
          return 2
        }
        title="$2"
        shift 2
        ;;
      -h | --help)
        cat <<'EOF'
Usage: manage.sh report-bug [--surface S] [--command CMD] [--exit N]
                           [--log FILE] [--title TEXT]

  Surfaces: cli (default) | bazel | compose | download | tui
  Prints the filled markdown template, saves it under EZ_BUG_REPORT_DIR, and
  prints the prefilled GitHub new-issue URL. Nothing is submitted.

  Example, after a failed gate:
    bazelisk run //:manage -- report-bug --surface bazel \
      --command 'bazelisk test //:test-all' --exit 1 \
      --log /tmp/test-all.log
EOF
        return 0
        ;;
      *)
        err "Unknown report-bug flag: $1"
        return 2
        ;;
    esac
  done

  if [[ ! ${code} =~ ^[0-9]+$ ]]; then
    err "report-bug --exit must be a number, got: ${code}"
    return 2
  fi
  if [[ -n ${log_file} && ! -r ${log_file} ]]; then
    err "report-bug --log is not readable: ${log_file}"
    return 2
  fi

  local full_title body saved href
  if [[ -z ${title} && -n ${command_text} ]]; then
    title="${command_text}"
  fi
  full_title="$(bug_report_title "${title}" "${surface}")"
  body="$(bug_report_markdown "${full_title}" "${surface}" "${command_text}" "${code}" "${log_file}")"
  printf '%s\n' "${body}"

  saved="$(bug_report_write "${body}" "${full_title}")"
  href="$(bug_report_url "${full_title}" "${body}" "bug")"
  printf '%s\n' "[ez-comfy][BUG] Template saved: ${saved}" >&2
  printf '%s\n' "[ez-comfy][BUG] Open on GitHub: ${href}" >&2
  printf '%s\n' "[ez-comfy][BUG] Attach ${saved} when the URL says the body was shortened." >&2
}

#######################################
# EXIT trap: offer the bug handoff once for a failing operator run.
#
# die() sets EZ_BUG_HINT_SHOWN so a verb that dies is not hinted twice.
# Deliberate refusals and typos set the same flag to opt out.
# Globals:
#   EZ_BUG_SURFACE, EZ_CLI_COMMAND, EZ_BUG_HINT_SHOWN
# Arguments:
#   $1 - the status the script is exiting with
# Outputs:
#   The hint on stderr, when bug_report_hint decides a human is watching
# Returns:
#   0 always; the script's exit status is left alone
#######################################
_ez_cli_exit_trap() {
  local rc="${1:-0}"
  if [[ ${rc} == "0" || -n ${EZ_BUG_HINT_SHOWN:-} ]]; then
    return 0
  fi
  if ! declare -f bug_report_hint >/dev/null 2>&1; then
    return 0
  fi
  EZ_BUG_HINT_SHOWN=1
  bug_report_hint "${EZ_BUG_SURFACE:-cli}" "${EZ_CLI_COMMAND:-}" "${rc}"
  return 0
}

#######################################
# Thin CLI dispatcher: first argument selects a cmd_* handler.
# Globals:
#   See file header / caller environment.
# Arguments:
#   $1  Subcommand (default help).
#   $@  Remaining args for the selected command.
# Outputs:
#   Status via log/warn/err on stderr unless noted.
# Returns:
#   Propagates handler status; unknown command exits 1 after help.
#######################################
main() {
  local cmd="${1:-help}"
  shift || true
  EZ_CLI_COMMAND="manage.sh ${cmd}${*:+ $*}"
  case "${cmd}" in
    help | -h | --help) cmd_help ;;
    setup) cmd_setup "$@" ;;
    setup-client) cmd_setup_client "$@" ;;
    onboard) cmd_onboard "$@" ;;
    spark-ui) cmd_spark_ui "$@" ;;
    doctor) cmd_doctor ;;
    status) cmd_status "$@" ;;
    start) cmd_start ;;
    stop) cmd_stop ;;
    restart) cmd_restart ;;
    update-stack) cmd_update_stack "$@" ;;
    logs) cmd_logs "$@" ;;
    download-models) cmd_download_models "$@" ;;
    download-podcast) cmd_download_podcast "$@" ;;
    download-dub) cmd_download_dub "$@" ;;
    download-music) cmd_download_music "$@" ;;
    download-h3 | queue-h3 | farm-h3 | stitch-h3)
      refuse_minimax_h3
      exit 1
      ;;
    download-limit) cmd_download_limit "$@" ;;
    clear-hf-locks) cmd_clear_hf_locks ;;
    reset-hf-partials) cmd_reset_hf_partials "$@" ;;
    print-shot) cmd_print_shot "$@" ;;
    film-resume) cmd_film_resume "$@" ;;
    film-export-otio) cmd_film_export_otio "$@" ;;
    film-proxies) cmd_film_proxies "$@" ;;
    take-promote) cmd_take_promote "$@" ;;
    promote-workflow) cmd_promote_workflow "$@" ;;
    album-render) cmd_album_render "$@" ;;
    download-restore) cmd_download_restore "$@" ;;
    download-pack) cmd_download_pack "$@" ;;
    download-3d) cmd_download_3d "$@" ;;
    download-llm) cmd_download_llm "$@" ;;
    occupancy) cmd_occupancy "$@" ;;
    llm-sidecar) cmd_llm_sidecar "$@" ;;
    blender-mcp) cmd_blender_mcp "$@" ;;
    research-mcp) cmd_research_mcp "$@" ;;
    studio-mcp) cmd_studio_mcp "$@" ;;
    edit-mcp) cmd_edit_mcp "$@" ;;
    agent-model) cmd_agent_model "$@" ;;
    blender-llm) cmd_blender_llm "$@" ;;
    blender) cmd_blender "$@" ;;
    blender-install) cmd_blender_install "$@" ;;
    export-guides) cmd_export_guides "$@" ;;
    blender-stills) cmd_blender_stills "$@" ;;
    house-views) cmd_house_views "$@" ;;
    asset-ls) cmd_asset_ls "$@" ;;
    film-accept) cmd_film_accept "$@" ;;
    shot-sheet) cmd_shot_sheet "$@" ;;
    overlay-qc) cmd_overlay_qc "$@" ;;
    film-animatic) cmd_film_animatic "$@" ;;
    stem-mix) cmd_stem_mix "$@" ;;
    audio-still-video) cmd_audio_still_video "$@" ;;
    export-song) cmd_export_song "$@" ;;
    icon-pack) cmd_icon_pack "$@" ;;
    watch-face) cmd_watch_face "$@" ;;
    tones-pack) cmd_tones_pack "$@" ;;
    download-longcat) cmd_download_longcat "$@" ;;
    download-dreamx) cmd_download_dreamx "$@" ;;
    spark-timing) cmd_spark_timing "$@" ;;
    models-status) cmd_models_status "$@" ;;
    reap-models) cmd_reap_models "$@" ;;
    nvidia-lab) cmd_nvidia_lab "$@" ;;
    disk-wizard) cmd_disk_wizard "$@" ;;
    cleanup) cmd_cleanup ;;
    report-bug) cmd_report_bug "$@" ;;
    *)
      err "Unknown command: ${cmd}"
      cmd_help
      # A typo is not a defect: do not offer a bug template for it.
      EZ_BUG_HINT_SHOWN=1
      exit 1
      ;;
  esac
}

# Source guard: allow tests to source this file without executing main.
if [[ ${BASH_SOURCE[0]} == "${0}" ]]; then
  trap '_ez_cli_exit_trap $?' EXIT
  main "$@"
fi
