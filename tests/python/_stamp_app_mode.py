"""Reusable ComfyUI App Mode stamp for lab graphs.

Not imported by pytest collection (leading underscore). Tests import
``stamp_app_mode``. Builders call it after writing extra.lab_profile /
lab_note / lab_description.

Official persist: extra.linearData = {inputs, outputs}
  LinearInput = [nodeId, widgetName, config?]
  nodeId = integer node.id (Comfy SerializedNodeId). Frontend 1.49.6+
  upgrades this to a live WidgetId (graphId:nodeId:name) at load.
  Do not persist "nodeId:widgetName" - the frontend treats a colon as a
  subgraph locator and drops the input.
Lab contract: extra.lab_app_mode
Do not require extra.linearMode (upstream does not write it; lab sugar only).
"""

from __future__ import annotations

import json
import re
from collections import Counter
from typing import Any, Mapping, Sequence

from _enhance_schema import enhance_mode
from _lab_paths import LANE_REGISTRY
from _wire_optional_ref import REF_TOGGLE, REF_TOGGLE_DESCRIPTION, REF_TOGGLE_LABEL

FRONTEND_MIN = "1.41.13"
# The stamped lane must be a real browse lane, so it comes from the one lane
# registry rather than a second list that can drift from the folders.
LANES = tuple(spec.id for spec in LANE_REGISTRY)
OCCUPANCIES = ("llm", "klein", "wan", "ltx", "trellis", "audio", "film", "none")
DEFAULT_VIEWS = ("app", "graph")
BANNED = (
    "MiniMax",
    "MiniMaxH3",
    "minimax_h3",
    "klein-9b",
    "FLUX.2-dev",
    "Seedance",
    "Kling",
    "z_image_turbo",
)

NodeRef = int | str
InputSpec = tuple[NodeRef, str] | tuple[NodeRef, str, Mapping[str, Any] | None]


def _banned_hit(blob: str) -> str | None:
    for needle in BANNED:
        if needle in blob:
            return needle
    return None


def _assert_clean(payload: Any, *, where: str) -> None:
    hit = _banned_hit(json.dumps(payload, default=str))
    if hit is not None:
        raise ValueError(f"banned string {hit!r} in {where}")


def _find_nodes(graph: dict, ref: NodeRef) -> list[dict]:
    nodes = list(graph.get("nodes") or [])
    if isinstance(ref, int) or (isinstance(ref, str) and ref.isdigit()):
        nid = int(ref)
        return [n for n in nodes if int(n["id"]) == nid]
    titled = [n for n in nodes if n.get("title") == ref]
    if titled:
        return titled
    return [n for n in nodes if n.get("type") == ref]


def _resolve_node(graph: dict, ref: NodeRef, *, kind: str) -> dict:
    hits = _find_nodes(graph, ref)
    if not hits:
        raise ValueError(f"missing {kind} node {ref!r}")
    if len(hits) > 1:
        raise ValueError(f"ambiguous {kind} node {ref!r} ({len(hits)} matches)")
    return hits[0]


def linear_input_node_id(entry: Sequence[Any]) -> int:
    """Return the persisted node id from a linearData input tuple.

    ComfyUI frontend 1.49.6+ accepts SerializedNodeId (int, or a digit
    string with no colon) and upgrades it to a live WidgetId at load.
    Two-part ``nodeId:widgetName`` strings are dropped by the frontend.

    Args:
        entry: ``[nodeId, widgetName, config?]``.

    Returns:
        Integer node id.

    Raises:
        ValueError: missing entry, or a colon-joined / non-numeric id.
    """
    if not isinstance(entry, (list, tuple)) or not entry:
        raise ValueError(f"invalid linear input {entry!r}")
    stored = entry[0]
    if isinstance(stored, bool) or stored is None:
        raise ValueError(f"invalid linear input id {stored!r}")
    if isinstance(stored, int):
        return stored
    if isinstance(stored, str) and ":" not in stored and stored.lstrip("-").isdigit():
        return int(stored)
    raise ValueError(f"legacy or invalid linear input id {stored!r}")


def _parse_input(spec: InputSpec) -> tuple[NodeRef, str, Mapping[str, Any] | None]:
    if not isinstance(spec, (tuple, list)) or len(spec) < 2:
        raise ValueError(f"invalid input spec {spec!r}")
    node_ref, widget_name = spec[0], spec[1]
    if not isinstance(widget_name, str) or not widget_name:
        raise ValueError(f"missing widget name for node {node_ref!r}")
    config = spec[2] if len(spec) > 2 else None
    return node_ref, widget_name, config


def stamp_app_mode(
    graph: dict,
    *,
    inputs: Sequence[InputSpec],
    outputs: Sequence[NodeRef],
    lane: str,
    occupancy: str,
    handoff: Sequence[str] = (),
    default_view: str = "app",
    enhance_off_identity: bool = False,
) -> dict:
    """Write extra.lab_app_mode and extra.linearData. Preserve other extra keys.

    Args:
        graph: Serialized Comfy graph (mutated in place).
        inputs: (node title|id|unique type, widgetName[, config]).
            Persisted as [int(node.id), widgetName, config?].
        outputs: Node title|id|unique type for SaveImage / VHS_VideoCombine.
        lane: A registered browse lane id (see ``LANES``).
        occupancy: llm | klein | wan | ltx | audio | film | none.
        handoff: Downstream app ids (workflow stems).
        default_view: app | graph.
        enhance_off_identity: True when the identity/bible enhance toggle is off.

    Returns:
        The same graph dict.

    Raises:
        ValueError: missing/ambiguous node, bad lane/occupancy, or banned string.
    """
    if lane not in LANES:
        raise ValueError(f"invalid lane {lane!r}")
    if occupancy not in OCCUPANCIES:
        raise ValueError(f"invalid occupancy {occupancy!r}")
    if default_view not in DEFAULT_VIEWS:
        raise ValueError(f"invalid default_view {default_view!r}")

    _assert_clean(
        {
            "lane": lane,
            "occupancy": occupancy,
            "default_view": default_view,
            "handoff": list(handoff),
            "inputs": list(inputs),
            "outputs": list(outputs),
        },
        where="stamp labels",
    )

    linear_inputs: list[list] = []
    for spec in inputs:
        node_ref, widget_name, config = _parse_input(spec)
        node = _resolve_node(graph, node_ref, kind="input")
        entry: list = [int(node["id"]), widget_name]
        if config:
            entry.append(dict(config))
        linear_inputs.append(entry)

    linear_outputs: list[int] = []
    for ref in outputs:
        node = _resolve_node(graph, ref, kind="output")
        linear_outputs.append(int(node["id"]))

    extra = graph.setdefault("extra", {})
    extra["lab_app_mode"] = {
        "enabled": True,
        "default_view": default_view,
        "frontend_min": FRONTEND_MIN,
        "lane": lane,
        "occupancy": occupancy,
        "enhance_off_identity": bool(enhance_off_identity),
        "handoff": [str(item) for item in handoff],
    }
    ensure_handoff_note(graph, [str(item) for item in handoff])
    extra["linearData"] = {
        "inputs": linear_inputs,
        "outputs": linear_outputs,
    }
    if default_view == "app":
        extra["linearMode"] = True
    else:
        extra.pop("linearMode", None)

    _assert_clean(extra["lab_app_mode"], where="lab_app_mode")
    _assert_clean(extra["linearData"], where="linearData")
    return graph


OCCUPANCY_STOP = {
    "none": "nothing GPU",
    "llm": "nothing GPU",
    "klein": "Wan, LTX, podcast, music",
    "wan": "LTX, podcast, music",
    "ltx": "Wan, podcast, music, other LTX",
    "trellis": "Blender desk, LTX, Wan, Klein denoise",
    "film": "everything else on that Spark",
    "audio": "Klein / Wan / LTX session",
}

OUTPUT_TYPES = (
    "SaveImage",
    "VHS_VideoCombine",
    "SaveAudio",
    "SaveAudioMP3",
    "EZDubRender",
    "EZAlbumPack",
    "EZAudioMetadata",
    # MeshToFile3D is deliberately absent: it converts a mesh to GLB bytes in
    # memory and writes nothing, so App Mode would render an empty card for it.
    # SaveGLB below is the node that lands the file.
    "SaveGLB",
    "EZClipConcat",
    # The act MP4 is the film App's deliverable: an outputs list that names the
    # 36 per-shot stills and not the cut leaves the operator hunting for the
    # file they queued for. EZClipConcat has been listed this way all along.
    "EZFilmConcat",
)

ENHANCE_TYPES = (
    "EZKleinPromptEnhance",
    "EZWanPromptEnhance",
    "EZLTXPromptEnhance",
    "EZZimagePromptEnhance",
    "EZLongCatPromptEnhance",
    "EZDreamXPromptEnhance",
    "EZAceStepPromptEnhance",
    "EZRapLyrics",
    "EZPodcastScript",
    "EZPodcastLearn",
    "EZSamplePrompt",
    "EZCreativeResearch",
    "EZAppForge",
)

LOADER_NODE_TYPES = ("UNETLoader", "CLIPLoader", "VAELoader")
"""Loader node types a Detail rung writes widgets onto.

No App panel row is built for any of them: a loader combo lists every file in
the models dir, so surfacing one would let an App point a family's graph at
another family's weight. ``test_no_app_panel_carries_a_loader_row`` in
``tests/python/test_app_mode_stamp.py`` is the guard that keeps them off.
"""


def _graph_hides_sample(graph: Mapping[str, Any]) -> bool:
    extra = graph.get("extra") or {}
    rel = str(extra.get("lab_rel") or "")
    from ez_prompt_enhance.samples import album_hides_sample

    return album_hides_sample(rel)


