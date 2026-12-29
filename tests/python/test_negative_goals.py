"""Tests for the goal layer on the negative path, and the s2v family stem.

The positive path has always carried a goal into its system prompt. These
tests hold the negative path to the same contract, hold a goal that ships no
``negative_block`` to today's output, and hold the s2v family to the prompt
file that actually ships.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
CUSTOM = ROOT / "custom_nodes"
DOCKER_PIN = ROOT / "docker" / "install-comfy" / "llama-cpp-cpu.sh"
if str(CUSTOM) not in sys.path:
    sys.path.insert(0, str(CUSTOM))

from _lab_paths import cached_lab_graph_map  # noqa: E402
from ez_prompt_enhance import _styles, client, nodes, samples  # noqa: E402
from ez_prompt_enhance.nodes import EZNegativePromptEnhance  # noqa: E402

SEED = "blur, watermark, extra fingers"
POSITIVE = "A product packshot on white under a soft key light."
KEEP_OUT = "Never crop the label off the box."
GOAL_ID = next(iter(samples.load_goals()))


def _rewrite(system: str, user: str, **kwargs: object) -> tuple[str, None]:
    """Record the composed prompt and return a rewritten negative."""
    del system, user, kwargs
    return "blur, watermark", None


def test_negative_node_offers_a_goal_widget() -> None:
    """The negative node takes a goal the same way a positive node does."""
    spec = EZNegativePromptEnhance.INPUT_TYPES()
    goal = spec["optional"]["goal"]
    assert goal[0] == samples.goal_ids()
    assert goal[1]["default"] == samples.GOAL_AUTO
    tooltip = goal[1]["tooltip"]
    assert tooltip.endswith(".") and tooltip.isascii()
    # Last, so the positional widget values of shipped graphs keep their order.
    assert tuple(spec["optional"]) == ("positive", "goal")


def test_negative_node_ships_the_hidden_catalog_widget() -> None:
    """Catalog rides last among the required widgets, right after ``family``."""
    spec = EZNegativePromptEnhance.INPUT_TYPES()
    assert tuple(spec["required"]) == ("prompt", "enhance", "family", "catalog")
    catalog = spec["required"]["catalog"]
    assert catalog == nodes._CATALOG_INPUT
    tip = catalog[1]["tooltip"]
    assert tip.endswith(".") and tip.isascii()


def test_auto_goal_derives_from_the_catalog_widget() -> None:
    """Shipped graphs leave goal on auto; the catalog widget carries the lane."""
    lane = "photos/thumbnail"
    derived = samples.goal_for_rel(lane)
    assert derived != samples.GOAL_NONE
    node = EZNegativePromptEnhance()
    with (
        patch.object(samples, "goal_field", return_value=KEEP_OUT),
        patch.object(nodes, "complete", side_effect=_rewrite) as mock,
    ):
        out = node.run(SEED, True, "klein", lane, positive=POSITIVE)
    system = str(mock.call_args[0][0])
    assert KEEP_OUT in system
    assert f"\n\nGoal: {samples.goal_label(derived)}\n{KEEP_OUT}" in system
    assert out["result"][0] == "blur, watermark"


def test_goal_negative_text_reaches_the_negative_system() -> None:
    node = EZNegativePromptEnhance()
    with (
        patch.object(samples, "goal_field", return_value=KEEP_OUT),
        patch.object(nodes, "complete", side_effect=_rewrite) as mock,
    ):
        out = node.run(SEED, True, "klein", positive=POSITIVE, goal=GOAL_ID)
    system = str(mock.call_args[0][0])
    assert KEEP_OUT in system
    assert f"\n\nGoal: {samples.goal_label(GOAL_ID)}\n{KEEP_OUT}" in system
    assert out["result"][0] == "blur, watermark"
    assert out["ui"]["passthrough"][0] == ""


def test_goal_without_negative_block_leaves_the_prompt_unchanged() -> None:
    """A goal that ships no negative text is today's behavior, byte for byte."""
    node = EZNegativePromptEnhance()
    with (
        patch.object(samples, "goal_field", return_value=""),
        patch.object(nodes, "complete", side_effect=_rewrite) as mock,
    ):
        goalless = node.run(SEED, True, "klein", positive=POSITIVE, goal=GOAL_ID)
    with patch.object(nodes, "complete", side_effect=_rewrite) as plain:
        none_goal = node.run(
            SEED, True, "klein", positive=POSITIVE, goal=samples.GOAL_NONE
        )
    assert goalless["result"] == none_goal["result"]
    assert str(mock.call_args[0][0]) == str(plain.call_args[0][0])
    assert "Goal: " not in str(mock.call_args[0][0])


def test_goal_negative_block_variants() -> None:
    assert _styles.goal_negative_block(samples.GOAL_NONE) == ""
    assert _styles.goal_negative_block("not-a-goal") == ""
    with patch.object(samples, "goal_field", return_value="  keep the label  "):
        assert _styles.goal_negative_block(GOAL_ID) == (
            f"Goal: {samples.goal_label(GOAL_ID)}\nkeep the label"
        )


def test_with_goal_negative_system_appends_and_passes_through() -> None:
    assert _styles.with_goal_negative_system("BASE", samples.GOAL_NONE) == "BASE"
    assert _styles.with_goal_negative_system("BASE", "not-a-goal") == "BASE"
    assert _styles.with_goal_negative_system("BASE", "") == "BASE"
    with patch.object(samples, "goal_field", return_value=KEEP_OUT):
        out = _styles.with_goal_negative_system("BASE\n", GOAL_ID)
    assert out.startswith("BASE\n\nGoal: ")


