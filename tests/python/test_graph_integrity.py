"""A committed graph may not name a node its own nodes array does not hold.

An operator's ComfyUI error report carried a graph whose ``nodes`` array held ids
1-16 while its ``links`` and its ``extra.linearData.inputs`` still named nodes 17,
18 and 19, with ``last_node_id`` left at 20. The frontend aborted the load on
those dangling references - ``TypeError: Cannot read properties of undefined
(reading 'widgets')`` - and nothing in the repo would have caught that shape
before it shipped.

Hermetic: stdlib, the shipped tree read only, and the two resolvers the rest of
the pytest tree already uses - ``_lab_paths`` for discovery and
``linear_input_node_id`` for a linearData row's node id.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, TypeGuard

from _lab_paths import cached_lab_graph_rows
from _stamp_app_mode import linear_input_node_id

ROOT = Path(__file__).resolve().parents[2]

# The graph the editing agent queues by path lives outside workflows/_lab, so
# _lab_paths does not name it.
EDITING_GRAPH_ROOT = ROOT / "custom_nodes" / "ez_edit" / "graphs"

# A link row is [id, from_node, from_slot, to_node, to_slot, type].
LINK_FROM = 1
LINK_TO = 3

# Room a graph may leave between its greatest node id and last_node_id. Measured
# 0 for all 722 tracked workflows/_lab graphs plus the editing graph, so room
# past this is read as nodes dropped after the ids were stamped: the operator
# report this check answers left 4 (last_node_id 20 over nodes 1-16).
NODE_ID_SLACK = 2


def _is_stamped_id(value: Any) -> TypeGuard[int]:
    """True for a real graph id: a plain int, never a bool."""
    return isinstance(value, int) and not isinstance(value, bool)


def _node_ids(graph: dict[str, Any]) -> set[int]:
    """The node ids the graph's own nodes array holds."""
    held: set[int] = set()
    for node in graph.get("nodes") or []:
        node_id = node.get("id") if isinstance(node, dict) else None
        if _is_stamped_id(node_id):
            held.add(node_id)
    return held


def link_reference_violations(graph: dict[str, Any]) -> list[str]:
    """Links whose from-node or to-node id the nodes array does not hold."""
    held = _node_ids(graph)
    problems: list[str] = []
    for row in graph.get("links") or []:
        if not isinstance(row, list) or len(row) <= LINK_TO:
            problems.append(f"link row {row!r} is not [id, from_node, from_slot, to_node, to_slot, type]")
            continue
        for slot, end in ((LINK_FROM, "from"), (LINK_TO, "to")):
            node_id = row[slot]
            if not _is_stamped_id(node_id) or node_id not in held:
                problems.append(
                    f"link {row[0]!r} names {end} node {node_id!r} that the nodes array does not hold"
                )
    return problems


def linear_input_violations(graph: dict[str, Any]) -> list[str]:
    """linearData input rows naming a node the graph does not hold."""
    held = _node_ids(graph)
    linear = (graph.get("extra") or {}).get("linearData") or {}
    problems: list[str] = []
    for index, entry in enumerate(linear.get("inputs") or []):
        try:
            node_id = linear_input_node_id(entry)
        except ValueError as exc:
            problems.append(f"linearData inputs row {index} {entry!r} carries no node id ({exc})")
            continue
        if node_id not in held:
            problems.append(
                f"linearData inputs row {index} names node {node_id} that the nodes array does not hold"
            )
    return problems


def high_water_violations(graph: dict[str, Any]) -> list[str]:
    """last_node_id / last_link_id read against the ids the graph actually holds.

    The node mark also carries the dropped-node signature: the frontend hands out
    new ids from it, so a mark far above the greatest node id means nodes were
    removed after the stamp was written.
    """
    problems: list[str] = []
    held = _node_ids(graph)
    if held:
        greatest = max(held)
        node_mark = graph.get("last_node_id")
        if not _is_stamped_id(node_mark):
            problems.append(f"last_node_id {node_mark!r} is not a node id")
        elif node_mark < greatest:
            problems.append(f"last_node_id {node_mark} is below the greatest node id {greatest}")
        elif node_mark - greatest > NODE_ID_SLACK:
            problems.append(
                f"last_node_id {node_mark} leaves {node_mark - greatest} ids above the greatest "
                f"node id {greatest}, which is the dropped-node signature"
            )
    link_ids: set[int] = {
        row[0]
        for row in graph.get("links") or []
        if isinstance(row, list) and row and _is_stamped_id(row[0])
    }
    if link_ids:
        greatest_link = max(link_ids)
        link_mark = graph.get("last_link_id")
        if not _is_stamped_id(link_mark):
            problems.append(f"last_link_id {link_mark!r} is not a link id")
        elif link_mark < greatest_link:
            problems.append(f"last_link_id {link_mark} is below the greatest link id {greatest_link}")
    return problems


def _editing_graph_paths() -> list[Path]:
    """Every committed JSON under custom_nodes/ez_edit/graphs."""
    if not EDITING_GRAPH_ROOT.is_dir():
        return []
    return sorted(path for path in EDITING_GRAPH_ROOT.rglob("*.json") if path.is_file())