# App Mode widget order: required still first when the graph needs a
# LoadImage, then Detail, then the thing the user types, then look / Run knobs.
# EZDubIngest: ``upload`` is an App button label only. Serialized node
# widgets_values stay source, have_rights, job_slug, source_url (4-wide).
WIDGET_ORDER = (
    "image",
    "quality",
    "source",
    "upload",
    "source_url",
    "have_rights",
    "job_slug",
    "slug",
    "shot_id",
    "plate",
    "layer",
    "required_mode",
    "sample",
    "sources",
    "prompt",
    "other_characters",
    "background_characters",
    "family",
    "format",
    "size_mode",
    "duration_s",
    "upscale",
    "enable",
    "category",
    "duration",
    "fetch_links",
    "template",
    "as_app",
    "overwrite",
    "subject",
    "brief",
    "recipe",
    "flavor",
    "framing_shot_size",
    "camera_angles",
    "camera_movement",
    "lenses_optics",
    "composition",
    "lighting",
    "color_film_look",
    "time_motion",
    "in_camera_optical",
    "editing_transitions",
    "atmosphere_weather",
    "genre_looks",
    "viral_looks",
    "genre_style",
    "tempo_groove",
    "drums_rhythm",
    "bass_low_end",
    "harmony_mode",
    "instruments_texture",
    "vocal_identity",
    "arrangement_form",
    "mix_production",
    "space_ambience",
    "sound_design_fx",
    "mood_energy",
    "use_case",
    "web_search",
    "subagents",
    "history",
    "tags",
    "lyrics",
    "value",
    "style",
    "enhance",
    "look",
    "mode",
    "duration_hint",
    "audio_notes",
    "seconds",
    "artist",
    "album",
    "title",
    "track",
    "tracktotal",
    "year",
    "art_mode",
    "target_language",
    "source_language",
    "max_speakers",
    "stage",
    "engine",
    "keep_bed",
    "spoken_disclosure",
    "speaker_a_voice",
    "speaker_b_voice",
    "announcer_voice",
    "include_announcer",
    "speed",
    "cfg_weight",
    "exaggeration",
    "audio",
    "seed",
    "noise_seed",
    "width",
    "height",
    "batch_size",
    "steps",
    "cfg",
    "sampler_name",
    "scheduler",
    "denoise",
    "filename",
)
HIDDEN_APP_WIDGETS = frozenset({"shot", "inventory", "lock", "catalog"})
STYLE_IGNORED_MODES = frozenset(
    {"i2v", "flf", "vace", "text_swap", "background_swap"}
)
NODE_MODE_ALWAYS = 0
NODE_MODE_BYPASS = 4
WIDGET_HEIGHTS = {
    "prompt": 140,
    "sources": 140,
    "subject": 140,
    "brief": 140,
    "lyrics": 140,
    "tags": 80,
    "audio_notes": 80,
    "value": 72,
    "history": 80,
    "run_summary": 160,
}
GENERIC_LABELS = {
    "quality": "Detail",
    "sample": "Sample prompt",
    "prompt": "Prompt",
    "other_characters": "Other characters",
    "background_characters": "Background characters",
    "family": "Model family",
    "size_mode": "Output size",
    "upscale": "Upscale",
    "enable": "Describe image",
    "template": "Template",
    "as_app": "As app",
    "overwrite": "Overwrite",
    "subject": "Subject",
    "brief": "Brief",
    "recipe": "Recipe",
    "framing_shot_size": "Shot size",
    "camera_angles": "Angle",
    "camera_movement": "Camera move",
    "lenses_optics": "Lens",
    "composition": "Composition",
    "lighting": "Lighting",
    "color_film_look": "Color",
    "time_motion": "Time",
    "in_camera_optical": "Optical FX",
    "editing_transitions": "Edit",
    "atmosphere_weather": "Weather",
    "genre_looks": "Genre",
    "viral_looks": "Viral look",
    "genre_style": "Genre",
    "tempo_groove": "Tempo",
    "drums_rhythm": "Drums",
    "bass_low_end": "Bass",
    "harmony_mode": "Harmony",
    "instruments_texture": "Instruments",
    "vocal_identity": "Vocal",
    "arrangement_form": "Form",
    "mix_production": "Mix",
    "space_ambience": "Space",
    "sound_design_fx": "Sound design",
    "mood_energy": "Mood",
    "use_case": "Use",
    "web_search": "Web search",
    "subagents": "Subagents",
    "history": "History",
    "style": "Style",
    "enhance": "Rewrite prompt",
    "look": "Look recipe",
    "seed": "Seed",
    "noise_seed": "Seed",
    "image": "Start image",
    "audio": "Audio file",
    "artist": "Artist",
    "album": "Album",
    "title": "Title",
    "track": "Track",
    "tracktotal": "Tracks",
    "year": "Year",
    "art_mode": "Album art",
    "tags": "Tags",
    "lyrics": "Lyrics",
    "audio_notes": "Audio notes",
    "width": "Width",
    "height": "Height",
    "batch_size": "Batch",
    "steps": "Steps",
    "cfg": "CFG",
    "sampler_name": "Sampler",
    # One word for every family: UNETLoader carries Klein, Wan 5B, LTX-2.5 and
    # TRELLIS weights depending on the graph, so an "Image model" label would be
    # a lie on the video and 3D Apps.
    "unet_name": "Model weights",
    "mode": "Mode",
    "duration_hint": "Duration / framing",
    "value": "Shot card",
    REF_TOGGLE: REF_TOGGLE_LABEL,
    "seconds": "Duration (seconds)",
    "speaker_a_voice": "Speaker A",
    "speaker_b_voice": "Speaker B",
    "announcer_voice": "Announcer",
    "include_announcer": "Include announcer",
    "speed": "Speaking speed",
    "cfg_weight": "Clone CFG",
    "exaggeration": "Exaggeration",
    "source": "Source file",
    "upload": "Upload media",
    "source_url": "Source URL",
    "have_rights": "I have rights",
    "job_slug": "Job slug",
    "slug": "Guide slug",
    "shot_id": "Shot id",
    "plate": "Plate",
    "layer": "Layer",
    "required_mode": "Occupancy",
    "target_language": "Target language",
    "source_language": "Source language",
    "max_speakers": "Max speakers",
    "stage": "Stage",
    "engine": "Clone engine",
    "keep_bed": "Keep original bed",
    "spoken_disclosure": "Spoken disclosure",
}
DEFAULT_WIDGET_DESCRIPTIONS = {
    "quality": (
        "draft is a quick look. standard is what this App ships tuned for. "
        "final is the best this App's own stack can do. A rung never changes "
        "size and never leaves this App's model stack. The caption names the "
        "steps, CFG, weights, and license Queue actually sends."
    ),
    "sample": "Pick a lab recipe, or Custom to type your own.",
    "prompt": "What to generate. Rewrite prompt expands this for the model.",
    "template": "auto picks a shipped lab graph. Pin a lab_rel to skip the picker.",
    "as_app": "On: write *.app.json for the Apps sidebar. Off: graph-only *.json.",
    "overwrite": "On: replace an existing _user file with this slug.",
    "subject": "Who or what is in the shot. Cinema Rack splices technique clauses after this.",
    "brief": "Optional lyrics seed. Ignored on instrumental and podcast-bed flavors.",
    "recipe": "Named splice that fills empty axes only. Explicit dropdowns win.",
    "flavor": "klein / wan_t2v / ltx_t2v (and edit, identity, i2v). Wan emits one camera verb.",
    "framing_shot_size": "How much of the subject fills the frame.",
    "camera_angles": "Camera height and subject-relative angle.",
    "camera_movement": "The single camera verb. Wan uses this token only.",
    "lenses_optics": "Focal length, depth of field, and optic character.",
    "composition": "Where masses sit in the frame.",
    "lighting": "Key quality, direction, and motivation.",
    "color_film_look": "Grade, grain, and photochemical grammar. No stock names.",
    "time_motion": "Shutter, speed, and temporal grammar.",
    "in_camera_optical": "Flare, zoom, and in-camera tricks.",
    "editing_transitions": "Named cuts. Omitted on Klein stills.",
    "atmosphere_weather": "Air, precip, and ground. LTX interleaves foley.",
    "genre_looks": "Genre lighting and texture grammar, not a titled film.",
    "viral_looks": "Short-form hook grammar. I2V drops look axes.",
    "web_search": "On: Wikipedia + DuckDuckGo snippets. Off: on-box GGUF only.",
    "subagents": "Planner search count (1-3). Sequential CPU workers.",
    "history": "Optional prior turns. One Queue per message - not a streaming chat.",
    "style": "Optional look. Hidden on I2V - the start image owns look.",
    "enhance": (
        "On: on-box Qwen3-4B rewrites for this model. Off: use your text as-is."
    ),
    "upscale": (
        "none passes the still through. 2x and 4x are lanczos. "
        "4K fits the still in a 3840x2160 box (portrait 2160x3840)."
    ),
    "enable": (
        "On: caption the source still so Rewrite prompt can name inventory. "
        "Off (default) skips the describe GGUF. Needs "
        "bazelisk run //:manage -- download-llm --tier describe."
    ),
    "other_characters": (
        "On: treat companions and group members as part of the background "
        "(they get swapped or restyled). Off: keep them locked with the hero."
    ),
    "background_characters": (
        "On: treat extras, crowd, and distant figures as part of the background. "
        "Off: keep them as they appear."
    ),
    "look": (
        "Optional Cinema Rack starter spliced into Rewrite prompt context. "
        "none leaves look to Style + Prompt."
    ),
    "seed": "Fix to iterate; randomize to explore.",
    "noise_seed": "Fix to iterate; randomize to explore.",
    "image": "Start frame or reference still. Only shown when the LoadImage is wired.",
    "audio": (
        "Wav/mp3 already in COMFY_OUTPUT_DIR/input (container /inputs). "
        "~5 s. Original waveform is muxed into the MP4."
    ),
    "artist": "Album artist written into FLAC/MP3 tags.",
    "album": "Album title written into FLAC/MP3 tags.",
    "title": "Track title written into FLAC/MP3 tags.",
    "track": "Track number on the album.",
    "tracktotal": "Number of tracks on the album.",
    "year": "Album year.",
    "art_mode": (
        "skip (default). upload: graph view, Ctrl+B Cover image, then wire. "
        "generate: Queue cover.json first."
    ),
    "tags": "Genre-first ACE-Step tags.",
    "lyrics": "Lyrics, or [inst] for instrumental.",
    "audio_notes": "World SFX to interleave. No score unless you asked for music.",
    "width": "Latent width in pixels.",
    "height": "Latent height in pixels.",
    "batch_size": "How many stills in one Run.",
    "steps": "Sampler steps. Distilled Klein stays at 4 unless you swapped to base.",
    "cfg": "Guidance. Distilled Klein stays at 1.0 unless you swapped to base.",
    "sampler_name": (
        "Sampling algorithm the Run walks with. The Detail ladder moves steps "
        "and CFG only, so this stays what the graph was tuned on."
    ),
    "scheduler": (
        "Noise schedule under the sampler. The Detail ladder does not change it."
    ),
    "denoise": (
        "How far the Run moves from the latent it is given. 1.0 redraws it from "
        "noise; lower keeps more of the image that feeds it."
    ),
    "unet_name": (
        "The weights this Run samples with. The Detail ladder swaps these: the "
        "rung you pick names the file Queue sends."
    ),
    "mode": "Rewrite family for this encoder.",
    "duration_hint": "Aspect or duration the rewriter should target.",
    "value": "Shot card. Paste into workflows/shorts/<slug>.shots.yaml.",
    REF_TOGGLE: REF_TOGGLE_DESCRIPTION,
    "seconds": "Length in seconds. Rap draft is a cold open. Full track uses a pre-chorus form. Album takes are 64-210 s.",
    "speaker_a_voice": "Kokoro built-in for Speaker A. Voice-clone refs stay graph-only.",
    "speaker_b_voice": "Kokoro built-in for Speaker B.",
    "announcer_voice": "Kokoro built-in for Announcer: lines.",
    "include_announcer": "On: speak Announcer: lines. Off: skip them.",
    "speed": "TTS speed. 1.0 is the Kokoro default.",
    "cfg_weight": (
        "-1 auto: 0.3 for EN->ES (CFG 0 often moans). 0.5 same-language clone."
    ),
    "exaggeration": "0.5 is neutral. Higher is more intense and faster.",
    "source": (
        "Audio or video already in COMFY_OUTPUT_DIR/input (container /inputs). "
        "Default (none)."
    ),
    "upload": "Upload wav/mp3/mp4/mkv into input/. Requires I have rights on Queue.",
    "source_url": (
        "Optional http(s) URL you have rights to fetch. Overrides Source file when set."
    ),
    "have_rights": "Required. Off refuses Queue. No celebrity refs.",
    "job_slug": "Job folder under COMFY_OUTPUT_DIR/dubs/<slug>.",
    "target_language": "Language to speak. Spanish is the soccer-podcast default.",
    "source_language": "auto detects from ASR. Pin when the show is mixed-language.",
    "max_speakers": "0 = auto (cap 8). Hint when you know the cast size.",
    "stage": "Default all. all = analyze+render. analyze writes JSON only. render clones the widget.",
    "engine": "chatterbox-ml (MIT, 23 langs, PerTh on) or qwen3tts (Apache).",
    "keep_bed": "On: keep original ambience in gaps. Off: speech-only mix.",
    "spoken_disclosure": (
        "Default off. On: localized bumper on ez_dub_mix only, not the YT wav. "
        "Off: mix starts on speech (no reserved hush). Sidecar is always written."
    ),
}


def _enhance_mode(node: Mapping[str, Any]) -> str:
    """Return the enhance node's mode widget (t2i / i2v / vocal / ...)."""
    return enhance_mode(node)


def _node_always(node: Mapping[str, Any]) -> bool:
    return int(node.get("mode") or 0) == NODE_MODE_ALWAYS


def _image_output_linked(node: Mapping[str, Any]) -> bool:
    for out in node.get("outputs") or []:
        if str(out.get("name") or "").upper() == "IMAGE" and out.get("links"):
            return True
    return False


def _audio_output_linked(node: Mapping[str, Any]) -> bool:
    for out in node.get("outputs") or []:
        name = str(out.get("name") or "").upper()
        if name in {"AUDIO", "AUDIO_OUTPUT"} and out.get("links"):
            return True
        if str(out.get("type") or "").upper() == "AUDIO" and out.get("links"):
            return True
    return False


def _input_linked(node: Mapping[str, Any], name: str) -> bool:
    for inp in node.get("inputs") or []:
        if not isinstance(inp, dict):
            continue
        if inp.get("name") == name and inp.get("link") is not None:
            return True
        widget = inp.get("widget") or {}
        if widget.get("name") == name and inp.get("link") is not None:
            return True
    return False


def _primitive_widget_name(node: Mapping[str, Any]) -> str | None:
    for out in node.get("outputs") or []:
        widget = out.get("widget") or {}
        name = widget.get("name")
        if name:
            return str(name)
    return None


OPTIONAL_PICKER_LABEL = "Example / reference (optional)"
"""App row label for an ``EZOptionalImage`` file box in its reference role."""

OPTIONAL_PICKER_DESCRIPTION = (
    "Upload a still or pick one already on the drive (input/ or Outputs). "
    "Empty is valid - Queue without a file. When set, Klein uses it as a "
    "native reference."
)
"""App row help for that box when a Klein node reads the still."""

CAPTION_PICKER_TITLE = "Reference still (optional)"
"""Canvas title marking an optional picker as the caption source's still.

:mod:`_wire_describe_ref` sets it on the picker whose only consumer is an
``EZImageDescribe``. The stamp reads it back, so re-stamping a graph keeps the
copy that names the captioner instead of quietly reverting to the Klein text.
"""

CAPTION_PICKER_LABEL = CAPTION_PICKER_TITLE
"""App row label for that box when it feeds the captioner."""

CAPTION_PICKER_DESCRIPTION = (
    "Upload a still or pick one already on the drive. Describe image captions "
    "it so Rewrite prompt can name inventory. Empty is valid - the caption "
    "stays off."
)
"""App row help for that box when it feeds the captioner."""


