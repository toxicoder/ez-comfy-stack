"""ez_* pack encyclopedia rows (podcast, dub, film, DCC, NVIDIA lab).

Helpers and combo catalogs live in :mod:`workflow_nodes_lib`.
"""

from __future__ import annotations


from workflow_nodes_lib import NodeSpecs, _n, _s, _w

def pack_nodes() -> NodeSpecs:
    """Podcast, dub, film, DCC, research, quality, forge, NVIDIA lab.

    Returns:
        Node specs keyed by type.
    """
    nodes: NodeSpecs = {}
    nodes["EZPodcastScript"] = _n(
        "Podcast Script",
        "Draft Speaker A/B (and Announcer) lines via the on-box GGUF.",
        origin="ez_podcast",
        sockets=[_s("script", "STRING", "out", "Labeled script for TTS.")],
        widgets=[
            _w("sample", index=0, typ="COMBO", rng="custom", desc="Sample or Custom.", gen="Custom keeps authored turns."),
            _w("prompt", index=1, desc="Speaker A/B script.", gen="Keep hosts original. No celebrity refs."),
            _w("enhance", index=2, typ="BOOLEAN", rng="false on seeded graphs", desc="Run the writer.", gen="Off pins the canned lab script."),
            _w("flavor", index=3, typ="COMBO", desc="Two-host vs radio drama.", gen="radio_drama allows Announcer lines.", choices=[("podcast_two_host", "Two-host episode (lab podcast)."), ("radio_drama", "Radio drama with announcer.")]),
            _w("catalog", index=4, desc="Catalog id.", gen="Leave as stamped."),
        ],
    )
    nodes["EZPodcastDisclosure"] = _n(
        "Podcast Disclosure",
        "Prepend the fixed synthesized-voices bumper. Operators cannot edit the string.",
        origin="ez_podcast",
        sockets=[
            _s("script", "STRING", "in", "Episode script."),
            _s("script", "STRING", "out", "Disclosure + script."),
        ],
    )
    nodes["EZKokoroTTS"] = _n(
        "Kokoro TTS",
        "Two-host (plus optional announcer) TTS. Kokoro-82M stock voices by default.",
        origin="ez_podcast",
        lab="Never ships celebrity WAVs. Empty clone refs fall back to Kokoro.",
        sockets=[
            _s("script", "STRING", "in", "Labeled script."),
            _s("audio", "AUDIO", "out", "Speech stem."),
        ],
        widgets=[
            _w("speaker_a_voice", index=0, typ="COMBO", rng="af_heart / af_bella", desc="Kokoro voice A.", gen="Stock voices only. Changing voice changes timbre, not the script."),
            _w("speaker_b_voice", index=1, typ="COMBO", rng="am_michael", desc="Kokoro voice B.", gen="Keep A/B distinct so the mix reads as two hosts."),
            _w("announcer_voice", index=2, typ="COMBO", rng="bm_george", desc="Announcer voice.", gen="Used when include_announcer is on."),
            _w("include_announcer", index=3, typ="BOOLEAN", desc="Speak Announcer lines.", gen="true on radio-drama; false on two-host podcast."),
            _w("backend", index=4, typ="COMBO", rng="kokoro", desc="TTS engine.", gen="kokoro is the lab default. chatterbox/qwen3tts need operator-owned refs.", choices=[("kokoro", "Kokoro-82M ONNX/CPU (lab)."), ("chatterbox", "Opt-in clone. Empty ref falls back."), ("qwen3tts", "Opt-in clone. Empty ref falls back.")]),
            _w("speaker_a_ref", index=5, desc="Optional clone reference path.", gen="Leave empty. Do not paste celebrity WAVs."),
            _w("speaker_b_ref", index=6, desc="Optional clone reference path.", gen="Leave empty."),
            _w("speed", index=7, typ="FLOAT", rng="0.5-1.5, lab 1.0", desc="Speaking rate.", gen="1.0 is natural. Faster shrinks the episode and can clip diction."),
        ],
    )
    nodes["EZPodcastLearn"] = _n(
        "Podcast Learn",
        "Paste notes and links; write a study digest and a duration-sized script.",
        origin="ez_podcast",
        lab="Videos use captions only. Missing GGUF concatenates sources. Unloads the writer so TTS can run in the same Queue.",
        sockets=[
            _s("digest", "STRING", "out", "Ordered, deduped study digest."),
            _s("script", "STRING", "out", "Labeled script for TTS."),
        ],
        widgets=[
            _w("sample", index=0, typ="COMBO", rng="custom", desc="Sample or Custom.", gen="Custom keeps the Sources box."),
            _w("sources", index=1, desc="Paste notes, HTTPS links, captioned video URLs, or local text paths.", gen="Fetch is SSRF-safe. Videos are captions only."),
            _w("format", index=2, typ="COMBO", desc="Episode shape.", gen="Explainer is the lab default.", choices=[
                ("Quick recap", "Two-host, tight, what to remember."),
                ("Deep dive", "Two-host, examples and caveats."),
                ("Explainer", "Teacher A + curious student B."),
                ("Quiz drill", "Host asks, cohost answers, then correction."),
                ("Solo lecture", "Speaker A only."),
                ("Debate", "A/B argue tensions in the sources, then synthesize."),
            ]),
            _w("duration", index=3, typ="COMBO", desc="Spoken length.", gen="8 min briefing is the default. ACE bed stays 30 s and loops.", choices=[
                ("3 min commute", "About 450 words, one writer pass."),
                ("8 min briefing", "About 1200 words, three passes."),
                ("15 min lesson", "About 2250 words, five passes."),
                ("25 min seminar", "About 3750 words, eight passes. Slow CPU TTS."),
            ]),
            _w("fetch_links", index=4, typ="BOOLEAN", rng="true", desc="Fetch HTTPS pages and video captions.", gen="Off uses pasted prose and local text files only."),
            _w("enhance", index=5, typ="BOOLEAN", rng="true on learn-episode", desc="Run the digest and script writer.", gen="Off concatenates sources and wraps Speaker A lines."),
            _w("catalog", index=6, desc="Catalog id.", gen="Leave as stamped."),
        ],
    )
    nodes["EZAudioLoopToMatch"] = _n(
        "Loop bed to speech",
        "Repeat a short instrumental bed until it covers the speech stem, then trim.",
        origin="ez_podcast",
        lab="Keeps a 30 s ACE-Step bed under a longer study episode. Empty speech stays empty.",
        sockets=[
            _s("speech", "AUDIO", "in", "Speech stem (length target)."),
            _s("bed", "AUDIO", "in", "Short instrumental bed."),
            _s("bed", "AUDIO", "out", "Looped (or silent) bed."),
        ],
    )
    dub_langs = [
        ("es", "Spanish (lab default target)."),
        ("en", "English."),
        ("ar", "Arabic."),
        ("da", "Danish."),
        ("de", "German."),
        ("el", "Greek."),
        ("fi", "Finnish."),
        ("fr", "French."),
        ("he", "Hebrew."),
        ("hi", "Hindi."),
        ("it", "Italian."),
        ("ja", "Japanese."),
        ("ko", "Korean."),
        ("ms", "Malay."),
        ("nl", "Dutch."),
        ("no", "Norwegian."),
        ("pl", "Polish."),
        ("pt", "Portuguese."),
        ("ru", "Russian."),
        ("sv", "Swedish."),
        ("sw", "Swahili."),
        ("tr", "Turkish."),
        ("zh", "Chinese."),
    ]
    nodes["EZDubIngest"] = _n(
        "Dub ingest (file or URL)",
        "Extract audio from input/ or a URL. Queue refuses unless I have rights is on.",
        origin="ez_dub",
        sockets=[
            _s("job_id", "STRING", "out", "Job slug."),
            _s("audio", "AUDIO", "out", "Short preview AUDIO (full wav is on disk)."),
        ],
        widgets=[
            _w("source", index=0, typ="COMBO", rng="(none)", desc="File in Comfy input/.", gen="Pick a file or leave (none) and use source_url."),
            _w("have_rights", index=1, typ="BOOLEAN", rng="false", desc="Rights gate.", gen="Queue refuses unless true. Not legal advice."),
            _w("job_slug", index=2, rng="episode", desc="Job folder name.", gen="Sanitized slug under the dub jobstore."),
            _w("source_url", index=3, desc="Optional http(s) URL.", gen="Empty unless you ingest from the network."),
        ],
    )
    nodes["EZDubScript"] = _n(
        "Dub transcript + translate",
        "Diarize + ASR + on-box GGUF translation. Widget JSON is the human edit surface.",
        origin="ez_dub",
        sockets=[
            _s("job_id", "STRING", "in", "From ingest."),
            _s("script", "STRING", "out", "Translation JSON."),
        ],
        widgets=[
            _w("prompt", index=0, desc="Editable translation JSON.", gen="Turn Enhance off to pin widget text after a human rewrite."),
            _w("enhance", index=1, typ="BOOLEAN", desc="Rewrite translation via GGUF.", gen="Off pins your edits."),
            _w("target_language", index=2, typ="COMBO", rng="es", desc="Target ISO code.", gen="es is the lab smoke. Clone CFG auto 0.3 on EN->ES.", choices=dub_langs),
            _w("source_language", index=3, typ="COMBO", rng="auto", desc="Source language.", gen="auto detects. Pin en if ASR mis-detects.", choices=[("auto", "Detect.")] + dub_langs),
            _w("max_speakers", index=4, typ="INT", rng="0-12, 0 = auto", desc="Diarize cap.", gen="0 lets the pipeline decide."),
            _w("stage", index=5, typ="COMBO", rng="all", desc="Analyze vs render vs both.", gen="all analyzes then clones. render skips ASR. analyze stops after JSON.", choices=[("all", "Analyze then clone (lab)."), ("analyze", "ASR/translate only."), ("render", "Skip ASR; clone widget JSON.")]),
        ],
    )
    nodes["EZDubRender"] = _n(
        "Dub clone + mix",
        "Zero-shot clone from a scored reference window, duration-lock, mix, SRT, disclosure sidecar.",
        origin="ez_dub",
        sockets=[
            _s("script", "STRING", "in", "Translation JSON."),
            _s("job_id", "STRING", "in", "Job slug."),
            _s("audio", "AUDIO", "out", "Mix (empty on analyze stage)."),
        ],
        widgets=[
            _w("engine", index=0, typ="COMBO", rng="chatterbox-ml", desc="Clone engine.", gen="chatterbox-ml is the lab default. qwen3tts is opt-in.", choices=[("chatterbox-ml", "Lab default."), ("qwen3tts", "Opt-in Qwen3-TTS.")]),
            _w("keep_bed", index=1, typ="BOOLEAN", rng="true", desc="Keep source bed under the clone.", gen="true duration-locks to the source (YouTube Languages)."),
            _w("spoken_disclosure", index=2, typ="BOOLEAN", rng="false", desc="Overlay a spoken bumper on the mix wav.", gen="Off: mix starts on speech. YT wav stays source-timed either way."),
            _w("speed", index=3, typ="FLOAT", rng="0.5-1.5, 1.0", desc="Fit ceiling for duration lock.", gen="1.0 uses the lab 1.25x pitch-preserving lock, then spill, then fade-trim the end."),
            _w("cfg_weight", index=4, typ="FLOAT", rng="-1.0 = auto", desc="Clone CFG.", gen="-1 auto. Lab auto 0.3 on EN->ES (retry 0.5)."),
            _w("exaggeration", index=5, typ="FLOAT", rng="0.25-2.0, 0.5", desc="Chatterbox exaggeration.", gen="0.5 is the lab default. Higher is cartoon-emotive."),
        ],
    )
    nodes["EZFilmDisclosure"] = _n(
        "LTX AI-media disclosure",
        "Prepend the LTX Community License AI-media disclosure. Idempotent. Not legal advice.",
        origin="ez_film",
        sockets=[_s("text", "STRING", "out", "Disclosure (+ optional extra).")],
        widgets=[_w("text", index=0, desc="Optional extra line after the stock disclosure.", gen="Empty = stock sentence only. Do not strip provenance.")],
    )
    nodes["EZUnloadModels"] = _n(
        "Unload models",
        "Pass-through IMAGE that unloads diffusion models first.",
        origin="ez_film",
        lab="Frees the previous UNET before the Trellis load, so two model families never share the GB10.",
        sockets=[
            _s("image", "IMAGE", "in", "Identity still."),
            _s("image", "IMAGE", "out", "Same still after unload."),
        ],
    )
    nodes["EZFilmConcat"] = _n(
        "Save 90s film (MP4)",
        "Concat 18 LTX 5.00 s MP4s, cap 90 s, H.264 CRF 18 + AAC + loudnorm + faststart.",
        origin="ez_film",
        lab="Queue once. xfade_cs is audio-only acrossfade; 0 is a hard cut. go-see ships xfade_cs 8. act=0 is a 90s film master; act=1-5 writes ez_<slug>_actN_90s.mp4.",
        sockets=[
            *[_s(f"shot_{i:02d}", "VHS_FILENAMES", "in", f"Shot {i:02d} MP4.") for i in range(1, 19)],
            _s("disclosure", "STRING", "in", "EZFilmDisclosure text."),
            _s("path", "STRING", "out", "Published MP4 path."),
        ],
        widgets=[
            _w("film", index=0, typ="COMBO", desc="Film id.", gen="Picks output name and shot-map. Must match the graph.", choices=[("go-see", "Parkour 90s."), ("still-here", "Household morning 90s."), ("switchyard", "Night freight-yard 90s."), ("tide-table", "Dawn skiff 7.5 min."), ("night-oven", "Bakery 7.5 min."), ("glasshouse", "Storm glasshouse 7.5 min."), ("last-lane", "Night two-lane 7.5 min."), ("breakwater", "Storm-wall walk 7.5 min.")]),
            _w("cap_seconds", index=1, typ="FLOAT", rng="90.0 max", desc="Hard duration cap for this 18-shot stitch.", gen="Stay 90. This is a stitch cap, not a denoise length. 7.5 min masters are host concat of 90 stems."),
            _w("xfade_cs", index=2, typ="INT", rng="0-50; 10 = 0.10 s", desc="Audio-only acrossfade in centiseconds.", gen="0 = hard cut (still-here, switchyard). 8 = 0.08 s audio cross on go-see / last-lane / breakwater. Picture stays cut-only so duration stays on picture."),
            _w("act", index=3, typ="INT", rng="0-5", desc="0 = 90s film master; 1-5 = act master for a 7.5 min film.", gen="Festival shorts Queue five act graphs, then concat-shots.sh writes ez_<slug>_450s.mp4."),
        ],
    )
    nodes["EZClipLastFrame"] = _n(
        "Last frame (IMAGE)",
        "Return the last frame of an IMAGE batch (index -1) as the next clip's I2V start.",
        origin="ez_film",
        lab="Duration-safe. Do not hardcode ImageFromBatch 120 - legal last indices are 120 / 192 / 240 / 288.",
        sockets=[
            _s("image", "IMAGE", "in", "Decoded video batch."),
            _s("last_frame", "IMAGE", "out", "Last frame (batch dim 1)."),
        ],
    )
    nodes["EZClipConcat"] = _n(
        "Save clip chain (MP4)",
        "Concat 1-24 duration-head MP4s. Cap is a ceiling, not a pad-to-runtime.",
        origin="ez_film",
        lab="clip_01 required; clip_02...24 optional. Collect-until-gap (a hole refuses). v1 hard-cut only (xfade_cs=0). Master ~ sum(stems); default cap 600 s, max 1800. No films/<slug>/publish copy.",
        sockets=[
            _s("clip_01", "VHS_FILENAMES", "in", "First clip MP4."),
            *[_s(f"clip_{i:02d}", "VHS_FILENAMES", "in", f"Clip {i:02d} MP4 (optional).") for i in range(2, 25)],
            _s("disclosure", "STRING", "in", "EZFilmDisclosure text."),
            _s("path", "STRING", "out", "Published MP4 path."),
        ],
        widgets=[
            _w("prefix", index=0, rng="ez_clip_chain", desc="Output filename stem.", gen="Writes ez_clip_chain.mp4 under Comfy output. Rename if you Queue more than one chain."),
            _w("cap_seconds", index=1, typ="FLOAT", rng="600 default, 1800 max", desc="Fail-closed duration ceiling.", gen="Not a pad target. 4x8 s is ~32 s. Past 24 stems use concat-shots.sh --files ... --cap-seconds."),
            _w("xfade_cs", index=2, typ="INT", rng="0-50; v1 must be 0", desc="Audio acrossfade in centiseconds.", gen="v1 raises unless 0 (hard cut). Widget stays for a later overlap-off acrossfade."),
        ],
    )
    nodes["EZDCCLoadGuideStill"] = _n(
        "Load guide still",
        "Load clay/depth/canny/first/last from guides/<slug>/<shot_id>/. Fail-closed QC.",
        origin="ez_dcc",
        sockets=[
            _s("image", "IMAGE", "out", "Still."),
            _s("mask", "MASK", "out", "Alpha."),
            _s("metadata", "STRING", "out", "Shot JSON."),
        ],
        widgets=[
            _w("slug", index=0, rng="go-see", desc="Guide-pack slug.", gen="Must exist under ${COMFY_OUTPUT_DIR}/guides/."),
            _w("shot_id", index=1, rng="12", desc="Shot folder.", gen="Matches blender-guide dump ids."),
            _w("layer", index=2, typ="COMBO", rng="first", desc="Which PNG.", gen="first/last are RGB plates. clay/depth/canny are guides. Depth is mist 0-1 (near=white).", choices=[("first", "First-frame RGB."), ("last", "Last-frame RGB."), ("clay", "Clay beauty."), ("depth", "Depth mist."), ("canny", "Canny edges.")]),
        ],
    )
    nodes["EZDCCLoadGuideVideo"] = _n(
        "Load guide video path",
        "Absolute clay.mp4 / depth.mp4 / canny.mp4 at 24 fps. Does not decode 120 frames.",
        origin="ez_dcc",
        sockets=[
            _s("path", "STRING", "out", "Absolute mp4 path."),
            _s("fps", "INT", "out", "24."),
        ],
        widgets=[
            _w("slug", index=0, desc="Guide-pack slug.", gen="Same as the still loader."),
            _w("shot_id", index=1, desc="Shot folder.", gen="Same as the still loader."),
            _w("layer", index=2, typ="COMBO", rng="clay / depth / canny", desc="Which mp4.", gen="IC-LoRA envelopes wire depth.mp4 or canny.mp4.", choices=[("clay", "Clay mp4."), ("depth", "Depth mp4 (lab IC-LoRA)."), ("canny", "Canny mp4.")]),
        ],
    )
    nodes["EZDCCLoadStillPack"] = _n(
        "Load still pack",
        "Load a blender-stills plate from guides/<slug>/stills/<plate>/.",
        origin="ez_dcc",
        sockets=[
            _s("image", "IMAGE", "out", "Plate."),
            _s("mask", "MASK", "out", "Alpha."),
            _s("metadata", "STRING", "out", "Pack JSON."),
        ],
        widgets=[
            _w("slug", index=0, rng="go-see", desc="Pack slug.", gen="guides/<slug>/stills/."),
            _w("plate", index=1, rng="mug", desc="Plate id.", gen="Lab TRELLIS mug uses plate=mug."),
            _w("layer", index=2, typ="COMBO", rng="first", desc="Which layer.", gen="first is the RGB hero. depth/canny/normal are workbench passes.", choices=[("first", "RGB hero."), ("rgb", "RGB alias."), ("depth", "Depth."), ("canny", "Canny."), ("normal", "Normals.")]),
        ],
    )
    nodes["EZDCCOccupancyGate"] = _n(
        "Occupancy gate",
        "Pass-through IMAGE that fail-closes on occupancy XOR. Does not start Compose.",
        origin="ez_dcc",
        lab="Missing .occupancy.json passes. idle / blender-desk / llm-desk / mismatch fail.",
        sockets=[
            _s("image", "IMAGE", "in", "Still to gate."),
            _s("image", "IMAGE", "out", "Same still if occupancy matches."),
        ],
        widgets=[
            _w("required_mode", index=0, typ="COMBO", desc="Heavy GPU mode that must already be entered.", gen="klein / wan / ltx / trellis. Pick the family you are about to Queue.", choices=[("klein", "Klein 4B stills."), ("trellis", "TRELLIS.2."), ("wan", "Wan 5B."), ("ltx", "LTX-2.5.")]),
        ],
    )
    nodes["EZSceneLayout"] = _n(
        "Compose 3D scene layout",
        "Write a validated scene.json shopping list of instanced .glb slugs. No mesh bytes, no splat.",
        origin="ez_dcc",
        lab="Second half of 3d/world-elements: one Queue prints the mesh and this document. Writes output/scenes/<filename>_NNNNN.json and never MODELS_DIR. Bad input returns a summary line instead of raising.",
        sockets=[
            _s("scene", "STRING", "out", "Path of the scene document; empty when the write was refused."),
            _s("summary", "STRING", "out", "One status line: how many instances landed, or why not."),
        ],
        widgets=[
            _w("scene_id", index=0, desc="Lowercase-hyphenated scene id.", gen="Name the set you are dressing, e.g. lab-world. Anything else refuses the write."),
            _w("assets", index=1, typ="STRING", rng="multiline", desc="One Asset Bible slug per line, optionally slug:relative/path.glb.", gen="Only slugs the Asset Bible already mints; an unknown slug leaves the file unwritten."),
            _w("camera_pos", index=2, desc="Camera position as \"x, y, z\" in metres.", gen="Blank falls back to the camera default in schemas/scene.json."),
            _w("camera_look", index=3, desc="Camera look-at as \"x, y, z\".", gen="Blank falls back to the schema default."),
            _w("camera_fov", index=4, typ="INT", rng="10-120", desc="Vertical field of view in degrees.", gen="35 is the authored default."),
            _w("hdri", index=5, desc="Lighting reference the DCC loads.", gen="polyhaven:<name> or none."),
            _w("filename", index=6, desc="Scene basename under output/scenes/.", gen="The file lands as <filename>_NNNNN.json; the suffix keeps a re-Queue from clobbering."),
            _w("overwrite", index=7, typ="BOOLEAN", rng="false", desc="Replace an existing scene file.", gen="Off refuses to touch a file that already exists."),
        ],
    )
    nodes["EZDCCPreviewGuideLayer"] = _n(
        "Preview guide layer",
        "Identity IMAGE pass-through so a guide layer can sit on the canvas.",
        origin="ez_dcc",
        lab="No GPU cost. Used by 3d/shot-to-prop to show the guide frame being turned into geometry.",
        sockets=[
            _s("image", "IMAGE", "in", "Guide still to preview."),
            _s("image", "IMAGE", "out", "Same still, onward to the gate."),
        ],
        widgets=[
            _w("label", index=0, rng="guide", desc="Canvas label; the node ignores it.", gen="Name the layer you are looking at, e.g. hero still."),
        ],
    )
    nodes["EZCreativeResearch"] = _n(
        "Creative research",
        "Creative-process chat with optional web search and sequential research subagents. No UNET.",
        origin="ez_research",
        lab="Occupancy llm. Handoff Prompt Forge. Fail-soft without a GGUF. Not Comfy Cloud's In-App Agent.",
        sockets=[_s("reply", "STRING", "out", "Assistant reply / brief.")],
        widgets=[
            _w("sample", index=0, typ="COMBO", rng="custom", desc="Sample question or Custom.", gen="Custom uses the Message box."),
            _w("prompt", index=1, desc="Message.", gen="One widget, then Queue. Not a streaming chat box."),
            _w("mode", index=2, typ="COMBO", rng="research", desc="Chat vs planner+search.", gen="research runs subagents. chat is a single turn.", choices=[("chat", "Single-turn chat."), ("research", "Planner + sequential subagents (lab).")]),
            _w("web_search", index=3, typ="BOOLEAN", rng="true", desc="Allow web search.", gen="true uses the research MCP. Off stays on-box."),
            _w("subagents", index=4, typ="INT", rng="1-3, lab 2", desc="How many research subagents.", gen="2 is the lab default. 3 is slower."),
            _w("history", index=5, desc="Prior turns.", gen="Paste if you continue a desk session."),
            _w("catalog", index=6, desc="Catalog id.", gen="Leave as stamped."),
        ],
    )
    nodes["EZQuality"] = _n(
        "Detail",
        "Per-graph Detail ladder. Three named rungs (Draft / Standard / Final) plus Custom; JS writes family-specific sampler, UNET, CLIP, and VAE widgets, or refuses the apply.",
        origin="ez_quality",
        lab="Per-graph Detail ladder. presets.py is the only rung definition and the frontend reads a table generated from it. Every family that has a ladder offers the same three named rungs plus custom, and standard and custom both write nothing - standard means leaving the graph exactly as this App ships it, and custom means sending the widgets exactly as they are - so neither is ever refused. Draft and final are write-or-refuse: any write that cannot land (weight not in that loader's options, widget not built, a graph of another family, a banned weight) refuses the whole apply, the row keeps its previous rung, and the caption names every reason plus the host command that stages the missing file. Nothing is substituted for a weight that is not on disk, and the Python and JS paths refuse the same set. The caption is DERIVED from the live widgets, never from the rung name: <stack> - <steps> steps - CFG <cfg> - <license>, with the CFG term omitted on a family whose ladder has no CFG. When the widgets do not hold what the rung wrote the line is prefixed 'Edited: ' and each differing term says what the rung sets, and a graph no rung row describes reads as custom, which is what Queue sends in that state. At Queue the rung is re-applied only when the row moved since the last successful write, so a hand edit is never silently overwritten; a refused re-apply refuses Queue with the same caption. A rung never writes size (no EZImageFormat or width / height / format widget) and never writes a weight outside its own family, so Klein 9B and FLUX.2-dev are unreachable from a rung. A graph the ladder cannot write - no sampler and no loader to reach, or a family with no rungs (llm, none, Wan 14B) - carries no row at all, and a node whose mode is nonzero is ignored. Retired ids (lab, high, ultra, max, Free Commercial Use (<$10M), flux3-*, qwen-*) stay accepted input and normalize onto a rung; none is selectable. custom is selectable and normalizes onto itself. An explicit --quality that nothing recognizes is refused and named; an unrecognized value a graph recorded falls back to standard. Never --tier quality.",
        sockets=[_s("quality", "STRING", "out", "Selected rung id.")],
        widgets=[
            _w(
                "quality",
                index=0,
                typ="COMBO",
                rng="standard",
                desc="Selected rung. The App row label mirrors the caption as Detail - <caption>, so the row states the steps, CFG, weights, and license Queue sends.",
                gen="Draft and final write steps, CFG where the family owns it, and the UNETLoader / CLIPLoader / VAELoader names on every sampler and loader instance the family reaches in the graph; standard writes nothing. Any write that cannot land refuses the apply whole rather than claiming a swap the prompt does not contain. A rung never touches the Width / Height or Duration widgets and never writes a weight outside its own family (Klein 9B and FLUX.2-dev are unreachable). On Klein, draft is the nvfp4 4B build at 4 steps / CFG 1.0 and final is the base 4B fp8 at 24 steps / CFG 3.5. Wan / LTX / film / audio / trellis move steps only, never CFG or weights, and the trellis ladder writes the three guided stages, leaving the unguided texture stage (CFG 1) on its authored steps. The opt-in FLUX 3 graphs (labs/opt-in/still-flux3-*) step 16 / 50 at CFG 1.0 / 3.5 across their INT8 and NVFP4 builds (gated pull: download-image --tier flux3 / flux3-base / flux3-nvfp4), and the opt-in Qwen graph (labs/opt-in/still-qwen-image) does the same across its turbo and base INT8 builds (download-image --tier qwen-image*); neither ladder reaches outside its own family.",
                choices=[
                    ("draft", "Quick look. Klein 4B nvfp4, 4 steps, CFG 1.0. Steps 12 on Wan / LTX / film, 4 on audio, 8 on the guided TRELLIS stages."),
                    ("standard", "What this App ships tuned for. Writes nothing, everywhere, so it always applies and is never refused."),
                    ("final", "Best this App's own stack can do. Klein 4B base fp8, 24 steps, CFG 3.5. Steps 32 on Wan / LTX / film, 24 on audio, 28 on the guided TRELLIS stages."),
                ],
            ),
        ],
    )
    nodes["EZModelCheck"] = _n(
        "Check models",
        "Manual disk check for occupancy + Detail weights. Queue does not run this node.",
        origin="ez_quality",
        lab="Click Check models (canvas button or App occupancy chip). Reports Ready, or missing files plus the host download command. Not an output node.",
        sockets=[],
        widgets=[
            _w(
                "status",
                index=0,
                desc="Last check result.",
                gen="JS overwrites after Check models. Queue ignores this node.",
            ),
        ],
    )
    nodes["EZAppForge"] = _n(
        "App Forge",
        "Clone a shipped lab graph into live _user/ as a new App. No UNET.",
        origin="ez_studio_forge",
        lab="Occupancy llm. Does not Queue the result. Does not write _lab. Keyword heuristic if GGUF is missing. Path D: studio-mcp. Not Comfy Cloud MCP.",
        sockets=[_s("path", "STRING", "out", "Written _user path or error.")],
        widgets=[
            _w("sample", index=0, typ="COMBO", rng="custom", desc="Sample brief or Custom.", gen="Custom uses the Brief box."),
            _w("prompt", index=1, desc="Brief.", gen="What the new App should make. Template auto picks a lab graph."),
            _w("template", index=2, typ="COMBO", rng="auto", desc="Lab graph to clone.", gen="auto uses the GGUF planner or a keyword heuristic. Pin photos/instagram-square to skip."),
            _w("slug", index=3, desc="Filename stem.", gen="Live _user/<slug>.app.json. Lowercase letters, digits, hyphen."),
            _w("as_app", index=4, typ="BOOLEAN", rng="true", desc="Write an App.", gen="true writes *.app.json for the Apps sidebar."),
            _w("overwrite", index=5, typ="BOOLEAN", rng="false", desc="Replace existing.", gen="false refuses an existing _user file."),
            _w("catalog", index=6, desc="Catalog id.", gen="Leave as stamped."),
        ],
    )
    nodes["EZNvidiaLabCatalog"] = _n(
        "NVIDIA lab catalog",
        "Print every NVIDIA lab row with its status, code license, weights license, and commercial-use verdict.",
        origin="ez_nvidia_lab",
        lab="Category EZ Comfy/NVIDIA Lab. Reads the pack's own catalog.json with stdlib json, so a missing or malformed catalog prints the reason instead of failing the Queue. Nothing is installed and nothing is downloaded. An output node: the report shows on the canvas after Queue. A footprint of 0 in the catalog is not a size, it is the pack's way of saying upstream publishes no figure, so the list view prints 'vram not published' rather than 0 GB.",
        sockets=[
            _s("report", "STRING", "out", "The tier report: one aligned line per row on table, one labelled block per row on list."),
        ],
        widgets=[
            _w("detail", index=0, typ="COMBO", rng="table (lab)", desc="Report shape.", gen="table is one aligned line per row (id, status, code license, weights license, commercial). list adds arm64, GB10, install, artifact, footprint, weights, and graph per row.", choices=[("list", "One block per row with arm64, gb10, install, footprint, graph."), ("table", "One aligned line per row (lab default).")]),
        ],
    )
    nodes["EZNvidiaLabPreflight"] = _n(
        "NVIDIA lab preflight",
        "Answer whether one catalog row could run on this Spark today.",
        origin="ez_nvidia_lab",
        lab="Category EZ Comfy/NVIDIA Lab. Checks the catalog row exists, the host is aarch64, the binary that row's install verb needs is on PATH (docker for docker-pull, git for git-clone), the artifact ref is shaped like a pull spec or a clone URL, and what upstream says about GB10. There is no network probe: the container has no egress guarantee, so 'reachable' is the shape of the ref. Missing tooling is ok=False plus a reason, never an error. Installs nothing. An unverified GB10 is a note, not a blocker; unsupported is.",
        sockets=[
            _s("report", "STRING", "out", "Every check with its verdict line and each blocking reason."),
            _s("ok", "BOOLEAN", "out", "False whenever a reason exists."),
        ],
        widgets=[
            _w("tool_id", index=0, rng="artifixer", desc="Catalog row id to check.", gen="kebab-case id from catalog.json. An empty id or one no row carries is a reason, not a crash. The opt-in rows are the only install paths; every other row is a card."),
        ],
    )
    nodes["EZNvidiaLabJob"] = _n(
        "NVIDIA lab job",
        "Run one opt-in catalog row through the operator CLI's nvidia-lab verb.",
        origin="ez_nvidia_lab",
        lab="Category EZ Comfy/NVIDIA Lab. Refuses a row whose status is not opt-in before anything runs, and refuses an empty input_path or malformed params_json. The CLI (scripts/utilities/nvidia-lab.sh via ./scripts/manage.sh) does the heavy confirm, the headroom preflight, and the occupancy XOR; this node spawns nothing of its own and touches no Compose, restart policy, or memory limit. Exit code and the tail of stdout/stderr come back as the report. The graphs in labs/nvidia leave input_path blank on purpose, so the panel never queues a job with no input.",
        sockets=[
            _s("report", "STRING", "out", "The argv, the output tails, and a verdict of ok or refused."),
            _s("ok", "BOOLEAN", "out", "True only when the CLI exited 0."),
        ],
        widgets=[
            _w("tool_id", index=0, rng="artifixer", desc="Catalog row id to run.", gen="Must name a row whose status is opt-in; a blocked-license, blocked-platform, or deferred row is refused before the CLI starts."),
            _w("input_path", index=1, rng="existing file path", desc="Input file handed to the tool.", gen="The node refuses an empty path or one that is not a readable file. Authored blank in the lab graphs: it is the operator's to type in graph view."),
            _w("params_json", index=2, rng="JSON object, lab {}", desc="Parameters passed through to the CLI.", gen="Multiline JSON box. Malformed JSON is refused with the parser's line and message. Dynamic prompts are off so a brace in the blob is never read as a prompt slot."),
        ],
    )
    nodes["EZNvidiaLabVerdict"] = _n(
        "NVIDIA lab verdict",
        "Print why one row is off the install path, the sentence that would reopen it, and the command that re-checks it.",
        origin="ez_nvidia_lab",
        lab="Category EZ Comfy/NVIDIA Lab. Reads the catalog only and runs nothing, so a blocked row is answerable on a host that cannot install it. An opt-in row says nothing blocks it. An output node: the verdict shows on the canvas after Queue.",
        sockets=[
            _s("verdict", "STRING", "out", "The row's gate notes, its reopen line, and its verify command."),
        ],
        widgets=[
            _w("tool_id", index=0, rng="nurec-ga", desc="Catalog row id to answer for.", gen="kebab-case id from catalog.json. The lab graphs pin it to the graph's own row; another id prints that row's verdict instead."),
        ],
    )
    return nodes
