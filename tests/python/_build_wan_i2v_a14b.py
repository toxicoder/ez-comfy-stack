#!/usr/bin/env python3
"""Rebuild workflows/_lab/labs/opt-in/still-to-video-a14b.json onto the real
two-expert Wan 2.2 A14B I2V recipe.

The committed graph built the canvas with core Wan22ImageToVideoLatent, which
emits the 48-channel latent of the 5B TI2V model, fed it to one KSampler fed by
the high-noise UNET, left the low-noise UNET with an empty link list, and titled
that sampler "KSampler 8-step Lightning" while no LoRA loader existed anywhere.
This builder loads the committed graph, swaps the stand-in for WanImageToVideo,
inserts the two Lightning LoRA loaders and the low-noise ModelSamplingSD3,
replaces the KSampler with the pair of KSamplerAdvanced rows the template
templates/video_wan2_2_14B_i2v.json uses, and writes it back. Idempotent: a
second run writes the same bytes apart from the layout pass's ``revision`` bump.

Not imported by pytest (leading underscore). Run from repo root:

  python3 tests/python/_build_wan_i2v_a14b.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from _lab_layout import finalize_layout
from _lab_paths import lab_json
from _stamp_app_mode import stamp_suite_graph
from _wire_format import wire_lab_graph

ROOT = Path(__file__).resolve().parents[2]

LAB_REL = "labs/opt-in/still-to-video-a14b"
"""The lab-relative id ``lab_json`` resolves and ``extra.lab_rel`` carries."""

HIGH_UNET_ID = 1
"""Node id of the high-noise UNETLoader, kept as-is."""

LOW_UNET_ID = 16
"""Node id of the low-noise UNETLoader, kept and now connected."""

VIDEO_ID = 8
"""Node id WanImageToVideo takes over from Wan22ImageToVideoLatent."""

SHIFT_HIGH_ID = 9
"""Node id of the high-noise ModelSamplingSD3, now fed by the LoRA loader."""

LOW_SAMPLER_ID = 10
"""Node id the low-noise KSamplerAdvanced takes over from KSampler."""

HIGH_LORA_ID = 20
"""Node id of the high-noise LoraLoaderModelOnly."""

LOW_LORA_ID = 21
"""Node id of the low-noise LoraLoaderModelOnly."""

SHIFT_LOW_ID = 22
"""Node id of the low-noise ModelSamplingSD3."""

HIGH_SAMPLER_ID = 23
"""Node id of the high-noise KSamplerAdvanced."""

NEW_LINK_IDS = (19, 20, 21, 22, 23, 24, 25)
"""Link ids the seven added rows take.

Absolute, never derived from ``last_link_id``: a derived id grows by seven on
every run, so the second write would differ from the first and the builder
would stop being idempotent.
"""

POS: dict[int, list[int]] = {
    HIGH_LORA_ID: [1460, 560],
    SHIFT_HIGH_ID: [1460, 720],
    LOW_LORA_ID: [1460, 840],
    SHIFT_LOW_ID: [1460, 1000],
    HIGH_SAMPLER_ID: [1900, 560],
    LOW_SAMPLER_ID: [1900, 940],
}
"""Seed canvas positions for the rows this builder adds, keyed by node id.

``_upsert`` drops these for a row the committed graph already carries, so they
seed rows 20-23 and are never written over a settled position. The band they
name is the one column the committed graph leaves to no group.
"""

STEPS = 4
"""Total steps the distilled pair walks; also ``extra.lab_a14b.steps``."""

FRAME_RATE = 16
"""``VHS_VideoCombine`` frame rate. The committed graph wrote 24."""

LAYOUT_PASSES = 8
"""How many times ``finalize_layout`` may run before the builder gives up."""

LOW_STAGE_GROUP_ID = 4
"""The group that titled the low-noise expert unwired."""

PROMPT = (
    "Slow dolly in toward the start-image subject. Gentle motion in fabric, hair, "
    "or foliage. Keep the start-image identity locked. Keep every object and "
    "surface from the start image; do not redesign. One continuous take. dolly in. "
    "No audio."
)
"""The shot prompt, carried by both the CLIPTextEncode widget and the sample.

