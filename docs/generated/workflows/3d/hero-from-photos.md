---
title: "3D - Hero from Photos"
description: "One Klein still to one textured TRELLIS.2 hero mesh. Upsample 1024."
tags: [workflows, generated, comfyui, 3d]
---

# 3D - Hero from Photos

**What's on this page**

- **Purpose, occupancy, and models** from the on-canvas Note
- **Graph flow** (groups when the canvas is large)
- **Every node id** on this graph
- **Node parameter reference** for each type, with this graph's values and the other legal choices

**What this enables**

- **Queuing this filename** with known widgets
- **Changing a parameter** with a documented generation effect

**Who this is for:** studio users who loaded `3d/hero-from-photos` from Apps or Workflows.

> Generated from `workflows/_lab/3d/hero-from-photos.json`. Do not hand-edit this file. Re-run `bazelisk run //docs:docs`.

## Purpose

Occupancy **trellis**. Outputs under `${COMFY_OUTPUT_DIR}`. Unload the previous family before Queue.

```text
## 3d/hero-from-photos

One Klein still -> one textured hero mesh: structure, shape, the 1024 upsample, then the texture pass paints the geometry. This is the entry point of the lane when you have a single good plate and want a single good asset.

Source: `LoadImage` with a Klein still (`ez_still_*.png` or a clay plate). The App row exposes the source image, the upsample `target_resolution`, the texture pass steps, and the `SaveGLB` prefix, so a Run can be retuned without opening the graph.

UNET: `trellis_2_int8_convrot.safetensors`. CLIP vision: `dino_v3_vit_l.safetensors` (DINOv3 license, opt-in pack). Structure decode stays at 32.

Upsample `target_resolution` is an int and ComfyUI only accepts 1024-2048 in steps of 128; this graph runs the 1024 floor.

Batch stays 1 and the mesh converts through MeshToFile3D, which keeps only batch item 0 - raise the batch on `3d/character-batch` instead. SaveGLB writes the mesh to `output/assets/objects/_lab-hero/hero_NNNNN_.glb`; MeshToFile3D only converts in memory. Do not mint an Asset Bible row from this graph.

Queue `3d/multi-image-asset` when one plate is not enough and the object needs several views fused.

DINOv3 is Meta's custom commercial-friendly license - not Apache. MIT TRELLIS weights without DINOv3 cannot Queue.

Occupancy: trellis - stop Blender desk, LTX, Wan, Klein denoise. One GB10 job.
```

## How to Queue

1. `bazelisk run //:manage -- start` so `_lab` is seeded
2. Load **3d/hero-from-photos** from **Apps** or **Workflows**
3. Read the on-canvas Note, change widgets, Queue

Do not edit raw `_lab` JSON. Save keepers under `_user/`.

## Graph

```mermaid
flowchart LR
  N1["Operator note"]
  N2["Hero still"]
  N3["Occupancy gate"]
  N4["Unload models (pass IMAGE)"]
  N5["DINOv3 ViT-L"]
  N6["TRELLIS.2 INT8"]
  N7["Shape VAE"]
  N8["Texture VAE"]
  N9["Trellis2 conditioning"]
  N10["Empty structure x1"]
  N11["KSampler (structure)"]
  N12["Decode structure 32"]
  N13["Shape stage"]
  N14["KSampler (shape)"]
  N15["Upsample 1024"]
  N16["KSampler (1024)"]
  N17["Decode shape"]
  N18["Texture stage"]
  N19["KSampler (texture)"]
  N20["Decode texture"]
  N21["Paint mesh"]
  N22["To GLB bytes"]
  N23["Save GLB"]
  N24["Detail"]
  N25["Check models"]
  N2 --> N3
  N3 --> N4
  N4 --> N9
  N5 --> N9
  N6 --> N11
  N6 --> N14
  N6 --> N16
  N6 --> N19
  N7 --> N12
  N7 --> N15
  N7 --> N17
  N8 --> N20
  N9 --> N11
  N9 --> N13
  N10 --> N11
  N11 --> N12
  N12 --> N13
  N13 --> N14
  N13 --> N15
  N14 --> N15
  N15 --> N16
  N15 --> N18
  N16 --> N17
  N16 --> N18
  N17 --> N21
  N17 --> N20
  N18 --> N19
  N19 --> N20
  N20 --> N21
  N21 --> N22
  N22 --> N23
```

