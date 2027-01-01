"""Gate: every shipped lab graph wires its nodes consistently.

ComfyUI resolves a graph at Queue time: a link row that disagrees with the slot
bookkeeping, a type mismatch between a socket pair, a required sampler input
left unwired, or an App with no terminal node all fail on the GPU box after the
operator pressed Run. Every one of those is provable offline against the JSON,
which is what this gate does. The companion ``_lab_node_catalog`` gate covers
class names and widget widths; this one covers the wiring between nodes.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from _lab_paths import cached_lab_graph_rows
from _lab_wiring import _expert_loader_findings
from _lab_wiring import custom_output_node_types
from _lab_wiring import wiring_findings


def _slot(**kwargs: Any) -> dict[str, Any]:
    """Build one slot dict with sane defaults.

    Args:
        **kwargs: Overrides merged into the slot dict.

    Returns:
        A slot dict shaped for :func:`wiring_findings`.
    """
    slot: dict[str, Any] = {"name": "out", "type": "LATENT", "links": []}
    slot.update(kwargs)
    return slot


def _in(**kwargs: Any) -> dict[str, Any]:
    """Build one input slot dict with sane defaults.

    Args:
        **kwargs: Overrides merged into the slot dict.

    Returns:
        An input slot dict shaped for :func:`wiring_findings`.
    """
    slot: dict[str, Any] = {"name": "in", "type": "LATENT", "link": None}
    slot.update(kwargs)
    return slot


def _node(
    node_id: int,
    ntype: str,
    *,
    inputs: list[dict[str, Any]] | None = None,
    outputs: list[dict[str, Any]] | None = None,
    widgets: list[Any] | None = None,
) -> dict[str, Any]:
    """Build one node dict the way a lab graph stores it.

    Args:
        node_id: LiteGraph node id.
        ntype: ``class_type`` to claim.
        inputs: Input slot dicts.
        outputs: Output slot dicts.
        widgets: ``widgets_values`` to store.

    Returns:
        A node dict shaped for :func:`wiring_findings`.
    """
    return {
        "id": node_id,
        "type": ntype,
        "inputs": inputs if inputs is not None else [],
        "outputs": outputs if outputs is not None else [],
        "widgets_values": widgets if widgets is not None else [],
    }


def _link(link_id: int, origin: int, oslot: int, target: int, tslot: int, ltype: str) -> list[Any]:
    """Build one link row in ComfyUI order.

    Args:
        link_id: Link id.
        origin: Origin node id.
        oslot: Origin output slot index.
        target: Target node id.
        tslot: Target input slot index.
        ltype: Link type string.

    Returns:
        A link row shaped for :func:`wiring_findings`.
    """
    return [link_id, origin, oslot, target, tslot, ltype]


def _chain() -> dict[str, Any]:
    """A clean KSampler -> VAEDecode -> SaveImage graph.

    Returns:
        A graph dict shaped for :func:`wiring_findings`, with every required
        input wired from a Note stand-in that owns the matching outputs.
    """
    return {
        "nodes": [
            _node(
                1,
                "KSampler",
                inputs=[
                    _in(name="model", type="MODEL", link=11),
                    _in(name="positive", type="CONDITIONING", link=12),
                    _in(name="negative", type="CONDITIONING", link=13),
                    _in(name="latent_image", type="LATENT", link=14),
                ],
                outputs=[_slot(name="LATENT", links=[1])],
                widgets=[42, "fixed", 4, 1.0, "euler", "simple", 1.0],
            ),
            _node(
                2,
                "SaveImage",
                inputs=[_in(name="images", type="IMAGE", link=3)],
            ),
            _node(
                3,
                "VAEDecode",
                inputs=[
                    _in(name="samples", type="LATENT", link=1),
                    _in(name="vae", type="VAE", link=2),
                ],
                outputs=[_slot(name="IMAGE", type="IMAGE", links=[3])],
            ),
            _node(
                4,
                "VAELoader",
                outputs=[_slot(name="VAE", type="VAE", links=[2])],
                widgets=["vae.safetensors"],
            ),
            _node(
                9,
                "Note",
                outputs=[
                    _slot(name="MODEL", type="MODEL", links=[11]),
                    _slot(name="pos", type="CONDITIONING", links=[12]),
                    _slot(name="neg", type="CONDITIONING", links=[13]),
                    _slot(name="lat", type="LATENT", links=[14]),
                ],
            ),
        ],
        "links": [
            _link(1, 1, 0, 3, 0, "LATENT"),
            _link(2, 4, 0, 3, 1, "VAE"),
            _link(3, 3, 0, 2, 0, "IMAGE"),
            _link(11, 9, 0, 1, 0, "MODEL"),
            _link(12, 9, 1, 1, 1, "CONDITIONING"),
            _link(13, 9, 2, 1, 2, "CONDITIONING"),
            _link(14, 9, 3, 1, 3, "LATENT"),
        ],
    }


# --- happy path -------------------------------------------------------------


def test_a_consistent_graph_has_no_findings() -> None:
    assert wiring_findings(_chain()) == []


# --- link table integrity ---------------------------------------------------


def test_a_malformed_link_row_is_a_finding() -> None:
    graph = _chain()
    graph["links"][0] = [1, 1, 0, 3, 0]
    assert wiring_findings(graph) == ["link 1: row is not a 6-field link"]


def test_a_duplicate_link_id_is_a_finding() -> None:
    graph = _chain()
    graph["links"].append(_link(1, 1, 0, 3, 0, "LATENT"))
    assert wiring_findings(graph) == ["link 1: duplicate link id"]


def test_a_link_naming_a_missing_node_is_a_finding() -> None:
    graph = _chain()
    graph["links"][0] = _link(1, 1, 0, 99, 0, "LATENT")
    findings = wiring_findings(graph)
    assert "link 1: target node 99 does not exist" in findings


def test_a_self_link_is_a_finding() -> None:
    graph = {
        "nodes": [
            _node(
                1,
                "SaveImage",
                inputs=[_in(name="images", type="IMAGE", link=1)],
                outputs=[_slot(name="IMAGE", type="IMAGE", links=[1])],
            )
        ],
        "links": [_link(1, 1, 0, 1, 0, "IMAGE")],
    }
    assert wiring_findings(graph) == ["link 1: node 1 links to itself"]


def test_a_slot_index_past_the_node_slots_is_a_finding() -> None:
    graph = _chain()
    graph["links"][0] = _link(1, 1, 3, 3, 0, "LATENT")
    findings = wiring_findings(graph)
    assert "link 1: origin slot 3 out of range on node 1 (1 outputs)" in findings


def test_a_link_missing_from_the_origin_slot_bookkeeping_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"][0]["outputs"][0]["links"] = []
    findings = wiring_findings(graph)
    assert "link 1: absent from node 1 output slot 0 links" in findings


def test_a_link_missing_from_the_target_slot_bookkeeping_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"][2]["inputs"][0]["link"] = None
    findings = wiring_findings(graph)
    assert "link 1: absent from node 3 input slot 0" in findings


def test_a_dangling_input_reference_is_a_finding() -> None:
    graph = _chain()
    graph["links"] = [row for row in graph["links"] if row[0] != 3]
    findings = wiring_findings(graph)
    assert "node 2 input slot 0 claims link 3 that is not in the link table" in findings


def test_a_dangling_output_reference_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"][0]["outputs"][0]["links"] = [1, 77]
    findings = wiring_findings(graph)
    assert "node 1 output slot 0 claims link 77 that is not in the link table" in findings


# --- malformed slots --------------------------------------------------------


def test_a_null_output_slot_is_a_finding() -> None:
    """Defect F1: a null slot is unreadable, so it is a finding, not a crash."""
    graph = _chain()
    graph["nodes"][0]["outputs"] = [None]
    findings = wiring_findings(graph)
    assert "link 1: node 1 output slot 0 is not a dict" in findings
    assert "node 1 output slot 0 is not a dict" in findings


def test_a_null_input_slot_is_a_bookkeeping_finding() -> None:
    """The bookkeeping walker reads inputs the same way, so it guards them too."""
    graph = _chain()
    graph["nodes"][4]["inputs"] = [None]
    assert "node 9 input slot 0 is not a dict" in wiring_findings(graph)


def test_a_link_targeting_a_null_slot_is_a_finding() -> None:
    """Link 1 aims at node 3 slot 0, so the link table reads that null slot."""
    graph = _chain()
    graph["nodes"][2]["inputs"] = [None]
    findings = wiring_findings(graph)
    assert "link 1: node 3 input slot 0 is not a dict" in findings
    assert "node 3 input slot 0 is not a dict" in findings


# --- type agreement ---------------------------------------------------------


def test_a_link_type_mismatch_against_a_socket_is_a_finding() -> None:
    graph = _chain()
    graph["links"][2] = _link(3, 3, 0, 2, 0, "MASK")
    findings = wiring_findings(graph)
    assert "link 3: type MASK does not match node 3 output slot 0 type IMAGE" in findings
    assert "link 3: type MASK does not match node 2 input slot 0 type IMAGE" in findings


def test_a_typeless_slot_does_not_trip_the_type_check() -> None:
    graph = _chain()
    del graph["nodes"][2]["inputs"][0]["type"]
    del graph["nodes"][0]["outputs"][0]["type"]
    assert wiring_findings(graph) == []


# --- required inputs --------------------------------------------------------


def test_an_unwired_required_sampler_input_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"][0]["inputs"][2]["link"] = None
    graph["links"] = [row for row in graph["links"] if row[0] != 13]
    graph["nodes"][4]["outputs"][2]["links"] = []
    findings = wiring_findings(graph)
    assert "node 1 (KSampler): required input 'negative' is unwired" in findings


def test_a_missing_required_input_slot_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"][0]["inputs"].pop(1)
    graph["nodes"][0]["inputs"][1]["link"] = None
    graph["nodes"][0]["inputs"][2]["link"] = None
    graph["links"] = [row for row in graph["links"] if row[0] not in (12, 13, 14)]
    graph["nodes"][4]["outputs"][1]["links"] = []
    graph["nodes"][4]["outputs"][2]["links"] = []
    graph["nodes"][4]["outputs"][3]["links"] = []
    findings = wiring_findings(graph)
    assert "node 1 (KSampler): required input 'positive' has no slot" in findings


def test_a_second_slot_with_a_link_satisfies_the_requirement() -> None:
    """Repeater sockets stack: any linked slot with the name counts."""
    graph = _chain()
    graph["nodes"][0]["inputs"].append(_in(name="model", type="MODEL", link=None))
    assert wiring_findings(graph) == []


_SAVER_SOCKETS: tuple[tuple[str, str, str], ...] = (
    ("SaveAnimatedPNG", "images", "IMAGE"),
    ("SaveAnimatedWEBP", "images", "IMAGE"),
    ("SaveAudio", "audio", "AUDIO"),
    ("SaveGLB", "mesh", "MESH"),
    ("VHS_VideoCombine", "images", "IMAGE"),
)


def _writer_graph(ntype: str, socket: str, link_type: str, *, wired: bool) -> dict[str, Any]:
    """Build a one-writer graph whose media socket is or is not fed.

    Args:
        ntype: Saver class under test.
        socket: Name of the required media socket.
        link_type: Link type of that socket.
        wired: When True, feed the socket from a Note stand-in.

    Returns:
        A graph dict shaped for :func:`wiring_findings`.
    """
    if not wired:
        writer = _node(1, ntype, inputs=[_in(name=socket, type=link_type, link=None)])
        return {"nodes": [_author_combine_widgets(writer, ntype)], "links": []}
    writer = _node(1, ntype, inputs=[_in(name=socket, type=link_type, link=5)])
    return {
        "nodes": [
            _author_combine_widgets(writer, ntype),
            _node(2, "Note", outputs=[_slot(name=link_type, type=link_type, links=[5])]),
        ],
        "links": [_link(5, 2, 0, 1, 0, link_type)],
    }


def _author_combine_widgets(node: dict[str, Any], ntype: str) -> dict[str, Any]:
    """Give a VHS combine node the widgets its own gate demands.

    Args:
        node: The writer node under test.
        ntype: Class it claims.

    Returns:
        The same node, so a combine node is not also reported for an unauthored
        ``filename_prefix`` while its socket is what the test is about.
    """
    if ntype == "VHS_VideoCombine":
        node["widgets_values"] = {
            "filename_prefix": "ez_clip",
            "format": "video/h264-mp4",
            "frame_rate": "24",
        }
    return node


@pytest.mark.parametrize(("ntype", "socket", "link_type"), _SAVER_SOCKETS)
def test_an_unwired_required_saver_socket_is_a_finding(
    ntype: str, socket: str, link_type: str
) -> None:
    """A writer with no media to write dies at Queue, so the gate says so."""
    graph = _writer_graph(ntype, socket, link_type, wired=False)
    assert wiring_findings(graph) == [f"node 1 ({ntype}): required input '{socket}' is unwired"]


@pytest.mark.parametrize(("ntype", "socket", "link_type"), _SAVER_SOCKETS)
def test_a_wired_required_saver_socket_is_clean(
    ntype: str, socket: str, link_type: str
) -> None:
    graph = _writer_graph(ntype, socket, link_type, wired=True)
    assert wiring_findings(graph) == []


def test_a_declared_optional_writer_is_excused() -> None:
    """``extra.lab_optional_unwired`` is the graph's own word that the socket
    stays empty on purpose, so it excuses the class here as it does the
    completeness auditor."""
    graph = _writer_graph("SaveAudio", "audio", "AUDIO", wired=False)
    graph["extra"] = {"lab_optional_unwired": ["SaveAudio"]}
    assert wiring_findings(graph) == []


def test_a_declaration_excuses_only_its_own_class() -> None:
    graph = _writer_graph("SaveAudio", "audio", "AUDIO", wired=False)
    graph["nodes"].append(
        _author_combine_widgets(
            _node(3, "VHS_VideoCombine", inputs=[_in(name="images", type="IMAGE", link=None)]),
            "VHS_VideoCombine",
        )
    )
    graph["extra"] = {"lab_optional_unwired": ["SaveAudio"]}
    assert wiring_findings(graph) == ["node 3 (VHS_VideoCombine): required input 'images' is unwired"]


# --- terminals --------------------------------------------------------------

def test_a_graph_with_no_output_node_is_a_finding() -> None:
    graph = {
        "nodes": [
            _node(
                1,
                "EmptyFlux2LatentImage",
                outputs=[_slot(name="LATENT")],
                widgets=[1024, 1024, 1],
            )
        ],
        "links": [],
    }
    assert wiring_findings(graph) == ["graph has no terminal output node"]


# --- loader authoring -------------------------------------------------------


def test_an_unauthored_load_image_widget_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"].append(_node(10, "LoadImage", widgets=[""]))
    findings = wiring_findings(graph)
    assert "node 10 (LoadImage): image widget is not authored" in findings


def test_a_linked_load_image_skips_the_widget_authoring_check() -> None:
    graph = _chain()
    graph["nodes"].append(
        _node(
            10,
            "LoadImage",
            inputs=[{"name": "image", "type": "STRING", "link": 40, "widget": {"name": "image"}}],
            outputs=[_slot(name="IMAGE", type="IMAGE", links=[])],
            widgets=[""],
        )
    )
    graph["links"].append(_link(40, 9, 0, 10, 0, "STRING"))
    graph["nodes"][4]["outputs"][0]["links"] = [11, 40]
    findings = wiring_findings(graph)
    assert not [f for f in findings if "LoadImage" in f]


# --- widget sanity ----------------------------------------------------------


def test_an_out_of_range_sampler_widget_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"][0]["widgets_values"] = [42, "fixed", 0, 1.0, "euler", "simple", 1.5]
    findings = wiring_findings(graph)
    assert "node 1 (KSampler): steps must be >= 1, got 0" in findings
    assert "node 1 (KSampler): denoise must be in (0, 1], got 1.5" in findings


def test_a_linked_sampler_widget_skips_the_range_check() -> None:
    graph = _chain()
    graph["nodes"][0]["widgets_values"][2] = 0
    graph["nodes"][0]["inputs"].append(
        {"name": "steps", "type": "INT", "link": 41, "widget": {"name": "steps"}}
    )
    graph["nodes"].append(
        _node(10, "PrimitiveNode", outputs=[_slot(name="value", type="INT", links=[41])])
    )
    graph["links"].append(_link(41, 10, 0, 1, 4, "INT"))
    findings = wiring_findings(graph)
    assert not [f for f in findings if "steps" in f]


def test_an_off_grid_latent_size_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"].append(
        _node(10, "EmptyFlux2LatentImage", outputs=[_slot(name="LATENT")], widgets=[423, 512, 1])
    )
    findings = wiring_findings(graph)
    assert "node 10 (EmptyFlux2LatentImage): width 423 is off the 8 px latent grid" in findings


def test_an_empty_video_filename_prefix_is_a_finding() -> None:
    graph = _chain()
    graph["nodes"].append(
        _node(
            10,
            "VHS_VideoCombine",
            inputs=[_in(name="images", type="IMAGE", link=42)],
            widgets=[24, 0, "", "video/h264-mp4", "yuv420p", 19, True, False, False, True],
        )
    )
    graph["nodes"][2]["outputs"][0]["links"] = [3, 42]
    graph["links"].append(_link(42, 3, 0, 10, 0, "IMAGE"))
    findings = wiring_findings(graph)
    assert "node 10 (VHS_VideoCombine): filename_prefix is not authored" in findings


def test_dict_shaped_widgets_are_read_by_key() -> None:
    """Newer frontend saves store widgets_values as a name-keyed dict."""
    graph = _chain()
    video_node = _node(
        10,
        "VHS_VideoCombine",
        inputs=[_in(name="images", type="IMAGE", link=42)],
    )
    video_node["widgets_values"] = {"filename_prefix": "", "format": "video/h264-mp4"}
    graph["nodes"].append(video_node)
    graph["nodes"][2]["outputs"][0]["links"] = [3, 42]
    graph["links"].append(_link(42, 3, 0, 10, 0, "IMAGE"))
    findings = wiring_findings(graph)
    assert "node 10 (VHS_VideoCombine): filename_prefix is not authored" in findings


# --- terminal harvest -------------------------------------------------------


def test_custom_output_nodes_count_as_terminals(tmp_path: Path) -> None:
    source = tmp_path / "ez_demo" / "nodes.py"
    source.parent.mkdir()
    source.write_text(
        "class PlainNode:\n    def run(self):\n        return 1\n\n"
        "class ShowyNode:\n    OUTPUT_NODE = True\n\n"
        "class LaterNode:\n    OTHER = True\n",
        encoding="utf-8",
    )
    assert custom_output_node_types(tmp_path) == frozenset({"ShowyNode"})


# --- shipped graphs ---------------------------------------------------------


def _video(
    *,
    family: str = "Wan 5B",
    latent_type: str = "Wan22ImageToVideoLatent",
    length: int = 121,
    duration: str = "5 seconds",
    width: int = 832,
    height: int = 480,
    preset: str = "Wan - 16:9 YouTube (832x480)",
    fps: Any = "24",
    ifb_index: int | None = None,
    unet: str | None = None,
    unet_wired: bool = True,
) -> dict[str, Any]:
    """A KSampler -> VAEDecode -> VHS (+ last-frame SaveImage) video graph.

    Args:
        family: EZVideoFormat family widget.
        latent_type: Class of the pixel-frame latent producer.
        length: Authored ``length`` widget of that producer.
        duration: EZVideoFormat ``duration_s`` combo value.
        width: EZVideoFormat width widget.
        height: EZVideoFormat height widget.
        preset: EZVideoFormat format combo label.
        fps: VHS ``frame_rate`` value.
        ifb_index: When set, add ImageFromBatch -> SaveImage "Save last frame".
        unet: When set, a UNETLoader pinning this file feeds the sampler MODEL.
        unet_wired: False leaves that loader's output with an empty links list.

    Returns:
        A graph dict shaped for :func:`wiring_findings`.
    """
    nodes = [
        _node(
            1,
            "KSampler",
            inputs=[
                _in(name="model", type="MODEL", link=11),
                _in(name="positive", type="CONDITIONING", link=12),
                _in(name="negative", type="CONDITIONING", link=13),
                _in(name="latent_image", type="LATENT", link=14),
            ],
            outputs=[_slot(name="LATENT", links=[1])],
            widgets=[42, "fixed", 20, 5.0, "euler", "simple", 1.0],
        ),
        _node(
            3,
            "VAEDecode",
            inputs=[
                _in(name="samples", type="LATENT", link=1),
                _in(name="vae", type="VAE", link=2),
            ],
            outputs=[_slot(name="IMAGE", type="IMAGE", links=[3] if ifb_index is None else [3, 4])],
        ),
        _node(
            4,
            "VAELoader",
            outputs=[_slot(name="VAE", type="VAE", links=[2])],
            widgets=["wan2.2_vae.safetensors"],
        ),
        _node(
            6,
            latent_type,
            outputs=[_slot(name="LATENT", links=[14])],
            widgets=[width, height, length, 1],
        ),
        _node(7, "EZVideoFormat", widgets=[family, preset, width, height, "Match input", duration]),
        _node(
            10,
            "VHS_VideoCombine",
            inputs=[_in(name="images", type="IMAGE", link=3)],
        ),
    ]
    nodes[-1]["widgets_values"] = {
        "frame_rate": fps,
        "loop_count": "0",
        "filename_prefix": "ez_clip",
        "format": "video/h264-mp4",
        "pix_fmt": "yuv420p",
        "crf": "18",
        "save_metadata": "True",
        "trim_to_audio": "False",
        "pingpong": "False",
        "save_output": "True",
    }
    expert = 13 if unet is not None and unet_wired else 9
    links = [
        _link(1, 1, 0, 3, 0, "LATENT"),
        _link(2, 4, 0, 3, 1, "VAE"),
        _link(3, 3, 0, 10, 0, "IMAGE"),
        _link(11, expert, 0, 1, 0, "MODEL"),
        _link(12, 9, 1, 1, 1, "CONDITIONING"),
        _link(13, 9, 2, 1, 2, "CONDITIONING"),
        _link(14, 6, 0, 1, 3, "LATENT"),
    ]
    note = _node(
        9,
        "Note",
        outputs=[
            _slot(name="MODEL", type="MODEL", links=[] if expert == 13 else [11]),
            _slot(name="pos", type="CONDITIONING", links=[12]),
            _slot(name="neg", type="CONDITIONING", links=[13]),
        ],
    )
    nodes.append(note)
    if unet is not None:
        nodes.append(
            _node(
                13,
                "UNETLoader",
                outputs=[_slot(name="MODEL", type="MODEL", links=[11] if unet_wired else [])],
                widgets=[unet, "default"],
            )
        )
    if ifb_index is not None:
        nodes.append(
            _node(
                8,
                "ImageFromBatch",
                inputs=[_in(name="images", type="IMAGE", link=4)],
                outputs=[_slot(name="IMAGE", type="IMAGE", links=[6])],
                widgets=[ifb_index, 1],
            )
        )
        nodes.append(
            _node(
                12,
                "SaveImage",
                inputs=[_in(name="images", type="IMAGE", link=6)],
                widgets=["ez_clip_last"],
            )
        )
        nodes[-1]["title"] = "Save last frame"
        links += [_link(4, 3, 0, 8, 0, "IMAGE"), _link(6, 8, 0, 12, 0, "IMAGE")]
    return {"nodes": nodes, "links": links}


def test_a_honest_video_graph_has_no_findings() -> None:
    assert wiring_findings(_video()) == []
    assert wiring_findings(_video(family="LTX-2.5", latent_type="EmptyLTXVLatentVideo", length=193, duration="8 seconds")) == []


def test_a_wan_mislabelled_duration_is_a_finding() -> None:
    findings = wiring_findings(_video(duration="8 seconds"))
    assert "node 7 (EZVideoFormat): '8 seconds' does not match the rendered 5.0s clip" in findings


def test_an_ltx_mislabelled_duration_is_a_finding() -> None:
    graph = _video(family="LTX-2.5", latent_type="EmptyLTXVLatentVideo", length=121, duration="8 seconds")
    findings = wiring_findings(graph)
    assert "node 7 (EZVideoFormat): '8 seconds' does not match the 121-frame clip (121 decoded)" in findings


def test_an_illegal_ltx_length_is_a_finding() -> None:
    graph = _video(family="LTX-2.5", latent_type="EmptyLTXVLatentVideo", length=120, duration="5 seconds")
    findings = wiring_findings(graph)
    assert any("length 120 is not 1+8n" in f and "decodes 113" in f for f in findings)


def test_a_batch_index_outside_the_clip_is_a_finding() -> None:
    findings = wiring_findings(_video(ifb_index=300))
    assert "node 8 (ImageFromBatch): batch_index 300 outside the 121-frame clip" in findings


def test_a_stale_last_frame_pick_is_a_finding() -> None:
    findings = wiring_findings(_video(ifb_index=119))
    assert "node 8 (ImageFromBatch): last-frame pick at 119, clip holds 121 frames (last is 120)" in findings
    assert wiring_findings(_video(ifb_index=120)) == []


def test_a_preset_size_contradiction_is_a_finding() -> None:
    findings = wiring_findings(_video(height=512))
    assert "node 7 (EZVideoFormat): 832x512 contradicts preset 'Wan - 16:9 YouTube (832x480)'" in findings


def test_an_off_grid_canvas_is_a_finding() -> None:
    findings = wiring_findings(_video(width=840, preset="Custom"))
    assert "node 7 (EZVideoFormat): width 840 off the 16 px canvas grid" in findings


def test_a_bad_vhs_combine_widget_is_a_finding() -> None:
    graph = _video(fps="0")
    assert "node 10 (VHS_VideoCombine): frame_rate 0.0 outside (0, 60]" in wiring_findings(graph)
    graph = _video(fps="fast")
    assert "node 10 (VHS_VideoCombine): frame_rate 'fast' is not a number" in wiring_findings(graph)
    graph = _video()
    graph["nodes"][5]["widgets_values"]["format"] = "mp4"
    assert "node 10 (VHS_VideoCombine): format 'mp4' is not a mime type" in wiring_findings(graph)


# --- expert loaders ---------------------------------------------------------

_WAN_5B_UNET = "wan2.2_ti2v_5B_fp16.safetensors"
_WAN_14B_UNET = "wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors"


def test_a_14b_expert_beside_the_5b_latent_is_a_finding() -> None:
    """Wan22ImageToVideoLatent builds the 5B latent; a 14B pin cannot read it."""
    findings = wiring_findings(_video(unet=_WAN_14B_UNET))
    assert (
        "node 13 (UNETLoader): wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors is a 14B expert, "
        "but node 6 (Wan22ImageToVideoLatent) builds the 5B latent"
    ) in findings


def test_a_wan_latent_with_no_wan_vae_is_a_finding() -> None:
    """wan_2.1_vae is not the decoder this latent node was built for."""
    graph = _video()
    graph["nodes"][2]["widgets_values"] = ["wan_2.1_vae.safetensors"]
    assert "node 6 (Wan22ImageToVideoLatent): no wired loader pins wan2.2_vae" in wiring_findings(graph)


def test_a_5b_expert_with_the_wan_vae_is_clean() -> None:
    """The shipped 5B pin beside wan2.2_vae is the pairing the rule asks for."""
    assert wiring_findings(_video(unet=_WAN_5B_UNET)) == []


def test_an_unwired_expert_loader_is_a_finding() -> None:
    """A loader nothing consumes is dead weight that still shows in the App."""
    findings = wiring_findings(_video(unet=_WAN_5B_UNET, unet_wired=False))
    assert (
        "node 13 (UNETLoader): output slot 0 is unwired; the expert never reaches a sampler"
        in findings
    )


def test_a_foreign_transformer_beside_the_5b_latent_is_a_finding() -> None:
    """Defect HIGH #2: the allowed pin is named, not inferred from the lack of 14B."""
    for name in ("flux1-dev.safetensors", "diffusion_pytorch_model.safetensors"):
        findings = wiring_findings(_video(unet=name))
        assert (
            f"node 13 (UNETLoader): {name} is not the Wan 5B transformer, but node "
            "6 (Wan22ImageToVideoLatent) builds the 5B latent"
        ) in findings