def picker_panel_copy(node: Mapping[str, Any] | None) -> tuple[str, str]:
    """Return the ``(label, description)`` an optional picker's file box shows.

    One picker can serve both jobs, and the canvas title is what says which: the
    stamp and the wiring passes read the same two pairs from here, so a row
    cannot drift from what a re-stamp would write.

    Args:
        node: The picker node row, or None for a generic widget.

    Returns:
        The App panel label and help text for its ``filename`` widget.
    """
    if str((node or {}).get("title") or "").strip() == CAPTION_PICKER_TITLE:
        return CAPTION_PICKER_LABEL, CAPTION_PICKER_DESCRIPTION
    return OPTIONAL_PICKER_LABEL, OPTIONAL_PICKER_DESCRIPTION


FORMAT_PREFIX_OUTPUT = "prefix"
"""The ``EZImageFormat`` socket that would carry a platform's save prefix."""


def format_sets_prefix(node: Mapping[str, Any] | None) -> bool:
    """Whether a canvas node's prefix output actually drives a save.

    ``EZImageFormat`` offers width, height, batch, a framing hint, a save
    prefix, and a context string. Wiring the prefix socket into a save node's
    ``filename_prefix`` is what makes a platform pick move the output folder;
    most Apps keep the authored prefix and leave that socket dangling, so their
    row copy has to stop promising the move.

    Args:
        node: The canvas format node row, or None when the graph has none.

    Returns:
        True when the prefix socket carries at least one link.
    """
    for output in (node or {}).get("outputs") or []:
        if not isinstance(output, Mapping):
            continue
        if str(output.get("name") or "") == FORMAT_PREFIX_OUTPUT:
            return bool(output.get("links"))
    return False


VIDEO_FAMILY_SLOT = 0
"""``EZVideoFormat`` slot that names the motion family the clip runs on."""

WAN_FAMILY_MARK = "wan"
"""Marker a family value must contain to be the Wan 5B family."""


def video_format_runs_wan(node: Mapping[str, Any] | None) -> bool:
    """Whether a video canvas node is authored on the Wan 5B family.

    ``EZVideoFormat`` carries a **Duration** combo that only the LTX-2.5 family
    reads; the node documents that Wan ignores it at Queue. An App pinned to Wan
    still shows the row, so its help has to say the row changes nothing here.

    Args:
        node: The ``EZVideoFormat`` row, or None when the graph has none.

    Returns:
        True when the family widget names Wan.
    """
    values = (node or {}).get("widgets_values") or []
    if len(values) <= VIDEO_FAMILY_SLOT:
        return False
    return WAN_FAMILY_MARK in str(values[VIDEO_FAMILY_SLOT] or "").lower()


#: A title someone typed as an identifier: lower-case words joined by
#: underscores, which is what a builder's title argument looks like before
#: anyone turned it into words a person would read.
IDENTIFIER_TITLE_RX = re.compile(r"^[A-Za-z0-9]+(?:_{1,}[A-Za-z0-9]+)+$")


def reads_as_identifier(text: str) -> bool:
    """Whether text names a graph in code rather than asking a person something.

    Args:
        text: A node title, already stripped.

    Returns:
        True for words run together with underscores and no space between
        them, in any case. Such a string must never become the prefix of an App
        Mode label: the panel would print the graph's internal slug where it
        should be asking the operator something.
    """
    return bool(IDENTIFIER_TITLE_RX.match(text))


def display_label(
    node: Mapping[str, Any] | None,
    name: str,
    *,
    collide: bool = False,
    passes: int = 1,
) -> str:
    """Human App Mode title. Unique when ``collide`` or the node already names it.

    Args:
        node: The node the row belongs to, or None when only the widget name
            is known.
        name: The widget name the graph keeps for ComfyUI's sake.
        collide: Whether another exposed node carries the same widget name, so
            the row has to say which node it belongs to.
        passes: How many ACE-Step enhancers the graph runs. One means a single
            pass, whose rows carry no pass number.

    Returns:
        The label to print on the App Mode panel.
    """
    generic = GENERIC_LABELS.get(name, name.replace("_", " ").capitalize())
    if node is None:
        return generic
    ntype = str(node.get("type") or "")
    title = str(node.get("title") or "").strip()
    if reads_as_identifier(title):
        # An identifier names the graph, not the knob: read it as no title at
        # all so the row falls back to the table's own wording.
        title = ""
    title_l = title.lower()
    if ntype == "EZNegativePromptEnhance" and name == "enhance":
        if not collide:
            return "Rewrite negative"
        values = node.get("widgets_values") or []
        neg_family = str(values[2] if len(values) > 2 else "")
        labels = {
            "klein": "Rewrite Klein negative",
            "wan": "Rewrite Wan negative",
            "ltx": "Rewrite LTX negative",
            "zimage": "Rewrite Z-Image negative",
            "longcat": "Rewrite LongCat negative",
            "dreamx": "Rewrite DreamX negative",
            "s2v": "Rewrite S2V negative",
        }
        return labels.get(neg_family, "Rewrite negative")
    if ntype == "EZKleinPromptEnhance" and name == "prompt":
        mode = _enhance_mode(node)
        if mode == "text_swap":
            return "New lettering"
        if mode == "background_swap":
            return "New background"
        if mode == "background_edit":
            return "Background edit"
    if ntype == "EZBackgroundCast":
        return {
            "other_characters": "Other characters",
            "background_characters": "Background characters",
        }.get(name, generic)
    if ntype == "EZImageFormat":
        return {
            "format": "Format / platform",
            "size_mode": "Output size",
            "look": "Look recipe",
            "width": "Width",
            "height": "Height",
            "batch_size": "Batch",
        }.get(name, generic)
    if name == "flavor":
        # One name, three meanings: which model a prompt is written for, which
        # kind of track a rack is laying, which shape a script takes. The
        # chrome labels these on the canvas by class, and a stamped row wins
        # over that table, so the stamp has to carry the class word too.
        return {
            "EZCinemaRack": "Prompt model",
            "EZAudioRack": "Track type",
            "EZPodcastScript": "Script format",
        }.get(ntype, generic)
    if ntype == "EZImageUpscale" and name == "upscale":
        return "Upscale"
    if ntype == "EZImageDescribe" and name == "enable":
        return "Describe image"
    if ntype == "EZImageMode":
        return {
            "category": "Mode category",
            "mode": "Creator mode",
            "iterate": "Iterate",
            "run_summary": "This run",
        }.get(name, generic)
    if ntype == "EZOptionalImage" and name == "filename":
        return picker_panel_copy(node)[0]
    if ntype == "EZVideoFormat":
        return {
            "format": "Format / platform",
            "size_mode": "Output size",
            "duration_s": "Duration",
            "width": "Width",
            "height": "Height",
        }.get(name, generic)
    if ntype == "LoadImage" and name == "image":
        return title or generic
    if ntype == "LoadAudio" and name == "audio":
        return title or generic
    if ntype == "PrimitiveNode" and name in {"value", "seconds"}:
        if name == "seconds" or "duration" in title_l:
            return "Duration (seconds)"
        return title or generic
    if ntype == "EmptyAceStep1.5LatentAudio" and name == "seconds":
        return title or "Duration (seconds)"
    if ntype == "EZCreativeResearch":
        return {
            "sample": "Sample prompt",
            "prompt": "Message",
            "mode": "Mode",
            "web_search": "Web search",
            "subagents": "Subagents",
            "history": "History",
        }.get(name, generic)
    if ntype == "EZAppForge":
        return {
            "sample": "Sample prompt",
            "prompt": "Brief",
            "template": "Template",
            "slug": "Slug",
            "as_app": "As app",
            "overwrite": "Overwrite",
        }.get(name, generic)
    if ntype == "EZSamplePrompt":
        if name == "prompt":
            return title or generic
        if name == "sample":
            return generic
    if ntype == "EZRapLyrics":
        return {
            "sample": "Lyrics sample",
            "lyrics": "Lyrics",
            "enhance": "Rewrite lyrics",
        }.get(name, generic)
    if ntype == "EZPodcastScript":
        return {
            "sample": "Script sample",
            "prompt": "Script",
            "enhance": "Rewrite script",
        }.get(name, generic)
    if ntype == "EZPodcastLearn":
        return {
            "sample": "Sample prompt",
            "sources": "Sources",
            "format": "Format",
            "duration": "Duration",
            "fetch_links": "Fetch links",
            "enhance": "Rewrite",
        }.get(name, generic)
    if ntype == "EZDubIngest":
        return {
            "source": "Source file",
            "upload": "Upload media",
            "source_url": "Source URL",
            "have_rights": "I have rights",
            "job_slug": "Job slug",
        }.get(name, generic)
    if ntype == "EZDubScript":
        return {
            "prompt": "Translation",
            "enhance": "Rewrite translation",
            "target_language": "Target language",
            "source_language": "Source language",
            "max_speakers": "Max speakers",
            "stage": "Stage",
        }.get(name, generic)
    if ntype == "EZDubRender":
        return {
            "engine": "Clone engine",
            "keep_bed": "Keep original bed",
            "spoken_disclosure": "Spoken disclosure",
            "speed": "Speaking speed",
            "cfg_weight": "Clone CFG",
            "exaggeration": "Exaggeration",
        }.get(name, generic)
    if ntype == "EZKokoroTTS":
        return {
            "speaker_a_voice": "Speaker A",
            "speaker_b_voice": "Speaker B",
            "announcer_voice": "Announcer",
            "include_announcer": "Include announcer",
            "speed": "Speaking speed",
        }.get(name, generic)
    if ntype == "EZAceStepPromptEnhance":
        kind = ""
        if "sting" in title_l:
            kind = "Sting"
        elif "bed" in title_l:
            kind = "Bed"
        elif "vocal" in title_l:
            kind = "Vocal"
        elif "instrumental" in title_l:
            kind = "Instrumental"
        if kind:
            return {
                "sample": f"{kind} sample",
                "tags": f"{kind} tags",
                "lyrics": f"{kind} lyrics",
                "enhance": f"Rewrite {kind.lower()}",
                "mode": f"{kind} mode",
            }.get(name, generic)
        # Multi-pass Drive-through graphs ship one enhancer per ACE pass
        # ("EDM prompt pass 2"); number the labels so the App shows each pass
        # once instead of four identical "Vocal / instrumental" rows.
        pass_match = re.search(r"\bpass (\d+)\b", title_l)
        if pass_match and collide:
            number = pass_match.group(1)
            return {
                "sample": f"Pass {number} sample",
                "tags": f"Pass {number} tags",
                "lyrics": f"Pass {number} lyrics",
                "enhance": f"Rewrite pass {number}",
                "mode": f"Pass {number} vocal / instrumental",
            }.get(name, generic)
        if collide and passes > 1:
            # The un-numbered enhancer is the run's first pass: number its rows
            # the way its numbered siblings are, rather than reaching for the
            # node title and printing an identifier on the panel. A single-pass
            # graph has no Pass 2 to number against, so its rows keep the plain
            # wording the sample and mode returns below give.
            return {
                "sample": "Pass 1 sample",
                "tags": "Pass 1 tags",
                "lyrics": "Pass 1 lyrics",
                "enhance": "Rewrite pass 1",
                "mode": "Pass 1 vocal / instrumental",
            }.get(name, generic)
        if name == "sample":
            return "Sample prompt"
        if name == "mode":
            return "Vocal / instrumental"
    if collide and ntype in ENHANCE_TYPES:
        family = None
        for token in ("Klein", "Wan", "LTX", "Z-Image", "LongCat", "DreamX"):
            if token.lower() in title_l:
                family = token
                break
        if family:
            return {
                "sample": f"{family} sample",
                "prompt": f"{family} prompt",
                "style": f"{family} style",
                "enhance": f"Rewrite {family}",
                "mode": f"{family} mode",
                "duration_hint": f"{family} duration / framing",
                "audio_notes": f"{family} audio notes",
            }.get(name, generic)
        if title:
            return f"{title} - {generic}"
    if collide and name == "sample" and title:
        return f"{title} - Sample prompt"
    if collide and title:
        return f"{title} - {generic}"
    return generic


