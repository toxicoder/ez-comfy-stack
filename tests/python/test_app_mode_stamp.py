"""App Mode stamp helper: lab_app_mode + linearData contracts.

Hermetic: stdlib + in-memory copies of seeded graphs. Does not write workflows.
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest

from _lab_paths import cached_lab_graph_rows, lab_json
from _stamp_app_mode import (
    DEFAULT_WIDGET_DESCRIPTIONS,
    IDENTIFIER_TITLE_RX,
    HIDDEN_APP_WIDGETS,
    STAMP_SPECS,
    display_label,
    format_sets_prefix,
    reads_as_identifier,
    infer_suite_inputs,
    infer_suite_outputs,
    _sampler_panel_node,
    linear_input_node_id,
    stamp_app_mode,
    stamp_negative_catalog,
    suite_json_paths,
    video_format_runs_wan,
    widget_config,
    widget_description,
)

# ComfyUI_frontend v1.49.6 WidgetId: graphId:nodeId:name (three parts).
_FRONTEND_WIDGET_ID = re.compile(r"^[^:]+:[^:]+:[^:]+$")

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str) -> dict:
    return json.loads(lab_json(name).read_text(encoding="utf-8"))


def test_klein_still_draft_stamp_keeps_lab_profile_and_note() -> None:
    graph = _load("photos/still-draft.json")
    profile = graph["extra"]["lab_profile"]
    note = graph["extra"]["lab_note"]
    stamped = stamp_app_mode(
        graph,
        inputs=[
            ("Klein Prompt Enhance", "prompt"),
            ("Klein Prompt Enhance", "style"),
            ("Klein Prompt Enhance", "enhance"),
            ("Format / platform", "format"),
            ("Format / platform", "width"),
            ("Format / platform", "height"),
            ("KSampler", "seed"),
        ],
        outputs=["Save PNG"],
        lane="photos",
        occupancy="klein",
        enhance_off_identity=False,
        handoff=("photos/still-hero", "video/silent/still-to-video-5s"),
    )
    extra = stamped["extra"]
    assert extra["lab_profile"] == profile
    assert extra["lab_note"] == note
    mode = extra["lab_app_mode"]
    assert mode["enabled"] is True
    assert mode["default_view"] == "app"
    assert mode["frontend_min"] == "1.41.13"
    assert mode["lane"] == "photos"
    assert mode["occupancy"] == "klein"
    assert mode["enhance_off_identity"] is False
    assert mode["handoff"] == [
        "photos/still-hero",
        "video/silent/still-to-video-5s",
    ]
    linear = extra["linearData"]
    by_id = {int(n["id"]): n for n in stamped["nodes"]}
    assert linear["inputs"]
    assert linear["outputs"]
    for entry in linear["inputs"]:
        node_id = linear_input_node_id(entry)
        widget_name = entry[1]
        assert isinstance(entry[0], int)
        assert ":" not in str(entry[0])
        assert node_id in by_id
        assert widget_name == entry[1]
    save = next(n for n in stamped["nodes"] if n.get("type") == "SaveImage")
    assert linear["outputs"] == [save["id"]]


def test_wan_video_stamp_resolves_vhs_output() -> None:
    graph = _load("video/silent/still-to-video-5s.json")
    stamped = stamp_app_mode(
        copy.deepcopy(graph),
        inputs=[
            ("Wan Prompt Enhance", "prompt"),
            ("Wan Prompt Enhance", "enhance"),
            ("First frame", "image"),
        ],
        outputs=["VHS_VideoCombine"],
        lane="video",
        occupancy="wan",
    )
    vhs = next(n for n in stamped["nodes"] if n.get("type") == "VHS_VideoCombine")
    assert stamped["extra"]["linearData"]["outputs"] == [vhs["id"]]
    assert stamped["extra"]["lab_app_mode"]["occupancy"] == "wan"
    mag = graph["extra"]["lab_magcache"]
    assert stamped["extra"]["lab_magcache"] == mag


def test_missing_node_stamp_raises() -> None:
    graph = _load("photos/still-draft.json")
    with pytest.raises(ValueError, match="missing"):
        stamp_app_mode(
            graph,
            inputs=[("No Such Node", "prompt")],
            outputs=["Save PNG"],
            lane="photos",
            occupancy="klein",
        )


def test_banned_string_in_label_is_rejected() -> None:
    graph = _load("photos/still-draft.json")
    with pytest.raises(ValueError, match="banned"):
        stamp_app_mode(
            copy.deepcopy(graph),
            inputs=[
                (
                    "Klein Prompt Enhance",
                    "prompt",
                    {"description": "MiniMax H3 is not allowed"},
                )
            ],
            outputs=["Save PNG"],
            lane="photos",
            occupancy="klein",
        )
    with pytest.raises(ValueError, match="banned"):
        stamp_app_mode(
            copy.deepcopy(graph),
            inputs=[("Klein Prompt Enhance", "prompt")],
            outputs=["Save PNG"],
            lane="photos",
            occupancy="klein",
            handoff=("klein-9b-lab-example",),
        )


def _widget_names(graph: dict) -> list[str]:
    key = str((graph.get("extra") or {}).get("lab_rel") or graph["id"])
    spec = STAMP_SPECS[key]
    return [entry[1] for entry in infer_suite_inputs(graph, spec)]


def test_still_draft_app_inputs_are_prompt_first_with_format() -> None:
    names = _widget_names(_load("photos/still-draft.json"))
    assert names[:9] == [
        "quality",
        "sample",
        "prompt",
        "format",
        "size_mode",
        "upscale",
        "enable",
        "style",
        "enhance",
    ]
    assert "width" in names
    assert "height" in names
    assert "batch_size" in names
    assert names.index("seed") > names.index("enhance")
    assert "look" not in names
    assert "shot" not in names
    assert "unet_name" not in names


def test_image_studio_exposes_mode_look_size_and_unet() -> None:
    names = _widget_names(_load("photos/image-studio.json"))
    assert names[:11] == [
        "iterate",
        "run_summary",
        "quality",
        "sample",
        "prompt",
        "format",
        "size_mode",
        "upscale",
        "enable",
        "category",
        "mode",
    ]
    assert "look" in names
    assert "filename" in names
    assert "unet_name" not in names
    assert names.index("category") < names.index("mode")
    assert names.index("mode") < names.index("style")


def test_still_studio_exposes_format_look_and_size() -> None:
    names = _widget_names(_load("photos/still-studio.json"))
    assert names[:11] == [
        "quality",
        "sample",
        "prompt",
        "format",
        "size_mode",
        "upscale",
        "enable",
        "style",
        "enhance",
        "enhance",
        "look",
    ]
    assert "seed" in names
    assert "width" in names
    assert "height" in names
    assert "batch_size" in names
    assert "unet_name" not in names
    assert "steps" in names
    assert "cfg" in names
    assert names.index("look") < names.index("seed")


def test_no_app_panel_carries_a_loader_row() -> None:
    """No App row offers a weight, encoder, or VAE picked off disk.

    A Detail rung does write ``unet_name``, ``clip_name``, the CLIPLoader
    ``type`` widget, and ``vae_name``, so those four are the rows most tempting
    to surface. They stay off the panel: each combo lists every file in the
    models dir, so one App would let an operator point one family's graph at
    another family's weight and meet a CLIP-type or VAE mismatch at Queue. The
    Detail caption names the weights the rung selects, and that is the surface
    this stack ships for the swap.
    """
    loaders = ("unet_name", "clip_name", "type", "vae_name")
    checked = 0
    for rel, _path, graph in cached_lab_graph_rows():
        if rel not in STAMP_SPECS:
            continue
        if not any(
            node.get("type") in ("UNETLoader", "CLIPLoader", "VAELoader")
            for node in graph.get("nodes") or []
        ):
            continue
        checked += 1
        names = _widget_names(graph)
        for widget in loaders:
            assert widget not in names, (rel, widget)
    assert checked >= 100, checked


def test_the_sampler_rows_name_what_the_run_walks_with() -> None:
    """Steps and CFG have the Detail caption; these three have nothing.

    Queue sends sampler, scheduler and denoise on every Run, and no row carried
    them, so 1552 KSampler nodes showed the operator none of the three.
    """
    names = _widget_names(_load("photos/still-draft.json"))
    for widget in ("sampler_name", "scheduler", "denoise"):
        assert widget in names, widget
    assert names.index("seed") < names.index("sampler_name")


def test_a_two_stage_graph_keeps_its_sampler_rows() -> None:
    """``KSamplerAdvanced`` renames seed and stores no denoise widget.

    The pass keyed on the node type ``KSampler`` alone, so a graph built from
    two advanced stages dropped the seed, sampler and scheduler rows the panel
    carried on the single sampler it replaced.
    """
    names = _widget_names(_load("labs/opt-in/still-to-video-a14b.json"))
    for widget in ("noise_seed", "sampler_name", "scheduler"):
        assert widget in names, widget
    assert "denoise" not in names
    assert "seed" not in names


def test_sampler_panel_row_binds_to_the_stage_that_adds_noise() -> None:
    """A stage with ``add_noise`` disabled ignores its seed widget.

    Binding the row to that stage hands the operator a Seed control that moves
    nothing on the Run, so the noise-adding stage wins.
    """
    panel = _sampler_panel_node(_load("labs/opt-in/still-to-video-a14b.json"))
    assert panel is not None
    assert panel["type"] == "KSamplerAdvanced"
    assert str(panel["widgets_values"][0]).lower() == "enable"


def test_a_sampler_with_no_widget_values_does_not_raise() -> None:
    """An unpopulated ``widgets_values`` list used to raise IndexError.

    The pass read ``widgets_values[0]`` for ``add_noise`` before proving the
    list existed, so one advanced stage carrying no values - or carrying the
    key at all - crashed the stamp pass instead of binding a row.
    """
    shapes = (
        {"type": "KSamplerAdvanced", "widgets_values": []},
        {"type": "KSamplerAdvanced"},
        {"type": "KSamplerAdvanced", "widgets_values": None},
    )
    for node in shapes:
        panel = _sampler_panel_node({"nodes": [node]})
        assert panel is not None
        assert panel is node
        assert panel["type"] == "KSamplerAdvanced"


def test_a_disabled_stage_yields_to_the_plain_sampler() -> None:
    """The fallback used to bind the stage the pass exists to skip.

    ``samplers[0]`` handed the Seed row to a stage with ``add_noise`` disabled
    whenever the noise-adding stage sat second in graph order.
    """
    disabled = {"type": "KSamplerAdvanced", "widgets_values": ["disable"]}
    plain = {"type": "KSampler", "widgets_values": [7, 20, 3.5]}
    assert _sampler_panel_node({"nodes": [disabled, plain]}) is plain
    assert _sampler_panel_node({"nodes": [plain, disabled]}) is plain


def test_no_app_spec_exposes_a_loader_widget() -> None:
    # A loader combo lists every weight on disk, so an App that showed it could
    # point one graph at another stack's weights. Quality is the swap.
    for rel in ("photos/still-daily", "photos/still-studio", "photos/image-studio"):
        assert rel in STAMP_SPECS, rel
    for rel, spec in STAMP_SPECS.items():
        assert not spec.get("expose_unet"), rel


def test_daily_still_exposes_sampler_and_size_after_prompt() -> None:
    names = _widget_names(_load("photos/still-daily.json"))
    assert names[0] == "quality"
    assert names[1] == "sample"
    assert names[2] == "prompt"
    assert names.index("prompt") < names.index("seed")
    assert names.index("style") < names.index("enhance")
    assert "width" in names
    assert "height" in names
    assert "unet_name" not in names
    assert "steps" in names
    assert "cfg" in names


def test_dream_house_hides_join_shots_and_keeps_one_prompt() -> None:
    names = _widget_names(_load("photos/dream-house.json"))
    assert names.count("prompt") == 1
    assert names[0] == "quality"
    assert names[1] == "sample"
    assert names[2] == "prompt"
    for hidden in HIDDEN_APP_WIDGETS:
        assert hidden not in names
    assert "format" in names
    assert "width" in names
    assert "look" not in names


def test_dream_house_clay_hides_images_and_keeps_one_prompt() -> None:
    names = _widget_names(_load("photos/dream-house-clay.json"))
    assert names.count("prompt") == 1
    assert names[0] == "quality"
    assert names[1] == "sample"
    assert names[2] == "prompt"
    assert "image" not in names
    for hidden in HIDDEN_APP_WIDGETS:
        assert hidden not in names


def test_beat_sheet_exposes_only_shot_cards() -> None:
    names = _widget_names(_load("labs/assist/beat-sheet.json"))
    assert names[0] == "sample"
    assert names[1] == "prompt"
    assert names.count("value") == 21


def test_research_chat_exposes_message_mode_search() -> None:
    names = _widget_names(_load("labs/assist/research-chat.json"))
    assert names == [
        "sample",
        "prompt",
        "mode",
        "web_search",
        "subagents",
        "history",
    ]
    labels = _labels(_load("labs/assist/research-chat.json"))
    assert labels[0] == "Sample prompt"
    assert labels[1] == "Message"
    assert "Web search" in labels
    assert len(labels) == len(set(labels)), labels


def test_cinema_rack_exposes_subject_and_axes() -> None:
    names = _widget_names(_load("labs/assist/cinema-rack.json"))
    assert names[0] == "subject"
    assert names[1] == "recipe"
    assert "recipe" in names
    assert "camera_movement" in names
    assert names.count("style") == 3
    assert names.count("enhance") == 3
    labels = _labels(_load("labs/assist/cinema-rack.json"))
    assert labels[0] == "Subject"
    assert "Camera move" in labels
    assert len(labels) == len(set(labels)), labels


def test_audio_rack_exposes_brief_and_axes() -> None:
    names = _widget_names(_load("labs/assist/audio-rack.json"))
    assert names[0] == "brief"
    assert "recipe" in names
    assert "genre_style" in names
    assert names.count("enhance") == 2
    labels = _labels(_load("labs/assist/audio-rack.json"))
    assert labels[0] == "Brief"
    assert "Tempo" in labels
    assert "Rewrite vocal" in labels
    assert "Rewrite instrumental" in labels
    assert len(labels) == len(set(labels)), labels


def test_prompt_forge_keeps_three_family_prompts_first() -> None:
    names = _widget_names(_load("labs/assist/prompt-forge.json"))
    assert names[:3] == ["sample", "prompt", "value"]
    assert names.count("prompt") == 1
    assert names.count("style") == 6
    assert names.count("enhance") == 6
    assert names.count("audio_notes") == 2
    assert "mode" not in names
    assert "duration_hint" not in names


def test_widget_help_text_has_no_banned_models() -> None:
    blob = json.dumps(DEFAULT_WIDGET_DESCRIPTIONS)
    for needle in ("MiniMax", "klein-9b", "FLUX.2-dev", "Seedance", "Kling"):
        assert needle not in blob


def _labels(graph: dict) -> list[str]:
    key = str((graph.get("extra") or {}).get("lab_rel") or graph["id"])
    spec = STAMP_SPECS[key]
    labels: list[str] = []
    for entry in infer_suite_inputs(graph, spec):
        name = entry[1]
        config = entry[2] if len(entry) > 2 else {}
        labels.append((config or {}).get("label") or name)
    return labels


def test_unwired_or_bypassed_loadimage_is_not_an_app_input() -> None:
    hero = _widget_names(_load("photos/still-hero.json"))
    assert "image" not in hero
    thumb = _widget_names(_load("photos/thumbnail.json"))
    assert "image" not in thumb
    t2v = _widget_names(_load("video/silent/text-to-video-5s.json"))
    assert "image" not in t2v
    flf = _widget_names(_load("video/silent/first-last-5s.json"))
    assert flf.count("image") == 1
    vace = _widget_names(_load("video/silent/vace-join.json"))
    assert vace.count("image") == 1


def test_wired_edit_and_i2v_keep_image() -> None:
    tweak = _widget_names(_load("photos/character-tweak.json"))
    assert "image" in tweak
    swap = _widget_names(_load("photos/text-swap.json"))
    assert "image" in swap
    assert "style" not in swap
    i2v = _widget_names(_load("video/silent/still-to-video-5s.json"))
    assert "image" in i2v
    clay = _widget_names(_load("guides/clay-hero.json"))
    assert "image" in clay


def test_required_loadimage_is_first_app_widget() -> None:
    talking = _load("video/av/talking-head.json")
    assert _widget_names(talking)[0] == "image"
    assert _labels(talking)[0] == "Klein identity still"
    assert _widget_names(_load("photos/character-tweak.json"))[0] == "image"
    assert _widget_names(_load("photos/text-swap.json"))[0] == "image"
    assert _widget_names(_load("video/silent/still-to-video-5s.json"))[0] == "image"
    assert _widget_names(_load("guides/clay-hero.json"))[0] == "image"
    flf = _widget_names(_load("video/av/first-last-8s.json"))
    assert flf[0] == "image"
    assert flf[1] == "image"
    still = _widget_names(_load("photos/still-draft.json"))
    assert still[0] == "quality"
    studio = _widget_names(_load("photos/image-studio.json"))
    assert studio[:3] == ["iterate", "run_summary", "quality"]
    assert "image" not in studio


def test_shipped_required_image_is_first_linear_input() -> None:
    for path in suite_json_paths(ROOT / "workflows"):
        graph = json.loads(path.read_text(encoding="utf-8"))
        names = [
            entry[1]
            for entry in (graph.get("extra") or {})
            .get("linearData", {})
            .get("inputs")
            or []
        ]
        if "image" in names:
            assert names[0] == "image", path


def test_dub_render_speed_help_is_fit_ceiling_not_kokoro() -> None:
    node = {"type": "EZDubRender"}
    text = widget_description("speed", node) or ""
    assert "1.25" in text
    assert "Fit ceiling" in text
    assert "Kokoro" not in text
    assert widget_description("speed") == DEFAULT_WIDGET_DESCRIPTIONS["speed"]


def test_text_swap_prompt_help_allows_missing_node() -> None:
    assert widget_description("prompt") == DEFAULT_WIDGET_DESCRIPTIONS["prompt"]
    assert display_label(None, "prompt") == "Prompt"
    enh = next(
        node
        for node in _load("photos/text-swap.json")["nodes"]
        if node.get("type") == "EZKleinPromptEnhance"
    )
    help_text = widget_description("prompt", enh) or ""
    assert "Replacement lettering" in help_text
    assert display_label(enh, "prompt") == "New lettering"


def test_flavor_row_names_what_each_rack_actually_picks() -> None:
    """One widget name, three meanings, so the stamp follows the class.

    ``flavor`` is the model a prompt is written for on the Cinema Rack, the
    kind of track on the Audio Rack, and the script shape on the Podcast
    writer. A single generic word tells the operator nothing on two of the
    three, and the chrome's class-scoped table cannot save it: a stamped label
    outranks that table.
    """
    assert display_label({"type": "EZCinemaRack"}, "flavor") == "Prompt model"
    assert display_label({"type": "EZAudioRack"}, "flavor") == "Track type"
    assert display_label({"type": "EZPodcastScript"}, "flavor") == "Script format"
    assert display_label({"type": "EZImageFormat"}, "flavor") == "Flavor"
    assert display_label(None, "flavor") == "Flavor"


def test_shipped_rack_flavor_rows_carry_the_class_word() -> None:
    """The two racks that surface ``flavor`` ship their own word for it."""
    expected = {
        "labs/assist/cinema-rack.json": "Prompt model",
        "labs/assist/audio-rack.json": "Track type",
    }
    for rel, label in expected.items():
        graph = _load(rel)
        rows = [
            entry
            for entry in ((graph.get("extra") or {}).get("linearData") or {}).get(
                "inputs"
            )
            or []
            if isinstance(entry, list) and len(entry) > 2 and entry[1] == "flavor"
        ]
        assert len(rows) == 1, rel
        assert rows[0][2].get("label") == label, rel


def test_background_swap_prompt_help_and_describe_default() -> None:
    graph = _load("photos/background-swap.json")
    enh = next(
        node
        for node in graph["nodes"]
        if node.get("type") == "EZKleinPromptEnhance"
    )
    help_text = widget_description("prompt", enh) or ""
    assert "entire environment" in help_text
    assert "Named samples skip" in help_text
    desc = next(
        node for node in graph["nodes"] if node.get("type") == "EZImageDescribe"
    )
    enable = widget_description("enable", desc) or ""
    assert enable.startswith("On:")
    assert "Off (default)" in enable
    off = widget_description("enable") or ""
    assert "Off (default)" in off


def test_ltx_showcase_app_widgets() -> None:
    flf = _load("video/av/first-last-8s.json")
    names = _widget_names(flf)
    labels = _labels(flf)
    assert names.count("image") == 2
    assert "First frame" in labels
    assert "Last frame" in labels
    a2v = _load("video/av/audio-to-video-8s.json")
    assert "audio" in _widget_names(a2v)
    assert any("audio" in label.lower() for label in _labels(a2v))


def test_i2v_hides_style_t2v_keeps_it() -> None:
    i2v = _widget_names(_load("video/silent/still-to-video-5s.json"))
    assert "style" not in i2v
    ltx_i2v = _widget_names(_load("video/av/still-to-video-8s.json"))
    assert "style" not in ltx_i2v
    t2v = _widget_names(_load("video/silent/text-to-video-5s.json"))
    assert "style" in t2v
    ltx_t2v = _widget_names(_load("video/av/text-to-video-8s.json"))
    assert "style" in ltx_t2v
    still = _widget_names(_load("photos/still-draft.json"))
    assert "style" in still
    assert still[0] == "quality"
    assert still[1] == "sample"
    assert still[2] == "prompt"


def test_prompt_forge_keeps_style_on_i2v_family_encoders() -> None:
    names = _widget_names(_load("labs/assist/prompt-forge.json"))
    assert names.count("style") == 6
    labels = _labels(_load("labs/assist/prompt-forge.json"))
    assert labels[0] == "Sample prompt"
    assert "Prompt" in labels
    assert "Context" in labels
    assert "Klein prompt" not in labels
    assert any("style" in label.lower() for label in labels)
    assert len(labels) == len(set(labels)), labels


def test_beat_sheet_labels_are_node_titles() -> None:
    graph = _load("labs/assist/beat-sheet.json")
    labels = _labels(graph)
    assert labels[0] == "Sample prompt"
    titles = [
        n.get("title")
        for n in graph["nodes"]
        if n.get("type") == "PrimitiveNode"
    ]
    for title in titles:
        assert title in labels
    assert "Sample prompt" in labels
    assert "Logline" in labels


def test_music_exposes_duration_and_vocal_mode() -> None:
    names = _widget_names(_load("audio/music/rap-draft.json"))
    assert names[0] == "quality"
    assert names[1] == "sample"
    assert "tags" in names
    assert "lyrics" in names
    assert "seconds" in names
    assert "mode" in names
    assert names.index("enhance") < names.index("seconds")
    labels = _labels(_load("audio/music/rap-draft.json"))
    assert "Duration (seconds)" in labels
    assert "Vocal / instrumental" in labels


def test_podcast_exposes_voices_and_hides_refs_and_bed_lyrics() -> None:
    names = _widget_names(_load("audio/podcast/two-host-episode.json"))
    assert "prompt" in names
    assert "tags" in names
    assert "seconds" in names
    assert "speaker_a_voice" in names
    assert "speaker_b_voice" in names
    assert "speed" in names
    assert "lyrics" not in names
    assert "backend" not in names
    assert "speaker_a_ref" not in names
    labels = _labels(_load("audio/podcast/two-host-episode.json"))
    assert "Script" in labels
    assert "Bed tags" in labels
    assert "Rewrite script" in labels
    assert "Rewrite bed" in labels
    assert len(labels) == len(set(labels)), labels
    radio = _widget_names(_load("audio/podcast/radio-drama.json"))
    assert radio.count("tags") == 2
    assert radio.count("seconds") == 2
    assert "announcer_voice" in radio
    assert "include_announcer" in radio
    assert "lyrics" not in radio
    radio_labels = _labels(_load("audio/podcast/radio-drama.json"))
    assert "Sting tags" in radio_labels
    assert "Bed tags" in radio_labels
    assert len(radio_labels) == len(set(radio_labels)), radio_labels


def test_widget_config_carries_label_and_prompt_height() -> None:
    cfg = widget_config("prompt")
    assert cfg is not None
    assert cfg["label"] == "Prompt"
    assert cfg["height"] == 140
    assert "description" in cfg


def _frontend_1496_keeps_input(stored_id: object, node_ids: set[int]) -> bool:
    """Keep/drop rule from ComfyUI_frontend v1.49.6 upgradeAndValidateInput.

    Three-part WidgetIds resolve by nodeId. A string that contains ':' but is
    not a WidgetId is treated as a subgraph locator and dropped when
    getNodeById('11:prompt') fails. Integer (or digit-string) node ids upgrade
    via getNodeById + widget name.
    """
    if isinstance(stored_id, str) and _FRONTEND_WIDGET_ID.match(stored_id):
        node_part = stored_id.split(":")[1]
        return node_part.lstrip("-").isdigit() and int(node_part) in node_ids
    if isinstance(stored_id, str) and ":" in stored_id:
        return False
    if isinstance(stored_id, bool) or stored_id is None:
        return False
    if isinstance(stored_id, int):
        return stored_id in node_ids
    if isinstance(stored_id, str) and stored_id.lstrip("-").isdigit():
        return int(stored_id) in node_ids
    return False


def test_linear_input_node_id_accepts_int_and_rejects_colon_join() -> None:
    assert linear_input_node_id([11, "prompt"]) == 11
    assert linear_input_node_id(["7", "seed"]) == 7
    with pytest.raises(ValueError, match="legacy"):
        linear_input_node_id(["11:prompt", "prompt"])
    with pytest.raises(ValueError, match="invalid"):
        linear_input_node_id([True, "prompt"])
    with pytest.raises(ValueError, match="invalid"):
        linear_input_node_id([])


def test_frontend_1496_drops_two_part_widget_ids() -> None:
    graph = _load("photos/still-draft.json")
    node_ids = {int(n["id"]) for n in graph["nodes"]}
    enhance = next(
        n for n in graph["nodes"] if n.get("type") == "EZKleinPromptEnhance"
    )
    nid = int(enhance["id"])
    assert _frontend_1496_keeps_input(f"{nid}:prompt", node_ids) is False
    assert _frontend_1496_keeps_input(nid, node_ids) is True
    assert _frontend_1496_keeps_input(str(nid), node_ids) is True


def test_stamped_inputs_survive_frontend_1496_prune() -> None:
    graph = copy.deepcopy(_load("photos/still-draft.json"))
    stamped = stamp_app_mode(
        graph,
        inputs=[
            ("Klein Prompt Enhance", "prompt"),
            ("Klein Prompt Enhance", "style"),
            ("Klein Prompt Enhance", "enhance"),
            ("KSampler", "seed"),
        ],
        outputs=["Save PNG"],
        lane="photos",
        occupancy="klein",
    )
    node_ids = {int(n["id"]) for n in stamped["nodes"]}
    inputs = stamped["extra"]["linearData"]["inputs"]
    kept = [
        entry for entry in inputs if _frontend_1496_keeps_input(entry[0], node_ids)
    ]
    assert [entry[1] for entry in kept] == ["prompt", "style", "enhance", "seed"]
    assert kept == inputs


def test_shipped_suite_inputs_survive_frontend_1496_prune() -> None:
    for path in suite_json_paths(ROOT / "workflows"):
        graph = json.loads(path.read_text(encoding="utf-8"))
        node_ids = {int(n["id"]) for n in graph["nodes"]}
        inputs = (graph.get("extra") or {}).get("linearData", {}).get("inputs") or []
        assert inputs, path.name
        kept = [
            entry
            for entry in inputs
            if _frontend_1496_keeps_input(entry[0], node_ids)
        ]
        assert kept == inputs, path.name
        for entry in inputs:
            assert linear_input_node_id(entry) in node_ids, (path.name, entry[0])


def _canvas_node(**overrides: object) -> dict[str, Any]:
    """Return an ``EZImageFormat`` row with room to vary one socket.

    Args:
        **overrides: Fields to replace on the row, such as ``outputs``.

    Returns:
        A node dict the stamp helpers accept.
    """
    node: dict[str, Any] = {
        "id": 20,
        "type": "EZImageFormat",
        "title": "Format / platform",
        "widgets_values": ["16:9 mid (1024x576)", "none", 1024, 576, 1, "Force format"],
        "inputs": [],
        "outputs": [
            {"name": name, "type": typ, "links": None}
            for name, typ in (
                ("width", "INT"),
                ("height", "INT"),
                ("batch", "INT"),
                ("hint", "STRING"),
                ("prefix", "STRING"),
                ("context", "STRING"),
            )
        ],
    }
    node.update(overrides)
    return node


def _video_node(family: str) -> dict[str, Any]:
    """Return an ``EZVideoFormat`` row authored on one motion family.

    Args:
        family: Value for the family combo, such as ``Wan 5B``.

    Returns:
        A node dict the stamp helpers accept.
    """
    return {
        "id": 21,
        "type": "EZVideoFormat",
        "title": "Format / platform",
        "widgets_values": [family, "16:9 YouTube (1280x704)", 1280, 704, "Force format", 8],
        "inputs": [],
        "outputs": [],
    }


def test_the_prefix_promise_needs_a_wired_prefix_socket() -> None:
    """Only a canvas whose prefix output drives a save may promise the move."""
    wired = _canvas_node(
        outputs=[
            {"name": "prefix", "type": "STRING", "links": [12]},
        ]
    )
    assert format_sets_prefix(wired) is True
    assert format_sets_prefix(_canvas_node()) is False
    assert format_sets_prefix(None) is False

    promises = "save prefix"
    assert promises in str(widget_description("format", _canvas_node(outputs=[{"name": "prefix", "type": "STRING", "links": [12]}])))
    honest = str(widget_description("format", _canvas_node()))
    assert promises not in honest
    assert "keeps the folder this App saves to" in honest


def test_the_duration_row_names_the_family_that_ignores_it() -> None:
    """A Wan App says its Duration row is inert instead of implying length."""
    assert video_format_runs_wan(_video_node("Wan 5B")) is True
    assert video_format_runs_wan(_video_node("LTX-2.5")) is False
    assert video_format_runs_wan(None) is False

    wan_copy = str(widget_description("duration_s", _video_node("Wan 5B")))
    assert "ignores this widget" in wan_copy
    ltx_copy = str(widget_description("duration_s", _video_node("LTX-2.5")))
    assert "ignores this widget" not in ltx_copy
    assert "1+8n" in ltx_copy


def test_the_dub_rewrite_row_reads_as_english() -> None:
    """The dub script's Rewrite row explains itself to an operator."""
    copy_text = str(
        widget_description(
            "enhance", {"type": "EZDubScript", "widgets_values": ["{}", True]}
        )
    )
    for jargon in ("ASR", "GGUF", "diarize"):
        assert jargon not in copy_text, jargon
    assert "transcribe" in copy_text


