#!/usr/bin/env python3
"""Rebuild workflows/_lab/video/silent/vace-join.json onto native WanVaceToVideo.

The committed graph queued on core Wan22ImageToVideoLatent because a test
comment claimed this Comfy pin does not expose WanVaceToVideo. It does:
comfy_extras/nodes_wan.py:292 (v0.50.0, 908b255d84823bcd8449ce149bdd1ef3706a6490).
This builder loads the committed graph, swaps the stand-in for the real node,
and writes it back. Idempotent: a second run writes the same bytes.

Not imported by pytest (leading underscore). Run from repo root:

  python3 tests/python/_build_wan_vace_join.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from _lab_layout import finalize_layout
from _lab_paths import lab_json
from _stamp_app_mode import stamp_suite_graph
from _wire_format import wire_lab_graph

ROOT = Path(__file__).resolve().parents[2]

VACE_ID = 21
"""Node id the rebuilt graph gives WanVaceToVideo."""

TRIM_ID = 22
"""Node id the rebuilt graph gives TrimVideoLatent."""

STALE_ID = 8
"""Node id of the Wan22ImageToVideoLatent stand-in the rebuild deletes."""

NEW_LINK_IDS = (22, 23, 24, 25)
"""Link ids the four added rows take.

Absolute, never derived from ``last_link_id``: a derived id grows on every run,
so the second write would differ from the first and the builder would stop
being idempotent.
"""


def _load(path: Path) -> dict[str, Any]:
    """Read a serialized Comfy graph."""
    graph: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return graph


def _dump(path: Path, graph: dict[str, Any]) -> None:
    """Run the repo's wire / stamp / layout passes, then write the graph."""
    wire_lab_graph(graph)
    stamp_suite_graph(graph)
    finalize_layout(graph)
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
    """Replace the node carrying ``node``'s id, or append it."""
    for index, existing in enumerate(graph["nodes"]):
        if existing.get("id") == node["id"]:
            graph["nodes"][index] = node
            return
    graph["nodes"].append(node)


def _drop(graph: dict[str, Any], node_id: int) -> None:
    """Remove the node carrying ``node_id``, if the graph still has it."""
    graph["nodes"] = [n for n in graph["nodes"] if n.get("id") != node_id]


def _vace_node() -> dict[str, Any]:
    """The WanVaceToVideo row: one still, control_video and masks left open.

    Input order is the schema order at comfy_extras/nodes_wan.py:301-313:
    positive, negative, vae, then the three optional image/mask slots. Widget
    order is width, height, length, batch_size, strength.
    """
    return {
        "id": VACE_ID,
        "type": "WanVaceToVideo",
        "pos": [3624, 678],
        "size": [320, 254],
        "flags": {},
        "order": 7,
        "mode": 0,
        "inputs": [
            {"name": "positive", "type": "CONDITIONING", "link": None},
            {"name": "negative", "type": "CONDITIONING", "link": None},
            {"name": "vae", "type": "VAE", "link": None},
            {"name": "control_video", "shape": 7, "type": "IMAGE", "link": None},
            {"name": "control_masks", "shape": 7, "type": "MASK", "link": None},
            {"name": "reference_image", "shape": 7, "type": "IMAGE", "link": None},
        ],
        "outputs": [
            {"name": "positive", "type": "CONDITIONING", "links": [], "slot_index": 0},
            {"name": "negative", "type": "CONDITIONING", "links": [], "slot_index": 1},
            {"name": "latent", "type": "LATENT", "links": [], "slot_index": 2},
            {"name": "trim_latent", "type": "INT", "links": [], "slot_index": 3},
        ],
        "properties": {"Node name for S&R": "WanVaceToVideo", "cnr_id": "comfy-core"},
        "widgets_values": [832, 480, 17, 1, 1.0],
        "title": "VACE join length 17 (1+8n)",
    }


def _trim_node() -> dict[str, Any]:
    """The TrimVideoLatent row that drops the reference latent frame.

    ``trim_amount`` is a converted widget: the input carries the ``widget``
    marker the pin writes when an operator converts a widget to an input, and
    ``widgets_values`` keeps the literal as the fallback. The link arrives from
    ``WanVaceToVideo.trim_latent``, so the count tracks the reference instead of
    restating it here. nodes_wan.py:364-368 sets ``trim_latent`` to
    ``reference_image.shape[2]``, which is 1 whenever ``reference_image`` is
    supplied, and this graph always supplies it.
    """
    return {
        "id": TRIM_ID,
        "type": "TrimVideoLatent",
        "pos": [3624, 1200],
        "size": [240, 82],
        "flags": {},
        "order": 10,
        "mode": 0,
        "inputs": [
            {"name": "samples", "type": "LATENT", "link": None},
            {"name": "trim_amount", "type": "INT", "link": None, "widget": {"name": "trim_amount"}},
        ],
        "outputs": [{"name": "LATENT", "type": "LATENT", "links": [], "slot_index": 0}],
        "properties": {"Node name for S&R": "TrimVideoLatent", "cnr_id": "comfy-core"},
        "widgets_values": [1],
        "title": "Trim reference latent",
    }