def widget_description(name: str, node: Mapping[str, Any] | None = None) -> str | None:
    """Help text for one App Mode widget."""
    ntype = (node or {}).get("type")
    if ntype == "EZDubRender" and name == "speed":
        return (
            "Fit ceiling. 1.0 uses the lab 1.25x pitch-preserving lock "
            "(then spill, then fade-trim the end). 1.5 still caps at 1.25."
        )
    if ntype == "EZAudioRack":
        return {
            "brief": (
                "Optional lyrics seed. Ignored on instrumental and podcast-bed "
                "flavors so ACE does not sing free text."
            ),
            "recipe": (
                "Named splice that fills empty axes only. Explicit dropdowns win."
            ),
            "flavor": (
                "ace_vocal / ace_instrumental / podcast_bed. Instrumental omits "
                "vocal identity and forces no-vocals tags."
            ),
            "genre_style": "Genre-first ACE tags. Catalog under generated/audio.",
            "tempo_groove": "Pocket and BPM token. Match the ACE encoder BPM.",
            "drums_rhythm": "Kit, hats, and groove language.",
            "bass_low_end": "Upright, 808, sub, walking.",
            "harmony_mode": "Mode and harmonic color in tags, not ACE keyscale.",
            "instruments_texture": "Specific instruments and timbre.",
            "vocal_identity": "One vocal identity. Omitted on instrumental/podcast.",
            "arrangement_form": "Lyrics skeleton. Instrumental uses [inst]/[drop].",
            "mix_production": "Vinyl dirt, dry booth, club loudness, duck.",
            "space_ambience": "Booth dry, hall, mono drums, width.",
            "sound_design_fx": "Tape stop, riser, reverse cymbal. Bed-safe skips drops.",
            "mood_energy": "Menace, laid-back, civic-serious, triumphant.",
            "use_case": "Draft, album take, 30 s bed, bumper, sting.",
        }.get(name)
    if ntype == "EZCreativeResearch":
        return {
            "prompt": "Question or note for the creative-process desk.",
            "mode": "chat is one turn. research runs planner + search subagents.",
            "web_search": (
                "On: Wikipedia + DuckDuckGo snippets. Off: on-box GGUF only."
            ),
            "subagents": "Planner search count (1-3). Sequential CPU workers.",
            "history": (
                "Optional prior turns. One Queue per message - not a streaming chat."
            ),
        }.get(name)
    if ntype == "EZAppForge":
        return {
            "prompt": "What the new App should make. Template auto picks a lab graph.",
            "template": "auto picks a shipped lab graph. Pin a lab_rel to skip the picker.",
            "slug": "Live _user filename stem. Lowercase letters, digits, hyphen.",
            "as_app": "On: write *.app.json for the Apps sidebar. Off: graph-only *.json.",
            "overwrite": "On: replace an existing _user file with this slug.",
        }.get(name)
    if name == "mode" and ntype == "EZAceStepPromptEnhance":
        return (
            "Vocal vs instrumental. Instrumental forces no-vocals tags and "
            "[inst] lyrics."
        )
    if name == "seconds" and ntype == "EmptyAceStep1.5LatentAudio":
        return "Bed or sting length in seconds."
    if ntype == "EZImageMode":
        return {
            "category": (
                "Filter Creator mode: Generate, Scene, Subject, Object, Text, "
                "Framing, Multi-ref, Publish, Look, Fix."
            ),
            "mode": (
                "Creator preset. Sets Enhance mode, save prefix, and a locked "
                "instruction. Optional reference stills stay optional. Ignored "
                "for mode, instruction, and prefix while Iterate is on."
            ),
            "iterate": (
                "Off: creator mode. On: first Run is text-to-image. After it "
                "saves, the still is the next Run's reference and that Run is "
                "an edit. Clear the reference to start from text again."
            ),
            "run_summary": (
                "Values Queue will send: pass, Enhance mode, prompt, style, "
                "size, prefix, steps, CFG, model, and seed. Rewrite on means "
                "the prompt is the rewriter source, not the CLIP text."
            ),
        }.get(name)
    if ntype == "EZOptionalImage" and name == "filename":
        return picker_panel_copy(node)[1]
    if ntype == "EZImageFormat":
        return {
            "format": (
                "Aspect or named platform job. Sets pixels, save prefix, and "
                "Rewrite prompt framing. Custom uses Width x Height (div16)."
                if format_sets_prefix(node)
                else "Aspect or named platform job. Sets pixels and Rewrite "
                "prompt framing. Custom uses Width x Height (div16); the run "
                "keeps the folder this App saves to."
            ),
            "size_mode": (
                "Match input uses a loaded still's aspect (nearest catalog "
                "row). Force format keeps Format / platform. No still: authored "
                "format."
            ),
            "look": (
                "Optional Cinema Rack starter. none leaves look to Style + Prompt. "
                "Full 13-axis desk is labs/assist/cinema-rack."
            ),
            "width": "Latent width in pixels. Used when Format is Custom; otherwise the preset wins.",
            "height": "Latent height in pixels. Used when Format is Custom; otherwise the preset wins.",
            "batch_size": "How many stills in one Run. Large canvases stay at 1.",
        }.get(name)
    if ntype == "EZVideoFormat":
        return {
            "family": (
                "The clip model family this App runs: Wan 5B for silent motion, "
                "LTX-2.5 when the clip carries audio."
            ),
            "format": (
                "Aspect or named platform job. Sets clip width and height on the "
                "Wan div16 or LTX div32 grid. Custom uses Width x Height. Length stays "
                "on the latent node."
            ),
            "size_mode": (
                "Match input uses a loaded still's aspect (nearest catalog "
                "row). Force format keeps Format / platform. No still: authored "
                "format."
            ),
            "duration_s": (
                "LTX clip length: 5, 8 (default), 10, or 12 seconds at 24 fps. "
                "Writes a legal 1+8n frame count."
                if not video_format_runs_wan(node)
                else "This App runs Wan 5B, and the node ignores this widget "
                "at Queue - the clip is as long as the graph's latent authors. "
                "The row only does something on the LTX-2.5 family."
            ),
            "width": "Latent width in pixels. Used when Format is Custom; otherwise the preset wins.",
            "height": "Latent height in pixels. Used when Format is Custom; otherwise the preset wins.",
        }.get(name)
    if name == "prompt" and ntype == "EZKleinPromptEnhance" and node is not None:
        mode = _enhance_mode(node)
        if mode == "text_swap":
            return (
                "Replacement lettering, or Replace SALE with OPEN. "
                "Rewrite prompt expands this into a glyph-lock instruction."
            )
        if mode == "background_swap":
            return (
                "New place, or Keep the subject and replace the entire "
                "environment including ground. Named samples skip the rewriter."
            )
        if mode == "background_edit":
            return (
                "How to restyle the environment (cartoonify, add lanterns, strip "
                "clutter). Rewrite prompt keeps the subject and edits the plate."
            )
    if ntype == "EZImageDescribe" and name == "enable":
        values = list((node or {}).get("widgets_values") or [])
        on_default = bool(values[0]) if values else False
        on_bit = "On (default)" if on_default else "On"
        off_bit = "Off (default)" if not on_default else "Off"
        return (
            f"{on_bit}: caption the source still so Rewrite prompt can name "
            f"inventory. {off_bit} skips the describe GGUF. Needs bazelisk run "
            "//:manage -- download-llm --tier describe."
        )
    if ntype == "EZBackgroundCast":
        return {
            "other_characters": (
                "On: treat companions and group members as part of the background. "
                "Off: keep them locked with the hero."
            ),
            "background_characters": (
                "On: treat extras, crowd, and distant figures as part of the "
                "background. Off: keep them as they appear."
            ),
        }.get(name)
    if name == "prompt" and ntype == "EZPodcastScript":
        return "Speaker A/B lines. Disclosure prepends the spoken bumper."
    if ntype == "EZPodcastLearn":
        return {
            "sources": (
                "Paste notes, HTTPS links, captioned video URLs, or local "
                ".txt/.md/.srt/.vtt paths. Custom keeps this box."
            ),
            "format": (
                "Quick recap, deep dive, explainer, quiz, solo lecture, or debate."
            ),
            "duration": (
                "Spoken length. 8 min briefing is the default. 25 min is slow CPU TTS. "
                "ACE bed stays 30 s and loops under the speech."
            ),
            "fetch_links": (
                "On: HTTPS pages + video captions (no media download). "
                "Off: pasted prose and local text files only."
            ),
            "enhance": (
                "On: digest + script from the on-box GGUF. Off: concatenate sources "
                "and wrap Speaker A lines."
            ),
        }.get(name)
    if name == "prompt" and ntype == "EZDubScript":
        return "Editable turns JSON. Rewrite translation fills text_target."
    if name == "enhance" and ntype == "EZNegativePromptEnhance":
        return (
            "On: rewrite this negative so it cannot fight the final positive. "
            "Stays on when Rewrite prompt is off. Off skips the LLM; a conflict "
            "filter still runs."
        )
    if name == "enhance" and ntype == "EZDubScript":
        return (
            "On: find the speakers, transcribe, then translate each line "
            "on-box. Off: dub the JSON you pinned above."
        )
    if ntype == "PrimitiveNode" and name == "value":
        title = str((node or {}).get("title") or "")
        if title == "Prompt":
            return "Lazy sentence. All three family rewriters read this."
        if title == "Context":
            return "Optional research brief or bible. Empty is fine."
        if title == "Seed":
            return DEFAULT_WIDGET_DESCRIPTIONS.get("seed")
        if title == "Save prefix":
            return (
                "Filename prefix for this App's Save node. Lowercase letters, "
                "digits, and - _ / . only."
            )
        if title == "Rewrite prompt":
            return DEFAULT_WIDGET_DESCRIPTIONS.get("enhance")
        if title == "Audio notes":
            return DEFAULT_WIDGET_DESCRIPTIONS.get("audio_notes")
        if title == "Logline / context":
            return (
                "Optional logline shared by every beat. "
                "Ignored when Rewrite prompt is off."
            )
    return DEFAULT_WIDGET_DESCRIPTIONS.get(name)


def widget_config(
    name: str,
    spec: Mapping[str, Any] | None = None,
    node: Mapping[str, Any] | None = None,
    collide: bool = False,
    passes: int = 1,
) -> dict[str, Any] | None:
    """Return linearData InputWidgetConfig (description / label / height)."""
    overrides = (spec or {}).get("descriptions") or {}
    text = overrides.get(name) or widget_description(name, node)
    label = display_label(node, name, collide=collide, passes=passes)
    height = WIDGET_HEIGHTS.get(name)
    title = str((node or {}).get("title") or "")
    if name == "value" and str((node or {}).get("type") or "") == "PrimitiveNode":
        if title == "Prompt":
            height = WIDGET_HEIGHTS.get("prompt")
        elif title in {"Seed", "Rewrite prompt"}:
            height = None
        elif title == "Audio notes":
            height = WIDGET_HEIGHTS.get("audio_notes")
        elif title == "Logline / context":
            height = WIDGET_HEIGHTS.get("prompt")
    elif name == "value" and title == "Prompt":
        height = WIDGET_HEIGHTS.get("prompt")
    config: dict[str, Any] = {}
    if text:
        config["description"] = str(text)
    if label:
        config["label"] = str(label)
    if height:
        config["height"] = int(height)
    return config or None


def _input_spec(
    nid: NodeRef,
    name: str,
    spec: Mapping[str, Any] | None = None,
    node: Mapping[str, Any] | None = None,
    collide: bool = False,
    passes: int = 1,
) -> InputSpec:
    config = widget_config(
        name, spec, node=node, collide=collide, passes=passes
    )
    if config:
        return (nid, name, config)
    return (nid, name)


def _widget_rank(name: str, node: Mapping[str, Any] | None = None) -> int:
    if name == "value" and node is not None:
        title = str(node.get("title") or "").lower()
        if "duration" in title:
            name = "seconds"
    ntype = str((node or {}).get("type") or "")
    if ntype == "EZImageMode" and name == "iterate":
        return -2
    if ntype == "EZImageMode" and name == "run_summary":
        return -1
    if ntype == "EZImageMode" and name == "mode":
        name = "category"
    try:
        return WIDGET_ORDER.index(name)
    except ValueError:
        return len(WIDGET_ORDER)


def order_app_inputs(
    inputs: Sequence[InputSpec], graph: Mapping[str, Any] | None = None
) -> list[InputSpec]:
    """Prompt / tags first. Stable for equal ranks (node order)."""

    def _rank(spec: InputSpec) -> int:
        ref, name, _config = _parse_input(spec)
        node = None
        if graph is not None:
            hits = _find_nodes(dict(graph), ref)
            if len(hits) == 1:
                node = hits[0]
        return _widget_rank(name, node)

    return sorted(inputs, key=_rank)


def _spec(
    occupancy: str,
    *handoff: str,
    default_view: str = "app",
    enhance_off_identity: bool = False,
    expose_latent: bool = False,
    sampler_steps_cfg: bool = False,
    film_minimal: bool = False,
    forge_widgets: bool = False,
    cinema_widgets: bool = False,
    audio_widgets: bool = False,
    research_widgets: bool = False,
    app_forge_widgets: bool = False,
    primitive_strings: bool = False,
    hide_images: bool = False,
    ace_instrumental_score: bool = False,
    hide_style: bool = False,
    clip_chain_widgets: bool = False,
    hide_sampler_plumbing: bool = False,
    expose_look: bool = False,
) -> dict[str, Any]:
    return {
        "occupancy": occupancy,
        "handoff": handoff,
        "default_view": default_view,
        "enhance_off_identity": enhance_off_identity,
        "expose_latent": expose_latent,
        "sampler_steps_cfg": sampler_steps_cfg,
        "film_minimal": film_minimal,
        "forge_widgets": forge_widgets,
        "cinema_widgets": cinema_widgets,
        "audio_widgets": audio_widgets,
        "research_widgets": research_widgets,
        "app_forge_widgets": app_forge_widgets,
        "primitive_strings": primitive_strings,
        "hide_images": hide_images,
        "ace_instrumental_score": ace_instrumental_score,
        "hide_style": hide_style,
        "clip_chain_widgets": clip_chain_widgets,
        "hide_sampler_plumbing": hide_sampler_plumbing,
        "expose_look": expose_look,
    }