## Nodes on this graph

| Id | Title | Type | Group |
| --- | --- | --- | --- |
| 1 | Operator note | `Note` | NOTE |
| 2 | Hero still | `LoadImage` | INPUT |
| 3 | Occupancy gate | `EZDCCOccupancyGate` | INPUT |
| 4 | Unload models (pass IMAGE) | `EZUnloadModels` | SETTINGS |
| 5 | DINOv3 ViT-L | `CLIPVisionLoader` | MODEL |
| 6 | TRELLIS.2 INT8 | `UNETLoader` | MODEL |
| 7 | Shape VAE | `VAELoader` | MODEL |
| 8 | Texture VAE | `VAELoader` | MODEL |
| 9 | Trellis2 conditioning | `Trellis2Conditioning` | PROMPT |
| 10 | Empty structure x1 | `EmptyTrellis2LatentStructure` | SETTINGS |
| 11 | KSampler (structure) | `KSampler` | SETTINGS |
| 12 | Decode structure 32 | `VaeDecodeStructureTrellis2` | OUTPUT |
| 13 | Shape stage | `Trellis2ShapeStage` | OUTPUT |
| 14 | KSampler (shape) | `KSampler` | SETTINGS |
| 15 | Upsample 1024 | `Trellis2UpsampleStage` | OUTPUT |
| 16 | KSampler (1024) | `KSampler` | SETTINGS |
| 17 | Decode shape | `VaeDecodeShapeTrellis` | OUTPUT |
| 18 | Texture stage | `Trellis2TextureStage` | OUTPUT |
| 19 | KSampler (texture) | `KSampler` | SETTINGS |
| 20 | Decode texture | `VaeDecodeTextureTrellis` | OUTPUT |
| 21 | Paint mesh | `PaintMesh` | OUTPUT |
| 22 | To GLB bytes | `MeshToFile3D` | OUTPUT |
| 23 | Save GLB | `SaveGLB` | OUTPUT |
| 24 | Detail | `EZQuality` | QUALITY |
| 25 | Check models | `EZModelCheck` | QUALITY |

## Node parameter reference

Every unique node type on this graph. Widgets are in lab JSON order. Choices are ComfyUI v0.50.0 / lab `INPUT_TYPES` - not SD1.5 folklore.

### `Note` - Note

On-canvas operator note (not executed).

!!! warning "Lab notes"

    Every lab graph has one. Purpose, models, sampler, occupancy, run steps.

#### `text`

Type `STRING`.

Markdown-ish operator note.

**How it affects generation:** Does not affect pixels. Read it before Queue.

**This graph:** `## 3d/hero-from-photos One Klein still -> one textured hero mesh: structure, shape, the 1024 upsample, then the texture pass paints the geometry. This is the entry point of the lane when you have a s...`

```text
## 3d/hero-from-photos

One Klein still -> one textured hero mesh: structure, shape, the 1024 upsample, then the texture pass paints the geometry. This is the entry point of the lane when you have a single good plate and want a single good asset.

Source: `LoadImage` with a Klein still (`ez_still_*.png` or a clay plate). The App row exposes the source image, the upsample `target_resolution`, the texture pass steps, and the `SaveGLB` prefix, so a Run can be retuned without opening the graph.

UNET: `trellis_2_int8_convrot.safetensors`. CLIP vision: `dino_v3_vit_l.safetensors` (DINOv3 license, opt-in pack). Structure decode stays at 32.

Upsample `target_resolution` is an int and ComfyUI only accepts 1024-2048 in steps of 128; this graph runs the 1024 floor.

Batch stays 1 and the mesh converts through MeshToFile3D, which keeps only batch item 0 - raise the batch on `3d/character-batch` instead. SaveGLB writes the mesh to `output/assets/objects/_lab-hero/hero_NNNNN_.glb`; MeshToFile3D only converts in memory. Do not mint an Asset Bible row from this graph.

Queue `3d/multi-image-asset` when one plate is not enough and the object needs several views fused.

DINOv3 is Meta's custom commercial-friendly license - not Apache. MIT TRELLIS weights without DINOv3 cannot Queue.

Occupancy: trellis - stop Blender desk, LTX, Wan, Klein denoise. One GB10 job.
```

