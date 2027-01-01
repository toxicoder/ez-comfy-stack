#!/usr/bin/env bats
#
# ## download_wan.bats
#
# Cover scripts/utilities/download-wan.sh (strict inventory). Hermetic mock HF.

load 'test_helper'

setup() {
  setup_repo_env
  install_hf_mock
  export DW="${UTILITIES_DIR}/download-wan.sh"
  chmod +x "${DW}"
  # shellcheck disable=SC1090
  source "${DW}"
}

teardown() {
  teardown_repo_env
}

@test "download-wan CLI help status 5b unknown" {
  run bash "${DW}" --help
  [ "${status}" -eq 0 ]
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" bash \"${DW}\" status --tier 5b --json"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"tiers"* ]]
  run bash "${DW}" status --nope
  [ "${status}" -ne 0 ]
}

@test "download-wan helpers tier_repo includes 5b a14b" {
  run tier_repo 5b
  [[ "${output}" == *"Wan_2.2_ComfyUI_Repackaged"* ]]
  run tier_repo a14b
  [[ "${output}" == *"Wan_2.2_ComfyUI_Repackaged"* ]]
  run tier_repo fun-inp
  [[ "${output}" == *"Comfy-Org/Wan-2.2"* ]]
  run tier_repo vace
  [[ "${output}" == *"Comfy-Org/Wan-2.1"* ]]
  run tier_repo s2v
  [[ "${output}" == *"Comfy-Org/Wan-2.2"* ]]
  run tier_repo x
  [ "${output}" = "" ]
  # fun-inp and s2v share one repo, so the tier suffix is what keeps their
  # local-dirs apart.
  run tier_dir fun-inp
  [[ "${output}" == *"Comfy-Org__Wan-2.2_fun-inp"* ]]
  run tier_dir s2v
  [[ "${output}" == *"Comfy-Org__Wan-2.2_s2v"* ]]
  run tier_min_gb 5b
  [ "${output}" = "12" ]
  run tier_min_gb fun-inp
  [ "${output}" = "26" ]
  run tier_min_gb vace
  [ "${output}" = "4" ]
  run tier_min_gb s2v
  [ "${output}" = "15" ]
  run tier_include_patterns 5b
  [[ "${output}" == *"wan2.2_ti2v_5B_fp16.safetensors"* ]]
  [[ "${output}" == *"wan2.2_vae.safetensors"* ]]
  [[ "${output}" == *"umt5_xxl_fp8_e4m3fn_scaled.safetensors"* ]]
  run tier_include_patterns a14b
  [[ "${output}" == *"wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors"* ]]
  [[ "${output}" == *"split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors"* ]]
  [[ "${output}" == *"split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors"* ]]
  run tier_include_patterns fun-inp
  [[ "${output}" == *"split_files/diffusion_models/wan2.2_fun_inpaint_high_noise_14B_fp8_scaled.safetensors"* ]]
  [[ "${output}" == *"split_files/diffusion_models/wan2.2_fun_inpaint_low_noise_14B_fp8_scaled.safetensors"* ]]
  run tier_include_patterns vace
  [[ "${output}" == *"split_files/diffusion_models/wan2.1_vace_1.3B_fp16.safetensors"* ]]
  [[ "${output}" == *"split_files/vae/wan_2.1_vae.safetensors"* ]]
  TIER=all
  run tiers_to_process
  [[ "${output}" == *"5b"* && "${output}" == *"a14b"* && "${output}" == *"fun-inp"* ]]
  [[ "${output}" != *"vace"* ]]
  parse_args status --tier 5b --json
  [ "${CMD}" = "status" ]
  run check_hf_cli
  [ "${status}" -eq 0 ]
}

@test "download-wan link_into_comfy cmd_run mock and fail" {
  local tdir
  tdir="$(tier_dir 5b)"
  mkdir -p "${tdir}/split_files/diffusion_models" "${tdir}/split_files/vae" \
    "${tdir}/split_files/text_encoders"
  echo u >"${tdir}/split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors"
  echo v >"${tdir}/split_files/vae/wan2.2_vae.safetensors"
  echo t >"${tdir}/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors"
  run link_into_comfy 5b
  [ "${status}" -eq 0 ]
  [[ -L "${MODELS_DIR}/comfy/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors" ]]
  [[ -L "${MODELS_DIR}/comfy/vae/wan2.2_vae.safetensors" ]]
  TIER=5b
  run cmd_status
  [ "${status}" -eq 0 ]
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 bash \"${DW}\" run --tier 5b"
  [ "${status}" -eq 0 ]
  LAB_MOCK_HF_DOWNLOAD=fail
  TIER=5b
  rm -rf "$(tier_dir 5b)"
  run cmd_run
  [ "${status}" -ne 0 ]
}

@test "download-wan fun-inp mock links Comfy diffusion_models" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 bash \"${DW}\" run --tier fun-inp"
  [ "${status}" -eq 0 ]
  # Core WanFunInpaintToVideo reads these from diffusion_models, so the raw
  # repo's whole-tree Fun_Models link is gone.
  [[ -L "${MODELS_DIR}/comfy/diffusion_models/wan2.2_fun_inpaint_high_noise_14B_fp8_scaled.safetensors" ]]
  [[ -L "${MODELS_DIR}/comfy/diffusion_models/wan2.2_fun_inpaint_low_noise_14B_fp8_scaled.safetensors" ]]
  [[ ! -e "${MODELS_DIR}/comfy/Fun_Models/Wan2.2-Fun-A14B-InP" ]]
}