STAMP_SPECS: dict[str, dict[str, Any]] = {
    "stills/still-draft": _spec(
        "klein",
        "stills/still-hero",
        "motion/silent/still-to-video-5s",
        "stills/platform-pack",
    ),
    "stills/identity-sheet": _spec("klein"),
    "stills/storyboard-6up": _spec(
        "klein",
        "motion/silent/still-to-shot",
        "motion/av/still-to-shot",
    ),
    "stills/dream-house": _spec(
        "klein",
        "motion/loops/gif-loop",
        "motion/loops/bumper-loop",
        "motion/loops/sticker-loop",
    ),
    "stills/dream-house-clay": _spec(
        "klein",
        "motion/loops/gif-loop",
        "motion/loops/bumper-loop",
        "motion/loops/sticker-loop",
        hide_images=True,
    ),
    "stills/style-lock": _spec("klein"),
    "stills/lighting-trio": _spec("klein"),
    "stills/camera-angles": _spec("klein"),
    "stills/color-moods": _spec("klein"),
    "stills/time-of-day": _spec("klein"),
    "stills/hook-still": _spec("klein", "motion/silent/shorts-still-5s"
    ),
    "stills/character-draft": _spec(
        "klein",
        "stills/character-tweak",
        "stills/identity-sheet",
        "motion/silent/still-to-video-5s",
    ),
    "stills/character-tweak": _spec(
        "klein",
        "stills/identity-sheet",
        "motion/silent/still-to-video-5s",
    ),
    "inspire/prompt-forge": _spec(
        "llm",
        "stills/still-draft",
        forge_widgets=True,
    ),
    "inspire/cinema-rack": _spec(
        "llm",
        "inspire/prompt-forge",
        "stills/still-draft",
        cinema_widgets=True,
    ),
    "inspire/audio-rack": _spec(
        "llm",
        "audio/music/rap-draft",
        "audio/podcast/learn-episode",
        audio_widgets=True,
    ),
    "inspire/research-chat": _spec(
        "llm",
        "inspire/prompt-forge",
        "stills/still-draft",
        research_widgets=True,
    ),
    "inspire/app-forge": _spec(
        "llm",
        "inspire/prompt-forge",
        "stills/still-draft",
        app_forge_widgets=True,
    ),
    "inspire/beat-sheet": _spec(
        "none",
        "stills/identity-sheet",
        "dcc/clay-hero",
        "film/go-see/feature",
        primitive_strings=True,
    ),
    "stills/still-daily": _spec(
        "klein",
        sampler_steps_cfg=True,
    ),
    "stills/still-studio": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
        "motion/av/still-to-video-8s",
        "stills/text-swap",
        sampler_steps_cfg=True,
        expose_look=True,
    ),
    "stills/image-studio": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
        "motion/av/still-to-video-8s",
        "stills/text-swap",
        "stills/still-studio",
        sampler_steps_cfg=True,
        expose_look=True,
    ),
    "stills/still-hero": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
        "motion/av/still-to-video-8s",
        "motion/av/first-last-8s",
    ),
    "stills/still-flux3-fast": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
        "motion/av/still-to-video-8s",
        "stills/text-swap",
        sampler_steps_cfg=True,
    ),
    "stills/still-flux3-quality": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
        "motion/av/still-to-video-8s",
        "stills/text-swap",
        sampler_steps_cfg=True,
    ),
    # Opt-in Qwen-Image 2.1 rides the Klein occupancy (one stills UNET at a
    # time) but carries its own Quality family, so the combo stays on the four
    # Qwen tiers instead of the Klein ladder.
    "labs/opt-in/still-qwen-image": _spec(
        "klein",
        "video/silent/still-to-video-5s",
        "video/av/still-to-video-8s",
        "photos/text-swap",
        sampler_steps_cfg=True,
    ),
    "stills/thumbnail": _spec("klein"),
    "stills/text-swap": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
    ),
    "stills/background-swap": _spec(
        "klein",
        "stills/background-edit",
        "motion/silent/still-to-video-5s",
        "motion/av/still-to-video-8s",
        "stills/text-swap",
        hide_style=True,
    ),
    "stills/background-edit": _spec(
        "klein",
        "stills/background-swap",
        "motion/silent/still-to-video-5s",
        "motion/av/still-to-video-8s",
        "stills/text-swap",
    ),
    "stills/product-packshot": _spec("klein", "motion/av/product-hero"),
    "stills/instagram-square": _spec("klein"),
    "stills/open-graph": _spec("klein"),
    "stills/banner-wide": _spec("klein"),
    "stills/podcast-cover": _spec("klein"),
    "stills/endcard-cta": _spec("klein"),
    "stills/quote-bg": _spec("klein"),
    "stills/lower-third-bg": _spec("klein"),
    "stills/food-tabletop": _spec("klein"),
    "stills/shorts-still": _spec("klein"),
    "stills/before-after": _spec("klein"),
    "stills/upscale-reframe": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
        hide_sampler_plumbing=True,
    ),
    "stills/platform-pack": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
        "motion/av/hook-av",
    ),
    "stills/talking-head": _spec("ltx", "motion/av/audio-to-video-8s"),
    "motion/silent/still-to-video-5s": _spec("wan", "motion/av/still-to-video-8s"
    ),
    "motion/silent/text-to-video-5s": _spec("wan"),
    "motion/silent/first-last-5s": _spec("wan"),
    "motion/silent/vace-join": _spec("wan"),
    "motion/silent/still-to-shot": _spec("wan"),
    "motion/loops/gif-loop": _spec("wan"),
    "motion/loops/bumper-loop": _spec("wan"),
    "motion/loops/sticker-loop": _spec("wan"),
    "motion/silent/shorts-still-5s": _spec("wan", "motion/av/shorts-still-8s"
    ),
    "motion/silent/orbit-still-5s": _spec("wan"),
    "motion/silent/push-in-still-5s": _spec("wan"),
    "motion/silent/parallax-still-5s": _spec("wan"),
    "motion/av/still-to-video-8s": _spec("ltx"),
    "motion/av/text-to-video-8s": _spec("ltx"),
    "motion/av/still-to-shot": _spec("ltx"),
    "motion/av/shorts-still-8s": _spec("ltx"),
    "motion/av/hook-av": _spec("ltx"),
    "motion/av/broll-ambient": _spec("ltx"),
    "motion/av/weather-broll": _spec("ltx"),
    "motion/av/interior-ambience": _spec("ltx"),
    "motion/av/dialogue-8s": _spec("ltx"),
    "motion/av/multishot-8s": _spec("ltx"),
    "motion/av/product-hero": _spec("ltx"),
    "motion/av/first-last-8s": _spec("ltx"),
    "motion/av/audio-to-video-8s": _spec("ltx"),
    "motion/av/clip-chain": _spec("ltx", clip_chain_widgets=True),
    **{
        f"film/{slug}/00-plate": _spec(
            "klein",
            f"film/{slug}/{next_stem}",
            default_view="app",
            film_minimal=True,
            enhance_off_identity=True,
        )
        for slug, next_stem in (
            ("go-see", "feature"),
            ("still-here", "feature"),
            ("switchyard", "feature"),
            ("tide-table", "act-01"),
            ("night-oven", "act-01"),
            ("glasshouse", "act-01"),
            ("last-lane", "act-01"),
            ("breakwater", "act-01"),
        )
    },
    **{
        f"film/{slug}/feature": _spec(
            "ltx",
            default_view="graph",
            film_minimal=True,
            enhance_off_identity=True,
        )
        for slug in ("go-see", "still-here", "switchyard")
    },
    **{
        f"film/{film}/act-0{act}": _spec(
            "ltx",
            *([] if act == 5 else [f"film/{film}/act-0{act + 1}"]),
            default_view="graph",
            film_minimal=True,
            enhance_off_identity=True,
        )
        for film in (
            "tide-table",
            "night-oven",
            "glasshouse",
            "last-lane",
            "breakwater",
        )
        for act in range(1, 6)
    },
    "audio/podcast/two-host-episode": _spec("audio"),
    "audio/podcast/radio-drama": _spec("audio"),
    "audio/podcast/learn-episode": _spec("audio"),
    "audio/dub/clone-translate": _spec("audio"),
    "audio/music/rap-draft": _spec("audio"),
    "audio/music/rap-full": _spec("audio"),
    "dcc/clay-hero": _spec(
        "klein",
        "dcc/depth-control-8s",
        "motion/silent/still-to-video-5s",
    ),
    "dcc/canny-hero": _spec(
        "klein",
        "dcc/canny-control-8s",
    ),
    "dcc/clay-plates": _spec(
        "klein",
        "motion/silent/still-to-video-5s",
        "motion/silent/shorts-still-5s",
        "dcc/depth-control-shorts",
    ),
    "dcc/depth-control-8s": _spec(
        "ltx",
        "audio/stem-mix",
    ),
    "dcc/canny-control-8s": _spec(
        "ltx",
        "audio/stem-mix",
    ),
    "dcc/depth-control-shorts": _spec(
        "ltx",
        "audio/stem-mix",
    ),
    "dcc/first-last-from-guide": _spec(
        "wan",
        "dcc/depth-control-8s",
    ),
    "dcc/guide-still": _spec(
        "klein",
        "dcc/depth-from-loader",
        "dcc/still-to-mesh",
    ),
    "dcc/depth-from-loader": _spec(
        "ltx",
        "audio/stem-mix",
    ),
    # 3d/* is absent on purpose: the TRELLIS graphs are stamped by their own
    # builders (_build_trellis_workflow, _build_3d_apps, _build_dcc_workflows)
    # and skipped by _patch_lab_apps, so a re-stamp here would rewrite
    # lab_app_mode from a spec that cannot express the mesh chain.
    "audio/stem-mix": _spec(
        "audio",
        primitive_strings=True,
    ),
    "optional/still-to-video-a14b": _spec("wan", default_view="graph"),
}

def _nill_bye_stems() -> tuple[str, ...]:
    import sys
    from pathlib import Path

    custom = Path(__file__).resolve().parents[2] / "custom_nodes"
    if str(custom) not in sys.path:
        sys.path.insert(0, str(custom))
    from ez_music.diss_examples import DISS_EXAMPLES

    return tuple(ex["rel"] for ex in DISS_EXAMPLES)


NILL_BYE_STAMP_STEMS = _nill_bye_stems()
for _nill_bye_stem in NILL_BYE_STAMP_STEMS:
    STAMP_SPECS[_nill_bye_stem] = _spec("audio")


def _drive_through_stems() -> tuple[str, ...]:
    import sys
    from pathlib import Path

    custom = Path(__file__).resolve().parents[2] / "custom_nodes"
    if str(custom) not in sys.path:
        sys.path.insert(0, str(custom))
    from ez_music.edm_examples import EDM_EXAMPLES

    return tuple(ex["rel"] for ex in EDM_EXAMPLES)


DRIVE_THROUGH_STAMP_STEMS = _drive_through_stems()
for _drive_through_stem in DRIVE_THROUGH_STAMP_STEMS:
    STAMP_SPECS[_drive_through_stem] = _spec("audio", ace_instrumental_score=True
    )

STUB_IDS = frozenset({"optional/longcat-video"})
OPTIONAL_UNWIRED: dict[str, tuple[str, ...]] = {
    "dcc/depth-control-8s": ("EZFilmDisclosure",),
    "dcc/canny-control-8s": ("EZFilmDisclosure",),
    "dcc/depth-control-shorts": ("EZFilmDisclosure",),
    "dcc/depth-from-loader": (
        "EZFilmDisclosure",
        "EZDCCLoadGuideVideo",
    ),
    "audio/stem-mix": ("SaveAudio",),
    "optional/still-to-video-a14b": ("UNETLoader",),
    "inspire/prompt-forge": (
        "EZKleinPromptEnhance",
        "EZWanPromptEnhance",
        "EZLTXPromptEnhance",
        "EZZimagePromptEnhance",
        "EZLongCatPromptEnhance",
        "EZDreamXPromptEnhance",
    ),
    "inspire/cinema-rack": (
        "EZKleinPromptEnhance",
        "EZWanPromptEnhance",
        "EZLTXPromptEnhance",
    ),
    "inspire/audio-rack": (
        "EZAceStepPromptEnhance",
    ),
    "inspire/research-chat": ("EZCreativeResearch",),
    "inspire/app-forge": ("EZAppForge",),
    "motion/silent/first-last-5s": ("LoadImage",),
    "motion/silent/vace-join": ("LoadImage",),
}


def _migrate_stamp_keys() -> None:
    """Rewrite STAMP_SPECS / stubs from *-lab-example stems to lab-relative ids."""
    from _lab_ids import rel_id

    converted: dict[str, dict[str, Any]] = {}
    for key, spec in STAMP_SPECS.items():
        new_key = rel_id(key)
        handoff = tuple(rel_id(str(item)) for item in spec.get("handoff") or ())
        converted[new_key] = {**spec, "handoff": handoff}
    STAMP_SPECS.clear()
    STAMP_SPECS.update(converted)
    global STUB_IDS, OPTIONAL_UNWIRED
    STUB_IDS = frozenset(rel_id(item) for item in STUB_IDS)
    OPTIONAL_UNWIRED = {rel_id(key): value for key, value in OPTIONAL_UNWIRED.items()}


