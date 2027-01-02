#!/usr/bin/env bats
#
# ## lib_unit.bats
#
# Purpose:
#   Unit-test every public function in scripts/lib/*.sh by direct call (strict
#   coverage inventory requires function names under tests/).
#
# Hermetic:
#   Uses test_helper mocks; no GPU, sudo, or network required.
#
# Style:
#   BATS suite; shell fragments follow Google Shell Style Guide practices
#   (quoted expansions, [[ ]], 2-space indent via shfmt where applicable).
#

load 'test_helper'

setup() {
  setup_repo_env
  install_docker_mocks
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/paths.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/common.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/safety.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/compose.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/blender_host.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/films.sh"
}

teardown() {
  teardown_repo_env
}

@test "paths: lab_script_dir lab_repo_root lab_compose_file lab_models_dir" {
  run lab_script_dir 0
  [ "${status}" -eq 0 ]
  run lab_repo_root
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"ez-comfy-stack"* ]]
  run lab_compose_file
  [[ "${output}" == *"docker-compose.yml"* ]]
  run lab_models_dir
  [ "${status}" -eq 0 ]
  run lab_comfy_output_dir
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"comfy-output"* ]]
}

@test "common: doctor_next_step_hint for docker group vs missing CLI" {
  run doctor_next_step_hint 1
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"newgrp docker"* ]]
  [[ "${output}" != *"setup --install-docker"* ]]
  run doctor_next_step_hint 2
  [[ "${output}" == *"systemctl start docker"* ]]
  run doctor_next_step_hint 3
  [[ "${output}" == *"setup --install-docker"* ]]
  run doctor_next_step_hint 0
  [[ "${output}" == *"setup --install-docker"* ]]
}

@test "common: lab_expected_model_relpaths and check_lab_models_ready" {
  run lab_expected_model_relpaths
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"flux-2-klein-4b-fp8.safetensors"* ]]
  [[ "${output}" == *"qwen_3_4b.safetensors"* ]]
  [[ "${output}" == *"wan2.2_ti2v_5B_fp16.safetensors"* ]]
  [[ "${output}" == *"ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors"* ]]
  [[ "${output}" == *"flux2-vae.safetensors"* ]]
  [[ "${output}" == *"ltx-2.5-video-vae-bf16.safetensors"* ]]

  local root="${TEST_TMP_DIR}/lab_models_root"
  mkdir -p "${root}/comfy"
  run check_lab_models_ready "${root}"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"MISSING"* || "${output}" == *"Missing"* ]]

  while IFS= read -r rel; do
    [[ -z ${rel} ]] && continue
    mkdir -p "${root}/comfy/$(dirname "${rel}")"
    : >"${root}/comfy/${rel}"
  done < <(lab_expected_model_relpaths)
  run check_lab_models_ready "${root}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"all expected"* || "${output}" == *"lab model ok"* ]]
}

@test "common: refuse_minimax_h3 names US exclusion" {
  run refuse_minimax_h3
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"US Excluded Territory"* ]]
  [[ "${output}" == *"docs/licenses.md"* ]]
}

@test "common: warn_banned_minimax_weights flags leftover files" {
  local root="${TEST_TMP_DIR}/models"
  mkdir -p "${root}/comfy/diffusion_models"
  run warn_banned_minimax_weights "${root}"
  [ "${status}" -eq 0 ]
  [[ "${output}" != *"banned MiniMax"* ]]
  : >"${root}/comfy/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors"
  run warn_banned_minimax_weights "${root}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"banned MiniMax"* ]]
  [[ "${output}" == *"minimax_h3_fl2va"* ]]
}