def _desk_card(nid: int, links: list[int] | None) -> dict[str, Any]:
    """One EZLTXPromptEnhance whose prompt output carries ``links``."""
    return {
        "id": nid,
        "type": "EZLTXPromptEnhance",
        "inputs": [],
        "outputs": [{"name": "prompt", "type": "STRING", "links": list(links or [])}],
    }


def test_a_desk_card_nothing_reads_is_a_deliverable() -> None:
    """An unconsumed enhance card is the run's only readable result."""
    graph = {
        "nodes": [
            {"id": 3, "type": "PrimitiveNode", "inputs": [], "outputs": []},
            {"id": 5, "type": "PrimitiveNode", "inputs": [], "outputs": []},
            _desk_card(4, []),
            _desk_card(6, [99]),
        ]
    }
    assert infer_suite_outputs(graph, {"primitive_strings": True}) == [3, 4, 5]


def test_the_beat_sheet_panel_shows_the_beat_cards() -> None:
    """Every beat card the desk generates reaches the App output list."""
    graph = _load("labs/assist/beat-sheet.json")
    outputs = set(graph["extra"]["linearData"]["outputs"])
    cards = [
        int(node["id"])
        for node in graph["nodes"]
        if node.get("type") == "EZLTXPromptEnhance"
        and not any(slot.get("links") or [] for slot in node.get("outputs") or [])
    ]
    assert len(cards) == 18, cards
    missing = [nid for nid in cards if nid not in outputs]
    assert not missing, f"beat cards absent from the panel: {missing}"


