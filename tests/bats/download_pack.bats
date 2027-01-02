#!/usr/bin/env bats
#
# Cover scripts/utilities/download-pack.sh (locked opt-in model packs).

load 'test_helper'

setup() {
  setup_repo_env
  install_hf_mock
  export DP="${UTILITIES_DIR}/download-pack.sh"
  chmod +x "${DP}"
  # shellcheck disable=SC1090
  source "${DP}"
}

teardown() {
  teardown_repo_env
}

@test "download-pack lists every locked pack" {
  run bash "${DP}" list
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"rife"* ]]
  [[ "${output}" == *"wan-shared"* ]]
  run bash "${DP}" list --json
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'"id": "ace-xl"'* ]]
  run bash "${DP}" --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"accept-license"* ]]
}

@test "download-pack rejects an unknown flag and a missing pack id" {
  run bash "${DP}" --nope
  [ "${status}" -ne 0 ]
  run bash "${DP}" status
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"requires --pack"* ]]
  run bash "${DP}" run
  [ "${status}" -ne 0 ]
  run bash "${DP}" cleanup
  [ "${status}" -ne 0 ]
}

@test "download-pack routes dest from the lock, not from the filename" {
  run pack_snapdir "Comfy-Org/Wan-2.1"
  [[ "${output}" == *"/packs/Comfy-Org__Wan-2.1"* ]]
  run pack_file_path "Comfy-Org/Wan-2.1" "split_files/vae/wan_2.1_vae"
  [[ "${output}" == *"split_files/vae/wan_2.1_vae"* ]]
  # dest strips split_files/ and gains the extension the lock records. Check the
  # dest column alone: the path column legitimately still names split_files/.
  dests="$(pack_rows_for --pack wan-shared | cut -f5)"
  [[ "${dests}" == *"vae/wan_2.1_vae.safetensors"* ]]
  [[ "${dests}" != *"split_files/"* ]]
}

@test "download-pack fetches dependencies before the pack" {
  run pack_rows_for --pack seedvr2-7b
  [ "${status}" -eq 0 ]
  first="${output%%$'\n'*}"
  [[ "${first}" == seedvr2-vae* ]]
  run pack_requires_for wan-i2v-a14b
  [[ "${output}" == *"download-wan"* ]]
  run pack_requires_for pixal3d
  [[ "${output}" == *"download-3d"* ]]
}

@test "download-pack refuses capped without acceptance and deferred always" {
  run pack_rows_for --pack ltx-layout
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"capped"* ]]
  [[ "${output}" == *"--accept-license"* ]]
  # ltx-upscaler is capped too, so accepting the root alone is not enough.
  run pack_rows_for --pack ltx-layout --accept-license ltx-layout
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"ltx-upscaler"* ]]
  run pack_rows_for --pack ltx-layout --accept-license ltx-layout --accept-license ltx-upscaler
  [ "${status}" -eq 0 ]
  run pack_rows_for --pack minimax-music3
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"deferred"* ]]
  run pack_rows_for --pack nope
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"unknown pack"* ]]
}

@test "download-pack status reports readiness as JSON" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" bash \"${DP}\" status --pack rife --json"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'"pack":"rife"'* ]]
  [[ "${output}" == *'"ready":false'* ]]
  [[ "${output}" == *'"files":1'* ]]
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" bash \"${DP}\" status --pack wan-i2v-a14b --json"
  [[ "${output}" == *"download-wan"* ]]
}

@test "download-pack status refuses a capped pack instead of reporting ready" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" bash \"${DP}\" status --pack ltx-layout --json"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"capped"* ]]
  [[ "${output}" != *'"ready":true'* ]]
}

@test "download-pack presence and digest helpers" {
  # The digest path must run for real here: setup_repo_env exports the mock,
  # which makes pack_verify_sha256 skip by design.
  unset LAB_MOCK_HF_DOWNLOAD
  local blob="${TEST_TMP_DIR}/blob.bin"
  printf 'payload' >"${blob}"
  run pack_file_present "${blob}"
  [ "${status}" -eq 0 ]
  run pack_file_present "${TEST_TMP_DIR}/absent.bin"
  [ "${status}" -ne 0 ]
  run pack_verify_sha256 "${blob}" ""
  [ "${status}" -eq 0 ]
  local sum
  sum="$(sha256sum "${blob}" 2>/dev/null | cut -d' ' -f1)"
  if [ -n "${sum}" ]; then
    run pack_verify_sha256 "${blob}" "${sum}"
    [ "${status}" -eq 0 ]
    run pack_verify_sha256 "${blob}" "0000000000000000000000000000000000000000000000000000000000000000"
    [ "${status}" -ne 0 ]
    [[ "${output}" == *"mismatch"* ]]
  fi
}