### `LoadImage` - Load Image

Load a still from Comfy input/ (or upload).

!!! warning "Lab notes"

    I2V / edit graphs default example.png until you pick ez_still_*.png. App Mode shows Start image only when this node is wired.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `IMAGE` | out | `IMAGE` | RGB still. |
| `MASK` | out | `MASK` | Alpha if present. |

#### `image`

Type `STRING`.

Filename in input/.

**How it affects generation:** Point at the Klein still you just saved (ez_still_draft_*.png, ez_character_*.png, first.png).

**This graph:** `example.png`

#### `upload`

Type `COMBO`. Range / default: image.

Upload widget type.

**How it affects generation:** Leave image. This is the choose-file control, not a generation knob.

**This graph:** `image`

### `EZDCCOccupancyGate` - Occupancy gate

Pass-through IMAGE that fail-closes on occupancy XOR. Does not start Compose.

!!! warning "Lab notes"

    Missing .occupancy.json passes. idle / blender-desk / llm-desk / mismatch fail.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `image` | in | `IMAGE` | Still to gate. |
| `image` | out | `IMAGE` | Same still if occupancy matches. |

#### `required_mode`

Type `COMBO`.

Heavy GPU mode that must already be entered.

**How it affects generation:** klein / wan / ltx / trellis. Pick the family you are about to Queue.

**This graph:** `trellis`

**Other choices**

| Choice | What it does |
| --- | --- |
| `klein` | Klein 4B stills. |
| `trellis` | TRELLIS.2. |
| `wan` | Wan 5B. |
| `ltx` | LTX-2.5. |

### `EZUnloadModels` - Unload models

Pass-through IMAGE that unloads diffusion models first.

!!! warning "Lab notes"

    Frees the previous UNET before the Trellis load, so two model families never share the GB10.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `image` | in | `IMAGE` | Identity still. |
| `image` | out | `IMAGE` | Same still after unload. |

No widgets. Sockets only.

### `CLIPVisionLoader` - Load CLIP Vision

Load an image encoder for TRELLIS.2 conditioning.

!!! warning "Lab notes"

    Lab: dino_v3_vit_l.safetensors. Occupancy trellis.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `CLIP_VISION` | out | `CLIP_VISION` | Vision tower. |

#### `clip_name`

Type `STRING`.

Vision checkpoint filename.

**How it affects generation:** DINOv3 ViT-L is the TRELLIS.2 pair. A text CLIP will not work here.

**This graph:** `dino_v3_vit_l.safetensors`

### `UNETLoader` - Load Diffusion Model

Load a standalone transformer/UNET from diffusion_models/.

!!! warning "Lab notes"

    Lab files: flux-2-klein-4b-fp8.safetensors, wan2.2_ti2v_5B_fp16.safetensors, ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors. weight_dtype stays default.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `MODEL` | out | `MODEL` | Denoiser weights. |

#### `unet_name`

Type `STRING`.

Checkpoint filename under MODELS_DIR diffusion_models.

**How it affects generation:** Wrong family = Queue error or a melted picture. Lab pins Apache Klein 4B. Klein 9B / FLUX.2-dev are opt-in NC. MiniMax is banned.

**This graph:** `trellis_2_int8_convrot.safetensors`

#### `weight_dtype`

Type `COMBO`. Range / default: default.

Cast at load.

**How it affects generation:** default keeps the file's dtype (Klein FP8, LTX INT8-convrot, Wan FP16).

**This graph:** `default`

**Other choices**

| Choice | What it does |
| --- | --- |
| `default` | Load weights as stored. Lab UNETLoader always uses this. |
| `fp8_e4m3fn` | Cast to FP8 e4m3fn. Can save memory; may shift Klein/LTX quality. |
| `fp8_e4m3fn_fast` | FP8 e4m3fn with fast optimizations. |
| `fp8_e5m2` | Cast to FP8 e5m2. |

