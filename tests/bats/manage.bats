#!/usr/bin/env bats
#
# ## manage.bats
#
# Purpose:
#   Cover scripts/manage.sh CLI and every cmd_* function by direct call after
#   source (strict coverage inventory).
#
# Hermetic:
#   Docker/HF/wondershaper mocks; headroom mocks.
#

load 'test_helper'

setup() {
  setup_repo_env
  install_docker_mocks
  install_wondershaper_mock
  install_speedtest_mock 100
  install_hf_mock
  chmod +x "${MANAGE_SH}"
  # shellcheck disable=SC1090
  source "${MANAGE_SH}"
  # Re-assert hermetic MODELS_DIR after manage.sh load_dotenv / defaults
  export MODELS_DIR="${TEST_TMP_DIR}/models"
}

teardown() {
  teardown_repo_env
}

# Append-only. Replacing a verb with another is a merge defect (Wave 0 #77).
FROZEN_MANAGE_VERBS=(
  help
  setup
  doctor
  status
  start
  stop
  restart
  logs
  report-bug
  download-models
  download-podcast
  download-dub
  download-music
  download-limit
  clear-hf-locks
  reset-hf-partials
  cleanup
  print-shot
  film-resume
  film-export-otio
  film-proxies
  take-promote
  promote-workflow
  album-render
  download-restore
  download-pack
  download-3d
  blender
  export-guides
  blender-stills
  house-views
  shot-sheet
  overlay-qc
  film-animatic
  stem-mix
  film-accept
  download-longcat
  download-dreamx
  spark-timing
  models-status
  reap-models
  disk-wizard
  asset-ls
  audio-still-video
  occupancy
  blender-mcp
  research-mcp
  studio-mcp
  blender-llm
  download-llm
  llm-sidecar
  blender-install
  setup-client
  onboard
  spark-ui
)

@test "cmd_disk_wizard --plan is read-only" {
  run cmd_disk_wizard --plan
  [ "${status}" -eq 0 ]
}

@test "clay film desk verbs dispatch" {
  run type cmd_shot_sheet
  [ "${status}" -eq 0 ]
  run type cmd_overlay_qc
  [ "${status}" -eq 0 ]
  run type cmd_film_animatic
  [ "${status}" -eq 0 ]
  run type cmd_stem_mix
  [ "${status}" -eq 0 ]
  run type cmd_house_views
  [ "${status}" -eq 0 ]
  run type cmd_blender_stills
  [ "${status}" -eq 0 ]
}

@test "audio-still-video verb dispatches" {
  run type cmd_audio_still_video
  [ "${status}" -eq 0 ]
}

@test "setup-client onboard spark-ui verbs dispatch" {
  run type cmd_setup_client
  [ "${status}" -eq 0 ]
  run type cmd_onboard
  [ "${status}" -eq 0 ]
  run type cmd_spark_ui
  [ "${status}" -eq 0 ]
}

@test "creator asset verbs dispatch" {
  run type cmd_export_song
  [ "${status}" -eq 0 ]
  run type cmd_icon_pack
  [ "${status}" -eq 0 ]
  run type cmd_watch_face
  [ "${status}" -eq 0 ]
  run type cmd_tones_pack
  [ "${status}" -eq 0 ]
}

@test "manage help lists the frozen verb set (append-only)" {
  run bash "${MANAGE_SH}" help
  [ "${status}" -eq 0 ]
  local verb
  for verb in "${FROZEN_MANAGE_VERBS[@]}"; do
    [[ "${output}" == *"${verb}"* ]]
  done
}