@test "download-pack links a blob into comfy at the locked dest" {
  local repo="Comfy-Org/Wan-2.1" path="split_files/vae/wan_2.1_vae"
  mkdir -p "$(pack_snapdir "${repo}")/$(dirname "${path}")"
  printf 'payload' >"$(pack_file_path "${repo}" "${path}")"
  run pack_link_dest "${repo}" "${path}" "vae/wan_2.1_vae.safetensors"
  [ "${status}" -eq 0 ]
  [ -L "${MODELS_DIR}/comfy/vae/wan_2.1_vae.safetensors" ]
  run pack_link_dest "${repo}" "split_files/vae/absent" "vae/absent.safetensors"
  [ "${status}" -ne 0 ]
}

@test "download-pack run fetches, links, and reports ready" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 HF_PROGRESS=0 bash \"${DP}\" run --pack wan-shared"
  [ "${status}" -eq 0 ]
  [ -L "${MODELS_DIR}/comfy/vae/wan_2.1_vae.safetensors" ]
  [ -L "${MODELS_DIR}/comfy/clip_vision/clip_vision_h.safetensors" ]
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" bash \"${DP}\" status --pack wan-shared --json"
  [[ "${output}" == *'"ready":true'* ]]
  [[ "${output}" == *'"missing":0'* ]]
}

@test "download-pack run honours the pinned revision" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 HF_PROGRESS=0 bash \"${DP}\" run --pack rife"
  [ "${status}" -eq 0 ]
  [ -L "${MODELS_DIR}/comfy/frame_interpolation/rife_v4.26.safetensors" ]
}

@test "download-pack run refuses a capped pack without acceptance" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 bash \"${DP}\" run --pack ltx-layout"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"capped"* ]]
}

@test "download-pack cleanup removes links and blobs" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 HF_PROGRESS=0 bash \"${DP}\" run --pack rife"
  [ "${status}" -eq 0 ]
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" bash \"${DP}\" cleanup --pack rife --json"
  [ "${status}" -eq 0 ]
  [ ! -e "${MODELS_DIR}/comfy/frame_interpolation/rife_v4.26.safetensors" ]
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" bash \"${DP}\" status --pack rife --json"
  [[ "${output}" == *'"ready":false'* ]]
}

@test "download-pack exposes every helper to the shell inventory" {
  # The strict inventory gate names each production function under tests/.
  run pack_reader list
  [ "${status}" -eq 0 ]
  parse_pack_args status --pack rife --json
  [ "${CMD}" = "status" ]
  [ "${PACK}" = "rife" ]
  [ "${JSON_FLAG}" = "--json" ]
  parse_pack_args run --pack wan-shared --accept-license ltx-layout
  [ "${PACK}" = "wan-shared" ]
  [ "${ACCEPTED[0]}" = "ltx-layout" ]
  # Direct call, not `run`: pack_rows_into fills a global the subshell cannot
  # hand back, and pack_readiness reads that same global.
  pack_rows_into --pack rife
  [ "${#PACK_ROWS[@]}" -eq 1 ]
  run pack_readiness
  [[ "${output}" == *"false 1"* ]]
  run cmd_pack_list
  [ "${status}" -eq 0 ]
  PACK=rife
  run cmd_pack_status
  [ "${status}" -eq 0 ]
  run cmd_pack_run
  [ "${status}" -eq 0 ]
  run cmd_pack_cleanup
  [ "${status}" -eq 0 ]
}

@test "download-pack cleanup refuses a deferred pack" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" bash \"${DP}\" cleanup --pack stable-audio-3"
  [ "${status}" -ne 0 ]
  [[ "${output}" == *"deferred"* ]]
}