The committed text promised "a five-second take at 24 fps". The graph builds a
121-frame canvas and combines it at 16 fps, which is 7.5 seconds, so the prompt
now describes the shot and leaves the frame rate to the widgets that hold it.
"""

RECIPE = "7.5 seconds, 16 fps"
"""The Enhance node's recipe label, which named the old 24 fps take."""


def _load(path: Path) -> dict[str, Any]:
    """Read a serialized Comfy graph."""
    graph: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return graph


def _settled(graph: dict[str, Any]) -> str:
    """Serialized graph with ``revision`` dropped: the layout's change probe."""
    probe = {key: value for key, value in graph.items() if key != "revision"}
    return json.dumps(probe, sort_keys=True)


def _settle(graph: dict[str, Any]) -> None:
    """Run the layout pass until it stops moving anything.

    ``finalize_layout`` refits a group bounding box from the nodes inside it and
    moves nodes out of the box it just grew, so a single pass over a graph that
    grew five rows leaves groups the next pass reorganizes again: the second
    write stopped matching the first. Iterating to a fixed point makes the
    written graph a fixed point of the pass, which is what keeps a rerun
    byte-identical apart from the ``revision`` counter.
    """
    previous = ""
    for _ in range(LAYOUT_PASSES):
        finalize_layout(graph)
        current = _settled(graph)
        if current == previous:
            return
        previous = current
    print(f"warning: layout did not settle in {LAYOUT_PASSES} passes", file=sys.stderr)


