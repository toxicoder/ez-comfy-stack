#!/usr/bin/env python3
"""Build the TRELLIS-only lab graph (no Pixal3D).

Run from repo root:
  python3 tests/python/_build_trellis_workflow.py
"""

from __future__ import annotations

from typing import Any

from _lab_layout import finalize_layout
from _lab_paths import lab_dest
from _lab_paths import write_lab_graph
from _stamp_app_mode import apply_lab_completeness_flags
from _stamp_app_mode import ensure_occupancy_note
from _stamp_app_mode import stamp_app_mode

# Matches the sibling 3d apps (`assets/objects/_lab-<slug>/<stem>`) so every mesh
# lands under one output directory that `ez_outputs/catalog.py` walks.
SAVE_PREFIX = "assets/objects/_lab-trellis2/mesh"

# EZCutout sockets, read out of custom_nodes/ez_image/cutout.py: image, backdrop,
# dilate, feather in; image (the cut still), matte, mask and save_mask out. The
# values match the shipped photos/cutout graph so one matte recipe drives both
# canvases: white because a plate going to a mesh printer wants a painted colour
# behind the subject, and a generous rim because hair and fur are thin detail a
# tight matte clips. The node clamps both knobs to 0-32.
BACKDROP = "white"
DILATE = 6
FEATHER = 4

NOTE = """## 3d/trellis2

Klein still -> native TRELLIS.2 INT8 mesh (Comfy core nodes).

```bash
bazelisk run //:manage -- download-3d --tier trellis2
bazelisk run //:manage -- download-3d run --tier birefnet
bazelisk run //:manage -- occupancy enter trellis --yes
```

LoadImage: a Klein still (`ez_still_*.png` or a clay plate). OccupancyGate -> EZUnloadModels -> EZCutout first.
EZCutout (BiRefNet) cuts the character out of its backdrop before the still is conditioned, so the
structure stage meshes the subject instead of the room behind it. Backdrop ships `white`: a plate
going to the mesh printer wants a painted colour, and `transparent` is the one pick that writes real
alpha, which nothing downstream here consumes. Dilate 6 and Feather 4 keep hair and fur off the
matte edge. One subject per Queue is the contract - BiRefNet answers with one focal thing, so a
group shot or a subject the tone of its wall wants a crop or a reshoot first.
The cut is opt-in and fails soft: `birefnet` is not a default download, and with no weights on disk,
a missing `timm` / `kornia` / `einops` / `transformers`, or `EZ_CUTOUT=0` the node hands back the
untouched still and says `no cutout model: image passed through` on the node. Queue without the pack
and you get the old behaviour, background welded to the mesh and all.
UNET: `trellis_2_int8_convrot.safetensors`. CLIP vision: `dino_v3_vit_l.safetensors` (DINOv3 license, opt-in pack).
Upsample `target_resolution` is an int and ComfyUI only accepts 1024-2048 in steps of 128; this lab
graph runs the 1024 floor. Structure decode stays at 32. MeshToFile3D only converts in memory, so
SaveGLB is the node that writes `output/assets/objects/_lab-trellis2/mesh_NNNNN_.glb`.
TRELLIS-only canvas. Do not mint an Asset Bible row from this graph.

DINOv3 is Meta's custom commercial-friendly license - not Apache. MIT TRELLIS weights without DINOv3 cannot Queue.
"""


def _node(
    nid: int,
    ntype: str,
    *,
    pos: tuple[float, float],
    size: tuple[float, float],
    inputs: list[dict[str, Any]],
    outputs: list[dict[str, Any]],
    widgets: list[Any] | None = None,
    title: str | None = None,
    order: int = 0,
) -> dict[str, Any]:
    node: dict[str, Any] = {
        "id": nid,
        "type": ntype,
        "pos": [pos[0], pos[1]],
        "size": [size[0], size[1]],
        "flags": {},
        "order": order,
        "mode": 0,
        "inputs": inputs,
        "outputs": outputs,
        "properties": {"Node name for S&R": ntype, "cnr_id": "comfy-core"},
        "widgets_values": list(widgets or []),
    }
    if title:
        node["title"] = title
    return node


def _in(name: str, typ: str, link: int | None = None) -> dict[str, Any]:
    entry: dict[str, Any] = {"name": name, "type": typ}
    if link is not None:
        entry["link"] = link
    return entry


