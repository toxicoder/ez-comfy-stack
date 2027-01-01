"""Comfy-core encyclopedia rows (samplers, loaders, I/O).

Helpers and combo catalogs live in :mod:`workflow_nodes_lib`.
"""

from __future__ import annotations


from workflow_nodes_lib import (
    NodeSpecs,
    _CLIP_TYPES,
    _CROP,
    _DEVICE,
    _SAMPLER_CHOICES,
    _SCHEDULER_CHOICES,
    _SEED_CONTROL,
    _UPSCALE,
    _WEIGHT_DTYPE,
    _n,
    _s,
    _w,
    ksampler_widgets,
)

def core_nodes() -> NodeSpecs:
    """Comfy-core loaders, latents, VAE, image I/O, notes.

    Returns:
        Node specs keyed by type.
    """
    widgets = ksampler_widgets()
    return {
        "KSampler": _n(
            "KSampler",
            "Denoise a latent for N steps at a CFG, sampler, and scheduler.",
            lab="Distilled Klein is CFG 1.0 / 4 steps / euler / simple. Raising CFG is not a quality knob. Wan 5B uses uni_pc and CFG 5. LTX distilled uses euler / simple / CFG 1.0 / 20 steps. ACE-Step uses 8 steps / CFG 1.0 / euler. TRELLIS uses 12 steps / CFG 7.5 / euler / normal.",
            sockets=[
                _s("model", "MODEL", "in", "UNET / transformer after any ModelSampling* patch."),
                _s("positive", "CONDITIONING", "in", "What to include (CLIP / ACE / LTX prompt)."),
                _s("negative", "CONDITIONING", "in", "What to avoid. Distilled Klein ignores this well - put constraints in the positive."),
                _s("latent_image", "LATENT", "in", "Noise canvas or encoded start image / video / audio latent."),
                _s("LATENT", "LATENT", "out", "Denoised latent for VAE decode."),
            ],
            widgets=widgets,
        ),
        "KSamplerAdvanced": _n(
            "KSampler (Advanced)",
            "Denoise a latent over a step range, with the noise knobs KSampler does not show.",
            lab="labs/opt-in/still-to-video-a14b holds both wan2.2_i2v high/low-noise FP8 UNETs, each behind its own lightx2v 4-step LoRA, and runs one 4-step timeline as two stages: the high-noise expert walks 0-2 with add_noise enabled, then the low-noise expert picks the same latent up at 2-4. That pass is CFG 1.0, euler / simple, MagCache off. There is no denoise widget here - start_at_step / end_at_step replace it, and a whole-clip pass reads as 0 to 10000.",
            sockets=[
                _s("model", "MODEL", "in", "One expert UNET. A split graph loads a second KSamplerAdvanced for the low-noise half."),
                _s("positive", "CONDITIONING", "in", "What to include."),
                _s("negative", "CONDITIONING", "in", "What to avoid."),
                _s("latent_image", "LATENT", "in", "Noise canvas, or the previous expert's half-denoised latent."),
                _s("LATENT", "LATENT", "out", "Denoised latent - still noisy when return_with_leftover_noise is enable."),
            ],
            widgets=[
                _w("add_noise", index=0, typ="COMBO", rng="enable / disable", desc="Draw fresh noise before the range runs.", gen="enable on every expert. disable denoises the latent exactly as it arrives, which is an img2img or upscale pass, not a first half.", choices=[("enable", "Add noise before start_at_step."), ("disable", "Denoise the incoming latent as-is.")]),
                _w("noise_seed", index=1, typ="INT", rng="0 ... 2^64-1; lab 42", desc="Random seed for the noise tensor.", gen="Same seed + same graph ~ same clip. Lab locks 42 on smokes. Both experts of a split read the same seed."),
                _w("control_after_generate", index=2, typ="COMBO", rng="fixed (lab)", desc="What happens to seed after Queue.", gen="fixed keeps iteration honest while you change the prompt.", choices=_SEED_CONTROL),
                _w("steps", index=3, typ="INT", rng="1-10000; A14B 4 total", desc="Iterations the step range is cut from.", gen="4 is the distilled A14B total, run as 0-2 then 2-4. start_at_step and end_at_step are indices inside this count, not a second step budget."),
                _w("cfg", index=4, typ="FLOAT", rng="0-100; Wan 5B 5, distilled A14B 1", desc="Classifier-free guidance scale.", gen="5 is the Wan 5B silent guidance; the distilled A14B pass runs 1, where the LoRA already carries the distillation. Raising CFG is the wrong quality lever on a distilled pass - use the prompt or the start image."),
                _w("sampler_name", index=5, typ="COMBO", rng="uni_pc (Wan 5B); euler (distilled A14B)", desc="ODE / SDE algorithm that removes noise.", gen="uni_pc is the Wan 5B silent default and the distilled A14B pass runs euler. Both experts of a split stay on the same sampler.", choices=_SAMPLER_CHOICES),
                _w("scheduler", index=6, typ="COMBO", rng="simple (most lab); normal (TRELLIS)", desc="How sigmas are spaced across steps.", gen="simple is the Wan pair. Do not copy karras from an SD1.5 recipe onto Wan.", choices=_SCHEDULER_CHOICES),
                _w("start_at_step", index=7, typ="INT", rng="0-10000; default 0", desc="First step this node denoises.", gen="0 runs the whole schedule, which is why a single-expert A14B pass carries KSampler's numbers here. In a split the low-noise expert starts where the high-noise expert stopped."),
                _w("end_at_step", index=8, typ="INT", rng="0-10000; default 10000", desc="Step the range stops at.", gen="Steps at and after this index never run, so 10000 means run to the end. A mid-schedule expert stops here."),
                _w("return_with_leftover_noise", index=9, typ="COMBO", rng="disable / enable", desc="Whether the range is forced to a full denoise.", gen="disable finishes the latent for VAE decode. enable keeps the leftover noise, which is the hand-off a dual-expert split needs before the low-noise expert.", choices=[("disable", "Force a full denoise at the end of the range."), ("enable", "Return the latent still holding noise.")]),
            ],
        ),
        "UNETLoader": _n(
            "Load Diffusion Model",
            "Load a standalone transformer/UNET from diffusion_models/.",
            lab="Lab files: flux-2-klein-4b-fp8.safetensors, wan2.2_ti2v_5B_fp16.safetensors, ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors. weight_dtype stays default.",
            sockets=[_s("MODEL", "MODEL", "out", "Denoiser weights.")],
            widgets=[
                _w("unet_name", index=0, desc="Checkpoint filename under MODELS_DIR diffusion_models.", gen="Wrong family = Queue error or a melted picture. Lab pins Apache Klein 4B. Klein 9B / FLUX.2-dev are opt-in NC. MiniMax is banned."),
                _w("weight_dtype", index=1, typ="COMBO", rng="default", desc="Cast at load.", gen="default keeps the file's dtype (Klein FP8, LTX INT8-convrot, Wan FP16).", choices=_WEIGHT_DTYPE),
            ],
        ),
        "CLIPLoader": _n(
            "Load CLIP",
            "Load a text encoder. The type combo must match the UNET family.",
            lab="Lab types: flux2 (Qwen3-4B), wan (UMT5), ltxv (Gemma4-with-proj). Wrong type is a Queue error, not a bad prompt. MiniMax type is banned.",
            sockets=[_s("CLIP", "CLIP", "out", "Text encoder for CLIPTextEncode / ACE / LTX.")],
            widgets=[
                _w("clip_name", index=0, desc="Filename under text_encoders.", gen="Must match the family (qwen_3_4b, umt5_xxl, gemma4-12b-with-proj)."),
                _w("type", index=1, typ="COMBO", desc="CLIPType enum. Picks tokenizer + template.", gen="flux2 wraps Klein strings in a Qwen chat template - do not paste <|im_start|>. wan is UMT5. ltxv is Gemma4-with-proj.", choices=_CLIP_TYPES),
                _w("device", index=2, typ="COMBO", rng="default", desc="Where to load the encoder.", gen="default uses GPU. cpu is a debug escape hatch.", choices=_DEVICE),
            ],
        ),
        "VAELoader": _n(
            "Load VAE",
            "Load the autoencoder that maps pixels <-> latents (and LTX audio).",
            lab="Do not mix families: flux2-vae, wan2.2_vae, ltx-2.5-video-vae-bf16, ltx-2.5-audio-vae-bf16.",
            sockets=[_s("VAE", "VAE", "out", "Encoder/decoder.")],
            widgets=[_w("vae_name", index=0, desc="Filename under vae/.", gen="Wrong VAE = color trash or a shape error.")],
        ),
        "CheckpointLoaderSimple": _n(
            "Load Checkpoint",
            "Load a single-file checkpoint that bundles MODEL + CLIP + VAE.",
            lab="ACE-Step 1.5 turbo AIO (ace_step_1.5_turbo_aio.safetensors) on every music graph.",
            sockets=[
                _s("MODEL", "MODEL", "out", "ACE denoiser (then ModelSamplingAuraFlow)."),
                _s("CLIP", "CLIP", "out", "ACE text encoder."),
                _s("VAE", "VAE", "out", "ACE audio VAE."),
            ],
            widgets=[_w("ckpt_name", index=0, desc="Filename under checkpoints/.", gen="Lab music is the turbo AIO. XL is opt-in via download-music --tier xl - swap only if you meant to.")],
        ),
        "CLIPVisionLoader": _n(
            "Load CLIP Vision",
            "Load an image encoder for TRELLIS.2 conditioning.",
            lab="Lab: dino_v3_vit_l.safetensors. Occupancy trellis.",
            sockets=[_s("CLIP_VISION", "CLIP_VISION", "out", "Vision tower.")],
            widgets=[_w("clip_name", index=0, desc="Vision checkpoint filename.", gen="DINOv3 ViT-L is the TRELLIS.2 pair. A text CLIP will not work here.")],
        ),
        "LoraLoaderModelOnly": _n(
            "Load LoRA (Model Only)",
            "Bend the diffusion model with a LoRA and leave the text encoder alone.",
            lab="Model-only chain: UNETLoader -> this -> ModelSamplingSD3 -> KSampler. LTX Union Control (download-ltx --tier iclora) is the only LoRA this stack downloads. There is no CLIP input, so a LoRA that also steers the prompt is not this node.",
            sockets=[
                _s("model", "MODEL", "in", "UNET straight from UNETLoader. Chain a second row for a second LoRA."),
                _s("MODEL", "MODEL", "out", "LoRA-bent model for ModelSampling* and the sampler."),
            ],
            widgets=[
                _w("lora_name", index=0, desc="Filename under loras/.", gen="Pick the file the tier downloaded. A LoRA trained on another family fights the UNET and melts the picture."),
                _w("strength_model", index=1, typ="FLOAT", rng="-100 to 100, step 0.01; default 1.0", desc="How hard the LoRA bends the model.", gen="1.0 is the neutral read. Below 1 softens it; a style that eats the prompt usually wants 0.6-0.8."),
            ],
        ),
        "CLIPTextEncode": _n(
            "CLIP Text Encode",
            "Turn a prompt string into CONDITIONING for the sampler.",
            lab="The dim CLIP box after Queue is this string. Prompt Enhance nodes rewrite it when Enhance is on.",
            sockets=[
                _s("clip", "CLIP", "in", "Matching family encoder."),
                _s("text", "STRING", "in", "Often wired from Prompt Enhance so the widget is a preview."),
                _s("CONDITIONING", "CONDITIONING", "out", "Positive or negative cond."),
            ],
            widgets=[_w("text", index=0, typ="STRING", desc="Prompt encoded by CLIP.", gen="Klein: sentences, subject -> place -> light -> camera. Wan I2V: motion + one camera only. LTX: present-tense paragraph with audio interleaved. Distilled Klein quality lives here, not in CFG.")],
        ),
        "TextEncodeQwenImage21": _n(
            "Text Encode Qwen Image 2.1",
            "Encode prompt and negative for Qwen-Image 2.1 and build its square latent.",
            lab="Labs opt-in only (labs/opt-in/still-qwen-image). This one node replaces the CLIP boxes plus the empty-latent node: Qwen 2.1 samples from a 64-channel latent at 16x, so nothing else on the graph can size the frame. Resolution is the only pixel control.",
            sockets=[
                _s("clip", "CLIP", "in", "Qwen3VL-8B text encoder (CLIPLoader type qwen_image)."),
                _s("prompt", "STRING", "in", "Wired from the sample-prompt node so the widget is a preview."),
                _s("negative_prompt", "STRING", "in", "Wired from Rewrite negative."),
                _s("vae", "VAE", "in", "Only used to encode reference images; a plain t2i Queue ignores it."),
                _s("positive", "CONDITIONING", "out", "Positive cond for KSampler."),
                _s("negative", "CONDITIONING", "out", "Negative cond for KSampler."),
                _s("latent", "LATENT", "out", "Square 64-channel noise canvas at resolution."),
            ],
            widgets=[
                _w("prompt", index=0, typ="STRING", desc="Prompt the Qwen3VL encoder sees.", gen="Plain sentences. Qwen 2.1 renders lettering poorly, so leave titles to a composite pass."),
                _w("negative_prompt", index=1, typ="STRING", desc="Negative list.", gen="Keep the stills negative; Rewrite negative rewrites it against the final positive."),
                _w("resolution", index=2, typ="INT", rng="32 - 4096, step 32", desc="Square side in pixels; the latent is resolution // 16.", gen="1024 is the published default. Multiples of 32 only. One number makes a square frame - there is no aspect-ratio widget on this node."),
            ],
        ),
        "EmptyFlux2LatentImage": _n(
            "Empty Flux.2 Latent",
            "Allocate a Klein / Flux.2 still latent (width x height x batch).",
            lab="Draft 768x432 batch 2. Hero / LTX feeders 1280x704. Portrait 1024x1280 or 768x1280. 1280x720 is OK for thumbnails, not for LTX feeders.",
            sockets=[_s("LATENT", "LATENT", "out", "Noise canvas for KSampler.")],
            widgets=[
                _w("width", index=0, typ="INT", rng="lab 768 / 1280 / 1024 / 432...", desc="Latent pixel width.", gen="Sets the still's width. Match the intended platform (16:9, 9:16, 1:1, 4:5)."),
                _w("height", index=1, typ="INT", desc="Latent pixel height.", gen="1280x704 is the LTX VAE grid (div32). 1280x720 is not."),
                _w("batch_size", index=2, typ="INT", rng="draft 2; others 1", desc="How many stills in one Queue.", gen="Draft uses 2 for a cheap fork. Heroes stay 1."),
            ],
        ),
        "EmptyLTXVLatentVideo": _n(
            "Empty LTX Latent Video",
            "Allocate a T2V LTX video latent (no start image).",
            lab="Width/height must be div32. Length must be 1+8n (193 for ~8 s Apps; 121 for 5 s film printers). ez_ltx_spatial snaps illegal values.",
            sockets=[_s("LATENT", "LATENT", "out", "Video latent (then concat with audio latent).")],
            widgets=[
                _w("width", index=0, typ="INT", rng="1280 (landscape) / 768 (shorts)", desc="Frame width.", gen="div32. 1280x720 will snap to 704."),
                _w("height", index=1, typ="INT", rng="704 / 1280", desc="Frame height.", gen="704 is the lab landscape printer."),
                _w("length", index=2, typ="INT", rng="193 Apps / 121 film = 1+8n", desc="Frame count.", gen="Standalone Apps default 193 @ 24 fps ~ 8.04 s. Film printers stay 121 (~5.04 s). 120 is illegal (VAE floors to 113). Do not type a 30/60/90 s latent."),
            ],
        ),
        "Wan22ImageToVideoLatent": _n(
            "Wan 2.2 Image to Video Latent",
            "Build a Wan 5B I2V latent from a start image (or empty for T2V).",
            lab="Smoke 832x480 x 121 frames. Shot graphs use 120 frames for concat. GIF 49 frames. VACE join 17 frames (1+8n).",
            sockets=[
                _s("vae", "VAE", "in", "wan2.2_vae."),
                _s("start_image", "IMAGE", "in", "Optional. T2V graphs leave LoadImage bypassed."),
                _s("LATENT", "LATENT", "out", "Video latent for KSampler."),
            ],
            widgets=[
                _w("width", index=0, typ="INT", rng="832 landscape / 480 portrait", desc="Frame width.", gen="832x480 is the Wan 5B smoke size. Larger melts GB10."),
                _w("height", index=1, typ="INT", desc="Frame height.", gen="Swap for 9:16 shorts (480x832)."),
                _w("length", index=2, typ="INT", rng="121 smoke / 120 shot / 49 GIF / 17 VACE", desc="Frame count.", gen="Duration = length / fps. 121 @ 24 fps is the 5 s smoke. Shot graphs use 120 so concat-shots stays 5.00 s."),
                _w("batch_size", index=3, typ="INT", rng="1", desc="Clips per Queue.", gen="Stay 1 on GB10."),
            ],
        ),
        "WanImageToVideo": _n(
            "Wan Image to Video",
            "Encode a start-image batch into Wan I2V conditioning and its latent canvas.",
            lab="Lab Wan pixels: 832x480 landscape, 480x832 portrait, 121 frames @ 24 fps for a 5 s take, 120 for shot concat, 49 for a GIF. The 5B TI2V graphs in this repo build the canvas with Wan22ImageToVideoLatent; the A14B graph takes this node, which is also the path that attaches concat_latent_image / concat_mask to both conditionings.",
            sockets=[
                _s("positive", "CONDITIONING", "in", "Wan positive cond (EZWanPromptEnhance / CLIPTextEncode)."),
                _s("negative", "CONDITIONING", "in", "Wan negative cond."),
                _s("vae", "VAE", "in", "wan2.2_vae."),
                _s("clip_vision_output", "CLIP_VISION_OUTPUT", "in", "Optional. CLIPVisionEncode output on the 2.1 I2V path."),
                _s("start_image", "IMAGE", "in", "Optional. Frame batch the clip starts from. T2V leaves it unwired."),
                _s("ref_pad_image", "IMAGE", "in", "Optional. Fills the padding frames instead of gray, anchoring identity without pinning frames."),
                _s("positive", "CONDITIONING", "out", "Positive with concat_latent_image / concat_mask attached."),
                _s("negative", "CONDITIONING", "out", "Negative carrying the same pair."),
                _s("latent", "LATENT", "out", "Video latent for the sampler."),
            ],
            widgets=[
                _w("width", index=0, typ="INT", rng="832 landscape / 480 portrait, step 16", desc="Frame width.", gen="832x480 is the Wan smoke size. Larger melts GB10."),
                _w("height", index=1, typ="INT", desc="Frame height.", gen="Swap for 9:16 shorts (480x832)."),
                _w("length", index=2, typ="INT", rng="1+8n; 121 smoke / 120 shot / 49 GIF / 17 VACE", desc="Frame count.", gen="Duration = length / fps. 121 @ 24 fps is the 5 s smoke. Shot graphs use 120 so concat-shots stays 5.00 s."),
                _w("batch_size", index=3, typ="INT", rng="1", desc="Clips per Queue.", gen="Stay 1 on GB10."),
            ],
        ),
        "WanVaceToVideo": _n(
            "Wan Vace To Video",
            "Build VACE control conditioning and a latent that can carry reference frames.",
            lab="video/silent/vace-join is the join smoke: 17 frames (1+8n, inside 16-24; even latents crash), MagCache off, download-wan --tier vace. strength stays 1.0. A reference_image grows the latent and trim_latent counts the frames to cut back.",
            sockets=[
                _s("positive", "CONDITIONING", "in", "Wan positive cond."),
                _s("negative", "CONDITIONING", "in", "Wan negative cond."),
                _s("vae", "VAE", "in", "wan2.2_vae."),
                _s("control_video", "IMAGE", "in", "Optional. Control clip. A short one is padded; unwired means flat gray, so nothing is controlled."),
                _s("control_masks", "MASK", "in", "Optional. 1 is reactive (regenerated from the prompt), 0 is inactive (kept as authored)."),
                _s("reference_image", "IMAGE", "in", "Optional. Identity reference. Adds latent frames and a matching trim_latent."),
                _s("positive", "CONDITIONING", "out", "Positive carrying vace_frames / vace_mask / vace_strength."),
                _s("negative", "CONDITIONING", "out", "Negative carrying the same VACE pair."),
                _s("latent", "LATENT", "out", "Video latent, reference frames included."),
                _s("trim_latent", "INT", "out", "Latent frames to drop when reference_image is wired. Feed it to TrimVideoLatent.trim_amount."),
            ],
            widgets=[
                _w("width", index=0, typ="INT", rng="832 landscape / 480 portrait, step 16", desc="Frame width.", gen="832x480 is the Wan smoke size. Larger melts GB10."),
                _w("height", index=1, typ="INT", desc="Frame height.", gen="Swap for 9:16 shorts (480x832)."),
                _w("length", index=2, typ="INT", rng="1+8n; 17 for the VACE join", desc="Frame count.", gen="17 is the vace-join smoke and stays inside 16-24. Even latents crash."),
                _w("batch_size", index=3, typ="INT", rng="1", desc="Clips per Queue.", gen="Stay 1 on GB10."),
                _w("strength", index=4, typ="FLOAT", rng="0.0-1000.0, step 0.01; lab 1.0", desc="How hard the VACE control steers the denoise.", gen="1.0 is the authored join value. Lower it when the control clip over-determines the shot."),
            ],
        ),
        "TrimVideoLatent": _n(
            "Trim Video Latent",
            "Drop the first N temporal latent frames from a video latent.",
            lab="Cut the reference frames WanVaceToVideo.trim_latent counts before VAEDecode, so the MP4 is the clip and not the reference plus the clip. 0 is a passthrough.",
            sockets=[
                _s("samples", "LATENT", "in", "Wan latent, typically WanVaceToVideo.latent."),
                _s("LATENT", "LATENT", "out", "The same latent with the first trim_amount frames gone."),
            ],
            widgets=[
                _w("trim_amount", index=0, typ="INT", rng="0-99999; default 0", desc="Temporal latent frames to drop.", gen="Wire it from WanVaceToVideo.trim_latent. These are latent frames, not pixel frames - the Wan VAE compresses time 4x, so one latent frame covers about four."),
            ],
        ),
        "EmptyAceStep1.5LatentAudio": _n(
            "Empty ACE-Step 1.5 Latent Audio",
            "Allocate an ACE-Step audio latent for N seconds.",
            lab="Draft is the cold-open bar length. Full is the pre-chorus bar length. Nill Bye albums are 64-210 s. Drive-through is 180-480 s built from 3-5 ACE passes of 63-93 s each, from per-take bar math, not a shared clock target. seconds is also a socket from PrimitiveNode so App Duration stays in one place.",
            sockets=[
                _s("seconds", "FLOAT", "in", "Wired from Song Duration primitive on music graphs."),
                _s("LATENT", "LATENT", "out", "Audio latent for KSampler."),
            ],
            widgets=[
                _w("seconds", index=0, typ="FLOAT", rng="draft / full / album plan", desc="Duration in seconds.", gen="Longer latents cost RAM/time linearly. Nill Bye stays 64-210 s. A Drive-through ACE pass stays 63-93 s inside a 180-480 s multi-pass take. Stay at the seeded length unless you have headroom."),
                _w("batch_size", index=1, typ="INT", rng="1", desc="Takes per Queue.", gen="Stay 1."),
            ],
        ),
        "EmptyTrellis2LatentStructure": _n(
            "Empty TRELLIS.2 Latent Structure",
            "Allocate a TRELLIS.2 structure latent (batch only).",
            lab="Occupancy trellis. Unload Klein first.",
            sockets=[_s("LATENT", "LATENT", "out", "Structure noise.")],
            widgets=[_w("batch_size", index=0, typ="INT", rng="1", desc="Meshes per Queue.", gen="Stay 1 on GB10.")],
        ),
        "ModelSamplingSD3": _n(
            "ModelSamplingSD3",
            "Patch a model with SD3-style flow-matching shift.",
            lab="Wan 5B graphs use shift 8.",
            sockets=[
                _s("model", "MODEL", "in", "Wan UNET."),
                _s("MODEL", "MODEL", "out", "Shifted model for KSampler."),
            ],
            widgets=[_w("shift", index=0, typ="FLOAT", rng="8 (lab Wan)", desc="Flow-matching shift.", gen="8 is the Wan 2.2 TI2V lab value. Changing it moves the noise schedule; do not copy SD3 defaults blindly.")],
        ),
        "ModelSamplingAuraFlow": _n(
            "ModelSamplingAuraFlow",
            "Patch ACE-Step with AuraFlow sampling shift.",
            lab="Every ACE graph uses shift 3.",
            sockets=[
                _s("model", "MODEL", "in", "ACE checkpoint MODEL."),
                _s("MODEL", "MODEL", "out", "Shifted ACE denoiser."),
            ],
            widgets=[_w("shift", index=0, typ="FLOAT", rng="3 (lab ACE)", desc="AuraFlow shift.", gen="3 is the ACE-Step 1.5 lab value. Higher shift changes timing/attack of the beat.")],
        ),
        "ConditioningZeroOut": _n(
            "Conditioning Zero Out",
            "Replace a conditioning with zeros (unconditional / empty negative).",
            lab="ACE graphs zero the negative so CFG 1.0 stays a true uncond skip.",
            sockets=[
                _s("conditioning", "CONDITIONING", "in", "Usually an unused negative encode."),
                _s("CONDITIONING", "CONDITIONING", "out", "Zeroed cond for KSampler.negative."),
            ],
        ),
        "ReferenceLatent": _n(
            "Reference Latent",
            "Pack an encoded image latent into positive conditioning (Klein edit).",
            lab="character-tweak, clay, dream-house-clay, before-after, time-of-day edits. denoise on those KSamplers stays 1.0; the reference owns structure.",
            sockets=[
                _s("conditioning", "CONDITIONING", "in", "Positive CLIP cond."),
                _s("latent", "LATENT", "in", "VAE-encoded start still."),
                _s("CONDITIONING", "CONDITIONING", "out", "Positive with reference latent attached."),
            ],
        ),
        "VAEDecode": _n(
            "VAE Decode",
            "Decode image/video latents to pixels.",
            sockets=[
                _s("samples", "LATENT", "in", "KSampler output (video or still)."),
                _s("vae", "VAE", "in", "Matching family VAE."),
                _s("IMAGE", "IMAGE", "out", "Frames or still."),
            ],
        ),
        "VAEEncode": _n(
            "VAE Encode",
            "Encode pixels to a latent (Klein edit / clay).",
            sockets=[
                _s("pixels", "IMAGE", "in", "Start still."),
                _s("vae", "VAE", "in", "flux2-vae."),
                _s("LATENT", "LATENT", "out", "Reference latent."),
            ],
        ),
        "VAEDecodeAudio": _n(
            "VAE Decode Audio",
            "Decode an ACE audio latent to AUDIO.",
            sockets=[
                _s("samples", "LATENT", "in", "ACE KSampler output."),
                _s("vae", "VAE", "in", "ACE VAE from the AIO checkpoint."),
                _s("AUDIO", "AUDIO", "out", "Waveform for SaveAudio."),
            ],
        ),
        "LoadImage": _n(
            "Load Image",
            "Load a still from Comfy input/ (or upload).",
            lab="I2V / edit graphs default example.png until you pick ez_still_*.png. App Mode shows Start image only when this node is wired.",
            sockets=[
                _s("IMAGE", "IMAGE", "out", "RGB still."),
                _s("MASK", "MASK", "out", "Alpha if present."),
            ],
            widgets=[
                _w("image", index=0, desc="Filename in input/.", gen="Point at the Klein still you just saved (ez_still_draft_*.png, ez_character_*.png, first.png)."),
                _w("upload", index=1, typ="COMBO", rng="image", desc="Upload widget type.", gen="Leave image. This is the choose-file control, not a generation knob."),
            ],
        ),
        "LoadAudio": _n(
            "Load Audio",
            "Load a wav/mp3 from input/.",
            lab="video/av/audio-to-video-8s defaults ez_a2v_bed.wav. Drop the file in ${COMFY_OUTPUT_DIR}/input.",
            sockets=[_s("AUDIO", "AUDIO", "out", "Waveform for LTXVAudioVAEEncode.")],
            widgets=[_w("audio", index=0, desc="Filename in input/.", gen="The original wav is muxed into the MP4 (no audio VAE decode on a2v).")],
        ),
        "SaveImage": _n(
            "Save Image",
            "Write PNG stills under the output folder.",
            sockets=[_s("images", "IMAGE", "in", "Decoded still or last-frame.")],
            widgets=[_w("filename_prefix", index=0, desc="Save prefix.", gen="Lab prefixes start with ez_. Last-frame savers on shot graphs feed concat-shots.")],
        ),
        "SaveAudio": _n(
            "Save Audio",
            "Write a FLAC/wav master.",
            lab="Music graphs pair this with SaveAudioMP3 and EZAudioMetadata. Stem mix uses ez_stem_mix.",
            sockets=[_s("audio", "AUDIO", "in", "Decoded ACE or mix.")],
            widgets=[_w("filename_prefix", index=0, desc="Save stem.", gen="Album tracks use NN - Song Title. Tags come from EZAudioMetadata.")],
        ),
        "SaveAudioMP3": _n(
            "Save Audio (MP3)",
            "Write an MP3 copy of the same take.",
            sockets=[_s("audio", "AUDIO", "in", "Same AUDIO as SaveAudio.")],
            widgets=[
                _w("filename_prefix", index=0, desc="Save stem (match FLAC).", gen="Same NN - Song Title as the FLAC."),
                _w("quality", index=1, typ="COMBO", rng="320k", desc="Bitrate preset.", gen="320k is the lab master. Lower bitrates are smaller and harsher on hats.", choices=[("320k", "Lab default."), ("192k", "Smaller, more artifacts."), ("128k", "Preview only.")]),
            ],
        ),
        "EZSnapImage": _n(
            "Snap image (div 16)",
            "Scale a still to the largest width and height that fit inside the source and are multiples of 16.",
            origin="ez_image",
            lab="photos/text-swap snaps the start image to the Flux.2 Klein VAE grid before VAEEncode. photos/background-swap also feeds EZEmptyFlux2FromImage.",
            sockets=[
                _s("image", "IMAGE", "in", "Source still."),
                _s("IMAGE", "IMAGE", "out", "Snapped still."),
            ],
            widgets=[],
        ),
        "EZEmptyFlux2FromImage": _n(
            "Empty Flux.2 from image",
            "Allocate an empty Flux.2 latent matching a still's snapped width and height.",
            origin="ez_image",
            lab="photos/background-swap uses this as KSampler.latent_image. The encoded source is a reference (photo, or a block study for Cubic block world), not the denoise start.",
            sockets=[
                _s("image", "IMAGE", "in", "Snapped still."),
                _s("LATENT", "LATENT", "out", "Empty Flux.2 noise canvas (div16, 128 channels)."),
            ],
            widgets=[],
        ),
        "EZImageUpscale": _n(
            "Upscale still",
            "Optional lanczos upscale after a still decode. none passes the tensor through.",
            origin="ez_image",
            lab="Wired before SaveImage on stills, creator stills, and DCC still plates. One App dropdown drives every output.",
            sockets=[
                _s("image", "IMAGE", "in", "Decoded still."),
                _s("IMAGE", "IMAGE", "out", "Possibly upscaled still."),
                _s("upscale", "STRING", "out", "Combo id for additional EZImageUpscale nodes."),
            ],
            widgets=[
                _w("upscale", index=0, typ="COMBO", rng="none / 2x / 4x / 4K", desc="Upscale mode.", gen="none is a passthrough. 2x and 4x are lanczos. 4K fits the still in a 3840x2160 box (portrait 2160x3840). No extra weights.", choices=[("none", "Pass through."), ("2x", "Double pixels."), ("4x", "Quadruple pixels."), ("4K", "Fit in a 4K box.")]),
            ],
        ),
        "EZMatchImageSize": _n(
            "Match image size",
            "Resize a still to another image's exact width and height.",
            origin="ez_image",
            lab="photos/text-swap restores the decode to the uploaded still's pixel size.",
            sockets=[
                _s("image", "IMAGE", "in", "Edited still."),
                _s("size_src", "IMAGE", "in", "Source still whose HxW is the target."),
                _s("IMAGE", "IMAGE", "out", "Edited still at source size."),
            ],
            widgets=[],
        ),
        "EZCubicCondition": _n(
            "Cubic or photo reference",
            "Attach the photo latent, or a people-erased block-study latent when the prompt rebuilds the place as cubes.",
            origin="ez_image",
            lab="photos/background-swap. Ordinary place swaps keep the encoded photo. Cubic block world erases the source people from the coarse block study before VAE-encoding, so Klein is not locked to photoreal surfaces and is not primed to cube the people. When the person segmenter cannot run, the encoded photograph is attached instead (photo-anchored people-kept rebuild), so the block world never deletes the people.",
            sockets=[
                _s("conditioning", "CONDITIONING", "in", "Positive CLIP conditioning before any reference."),
                _s("latent", "LATENT", "in", "VAE encode of the snapped photograph."),
                _s("image", "IMAGE", "in", "Snapped source still."),
                _s("vae", "VAE", "in", "Flux.2 VAE."),
                _s("prompt", "STRING", "in", "Enhance STRING. A link, not an App widget."),
                _s("CONDITIONING", "CONDITIONING", "out", "Conditioning with one reference latent."),
            ],
            widgets=[],
        ),
        "EZCutout": _n(
            "Cutout (BiRefNet)",
            "Matte a photo so one character or object can be reused: painted onto a backdrop, or lifted out with real alpha.",
            origin="ez_image",
            lab="photos/cutout, ahead of any 3d App, and photos/background-removal, which is the extract-into-an-asset graph. A busy room behind the product teaches the TRELLIS.2 structure stage that the room is part of the object. transparent is the only backdrop that writes genuine emptiness; every painted backdrop keeps save_mask opaque so the plate cannot key itself back out. Fail-soft: no weights, no timm/kornia/einops/transformers, or EZ_CUTOUT=0 passes the input through unchanged with a status line.",
            sockets=[
                _s("image", "IMAGE", "in", "Photo to matte - the original, not a crop."),
                _s("image", "IMAGE", "out", "Subject on the chosen backdrop, ready for LoadImage in a 3d App."),
                _s("matte", "IMAGE", "out", "Grey alpha copy so SaveImage can write the matte."),
                _s("mask", "MASK", "out", "Raw grown subject mask for anything that composites. (B, H, W) with one frame - the rank a Comfy MASK means."),
                _s("save_mask", "MASK", "out", "Alpha to feed InvertMask ahead of JoinImageWithAlpha: the real matte under transparent, an opaque grid under any painted colour. Wire this into the alpha path, never mask. Also (B, H, W) with one frame, because JoinImageWithAlpha sizes its batch as max(len(image), len(alpha)) and repeats both inputs up to it: a bare (H, W) grid is read as H frames and tiles the one cut H times."),
            ],
            widgets=[
                _w("backdrop", index=0, typ="COMBO", desc="What fills the pixels the subject leaves.", gen="white is the lab default: a clean plate reads as one object. grey is a neutral plate. green (#00B140) and blue (#0047BB) are chroma keys a compositor downstream pulls. transparent leaves the pixels alone so the joined alpha carries the emptiness - the only pick that writes real transparency, and only in a graph that wires save_mask through InvertMask and JoinImageWithAlpha. keep original changes nothing but the matte and mask. An unrecognised name blends as white.", choices=[("white", "Paint the vacated pixels white."), ("black", "Paint them black."), ("grey", "Paint them mid grey."), ("green", "Chroma green #00B140."), ("blue", "Chroma blue #0047BB."), ("transparent", "Keep the pixels; the alpha carries the emptiness."), ("keep original", "Keep every pixel; only matte and mask change.")]),
                _w("dilate", index=1, typ="INT", rng="0-32", desc="Grow the matte outward by this many pixels.", gen="2 keeps thin hair and product edges inside the cut."),
                _w("feather", index=2, typ="INT", rng="0-32", desc="Soften the matte edge over this many pixels.", gen="2 avoids a hard sticker outline on the cut still."),
            ],
        ),
        "EZReinsertPeople": _n(
            "Reinsert people",
            "Paste detected people from the source photo onto a cubic rebuild.",
            origin="ez_image",
            lab="photos/background-swap, between decode and match-to-source. Paste dilates the person mask ~2 px and feathers ~6 px, so people own their full silhouette and blend onto the plate. source is the full-resolution LoadImage still. Other prompts pass the plate through. When the segmenter cannot run (weights or torch missing, or `EZ_PERSON_MASK=off`) the plate passes through untouched and the swap stays photo-anchored (status `person mask missing`); people are never deleted.",
            sockets=[
                _s("plate", "IMAGE", "in", "Decoded still."),
                _s("source", "IMAGE", "in", "Full-resolution source still from LoadImage."),
                _s("prompt", "STRING", "in", "Enhance STRING. A link, not an App widget."),
                _s("IMAGE", "IMAGE", "out", "Plate with people pasted when the prompt is a cube rebuild."),
            ],
            widgets=[],
        ),
        "EZImageFormat": _n(
            "Format / platform",
            "Pick a Klein still canvas (aspect or named platform) and an optional Cinema Rack look recipe.",
            origin="ez_image",
            lab="photos/still-studio wires width/height/batch into EmptyFlux2LatentImage, hint into Enhance duration_hint, prefix into SaveImage, and look splice into Enhance context. Detail does not change size. Match input snaps aspect to a loaded still.",
            sockets=[
                _s("image", "IMAGE", "in", "Optional still used when Output size is Match input."),
                _s("width", "INT", "out", "Latent width (div16)."),
                _s("height", "INT", "out", "Latent height (div16)."),
                _s("batch", "INT", "out", "Batch size."),
                _s("hint", "STRING", "out", "Enhance duration / framing line."),
                _s("prefix", "STRING", "out", "SaveImage filename prefix."),
                _s("context", "STRING", "out", "Look-recipe splice for Enhance context."),
            ],
            widgets=[
                _w("format", index=0, typ="COMBO", rng="16:9 LTX feeder / platform jobs / Custom", desc="Aspect or named platform job.", gen="Preset writes pixels, save prefix, and Rewrite prompt framing. Custom uses Width x Height (snapped to div16, max 2048). Does not change the Detail rung, CLIP, or VAE.", choices_from="image_formats"),
                _w("look", index=1, typ="COMBO", rng="none", desc="Optional Cinema Rack starter.", gen="none leaves look to Style + Prompt. A pick splices Klein still language into Enhance context. Full 13-axis desk is labs/assist/cinema-rack.", choices_from="cinema_recipes"),
                _w("width", index=2, typ="INT", rng="16-2048, step 16", desc="Custom width.", gen="Used when Format is Custom. Presets ignore this widget at Queue."),
                _w("height", index=3, typ="INT", rng="16-2048, step 16", desc="Custom height.", gen="Used when Format is Custom. Presets ignore this widget at Queue."),
                _w("batch_size", index=4, typ="INT", rng="1-4", desc="How many stills in one Run.", gen="Large canvases stay at 1."),
                _w("size_mode", index=5, typ="COMBO", rng="Match input / Force format", desc="Match a loaded still's aspect, or keep Format / platform.", gen="Match input picks the nearest aspect catalog row when a still is loaded. Force format keeps the Format pick. No still: authored format. Detail does not change size."),
            ],
        ),
        "EZImageMode": _n(
            "Creator mode",
            "Pick one of 100 creator modes. Category filters Mode. Queue splices an instruction into Enhance context and selects t2i/edit/text_swap/identity/background_swap/background_edit plus a save prefix.",
            origin="ez_image",
            lab="photos/image-studio wires context into EZKleinPromptEnhance, enhance_mode into the Enhance mode widget, and prefix into SaveImage. Optional references stay optional. Iterate forces text-to-image, then edit once has_image is set.",
            sockets=[
                _s("context", "STRING", "in", "Optional look-recipe splice from EZImageFormat."),
                _s("has_image", "BOOLEAN", "in", "Presence flag from EZOptionalImage. Force input. Off while Iterate is on means the next Run is text-to-image."),
                _s("context", "STRING", "out", "Mode instruction plus incoming look splice, or the Iterate edit line."),
                _s("enhance_mode", "COMBO", "out", "t2i, edit, identity, text_swap, background_swap, or background_edit - same combo as EZKleinPromptEnhance.mode."),
                _s("prefix", "STRING", "out", "SaveImage filename prefix. ez_iterate while Iterate is on."),
            ],
            widgets=[
                _w("category", index=0, typ="COMBO", rng="Generate / Scene / Subject / ...", desc="Filter Creator mode.", gen="JS hides modes outside this category. Python run() uses Mode even if Category is stale. Ignored for mode and prefix while Iterate is on.", choices_from="image_mode_categories"),
                _w("mode", index=1, typ="COMBO", rng="Photoreal still / Background swap / Change text / ...", desc="Creator preset.", gen="Sets Enhance mode, save prefix, and a locked instruction. Empty reference stills never error. Ignored while Iterate is on.", choices_from="image_modes"),
                _w("iterate", index=2, typ="BOOLEAN", rng="false", desc="Text-to-image, then edit the saved still.", gen="Off keeps creator mode. On: no reference is t2i (prefix ez_iterate); a reference is an edit. The App copies the saved still into the reference after Run. Clear the reference to start from text again."),
                _w("run_summary", index=3, typ="STRING", rng="multiline", desc="This run. Values Queue will send.", gen="Display only. Python run() ignores it. The App fills it from POST /ez_image/studio-preview before Run."),
            ],
        ),
        "EZOptionalImage": _n(
            "Optional reference stills",
            "Optional example or reference stills. Empty is valid - Queue without a file.",
            origin="ez_image",
            lab="Klein T2I Apps attach a present still via EZKleinRefCanvas. Three upload pickers plus one wired batch; every one of them may stay empty.",
            sockets=[
                _s("image", "IMAGE", "in", "Optional wired still or batch, for an upstream node instead of a picked file."),
                _s("image", "IMAGE", "out", "Every present still as one batch, or empty."),
                _s("count", "INT", "out", "How many stills are present. A wired batch counts its batch size."),
                _s("has_image", "BOOLEAN", "out", "True when at least one still is present and references are not muted."),
            ],
            widgets=[
                _w("filename", index=0, typ="COMBO", rng="empty / input stills", desc="First still. Upload, drop, or pick one already on the drive. Empty is valid.", gen="Empty Queues a T2I. A pick loads from input/. Choose from outputs copies a durable file into input/. The reference card shows a thumbnail per slot."),
                _w("use_references", index=1, typ="BOOLEAN", rng="true", desc="Use references / References off.", gen="The mute. Off sends nothing to the model and queues text-to-image while keeping every pick, so the same setup can be A/B run. Any new pick turns it back on."),
                _w("filename_2", index=2, typ="COMBO", rng="empty / input stills", desc="Second still. Same picker as the first.", gen="Filled slots pass hidden ones. The App reveals this slot with + Add reference. Duplicate filenames are counted once."),
                _w("filename_3", index=3, typ="COMBO", rng="empty / input stills", desc="Third still. Same picker as the first.", gen="Revealed by + Add reference. Readable or missing files fail soft to text-to-image."),
            ],
        ),
        "EZKleinRefCanvas": _n(
            "Klein canvas (optional ref)",
            "Pass the empty Flux2 latent, or VAE-encode a still and attach ReferenceLatent.",
            origin="ez_image",
            lab="Fail-soft: empty still or encode errors pass the empty latent through. Never raises.",
            sockets=[
                _s("latent", "LATENT", "in", "Empty Flux2 canvas."),
                _s("vae", "VAE", "in", "Flux2 VAE."),
                _s("image", "IMAGE", "in", "Optional start still."),
                _s("has_image", "BOOLEAN", "in", "Presence flag from EZOptionalImage."),
                _s("latent", "LATENT", "out", "Empty or reference-attached latent."),
                _s("image", "IMAGE", "out", "The still batch, or empty."),
            ],
            widgets=[
                _w("has_image", index=0, typ="BOOLEAN", rng="false", desc="Presence flag when unwired.", gen="Lab graphs wire this from EZOptionalImage. Off = T2I."),
                _w("max_refs", index=1, typ="INT", rng="1 to 4, default 3", desc="How many stills to attach as references.", gen="Encodes the batch once, then chains ReferenceLatent per still up to this cap. One still behaves as a single reference. An encode failure passes the empty latent through."),
            ],
        ),
        "EZDescribeImage": _n(
            "Describe reference still",
            "Fail-soft caption for models that are not multimodal. Empty without VL weights.",
            origin="ez_image",
            lab="This stack returns an empty caption (no VL GGUF). Klein graphs use EZKleinRefCanvas instead.",
            sockets=[
                _s("image", "IMAGE", "in", "Optional still."),
                _s("caption", "STRING", "out", "Caption, or empty."),
            ],
            widgets=[
                _w("has_image", index=0, typ="BOOLEAN", rng="false", desc="Presence flag.", gen="Off or missing VL weights -> empty string."),
            ],
        ),
        "EZVideoFormat": _n(
            "Format / platform (video)",
            "Pick a Wan or LTX clip canvas (aspect or named platform).",
            origin="ez_image",
            lab="Wan and LTX printers wire width/height into Wan22ImageToVideoLatent, LTXVImgToVideo, or EmptyLTXVLatentVideo. Hint feeds Enhance duration_hint on non-loop graphs. Duration writes LTX length (default 8 s). Detail does not change size. Match input snaps aspect to a loaded still.",
            sockets=[
                _s("image", "IMAGE", "in", "Optional still used when Output size is Match input."),
                _s("width", "INT", "out", "Latent width (Wan div16, LTX div32)."),
                _s("height", "INT", "out", "Latent height (Wan div16, LTX div32)."),
                _s("hint", "STRING", "out", "Enhance duration / framing line."),
                _s("prefix", "STRING", "out", "Optional filename prefix (often unwired)."),
            ],
            widgets=[
                _w("family", index=0, typ="COMBO", rng="Wan 5B / LTX-2.5", desc="Which VAE grid to use.", gen="Wan snaps div16 (max 1024). LTX snaps div32 (max 1280). App Mode hides this - occupancy already picks the model.", choices_from="video_families"),
                _w("format", index=1, typ="COMBO", rng="16:9 YouTube / 9:16 Shorts / Custom", desc="Aspect or named platform job.", gen="Preset writes pixels and Rewrite prompt framing. Custom uses Width x Height. Does not change the Detail rung, length, CLIP, or VAE.", choices_from="video_formats"),
                _w("width", index=2, typ="INT", rng="16-1280", desc="Custom width.", gen="Used when Format is Custom. Presets ignore this widget at Queue. LTX Custom snaps 720->704."),
                _w("height", index=3, typ="INT", rng="16-1280", desc="Custom height.", gen="Used when Format is Custom. Presets ignore this widget at Queue."),
                _w("size_mode", index=4, typ="COMBO", rng="Match input / Force format", desc="Match a loaded still's aspect, or keep Format / platform.", gen="Match input picks the nearest family aspect row when a still is loaded. Force format keeps the Format pick. No still in the graph: the authored format is what you get. Detail does not change size."),
                _w("duration_s", index=5, typ="COMBO", rng="5 / 8 / 10 / 12 seconds", desc="LTX clip length.", gen="Default 8 seconds (193 frames, 1+8n). Frontend writes latent length. Wan 5B stays 5 seconds. Film printers stay 5 seconds / 121."),
            ],
        ),
        "ImageScale": _n(
            "Upscale Image",
            "Resize a still to a target width/height.",
            lab="guides/clay-plates scales one clay into 704 / 1:1 / 4:5 / 9:16.",
            sockets=[
                _s("image", "IMAGE", "in", "Source still."),
                _s("IMAGE", "IMAGE", "out", "Scaled still."),
            ],
            widgets=[
                _w("upscale_method", index=0, typ="COMBO", rng="lanczos", desc="Resample filter.", gen="lanczos is the lab plate scaler.", choices=_UPSCALE),
                _w("width", index=1, typ="INT", desc="Target width.", gen="Must match the plate (1280, 1024, 768)."),
                _w("height", index=2, typ="INT", desc="Target height.", gen="704 for LTX feeders; 1280 for 4:5 / 9:16."),
                _w("crop", index=3, typ="COMBO", rng="center", desc="Crop mode.", gen="center keeps the subject in frame when aspect changes.", choices=_CROP),
            ],
        ),
        "ImageFromBatch": _n(
            "Image From Batch",
            "Pick one frame out of a decoded video batch.",
            lab="Last-frame savers: index 120 on 121-frame LTX (0-based last), 119 on 120-frame Wan shots.",
            sockets=[
                _s("image", "IMAGE", "in", "Decoded frame batch."),
                _s("IMAGE", "IMAGE", "out", "Single frame."),
            ],
            widgets=[
                _w("batch_index", index=0, typ="INT", rng="120 (LTX 121) / 119 (Wan 120)", desc="0-based frame index.", gen="Must be length-1 for the last frame. Off-by-one here breaks shot continuity."),
                _w("length", index=1, typ="INT", rng="1", desc="How many frames to take.", gen="Stay 1 (one still)."),
            ],
        ),
        "InvertMask": _n(
            "Invert Mask",
            "Flip a MASK: out = 1.0 - mask. No widgets.",
            lab="photos/background-removal puts it between EZCutout.save_mask and JoinImageWithAlpha, which keys on the inverse of what you hand it. Keeping the flip in a node named Invert is deliberate - the polarity quirk stays visible on the canvas instead of hiding inside the first-party cut.",
            sockets=[
                _s("mask", "MASK", "in", "MASK to flip - 1 means keep."),
                _s("MASK", "MASK", "out", "1.0 - mask at the same rank and the same HxW. It is arithmetic, so it never repairs a rank the input arrived with."),
            ],
            widgets=[],
        ),
        "JoinImageWithAlpha": _n(
            "Join Image with Alpha",
            "Attach a MASK as the alpha channel of an IMAGE, returning a 4-channel tensor. No widgets.",
            lab="photos/background-removal, ahead of the EZImageUpscale rung so one Upscale pick scales RGB and alpha together. It computes alpha = 1.0 - mask, so feed it an InvertMask output, not the matte directly, and it bilinear-resizes the mask to the image's own size, so a matte can never arrive at the wrong HxW. Stock SaveImage has no mask input at the pinned tag - the (H, W, 4) tensor is what makes Pillow write RGBA. At that same tag it opens with batch_size = max(len(image), len(alpha)) and repeats both inputs up to that batch, so an alpha without a frame dim inflates the batch and the file count: a (H, W) grid is read as H frames, the one cut tiles H times, and SaveImage writes a PNG per entry. Hand it a (B, H, W) MASK with one frame - which is what EZCutout's sockets are.",
            sockets=[
                _s("image", "IMAGE", "in", "RGB still that carries the alpha."),
                _s("alpha", "MASK", "in", "Inverted matte (1 = transparent) as (B, H, W) with one frame. Resized to image HxW by this node."),
                _s("IMAGE", "IMAGE", "out", "4-channel tensor. SaveImage writes it as RGBA."),
            ],
            widgets=[],
        ),
        "PrimitiveNode": _n(
            "Primitive",
            "A typed constant (string or float) with seed-style control.",
            lab="Music Duration (FLOAT) and Prompt Forge Context (STRING). widgets[1] is always control_after_generate.",
            sockets=[_s("value", "FLOAT|STRING", "out", "Wired into duration / context / lyrics.")],
            widgets=[
                _w("value", index=0, typ="FLOAT|STRING", desc="The constant.", gen="FLOAT seconds drive ACE latent length. STRING context is bible/research for Enhance."),
                _w("control_after_generate", index=1, typ="COMBO", rng="fixed", desc="Whether the primitive mutates after Queue.", gen="fixed keeps duration/context pinned.", choices=_SEED_CONTROL),
            ],
        ),
        "Note": _n(
            "Note",
            "On-canvas operator note (not executed).",
            lab="Every lab graph has one. Purpose, models, sampler, occupancy, run steps.",
            widgets=[_w("text", index=0, desc="Markdown-ish operator note.", gen="Does not affect pixels. Read it before Queue.")],
        ),
        "MarkdownNote": _n(
            "Markdown Note",
            "Rendered markdown note (90s shot maps).",
            widgets=[_w("text", index=0, desc="Markdown body.", gen="Does not affect pixels. 90s films put the beat table here.")],
        )
    }