### `VAELoader` - Load VAE

Load the autoencoder that maps pixels <-> latents (and LTX audio).

!!! warning "Lab notes"

    Do not mix families: flux2-vae, wan2.2_vae, ltx-2.5-video-vae-bf16, ltx-2.5-audio-vae-bf16.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `VAE` | out | `VAE` | Encoder/decoder. |

#### `vae_name`

Type `STRING`.

Filename under vae/.

**How it affects generation:** Wrong VAE = color trash or a shape error.

| Instance | Value |
| --- | --- |
| Shape VAE | `trellis_2_shape_vae_bf16.safetensors` |
| Texture VAE | `trellis_2_texture_vae_bf16.safetensors` |

### `Trellis2Conditioning` - TRELLIS.2 Conditioning

Encode a still with CLIP Vision into TRELLIS positive/negative.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `clip_vision_model` | in | `CLIP_VISION` | DINOv3 ViT-L. |
| `image` | in | `IMAGE` | Klein still. |
| `positive` | out | `CONDITIONING` | Shape/texture positive. |
| `negative` | out | `CONDITIONING` | Negative. |

No widgets. Sockets only.

### `EmptyTrellis2LatentStructure` - Empty TRELLIS.2 Latent Structure

Allocate a TRELLIS.2 structure latent (batch only).

!!! warning "Lab notes"

    Occupancy trellis. Unload Klein first.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `LATENT` | out | `LATENT` | Structure noise. |

#### `batch_size`

Type `INT`. Range / default: 1.

Meshes per Queue.

**How it affects generation:** Stay 1 on GB10.

**This graph:** `1`

### `KSampler` - KSampler

Denoise a latent for N steps at a CFG, sampler, and scheduler.

!!! warning "Lab notes"

    Distilled Klein is CFG 1.0 / 4 steps / euler / simple. Raising CFG is not a quality knob. Wan 5B uses uni_pc and CFG 5. LTX distilled uses euler / simple / CFG 1.0 / 20 steps. ACE-Step uses 8 steps / CFG 1.0 / euler. TRELLIS uses 12 steps / CFG 7.5 / euler / normal.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `model` | in | `MODEL` | UNET / transformer after any ModelSampling* patch. |
| `positive` | in | `CONDITIONING` | What to include (CLIP / ACE / LTX prompt). |
| `negative` | in | `CONDITIONING` | What to avoid. Distilled Klein ignores this well - put constraints in the positive. |
| `latent_image` | in | `LATENT` | Noise canvas or encoded start image / video / audio latent. |
| `LATENT` | out | `LATENT` | Denoised latent for VAE decode. |

#### `seed`

Type `INT`. Range / default: 0 ... 2^64-1; lab 42.

Random seed for the noise tensor.

**How it affects generation:** Same seed + same graph ~ same picture or clip. Lab locks 42 on smokes so drafts are comparable.

| Instance | Value |
| --- | --- |
| KSampler (structure) | `42` |
| KSampler (shape) | `42` |
| KSampler (1024) | `42` |
| KSampler (texture) | `43` |

#### `control_after_generate`

Type `COMBO`. Range / default: fixed (lab).

What happens to seed after Queue.

**How it affects generation:** fixed keeps iteration honest while you change the prompt.

**This graph (all 4 instances):** `fixed`

**Other choices**

| Choice | What it does |
| --- | --- |
| `fixed` | Keep this seed on the next Queue. Lab default for reproducible stills and 5 s prints. |
| `increment` | Add 1 after Queue. Use for a sequence of variations. |
| `decrement` | Subtract 1 after Queue. |
| `randomize` | Draw a new seed after Queue. Exploration only. |

#### `steps`

Type `INT`. Range / default: 1-10000; Klein distilled 4; LTX 20; Wan 20; ACE 8; TRELLIS 12.

Denoising iterations.

**How it affects generation:** More steps refine detail with diminishing returns. Distilled Klein is authored at 4 - raising steps is slower, not a quality knob. Do not raise LTX/Wan toward a 90 s denoise.