def _out(
    name: str, typ: str, links: list[int] | None = None, slot: int = 0
) -> dict[str, Any]:
    """One output slot, carrying the ``slot_index`` the Vue renderer reads."""
    return {"name": name, "type": typ, "links": list(links or []), "slot_index": slot}


def _widget_in(name: str, typ: str) -> dict[str, Any]:
    """One unwired widget-backed input slot, the way the frontend serializes it.

    Args:
        name: Socket name the node class declares.
        typ: Socket type the node class declares.

    Returns:
        An input-slot dict carrying the widget back-reference and no link.
    """
    return {"name": name, "type": typ, "link": None, "widget": {"name": name}}


class _Wires:
    """Link table that keeps node slot back-references in sync.

    Shared by every 3d builder so a hand-assembled graph serializes the same
    way ``_lab_graph.Graph.link`` does.
    """

    def __init__(self) -> None:
        self.links: list[list[Any]] = []
        self._lid = 0

    @property
    def last_link_id(self) -> int:
        return self._lid

    def wire(
        self,
        frm: dict[str, Any],
        fslot: int,
        to: dict[str, Any],
        tslot: int,
        ltype: str,
    ) -> int:
        self._lid += 1
        link_id = self._lid
        self.links.append([link_id, int(frm["id"]), fslot, int(to["id"]), tslot, ltype])
        frm["outputs"][fslot]["links"].append(link_id)
        to["inputs"][tslot]["link"] = link_id
        return link_id