def test_a_lowercase_14b_pin_beside_the_5b_latent_is_a_finding() -> None:
    """Defect HIGH #2: the 14B expert name is matched case-insensitively."""
    findings = wiring_findings(_video(unet="wan2.2_i2v_low_noise_14b_fp8_scaled.safetensors"))
    assert (
        "node 13 (UNETLoader): wan2.2_i2v_low_noise_14b_fp8_scaled.safetensors is a 14B expert, "
        "but node 6 (Wan22ImageToVideoLatent) builds the 5B latent"
    ) in findings


def test_an_unwired_wan_vae_loader_does_not_satisfy_the_vae_clause() -> None:
    """Defect MED #3: a wan2.2_vae loader nothing feeds is not the decoder."""
    graph = _video(unet=_WAN_5B_UNET)
    graph["nodes"][2]["outputs"][0]["links"] = []
    findings = wiring_findings(graph)
    assert "node 6 (Wan22ImageToVideoLatent): no wired loader pins wan2.2_vae" in findings


def test_a_malformed_expert_loader_output_slot_is_a_finding() -> None:
    """Defect LOW #7: a null slot or a null link id is unreadable, not wired."""
    graph = _video(unet=_WAN_5B_UNET)
    loader = next(node for node in graph["nodes"] if node.get("id") == 13)
    unwired = "node 13 (UNETLoader): output slot 0 is unwired; the expert never reaches a sampler"
    loader["outputs"] = [None]
    assert unwired in _expert_loader_findings(graph)
    loader["outputs"] = [{"name": "MODEL", "type": "MODEL", "links": [None]}]
    assert unwired in _expert_loader_findings(graph)


def test_a_wired_expert_loader_is_clean() -> None:
    """The unwired rule is not Wan-scoped: a wired LTX expert adds no line."""
    graph = _video(
        family="LTX-2.5",
        latent_type="EmptyLTXVLatentVideo",
        length=193,
        duration="8 seconds",
        unet="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors",
    )
    assert wiring_findings(graph) == []


@pytest.mark.parametrize("lab_rel,path,graph", cached_lab_graph_rows())
def test_shipped_graph_wires_cleanly(
    lab_rel: str,
    path: Path,
    graph: dict[str, Any],
) -> None:
    """No shipped App queues a graph whose links disagree with their slots."""
    del path
    findings = wiring_findings(graph)
    assert not findings, f"{lab_rel}: " + "; ".join(findings)