**This graph (all 4 instances):** `12`

#### `cfg`

Type `FLOAT`. Range / default: 0-100; Klein/LTX/ACE 1.0; Wan 5; TRELLIS 7.5.

Classifier-free guidance scale.

**How it affects generation:** Distilled Klein is CFG 1.0 - raising CFG is the wrong quality lever (use the Positive prompt, resolution, or still-hero). Wan silent 5B uses CFG 5. TRELLIS structure uses 7.5. At CFG 1.0 Comfy skips the negative pass.

| Instance | Value |
| --- | --- |
| KSampler (structure) | `7.5` |
| KSampler (shape) | `7.5` |
| KSampler (1024) | `7.5` |
| KSampler (texture) | `1` |

#### `sampler_name`

Type `COMBO`. Range / default: euler (most lab); uni_pc (Wan).

ODE / SDE algorithm that removes noise.

**How it affects generation:** euler is the lab still/AV/ACE default. uni_pc is the Wan 5B silent default. Ancestral/SDE samplers add extra randomness and weaken seed lock.

**This graph (all 4 instances):** `euler`

**Other choices**

| Choice | What it does |
| --- | --- |
| `euler` | First-order ODE. Lab default for Klein, LTX, ACE, and most stills. Fast and stable at CFG 1.0. |
| `euler_cfg_pp` | Euler with CFG++. Rarely needed on distilled Klein (CFG is already 1.0). |
| `euler_ancestral` | Adds ancestral noise each step. More variation; weaker exact seed lock. |
| `euler_ancestral_cfg_pp` | Ancestral Euler with CFG++. |
| `heun` | Second-order Heun. Slower, sometimes smoother; not a lab default. |
| `heunpp2` | Higher-order Heun variant. |
| `exp_heun_2_x0` | Exponential Heun (x0 prediction). |
| `exp_heun_2_x0_sde` | Exponential Heun SDE. Extra stochasticity. |
| `dpm_2` | DPM-Solver-2. Two function evals per step. |
| `dpm_2_ancestral` | Ancestral DPM-2. |
| `lms` | Linear multistep. Older; keep for experiments only. |
| `dpm_fast` | Fast DPM. Coarse, good for previews. |
| `dpm_adaptive` | Adaptive DPM. Step count is a hint, not a hard budget. |
| `dpmpp_2s_ancestral` | DPM++ 2S ancestral. Common SD1.5 pick; not a Klein default. |
| `dpmpp_2s_ancestral_cfg_pp` | DPM++ 2S ancestral with CFG++. |
| `dpmpp_sde` | DPM++ SDE. Stochastic, slower. |
| `dpmpp_sde_gpu` | DPM++ SDE on GPU noise. |
| `dpmpp_2m` | DPM++ 2M. Smooth; often used on SD-family, not distilled Klein. |
| `dpmpp_2m_cfg_pp` | DPM++ 2M with CFG++. |
| `dpmpp_2m_sde` | DPM++ 2M SDE. |
| `dpmpp_2m_sde_gpu` | DPM++ 2M SDE GPU noise. |
| `dpmpp_2m_sde_heun` | DPM++ 2M SDE Heun. |
| `dpmpp_2m_sde_heun_gpu` | DPM++ 2M SDE Heun GPU. |
| `dpmpp_3m_sde` | DPM++ 3M SDE. |
| `dpmpp_3m_sde_gpu` | DPM++ 3M SDE GPU. |
| `ddpm` | Classic DDPM. Slow; do not use on 121-frame LTX. |
| `lcm` | Latent Consistency. Needs an LCM-tuned model; not lab Klein/Wan/LTX. |
| `ipndm` | iPNDM multistep. |
| `ipndm_v` | iPNDM (v-prediction). |
| `deis` | DEIS multistep. |
| `cfgpp_ud10_ab` | CFG++ UD10 AB. Added in ComfyUI 0.35; not a lab default. |
| `res_multistep` | Res multistep. Some turbo recipes. |
| `res_multistep_cfg_pp` | Res multistep CFG++. |
| `res_multistep_ancestral` | Ancestral res multistep. |
| `res_multistep_ancestral_cfg_pp` | Ancestral res multistep CFG++. |
| `gradient_estimation` | Gradient-estimation sampler. |
| `gradient_estimation_cfg_pp` | Gradient-estimation CFG++. |
| `er_sde` | ER-SDE sampler. |
| `seeds_2` | SEEDS-2. |
| `seeds_3` | SEEDS-3. |
| `sa_solver` | SA-Solver. |
| `sa_solver_pece` | SA-Solver PECE. |
| `ddim` | DDIM. Deterministic; not a lab default. |
| `uni_pc` | UniPC. Lab Wan 5B silent graphs use this with CFG 5. |
| `uni_pc_bh2` | UniPC BH2 variant. |