def build_trellis() -> dict[str, Any]:
    wires = _Wires()

    note = _node(
        1,
        "Note",
        pos=(40, 40),
        size=(720, 360),
        inputs=[],
        outputs=[],
        widgets=[NOTE],
        title="Operator note",
        order=0,
    )
    load = _node(
        2,
        "LoadImage",
        pos=(40, 440),
        size=(320, 314),
        inputs=[],
        outputs=[_out("IMAGE", "IMAGE"), _out("MASK", "MASK")],
        widgets=["example.png", "image"],
        title="Klein still",
        order=1,
    )
    unload = _node(
        3,
        "EZUnloadModels",
        pos=(400, 440),
        size=(280, 80),
        inputs=[_in("image", "IMAGE")],
        outputs=[_out("image", "IMAGE")],
        title="Unload models (pass IMAGE)",
        order=2,
    )
    cutout = _node(
        23,
        "EZCutout",
        pos=(400, 620),
        size=(300, 150),
        inputs=[
            _in("image", "IMAGE"),
            _widget_in("backdrop", "COMBO"),
            _widget_in("dilate", "INT"),
            _widget_in("feather", "INT"),
        ],
        outputs=[
            _out("image", "IMAGE"),
            _out("matte", "IMAGE", slot=1),
            _out("mask", "MASK", slot=2),
            _out("save_mask", "MASK", slot=3),
        ],
        widgets=[BACKDROP, DILATE, FEATHER],
        title="BiRefNet cutout",
        order=22,
    )
    clip = _node(
        4,
        "CLIPVisionLoader",
        pos=(40, 800),
        size=(360, 80),
        inputs=[],
        outputs=[_out("CLIP_VISION", "CLIP_VISION")],
        widgets=["dino_v3_vit_l.safetensors"],
        title="DINOv3 ViT-L",
        order=3,
    )
    unet = _node(
        5,
        "UNETLoader",
        pos=(40, 920),
        size=(360, 90),
        inputs=[],
        outputs=[_out("MODEL", "MODEL")],
        widgets=["trellis_2_int8_convrot.safetensors", "default"],
        title="TRELLIS.2 INT8",
        order=4,
    )
    vae_shape = _node(
        6,
        "VAELoader",
        pos=(40, 1040),
        size=(360, 70),
        inputs=[],
        outputs=[_out("VAE", "VAE")],
        widgets=["trellis_2_shape_vae_bf16.safetensors"],
        title="Shape VAE",
        order=5,
    )
    vae_tex = _node(
        7,
        "VAELoader",
        pos=(40, 1140),
        size=(360, 70),
        inputs=[],
        outputs=[_out("VAE", "VAE")],
        widgets=["trellis_2_texture_vae_bf16.safetensors"],
        title="Texture VAE",
        order=6,
    )
    cond = _node(
        8,
        "Trellis2Conditioning",
        pos=(720, 440),
        size=(260, 80),
        inputs=[_in("clip_vision_model", "CLIP_VISION"), _in("image", "IMAGE")],
        outputs=[_out("positive", "CONDITIONING"), _out("negative", "CONDITIONING")],
        title="Trellis2 conditioning",
        order=7,
    )
    empty = _node(
        9,
        "EmptyTrellis2LatentStructure",
        pos=(720, 560),
        size=(260, 80),
        inputs=[],
        outputs=[_out("LATENT", "LATENT")],
        widgets=[1],
        title="Empty structure x1",
        order=8,
    )
    ks_struct = _node(
        10,
        "KSampler",
        pos=(1040, 440),
        size=(280, 270),
        inputs=[
            _in("model", "MODEL"),
            _in("positive", "CONDITIONING"),
            _in("negative", "CONDITIONING"),
            _in("latent_image", "LATENT"),
        ],
        outputs=[_out("LATENT", "LATENT")],
        widgets=[42, "fixed", 12, 7.5, "euler", "normal", 1],
        title="KSampler (structure)",
        order=9,
    )
    decode_struct = _node(
        11,
        "VaeDecodeStructureTrellis2",
        pos=(1380, 440),
        size=(280, 90),
        inputs=[_in("samples", "LATENT"), _in("vae", "VAE")],
        outputs=[_out("voxel", "VOXEL")],
        widgets=["32"],
        title="Decode structure 32",
        order=10,
    )
    shape_stage = _node(
        12,
        "Trellis2ShapeStage",
        pos=(1380, 560),
        size=(280, 80),
        inputs=[
            _in("positive", "CONDITIONING"),
            _in("negative", "CONDITIONING"),
            _in("voxel", "VOXEL"),
        ],
        outputs=[
            _out("positive", "CONDITIONING"),
            _out("negative", "CONDITIONING"),
            _out("LATENT", "LATENT"),
        ],
        order=11,
    )
    ks_shape = _node(
        13,
        "KSampler",
        pos=(1720, 440),
        size=(280, 270),
        inputs=[
            _in("model", "MODEL"),
            _in("positive", "CONDITIONING"),
            _in("negative", "CONDITIONING"),
            _in("latent_image", "LATENT"),
        ],
        outputs=[_out("LATENT", "LATENT")],
        widgets=[42, "fixed", 12, 7.5, "euler", "normal", 1],
        title="KSampler (shape)",
        order=12,
    )
    upsample = _node(
        14,
        "Trellis2UpsampleStage",
        pos=(2060, 440),
        size=(300, 130),
        inputs=[
            _in("positive", "CONDITIONING"),
            _in("negative", "CONDITIONING"),
            _in("shape_latent", "LATENT"),
            _in("vae", "VAE"),
        ],
        outputs=[
            _out("positive", "CONDITIONING"),
            _out("negative", "CONDITIONING"),
            _out("LATENT", "LATENT"),
        ],
        widgets=[1024],
        title="Upsample 1024",
        order=13,
    )
    ks_up = _node(
        15,
        "KSampler",
        pos=(2420, 440),
        size=(280, 270),
        inputs=[
            _in("model", "MODEL"),
            _in("positive", "CONDITIONING"),
            _in("negative", "CONDITIONING"),
            _in("latent_image", "LATENT"),
        ],
        outputs=[_out("LATENT", "LATENT")],
        widgets=[42, "fixed", 12, 7.5, "euler", "simple", 1],
        title="KSampler (1024)",
        order=14,
    )
    decode_shape = _node(
        16,
        "VaeDecodeShapeTrellis",
        pos=(2760, 440),
        size=(280, 80),
        inputs=[_in("samples", "LATENT"), _in("vae", "VAE")],
        outputs=[_out("mesh", "MESH"), _out("shape_subdivides", "SHAPE_SUBDIVIDES")],
        order=15,
    )
    tex_stage = _node(
        17,
        "Trellis2TextureStage",
        pos=(2760, 560),
        size=(280, 100),
        inputs=[
            _in("positive", "CONDITIONING"),
            _in("negative", "CONDITIONING"),
            _in("shape_latent", "LATENT"),
        ],
        outputs=[
            _out("positive", "CONDITIONING"),
            _out("negative", "CONDITIONING"),
            _out("LATENT", "LATENT"),
        ],
        order=16,
    )
    ks_tex = _node(
        18,
        "KSampler",
        pos=(3100, 440),
        size=(280, 270),
        inputs=[
            _in("model", "MODEL"),
            _in("positive", "CONDITIONING"),
            _in("negative", "CONDITIONING"),
            _in("latent_image", "LATENT"),
        ],
        outputs=[_out("LATENT", "LATENT")],
        widgets=[43, "fixed", 12, 1, "euler", "normal", 1],
        title="KSampler (texture)",
        order=17,
    )
    decode_tex = _node(
        19,
        "VaeDecodeTextureTrellis",
        pos=(3440, 440),
        size=(280, 100),
        inputs=[
            _in("samples", "LATENT"),
            _in("vae", "VAE"),
            _in("shape_subdivides", "SHAPE_SUBDIVIDES"),
        ],
        outputs=[_out("voxel_colors", "VOXEL")],
        order=18,
    )
    paint = _node(
        20,
        "PaintMesh",
        pos=(3780, 440),
        size=(240, 80),
        inputs=[_in("mesh", "MESH"), _in("voxel_colors", "VOXEL")],
        outputs=[_out("mesh", "MESH")],
        order=19,
    )
    glb = _node(
        21,
        "MeshToFile3D",
        pos=(4080, 440),
        size=(240, 60),
        inputs=[_in("mesh", "MESH")],
        outputs=[_out("model_3d", "FILE_3D_GLB")],
        title="To GLB bytes",
        order=20,
    )
    save = _node(
        22,
        "SaveGLB",
        pos=(4360, 440),
        size=(280, 80),
        inputs=[_in("mesh", "FILE_3D_GLB")],
        outputs=[],
        widgets=[SAVE_PREFIX],
        title="Save GLB",
        order=21,
    )

    wires.wire(load, 0, unload, 0, "IMAGE")
    wires.wire(unload, 0, cutout, 0, "IMAGE")
    wires.wire(cutout, 0, cond, 1, "IMAGE")
    wires.wire(clip, 0, cond, 0, "CLIP_VISION")
    wires.wire(unet, 0, ks_struct, 0, "MODEL")
    wires.wire(cond, 0, ks_struct, 1, "CONDITIONING")
    wires.wire(cond, 1, ks_struct, 2, "CONDITIONING")
    wires.wire(empty, 0, ks_struct, 3, "LATENT")
    wires.wire(ks_struct, 0, decode_struct, 0, "LATENT")
    wires.wire(vae_shape, 0, decode_struct, 1, "VAE")
    wires.wire(cond, 0, shape_stage, 0, "CONDITIONING")
    wires.wire(cond, 1, shape_stage, 1, "CONDITIONING")
    wires.wire(decode_struct, 0, shape_stage, 2, "VOXEL")
    wires.wire(unet, 0, ks_shape, 0, "MODEL")
    wires.wire(shape_stage, 0, ks_shape, 1, "CONDITIONING")
    wires.wire(shape_stage, 1, ks_shape, 2, "CONDITIONING")
    wires.wire(shape_stage, 2, ks_shape, 3, "LATENT")
    wires.wire(shape_stage, 0, upsample, 0, "CONDITIONING")
    wires.wire(shape_stage, 1, upsample, 1, "CONDITIONING")
    wires.wire(ks_shape, 0, upsample, 2, "LATENT")
    wires.wire(vae_shape, 0, upsample, 3, "VAE")
    wires.wire(unet, 0, ks_up, 0, "MODEL")
    wires.wire(upsample, 0, ks_up, 1, "CONDITIONING")
    wires.wire(upsample, 1, ks_up, 2, "CONDITIONING")
    wires.wire(upsample, 2, ks_up, 3, "LATENT")
    wires.wire(ks_up, 0, decode_shape, 0, "LATENT")
    wires.wire(vae_shape, 0, decode_shape, 1, "VAE")
    wires.wire(upsample, 0, tex_stage, 0, "CONDITIONING")
    wires.wire(upsample, 1, tex_stage, 1, "CONDITIONING")
    wires.wire(ks_up, 0, tex_stage, 2, "LATENT")
    wires.wire(unet, 0, ks_tex, 0, "MODEL")
    wires.wire(tex_stage, 0, ks_tex, 1, "CONDITIONING")
    wires.wire(tex_stage, 1, ks_tex, 2, "CONDITIONING")
    wires.wire(tex_stage, 2, ks_tex, 3, "LATENT")
    wires.wire(ks_tex, 0, decode_tex, 0, "LATENT")
    wires.wire(vae_tex, 0, decode_tex, 1, "VAE")
    wires.wire(decode_shape, 1, decode_tex, 2, "SHAPE_SUBDIVIDES")
    wires.wire(decode_shape, 0, paint, 0, "MESH")
    wires.wire(decode_tex, 0, paint, 1, "VOXEL")
    wires.wire(paint, 0, glb, 0, "MESH")
    wires.wire(glb, 0, save, 0, "FILE_3D_GLB")

    nodes = [
        note,
        load,
        unload,
        cutout,
        clip,
        unet,
        vae_shape,
        vae_tex,
        cond,
        empty,
        ks_struct,
        decode_struct,
        shape_stage,
        ks_shape,
        upsample,
        ks_up,
        decode_shape,
        tex_stage,
        ks_tex,
        decode_tex,
        paint,
        glb,
        save,
    ]
    graph: dict[str, Any] = {
        "id": "trellis2",
        "revision": 5,
        "last_node_id": 23,
        "last_link_id": wires.last_link_id,
        "nodes": nodes,
        "links": wires.links,
        "groups": [],
        "config": {},
        "extra": {
            "lab_note": NOTE,
            "lab_profile": "3d/trellis2",
            "lab_description": "Klein still to native TRELLIS.2 INT8 mesh. Upsample 1024. TRELLIS-only.",
            "lab_trellis": {
                "unet": "trellis_2_int8_convrot.safetensors",
                "resolution": 1024,
                "native_only": True,
                "save_prefix": SAVE_PREFIX,
            },
        },
        "version": 0.4,
    }
    # Fail-closed on the occupancy XOR like every other mesh printer in the
    # lane: the gate is a pass-through IMAGE that raises before the Queue.
    from _build_dcc_workflows import _insert_occupancy_gate

    _insert_occupancy_gate(graph, source=load, required_mode="trellis", pos=(448, 990))
    ensure_occupancy_note(graph, "trellis")
    stamp_app_mode(
        graph,
        inputs=[
            (
                "Klein still",
                "image",
                {
                    "label": "Klein still",
                    "description": (
                        "Still already in input/ (the container "
                        "inputs folder). The one plate this asset "
                        "is printed from - pick the cleanest view "
                        "you have. One subject per Queue: the cut "
                        "keeps one focal thing."
                    ),
                },
            ),
            (
                "BiRefNet cutout",
                "backdrop",
                {
                    "label": "Backdrop",
                    "description": (
                        "What the cut character sits on. White is "
                        "the pick for a mesh printer: a flat "
                        "colour the structure stage reads as "
                        "nothing. transparent is the one value "
                        "that writes real alpha and this graph "
                        "has no node to consume it."
                    ),
                },
            ),
            (
                "BiRefNet cutout",
                "dilate",
                {
                    "label": "Dilate",
                    "description": (
                        "Pixels grown past the matte edge so hair "
                        "and fur survive the cut. Clamped 0-32; "
                        "this graph ships 6."
                    ),
                },
            ),
            (
                "BiRefNet cutout",
                "feather",
                {
                    "label": "Feather",
                    "description": (
                        "Soft-edge width in pixels so the rim is "
                        "not a hard cut. Clamped 0-32; this graph "
                        "ships 4."
                    ),
                },
            ),
        ],
        outputs=["Save GLB"],
        lane="3d",
        occupancy="trellis",
        handoff=("3d/prop-variants",),
        default_view="app",
        enhance_off_identity=True,
    )
    return apply_lab_completeness_flags(graph)


def main() -> None:
    dest = lab_dest("3d/trellis2", lane="3d")
    graph = build_trellis()
    finalize_layout(graph)
    write_lab_graph(dest, graph)
    print(dest)


if __name__ == "__main__":
    main()