_migrate_stamp_keys()


def _register_album_stamps() -> None:
    import sys
    from pathlib import Path

    custom = Path(__file__).resolve().parents[2] / "custom_nodes"
    if str(custom) not in sys.path:
        sys.path.insert(0, str(custom))
    from ez_music.albums import album_rel, shipped_albums

    for info in shipped_albums():
        cover = album_rel(info["artist_slug"], info["slug"], "cover")
        album = album_rel(info["artist_slug"], info["slug"], "album")
        STAMP_SPECS[cover] = _spec("klein")
        STAMP_SPECS[album] = _spec("none")


_register_album_stamps()


def _register_pack3_stamps() -> None:
    from _creator_pack3 import pack3_stamp_rows

    for rel, occupancy, handoff, pin in pack3_stamp_rows():
        STAMP_SPECS[rel] = _spec(
            occupancy,
            *handoff,
            enhance_off_identity=pin,
        )


_register_pack3_stamps()


def _register_services_stamps() -> None:
    from _services_pack import services_stamp_rows

    for rel, occupancy, handoff, pin in services_stamp_rows():
        STAMP_SPECS[rel] = _spec(
            occupancy,
            *handoff,
            enhance_off_identity=pin,
        )


_register_services_stamps()


def occupancy_stanza(occupancy: str) -> str:
    stop = OCCUPANCY_STOP[occupancy]
    return f"Occupancy: {occupancy} - stop {stop}. One GB10 job."


def handoff_stanza(handoff: Sequence[str]) -> str:
    ids = ", ".join(str(item) for item in handoff if str(item).strip())
    if not ids:
        return ""
    return f"Handoff: {ids}. Load that graph next - the output is its input."


def ensure_handoff_note(graph: dict[str, Any], handoff: Sequence[str]) -> None:
    """Name the handoff chain in the operator note.

    The App panel shows ``lab_app_mode.handoff`` as "run this next", but the
    note is the prose the operator actually reads on the canvas. A stamped
    chain the note never mentions is a chain nobody follows.

    Args:
        graph: Serialized Comfy graph (mutated).
        handoff: Downstream app ids from the spec.
    """
    stanza = handoff_stanza(handoff)
    if not stanza:
        return
    extra = graph.setdefault("extra", {})
    note = str(extra.get("lab_note") or "")
    # Idempotent on the ids, not the word: a note that already names one of the
    # targets has told the operator where to go next, and re-adding would pile
    # duplicate lines onto every re-stamp.
    basenames = [
        str(item).rsplit("/", 1)[-1].removesuffix(".json").lower()
        for item in handoff
        if str(item).strip()
    ]
    low = note.lower()
    if any(name and name in low for name in basenames):
        return
    extra["lab_note"] = f"{note.rstrip()}\n\n{stanza}\n" if note.strip() else f"{stanza}\n"
    for node in graph.get("nodes") or []:
        if node.get("type") != "Note":
            continue
        values = node.get("widgets_values") or [""]
        text = str(values[0])
        if not any(name and name in text.lower() for name in basenames):
            node["widgets_values"] = [f"{text.rstrip()}\n\n{stanza}\n"]
        break


def ensure_occupancy_note(graph: dict, occupancy: str) -> None:
    stanza = occupancy_stanza(occupancy)
    extra = graph.setdefault("extra", {})
    note = str(extra.get("lab_note") or "")
    if "Occupancy:" not in note:
        extra["lab_note"] = f"{note.rstrip()}\n\n{stanza}\n" if note.strip() else f"{stanza}\n"
    for node in graph.get("nodes") or []:
        if node.get("type") != "Note":
            continue
        values = node.get("widgets_values") or [""]
        text = str(values[0])
        if "Occupancy:" not in text:
            node["widgets_values"] = [f"{text.rstrip()}\n\n{stanza}\n"]
        break


def _collect_film_minimal(
    graph: dict, hide_sample: bool
) -> list[tuple[NodeRef, str, dict]]:
    """Rows for the single prompt family a film app actually carries.

    A plate rewrites its identity through ``EZKleinPromptEnhance``. A print
    pass carries no Klein node at all and edits the ``EZSamplePrompt`` that
    feeds every shot enhance's context instead.

    The continuity still an act starts from is an operator choice, not an
    authored constant: the shot-to-shot ``LoadImage`` and the plate's
    ``EZOptionalImage`` are wired into the sampler, so they belong on the panel
    beside the prompt. A picker whose output feeds nothing stays off it, which
    is what keeps an opt-in bypassed loader from offering a file that changes
    no pixel.
    """
    raw: list[tuple[NodeRef, str, dict]] = []
    for node in graph.get("nodes") or []:
        ntype = node.get("type")
        if ntype == "LoadImage":
            if _node_always(node) and _image_output_linked(node):
                raw.append((node["id"], "image", node))
        elif ntype == "EZOptionalImage" and _node_always(node):
            nid = node["id"]
            raw.append((nid, "filename", node))
            raw.append((nid, REF_TOGGLE, node))
        elif node.get("type") == "EZKleinPromptEnhance":
            nid = node["id"]
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.extend(
                (
                    (nid, "prompt", node),
                    (nid, "style", node),
                    (nid, "enhance", node),
                )
            )
        elif node.get("type") == "EZSamplePrompt":
            nid = node["id"]
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.append((nid, "prompt", node))
    sampler = next(
        (n for n in graph.get("nodes") or [] if n.get("type") == "KSampler"),
        None,
    )
    if sampler is not None:
        raw.append((sampler["id"], "seed", sampler))
    return raw


def _collect_primitive_strings(
    graph: dict, hide_sample: bool
) -> list[tuple[NodeRef, str, dict]]:
    raw: list[tuple[NodeRef, str, dict]] = []
    for node in graph.get("nodes") or []:
        if node.get("type") == "EZSamplePrompt":
            nid = node["id"]
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.append((nid, "prompt", node))
        elif node.get("type") == "PrimitiveNode":
            raw.append((node["id"], "value", node))
    return raw


def _collect_cinema_widgets(graph: dict) -> list[tuple[NodeRef, str, dict]]:
    raw: list[tuple[NodeRef, str, dict]] = []
    axis_names = (
        "framing_shot_size",
        "camera_angles",
        "camera_movement",
        "lenses_optics",
        "composition",
        "lighting",
        "color_film_look",
        "time_motion",
        "in_camera_optical",
        "editing_transitions",
        "atmosphere_weather",
        "genre_looks",
        "viral_looks",
    )
    for node in graph.get("nodes") or []:
        if node.get("type") != "EZCinemaRack":
            continue
        nid = node["id"]
        raw.append((nid, "subject", node))
        raw.append((nid, "recipe", node))
        raw.append((nid, "flavor", node))
        for axis_id in axis_names:
            raw.append((nid, axis_id, node))
    for node in graph.get("nodes") or []:
        ntype = node.get("type")
        nid = node["id"]
        if ntype not in (
            "EZKleinPromptEnhance",
            "EZWanPromptEnhance",
            "EZLTXPromptEnhance",
        ):
            continue
        raw.extend(
            (
                (nid, "style", node),
                (nid, "enhance", node),
            )
        )
        if ntype == "EZLTXPromptEnhance":
            raw.append((nid, "audio_notes", node))
    return raw


def _collect_audio_widgets(graph: dict) -> list[tuple[NodeRef, str, dict]]:
    raw: list[tuple[NodeRef, str, dict]] = []
    axis_names = (
        "genre_style",
        "tempo_groove",
        "drums_rhythm",
        "bass_low_end",
        "harmony_mode",
        "instruments_texture",
        "vocal_identity",
        "arrangement_form",
        "mix_production",
        "space_ambience",
        "sound_design_fx",
        "mood_energy",
        "use_case",
    )
    for node in graph.get("nodes") or []:
        if node.get("type") != "EZAudioRack":
            continue
        nid = node["id"]
        raw.append((nid, "brief", node))
        raw.append((nid, "recipe", node))
        raw.append((nid, "flavor", node))
        for axis_id in axis_names:
            raw.append((nid, axis_id, node))
    for node in graph.get("nodes") or []:
        if node.get("type") != "EZAceStepPromptEnhance":
            continue
        nid = node["id"]
        raw.append((nid, "enhance", node))
    return raw


def _collect_forge_widgets(
    graph: dict, hide_sample: bool
) -> list[tuple[NodeRef, str, dict]]:
    raw: list[tuple[NodeRef, str, dict]] = []
    for node in graph.get("nodes") or []:
        if node.get("type") == "EZSamplePrompt":
            nid = node["id"]
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.append((nid, "prompt", node))
        elif node.get("type") == "PrimitiveNode":
            raw.append((node["id"], "value", node))
    for node in graph.get("nodes") or []:
        ntype = node.get("type")
        nid = node["id"]
        if ntype not in (
            "EZKleinPromptEnhance",
            "EZWanPromptEnhance",
            "EZLTXPromptEnhance",
            "EZZimagePromptEnhance",
            "EZLongCatPromptEnhance",
            "EZDreamXPromptEnhance",
        ):
            continue
        raw.extend(
            (
                (nid, "style", node),
                (nid, "enhance", node),
            )
        )
        if ntype in ("EZLTXPromptEnhance", "EZDreamXPromptEnhance"):
            raw.append((nid, "audio_notes", node))
    return raw


def _collect_research_widgets(
    graph: dict, hide_sample: bool
) -> list[tuple[NodeRef, str, dict]]:
    raw: list[tuple[NodeRef, str, dict]] = []
    for node in graph.get("nodes") or []:
        if node.get("type") == "EZCreativeResearch":
            nid = node["id"]
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.extend(
                (
                    (nid, "prompt", node),
                    (nid, "mode", node),
                    (nid, "web_search", node),
                    (nid, "subagents", node),
                    (nid, "history", node),
                )
            )
    return raw


def _collect_app_forge_widgets(
    graph: dict, hide_sample: bool
) -> list[tuple[NodeRef, str, dict]]:
    raw: list[tuple[NodeRef, str, dict]] = []
    for node in graph.get("nodes") or []:
        if node.get("type") == "EZAppForge":
            nid = node["id"]
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.extend(
                (
                    (nid, "prompt", node),
                    (nid, "template", node),
                    (nid, "slug", node),
                    (nid, "as_app", node),
                    (nid, "overwrite", node),
                )
            )
    return raw


def _sampler_panel_node(graph: dict[str, Any]) -> dict[str, Any] | None:
    """The one sampler the panel's Seed / Sampler / Scheduler rows bind to.

    A ``KSamplerAdvanced`` stage with ``add_noise`` disabled ignores its seed,
    so a row bound to that stage would move nothing on the Run. The row binds,
    in order: the first advanced stage whose ``add_noise`` widget reads
    ``enable``; else a plain ``KSampler``, which always adds noise; else the
    first sampler in graph order, which is what a single-sampler graph got.

    A stage with no readable ``widgets_values`` list carries no ``add_noise``
    to read. Such a graph is malformed, so that stage loses the first pass
    and the two passes below decide, rather than the pass raising.

    Args:
        graph: Comfy graph document.

    Returns:
        The node to bind, or None when the graph carries no sampler.
    """
    samplers: list[dict[str, Any]] = [
        node
        for node in graph.get("nodes") or []
        if node.get("type") in ("KSampler", "KSamplerAdvanced")
    ]
    for node in samplers:
        if node.get("type") != "KSamplerAdvanced":
            continue
        widgets = node.get("widgets_values")
        if not (isinstance(widgets, list) and widgets):
            continue
        if str(widgets[0]).lower() == "enable":
            return node
    for node in samplers:
        if node.get("type") == "KSampler":
            return node
    return samplers[0] if samplers else None