def _dump(path: Path, graph: dict[str, Any]) -> None:
    """Run the repo's wire / stamp / layout passes, then write the graph."""
    wire_lab_graph(graph)
    stamp_suite_graph(graph)
    _settle(graph)
    path.write_text(json.dumps(graph, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def _node(
    graph: dict[str, Any], ntype: str, title: str | None = None
) -> dict[str, Any]:
    """First node of ``ntype``, optionally pinned by title."""
    nodes: list[dict[str, Any]] = graph["nodes"]
    for node in nodes:
        if node.get("type") != ntype:
            continue
        if title is None or node.get("title") == title:
            return node
    raise KeyError(f"{ntype} {title}")


def _upsert(graph: dict[str, Any], node: dict[str, Any]) -> None:
    """Replace the node carrying ``node``'s id, or append it.

    A row that already exists keeps its ``pos``. The layout pass has already
    resolved where that row sits, so resetting it here hands the pass a canvas
    it has to reorganize again, and every rerun then lands a few pixels off the
    run before it. ``POS`` only seeds a row this builder is adding.
    """
    for index, existing in enumerate(graph["nodes"]):
        if existing.get("id") == node["id"]:
            node["pos"] = existing.get("pos", node["pos"])
            graph["nodes"][index] = node
            return
    graph["nodes"].append(node)


def _lora_node(node_id: int, lora_name: str, title: str) -> dict[str, Any]:
    """One LoraLoaderModelOnly row: model in, MODEL out, no CLIP input.

    Widget order is lora_name then strength_model, the two the node schema
    records; strength stays at the neutral 1.0 the distilled pair ships with.
    """
    return {
        "id": node_id,
        "type": "LoraLoaderModelOnly",
        "pos": POS[node_id],
        "size": [360, 82],
        "flags": {},
        "order": 15 if node_id == HIGH_LORA_ID else 16,
        "mode": 0,
        "inputs": [{"name": "model", "type": "MODEL", "link": None}],
        "outputs": [{"name": "MODEL", "type": "MODEL", "links": [], "slot_index": 0}],
        "properties": {
            "Node name for S&R": "LoraLoaderModelOnly",
            "cnr_id": "comfy-core",
        },
        "widgets_values": [lora_name, 1.0],
        "title": title,
    }


def _shift_node(node_id: int, order: int, stage: str) -> dict[str, Any]:
    """One ModelSamplingSD3 row at the distilled shift of 5.0.

    The committed high-noise row carried 8, which is the shift for the 5B
    single-expert path; the two-expert distilled recipe shifts at 5.0.

    Args:
        node_id: Canvas id of the row.
        order: Execution order the layout pass expects.
        stage: "high noise" or "low noise", the expert this shift tunes. Two
            rows of one class may not share a title, so the stage names it.
    """
    return {
        "id": node_id,
        "type": "ModelSamplingSD3",
        "pos": POS[node_id],
        "size": [210, 58],
        "flags": {},
        "order": order,
        "mode": 0,
        "inputs": [{"name": "model", "type": "MODEL", "link": None}],
        "outputs": [{"name": "MODEL", "type": "MODEL", "links": [], "slot_index": 0}],
        "properties": {"Node name for S&R": "ModelSamplingSD3", "cnr_id": "comfy-core"},
        "widgets_values": [5.0],
        "title": f"Shift {stage}",
    }


def _video_node() -> dict[str, Any]:
    """The WanImageToVideo row that replaces the 5B latent stand-in.

    Input order is the node schema's: positive, negative, vae, then the three
    optional image slots (clip_vision_output, start_image, ref_pad_image), of
    which this graph wires only start_image. Widget order is width, height,
    length, batch_size. Outputs are positive, negative, latent - the two
    conditionings come back with concat_latent_image / concat_mask attached,
    which is what makes this node the A14B path rather than the 5B one.

    Node 8 keeps its committed position: it already sits in the SETTINGS group,
    and moving it would refit that group and drag nodes 12 and 13 with it.
    """
    return {
        "id": VIDEO_ID,
        "type": "WanImageToVideo",
        "pos": [3256, 678],
        "size": [280, 178],
        "flags": {},
        "order": 7,
        "mode": 0,
        "inputs": [
            {"name": "positive", "type": "CONDITIONING", "link": None},
            {"name": "negative", "type": "CONDITIONING", "link": None},
            {"name": "vae", "type": "VAE", "link": None},
            {
                "name": "clip_vision_output",
                "shape": 7,
                "type": "CLIP_VISION_OUTPUT",
                "link": None,
            },
            {"name": "start_image", "shape": 7, "type": "IMAGE", "link": None},
            {"name": "ref_pad_image", "shape": 7, "type": "IMAGE", "link": None},
        ],
        "outputs": [
            {"name": "positive", "type": "CONDITIONING", "links": [], "slot_index": 0},
            {"name": "negative", "type": "CONDITIONING", "links": [], "slot_index": 1},
            {"name": "latent", "type": "LATENT", "links": [], "slot_index": 2},
        ],
        "properties": {"Node name for S&R": "WanImageToVideo", "cnr_id": "comfy-core"},
        "widgets_values": [832, 480, 121, 1],
        "title": "Video size & length",
    }


def _sampler_node(
    node_id: int, add_noise: str, start_at: int, end_at: int
) -> dict[str, Any]:
    """One KSamplerAdvanced row of the two-expert split.

    Ten widget values, in the node's own order: add_noise, noise_seed,
    control_after_generate, steps, cfg, sampler_name, scheduler, start_at_step,
    end_at_step, return_with_leftover_noise. There is no denoise widget - the
    step range replaces it. The high row stops at step 2 and hands its leftover
    noise forward through its own LATENT output, so no Set/CombineNoise node is
    needed.
    """
    return {
        "id": node_id,
        "type": "KSamplerAdvanced",
        "pos": POS[node_id],
        "size": [320, 300],
        "flags": {},
        "order": 17 if node_id == HIGH_SAMPLER_ID else 18,
        "mode": 0,
        "inputs": [
            {"name": "model", "type": "MODEL", "link": None},
            {"name": "positive", "type": "CONDITIONING", "link": None},
            {"name": "negative", "type": "CONDITIONING", "link": None},
            {"name": "latent_image", "type": "LATENT", "link": None},
        ],
        "outputs": [{"name": "LATENT", "type": "LATENT", "links": [], "slot_index": 0}],
        "properties": {
            "Node name for S&R": "KSamplerAdvanced",
            "cnr_id": "comfy-core",
        },
        "widgets_values": [
            add_noise,
            42,
            "fixed",
            STEPS,
            1.0,
            "euler",
            "simple",
            start_at,
            end_at,
            "enable" if node_id == HIGH_SAMPLER_ID else "disable",
        ],
        "title": (
            f"KSampler Advanced high noise (steps {start_at}-{end_at})"
            if node_id == HIGH_SAMPLER_ID
            else f"KSampler Advanced low noise (steps {start_at}-{end_at})"
        ),
    }


def build_note() -> str:
    """Operator note for the rebuilt graph: the two stages it actually runs.

    The committed note claimed "Lightning-style 8 steps" and said Queue used the
    high-noise expert alone. Both are false now: the Lightning LoRAs load, and
    Queue walks both experts in one pass.
    """
    return """## labs/opt-in/still-to-video-a14b

Opt-in Wan 2.2 A14B FP8 silent hero. Not download-models.
Download: bazelisk run //scripts:run-utility -- download-wan run --tier a14b
Unload 5B first. MagCache is off. Two KSamplerAdvanced stages: the high-noise expert walks steps 0-2, then the low-noise expert picks the same latent up at steps 2-4. That is 4 steps total at cfg 1, euler / simple.
Each expert carries its own lightx2v 4-step LoRA at strength 1.0 (wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise / _low_noise) and its own ModelSamplingSD3 at shift 5.0.
Models: wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors + wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors + umt5_xxl_fp8_e4m3fn_scaled.safetensors + wan_2.1_vae.safetensors.
Both UNETs are wired. Queue runs the high-noise stage and then the low-noise stage in the same pass. WanImageToVideo builds the 832x480, 121-frame canvas from the start image, and VHS_VideoCombine writes it at 16 fps.
Prompt enhance is on by default (on-box Qwen3-4B-Instruct-2507). After Queue, the Enhance node shows the prompt CLIP used (or a passthrough reason). Turn Enhance off to use the widget text as-is. Optional style dropdown.

Occupancy: wan - stop LTX, podcast, music. One GB10 job.
"""


DESCRIPTION = "Wan 2.2 A14B FP8 high+low UNET; two-expert 4-step split, cfg 1. MagCache off. Unload 5B first."
"""The one-line catalog summary, which claimed a high-noise-only 8-step Queue."""


LOW_STAGE_TITLE = "A14B low-noise expert (steps 2-4)"
"""Group 4's title. The low-noise expert is wired and the dual sampler is here."""


def _sync_ports(graph: dict[str, Any]) -> None:
    """Rewrite every port's link ids from graph["links"].

    The link table is the only source of truth, so a retargeted row cannot
    leave a stale id behind on a node the surgery no longer touches.
    """
    incoming: dict[tuple[int, int], int] = {}
    outgoing: dict[tuple[int, int], list[int]] = {}
    for row in graph["links"]:
        link_id, src, src_slot, dst, dst_slot, _type = row
        incoming[(int(dst), int(dst_slot))] = int(link_id)
        outgoing.setdefault((int(src), int(src_slot)), []).append(int(link_id))
    for node in graph["nodes"]:
        node_id = int(node["id"])
        for slot, inp in enumerate(node.get("inputs") or []):
            inp["link"] = incoming.get((node_id, slot))
        for slot, out in enumerate(node.get("outputs") or []):
            out["links"] = sorted(outgoing.get((node_id, slot), []))


def _retarget(graph: dict[str, Any], rows: list[list[Any]]) -> None:
    """Force each link row to its endpoints, adding the rows that are new.

    Rows are assigned absolutely rather than appended by discovery, so a run
    over an already rebuilt graph writes the same rows.
    """
    by_id = {int(row[0]): row for row in graph["links"]}
    for row in rows:
        existing = by_id.get(int(row[0]))
        if existing is None:
            graph["links"].append(list(row))
        else:
            existing[:] = list(row)
    graph["last_link_id"] = max(int(row[0]) for row in graph["links"])


def rebuild(graph: dict[str, Any]) -> dict[str, Any]:
    """Wire the two experts through their LoRAs, shifts, and split samplers."""
    high_unet = _node(graph, "UNETLoader", "Wan 2.2 A14B high-noise FP8")
    low_unet = _node(graph, "UNETLoader", "Wan 2.2 A14B low-noise FP8")
    vae_loader = _node(graph, "VAELoader")
    still = _node(graph, "LoadImage")
    positive_text = _node(graph, "CLIPTextEncode", "Motion / prompt")
    enhance = _node(graph, "EZWanPromptEnhance")
    note = _node(graph, "Note")
    combine = _node(graph, "VHS_VideoCombine")

    assert high_unet["id"] == HIGH_UNET_ID
    assert low_unet["id"] == LOW_UNET_ID

    _upsert(graph, _video_node())
    _upsert(graph, _shift_node(SHIFT_HIGH_ID, 8, "high noise"))
    _upsert(graph, _shift_node(SHIFT_LOW_ID, 16, "low noise"))
    _upsert(
        graph,
        _lora_node(
            HIGH_LORA_ID,
            "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors",
            "Lightning LoRA high noise",
        ),
    )
    _upsert(
        graph,
        _lora_node(
            LOW_LORA_ID,
            "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors",
            "Lightning LoRA low noise",
        ),
    )
    _upsert(graph, _sampler_node(HIGH_SAMPLER_ID, "enable", 0, 2))
    _upsert(graph, _sampler_node(LOW_SAMPLER_ID, "disable", 2, STEPS))
    graph["last_node_id"] = max(int(node["id"]) for node in graph["nodes"])

    new_link_ids = iter(NEW_LINK_IDS)
    _retarget(
        graph,
        [
            # Each expert feeds its own LoRA loader, not the shift directly.
            [1, int(high_unet["id"]), 0, HIGH_LORA_ID, 0, "MODEL"],
            [next(new_link_ids), HIGH_LORA_ID, 0, SHIFT_HIGH_ID, 0, "MODEL"],
            [next(new_link_ids), int(low_unet["id"]), 0, LOW_LORA_ID, 0, "MODEL"],
            [next(new_link_ids), LOW_LORA_ID, 0, SHIFT_LOW_ID, 0, "MODEL"],
            # WanImageToVideo re-indexes the two slots node 8 already fed: vae
            # moves from 0 to 2 behind the two conditionings, start_image from
            # 1 to 4 behind the optional clip_vision_output.
            [4, int(vae_loader["id"]), 0, VIDEO_ID, 2, "VAE"],
            [6, int(still["id"]), 0, VIDEO_ID, 4, "IMAGE"],
            # Latent row 10 now carries the video latent into the high expert.
            # The conditionings keep links 8 and 9 into the low expert, whose
            # positive / negative slots did not move.
            [10, VIDEO_ID, 2, HIGH_SAMPLER_ID, 3, "LATENT"],
            [next(new_link_ids), VIDEO_ID, 0, HIGH_SAMPLER_ID, 1, "CONDITIONING"],
            [next(new_link_ids), VIDEO_ID, 1, HIGH_SAMPLER_ID, 2, "CONDITIONING"],
            # The high expert's model comes from the high shift, and the high
            # expert's LATENT output feeds the low expert's latent_image.
            [next(new_link_ids), SHIFT_HIGH_ID, 0, HIGH_SAMPLER_ID, 0, "MODEL"],
            [11, SHIFT_LOW_ID, 0, LOW_SAMPLER_ID, 0, "MODEL"],
            [next(new_link_ids), HIGH_SAMPLER_ID, 0, LOW_SAMPLER_ID, 3, "LATENT"],
        ],
    )
    _sync_ports(graph)

    frame_rate = combine["widgets_values"]
    assert isinstance(frame_rate, dict)
    frame_rate["frame_rate"] = FRAME_RATE

    # The shot prompt is one string in two places: the CLIPTextEncode widget and
    # the Enhance node's sample picker. They ship in sync or the operator sees a
    # sample that Queue does not run.
    positive_text["widgets_values"][0] = PROMPT
    enhance_widgets: list[Any] = enhance["widgets_values"]
    enhance_widgets[1] = PROMPT
    enhance_widgets[4] = RECIPE

    for group in graph.get("groups") or []:
        if int(group["id"]) == LOW_STAGE_GROUP_ID:
            group["title"] = LOW_STAGE_TITLE

    extra = graph.setdefault("extra", {})
    text = build_note()
    note["widgets_values"] = [text]
    extra["lab_note"] = text
    extra["lab_description"] = DESCRIPTION

    # KSamplerAdvanced stores no denoise widget: start_at_step / end_at_step
    # replace it. An App picker keyed on denoise could never move this graph, so
    # it goes here rather than leaning on a later pass to notice.
    linear_data: dict[str, Any] = extra.setdefault("linearData", {})
    pickers: list[Any] = linear_data.get("inputs") or []
    linear_data["inputs"] = [
        entry
        for entry in pickers
        if not (int(entry[0]) == LOW_SAMPLER_ID and entry[1] == "denoise")
    ]

    lab_a14b = extra.setdefault("lab_a14b", {})
    lab_a14b["steps"] = STEPS
    return graph


def main() -> None:
    """Rebuild the committed A14B hero graph in place."""
    path = lab_json(LAB_REL)
    _dump(path, rebuild(_load(path)))


if __name__ == "__main__":
    main()
