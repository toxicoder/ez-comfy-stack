"""Wave 4 contracts: DFR extra, A14B hero, talking-head, identity, accept docs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from _lab_layout import node_overlap_hits
from _lab_paths import lab_json

ROOT = Path(__file__).resolve().parents[2]
WF = ROOT / "workflows"


def test_film_graphs_carry_dfr_extra() -> None:
    for name in (
        "film/go-see.json",
        "film/still-here.json",
        "film/switchyard.json",
    ):
        extra = json.loads(lab_json(name).read_text(encoding="utf-8"))["extra"]
        assert extra["lab_dfr"]["print"] == "ltx"
        assert "Templates" in extra["lab_dfr"]["note"]


def _overlap_hits(graph: dict[str, Any]) -> list[str]:
    return node_overlap_hits(graph)


def _model_chain(graph: dict[str, Any], node_id: int) -> list[int]:
    """Node ids the MODEL from ``node_id`` reaches, in link order.

    Only MODEL rows count. The two stages hand a LATENT row to each other, and
    that handoff is its own claim rather than part of either model path.
    """
    edges: dict[int, list[tuple[int, str]]] = {}
    for row in graph["links"]:
        edges.setdefault(int(row[1]), []).append((int(row[3]), str(row[5])))
    chain: list[int] = []
    seen = {node_id}
    current = node_id
    while len(chain) < 8:
        step = next(
            (dst for dst, kind in edges.get(current, []) if kind == "MODEL" and dst not in seen),
            None,
        )
        if step is None:
            break
        chain.append(step)
        seen.add(step)
        current = step
    return chain


def test_a14b_hero_is_two_expert_four_step_magcache_off() -> None:
    graph = json.loads(lab_json("labs/opt-in/still-to-video-a14b.json").read_text(encoding="utf-8"))
    assert graph["id"] == "still-to-video-a14b"
    assert graph["extra"].get("lab_rel") == "labs/opt-in/still-to-video-a14b"
    total = int(graph["extra"]["lab_a14b"]["steps"])
    assert total == 4
    assert graph["extra"]["lab_a14b"]["magcache"] is False
    assert "lab_magcache" not in graph["extra"]
    types = [n.get("type") for n in graph["nodes"]]
    # The committed graph queued one plain KSampler on the 5B TI2V latent that
    # Wan22ImageToVideoLatent emits. The two-expert recipe is a pair of
    # KSamplerAdvanced rows fed by WanImageToVideo, which returns the A14B
    # conditioning with its concat latent and mask attached.
    assert types.count("KSampler") == 0
    assert types.count("KSamplerAdvanced") == 2
    assert types.count("Wan22ImageToVideoLatent") == 0
    assert types.count("WanImageToVideo") == 1
    stages = sorted(
        (n for n in graph["nodes"] if n.get("type") == "KSamplerAdvanced"),
        key=lambda n: int(n["widgets_values"][7]),
    )
    high, low = stages
    # The split tiles the timeline once, with no gap and no overlap: the high
    # expert opens at step 0 and the low expert closes it at ``total``.
    assert [int(high["widgets_values"][7]), int(high["widgets_values"][8])] == [0, 2]
    assert [int(low["widgets_values"][7]), int(low["widgets_values"][8])] == [2, total]
    for stage in stages:
        assert int(stage["widgets_values"][3]) == total
        assert float(stage["widgets_values"][4]) == 1.0
    # Only the opening stage adds noise, and only it returns leftover noise.
    assert high["widgets_values"][0] == "enable"
    assert low["widgets_values"][0] == "disable"
    assert high["widgets_values"][9] == "enable"
    assert low["widgets_values"][9] == "disable"
    unets = [n for n in graph["nodes"] if n.get("type") == "UNETLoader"]
    files = [n["widgets_values"][0] for n in unets]
    assert any("high_noise" in f and "14B" in f for f in files)
    assert any("low_noise" in f and "14B" in f for f in files)
    high_unet = next(n for n in unets if "high_noise" in n["widgets_values"][0])
    low_unet = next(n for n in unets if "low_noise" in n["widgets_values"][0])
    # Both experts are wired. The committed graph left the low-noise loader with
    # an empty output link list, so Queue walked the high expert alone.
    assert high_unet["outputs"][0]["links"]
    assert low_unet["outputs"][0]["links"]
    # Each expert carries its own distilled LoRA, so the LoRA loader has to sit
    # on that expert's path to its own stage, not off to one side of it.
    loras = [n for n in graph["nodes"] if n.get("type") == "LoraLoaderModelOnly"]
    assert len(loras) == 2
    for lora in loras:
        name = str(lora["widgets_values"][0])
        assert "lightx2v" in name and "4steps" in name
        assert float(lora["widgets_values"][1]) == 1.0
        expert = "high_noise" if "high_noise" in name else "low_noise"
        unet = high_unet if expert == "high_noise" else low_unet
        stage = high if expert == "high_noise" else low
        chain = _model_chain(graph, int(unet["id"]))
        assert chain[-1] == int(stage["id"]), (expert, chain)
        assert int(lora["id"]) in chain, (expert, chain)
    # Both experts shift at 5.0, the two-expert distilled shift, not the 8 the
    # 5B single-expert path uses.
    shifts = [n for n in graph["nodes"] if n.get("type") == "ModelSamplingSD3"]
    assert len(shifts) == 2
    assert all(float(s["widgets_values"][0]) == 5.0 for s in shifts)
    # The start image feeds the opening stage, and the opening stage hands its
    # leftover latent to the closing one: one Queue pass walks both experts.
    video = next(n for n in graph["nodes"] if n.get("type") == "WanImageToVideo")
    wired = {(int(row[1]), int(row[3])) for row in graph["links"]}
    assert (int(video["id"]), int(high["id"])) in wired
    handoff = [
        row
        for row in graph["links"]
        if int(row[1]) == int(high["id"]) and int(row[3]) == int(low["id"])
    ]
    assert len(handoff) == 1 and str(handoff[0][5]) == "LATENT"
    # The note is the operator's copy of the recipe: it has to describe the pair
    # of stages, not the single sampler the committed graph carried.
    note = str(graph["extra"]["lab_note"])
    assert "Two KSamplerAdvanced stages" in note
    assert "8 steps" not in note
    combine = next(n for n in graph["nodes"] if n.get("type") == "VHS_VideoCombine")
    assert combine["widgets_values"]["frame_rate"] == 16
    assert not _overlap_hits(graph), _overlap_hits(graph)


def test_talking_head_graph() -> None:
    graph = json.loads(lab_json("video/av/talking-head.json").read_text(encoding="utf-8"))
    assert graph["id"] == "talking-head"
    assert graph["extra"].get("lab_rel") == "video/av/talking-head"
    assert graph["extra"]["lab_talking_head"]["s2v_tier"] == "s2v"
    blob = json.dumps(graph)
    assert "Wav2Lip" not in blob
    assert "wav2lip" not in blob.lower()
    assert any(n.get("type") == "VHS_VideoCombine" for n in graph["nodes"])
    ltx = next(n for n in graph["nodes"] if n.get("type") == "EZLTXPromptEnhance")
    lv = ltx["widgets_values"]
    assert (lv[2] if len(lv) >= 8 else lv[1]) is False


def test_identity_sheet_seed_and_size() -> None:
    graph = json.loads(lab_json("photos/identity-sheet.json").read_text(encoding="utf-8"))
    assert graph["extra"]["lab_identity"]["seed"] == 42
    assert graph["extra"]["lab_identity"]["enhance"] is True
    prefixes = [n["widgets_values"][0] for n in graph["nodes"] if n.get("type") == "SaveImage"]
    assert "ez_identity_front" in prefixes
    assert "ez_identity_threequarter" in prefixes
    assert "ez_identity_profile" in prefixes
    for node in graph["nodes"]:
        if node.get("type") == "EmptyFlux2LatentImage":
            assert int(node["widgets_values"][0]) == 1280
            assert int(node["widgets_values"][1]) == 704
        if node.get("type") == "EZKleinPromptEnhance":
            values = node["widgets_values"]
            assert (values[2] if len(values) >= 7 else values[1]) is True
        if node.get("type") == "KSampler":
            assert int(node["widgets_values"][0]) == 42
    blob = json.dumps(graph)
    assert "Front camera" in blob
    assert "Three-quarter camera" in blob
    assert "Profile camera" in blob
    assert "Hard golden key light" not in blob
    assert "NIGHT LAMP" not in blob


def test_longcat_lab_note_refuses_nccl() -> None:
    path = lab_json("labs/opt-in/longcat-video.json")
    graph = json.loads(path.read_text(encoding="utf-8"))
    assert graph["id"] == "longcat-video"
    assert graph["extra"].get("lab_rel") == "labs/opt-in/longcat-video"
    note = graph["extra"]["lab_note"]
    assert "NCCL" in note
    assert "nvidia-dgx-spark-lab" in note
    assert graph["extra"]["lab_longcat"]["nccl"] is False


def test_notice_names_dfr() -> None:
    text = (WF / "quality" / "ltx-2.5" / "NOTICE.md").read_text(encoding="utf-8")
    assert "print: dfr" in text or "DFR" in text
    assert "templates/ltx-2.5/t2v-i2v-two-stage-distilled" in text