#### `scheduler`

Type `COMBO`. Range / default: simple (most lab); normal (TRELLIS).

How sigmas are spaced across steps.

**How it affects generation:** simple is even spacing and matches distilled Klein / LTX / ACE. normal is the TRELLIS pair. Do not copy karras from an SD1.5 recipe onto Klein.

| Instance | Value |
| --- | --- |
| KSampler (structure) | `normal` |
| KSampler (shape) | `normal` |
| KSampler (1024) | `simple` |
| KSampler (texture) | `normal` |

**Other choices**

| Choice | What it does |
| --- | --- |
| `simple` | Even sigma spacing. Lab default for Klein, Wan, LTX, and ACE. |
| `normal` | Linear timestep schedule. TRELLIS structure/texture stages use this. |
| `karras` | Karras sigmas. Often sharper on SD-family; not the lab default. |
| `exponential` | Exponential sigma decay. |
| `sgm_uniform` | SGM uniform. SD3-family default; Wan uses ModelSamplingSD3 shift instead. |
| `ddim_uniform` | Uniform DDIM schedule. |
| `beta` | Beta-distribution timesteps. |
| `linear_quadratic` | Linear then quadratic (Mochi-style). |
| `kl_optimal` | KL-optimal sigma curve. |

#### `denoise`

Type `FLOAT`. Range / default: 0-1; lab 1.0.

Fraction of the latent to replace with denoised signal.

**How it affects generation:** 1.0 is full generation (T2I / T2V / ACE). Values below 1 keep structure from an encoded start image (Klein edit / clay). Lab I2V uses dedicated latent nodes, not denoise<1 on empty noise.

**This graph (all 4 instances):** `1`

### `VaeDecodeStructureTrellis2` - TRELLIS.2 Decode Structure

Decode structure latent to voxels.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `samples` | in | `LATENT` | Structure latent. |
| `vae` | in | `VAE` | TRELLIS VAE. |
| `voxel` | out | `VOXEL` | Voxel grid. |

#### `resolution`

Type `COMBO`. Range / default: 32 or 64; lab 32.

Voxel grid size.

**How it affects generation:** 32 is the lab structure decode. 64 is the only other upstream option and is the finer grid.

**This graph:** `32`

**Other choices**

| Choice | What it does |
| --- | --- |
| `32` | Lab default. |
| `64` | Finer voxel grid; slower. |

### `Trellis2ShapeStage` - TRELLIS.2 Shape Stage

Sample structure from a voxel latent.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `positive` | in | `CONDITIONING` | Vision cond. |
| `negative` | in | `CONDITIONING` | Negative. |
| `voxel` | in | `VOXEL` | Structure decode voxels. |
| `positive` | out | `CONDITIONING` | Pass-through. |
| `negative` | out | `CONDITIONING` | Pass-through. |
| `LATENT` | out | `LATENT` | Shape latent. |

No widgets. Sockets only.

### `Trellis2UpsampleStage` - TRELLIS.2 Upsample Stage

Upsample the shape latent toward 1024.

!!! warning "Lab notes"

    Lab queues the 1024 floor. download-3d --tier trellis2.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `positive` | in | `CONDITIONING` | Cond. |
