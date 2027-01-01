"""Tests for the lab-graph auditor's note-reference gate.

A note that tells the operator to load a graph which does not ship is a dead
end in the App: they follow the instruction, find nothing, and the graph looks
broken. The auditor resolves every bolded lane path in lab_note /
lab_description against the shipped ids, so these tests pin both directions.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from _audit_lab_graphs import (
    BANNED_LOADER,
    audit_lab_graphs,
    note_reference_violations,
    shipped_graph_ids,
)
from _lab_paths import LAB_ROOT, cached_lab_graph_rows, lab_graph_paths


def _graph(note: str) -> dict[str, Any]:
    return {"extra": {"lab_note": note, "lab_description": ""}}


def _shipped() -> frozenset[str]:
    return frozenset({"photos/still-daily", "film/go-see/act-01"})


def test_a_ref_to_a_shipped_graph_passes() -> None:
    assert note_reference_violations(_graph("Next: **photos/still-daily**."), _shipped()) == []


def test_a_ref_to_a_missing_graph_is_reported() -> None:
    problems = note_reference_violations(_graph("Next: **film/go-see/feature**."), _shipped())
    assert problems == ["note names graph 'film/go-see/feature' that does not ship"]


def test_a_json_suffix_still_resolves() -> None:
    assert note_reference_violations(_graph("Next: **photos/still-daily.json**."), _shipped()) == []


def test_bolded_prose_without_a_slash_is_never_a_ref() -> None:
    note = "Occupancy **audio** only; Enhance **off**; queue **on its own**."
    assert note_reference_violations(_graph(note), _shipped()) == []


def test_a_bolded_path_outside_the_lanes_is_not_a_ref() -> None:
    assert note_reference_violations(_graph("See **docs/studio-apps.mdx**."), _shipped()) == []


def test_the_description_is_scanned_too() -> None:
    graph: dict[str, Any] = {
        "extra": {"lab_note": "", "lab_description": "Pair with **video/silent/nope**."}
    }
    assert note_reference_violations(graph, _shipped()) == [
        "note names graph 'video/silent/nope' that does not ship"
    ]


def test_shipped_graph_ids_are_lane_relative() -> None:
    files = [LAB_ROOT / "photos" / "still-daily.json", LAB_ROOT / "film" / "go-see" / "00-plate.json"]
    assert shipped_graph_ids(files, LAB_ROOT) >= {
        "photos/still-daily",
        "film/go-see/00-plate",
    }


def test_every_shipped_note_reference_resolves() -> None:
    shipped = shipped_graph_ids(lab_graph_paths(), LAB_ROOT)
    for rel, _path, data in cached_lab_graph_rows():
        for problem in note_reference_violations(data, shipped):
            raise AssertionError(f"{rel}: {problem}")


# MoGe upstream (microsoft/moge-2-vitl-normal) is CC BY-NC-SA 4.0; the
# Comfy-Org repack is tagged MIT, and a repack tag does not override upstream.
MOGE_GRAPH: dict[str, Any] = {
    "id": "moge-normal",
    "nodes": [
        {
            "id": 1,
            "type": "UNETLoader",
            "widgets_values": ["moge_vitl_normal.safetensors", "default"],
        }
    ],
    "extra": {"lab_note": "", "lab_description": ""},
}


def _lab_tree(tmp_path: Path, graph: dict[str, Any]) -> Path:
    """A lab root holding ``graph`` plus filler: the auditor wants 8 graphs."""
    lab = tmp_path / "workflows" / "_lab" / "3d"
    lab.mkdir(parents=True)
    for stem in ("depth-a", "depth-b", "depth-c", "depth-d", "depth-e", "depth-f", "depth-g"):
        filler: dict[str, Any] = {"id": stem, "nodes": [], "extra": {}}
        (lab / f"{stem}.json").write_text(json.dumps(filler), encoding="utf-8")
    (lab / f"{graph['id']}.json").write_text(json.dumps(graph), encoding="utf-8")
    return lab


def test_the_moge_needles_are_banned_in_loaders() -> None:
    """Both spellings are refused, so a repack tag cannot smuggle the pin in."""
    for needle in ("moge_", "MoGe"):
        assert needle in BANNED_LOADER, needle


def test_a_graph_pinning_a_moge_weight_is_refused(tmp_path: Path) -> None:
    """A NC weight as a loader pin is a refusal, not a note."""
    lab = _lab_tree(tmp_path, MOGE_GRAPH)
    with pytest.raises(SystemExit, match=r"pinned banned loader 'moge_'"):
        audit_lab_graphs(lab)