@test "manage CLI help unknown doctor status start stop cleanup download" {
  run bash "${MANAGE_SH}" help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"doctor"* ]]
  [[ "${output}" == *"setup"* ]]
  [[ "${output}" == *"download-podcast"* ]]
  [[ "${output}" == *"download-dub"* ]]
  [[ "${output}" == *"download-music"* ]]
  [[ "${output}" == *"print-shot"* ]]
  [[ "${output}" == *"film-resume"* ]]
  [[ "${output}" == *"film-export-otio"* ]]
  [[ "${output}" == *"film-proxies"* ]]
  [[ "${output}" == *"take-promote"* ]]
  [[ "${output}" == *"download-restore"* ]]
  [[ "${output}" == *"download-pack"* ]]
  [[ "${output}" == *"download-3d"* ]]
  [[ "${output}" == *"blender"* ]]
  [[ "${output}" == *"film-accept"* ]]
  [[ "${output}" == *"download-longcat"* ]]
  [[ "${output}" == *"download-dreamx"* ]]
  [[ "${output}" == *"spark-timing"* ]]
  [[ "${output}" == *"reap-models"* ]]
  [[ "${output}" == *"models-status"* ]]
  run bash "${MANAGE_SH}" not-a-command
  [ "${status}" -ne 0 ]
  run bash "${MANAGE_SH}" doctor
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"writable"* || "${output}" == *"Doctor OK"* ]]
  [[ "${output}" == *"attention:"* ]]
  [[ "${output}" == *"spark-timing:"* ]]
  [[ "${output}" == *"MODELS_DIR pack disk"* || "${output}" == *"pack disk"* ]]
  export LAB_MOCK_FREE_MEM_GIB=4
  run bash "${MANAGE_SH}" doctor
  [ "${status}" -ne 0 ]
  unset LAB_MOCK_FREE_MEM_GIB
  export LAB_MOCK_FREE_MEM_GIB=64
  # Unwritable MODELS_DIR is a hard doctor failure
  local ro
  ro="${TEST_TMP_DIR}/ro_mnt"
  mkdir -p "${ro}"
  chmod 555 "${ro}"
  run bash -c "MODELS_DIR=\"${ro}/models\" LAB_MOCK_FREE_MEM_GIB=64 bash \"${MANAGE_SH}\" doctor"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"not writable"* ]]
  # download-models fails early on unwritable MODELS_DIR (parent still 555)
  run bash -c "MODELS_DIR=\"${ro}/models\" DOWNLOAD_LIMIT=off LAB_MOCK_HF_DOWNLOAD=1 bash \"${MANAGE_SH}\" download-models"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"not writable"* ]]
  chmod 755 "${ro}"
  run bash "${MANAGE_SH}" status
  [ "${status}" -eq 0 ]
  run bash "${MANAGE_SH}" status --json
  [ "${status}" -eq 0 ]
  run bash -c "echo no | bash \"${MANAGE_SH}\" start"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"Aborted"* ]]
  run bash -c "LAB_NON_INTERACTIVE=1 LAB_CONFIRM_TOKEN= bash \"${MANAGE_SH}\" start"
  [ "${status}" -ne 0 ]
  run bash -c "LAB_NON_INTERACTIVE=1 LAB_CONFIRM_TOKEN=yes bash \"${MANAGE_SH}\" start"
  [ "${status}" -eq 0 ]
  export LAB_MOCK_FREE_MEM_GIB=1
  run bash -c "LAB_NON_INTERACTIVE=1 LAB_CONFIRM_TOKEN=yes bash \"${MANAGE_SH}\" start"
  [ "${status}" -ne 0 ]
  export LAB_MOCK_FREE_MEM_GIB=64
  run bash "${MANAGE_SH}" stop
  [ "${status}" -eq 0 ]
  run bash -c "echo nope | bash \"${MANAGE_SH}\" cleanup"
  [ "${status}" -eq 0 ]
  run bash -c "LAB_NON_INTERACTIVE=1 LAB_CONFIRM_TOKEN=DELETE bash \"${MANAGE_SH}\" cleanup"
  [ "${status}" -eq 0 ]
  run bash "${MANAGE_SH}" download-limit status --json
  [ "${status}" -eq 0 ]
  run bash -c "DOWNLOAD_LIMIT=off LAB_MOCK_HF_DOWNLOAD=1 bash \"${MANAGE_SH}\" download-models"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"══ 1/4 ══"* ]]
  [[ "${output}" == *"══ 4/4 ══"* ]]
}

@test "manage setup creates env and models under LAB_NO_SUDO" {
  export LAB_NO_SUDO=1
  export LAB_MOCK_FREE_MEM_GIB=64
  export LAB_MOCK_DISK_FREE_GIB=100
  # Hermetic REPO_ROOT is the real repo; use writable MODELS_DIR only
  export MODELS_DIR="${TEST_TMP_DIR}/setup_models"
  # Point dotenv at a temp tree that has .env.example only
  local fake_root
  fake_root="${TEST_TMP_DIR}/fake_repo"
  mkdir -p "${fake_root}"
  cp "${REPO_ROOT}/.env.example" "${fake_root}/.env.example"
  # cmd_setup uses global REPO_ROOT; override for this test
  REPO_ROOT="${fake_root}"
  export REPO_ROOT
  # lab_compose_file will miss compose - doctor will fail compose check.
  # Provide minimal compose path structure for doctor.
  mkdir -p "${fake_root}/docker"
  echo 'services: {}' >"${fake_root}/docker/docker-compose.yml"
  # Re-source paths with new REPO_ROOT or rely on REPO_ROOT export in lab_repo_root
  run cmd_setup
  [ "${status}" -eq 0 ]
  [ -f "${fake_root}/.env" ]
  [ -d "${TEST_TMP_DIR}/setup_models" ]
  [[ "${output}" == *"Setup OK"* || "${output}" == *"Doctor OK"* ]]
}