| `negative` | in | `CONDITIONING` | Cond. |
| `shape_latent` | in | `LATENT` | Shape latent. |
| `vae` | in | `VAE` | TRELLIS VAE. |
| `positive` | out | `CONDITIONING` | Cond. |
| `negative` | out | `CONDITIONING` | Cond. |
| `LATENT` | out | `LATENT` | Upsampled shape. |

#### `target_resolution`

Type `INT`. Range / default: 1024-2048 step 128; lab 1024.

Structure resolution the upsampled shape stage renders at.

**How it affects generation:** ComfyUI accepts only 1024-2048 in steps of 128 and defaults to 1024; every lab 3D graph queues that floor. There is no 512 or 256 on this widget (the old lab note about 512 predates the rename).

**This graph:** `1024`

### `VaeDecodeShapeTrellis` - TRELLIS Decode Shape

Decode shape latent to a mesh.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `samples` | in | `LATENT` | Shape latent. |
| `vae` | in | `VAE` | VAE. |
| `mesh` | out | `MESH` | Untextured mesh. |
| `shape_subdivides` | out | `SHAPE_SUBDIVIDES` | Subdivision payload for texture decode. |

No widgets. Sockets only.

### `Trellis2TextureStage` - TRELLIS.2 Texture Stage

Sample voxel colors for the mesh.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `positive` | in | `CONDITIONING` | Cond. |
| `negative` | in | `CONDITIONING` | Cond. |
| `shape_latent` | in | `LATENT` | Shape. |
| `positive` | out | `CONDITIONING` | Cond. |
| `negative` | out | `CONDITIONING` | Cond. |
| `LATENT` | out | `LATENT` | Texture latent. |

No widgets. Sockets only.

### `VaeDecodeTextureTrellis` - TRELLIS Decode Texture

Decode texture latent to voxel colors.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `samples` | in | `LATENT` | Texture latent. |
| `vae` | in | `VAE` | VAE. |
| `shape_subdivides` | in | `SHAPE_SUBDIVIDES` | From shape decode. |
| `voxel_colors` | out | `VOXEL` | Colors for PaintMesh. |

No widgets. Sockets only.

### `PaintMesh` - Paint Mesh

Apply voxel colors onto the mesh.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `mesh` | in | `MESH` | Shape mesh. |
| `voxel_colors` | in | `VOXEL` | Decoded colors. |
| `mesh` | out | `MESH` | Painted mesh. |

No widgets. Sockets only.

### `MeshToFile3D` - Mesh to File 3D

Build the GLB payload in memory. No widgets; writes nothing.

!!! warning "Lab notes"

    A graph must end MeshToFile3D -> SaveGLB to get a file on disk: this node only builds the payload, SaveGLB writes it.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `mesh` | in | `MESH` | Painted mesh. |
| `model_3d` | out | `FILE_3D_GLB` | GLB payload for SaveGLB. |

No widgets. Sockets only.

### `SaveGLB` - Save 3D Model

Write the .glb under the output folder. Output node; no output sockets.