@test "common: ln_sfn_relative creates resolvable relative symlink" {
  local base="${TEST_TMP_DIR}/ln_rel"
  local target="${base}/tier/split_files/vae/flux2-vae.safetensors"
  local link="${base}/comfy/vae/flux2-vae.safetensors"
  mkdir -p "$(dirname "${target}")"
  echo weight >"${target}"
  run ln_sfn_relative "${target}" "${link}"
  [ "${status}" -eq 0 ]
  [[ -L ${link} ]]
  [[ -e ${link} ]]
  local tgt
  tgt="$(readlink "${link}")"
  [[ ${tgt} != /* ]]
  [[ ${tgt} == *"flux2-vae.safetensors"* ]]
  [[ "$(cat "${link}")" == "weight" ]]
}

@test "common: ln_sfn_relative is idempotent when dest is already usable" {
  local base="${TEST_TMP_DIR}/ln_idem"
  local target="${base}/snap/Qwen.gguf"
  local linkdir="${base}/comfy/llm"
  local link="${linkdir}/Qwen.gguf"
  mkdir -p "$(dirname "${target}")" "${linkdir}"
  echo gguf >"${target}"
  run ln_sfn_relative "${target}" "${link}"
  [ "${status}" -eq 0 ]
  [[ -L ${link} ]]
  install_mock_bin ln 'echo called >>"${TEST_TMP_DIR}/ln_calls.log"; echo "ln: Permission denied" >&2; exit 1'
  run ln_sfn_relative "${target}" "${link}"
  [ "${status}" -eq 0 ]
  [[ ! -f ${TEST_TMP_DIR}/ln_calls.log ]]

  rm -f "${link}"
  echo gguf >"${link}"
  run ln_sfn_relative "${target}" "${link}"
  [ "${status}" -eq 0 ]
  [[ -f ${link} && ! -L ${link} ]]
}

@test "common: ln_sfn_relative fails closed on absolute or missing dest when ln fails" {
  local base="${TEST_TMP_DIR}/ln_fail"
  local target="${base}/snap/Qwen.gguf"
  local linkdir="${base}/comfy/llm"
  local link="${linkdir}/Qwen.gguf"
  mkdir -p "$(dirname "${target}")" "${linkdir}"
  echo gguf >"${target}"
  /bin/ln -sfn "${target}" "${link}"
  [[ -L ${link} ]]
  install_mock_bin ln 'echo "ln: Permission denied" >&2; exit 1'
  run ln_sfn_relative "${target}" "${link}"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"Permission denied"* || "${output}" == *"ln_sfn_relative"* ]]

  rm -f "${link}"
  run ln_sfn_relative "${target}" "${link}"
  [ "${status}" -ne 0 ]
}

@test "common: check_lab_models_ready rejects broken symlinks" {
  local root="${TEST_TMP_DIR}/lab_broken"
  while IFS= read -r rel; do
    [[ -z ${rel} ]] && continue
    mkdir -p "${root}/comfy/$(dirname "${rel}")"
    if [[ ${rel} == "vae/flux2-vae.safetensors" ]]; then
      ln -sfn "/nonexistent/path/flux2-vae.safetensors" "${root}/comfy/${rel}"
    else
      echo ok >"${root}/comfy/${rel}"
    fi
  done < <(lab_expected_model_relpaths)
  run check_lab_models_ready "${root}"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"BROKEN"* || "${output}" == *"MISSING"* || "${output}" == *"Missing"* ]]
}

@test "common: check_lab_models_ready warns on absolute symlinks" {
  local root="${TEST_TMP_DIR}/lab_abs"
  local real="${root}/real/flux2-vae.safetensors"
  mkdir -p "$(dirname "${real}")"
  echo vae >"${real}"
  while IFS= read -r rel; do
    [[ -z ${rel} ]] && continue
    mkdir -p "${root}/comfy/$(dirname "${rel}")"
    if [[ ${rel} == "vae/flux2-vae.safetensors" ]]; then
      ln -sfn "${real}" "${root}/comfy/${rel}"
    else
      echo ok >"${root}/comfy/${rel}"
    fi
  done < <(lab_expected_model_relpaths)
  run check_lab_models_ready "${root}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"absolute symlink"* || "${output}" == *"container-fragile"* ]]
}

@test "shellcheck clean on scripts/lib/common.sh (SC2317/SC2015 regression)" {
  if ! command -v shellcheck >/dev/null 2>&1; then
    skip "shellcheck not installed"
  fi
  run shellcheck -x "${REPO_ROOT}/scripts/lib/common.sh"
  [ "${status}" -eq 0 ]
}

@test "common: log warn err die load_dotenv require_cmd docker models helpers" {
  run log "hi"
  [ "${status}" -eq 0 ]
  run warn "w"
  [ "${status}" -eq 0 ]
  run err "e"
  [ "${status}" -eq 0 ]
  run die "boom"
  [ "${status}" -eq 1 ]
  run load_dotenv "${TEST_TMP_DIR}"
  [ "${status}" -eq 0 ]
  echo 'FOO_FROM_ENV=1' >"${TEST_TMP_DIR}/.env"
  unset FOO_FROM_ENV
  run load_dotenv "${TEST_TMP_DIR}"
  [ "${status}" -eq 0 ]
  # load_dotenv runs in a subshell under `run` - call directly for export effect
  load_dotenv "${TEST_TMP_DIR}"
  [ "${FOO_FROM_ENV}" = "1" ]
  export PRESET_VAR=keep
  echo 'PRESET_VAR=fromenv' >>"${TEST_TMP_DIR}/.env"
  load_dotenv "${TEST_TMP_DIR}"
  [ "${PRESET_VAR}" = "keep" ]
  run require_cmd bash
  [ "${status}" -eq 0 ]
  run require_cmd definitely-not-a-real-cmd-xyz
  [ "${status}" -ne 0 ]

  run find_docker_bin
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"docker"* ]]
  run resolve_docker_on_path
  [ "${status}" -eq 0 ]
  run print_docker_install_hints
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"install-docker"* ]]
  run docker_cli_ok
  [ "${status}" -eq 0 ]
  run docker_daemon_status
  [ "${status}" -eq 0 ]
  run check_docker_preflight
  [ "${status}" -eq 0 ]
  export SETUP_YES=1
  run confirm_docker_install 1
  [ "${status}" -eq 0 ]
  unset SETUP_YES
  export LAB_MOCK_DOCKER_INSTALL=1
  export LAB_MOCK_DOCKER_BIN_DIR="${TEST_TMP_DIR}/docker_install_bin"
  # Hide real mock docker temporarily
  run install_docker_engine
  [ "${status}" -eq 0 ]
  [[ -x "${LAB_MOCK_DOCKER_BIN_DIR}/docker" ]]
  unset LAB_MOCK_DOCKER_INSTALL

  run ensure_models_dir "${TEST_TMP_DIR}/models"
  [ "${status}" -eq 0 ]
  run ensure_models_dir "${TEST_TMP_DIR}/new_models_tree"
  [ "${status}" -eq 0 ]
  [ -d "${TEST_TMP_DIR}/new_models_tree" ]
  local ro
  ro="${TEST_TMP_DIR}/ro_parent"
  mkdir -p "${ro}"
  chmod 555 "${ro}"
  run ensure_models_dir "${ro}/blocked"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"not writable"* ]]
  [[ "${output}" == *"manage.sh setup"* ]]
  export LAB_NO_SUDO=1
  run prepare_models_dir "${ro}/blocked"
  [ "${status}" -ne 0 ]
  run prepare_models_dir "${TEST_TMP_DIR}/prepared_models"
  [ "${status}" -eq 0 ]
  [ -d "${TEST_TMP_DIR}/prepared_models" ]
  run ensure_comfy_output_dir "${TEST_TMP_DIR}/comfy-out-ok"
  [ "${status}" -eq 0 ]
  [ -d "${TEST_TMP_DIR}/comfy-out-ok" ]
  [ -d "${TEST_TMP_DIR}/comfy-out-ok/input" ]
  [ -d "${TEST_TMP_DIR}/comfy-out-ok/custom-nodes-user" ]
  [ -d "${TEST_TMP_DIR}/comfy-out-ok/comfy-user/default/workflows" ]
  [ -d "${TEST_TMP_DIR}/comfy-out-ok/comfy-user/default/workflows/_user" ]
  [ -d "${TEST_TMP_DIR}/comfy-out-ok/comfy-user/default/workflows/_user/_rescued" ]
  run lab_comfy_output_layout_dirs
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"custom-nodes-user"* ]]
  [[ "${output}" == *"comfy-user/default/workflows/_user/_rescued"* ]]
  run ensure_writable_host_dir COMFY_OUTPUT_DIR "${TEST_TMP_DIR}/comfy-out-ok"
  [ "${status}" -eq 0 ]
  run prepare_comfy_output_dir "${TEST_TMP_DIR}/prepared_output"
  [ "${status}" -eq 0 ]
  [ -d "${TEST_TMP_DIR}/prepared_output" ]
  [ -d "${TEST_TMP_DIR}/prepared_output/comfy-user/default/workflows/_user/_rescued" ]
  run prepare_writable_host_dir COMFY_OUTPUT_DIR "${TEST_TMP_DIR}/prepared_output2"
  [ "${status}" -eq 0 ]
  [ -d "${TEST_TMP_DIR}/prepared_output2" ]
  chmod 755 "${ro}"

  run lab_comfy_layout_subdirs
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"diffusion_models"* ]]
  [[ "${output}" == *"text_encoders"* ]]
  [[ "${output}" == *"vae"* ]]
  [[ "${output}" == *"llm"* ]]
  run prepare_comfy_layout "${TEST_TMP_DIR}/layout_models"
  [ "${status}" -eq 0 ]
  [ -d "${TEST_TMP_DIR}/layout_models/comfy/diffusion_models" ]
  [ -d "${TEST_TMP_DIR}/layout_models/comfy/llm" ]
  [ -w "${TEST_TMP_DIR}/layout_models/comfy/diffusion_models" ]
  run warn_unwritable_comfy_layout "${TEST_TMP_DIR}/layout_models"
  [ "${status}" -eq 0 ]
  mkdir -p "${TEST_TMP_DIR}/layout_blocked/comfy"
  chmod a-w "${TEST_TMP_DIR}/layout_blocked/comfy"
  export LAB_NO_SUDO=1
  run prepare_comfy_layout "${TEST_TMP_DIR}/layout_blocked"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"not writable"* ]]
  run warn_unwritable_comfy_layout "${TEST_TMP_DIR}/layout_blocked"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"not writable"* ]]
  [[ "${output}" == *"sudo-heal"* ]]
  chmod u+w "${TEST_TMP_DIR}/layout_blocked/comfy"
  unset LAB_NO_SUDO

  local out_blocked out_user
  out_blocked="${TEST_TMP_DIR}/out_layout_blocked"
  mkdir -p "${out_blocked}/comfy-user/default/workflows/_user"
  chmod a-w "${out_blocked}/comfy-user/default/workflows/_user"
  export LAB_NO_SUDO=1
  run ensure_comfy_output_dir "${out_blocked}"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"not writable"* ]]
  [[ "${output}" == *"manage.sh setup"* ]]
  [[ "${output}" != *"cannot create directory"* ]]
  run prepare_comfy_output_dir "${out_blocked}"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"not writable"* ]]
  run warn_unwritable_comfy_output_layout "${out_blocked}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"not writable"* ]]
  [[ "${output}" == *"sudo-heal"* ]]
  chmod u+w "${out_blocked}/comfy-user/default/workflows/_user"
  unset LAB_NO_SUDO
  out_user="${TEST_TMP_DIR}/out_layout_heal/comfy-user/default/workflows/_user"
  mkdir -p "${out_user}"
  chmod a-w "${out_user}"
  install_sudo_heal_mock
  run prepare_comfy_output_dir "${TEST_TMP_DIR}/out_layout_heal"
  [ "${status}" -eq 0 ]
  [ -d "${out_user}/_rescued" ]
  [ -w "${out_user}" ]
  [ -w "${out_user}/_rescued" ]

  mkdir -p "${TEST_TMP_DIR}/layout_heal/comfy"
  chmod a-w "${TEST_TMP_DIR}/layout_heal/comfy"
  install_sudo_heal_mock
  run prepare_comfy_layout "${TEST_TMP_DIR}/layout_heal"
  [ "${status}" -eq 0 ]
  [ -w "${TEST_TMP_DIR}/layout_heal/comfy" ]
  [ -w "${TEST_TMP_DIR}/layout_heal/comfy/diffusion_models" ]

  mkdir -p "${TEST_TMP_DIR}/layout_child/comfy/diffusion_models"
  chmod a-w "${TEST_TMP_DIR}/layout_child/comfy/diffusion_models"
  export LAB_NO_SUDO=1
  run prepare_writable_layout_dir "${TEST_TMP_DIR}/layout_child/comfy/diffusion_models"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"not writable"* ]]
  unset LAB_NO_SUDO
  install_sudo_heal_mock
  run prepare_comfy_layout "${TEST_TMP_DIR}/layout_child"
  [ "${status}" -eq 0 ]
  [ -w "${TEST_TMP_DIR}/layout_child/comfy/diffusion_models" ]

  local child_target="${TEST_TMP_DIR}/layout_link/snap/weight.safetensors"
  local child_link="${TEST_TMP_DIR}/layout_link/comfy/diffusion_models/weight.safetensors"
  mkdir -p "$(dirname "${child_target}")" "${TEST_TMP_DIR}/layout_link/comfy/diffusion_models"
  echo w >"${child_target}"
  chmod a-w "${TEST_TMP_DIR}/layout_link/comfy/diffusion_models"
  unset LAB_NO_SUDO
  install_sudo_heal_mock
  run ln_sfn_relative "${child_target}" "${child_link}"
  [ "${status}" -eq 0 ]
  [[ -L ${child_link} ]]
  export LAB_NO_SUDO=1

  run run_with_signal_forwarding true
  [ "${status}" -eq 0 ]
  run run_with_signal_forwarding bash -c 'exit 3'
  [ "${status}" -eq 3 ]
  run kill_pid_tree ""
  [ "${status}" -eq 0 ]

  install_hf_mock
  run check_hf_cli
  [ "${status}" -eq 0 ]

  local lock_root
  lock_root="${TEST_TMP_DIR}/lock_models"
  mkdir -p "${lock_root}/.cache/huggingface/download"
  : >"${lock_root}/.cache/huggingface/download/foo.safetensors.lock"
  : >"${lock_root}/bar.lock"
  run clear_stale_hf_locks "${lock_root}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"Removed"* || "${output}" == *"lock"* || "${output}" == *"clean"* ]]
  [[ ! -f "${lock_root}/.cache/huggingface/download/foo.safetensors.lock" ]]
  [[ ! -f "${lock_root}/bar.lock" ]]
  # locks_only path still removes unheld locks
  : >"${lock_root}/mid.lock"
  run clear_stale_hf_locks "${lock_root}" "locks_only"
  [ "${status}" -eq 0 ]
  [[ ! -f "${lock_root}/mid.lock" ]]
  run _hf_pid_is_protected "$$"
  [ "${status}" -eq 0 ]
  export HF_LOCK_CLEAR=0
  : >"${lock_root}/skip.lock"
  run clear_stale_hf_locks "${lock_root}"
  [ "${status}" -eq 0 ]
  [[ -f "${lock_root}/skip.lock" ]]
  unset HF_LOCK_CLEAR
  rm -f "${lock_root}/skip.lock"
  : >"${lock_root}/force.lock"
  export HF_LOCK_CLEAR_FORCE=1
  run clear_stale_hf_locks "${lock_root}"
  [ "${status}" -eq 0 ]
  [[ ! -f "${lock_root}/force.lock" ]]
  unset HF_LOCK_CLEAR_FORCE

  unset LAB_MOCK_HF_DOWNLOAD
  : >"${TEST_TMP_DIR}/hf_calls.log"
  run hf_download "org/model" --local-dir "${TEST_TMP_DIR}/hf_out"
  [ "${status}" -eq 0 ]
  grep -q '^hf download' "${TEST_TMP_DIR}/hf_calls.log"
  ! grep -q '^huggingface-cli download' "${TEST_TMP_DIR}/hf_calls.log"
  export LAB_MOCK_HF_DOWNLOAD=1
  run hf_download "org/m" --local-dir "${TEST_TMP_DIR}/mock_out"
  [ "${status}" -eq 0 ]
  [[ -f "${TEST_TMP_DIR}/mock_out/.mock" ]]
  export LAB_MOCK_HF_DOWNLOAD=fail
  run hf_download "org/m" --local-dir "${TEST_TMP_DIR}/mock_fail"
  [ "${status}" -ne 0 ]
  export LAB_MOCK_HF_DOWNLOAD=fail-gated
  run hf_download "black-forest-labs/FLUX.2-klein-9b-nvfp4" --local-dir "${TEST_TMP_DIR}/gated"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"gated"* || "${output}" == *"Gated"* || "${output}" == *"Agree"* ]]
  [[ "${output}" == *"black-forest-labs/FLUX.2-klein-9b-nvfp4"* ]]
  [[ "${output}" != *"Traceback"* ]]
  export LAB_MOCK_HF_DOWNLOAD=fail-auth
  run hf_download "org/private" --local-dir "${TEST_TMP_DIR}/auth"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"HF_TOKEN"* || "${output}" == *"auth"* || "${output}" == *"token"* ]]
  export LAB_MOCK_HF_IDENTITY=spark-test-user
  run explain_hf_download_error "GatedRepoError not in the authorized list https://huggingface.co/org/model/resolve/x" "org/model"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"Agree"* ]]
  [[ "${output}" == *"spark-test-user"* ]]
  unset LAB_MOCK_HF_IDENTITY
  run hf_auth_identity
  [ "${status}" -eq 0 ]
  export LAB_DEBUG=1
  run explain_hf_download_error "some obscure failure line1
line2
line3" "org/x"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"raw hf download log"* || "${output}" == *"obscure"* ]]
  unset LAB_DEBUG
  unset LAB_MOCK_HF_DOWNLOAD
}

@test "common: hf_download hides Traceback and passes --token" {
  unset LAB_MOCK_HF_DOWNLOAD
  export HF_PROGRESS=0
  unset HF_DOWNLOAD_MAX_WORKERS
  export HF_TOKEN="hf_testsecret"
  export LAB_MOCK_HF_IDENTITY="alice"
  : >"${TEST_TMP_DIR}/hf_calls.log"
  install_mock_bin hf '
if [[ " $* " == *" --help "* ]] || [[ ${2:-} == "--help" ]]; then
  echo "Usage: hf download"
  echo "  --token TEXT"
  echo "  --max-workers INT"
  echo "  --local-dir PATH"
  exit 0
fi
if [[ ${1:-} == "auth" && ${2:-} == "whoami" ]]; then
  echo "user: alice"
  exit 0
fi
echo "hf $*" >>"${TEST_TMP_DIR}/hf_calls.log"
echo "Traceback (most recent call last):" >&2
echo "huggingface_hub.errors.GatedRepoError: Cannot access gated repo" >&2
echo "Access to model Lightricks/LTX-2.5 is restricted and you are not in the authorized list." >&2
exit 1
'
  run hf_download "Lightricks/LTX-2.5" --local-dir "${TEST_TMP_DIR}/ltx_gated"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"gated"* || "${output}" == *"Gated"* || "${output}" == *"Agree"* ]]
  [[ "${output}" == *"alice"* ]]
  [[ "${output}" != *"Traceback"* ]]
  [[ "${output}" != *"hf_testsecret"* ]]
  grep -q -- '--token' "${TEST_TMP_DIR}/hf_calls.log"
  grep -q 'hf_testsecret' "${TEST_TMP_DIR}/hf_calls.log"
  export LAB_DEBUG=1
  run hf_download "Lightricks/LTX-2.5" --local-dir "${TEST_TMP_DIR}/ltx_gated2"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"raw hf download log"* || "${output}" == *"GatedRepoError"* ]]
  unset LAB_DEBUG
  unset HF_TOKEN
  unset LAB_MOCK_HF_IDENTITY
}

#######################################
# Isolate HOME/PATH so host pipx hf does not leak into CLI discovery tests.
# Globals:
#   TEST_TMP_DIR, PATH, HOME
# Arguments:
#   None
# Returns:
#   0, or skips when a host hf remains on the stripped PATH
#######################################
isolate_hf_cli_env() {
  export HOME="${TEST_TMP_DIR}/hf_home"
  mkdir -p "${HOME}"
  rm -f "${TEST_TMP_DIR}/bin/hf" "${TEST_TMP_DIR}/bin/huggingface-cli"
  export PATH="${TEST_TMP_DIR}/bin:/usr/bin:/bin:/usr/sbin:/sbin"
  hash -r 2>/dev/null || true
  unset LAB_MOCK_HF_INSTALL
  unset LAB_MOCK_SUDO_HOME
  unset SUDO_USER
  if command -v hf >/dev/null 2>&1; then
    skip "host hf is on stripped PATH ($(command -v hf))"
  fi
}

@test "common: find_hf_bin resolve_hf_on_path install_hf_cli check_hf_cli" {
  isolate_hf_cli_env

  run hf_cli_user_home "$(id -un)"
  [ "${status}" -eq 0 ]
  [[ -d "${output}" ]]
  run hf_cli_user_home "definitely-not-a-real-user-xyz-ez-comfy"
  [ "${status}" -ne 0 ]

  run hf_cli_search_homes
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"${HOME}"* ]]

  run hf_cli_install_home
  [ "${status}" -eq 0 ]
  [ "${output}" = "${HOME}" ]

  run find_hf_bin
  [ "${status}" -ne 0 ]
  run resolve_hf_on_path
  [ "${status}" -ne 0 ]

  local local_hf
  local_hf="${HOME}/.local/bin/hf"
  mkdir -p "${HOME}/.local/bin"
  cat >"${local_hf}" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF
  chmod +x "${local_hf}"
  run find_hf_bin
  [ "${status}" -eq 0 ]
  [ "${output}" = "${local_hf}" ]
  resolve_hf_on_path
  [ "$(command -v hf)" = "${local_hf}" ]
  run check_hf_cli
  [ "${status}" -eq 0 ]
  rm -f "${local_hf}"
  hash -r 2>/dev/null || true
  isolate_hf_cli_env

  local sudo_home sudo_hf
  sudo_home="${TEST_TMP_DIR}/sudo_home"
  sudo_hf="${sudo_home}/.local/bin/hf"
  mkdir -p "${sudo_home}/.local/bin"
  cat >"${sudo_hf}" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF
  chmod +x "${sudo_hf}"
  export LAB_MOCK_SUDO_HOME="${sudo_home}"
  run hf_cli_search_homes
  [[ "${output}" == *"${sudo_home}"* ]]
  run find_hf_bin
  [ "${status}" -eq 0 ]
  [ "${output}" = "${sudo_hf}" ]
  unset LAB_MOCK_SUDO_HOME
  rm -rf "${sudo_home}"
  isolate_hf_cli_env

  install_mock_bin huggingface-cli 'echo stub; exit 1'
  run find_hf_bin
  [ "${status}" -ne 0 ]
  export LAB_MOCK_HF_INSTALL=1
  run install_hf_cli
  [ "${status}" -eq 0 ]
  [[ -x "${HOME}/.local/bin/hf" ]]
  run check_hf_cli
  [ "${status}" -eq 0 ]
  run find_hf_bin
  [ "${output}" = "${HOME}/.local/bin/hf" ]
  unset LAB_MOCK_HF_INSTALL
  rm -f "${HOME}/.local/bin/hf" "${TEST_TMP_DIR}/bin/huggingface-cli"
  isolate_hf_cli_env

  export LAB_HERMETIC=1
  unset LAB_MOCK_HF_INSTALL
  run check_hf_cli
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"Required tool missing: hf"* ]]

  export LAB_MOCK_HF_INSTALL=fail
  run install_hf_cli
  [ "${status}" -ne 0 ]
  run check_hf_cli
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"Required tool missing: hf"* ]]
  unset LAB_MOCK_HF_INSTALL
}

@test "common: count_hf_incomplete for resume state" {
  local d="${TEST_TMP_DIR}/inc_root"
  mkdir -p "${d}/.cache/huggingface/download"
  run count_hf_incomplete "${d}"
  [ "${output}" = "0" ]
  : >"${d}/.cache/huggingface/download/blob.incomplete"
  : >"${d}/other.incomplete"
  run count_hf_incomplete "${d}"
  [ "${output}" = "2" ]
  run count_hf_incomplete "${TEST_TMP_DIR}/missing_dir"
  [ "${output}" = "0" ]
  run list_hf_incomplete "${d}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"blob.incomplete"* ]]
  : >"${d}/keep.safetensors"
  run remove_hf_incomplete "${d}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"2"* ]]
  [[ ! -f "${d}/other.incomplete" ]]
  [[ ! -f "${d}/.cache/huggingface/download/blob.incomplete" ]]
  [[ -f "${d}/keep.safetensors" ]]
  run hf_download_pids_running
  [ "${status}" -ne 0 ]
  export LAB_MOCK_HF_RUNNING=1
  run hf_download_pids_running
  [ "${status}" -eq 0 ]
  unset LAB_MOCK_HF_RUNNING
  run warn_hf_resume_stall "${d}" 30
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"resume stall"* ]]
  [[ "${output}" == *"reset-hf-partials"* ]]
  [[ "${output}" != *"HF_LOCK_CLEAR_FORCE=1"* ]]
  run wait_hf_download_or_stall ""
  [ "${status}" -ne 0 ]
}

@test "common: locks_only held lock does not suggest FORCE" {
  local lock_root="${TEST_TMP_DIR}/held_locks"
  mkdir -p "${lock_root}"
  : >"${lock_root}/held.lock"
  install_mock_bin fuser 'exit 0'
  run clear_stale_hf_locks "${lock_root}" "locks_only"
  [ "${status}" -eq 0 ]
  [[ -f "${lock_root}/held.lock" ]]
  [[ "${output}" == *"still holds"* ]]
  [[ "${output}" != *"HF_LOCK_CLEAR_FORCE=1"* ]]
}

@test "common: hf_download retries once after resume stall" {
  local dest="${TEST_TMP_DIR}/stall_dest"
  mkdir -p "${dest}/.cache/huggingface/download"
  : >"${dest}/.cache/huggingface/download/blob.incomplete"
  unset LAB_MOCK_HF_DOWNLOAD
  unset HF_TOKEN
  export HF_PROGRESS=0
  export HF_RESUME_STALL_S=2
  export HF_PROGRESS_INTERVAL=1
  unset HF_DOWNLOAD_MAX_WORKERS
  : >"${TEST_TMP_DIR}/hf_n"
  echo 0 >"${TEST_TMP_DIR}/hf_n"
  install_mock_bin hf '
if [[ " $* " == *" --help "* ]] || [[ ${2:-} == "--help" ]]; then
  echo "Usage: hf download"
  exit 0
fi
echo "hf $*" >>"${TEST_TMP_DIR}/hf_calls.log"
n=$(cat "${TEST_TMP_DIR}/hf_n" 2>/dev/null || echo 0)
n=$((n + 1))
echo "${n}" >"${TEST_TMP_DIR}/hf_n"
if [[ ${n} -eq 1 ]]; then
  sleep 3
  exit 1
fi
prev=""
for a in "$@"; do
  if [[ ${prev} == "--local-dir" ]]; then
    mkdir -p "${a}"
    echo ok >"${a}/done.bin"
    exit 0
  fi
  prev="${a}"
done
exit 0
'
  run hf_download "org/stall" --local-dir "${dest}"
  [ "${status}" -eq 0 ]
  [[ ! -f "${dest}/.cache/huggingface/download/blob.incomplete" ]]
  [[ -f "${dest}/done.bin" ]]
  [[ "$(cat "${TEST_TMP_DIR}/hf_n")" == "2" ]]
  [[ "${output}" == *"dropping"* || "${output}" == *"retrying"* || "${output}" == *"resume stall"* ]]
}

@test "common: hf progress formatters and emit helpers" {
  run hf_progress_label "/mnt/models/Kijai__LTX2.3_comfy_balanced"
  [ "${output}" = "Kijai__LTX2.3_comfy_balanced" ]
  run hf_progress_label ""
  [ "${output}" = "download" ]

  run hf_format_mib 0
  [ "${output}" = "0 MiB" ]
  run hf_format_mib 1024
  [ "${output}" = "1 MiB" ]
  run hf_format_mib 183296
  [ "${output}" = "179 MiB" ]
  run hf_format_mib 29818880
  [[ "${output}" == *"GiB"* ]]

  run hf_format_rate 0 10
  [ "${output}" = "0 MiB/s" ]
  run hf_format_rate 140288 10
  [[ "${output}" == *"MiB/s"* ]]
  # 140288 KiB / 10s ~ 13.7 MiB/s
  [[ "${output}" == "13.7 MiB/s" ]]

  run hf_format_elapsed 0
  [ "${output}" = "0:00" ]
  run hf_format_elapsed 90
  [ "${output}" = "1:30" ]
  run hf_format_elapsed 3723
  [ "${output}" = "1:02:03" ]

  run hf_progress_line "Kijai__LTX2.3_comfy_balanced" "179 MiB" "13.7 MiB/s" "0:30"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"v Kijai__LTX2.3_comfy_balanced"* ]]
  [[ "${output}" == *"179 MiB"* ]]
  [[ "${output}" == *"13.7 MiB/s"* ]]
  [[ "${output}" == *"elapsed 0:30"* ]]

  # Color vars must be real ESC (ANSI-C) so printf %s works - not only echo -e
  [[ "${GREEN}" == $'\033'* ]]
  [[ "${YELLOW}" == $'\033'* ]]
  [[ "${RED}" == $'\033'* ]]
  [[ "${NC}" == $'\033'* ]]
  # TTY-style progress prefix must not print literal \033 when using printf %s
  run bash -c 'source "'"${REPO_ROOT}"'/scripts/lib/common.sh"; printf "%s[ez-comfy]%s" "${GREEN}" "${NC}"'
  [ "${status}" -eq 0 ]
  [[ "${output}" != *'\\033'* ]]
  [[ "${output}" == $'\033'*"[ez-comfy]"$'\033'* ]]

  # non-TTY path uses log (no smash); force via redirect
  run bash -c 'source "'"${REPO_ROOT}"'/scripts/lib/common.sh"; hf_progress_emit "v test 1 MiB  0 MiB/s  elapsed 0:00" 2>&1'
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"v test"* ]]
  run hf_progress_newline
  [ "${status}" -eq 0 ]
}

@test "progress: enabled interval color step ok debug bar heartbeat ffmpeg" {
  # test_helper sets EZ_COMFY_PROGRESS=0
  run progress_enabled
  [ "${status}" -ne 0 ]
  EZ_COMFY_PROGRESS=1
  run progress_enabled
  [ "${status}" -eq 0 ]

  run progress_interval_s
  [ "${output}" = "0" ]
  EZ_COMFY_PROGRESS_INTERVAL=2
  run progress_interval_s
  [ "${output}" = "2" ]
  EZ_COMFY_PROGRESS_INTERVAL=nope
  run progress_interval_s
  [ "${output}" = "2" ]

  run progress_use_color
  [ "${status}" -ne 0 ]

  run log_step 1 4 "Klein 4B"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"══ 1/4 ══ Klein 4B"* ]]
  run log_ok "finished"
  [[ "${output}" == *"✓ finished"* ]]
  run log_debug "hidden"
  [ "${status}" -eq 0 ]
  [[ "${output}" != *"hidden"* ]]
  LAB_DEBUG=1
  run log_debug "shown"
  [[ "${output}" == *"shown"* ]]
  unset LAB_DEBUG
  EZ_COMFY_LOG_LEVEL=debug
  run log_debug "via-level"
  [[ "${output}" == *"via-level"* ]]
  unset EZ_COMFY_LOG_LEVEL

  run progress_format_mib 183296
  [ "${output}" = "179 MiB" ]
  run progress_format_rate 140288 10
  [ "${output}" = "13.7 MiB/s" ]
  run progress_format_elapsed 90
  [ "${output}" = "1:30" ]
  run progress_eta_s 10 50 100
  [ "${output}" = "10" ]
  run progress_eta_s 0 0 100
  [ "${output}" = "" ]

  run progress_bar_fill 0 4
  [ "${output}" = "░░░░" ]
  run progress_bar_fill 4 4
  [ "${output}" = "▓▓▓▓" ]
  run progress_bar 3 7 "Klein"
  [[ "${output}" == *"3/7"* ]]
  [[ "${output}" == *"Klein"* ]]

  run progress_emit "tick body"
  [[ "${output}" == *"tick body"* ]]
  run progress_newline
  [ "${status}" -eq 0 ]
  run progress_heartbeat "pull image" 0
  [[ "${output}" == *"still running"* ]]

  run ffmpeg_duration_from_args ffmpeg -y -t 90 -i in.mp4 out.mp4
  [ "${output}" = "90" ]
  run ffmpeg_duration_from_args ffmpeg -y -i in.mp4 out.mp4
  [ "${output}" = "" ]

  local prog
  prog="${TEST_TMP_DIR}/ff.progress"
  printf 'out_time_ms=2500\nprogress=continue\n' >"${prog}"
  run progress_ffmpeg_out_time_s "${prog}"
  [ "${output}" = "2.5" ]
  run progress_ffmpeg_ended "${prog}"
  [ "${status}" -ne 0 ]
  printf 'out_time_us=4000000\nprogress=end\n' >"${prog}"
  run progress_ffmpeg_out_time_s "${prog}"
  [ "${output}" = "4.0" ]
  run progress_ffmpeg_ended "${prog}"
  [ "${status}" -eq 0 ]
  run progress_ffmpeg_out_time_s "${TEST_TMP_DIR}/missing.progress"
  [ "${output}" = "0" ]

  install_mock_bin ffmpeg 'echo "ffmpeg $*" >>"${TEST_TMP_DIR}/ffmpeg.log"; exit 0'
  EZ_COMFY_PROGRESS=1
  EZ_COMFY_PROGRESS_INTERVAL=0
  run run_ffmpeg_logged "encoding concat" -- ffmpeg -y -t 90 -i in.mp4 out.mp4
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"encoding concat"* ]]
  grep -q -- '-t 90' "${TEST_TMP_DIR}/ffmpeg.log"
  # interval 0 must not inject -progress (hermetic mocks)
  if grep -q -- '-progress' "${TEST_TMP_DIR}/ffmpeg.log"; then
    return 1
  fi

  run run_with_heartbeat "noop work" -- true
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"noop work"* ]]
  run run_with_heartbeat "fail work" -- false
  [ "${status}" -ne 0 ]
}

@test "safety: parse_gib host_free host_disk headroom confirms" {
  run parse_gib_from_mem_limit 90g
  [ "${output}" = "90" ]
  run parse_gib_from_mem_limit 2048m
  [ "${output}" = "2" ]
  run parse_gib_from_mem_limit bad
  [ "${output}" = "0" ]
  run parse_gib_from_mem_limit 1073741824
  [ "${status}" -eq 0 ]

  export LAB_MOCK_FREE_MEM_GIB=50
  run host_free_mem_gib
  [ "${output}" = "50" ]

  export LAB_MOCK_DISK_FREE_GIB=12
  run host_disk_free_gib /
  [ "${output}" = "12" ]

  export LAB_MOCK_FREE_MEM_GIB=64
  export LAB_MOCK_DISK_FREE_GIB=100
  export MIN_HOST_FREE_GIB=28
  run check_host_headroom
  [ "${status}" -eq 0 ]

  export LAB_MOCK_FREE_MEM_GIB=1
  run check_host_headroom
  [ "${status}" -ne 0 ]

  export MEM_LIMIT=120g
  export MIN_HOST_FREE_GIB=28
  run check_mem_limit_vs_headroom
  [ "${status}" -eq 0 ]

  export LAB_NON_INTERACTIVE=1
  export LAB_CONFIRM_TOKEN=yes
  run require_heavy_confirm "unit"
  [ "${status}" -eq 0 ]
  export LAB_CONFIRM_TOKEN=
  run require_heavy_confirm "unit"
  [ "${status}" -eq 1 ]

  export LAB_CONFIRM_TOKEN=DELETE
  run require_delete_confirm
  [ "${status}" -eq 0 ]
  export LAB_CONFIRM_TOKEN=
  run require_delete_confirm
  [ "${status}" -eq 1 ]
}

@test "compose: branch-aligned GHCR image tags" {
  # stack_image_tag_for_branch: long-lived channels + feature fallback
  run stack_image_tag_for_branch main
  [ "${status}" -eq 0 ]
  [ "${output}" = "us-safe-studio" ]

  run stack_image_tag_for_branch development
  [ "${status}" -eq 0 ]
  [ "${output}" = "us-safe-studio-development" ]

  run stack_image_tag_for_branch feature/foo
  [ "${status}" -eq 0 ]
  [ "${output}" = "us-safe-studio-development" ]

  run stack_image_tag_for_branch unknown
  [ "${status}" -eq 0 ]
  [ "${output}" = "us-safe-studio-development" ]

  # stack_git_branch respects LAB_GIT_BRANCH override (hermetic)
  export LAB_GIT_BRANCH=development
  run stack_git_branch
  [ "${status}" -eq 0 ]
  [ "${output}" = "development" ]

  # stack_default_image: branch -> channel tag; EZ_COMFY_IMAGE wins
  unset EZ_COMFY_IMAGE
  export LAB_GIT_BRANCH=main
  run stack_default_image
  [ "${status}" -eq 0 ]
  [ "${output}" = "ghcr.io/toxicoder/ez-comfy:us-safe-studio" ]

  export LAB_GIT_BRANCH=development
  run stack_default_image
  [ "${status}" -eq 0 ]
  [ "${output}" = "ghcr.io/toxicoder/ez-comfy:us-safe-studio-development" ]

  export LAB_GIT_BRANCH=feature/branch-aligned-ghcr-image
  run stack_default_image
  [ "${status}" -eq 0 ]
  [ "${output}" = "ghcr.io/toxicoder/ez-comfy:us-safe-studio-development" ]

  export EZ_COMFY_IMAGE="ghcr.io/example/custom:tag"
  export LAB_GIT_BRANCH=main
  run stack_default_image
  [ "${status}" -eq 0 ]
  [ "${output}" = "ghcr.io/example/custom:tag" ]

  unset EZ_COMFY_IMAGE
  unset LAB_GIT_BRANCH
}

@test "compose: compose_cmd compose_run require_docker status stacks logs" {
  run compose_cmd
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"docker"* ]]

  run compose_run version
  [ "${status}" -eq 0 ]

  run require_docker
  [ "${status}" -eq 0 ]

  run compose_status_json
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'"stack":"studio"'* ]]
  [[ "${output}" == *'"attention"'* ]]
  [[ "${output}" == *'"host_free_gib"'* ]]

  run compose_is_running
  [ "${status}" -ne 0 ]
  touch "${TEST_TMP_DIR}/compose_running"
  install_docker_mocks
  run compose_is_running
  [ "${status}" -eq 0 ]

  export MODELS_DIR="${TEST_TMP_DIR}/models"
  export LAB_STACK_VERIFY_SETTLE=0
  export LAB_STACK_FOLLOW=0
  export LAB_STACK_SKIP_PULL=1
  export LAB_STACK_FORCE_BUILD=1
  unset EZ_COMFY_IMAGE
  export LAB_GIT_BRANCH=development
  run stack_default_image
  [[ "${output}" == *ghcr.io* && "${output}" == *ez-comfy* && "${output}" == *us-safe-studio-development* ]]
  # inventory + behavior: pull path when not skipped
  unset LAB_STACK_SKIP_PULL
  run stack_pull_image "ghcr.io/example/ez-comfy:test"
  [ "${status}" -eq 0 ]
  export LAB_STACK_SKIP_PULL=1
  run stack_pull_image "ghcr.io/example/ez-comfy:skip"
  [ "${status}" -ne 0 ]
  run stack_start
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"not tied to this shell"* ]]
  [[ "${output}" == *"Detached"* ]]
  [ -f "${COMFY_OUTPUT_DIR}/input/ez_house_clay_01.png" ]
  [ -f "${COMFY_OUTPUT_DIR}/input/ez_house_clay_10.png" ]
  run seed_house_clay_inputs
  [ "${status}" -eq 0 ]
  run stack_follow_until_ready
  [ "${status}" -eq 0 ]
  run stack_port_open 9
  # port 9 unlikely open; status non-zero is fine
  [ "${status}" -ne 0 ] || true

  stack_port_open() { return 1; }
  run stack_wait_for_port closed 0
  [ "${status}" -eq 0 ]
  stack_port_open() { return 0; }
  run stack_wait_for_port open 0
  [ "${status}" -eq 0 ]
  run stack_wait_for_port closed 0
  [ "${status}" -ne 0 ]
  run stack_wait_for_port bogus 0
  [ "${status}" -ne 0 ]
  unset -f stack_port_open
  export LAB_STACK_FOLLOW=0
  export LAB_HERMETIC=1
  # Restore production helpers after test overrides
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/compose.sh"

  run comfy_volume_clear_install_stamp
  [ "${status}" -eq 0 ]
  run stack_stop
  [ "${status}" -eq 0 ]
  run stack_cleanup_state
  [ "${status}" -eq 0 ]
  run stack_logs
  [ "${status}" -eq 0 ]

  # up without compose_running flag -> verify fails
  rm -f "${TEST_TMP_DIR}/compose_running"
  install_mock_bin docker '
echo "docker $*" >> "${TEST_TMP_DIR}/docker_calls.log"
if [[ "${1}" == "compose" ]]; then
  shift
  while [[ $# -gt 0 ]]; do
    case "${1}" in
      -f|--file|--project-name|-p) shift 2 || true ;;
      up) echo ok; exit 0 ;;
      ps)
        if [[ " $* " == *" --status running"* ]]; then exit 0; fi
        echo "NAME STATUS"; exit 0
        ;;
      logs) echo "boom"; exit 0 ;;
      *) shift || true ;;
    esac
  done
fi
exit 0
'
  export COMPOSE_BIN=""
  # re-install full mocks then override? use COMPOSE_BIN for fail path
  install_mock_bin fakecompose '
if [[ "$1" == "up" ]]; then exit 0; fi
if [[ "$1" == "ps" ]]; then
  if [[ "$*" == *"--status running"* ]]; then exit 0; fi
  echo "exited"
  exit 0
fi
if [[ "$1" == "logs" ]]; then echo "git clone failed"; exit 0; fi
exit 0
'
  export COMPOSE_BIN="${TEST_TMP_DIR}/bin/fakecompose"
  run stack_verify_running 0
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"not running"* || "${output}" == *"not running after start"* ]]
  unset COMPOSE_BIN
  install_docker_mocks
}

@test "compose: stack_ignore_hangup and start detaches by default" {
  export MODELS_DIR="${TEST_TMP_DIR}/models"
  export COMFY_OUTPUT_DIR="${TEST_TMP_DIR}/comfy-output"
  export LAB_STACK_VERIFY_SETTLE=0
  export LAB_STACK_SKIP_PULL=1
  export LAB_STACK_FORCE_BUILD=1
  unset LAB_STACK_FOLLOW
  unset EZ_COMFY_IMAGE
  export LAB_GIT_BRANCH=development
  install_docker_mocks

  stack_ignore_hangup
  local hup
  hup="$(trap -p HUP)"
  [[ -n ${hup} ]]
  [[ "${hup}" == *"''"* ]]
  trap - HUP

  : >"${TEST_TMP_DIR}/docker_calls.log"
  run stack_start
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"not tied to this shell"* ]]
  [[ "${output}" == *"Detached"* ]]
  [[ "${output}" == *"./scripts/manage.sh logs"* ]]
  grep -q 'up -d' "${TEST_TMP_DIR}/docker_calls.log"
  ! grep -q -- 'logs -f' "${TEST_TMP_DIR}/docker_calls.log"

  stack_port_open() { return 0; }
  export LAB_STACK_FOLLOW=1
  run stack_follow_until_ready
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"already responding"* ]]
  : >"${TEST_TMP_DIR}/docker_calls.log"
  run stack_start
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"already responding"* ]]
  unset -f stack_port_open
  trap - HUP
}

@test "compose: stack_port_open requires HTTP when curl exists" {
  install_mock_bin curl 'exit 1'
  install_mock_bin nc 'exit 0'
  run stack_port_open 8188
  [ "${status}" -ne 0 ]
  install_mock_bin curl 'exit 0'
  run stack_port_open 8188
  [ "${status}" -eq 0 ]
}

@test "compose: stack_attention_from_text kitchen sage fallback unknown" {
  run stack_attention_from_text "Using Comfy Kitchen attention"
  [ "${output}" = "kitchen" ]
  run stack_attention_from_text "Using sage attention on sm_121"
  [ "${output}" = "sage" ]
  run stack_attention_from_text "Using SageAttention"
  [ "${output}" = "sage" ]
  run stack_attention_from_text "pip_install sageattention failed; starting main.py"
  [ "${output}" = "pytorch-fallback" ]
  run stack_attention_from_text "Starting server"
  [ "${output}" = "pytorch-fallback" ]
  run stack_attention_from_text ""
  [ "${output}" = "unknown" ]
  run stack_attention_backend
  [ "${output}" = "unknown" ]
}

@test "blender_host: candidates BLENDER_BIN well-known missing hint" {
  export HOME="${TEST_TMP_DIR}/home"
  mkdir -p "${HOME}"
  unset BLENDER_BIN
  mkdir -p "${TEST_TMP_DIR}/empty"
  # Ubuntu 24.04 merges /bin -> /usr/bin; keep grep/rm on PATH, hide blender
  # only for the resolver calls.
  local keep_path="${PATH}"
  local hermetic_cands open_cands hint_out req_out
  local hermetic_st open_st bin_st hint_st req_st
  export PATH="${TEST_TMP_DIR}/empty"
  hash -r
  export LAB_HERMETIC=1
  run blender_host_candidates
  hermetic_st="${status}"
  hermetic_cands="${output}"
  unset LAB_HERMETIC
  run blender_host_candidates
  open_st="${status}"
  open_cands="${output}"
  export LAB_HERMETIC=1
  run blender_host_bin
  bin_st="${status}"
  run print_blender_host_hint
  hint_st="${status}"
  hint_out="${output}"
  run require_blender
  req_st="${status}"
  req_out="${output}"
  export PATH="${keep_path}"
  hash -r
  [ "${hermetic_st}" -eq 0 ]
  [[ "${hermetic_cands}" == *"${HOME}/.local/bin/blender"* ]]
  # Line-exact: ${HOME}/.local/opt/blender/blender contains the substring
  # /opt/blender/blender, which bash 5 [[ *glob* ]] matches across newlines.
  ! grep -Fxq "/opt/blender/blender" <<<"${hermetic_cands}"
  ! grep -Fxq "/usr/bin/blender" <<<"${hermetic_cands}"
  [ "${open_st}" -eq 0 ]
  grep -Fxq "/opt/blender/blender" <<<"${open_cands}"
  grep -Fxq "/usr/bin/blender" <<<"${open_cands}"
  [ "${bin_st}" -eq 1 ]
  [ "${hint_st}" -eq 0 ]
  [[ "${hint_out}" == *"not on PATH"* ]]
  [[ "${hint_out}" == *"blender-install"* ]]
  [[ "${hint_out}" == *"apt-get install -y blender"* ]]
  [[ "${hint_out}" == *"does not install Blender"* ]]
  [ "${req_st}" -eq 1 ]
  [[ "${req_out}" == *"blender-install"* ]]

  local off="${TEST_TMP_DIR}/offpath/blender"
  mkdir -p "$(dirname "${off}")"
  printf '%s\n' '#!/usr/bin/env bash' 'exit 0' >"${off}"
  chmod +x "${off}"
  export BLENDER_BIN="${off}"
  run blender_host_bin
  [ "${status}" -eq 0 ]
  [ "${output}" = "${off}" ]
  run require_blender
  [ "${status}" -eq 0 ]

  unset BLENDER_BIN
  mkdir -p "${HOME}/.local/bin"
  printf '%s\n' '#!/usr/bin/env bash' 'exit 0' >"${HOME}/.local/bin/blender"
  chmod +x "${HOME}/.local/bin/blender"
  run blender_host_bin
  [ "${status}" -eq 0 ]
  [ "${output}" = "${HOME}/.local/bin/blender" ]
}

@test "films: ez_film_catalog film_slug film_publish_cap film_total_shots film_beats film_acts film_master_name" {
  run ez_film_catalog ids
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"go-see"* ]]
  [[ "${output}" == *"tide-table"* ]]
  run film_slug go-see
  [ "${output}" = "gosee" ]
  run film_slug tide-table
  [ "${output}" = "tidetable" ]
  run film_slug nope
  [ "${status}" -ne 0 ]
  run film_publish_cap go-see
  [ "${output}" = "90.00" ]
  run film_publish_cap breakwater
  [ "${output}" = "450.00" ]
  run film_total_shots still-here
  [ "${output}" = "18" ]
  run film_total_shots night-oven
  [ "${output}" = "90" ]
  run film_beats glasshouse
  [ "${output}" = "30" ]
  run film_acts last-lane
  [ "${output}" = "5" ]
  run film_master_name go-see
  [ "${output}" = "ez_gosee_90s.mp4" ]
  run film_master_name tide-table
  [ "${output}" = "ez_tidetable_450s.mp4" ]
  run film_master_name tide-table --act 2
  [ "${output}" = "ez_tidetable_act2_90s.mp4" ]
}

@test "common: lab_comfy_layout_subdirs covers the container link_all_models set" {
  local docker_common="${REPO_ROOT}/docker/install-comfy/common.sh"
  local layout link pack_sub sub
  run lab_comfy_layout_subdirs
  [ "${status}" -eq 0 ]
  layout="${output}"
  # The container list lives in the install script, so read its for-loop as
  # text: keeps this hermetic (no COMFY_HOME, no symlink side effects).
  link="$(sed -n -e '/^link_all_models()/,/^}/p' "${docker_common}" |
    sed -n -e '/for sub in /,/; do/p' |
    sed -e 's/.*for sub in //' -e 's/; do.*//' -e 's/\\//g' |
    tr -s '[:space:]' '\n')"
  [ -n "${link}" ]
  while IFS= read -r sub; do
    grep -Fxq -- "${sub}" <<<"${layout}"
  done <<<"${link}"
  # Every subfolder the locked model packs write into must be in both lists.
  for pack_sub in latent_upscale_models background_removal geometry_estimation \
    frame_interpolation optical_flow model_patches ultratex; do
    grep -Fxq -- "${pack_sub}" <<<"${layout}"
    grep -Fxq -- "${pack_sub}" <<<"${link}"
  done
}