def test_s2v_family_reads_the_prompt_that_ships() -> None:
    """``s2v`` is a family id, not a file stem: it ships as negative_wan_s2v."""
    assert nodes.NEGATIVE_STEM_OVERRIDES == {"s2v": "negative_wan_s2v"}
    for stem in nodes.NEGATIVE_STEM_OVERRIDES.values():
        assert (client.PROMPTS_DIR / f"{stem}.txt").is_file(), stem
    node = EZNegativePromptEnhance()
    with patch.object(nodes, "complete", side_effect=_rewrite) as mock:
        out = node.run(SEED, True, "s2v", positive=POSITIVE)
    assert out["ui"]["passthrough"][0] == ""
    assert out["result"][0] == "blur, watermark"
    assert str(mock.call_args[0][0]).startswith(
        client.load_system_prompt("negative_wan_s2v")
    )


def test_missing_negative_prompt_says_so_instead_of_passing_through() -> None:
    node = EZNegativePromptEnhance()
    missing = FileNotFoundError("negative_klein.txt")
    with patch.object(nodes, "load_system_prompt", side_effect=missing):
        out = node.run(SEED, True, "klein", positive=POSITIVE)
    status = out["ui"]["passthrough"][0]
    assert status == "negative prompt missing: negative_klein"
    assert "watermark" in out["result"][0], "the complement still runs"
    with patch.object(nodes, "load_system_prompt", return_value=""):
        empty = node.run(SEED, True, "klein", positive=POSITIVE)
    assert empty["ui"]["passthrough"][0] == "passthrough"


def test_llama_cpp_cpu_version_matches_the_docker_pin() -> None:
    """One number, two readers: the heal path and the image build."""
    text = DOCKER_PIN.read_text(encoding="utf-8")
    match = re.search(r'^LLAMA_CPP_CPU_VERSION="([^"]+)"', text, re.MULTILINE)
    assert match, "llama-cpp-cpu.sh must pin LLAMA_CPP_CPU_VERSION"
    assert client.LLAMA_CPP_CPU_VERSION == match.group(1)
    assert client.LLAMA_CPP_CPU_PKG == f"llama-cpp-python=={match.group(1)}"


def test_a_negative_node_is_born_with_its_lane() -> None:
    """The normalizer and the clone both write the catalog slot.

    The census below reads committed JSON, so it cannot see a producer that
    still emits three widgets. These two calls are the producers.
    """
    from _wire_prompt_enhance import _clone_negative_enhance, normalize_enhance_widgets

    nodes: list[dict[str, object]] = [
        {
            "id": 1,
            "type": "EZNegativePromptEnhance",
            "widgets_values": ["muddy textures", True, "klein"],
        },
    ]
    graph: dict[str, object] = {
        "id": "multi-view",
        "last_node_id": 1,
        "last_link_id": 0,
        "nodes": nodes,
        "links": [],
        "extra": {"lab_rel": "photos/multi-view"},
    }
    normalize_enhance_widgets(graph)
    assert nodes[0]["widgets_values"] == [
        "muddy textures",
        True,
        "klein",
        "photos/multi-view",
    ]

    # A catalog id an author typed on purpose survives the normalizer.
    authored: list[dict[str, object]] = [
        {
            "id": 1,
            "type": "EZNegativePromptEnhance",
            "widgets_values": ["muddy textures", True, "klein", "film_gosee"],
        },
    ]
    normalize_enhance_widgets({**graph, "nodes": authored})
    kept = authored[0]["widgets_values"]
    assert isinstance(kept, list)
    assert kept[3] == "film_gosee"

    # Another graph's _lab path is clone residue, so the graph's own lane wins.
    residue: list[dict[str, object]] = [
        {
            "id": 1,
            "type": "EZNegativePromptEnhance",
            "widgets_values": ["muddy textures", True, "klein", "stills/portrait"],
        },
    ]
    normalize_enhance_widgets({**graph, "nodes": residue})
    replaced = residue[0]["widgets_values"]
    assert isinstance(replaced, list)
    assert replaced[3] == "photos/multi-view"

    clone = _clone_negative_enhance(graph, nodes[0], {"id": 2, "title": "FRONT"})
    assert clone["widgets_values"][3] == "photos/multi-view"


def test_every_shipped_negative_node_carries_its_lane() -> None:
    """A negative node the stamp never reached cannot resolve a goal.

    The node reads the lane off its fourth required widget, so a graph the
    stamp skipped keeps a 3-wide array, its catalog stays blank, and ``auto``
    resolves to ``none``. Builder-owned graphs carry no STAMP_SPECS row and
    sit on the branch of the stamp that has none, which is where the six that
    shipped unstamped came from.
    """
    unstamped = []
    for path, graph in cached_lab_graph_map().items():
        for node in graph.get("nodes") or []:
            if node.get("type") != "EZNegativePromptEnhance":
                continue
            values = node.get("widgets_values")
            if not isinstance(values, list) or len(values) != 4 or not str(values[3]):
                unstamped.append(f"{path.name}#{node.get('id')}")
    assert unstamped == [], f"negative nodes the stamp never reached: {unstamped}"