!!! warning "Lab notes"

    Every 3d/* App writes assets/objects/_lab-<name>/<stem>, so the five meshes land in one directory. Needs MeshToFile3D upstream.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `mesh` | in | `MESH` | MultiType socket: accepts MESH or any FILE_3D_* payload. Lab wires MeshToFile3D's model_3d into it. |

#### `filename_prefix`

Type `STRING`.

Output stem under the ComfyUI output folder.

**How it affects generation:** Every 3d/* graph lands the .glb under <output>/assets/objects/... The directory part of the prefix is created on demand. Hidden prompt and extra_pnginfo are injected by the backend and are not widgets.

**This graph:** `assets/objects/_lab-hero/hero`

### `EZQuality` - Detail

Per-graph Detail ladder. Three named rungs (Draft / Standard / Final) plus Custom; JS writes family-specific sampler, UNET, CLIP, and VAE widgets, or refuses the apply.

!!! warning "Lab notes"

    Per-graph Detail ladder. presets.py is the only rung definition and the frontend reads a table generated from it. Every family that has a ladder offers the same three named rungs plus custom, and standard and custom both write nothing - standard means leaving the graph exactly as this App ships it, and custom means sending the widgets exactly as they are - so neither is ever refused. Draft and final are write-or-refuse: any write that cannot land (weight not in that loader's options, widget not built, a graph of another family, a banned weight) refuses the whole apply, the row keeps its previous rung, and the caption names every reason plus the host command that stages the missing file. Nothing is substituted for a weight that is not on disk, and the Python and JS paths refuse the same set. The caption is DERIVED from the live widgets, never from the rung name: <stack> - <steps> steps - CFG <cfg> - <license>, with the CFG term omitted on a family whose ladder has no CFG. When the widgets do not hold what the rung wrote the line is prefixed 'Edited: ' and each differing term says what the rung sets, and a graph no rung row describes reads as custom, which is what Queue sends in that state. At Queue the rung is re-applied only when the row moved since the last successful write, so a hand edit is never silently overwritten; a refused re-apply refuses Queue with the same caption. A rung never writes size (no EZImageFormat or width / height / format widget) and never writes a weight outside its own family, so Klein 9B and FLUX.2-dev are unreachable from a rung. A graph the ladder cannot write - no sampler and no loader to reach, or a family with no rungs (llm, none, Wan 14B) - carries no row at all, and a node whose mode is nonzero is ignored. Retired ids (lab, high, ultra, max, Free Commercial Use (<$10M), flux3-*, qwen-*) stay accepted input and normalize onto a rung; none is selectable. custom is selectable and normalizes onto itself. An explicit --quality that nothing recognizes is refused and named; an unrecognized value a graph recorded falls back to standard. Never --tier quality.

| Socket | Dir | Type | What it carries |
| --- | --- | --- | --- |
| `quality` | out | `STRING` | Selected rung id. |

#### `quality`

Type `COMBO`. Range / default: standard.

Selected rung. The App row label mirrors the caption as Detail - <caption>, so the row states the steps, CFG, weights, and license Queue sends.

**How it affects generation:** Draft and final write steps, CFG where the family owns it, and the UNETLoader / CLIPLoader / VAELoader names on every sampler and loader instance the family reaches in the graph; standard writes nothing. Any write that cannot land refuses the apply whole rather than claiming a swap the prompt does not contain. A rung never touches the Width / Height or Duration widgets and never writes a weight outside its own family (Klein 9B and FLUX.2-dev are unreachable). On Klein, draft is the nvfp4 4B build at 4 steps / CFG 1.0 and final is the base 4B fp8 at 24 steps / CFG 3.5. Wan / LTX / film / audio / trellis move steps only, never CFG or weights, and the trellis ladder writes the three guided stages, leaving the unguided texture stage (CFG 1) on its authored steps. The opt-in FLUX 3 graphs (labs/opt-in/still-flux3-*) step 16 / 50 at CFG 1.0 / 3.5 across their INT8 and NVFP4 builds (gated pull: download-image --tier flux3 / flux3-base / flux3-nvfp4), and the opt-in Qwen graph (labs/opt-in/still-qwen-image) does the same across its turbo and base INT8 builds (download-image --tier qwen-image*); neither ladder reaches outside its own family.

**This graph:** `standard`

**Other choices**

| Choice | What it does |
| --- | --- |
| `draft` | Quick look. Klein 4B nvfp4, 4 steps, CFG 1.0. Steps 12 on Wan / LTX / film, 4 on audio, 8 on the guided TRELLIS stages. |
| `standard` | What this App ships tuned for. Writes nothing, everywhere, so it always applies and is never refused. |
| `final` | Best this App's own stack can do. Klein 4B base fp8, 24 steps, CFG 3.5. Steps 32 on Wan / LTX / film, 24 on audio, 28 on the guided TRELLIS stages. |

### `EZModelCheck` - Check models

Manual disk check for occupancy + Detail weights. Queue does not run this node.

!!! warning "Lab notes"

    Click Check models (canvas button or App occupancy chip). Reports Ready, or missing files plus the host download command. Not an output node.

#### `status`

Type `STRING`.

Last check result.

**How it affects generation:** JS overwrites after Check models. Queue ignores this node.

**This graph:** `Click Check models. Queue does not run this node.`