def test_the_five_image_prep_and_3d_apps_label_every_row() -> None:
    """Each App row these five graphs surface carries its own wording.

    A row stamped with only ``(nodeId, widgetName)`` falls back to the chrome's
    generic table and prints the bare snake_case widget name, so every entry
    the builders author here carries a label and a description.
    """
    for name in (
        "3d/still-to-mesh.json",
        "3d/trellis2.json",
        "photos/background-removal.json",
        "photos/cutout.json",
        "photos/multi-view.json",
    ):
        rows = _load(name)["extra"]["linearData"]["inputs"]
        assert rows, name
        for entry in rows:
            where = (name, entry)
            assert len(entry) > 2, where
            config = entry[2]
            assert isinstance(config, dict), where
            label = str(config.get("label") or "").strip()
            description = str(config.get("description") or "").strip()
            assert label and label.isascii(), where
            assert "_" not in label, where
            assert description and description.isascii(), where


#: A widget filename inside a label is the one place an underscore earns its
#: keep: it names the file the operator is meant to drop into ``input/``.
_FILENAME_TOKEN_RX = re.compile(r"[A-Za-z0-9_.=*-]*_[A-Za-z0-9_.=*-]*\.[A-Za-z0-9]+")


def test_reads_as_identifier_sorts_titles_a_person_could_have_typed() -> None:
    """The guard separates an internal name from a label an operator reads."""
    assert reads_as_identifier("ez_edm_prompt")
    assert reads_as_identifier("ez_dub_ingest")
    assert reads_as_identifier("Dub_Ingest")
    assert reads_as_identifier("foo__bar")
    assert not reads_as_identifier("EDM prompt")
    assert not reads_as_identifier("Podcast bed enhance")
    assert not reads_as_identifier("Rap prompt")
    assert not reads_as_identifier("")
    assert not reads_as_identifier("sampler")


