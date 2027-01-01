"""Wave 3 contracts: native TRELLIS.2, DA3-BASE, VACE join, host sidecars."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from _docs_paths import docs_file
from _lab_paths import lab_json

ROOT = Path(__file__).resolve().parents[2]
WF = ROOT / "workflows"
DOCKERFILE = ROOT / "docker" / "Dockerfile"


def _input_from(graph: dict[str, Any], node_id: int, slot: str) -> int | None:
    """Id of the node feeding ``node_id``'s named input, or None when unwired.

    The links table names the source: an input carries a link id, and that row
    opens with the node it comes from and the slot it leaves.
    """
    node = next(n for n in graph["nodes"] if int(n["id"]) == node_id)
    entries = [e for e in (node.get("inputs") or []) if e.get("name") == slot]
    assert len(entries) == 1, (node_id, slot)
    link_id = entries[0].get("link")
    if link_id is None:
        return None
    row = next(r for r in graph["links"] if int(r[0]) == int(link_id))
    return int(row[1])


def test_dockerfile_has_no_nvdiffrast_blender_or_supersplat() -> None:
    text = DOCKERFILE.read_text(encoding="utf-8").lower()
    for needle in ("nvdiffrast", "nvdiffrec", "supersplat", "blender"):
        assert needle not in text, needle


def test_vace_join_graph_is_17_frames_magcache_off() -> None:
    path = lab_json("video/silent/vace-join.json")
    graph = json.loads(path.read_text(encoding="utf-8"))
    assert graph["id"] == "vace-join"
    assert graph["extra"].get("lab_rel") == "video/silent/vace-join"
    extra = graph["extra"]
    assert extra["lab_vace"]["frames"] == 17
    assert extra["lab_vace"]["rule"] == "1+8n"
    assert extra["lab_vace"]["magcache"] is False
    assert "lab_magcache" not in extra
    assert not any(n.get("type") == "MagCache" for n in graph["nodes"])
    types = [n.get("type") for n in graph["nodes"]]
    # The committed graph queued on Wan22ImageToVideoLatent, the 5B TI2V row: it
    # emits the 5B latent and no VACE conditioning, so the join it advertised
    # never ran. The real nodes are core in this pin, so the graph carries them.
    assert types.count("Wan22ImageToVideoLatent") == 0
    assert types.count("WanVaceToVideo") == 1
    assert types.count("TrimVideoLatent") == 1
    vace = next(n for n in graph["nodes"] if n.get("type") == "WanVaceToVideo")
    assert int(vace["widgets_values"][2]) == 17
    trim = next(n for n in graph["nodes"] if n.get("type") == "TrimVideoLatent")
    assert int(trim["widgets_values"][0]) == 1
    sampler = next(n for n in graph["nodes"] if n.get("type") == "KSampler")
    decode = next(n for n in graph["nodes"] if n.get("type") == "VAEDecode")
    # TrimVideoLatent sits between the sampler and the decode, dropping the one
    # reference latent frame WanVaceToVideo prepends: the MP4 is 17 frames and
    # not 17 plus the reference.
    assert _input_from(graph, int(sampler["id"]), "latent_image") == int(vace["id"])
    assert _input_from(graph, int(trim["id"]), "samples") == int(sampler["id"])
    assert _input_from(graph, int(decode["id"]), "samples") == int(trim["id"])
    unet = next(n for n in graph["nodes"] if n.get("type") == "UNETLoader")
    assert unet["widgets_values"][0] == "wan2.1_vace_1.3B_fp16.safetensors"
    vae = next(n for n in graph["nodes"] if n.get("type") == "VAELoader")
    assert vae["widgets_values"][0] == "wan_2.1_vae.safetensors"
    # Both the VACE row and the decode run through that VAE, which is the one
    # this checkpoint family ships with.
    assert _input_from(graph, int(vace["id"]), "vae") == int(vae["id"])
    assert _input_from(graph, int(decode["id"]), "vae") == int(vae["id"])
    titles = [n.get("title") for n in graph["nodes"]]
    assert "Shot A last frame" in titles
    # WanVaceToVideo anchors on one still, so the Shot B picker stays deleted:
    # the far endpoint of a join is a separate App chained through a file. The
    # still on the canvas is the one the VACE row anchors on.
    assert "Shot B first frame (join)" not in titles
    still = next(n for n in graph["nodes"] if n.get("title") == "Shot A last frame")
    assert _input_from(graph, int(vace["id"]), "reference_image") == int(still["id"])
    # control_video and control_masks stay open, which is normal VACE wiring for
    # a single-reference join; an anchored row here would be a dead picker.
    assert _input_from(graph, int(vace["id"]), "control_video") is None
    assert _input_from(graph, int(vace["id"]), "control_masks") is None
    note = next(n for n in graph["nodes"] if n.get("type") == "Note")
    assert "WanVaceToVideo" in str(note["widgets_values"][0])
    # diffusion_pytorch_model.safetensors is a HuggingFace checkpoint layout, not
    # a Comfy model file, and no download in this repo fetches one.
    assert "diffusion_pytorch_model.safetensors" not in json.dumps(graph)
    assert "vace" in extra["lab_note"].lower()


def test_sidecar_docs_exist() -> None:
    for name in (
        "studio-sidecars.md",
        "blender-gb10-sidecar.md",
        "splat-sidecar.md",
        "dcc-workflows.md",
    ):
        path = docs_file(ROOT / "docs" / name)
        text = path.read_text(encoding="utf-8")
        assert "What's on this page" in text
        assert "What this enables" in text
        assert "occupancy" in text.lower() or "compose" in text.lower()
        assert "Dockerfile" in text


def test_manifest_3d_packs_are_opt_in() -> None:
    text = (ROOT / "config" / "model-manifest.yaml").read_text(encoding="utf-8")
    for pack in ("trellis2:", "da3-base:", "wan-vace:"):
        assert pack in text
    assert "download-3d --tier trellis2" in text
    assert "download-wan --tier vace" in text
    assert "DA3-LARGE" in text
    assert "Pixal3D-as-default" in text
