"""Which locked model pack owns a Comfy models destination.

Generated from config/model-packs.json. Do not hand-edit: the test
tests/python/test_ez_model_packs.py re-reads the lock and fails when this
table drifts from it.

The table is baked here rather than read at runtime because Compose mounts
custom_nodes read-only and never mounts config/, so a read of the lock would
miss inside ComfyUI. Deferred packs are left out on purpose: the gate refuses
them until the operator signs off, so naming their command would advertise a
command that can only fail.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

LOCK_PATH: Final[Path] = Path(__file__).resolve().parents[2] / "config" / "model-packs.json"
"""Pack lock this table is generated from; tests read it back."""

PACK_COMMAND: Final[str] = "bazelisk run //:manage -- download-pack run --pack"
"""Operator command prefix for one pack, with the pack id appended."""

PACK_IDS: Final[dict[str, str]] = {
    "Kandinsky-ImageSR-2.0-INT8-ConvRot.safetensors": "kandinsky-imagesr",
    "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors": "qwen-edit-2511",
    "Qwen3VL-4B-Instruct-Q4_K_M.gguf": "describe-qwen3vl",
    "Wan21_T2V_14B_lightx2v_cfg_step_distill_lora_rank64.safetensors": "bernini",
    "ae.safetensors": "kandinsky-imagesr",
    "birefnet.safetensors": "birefnet-native",
    "birefnet_v2_dis5k_bf16.safetensors": "birefnet-v2",
    "clip_vision_h.safetensors": "wan-shared",
    "cogvideox_vae.safetensors": "void",
    "comfy_tatami_ao.safetensors": "tatami",
    "comfy_tatami_basecolor.safetensors": "tatami",
    "comfy_tatami_height.safetensors": "tatami",
    "comfy_tatami_normal.safetensors": "tatami",
    "comfy_tatami_roughness.safetensors": "tatami",
    "depth_anything_3_base.safetensors": "da3-base",
    "depth_anything_3_mono_large.safetensors": "da3-mono",
    "dino_v3_L_naf_fp32.safetensors": "pixal3d",
    "dino_v3_vit_h.safetensors": "triposplat",
    "dino_v3_vit_h_bf16.safetensors": "dino-vith",
    "direct3d_v3_1.1_1024_bf16.safetensors": "direct3d-v3",
    "direct3d_v3_1.1_1536_bf16.safetensors": "direct3d-v3",
    "direct3d_v3_1.1_512_bf16.safetensors": "direct3d-v3",
    "empty_pos_4b.pt": "gameasset-tex",
    "flux-2-klein-base-4b.safetensors": "gameasset-tex",
    "gameasset_tex_4b_decoder.pt": "gameasset-tex",
    "gameasset_tex_4b_lora_comfy.safetensors": "gameasset-tex",
    "idol_decoder_fp16.safetensors": "idol",
    "idol_fp16.safetensors": "idol",
    "ltx-2.5-22b-ic-lora-alpha-gen-0.9.safetensors": "ltx-alpha",
    "ltx-2.5-22b-ic-lora-clean-plate-1.0.safetensors": "ltx-cleanplate",
    "ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors": "ltx-layout",
    "ltx-2.5-22b-ic-lora-pixel-spatial-upscaler-x2-1.0.safetensors": "ltx-pixel-upscale",
    "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors": "ltx-upscaler",
    "marigold_v2_albedo_conditioning.safetensors": "tatami",
    "marigold_v2_albedo_vae.safetensors": "tatami",
    "marigold_v2_depth_conditioning.safetensors": "tatami",
    "marigold_v2_depth_log_stage2_vae.safetensors": "tatami",
    "marigold_v2_normals.safetensors": "marigold-normals",
    "marigold_v2_normals_conditioning.safetensors": "marigold-base",
    "marigold_v2_normals_vae.safetensors": "marigold-base",
    "ming-3.0-tts-0.5b_bf16.safetensors": "ming-tts-0.5b",
    "ming-3.0-tts-tiny_int8_convrot.safetensors": "ming-tts-tiny",
    "ming-3.0_audio_vae.safetensors": "ming-tts-vae",
    "ming_image_0.2_design_int8_convrot.safetensors": "ming-image",
    "ming_image_0.2_ling_mini_2.0_int8_convrot.safetensors": "ming-image",
    "ming_image_vae_bf16.safetensors": "ming-image",
    "mmproj-Qwen3VL-4B-Instruct-Q8_0.gguf": "describe-qwen3vl",
    "pixal3d_int8_convrot.safetensors": "pixal3d",
    "pixal3d_multiview_int8_convrot.safetensors": "pixal3d",
    "qwen-image-edit-2511-multiple-angles-lora.safetensors": "qwen-edit-angles",
    "qwen3.8_27b_w4a8.safetensors": "ming-prompt",
    "qwen_2.5_vl_7b_fp8_scaled.safetensors": "qwen-edit-2511",
    "qwen_4b_ace15.safetensors": "ace-xl",
    "qwen_image_edit_2509_int8_convrot.safetensors": "marigold-base",
    "qwen_image_edit_2511_int8_convrot.safetensors": "qwen-edit-2511",
    "qwen_image_vae.safetensors": "qwen-edit-2511",
    "raft_large_C_T_SKHT_V2-ff5fadd5.safetensors": "void",
    "relayvsr_flash_vae_x2_fp32.safetensors": "relayvsr",
    "relayvsr_x2_lightx2v_int8_convrot.safetensors": "relayvsr",
    "rife_v4.26.safetensors": "rife",
    "sam3.1_multiplex_fp16.safetensors": "sam31",
    "seedvr2_3b_int8_convrot.safetensors": "seedvr2-3b",
    "seedvr2_7b_int8_convrot.safetensors": "seedvr2-7b",
    "seedvr2_ema_vae_fp16.safetensors": "seedvr2-vae",
    "skintokens_bf16.safetensors": "skintokens",
    "t5xxl_fp16.safetensors": "void",
    "triposplat_fp16.safetensors": "triposplat",
    "triposplat_vae_decoder_fp16.safetensors": "triposplat",
    "void_pass1.safetensors": "void",
    "void_pass2.safetensors": "void",
    "wan2.1_vace_1.3B_fp16.safetensors": "wan-vace-1.3b",
    "wan2.2_bernini_r_high_noise_int8_convrot.safetensors": "bernini",
    "wan2.2_bernini_r_low_noise_int8_convrot.safetensors": "bernini",
    "wan2.2_fun_control_high_noise_14B_fp8_scaled.safetensors": "wan-fun-control",
    "wan2.2_fun_control_low_noise_14B_fp8_scaled.safetensors": "wan-fun-control",
    "wan2.2_fun_inpaint_high_noise_14B_fp8_scaled.safetensors": "wan-fun-inp",
    "wan2.2_fun_inpaint_low_noise_14B_fp8_scaled.safetensors": "wan-fun-inp",
    "wan2.2_fun_vace_high_noise_14B_fp8_scaled.safetensors": "wan-fun-vace",
    "wan2.2_fun_vace_low_noise_14B_fp8_scaled.safetensors": "wan-fun-vace",
    "wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors": "wan-i2v-a14b",
    "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors": "wan-i2v-fast",
    "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors": "wan-i2v-fast",
    "wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors": "wan-i2v-a14b",
    "wan2.2_s2v_14B_fp8_scaled.safetensors": "wan-s2v",
    "wan2.2_t2v_lightx2v_4steps_lora_v1.1_high_noise.safetensors": "wan-fun-vace",
    "wan2.2_t2v_lightx2v_4steps_lora_v1.1_low_noise.safetensors": "wan-fun-vace",
    "wan_2.1_vae.safetensors": "wan-shared",
    "wan_animate_2_distill_int8_convrot.safetensors": "wan-animate2",
    "wav2vec2_large_english_fp16.safetensors": "wan-s2v",
    "wevisone_vl_4b_int8_convrot.safetensors": "wevisone",
}
"""Destination basename to pack id. Every basename in the lock is unique."""


def pack_command(name: str) -> str:
    """Return the host command that fetches the pack owning a basename.

    Args:
        name: Model basename, with or without its destination folder.

    Returns:
        ``download-pack run --pack <id>`` for a locked basename, or the empty
        string when no pack in the lock owns it.
    """
    pack_id = PACK_IDS.get(Path(name).name)
    if pack_id is None:
        return ""
    return f"{PACK_COMMAND} {pack_id}"