def shipped_graphs() -> list[tuple[str, dict[str, Any]]]:
    """``(repo-relative path, graph)`` for every committed graph the checks read."""
    rows: list[tuple[str, dict[str, Any]]] = [
        (path.relative_to(ROOT).as_posix(), graph)
        for _rel, path, graph in cached_lab_graph_rows()
    ]
    for path in _editing_graph_paths():
        data = json.loads(path.read_text(encoding="utf-8"))
        rows.append((path.relative_to(ROOT).as_posix(), data))
    rows.sort()
    return rows


def test_the_sweep_reads_both_graph_roots() -> None:
    """A discovery that read nothing would pass every check, so pin what it read."""
    rels = [rel for rel, _graph in shipped_graphs()]
    assert len(rels) >= 700, "the corpus sweep read almost nothing"
    assert "workflows/_lab/photos/still-draft.json" in rels
    assert "custom_nodes/ez_edit/graphs/generate-cutaway.json" in rels


def test_a_link_to_a_dropped_node_is_reported() -> None:
    graph = {
        "nodes": [{"id": 1}, {"id": 2}],
        "links": [[7, 2, 0, 19, 0, "MODEL"], [8, 18, 0, 1, 0, "CLIP"]],
    }
    assert link_reference_violations(graph) == [
        "link 7 names to node 19 that the nodes array does not hold",
        "link 8 names from node 18 that the nodes array does not hold",
    ]


def test_a_clean_graph_reports_nothing() -> None:
    graph = {
        "nodes": [{"id": 1}, {"id": 2}],
        "links": [[7, 2, 0, 1, 0, "MODEL"]],
        "last_node_id": 2,
        "last_link_id": 7,
        "extra": {"linearData": {"inputs": [[2, "seed", {}]]}},
    }
    assert link_reference_violations(graph) == []
    assert linear_input_violations(graph) == []
    assert high_water_violations(graph) == []


def test_a_malformed_link_row_is_reported() -> None:
    assert link_reference_violations({"nodes": [{"id": 1}], "links": [[1, 1, 0]]}) == [
        "link row [1, 1, 0] is not [id, from_node, from_slot, to_node, to_slot, type]"
    ]


def test_a_linear_input_naming_a_dropped_node_is_reported() -> None:
    graph = {
        "nodes": [{"id": 1}],
        "extra": {"linearData": {"inputs": [[1, "seed", {}], [17, "quality", {}]]}},
    }
    assert linear_input_violations(graph) == [
        "linearData inputs row 1 names node 17 that the nodes array does not hold"
    ]


def test_a_linear_input_with_no_readable_node_id_is_reported() -> None:
    graph = {"nodes": [{"id": 1}], "extra": {"linearData": {"inputs": [["13:prompt"]]}}}
    problems = linear_input_violations(graph)
    assert len(problems) == 1
    assert problems[0].startswith("linearData inputs row 0")


def test_a_missing_high_water_mark_is_reported() -> None:
    assert high_water_violations({"nodes": [{"id": 4}], "links": [[1, 4, 0, 1, 0, "MODEL"]]}) == [
        "last_node_id None is not a node id",
        "last_link_id None is not a link id",
    ]


def test_a_high_water_mark_below_its_greatest_id_is_reported() -> None:
    graph = {
        "nodes": [{"id": 1}, {"id": 9}],
        "links": [[3, 9, 0, 1, 0, "MODEL"], [4, 1, 0, 9, 0, "LATENT"]],
        "last_node_id": 8,
        "last_link_id": 3,
    }
    assert high_water_violations(graph) == [
        "last_node_id 8 is below the greatest node id 9",
        "last_link_id 3 is below the greatest link id 4",
    ]


def test_a_high_water_mark_far_above_its_greatest_id_is_reported() -> None:
    """The operator report: 16 nodes on the canvas, the mark still at 20."""
    graph = {
        "nodes": [{"id": index} for index in range(1, 17)],
        "last_node_id": 20,
        "last_link_id": 20,
    }
    assert high_water_violations(graph) == [
        "last_node_id 20 leaves 4 ids above the greatest node id 16, "
        "which is the dropped-node signature"
    ]


def test_a_high_water_mark_within_its_slack_is_accepted() -> None:
    graph = {
        "nodes": [{"id": 1}, {"id": 16}],
        "last_node_id": 16 + NODE_ID_SLACK,
        "last_link_id": 0,
    }
    assert high_water_violations(graph) == []


def test_a_graph_with_no_nodes_has_no_mark_to_check() -> None:
    assert high_water_violations({"nodes": [], "links": []}) == []


def test_no_shipped_link_names_a_node_its_graph_does_not_hold() -> None:
    for rel, graph in shipped_graphs():
        for problem in link_reference_violations(graph):
            raise AssertionError(f"{rel}: {problem}")


def test_no_shipped_linear_input_names_a_node_its_graph_does_not_hold() -> None:
    for rel, graph in shipped_graphs():
        for problem in linear_input_violations(graph):
            raise AssertionError(f"{rel}: {problem}")


def test_every_shipped_high_water_mark_covers_the_ids_in_its_graph() -> None:
    for rel, graph in shipped_graphs():
        for problem in high_water_violations(graph):
            raise AssertionError(f"{rel}: {problem}")