def test_display_label_drops_an_identifier_title_before_naming_a_row() -> None:
    """A slug node title never reaches the App Mode panel.

    The builders once titled the ACE enhancer ``ez_edm_prompt``, which made the
    panel read ``ez_edm_prompt - Tags``. The title has to fall away so the
    row keeps the table's own wording.
    """
    enhancer = {"type": "EZAceStepPromptEnhance", "title": "ez_edm_prompt"}
    # One pass, so nothing to number against: the row keeps the plain wording
    # even when a sibling node shares the widget name and collide is on.
    assert display_label(enhancer, "sample", collide=True) == "Sample prompt"
    assert display_label(enhancer, "mode", collide=True) == "Vocal / instrumental"
    assert display_label(enhancer, "tags", collide=True) == "Tags"
    assert display_label(enhancer, "tags") == "Tags"
    # A widget the enhancer branch does not know still gets the generic table.
    assert display_label(enhancer, "bpm", collide=True) == "Bpm"
    # A multi-pass take numbers its un-numbered enhancer as the first pass.
    assert display_label(enhancer, "tags", collide=True, passes=4) == "Pass 1 tags"
    assert (
        display_label(enhancer, "mode", collide=True, passes=4)
        == "Pass 1 vocal / instrumental"
    )
    assert display_label(enhancer, "lyrics", collide=True, passes=4) == "Pass 1 lyrics"
    assert display_label(enhancer, "enhance", collide=True, passes=4) == "Rewrite pass 1"
    assert display_label(enhancer, "sample", collide=True, passes=4) == "Pass 1 sample"
    # A title a person typed still wins, numbered sibling included.
    typed = {"type": "EZAceStepPromptEnhance", "title": "EDM prompt pass 3"}
    assert display_label(typed, "tags", collide=True, passes=4) == "Pass 3 tags"