def build_note() -> str:
    """Operator note for the rebuilt graph: one still, and why."""
    return """## video/silent/vace-join

Opt-in Wan 2.1 VACE 1.3B Apache join smoke. Not download-models.
Download: bazelisk run //scripts:run-utility -- download-wan run --tier vace. That tier fetches the VACE weight and the Wan 2.1 VAE only; the CLIPLoader below also needs umt5_xxl_fp8_e4m3fn_scaled.safetensors, which the default 5b pack already linked, so run --tier 5b as well when it is missing.
Unload LTX first. MagCache is off (never on this graph).
Frame count is 17 (1+8n, inside 16-24). Even latents crash.
Models: wan2.1_vace_1.3B_fp16.safetensors (VACE 1.3B) + umt5_xxl_fp8_e4m3fn_scaled.safetensors (CLIP type wan) + wan_2.1_vae.safetensors.
WanVaceToVideo anchors on exactly one still and carries forward from it. Load Shot A last frame into reference_image; control_video and control_masks stay unlinked, which is the normal VACE wiring. The far endpoint of a join is a separate App chained through a file: save this MP4, then load its last frame into the next pass.
The core node that does take two stills is WanFirstLastFrameToVideo (start_image and end_image). This graph does not use it.
TrimVideoLatent.trim_amount is wired from WanVaceToVideo.trim_latent, so it drops the one reference latent frame WanVaceToVideo prepends and the decoded clip is 17 frames.
PRIMARY OUTPUT: VHS_VideoCombine MP4 24 fps. Prefix ez_vace_join.
Do not coreside with TRELLIS, Fun InP, SeedVR2, or LTX.
Prompt enhance is on by default (on-box Qwen3-4B-Instruct-2507). After Queue, the Enhance node shows the prompt CLIP used (or a passthrough reason). Turn Enhance off to use the widget text as-is. Optional style dropdown.

Occupancy: wan - stop LTX, podcast, music. One GB10 job.
"""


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
    """Swap the 5B latent stand-in for WanVaceToVideo plus TrimVideoLatent."""
    unet = _node(graph, "UNETLoader")
    vae_loader = _node(graph, "VAELoader")
    still = _node(graph, "LoadImage")
    positive_text = _node(graph, "CLIPTextEncode", "Motion / prompt")
    negative_text = _node(graph, "CLIPTextEncode", "Negative")
    sampler = _node(graph, "KSampler")
    decode = _node(graph, "VAEDecode")
    note = _node(graph, "Note")

    # diffusion_pytorch_model.safetensors is a HuggingFace checkpoint layout,
    # not a Comfy model file; the VACE 1.3B path loads the fp16 single file and
    # the Wan 2.1 VAE, which is the VAE this checkpoint family ships with.
    unet["widgets_values"][0] = "wan2.1_vace_1.3B_fp16.safetensors"
    vae_loader["widgets_values"][0] = "wan_2.1_vae.safetensors"
    vae_loader["title"] = "Wan 2.1 VAE"

    _drop(graph, STALE_ID)
    _upsert(graph, _vace_node())
    _upsert(graph, _trim_node())
    graph["last_node_id"] = max(int(node["id"]) for node in graph["nodes"])

    _retarget(
        graph,
        [
            # VAE loader and the one still now feed the VACE node.
            [4, int(vae_loader["id"]), 0, VACE_ID, 2, "VAE"],
            [6, int(still["id"]), 0, VACE_ID, 5, "IMAGE"],
            # Both conditionings enter VACE, which re-emits them for the sampler.
            [8, int(positive_text["id"]), 0, VACE_ID, 0, "CONDITIONING"],
            [9, int(negative_text["id"]), 0, VACE_ID, 1, "CONDITIONING"],
            [10, VACE_ID, 2, int(sampler["id"]), 3, "LATENT"],
            [NEW_LINK_IDS[0], VACE_ID, 0, int(sampler["id"]), 1, "CONDITIONING"],
            [NEW_LINK_IDS[1], VACE_ID, 1, int(sampler["id"]), 2, "CONDITIONING"],
            # TrimVideoLatent sits between the sampler and the decode, and its
            # trim count comes from the reference the VACE node actually added.
            [12, int(sampler["id"]), 0, TRIM_ID, 0, "LATENT"],
            [NEW_LINK_IDS[2], TRIM_ID, 0, int(decode["id"]), 0, "LATENT"],
            [NEW_LINK_IDS[3], VACE_ID, 3, TRIM_ID, 1, "INT"],
        ],
    )
    _sync_ports(graph)

    text = build_note()
    note["widgets_values"] = [text]
    extra = graph.setdefault("extra", {})
    extra["lab_note"] = text
    lab_vace = extra.setdefault("lab_vace", {})
    # The vace tier moved off Wan-AI/Wan2.1-VACE-1.3B onto the Comfy repack, so
    # the graph must not keep advertising the repo it no longer fetches from.
    lab_vace["repo"] = "Comfy-Org/Wan-2.1"
    lab_vace["note"] = (
        "17-frame join smoke. MagCache off. Unload LTX first. "
        "WanVaceToVideo anchors on one still (Shot A last frame) and carries "
        "forward from it, so the far endpoint is a separate App chained "
        "through a file."
    )
    return graph


def main() -> None:
    """Rebuild the committed VACE join graph in place."""
    path = lab_json("video/silent/vace-join.json")
    _dump(path, rebuild(_load(path)))


if __name__ == "__main__":
    main()