@test "manage setup --install-docker uses mock install path" {
  export LAB_MOCK_FREE_MEM_GIB=64
  export LAB_MOCK_DISK_FREE_GIB=100
  export MODELS_DIR="${TEST_TMP_DIR}/models"
  export LAB_MOCK_DOCKER_INSTALL=1
  export LAB_MOCK_DOCKER_BIN_DIR="${TEST_TMP_DIR}/fresh_docker_bin"
  # Host docker may exist (CI); --install-docker + LAB_MOCK_DOCKER_INSTALL must still
  # materialize the mock binary under LAB_MOCK_DOCKER_BIN_DIR.
  run cmd_setup --install-docker --yes
  [ "${status}" -eq 0 ]
  [[ -x "${LAB_MOCK_DOCKER_BIN_DIR}/docker" ]]
  [[ "${output}" == *"LAB_MOCK_DOCKER_INSTALL"* || "${output}" == *"mock docker"* || -x "${LAB_MOCK_DOCKER_BIN_DIR}/docker" ]]
  unset LAB_MOCK_DOCKER_INSTALL
  unset LAB_MOCK_DOCKER_BIN_DIR
}

@test "manage doctor and start heal llm comfy link from snapshot" {
  export MODELS_DIR="${TEST_TMP_DIR}/models"
  local snap dest
  snap="${MODELS_DIR}/unsloth__Qwen3-4B-Instruct-2507-GGUF_llm"
  dest="${MODELS_DIR}/comfy/llm/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
  mkdir -p "${snap}"
  echo x >"${snap}/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
  run ensure_prompt_enhance_gguf
  [ "${status}" -eq 0 ]
  [[ -L ${dest} ]]
  [[ $(readlink "${dest}") != /* ]]
  rm -f "${dest}"
  run cmd_doctor
  [ "${status}" -eq 0 ]
  [[ -L ${dest} ]]
}

@test "manage ensure_prompt_enhance_gguf does not warn when comfy/llm is not writable" {
  export MODELS_DIR="${TEST_TMP_DIR}/models"
  local snap dest lldir
  snap="${MODELS_DIR}/unsloth__Qwen3-4B-Instruct-2507-GGUF_llm"
  lldir="${MODELS_DIR}/comfy/llm"
  dest="${lldir}/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
  mkdir -p "${snap}" "${lldir}"
  echo x >"${snap}/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
  run ensure_prompt_enhance_gguf
  [ "${status}" -eq 0 ]
  [[ -L ${dest} ]]
  chmod a-w "${lldir}"
  run ensure_prompt_enhance_gguf
  chmod u+w "${lldir}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"Prompt Enhance GGUF ready"* ]]
  [[ "${output}" != *"failed to link"* ]]
  [[ "${output}" != *"Permission denied"* ]]
}

@test "manage cmd_* direct: help setup doctor status start stop restart logs download cleanup" {
  run cmd_help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"setup"* ]]
  [[ "${output}" == *"clear-hf-locks"* ]]
  [[ "${output}" == *"print-shot"* ]]
  [[ "${output}" == *"Start studio stack detached"* ]]
  [[ "${output}" == *"not tied to this shell"* ]]
  run cmd_print_shot --help
  [ "${status}" -eq 0 ]
  run cmd_film_resume
  [ "${status}" -ne 0 ]
  run cmd_film_export_otio
  [ "${status}" -ne 0 ]
  run cmd_film_proxies --help
  [ "${status}" -eq 0 ]
  run cmd_take_promote
  [ "${status}" -ne 0 ]
  run cmd_promote_workflow
  [ "${status}" -ne 0 ]
  run cmd_download_restore --help
  [ "${status}" -eq 0 ]
  run cmd_download_3d --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"trellis2"* ]]
  run cmd_occupancy --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"blender-desk"* ]]
  [[ "${output}" == *"llm-desk"* ]]
  run cmd_download_llm --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"qwen36-35b-a3b"* ]]
  run cmd_llm_sidecar --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"llm-desk"* ]]
  run cmd_blender_mcp --help
  [ "${status}" -eq 0 ]
  run cmd_research_mcp --help
  [ "${status}" -eq 0 ]
  run cmd_studio_mcp --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"execute_code"* ]] || [[ "${output}" == *"No execute_code"* ]]
  run cmd_edit_mcp --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"execute_code"* ]] || [[ "${output}" == *"No execute_code"* ]]
  run cmd_agent_model --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"agent-model.sh status"* ]]
  run cmd_blender_llm --help
  [ "${status}" -eq 0 ]
  run cmd_blender --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"host Blender"* ]]
  run type cmd_blender_install
  [ "${status}" -eq 0 ]
  run cmd_blender_install --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"Host apt"* ]]
  [[ "${output}" == *"Dockerfile"* ]]
  run cmd_export_guides --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"guide pack"* || "${output}" == *"1280x704"* ]]
  run cmd_asset_ls --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"Asset Bible"* ]]
  run cmd_film_accept --help
  [ "${status}" -eq 0 ]
  run cmd_audio_still_video --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"YouTube"* ]]
  run cmd_download_longcat --help
  [ "${status}" -eq 0 ]
  run cmd_download_dreamx --help
  [ "${status}" -eq 0 ]
  run cmd_spark_timing --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"kitchen"* ]]
  [[ "${output}" == *"not kitchen"* ]]
  run cmd_models_status
  [ "${status}" -eq 0 ]
  run cmd_reap_models --help
  [ "${status}" -eq 0 ]
  export LAB_NO_SUDO=1
  export MODELS_DIR="${TEST_TMP_DIR}/models"
  run cmd_setup
  [ "${status}" -eq 0 ]
  run cmd_clear_hf_locks
  [ "${status}" -eq 0 ]
  run cmd_doctor
  [ "${status}" -eq 0 ]
  run cmd_status
  [ "${status}" -eq 0 ]
  run cmd_status --json
  [ "${status}" -eq 0 ]
  export LAB_NON_INTERACTIVE=1
  export LAB_CONFIRM_TOKEN=yes
  export LAB_MOCK_FREE_MEM_GIB=64
  export LAB_MOCK_DISK_FREE_GIB=100
  run cmd_start
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"not tied to this shell"* ]]
  [[ "${output}" == *"Detached"* ]]
  run cmd_stop
  [ "${status}" -eq 0 ]
  run cmd_restart
  [ "${status}" -eq 0 ]
  run cmd_logs
  [ "${status}" -eq 0 ]
  export DOWNLOAD_LIMIT=off
  export LAB_MOCK_HF_DOWNLOAD=1
  run cmd_download_models
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"lab workflow weights ready"* || "${output}" == *"lab model ok"* ]]
  [[ -e "${MODELS_DIR}/comfy/vae/flux2-vae.safetensors" ]]
  [[ ! -e "${MODELS_DIR}/comfy/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors" ]]
  run cmd_help
  [[ "${output}" != *"download-h3"* ]]
  [[ "${output}" != *"farm-h3"* ]]
  [[ "${output}" == *"Refuses MiniMax H3"* ]]
  run cmd_download_models --with-h3
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"US Excluded Territory"* ]]
  run cmd_download_models --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"banned"* || "${output}" == *"US Excluded"* ]]
  run cmd_help
  [[ "${output}" == *"download-podcast"* ]]
  [[ "${output}" == *"download-dub"* ]]
  [[ "${output}" == *"download-music"* ]]
  [[ "${output}" == *"Does not pull podcast"* ]]
  run cmd_doctor
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"podcast status"* ]]
  [[ "${output}" == *"dub status"* ]]
  [[ "${output}" == *"music status"* ]]
  [[ "${output}" == *"not a doctor failure"* ]]
  [[ ! -e "${MODELS_DIR}/comfy/onnx/kokoro-v1.0.onnx" ]]
  [[ ! -e "${MODELS_DIR}/comfy/checkpoints/ace_step_1.5_turbo_aio.safetensors" ]]
  run cmd_download_podcast --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"analog"* ]]
  run cmd_download_podcast --limit off --tier analog
  [ "${status}" -eq 0 ]
  [[ -e "${MODELS_DIR}/comfy/onnx/kokoro-v1.0.onnx" ]]
  run cmd_download_dub --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"asr"* ]]
  [[ "${output}" == *"faster-whisper"* ]]
  run cmd_download_dub --limit off --tier asr
  [ "${status}" -eq 0 ]
  [[ -e "${MODELS_DIR}/comfy/onnx/silero_vad.onnx" || -e "${MODELS_DIR}/comfy/whisper/model.bin" ]]
  run install_dub_runtime_wheels
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"stack stopped"* || "${output}" == *"dub wheels"* ]]
  run check_dub_runtime_wheels
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"skipped"* || "${output}" == *"import"* ]]
  run grep -F -- '--no-deps' "${MANAGE_SH}"
  [ "${status}" -eq 0 ]
  run grep -F 'faster-whisper chatterbox-tts' "${MANAGE_SH}"
  [ "${status}" -ne 0 ]
  run cmd_download_music --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"turbo"* ]]
  [[ "${output}" == *"Does not run as part of download-models"* ]]
  run cmd_download_music --limit off --tier turbo
  [ "${status}" -eq 0 ]
  [[ -e "${MODELS_DIR}/comfy/checkpoints/ace_step_1.5_turbo_aio.safetensors" ]]
  tgt="$(readlink "${MODELS_DIR}/comfy/checkpoints/ace_step_1.5_turbo_aio.safetensors" || true)"
  [[ -z ${tgt} || ${tgt} != /* ]]
  tgt="$(readlink "${MODELS_DIR}/comfy/onnx/kokoro-v1.0.onnx" || true)"
  [[ -z ${tgt} || ${tgt} != /* ]]
  # Wipe comfy links only - cache hit + link_into_comfy should restore
  rm -f "${MODELS_DIR}/comfy/vae/flux2-vae.safetensors"
  run cmd_download_models
  [ "${status}" -eq 0 ]
  [[ -e "${MODELS_DIR}/comfy/vae/flux2-vae.safetensors" ]]
  # Gate fails when downloads fail and lab files are gone
  rm -rf "${MODELS_DIR}/comfy" \
    "${MODELS_DIR}/black-forest-labs__FLUX.2-klein-4b-fp8_fast" \
    "${MODELS_DIR}/Comfy-Org__z_image_turbo_te" \
    "${MODELS_DIR}/Comfy-Org__flux2-dev_vae" \
    "${MODELS_DIR}/Comfy-Org__Wan_2.2_ComfyUI_Repackaged_5b" \
    "${MODELS_DIR}/Lightricks__LTX-2.5_2.5"
  export LAB_MOCK_HF_DOWNLOAD=fail
  run cmd_download_models
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"incomplete"* || "${output}" == *"MISSING"* || "${output}" == *"failed"* ]]
  run cmd_download_limit status --json
  [ "${status}" -eq 0 ]
  export LAB_CONFIRM_TOKEN=DELETE
  run cmd_cleanup
  [ "${status}" -eq 0 ]
}

@test "download-pack proxies every subcommand and wraps only run" {
  export LAB_MOCK_HF_DOWNLOAD=1
  export DOWNLOAD_LIMIT=off
  run cmd_download_pack --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"download-pack run --pack"* ]]
  [[ "${output}" == *"config/model-packs.json"* ]]
  run cmd_download_pack list
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"rife"* ]]
  # A read-only subcommand must not pay for the bandwidth wrap. The wrap logs
  # every line it emits under [download-limit], so its absence is the proof.
  export DOWNLOAD_LIMIT=50
  run cmd_download_pack status --pack rife
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"rife"* ]]
  [[ "${output}" != *"[download-limit]"* ]]
  # A value that happens to spell a subcommand is not one, so the wrap stays off.
  run cmd_download_pack --pack run
  [[ "${output}" != *"[download-limit]"* ]]
  run cmd_download_pack run --pack rife
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"[download-limit]"* ]]
  [[ -e "${MODELS_DIR}/comfy/frame_interpolation/rife_v4.26.safetensors" ]]
  tgt="$(readlink "${MODELS_DIR}/comfy/frame_interpolation/rife_v4.26.safetensors" || true)"
  [[ -n ${tgt} && ${tgt} != /* ]]
  # A deferred pack is refused before any download starts.
  run cmd_download_pack run --pack stable-audio-3
  [ "${status}" -ne 0 ]
  # A capped pack needs an explicit accept.
  run cmd_download_pack run --pack ltx-layout
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"accept-license"* || "${output}" == *"capped"* ]]
  # An invalid DOWNLOAD_LIMIT is rejected with a clear message.
  export DOWNLOAD_LIMIT=banana
  run cmd_download_pack list
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"Invalid DOWNLOAD_LIMIT"* ]]
}

@test "download-models heals unwritable comfy layout and links lab weights" {
  export LAB_MOCK_HF_DOWNLOAD=1
  export DOWNLOAD_LIMIT=off
  mkdir -p "${MODELS_DIR}/comfy"
  chmod a-w "${MODELS_DIR}/comfy"
  unset LAB_NO_SUDO
  install_sudo_heal_mock
  run cmd_download_models
  chmod -R u+w "${MODELS_DIR}/comfy" 2>/dev/null || true
  [ "${status}" -eq 0 ]
  [[ -e "${MODELS_DIR}/comfy/diffusion_models/flux-2-klein-4b-fp8.safetensors" ]]
  [[ -e "${MODELS_DIR}/comfy/llm/Qwen3-4B-Instruct-2507-Q4_K_M.gguf" ]]
}

@test "install_dub_runtime_wheels splits ASR from chatterbox --no-deps" {
  touch "${TEST_TMP_DIR}/compose_running"
  : >"${TEST_TMP_DIR}/docker_calls.log"
  run install_dub_runtime_wheels
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"faster-whisper"* ]]
  [[ "${output}" == *"--no-deps"* || "$(cat "${TEST_TMP_DIR}/docker_calls.log")" == *"--no-deps"* ]]
  grep -q 'faster-whisper' "${TEST_TMP_DIR}/docker_calls.log"
  grep -q 'from llama_cpp import Llama' "${TEST_TMP_DIR}/docker_calls.log"
  grep -q -- '--no-deps' "${TEST_TMP_DIR}/docker_calls.log"
  grep -q -- '--force-reinstall' "${TEST_TMP_DIR}/docker_calls.log"
  grep -q 'resemble-ai/chatterbox' "${TEST_TMP_DIR}/docker_calls.log"
  grep -q 'setuptools<82' "${TEST_TMP_DIR}/docker_calls.log"
  run grep -F 'install_llama_cpp_runtime_wheel' "${MANAGE_SH}"
  [ "${status}" -eq 0 ]
  run grep -F 'comfy_volume_python' "${MANAGE_SH}"
  [ "${status}" -eq 0 ]
  run grep -F 'LLAMA_CPP_CPU_VERSION="0.3.38"' \
    "${REPO_ROOT}/docker/install-comfy/llama-cpp-cpu.sh"
  [ "${status}" -eq 0 ]
  run grep -F 'llama-cpp-python==' \
    "${REPO_ROOT}/docker/install-comfy/llama-cpp-cpu.sh"
  [ "${status}" -eq 0 ]
  if grep -E 'cu11|cu12|cu13' "${TEST_TMP_DIR}/docker_calls.log"; then
    return 1
  fi
  run chatterbox_tts_zip_url
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"resemble-ai/chatterbox/archive"* ]]
  if grep -E 'faster-whisper chatterbox-tts' "${TEST_TMP_DIR}/docker_calls.log"; then
    return 1
  fi
  run check_dub_runtime_wheels
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"WhisperModel"* || "${output}" == *"import"* ]]
}

@test "install_qwen3tts_runtime_wheel extras then --no-deps" {
  touch "${TEST_TMP_DIR}/compose_running"
  : >"${TEST_TMP_DIR}/docker_calls.log"
  run install_qwen3tts_runtime_wheel
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"qwen-tts"* || "$(cat "${TEST_TMP_DIR}/docker_calls.log")" == *"qwen-tts"* ]]
  grep -q 'einops' "${TEST_TMP_DIR}/docker_calls.log"
  grep -q 'soundfile' "${TEST_TMP_DIR}/docker_calls.log"
  grep -q -- '--no-deps' "${TEST_TMP_DIR}/docker_calls.log"
  grep -q 'qwen-tts' "${TEST_TMP_DIR}/docker_calls.log"
  if grep -E 'transformers==4.57.3' "${TEST_TMP_DIR}/docker_calls.log"; then
    return 1
  fi
  run grep -F 'install_qwen3tts_runtime_wheel' "${MANAGE_SH}"
  [ "${status}" -eq 0 ]
  run qwen_tts_wheel
  [ "${output}" = "qwen-tts" ]
}

@test "doctor warns when comfy layout is not writable" {
  mkdir -p "${MODELS_DIR}/comfy"
  chmod a-w "${MODELS_DIR}/comfy"
  run cmd_doctor
  chmod u+w "${MODELS_DIR}/comfy" 2>/dev/null || true
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"not writable"* ]]
  [[ "${output}" == *"sudo-heal"* ]]
}

@test "doctor warns when COMFY_OUTPUT_DIR nested layout is not writable" {
  mkdir -p "${COMFY_OUTPUT_DIR}/comfy-user/default/workflows/_user"
  chmod a-w "${COMFY_OUTPUT_DIR}/comfy-user/default/workflows/_user"
  run cmd_doctor
  chmod -R u+w "${COMFY_OUTPUT_DIR}/comfy-user" 2>/dev/null || true
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"not writable"* ]]
  [[ "${output}" == *"sudo-heal"* ]]
}

@test "download-models --limit accepts manual Mbps and overrides env" {
  export LAB_MOCK_HF_DOWNLOAD=1
  export DOWNLOAD_LIMIT=auto

  run cmd_download_models --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--limit"* ]]
  [[ "${output}" == *"Mbps"* ]]

  run cmd_help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--limit"* ]]

  run cmd_download_models --limit
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"limit"* ]]

  run cmd_download_models --limit nope
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"Invalid"* || "${output}" == *"invalid"* || "${output}" == *"limit"* ]]

  run cmd_download_models --limit=-1
  [ "${status}" -ne 0 ]

  run cmd_download_models --limit off
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"DOWNLOAD_LIMIT=off"* || "${output}" == *"saturating"* ]]
  [[ "${output}" == *"lab workflow weights ready"* || "${output}" == *"lab model ok"* ]]

  export DOWNLOAD_LIMIT=auto
  run cmd_download_models --limit 40
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"lab workflow weights ready"* || "${output}" == *"lab model ok"* ]]
}

@test "reset-hf-partials and download-models --drop-incomplete" {
  export LAB_MOCK_HF_DOWNLOAD=1
  mkdir -p "${MODELS_DIR}/.cache/huggingface/download"
  : >"${MODELS_DIR}/.cache/huggingface/download/blob.incomplete"
  : >"${MODELS_DIR}/keep.safetensors"

  run cmd_reset_hf_partials --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"incomplete"* ]]

  export LAB_MOCK_HF_RUNNING=1
  run cmd_reset_hf_partials --yes
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"still running"* ]]
  [[ -f "${MODELS_DIR}/.cache/huggingface/download/blob.incomplete" ]]
  unset LAB_MOCK_HF_RUNNING

  run cmd_reset_hf_partials --yes
  [ "${status}" -eq 0 ]
  [[ ! -f "${MODELS_DIR}/.cache/huggingface/download/blob.incomplete" ]]
  [[ -f "${MODELS_DIR}/keep.safetensors" ]]

  : >"${MODELS_DIR}/.cache/huggingface/download/blob.incomplete"
  run cmd_download_models --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--drop-incomplete"* ]]
  run cmd_help
  [[ "${output}" == *"reset-hf-partials"* ]]

  export DOWNLOAD_LIMIT=off
  run cmd_download_models --drop-incomplete
  [ "${status}" -eq 0 ]
  [[ ! -f "${MODELS_DIR}/.cache/huggingface/download/blob.incomplete" ]]
  [[ "${output}" == *"drop"* || "${output}" == *"incomplete"* || "${output}" == *"lab workflow weights ready"* ]]
}

@test "manage: cmd_update_stack delegates to the utility and prints its usage" {
  local util="${REPO_ROOT}/scripts/utilities/update-stack.sh"
  [ -x "${util}" ]
  run cmd_update_stack --help
  [ "${status}" -eq 0 ]
  # The usage must state the rule that matters: the lane follows the branch.
  [[ "${output}" == *"usage: update-stack"* ]]
  [[ "${output}" == *"from the branch currently checked out"* ]]
  [[ "${output}" == *"--dry-run"* ]]
  [[ "${output}" == *"--allow-dirty"* ]]
  [[ "${output}" == *"another lane"* ]]
}

@test "manage: help advertises update-stack next to restart" {
  run cmd_help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"update-stack"* ]]
  [[ "${output}" == *"Redeploy from the checked-out branch"* ]]
}

@test "manage: REPO_ROOT is the checkout while SCRIPT_DIR is the exec'd tree" {
  run bash -c "unset REPO_ROOT BUILD_WORKSPACE_DIRECTORY; source '${MANAGE_SH}'; \
printf 'REPO_ROOT=%s\nSCRIPT_DIR=%s\n' \"\${REPO_ROOT}\" \"\${SCRIPT_DIR}\""
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"REPO_ROOT=${REPO_ROOT}"* ]]
  [[ "${output}" == *"SCRIPT_DIR=${REPO_ROOT}/scripts"* ]]
  [[ -f ${REPO_ROOT}/MODULE.bazel ]]
}

@test "manage: REPO_ROOT comes from bazel_checkout_root and lib from SCRIPT_DIR" {
  run grep -F 'REPO_ROOT="$(bazel_checkout_root)"' "${MANAGE_SH}"
  [ "${status}" -eq 0 ]
  run grep -F 'source "${SCRIPT_DIR}/lib/common.sh"' "${MANAGE_SH}"
  [ "${status}" -eq 0 ]
  run grep -F 'REPO_ROOT="$(cd "${SCRIPT_DIR}/..' "${MANAGE_SH}"
  [ "${status}" -ne 0 ]
}

@test "manage: doctor prints the compose file from the checkout" {
  run bash "${MANAGE_SH}" doctor
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"compose file: ${REPO_ROOT}/docker/docker-compose.yml"* ]]
  [[ "${output}" != *"bazel-out"* ]]
}

# ---------------------------------------------------------------------------
# report-bug: the CLI / bazelisk bug handoff (scripts/lib/bug_report.sh)
# ---------------------------------------------------------------------------

@test "report-bug prints the markdown template on stdout only" {
  export EZ_BUG_REPORT_DIR="${TEST_TMP_DIR}/reports"
  run bash -c "'${MANAGE_SH}' report-bug --surface bazel \
    --command 'bazelisk test //:validate' --exit 1 2>/dev/null"
  [ "${status}" -eq 0 ]
  [[ "${output}" == '## What happened'* ]]
  [[ "${output}" == *'## Environment'* ]]
  [[ "${output}" == *'bazelisk test //:validate'* ]]
  [[ "${output}" != *'[ez-comfy][BUG]'* ]]
}

@test "report-bug names the saved template and the prefilled URL on stderr" {
  export EZ_BUG_REPORT_DIR="${TEST_TMP_DIR}/reports"
  run bash -c "'${MANAGE_SH}' report-bug --surface cli \
    --command 'manage.sh start' --exit 1 2>&1 >/dev/null"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'[ez-comfy][BUG] Template saved:'* ]]
  [[ "${output}" == *'Open on GitHub: https://github.com/'*'/issues/new?'* ]]
  run bash -c "find '${TEST_TMP_DIR}/reports' -name '*.md' -type f | wc -l"
  [ "${output}" = "1" ]
}

@test "report-bug puts --title in the URL and the saved file name" {
  export EZ_BUG_REPORT_DIR="${TEST_TMP_DIR}/reports"
  run bash -c "'${MANAGE_SH}' report-bug --title 'Disk wizard divides by zero' 2>&1 >/dev/null"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'Disk+wizard+divides+by+zero'* ]]
  [[ "${output}" == *'disk-wizard-divides-by-zero.md'* ]]
}

@test "report-bug rejects a bad flag, a non-numeric exit, and an unreadable log" {
  run bash "${MANAGE_SH}" report-bug --bogus
  [ "${status}" -eq 2 ]
  run bash "${MANAGE_SH}" report-bug --exit not-a-number
  [ "${status}" -eq 2 ]
  run bash "${MANAGE_SH}" report-bug --log "${TEST_TMP_DIR}/missing.log"
  [ "${status}" -eq 2 ]
}

@test "report-bug attaches a log tail when one is given" {
  export EZ_BUG_REPORT_DIR="${TEST_TMP_DIR}/reports"
  printf 'boom line\n' > "${TEST_TMP_DIR}/gate.log"
  run bash -c "'${MANAGE_SH}' report-bug --log '${TEST_TMP_DIR}/gate.log' 2>/dev/null"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'## Command output'* ]]
  [[ "${output}" == *'boom line'* ]]
}

@test "a failing verb stays quiet when stderr is not a terminal" {
  run bash -c "'${MANAGE_SH}' download-models --limit bogus 2>&1"
  [ "${status}" -ne 0 ]
  [[ "${output}" != *'[ez-comfy][BUG]'* ]]
}

@test "EZ_BUG_HINT=1 forces the hint even with stderr redirected" {
  export EZ_BUG_REPORT_DIR="${TEST_TMP_DIR}/reports"
  run bash -c "EZ_BUG_HINT=1 '${MANAGE_SH}' download-models --limit bogus 2>&1"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *'[ez-comfy][BUG] Template saved:'* ]]
  [[ "${output}" == *'Re-file it: bazelisk run //:manage -- report-bug'* ]]
}

@test "an unknown verb exits 1 without offering a bug template" {
  run bash -c "EZ_BUG_HINT=1 '${MANAGE_SH}' no-such-verb 2>&1"
  [ "${status}" -eq 1 ]
  [[ "${output}" != *'[ez-comfy][BUG]'* ]]
}

@test "the banned H3 refusal exits 1 without offering a bug template" {
  run bash -c "EZ_BUG_HINT=1 '${MANAGE_SH}' download-h3 2>&1"
  [ "${status}" -eq 1 ]
  [[ "${output}" != *'[ez-comfy][BUG]'* ]]
}

@test "cmd_report_bug is a callable function, not only a dispatcher arm" {
  export EZ_BUG_REPORT_DIR="${TEST_TMP_DIR}/fn-reports"
  run bash -c "source '${MANAGE_SH}'; cmd_report_bug --surface tui --title 'TUI paint threw' --exit 3 2>&1 >/dev/null"
  [ "$status" -eq 0 ]
  local saved
  saved="$(printf '%s\n' "${output}" | sed -n 's/.*Template saved: //p' | head -n 1)"
  [ -n "${saved}" ]
  [ -f "${saved}" ]
  [[ "${saved}" == "${EZ_BUG_REPORT_DIR}/"* ]]
  run cat "${saved}"
  [[ ${output} == *'exited with status 3'* ]]
  [[ ${output} == *'## Environment'* ]]
}

@test "the CLI handoff is wired to the verb and the EXIT trap" {
  grep -qE '^cmd_report_bug\(\)' "${MANAGE_SH}"
  grep -qE '^_ez_cli_exit_trap\(\)' "${MANAGE_SH}"
  grep -qF 'report-bug) cmd_report_bug "$@" ;;' "${MANAGE_SH}"
  grep -qF "trap '_ez_cli_exit_trap \$?' EXIT" "${MANAGE_SH}"
}

@test "_ez_cli_exit_trap hints once for a failing status and never for zero" {
  export EZ_BUG_REPORT_DIR="${TEST_TMP_DIR}/trap-reports"
  run bash -c "source '${MANAGE_SH}'; EZ_BUG_HINT=1; unset EZ_BUG_HINT_SHOWN; EZ_CLI_COMMAND='manage.sh start'; _ez_cli_exit_trap 4; printf 'rc=%s shown=%s\n' \"\$?\" \"\${EZ_BUG_HINT_SHOWN}\" 2>&1"
  [[ ${output} == *'[ez-comfy][BUG] Template saved:'* ]]
  [[ ${output} == *'--surface cli'* ]]
  [[ ${output} == *'--exit 4'* ]]
  [[ ${output} == *'shown=1'* ]]
  local saved
  saved="$(printf '%s\n' "${output}" | sed -n 's/.*Template saved: //p' | head -n 1)"
  [ -f "${saved}" ]
  run cat "${saved}"
  [[ ${output} == *'manage.sh start'* ]]
  [[ ${output} == *'exited with status 4'* ]]

  run bash -c "source '${MANAGE_SH}'; EZ_BUG_HINT=1; unset EZ_BUG_HINT_SHOWN; _ez_cli_exit_trap 0; printf 'shown=[%s]\n' \"\${EZ_BUG_HINT_SHOWN:-}\" 2>&1"
  [[ ${output} != *'[ez-comfy][BUG]'* ]]
  [[ ${output} == *'shown=[]'* ]]
}