def test_no_lab_graph_prints_an_internal_name() -> None:
    """Canvas titles and App rows stay in words an operator can act on.

    A graph authored by a builder can carry the slug that names it in code.
    Left on a node title it prints on the canvas, and left in an App row label
    it prints where the panel should be asking a question, so neither is
    allowed anywhere in the shipped corpus.
    """
    rows = cached_lab_graph_rows()
    assert len(rows) >= 700, "the corpus sweep read almost nothing"
    graph_ids = {
        str((g.get("extra") or {}).get("lab_rel") or rel) for rel, _path, g in rows
    }
    assert len(graph_ids) >= 700, "the corpus sweep read duplicate graphs"
    checked_rows = 0
    for rel, _path, graph in rows:
        nodes = {int(n["id"]): n for n in graph.get("nodes", []) if "id" in n}
        for node in graph.get("nodes", []):
            title = str(node.get("title") or "").strip()
            on_canvas = (rel, node.get("id"), title)
            assert not IDENTIFIER_TITLE_RX.match(title), on_canvas
            assert not title.lower().startswith(("ez_", "ez-")), on_canvas
        entries = ((graph.get("extra") or {}).get("linearData", {}) or {}).get(
            "inputs"
        ) or []
        seen_labels: list[str] = []
        for entry in entries:
            node = nodes.get(int(entry[0]))
            assert node is not None, (rel, entry)
            # A row that ships no config prints whatever the chrome guesses, so
            # every authored row carries its own wording.
            assert len(entry) > 2, (rel, entry)
            config = entry[2]
            assert isinstance(config, dict), (rel, entry)
            label = str(config.get("label") or "").strip()
            assert label, (rel, node.get("id"), entry[1])
            checked_rows += 1
            on_panel = (rel, node.get("id"), entry[1], label)
            assert not IDENTIFIER_TITLE_RX.match(label), on_panel
            assert label != str(entry[1]), on_panel
            assert "_" not in _FILENAME_TOKEN_RX.sub("", label), on_panel
            seen_labels.append(label.lower())
        assert len(set(seen_labels)) == len(seen_labels), (
            rel,
            [lab for lab in seen_labels if seen_labels.count(lab) > 1],
        )
    assert checked_rows >= 9000, "the corpus sweep read almost no labelled rows"