def _collect_raw_inputs(
    graph: dict, spec: Mapping[str, Any]
) -> list[tuple[NodeRef, str, dict]]:
    """(node id, widget name, node) in graph order. No labels yet."""
    raw: list[tuple[NodeRef, str, dict]] = []
    hide_sample = _graph_hides_sample(graph)
    if spec.get("film_minimal"):
        return _collect_film_minimal(graph, hide_sample)

    if spec.get("primitive_strings"):
        return _collect_primitive_strings(graph, hide_sample)

    if spec.get("cinema_widgets"):
        return _collect_cinema_widgets(graph)

    if spec.get("audio_widgets"):
        return _collect_audio_widgets(graph)

    if spec.get("forge_widgets"):
        return _collect_forge_widgets(graph, hide_sample)

    if spec.get("research_widgets"):
        return _collect_research_widgets(graph, hide_sample)

    if spec.get("app_forge_widgets"):
        return _collect_app_forge_widgets(graph, hide_sample)

    saw_seed = False
    saw_primary_enhance = False
    sampler_panel = _sampler_panel_node(graph)
    for node in graph.get("nodes") or []:
        ntype = node.get("type")
        nid = node["id"]
        if ntype == "EZAceStepPromptEnhance":
            has_rap = any(
                other.get("type") == "EZRapLyrics" for other in graph.get("nodes") or []
            )
            has_learn = any(
                other.get("type") == "EZPodcastLearn"
                for other in graph.get("nodes") or []
            )
            mode = _enhance_mode(node)
            show_score = mode != "instrumental" or spec.get("ace_instrumental_score")
            if not hide_sample and not has_learn:
                raw.append((nid, "sample", node))
            raw.append((nid, "tags", node))
            if show_score and not has_rap:
                raw.append((nid, "lyrics", node))
            if not has_rap and not has_learn:
                raw.append((nid, "enhance", node))
            if show_score:
                raw.append((nid, "mode", node))
        elif ntype in ("EZRapLyrics", "EZPodcastScript"):
            widget = "lyrics" if ntype == "EZRapLyrics" else "prompt"
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.extend(
                (
                    (nid, widget, node),
                    (nid, "enhance", node),
                )
            )
        elif ntype == "EZPodcastLearn":
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.extend(
                (
                    (nid, "sources", node),
                    (nid, "format", node),
                    (nid, "duration", node),
                    (nid, "fetch_links", node),
                    (nid, "enhance", node),
                )
            )
        elif ntype == "EZSamplePrompt":
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.append((nid, "prompt", node))
        elif ntype in ENHANCE_TYPES:
            if not spec.get("forge_widgets") and saw_primary_enhance:
                continue
            saw_primary_enhance = True
            mode = _enhance_mode(node)
            skip_style = (not spec.get("forge_widgets")) and (
                mode in STYLE_IGNORED_MODES or spec.get("hide_style")
            )
            if not hide_sample:
                raw.append((nid, "sample", node))
            raw.append((nid, "prompt", node))
            if not skip_style:
                raw.append((nid, "style", node))
            raw.append((nid, "enhance", node))
            if ntype in ("EZLTXPromptEnhance", "EZDreamXPromptEnhance"):
                raw.append((nid, "audio_notes", node))
        elif ntype == "EZImageUpscale":
            if not _input_linked(node, "upscale"):
                raw.append((nid, "upscale", node))
        elif ntype == "EZImageDescribe":
            raw.append((nid, "enable", node))
        elif ntype == "EZBackgroundCast":
            raw.append((nid, "other_characters", node))
            raw.append((nid, "background_characters", node))
        elif ntype == "EZImageFormat":
            raw.append((nid, "format", node))
            raw.append((nid, "size_mode", node))
            # The look starter is a graph-view knob everywhere except the two
            # Apps whose test names it as part of their panel, so the row is
            # opt-in rather than "wherever the wire carries the node".
            if spec.get("expose_look"):
                raw.append((nid, "look", node))
            raw.extend(
                (
                    (nid, "width", node),
                    (nid, "height", node),
                    (nid, "batch_size", node),
                )
            )
        elif ntype == "EZImageMode":
            raw.extend(
                (
                    (nid, "iterate", node),
                    (nid, "run_summary", node),
                    (nid, "category", node),
                    (nid, "mode", node),
                )
            )
        elif ntype == "EZOptionalImage":
            raw.append((nid, "filename", node))
            # The mute belongs with the picker: without this row the App offers a
            # file the operator cannot set aside, so a text-to-image Queue has to
            # clear the widget by hand. _wire_optional_ref adds the same pair when
            # it creates the node, and the stamper owns the row list, so both
            # paths have to write both rows.
            raw.append((nid, REF_TOGGLE, node))
        elif ntype == "EZVideoFormat":
            # No family row: it is a model-family selector, not a widget a
            # Detail rung writes, and tests/python/test_format_wired_apps.py
            # forbids it on every in-scope App. The node keeps the widget on
            # the canvas for graph view.
            raw.extend(
                (
                    (nid, "format", node),
                    (nid, "size_mode", node),
                    (nid, "duration_s", node),
                    (nid, "width", node),
                    (nid, "height", node),
                )
            )
        elif ntype == "EmptyFlux2LatentImage" and spec.get("expose_latent"):
            if any(name == "width" for _nid, name, _node in raw):
                continue
            raw.extend(
                (
                    (nid, "width", node),
                    (nid, "height", node),
                    (nid, "batch_size", node),
                )
            )
        elif ntype == "TextEncodeQwenImage21":
            # The Qwen 2.1 encoder builds the 64-channel latent from this one
            # square widget, so it is the only pixel control on the graph.
            raw.append((nid, "resolution", node))
        elif (
            ntype in ("KSampler", "KSamplerAdvanced")
            and not saw_seed
            # The None test is for the checker: ``node is sampler_panel`` alone
            # narrows ``node`` to ``dict | None`` and the rows below append it
            # into a list of ``dict``. The identity test can only be true when
            # the panel exists, so the guard changes no graph's output.
            and sampler_panel is not None
            and node is sampler_panel
        ):
            # KSamplerAdvanced renames the seed widget. It stores no
            # denoise widget at all: the two stages carry start/end step
            # instead, so that row stays off for this node type.
            seed_widget = "noise_seed" if ntype == "KSamplerAdvanced" else "seed"
            raw.append((nid, seed_widget, node))
            if spec.get("sampler_steps_cfg"):
                raw.extend(
                    (
                        (nid, "steps", node),
                        (nid, "cfg", node),
                    )
                )
            # One panel row per graph, off the first sampler only: 1552
            # KSampler nodes sit under the 677 App graphs that carry one and
            # 667 of those graphs emit the row, so 885 samplers stay off the
            # panel. Steps and CFG stay behind the flag because the Detail
            # caption already names them; the other three have no caption to
            # stand in for them, so the panel has to carry them or the Run's
            # sampler is invisible on the App. hide_sampler_plumbing is not a
            # rule the fleet meets: 676 of those graphs keep the rows and
            # stills/upscale-reframe sets it because that App keeps its own
            # panel as designed.
            if not spec.get("hide_sampler_plumbing"):
                raw.extend(
                    (
                        (nid, "sampler_name", node),
                        (nid, "scheduler", node),
                    )
                )
                if ntype == "KSampler":
                    raw.append((nid, "denoise", node))
            saw_seed = True
        elif ntype == "EZDCCLoadGuideStill":
            raw.extend(
                (
                    (nid, "slug", node),
                    (nid, "shot_id", node),
                    (nid, "layer", node),
                )
            )
        elif ntype == "EZDCCLoadStillPack":
            raw.extend(
                (
                    (nid, "slug", node),
                    (nid, "plate", node),
                    (nid, "layer", node),
                )
            )
        elif ntype == "EZDCCOccupancyGate":
            raw.append((nid, "required_mode", node))
        elif ntype == "LoadImage":
            if spec.get("hide_images"):
                continue
            if _node_always(node) and _image_output_linked(node):
                raw.append((nid, "image", node))
        elif ntype == "LoadAudio":
            if _node_always(node) and _audio_output_linked(node):
                raw.append((nid, "audio", node))
        # No loader widget goes on an App panel. A UNETLoader, CLIPLoader, or
        # VAELoader combo lists every weight in the models dir, so a row would
        # let an operator point one family's graph at another family's weight
        # and hit a CLIP-type or VAE mismatch at Queue. The Detail combo is the
        # stack-scoped swap: it names the weights the rung selects in its
        # caption, which is the surface this stack ships for that decision.
        elif ntype == "EZDubIngest":
            raw.extend(
                (
                    (nid, "source", node),
                    (nid, "upload", node),
                    (nid, "source_url", node),
                    (nid, "have_rights", node),
                    (nid, "job_slug", node),
                )
            )
        elif ntype == "EZDubScript":
            raw.extend(
                (
                    (nid, "prompt", node),
                    (nid, "enhance", node),
                    (nid, "target_language", node),
                    (nid, "source_language", node),
                    (nid, "max_speakers", node),
                    (nid, "stage", node),
                )
            )
        elif ntype == "EZDubRender":
            raw.extend(
                (
                    (nid, "engine", node),
                    (nid, "keep_bed", node),
                    (nid, "spoken_disclosure", node),
                    (nid, "speed", node),
                    (nid, "cfg_weight", node),
                    (nid, "exaggeration", node),
                )
            )
        elif ntype == "EZKokoroTTS":
            raw.extend(
                (
                    (nid, "speaker_a_voice", node),
                    (nid, "speaker_b_voice", node),
                    (nid, "include_announcer", node),
                )
            )
            values = list(node.get("widgets_values") or [])
            include = bool(values[3]) if len(values) > 3 else False
            if include:
                raw.append((nid, "announcer_voice", node))
            raw.append((nid, "speed", node))
        elif ntype == "EZAudioMetadata":
            raw.extend(
                (
                    (nid, "artist", node),
                    (nid, "album", node),
                    (nid, "title", node),
                    (nid, "track", node),
                    (nid, "tracktotal", node),
                    (nid, "year", node),
                    (nid, "art_mode", node),
                )
            )
        elif ntype == "EZAlbumPack":
            raw.extend(
                (
                    (nid, "artist", node),
                    (nid, "album", node),
                )
            )
        elif ntype == "EmptyAceStep1.5LatentAudio":
            has_learn = any(
                other.get("type") == "EZPodcastLearn"
                for other in graph.get("nodes") or []
            )
            if not has_learn and not _input_linked(node, "seconds"):
                raw.append((nid, "seconds", node))
        elif ntype == "PrimitiveNode":
            widget = _primitive_widget_name(node) or "value"
            title_l = str(node.get("title") or "").lower()
            if widget == "seconds" or "duration" in title_l:
                raw.append((nid, widget, node))
    return [
        item
        for item in raw
        if item[1] not in HIDDEN_APP_WIDGETS
    ]


def _quality_input_specs(graph: dict, spec: Mapping[str, Any]) -> list[InputSpec]:
    """App Mode Detail combo, when EZQuality is on the graph."""
    specs: list[InputSpec] = []
    for node in graph.get("nodes") or []:
        if node.get("type") != "EZQuality":
            continue
        specs.append(_input_spec(node["id"], "quality", spec, node=node))
    return specs


def _clip_chain_input_specs(
    graph: dict, spec: Mapping[str, Any]
) -> list[InputSpec]:
    """Explicit App Mode widgets for ``motion/av/clip-chain`` (K12 order).

    Occupancy ``required_mode``, I2V style, and per-beat sample/enhance/seed
    widgets stay off this list. Shared primitives own Rewrite / Audio notes /
    Logline / Seed.

    Args:
        graph: Serialized clip-chain graph.
        spec: ``STAMP_SPECS`` row (descriptions overlay).

    Returns:
        Linear input specs in App widget order.
    """
    load = _resolve_node(graph, "LoadImage", kind="input")
    quality = _resolve_node(graph, "EZQuality", kind="input")
    enhances = [
        _resolve_node(graph, f"Beat {index}", kind="input") for index in range(1, 5)
    ]
    fmt = _resolve_node(graph, "EZVideoFormat", kind="input")
    describe = _resolve_node(graph, "EZImageDescribe", kind="input")
    rewrite = _resolve_node(graph, "Rewrite prompt", kind="input")
    audio = _resolve_node(graph, "Audio notes", kind="input")
    logline = _resolve_node(graph, "Logline / context", kind="input")
    seed = _resolve_node(graph, "Seed", kind="input")
    specs: list[InputSpec] = [
        _input_spec(load["id"], "image", spec, node=load),
        _input_spec(quality["id"], "quality", spec, node=quality),
        _input_spec(enhances[0]["id"], "sample", spec, node=enhances[0]),
    ]
    for enh in enhances:
        entry = _input_spec(enh["id"], "prompt", spec, node=enh)
        node_ref, name, config = _parse_input(entry)
        cfg = dict(config or {})
        cfg["label"] = f"{enh.get('title')} prompt"
        specs.append((node_ref, name, cfg))
    specs.extend(
        [
            # No family row: the model-family selector is not a widget a Detail
            # rung writes, and the in-scope App contract forbids it on the
            # panel. The node keeps it on the canvas for graph view.
            _input_spec(fmt["id"], "format", spec, node=fmt),
            _input_spec(fmt["id"], "size_mode", spec, node=fmt),
            _input_spec(fmt["id"], "duration_s", spec, node=fmt),
            _input_spec(describe["id"], "enable", spec, node=describe),
            _input_spec(rewrite["id"], "value", spec, node=rewrite),
            _input_spec(audio["id"], "value", spec, node=audio),
            _input_spec(logline["id"], "value", spec, node=logline),
            _input_spec(seed["id"], "value", spec, node=seed),
            _input_spec(fmt["id"], "width", spec, node=fmt),
            _input_spec(fmt["id"], "height", spec, node=fmt),
        ]
    )
    return specs