@test "download-wan vace mock links diffusion_models" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 bash \"${DW}\" run --tier vace"
  [ "${status}" -eq 0 ]
  [[ -e ${MODELS_DIR}/comfy/diffusion_models/wan2.1_vace_1.3B_fp16.safetensors ]]
  [[ -e ${MODELS_DIR}/comfy/vae/wan_2.1_vae.safetensors ]]
}

@test "download-wan s2v includes Comfy split files, not raw shards" {
  run tier_include_patterns s2v
  [[ "${output}" == *"split_files/diffusion_models/wan2.2_s2v_14B_fp8_scaled.safetensors"* ]]
  [[ "${output}" == *"split_files/audio_encoders/wav2vec2_large_english_fp16.safetensors"* ]]
  # The Wan-AI repo ships only indexed shards, so a bare top-level file name
  # matches nothing and the tier silently pulls only its README.
  [[ "${output}" != *"diffusion_pytorch_model.safetensors"* ]]
}

@test "download-wan vace and s2v links keep distinct basenames" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 bash \"${DW}\" run --tier vace"
  [ "${status}" -eq 0 ]
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 bash \"${DW}\" run --tier s2v"
  [ "${status}" -eq 0 ]
  local vace="${MODELS_DIR}/comfy/diffusion_models/wan2.1_vace_1.3B_fp16.safetensors"
  local s2v="${MODELS_DIR}/comfy/diffusion_models/wan2.2_s2v_14B_fp8_scaled.safetensors"
  [[ -L "${vace}" && -L "${s2v}" ]]
  # ln -sfn replaces a same-named link, so both tiers have to survive side by side
  [[ "$(readlink "${vace}")" == *"Comfy-Org__Wan-2.1_vace"* ]]
  [[ "$(readlink "${s2v}")" == *"Comfy-Org__Wan-2.2_s2v"* ]]
  # The audio encoder belongs under audio_encoders, not beside the weights.
  [[ -L "${MODELS_DIR}/comfy/audio_encoders/wav2vec2_large_english_fp16.safetensors" ]]
  [[ ! -e "${MODELS_DIR}/comfy/diffusion_models/wav2vec2_large_english_fp16.safetensors" ]]
}

@test "download-wan a14b links lightx2v LoRAs under loras" {
  run bash -c "MODELS_DIR=\"${MODELS_DIR}\" LAB_MOCK_HF_DOWNLOAD=1 bash \"${DW}\" run --tier a14b"
  [ "${status}" -eq 0 ]
  # still-to-video-a14b loads both through LoraLoaderModelOnly, which ComfyUI
  # resolves from models/loras; a diffusion_models link there is unfindable.
  [[ -L "${MODELS_DIR}/comfy/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors" ]]
  [[ -L "${MODELS_DIR}/comfy/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors" ]]
  [[ ! -e "${MODELS_DIR}/comfy/diffusion_models/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors" ]]
  [[ ! -e "${MODELS_DIR}/comfy/diffusion_models/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors" ]]
  # The same tier's weights, VAE and text encoder keep their own folders.
  [[ -L "${MODELS_DIR}/comfy/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors" ]]
  [[ -L "${MODELS_DIR}/comfy/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors" ]]
  [[ -L "${MODELS_DIR}/comfy/vae/wan_2.1_vae.safetensors" ]]
  [[ -L "${MODELS_DIR}/comfy/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors" ]]
}

@test "download-wan loras path arm routes by path, not by basename" {
  local tdir
  tdir="$(tier_dir a14b)"
  mkdir -p "${tdir}/split_files/loras"
  # A distill weight whose basename never says "lora": only the split_files/loras/
  # path arm can route it, so the *lora* basename arm cannot carry this test.
  echo weight >"${tdir}/split_files/loras/wan2.2_distill_rank4.safetensors"
  run link_into_comfy a14b
  [ "${status}" -eq 0 ]
  [[ -L "${MODELS_DIR}/comfy/loras/wan2.2_distill_rank4.safetensors" ]]
  [[ ! -e "${MODELS_DIR}/comfy/diffusion_models/wan2.2_distill_rank4.safetensors" ]]
}

@test "download-wan cleanup keep selective" {
  local tdir extra
  tdir="$(tier_dir 5b)"
  mkdir -p "${tdir}/split_files/diffusion_models"
  echo keep >"${tdir}/split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors"
  extra="${tdir}/split_files/diffusion_models/extra.safetensors"
  echo waste >"${extra}"
  run is_ltx_keep_relpath 5b "split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors"
  [ "${status}" -eq 0 ]
  run list_extra_ltx_files 5b
  [[ "${output}" == *"${extra}"* ]]
  CLEANUP_YES=1
  TIER=5b
  run cmd_cleanup
  [ "${status}" -eq 0 ]
  [[ ! -f ${extra} ]]
  run prune_empty_dirs "${tdir}"
  [ "${status}" -eq 0 ]
}