def test_shipped_app_rows_are_what_the_stamper_derives() -> None:
    """Every labelled row on disk is the row ``infer_suite_inputs`` produces.

    The graphs are authored by the stamper, so a rule change in
    ``display_label`` that the shipped JSON has not caught up with reads green
    here and rewrites the graph the next time a builder runs. Comparing the two
    is the only way the panel wording is pinned rather than assumed.
    """
    compared = 0
    for rel, _path, graph in cached_lab_graph_rows():
        spec = STAMP_SPECS.get(rel)
        if spec is None:
            continue
        shipped = {
            (int(entry[0]), str(entry[1])): str(
                ((entry[2] if len(entry) > 2 else {}) or {}).get("label") or ""
            )
            for entry in (graph.get("extra") or {}).get("linearData", {}).get(
                "inputs"
            )
            or []
        }
        for derived in infer_suite_inputs(graph, spec):
            widget = str(derived[1])
            want = str(
                ((derived[2] if len(derived) > 2 else {}) or {}).get("label") or ""
            )
            got = shipped.get((int(derived[0]), widget))
            assert got == want, (rel, derived[0], widget, got, want)
            compared += 1
    assert compared >= 9000, f"the label comparison read only {compared} rows"


def test_negative_enhance_carries_the_graph_catalog_slot() -> None:
    """The fourth widget is the catalog id the positives of this graph carry."""
    nodes: list[dict[str, object]] = [
        {
            "id": 7,
            "type": "EZNegativePromptEnhance",
            "widgets_values": ["muddy textures", True, "klein"],
        },
        {
            "id": 9,
            "type": "EZNegativePromptEnhance",
            "widgets_values": ["oversharpen halos", False, "wan"],
        },
        {"id": 11, "type": "KSampler", "widgets_values": [1, "fixed", 20]},
    ]
    graph: dict[str, object] = {
        "id": "photos/hook-still",
        "nodes": nodes,
        "extra": {"lab_rel": "photos/hook-still"},
    }
    assert stamp_negative_catalog(graph) is True
    for node in nodes:
        if node["type"] != "EZNegativePromptEnhance":
            assert node["widgets_values"] == [1, "fixed", 20]
            continue
        values = node["widgets_values"]
        assert isinstance(values, list)
        assert len(values) == 4, values
        assert values[3] == "photos/hook-still", values