def _clip_chain_output_ids(graph: dict) -> list[int]:
    """Four VHS stems, then EZClipConcat, then last-frame SaveImage.

    Args:
        graph: Serialized clip-chain graph.

    Returns:
        Output node ids in App Mode order.
    """
    vhs = [
        node
        for node in graph.get("nodes") or []
        if node.get("type") == "VHS_VideoCombine"
    ]
    vhs.sort(
        key=lambda node: (
            str((node.get("widgets_values") or {}).get("filename_prefix") or "")
            if isinstance(node.get("widgets_values"), dict)
            else ""
        )
    )
    concat = _resolve_node(graph, "EZClipConcat", kind="output")
    saves = [
        node for node in graph.get("nodes") or [] if node.get("type") == "SaveImage"
    ]
    saves.sort(key=lambda node: str((node.get("widgets_values") or [""])[0]))
    return (
        [int(node["id"]) for node in vhs]
        + [int(concat["id"])]
        + [int(node["id"]) for node in saves]
    )


def negative_enhance_reps(graph: Mapping[str, Any]) -> list[dict[str, Any]]:
    """One negative-enhance node per family (lowest id).

    Args:
        graph: Serialized lab graph.

    Returns:
        Representative ``EZNegativePromptEnhance`` nodes.
    """
    reps: dict[str, dict[str, Any]] = {}
    for node in graph.get("nodes") or []:
        if node.get("type") != "EZNegativePromptEnhance":
            continue
        values = node.get("widgets_values") or []
        family = str(values[2] if len(values) > 2 else "klein")
        current = reps.get(family)
        if current is None or int(node["id"]) < int(current["id"]):
            reps[family] = node
    return [reps[key] for key in sorted(reps, key=lambda fam: int(reps[fam]["id"]))]


def infer_suite_inputs(graph: dict, spec: Mapping[str, Any]) -> list[InputSpec]:
    """Creator widgets only: prompt first, no join-shot cards, no latent size except daily."""
    if spec.get("clip_chain_widgets"):
        specs = _clip_chain_input_specs(graph, spec)
        reps = negative_enhance_reps(graph)
        multi = len(reps) > 1
        for node in reps:
            specs.append(
                _input_spec(node["id"], "enhance", spec, node=node, collide=multi)
            )
        return specs
    raw = list(_collect_raw_inputs(graph, spec))
    for node in negative_enhance_reps(graph):
        raw.append((node["id"], "enhance", node))
    counts: Counter[str] = Counter()
    negative_families = 0
    ace_passes = sum(
        1
        for node in graph.get("nodes", [])
        if str(node.get("type") or "") == "EZAceStepPromptEnhance"
    )
    for _nid, name, node in raw:
        if name == "enhance" and str(node.get("type") or "") == "EZNegativePromptEnhance":
            negative_families += 1
            continue
        counts[name] += 1
    inputs: list[InputSpec] = []
    for nid, name, node in raw:
        if name == "enhance" and str(node.get("type") or "") == "EZNegativePromptEnhance":
            collide = negative_families > 1
        else:
            collide = counts[name] > 1
        inputs.append(
            _input_spec(nid, name, spec, node=node, collide=collide,
                        passes=ace_passes)
        )
    quality = _quality_input_specs(graph, spec)
    if quality:
        inputs = quality + [item for item in inputs if _parse_input(item)[1] != "quality"]
    if spec.get("research_widgets") or spec.get("app_forge_widgets"):
        return inputs
    return order_app_inputs(inputs, graph)


def stamp_rewrite_negative(graph: dict[str, Any]) -> bool:
    """Insert one Rewrite negative App widget per negative family.

    Args:
        graph: Serialized lab graph with ``extra.linearData``.

    Returns:
        True when ``linearData.inputs`` changed.
    """
    extra = graph.get("extra") or {}
    linear = extra.get("linearData")
    if not isinstance(linear, dict):
        return False
    inputs = linear.get("inputs")
    if not isinstance(inputs, list):
        return False
    reps = negative_enhance_reps(graph)
    if not reps:
        return False
    neg_ids = {
        int(node["id"])
        for node in graph.get("nodes") or []
        if node.get("type") == "EZNegativePromptEnhance"
    }
    kept: list[Any] = []
    for entry in inputs:
        if (
            isinstance(entry, list)
            and len(entry) >= 2
            and str(entry[1]) == "enhance"
            and int(entry[0]) in neg_ids
        ):
            continue
        kept.append(entry)
    multi = len(reps) > 1
    fresh: list[list[Any]] = []
    for node in reps:
        label = display_label(node, "enhance", collide=multi)
        description = widget_description("enhance", node)
        fresh.append(
            [
                int(node["id"]),
                "enhance",
                {"label": label, "description": description},
            ]
        )
    insert_at = len(kept)
    for index, entry in enumerate(kept):
        if isinstance(entry, list) and len(entry) >= 2 and entry[1] == "enhance":
            insert_at = index + 1
    kept[insert_at:insert_at] = fresh
    if kept == inputs:
        return False
    linear["inputs"] = kept
    return True


def _dangling_enhance_ids(graph: dict[str, Any]) -> list[int]:
    """Ids of desk nodes whose generated text nothing downstream reads.

    A desk App writes no file, so the App panel is the only place the operator
    can read what the run produced. An enhance card whose prompt output feeds a
    CLIP node is an intermediate and stays off the panel; a card whose output
    goes nowhere is the deliverable itself, and listing it is the difference
    between reading the 18 beat cards and reading only the 18 prompts typed
    into them.

    Globals / Arguments: ``graph`` is a parsed Comfy workflow.

    Outputs: node ids, ascending. Returns [] when every card is consumed.

    Returns: list[int]
    """
    return [
        int(node["id"])
        for node in graph.get("nodes") or []
        if node.get("type") in ENHANCE_TYPES
        and not any(
            slot.get("links") or [] for slot in node.get("outputs") or []
        )
    ]


def infer_suite_outputs(graph: dict, spec: Mapping[str, Any] | None = None) -> list[int]:
    spec = spec or {}
    if spec.get("clip_chain_widgets"):
        return _clip_chain_output_ids(graph)
    found = [
        int(node["id"])
        for node in graph.get("nodes") or []
        if node.get("type") in OUTPUT_TYPES
    ]
    if found:
        return found
    if spec.get("research_widgets"):
        return [
            int(node["id"])
            for node in graph.get("nodes") or []
            if node.get("type") == "EZCreativeResearch"
        ]
    if spec.get("app_forge_widgets"):
        return [
            int(node["id"])
            for node in graph.get("nodes") or []
            if node.get("type") == "EZAppForge"
        ]
    if spec.get("forge_widgets") or spec.get("cinema_widgets") or spec.get(
        "audio_widgets"
    ):
        return [
            int(node["id"])
            for node in graph.get("nodes") or []
            if node.get("type") in ENHANCE_TYPES
        ]
    if spec.get("primitive_strings"):
        found = [
            int(node["id"])
            for node in graph.get("nodes") or []
            if node.get("type") == "PrimitiveNode"
        ]
        return sorted(found + _dangling_enhance_ids(graph))
    return []


def apply_lab_completeness_flags(graph: dict) -> dict:
    """Write lab_stub / lab_optional_unwired. Preserve other extra keys."""
    from _wire_model_check import ensure_model_check_node
    from _wire_quality import ensure_quality_node

    ensure_quality_node(graph)
    ensure_model_check_node(graph)
    extra = graph.setdefault("extra", {})
    gid = str((graph.get("extra") or {}).get("lab_rel") or graph.get("id") or "")
    from _lab_ids import rel_id

    gid = rel_id(gid)
    if gid in STUB_IDS:
        extra["lab_stub"] = True
    types = list(OPTIONAL_UNWIRED.get(gid, ()))
    occupancy = (extra.get("lab_app_mode") or {}).get("occupancy")
    if occupancy == "klein" and any(
        n.get("type") == "LoadImage" for n in graph.get("nodes") or []
    ):
        if "LoadImage" not in types:
            types.append("LoadImage")
    if types:
        extra["lab_optional_unwired"] = sorted(set(types))
    return graph


def _lane_for(rel: str) -> str:
    """Browse lane a graph belongs to, read off its own ``_lab``-relative id.

    The folder is the single source of truth: an author cannot stamp a lane
    that disagrees with where the graph actually lives, and moving a graph
    between lanes retargets the sidebar entry with it.

    Args:
        rel: Resolved ``_lab``-relative id, such as ``photos/still-draft``.

    Returns:
        The top-level lane segment, such as ``photos``.

    Raises:
        ValueError: the id has no lane segment.
    """
    lane = rel.split("/", 1)[0]
    if not lane or "/" in lane:
        raise ValueError(f"cannot derive a lane from {rel!r}")
    return lane


def stamp_negative_catalog(graph: dict[str, Any]) -> bool:
    """Write this graph's catalog id onto every negative-enhance node.

    ``EZNegativePromptEnhance`` carries the positives' hidden ``catalog``
    widget as its fourth required key, so it stores the same slot the positive
    Enhance nodes of this graph carry. The normalizer and the node creators
    write the slot themselves; this is the repair path for a graph that still
    reaches the stamp three-wide.

    Args:
        graph: Serialized lab graph (mutated in place).

    Returns:
        True when a node's ``widgets_values`` changed.
    """
    from _wire_prompt_enhance import _as_catalog_slot, _catalog_for_graph

    catalog = _catalog_for_graph(graph)
    changed = False
    for node in graph.get("nodes") or []:
        if node.get("type") != "EZNegativePromptEnhance":
            continue
        values = list(node.get("widgets_values") or [])
        if len(values) < 3:
            continue
        authored = str(values[3]) if len(values) > 3 else ""
        stamped = [*values[:3], _as_catalog_slot(authored, catalog)]
        if stamped != values:
            node["widgets_values"] = stamped
            changed = True
    return changed


def stamp_suite_graph(graph: dict) -> dict:
    """Stamp a known suite graph. No-op when graph id is not in STAMP_SPECS."""
    from _lab_ids import rel_id
    from _wire_model_check import ensure_model_check_node
    from _wire_quality import ensure_quality_node

    ensure_quality_node(graph)
    ensure_model_check_node(graph)
    extra = graph.get("extra") or {}
    key = rel_id(str(extra.get("lab_rel") or graph.get("id") or ""))
    spec = STAMP_SPECS.get(key)
    if spec is None:
        key = str(graph.get("id") or "")
        spec = STAMP_SPECS.get(key)
    if spec is None:
        from _wire_prompt_enhance import apply_enhance_policy, normalize_enhance_widgets

        normalize_enhance_widgets(graph)
        stamp_negative_catalog(graph)
        apply_enhance_policy(graph)
        return apply_lab_completeness_flags(graph)
    outputs = infer_suite_outputs(graph, spec)
    if not outputs:
        raise ValueError(f"missing output node on {graph.get('id')}")
    inputs = infer_suite_inputs(graph, spec)
    if not inputs:
        raise ValueError(f"missing creator input on {graph.get('id')}")
    ensure_occupancy_note(graph, spec["occupancy"])
    stamp_app_mode(
        graph,
        inputs=inputs,
        outputs=outputs,
        lane=_lane_for(key),
        occupancy=spec["occupancy"],
        handoff=spec["handoff"],
        default_view=spec["default_view"],
        enhance_off_identity=spec["enhance_off_identity"],
    )
    from _wire_prompt_enhance import apply_enhance_policy, normalize_enhance_widgets

    normalize_enhance_widgets(graph)
    stamp_negative_catalog(graph)
    apply_enhance_policy(graph)
    return apply_lab_completeness_flags(graph)


def suite_json_paths(root: Any) -> list[Any]:
    """Return existing JSON paths for every STAMP_SPECS id under workflows/_lab."""
    from pathlib import Path

    from _lab_paths import lab_json

    wf = Path(root)
    found: list[Path] = []
    for stem in STAMP_SPECS:
        try:
            found.append(lab_json(stem, root=wf))
        except FileNotFoundError:
            continue
    return found


def stamp_all_suite_files(root: Any | None = None) -> None:
    from pathlib import Path

    from _lab_paths import lab_example_paths

    wf = Path(root) if root is not None else Path(__file__).resolve().parents[2] / "workflows"
    stamped = {p.resolve() for p in suite_json_paths(wf)}
    for path in lab_example_paths(wf if wf.name == "_lab" else wf):
        graph = json.loads(path.read_text(encoding="utf-8"))
        if path.resolve() in stamped:
            stamp_suite_graph(graph)
            label = "stamped"
        else:
            # Builder-owned graphs (3d, dcc) stamp their own handoff chain and
            # carry no STAMP_SPECS row, so the note line is reconciled here from
            # whatever chain the graph already records.
            handoff = (graph.get("extra", {}).get("lab_app_mode") or {}).get("handoff")
            ensure_handoff_note(graph, [str(item) for item in handoff or ()])
            # Builder-owned graphs carry no STAMP_SPECS row, so this is the only
            # place their negative nodes learn the lane the positives already
            # carry. Without it those graphs keep a 3-wide widget array and the
            # goal never resolves.
            stamp_negative_catalog(graph)
            apply_lab_completeness_flags(graph)
            label = "flagged"
        path.write_text(json.dumps(graph, indent=2) + "\n", encoding="utf-8")
        print(f"{label} {path}")


if __name__ == "__main__":
    stamp_all_suite_files()

