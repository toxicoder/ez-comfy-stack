/**
 * App Mode chrome: friendlier widget labels plus an occupancy status chip.
 *
 * Nodes 2.0: writes widget.label and a DOM banner. Does not use LiteGraph
 * canvas drawing. Treat inputEl as optional.
 */
import { app } from "../../scripts/app.js";

const LABELS = {
  quality: "Quality",
  sample: "Sample prompt",
  prompt: "Prompt",
  web_search: "Web search",
  subagents: "Subagents",
  history: "History",
  style: "Style",
  enhance: "Rewrite prompt",
  look: "Look recipe",
  seed: "Seed",
  image: "Start image",
  tags: "Tags",
  lyrics: "Lyrics",
  artist: "Artist",
  album: "Album",
  title: "Title",
  track: "Track",
  tracktotal: "Tracks",
  year: "Year",
  art_mode: "Album art",
  audio_notes: "Audio notes",
  width: "Width",
  height: "Height",
  batch_size: "Batch",
  steps: "Steps",
  cfg: "CFG",
  unet_name: "Image model",
  mode: "Mode",
  duration_hint: "Duration / framing",
  value: "Shot card",
  logline: "Logline",
  seconds: "Duration (seconds)",
  speaker_a_voice: "Speaker A",
  speaker_b_voice: "Speaker B",
  announcer_voice: "Announcer",
  include_announcer: "Include announcer",
  speed: "Speaking speed",
  source: "Source file",
  upload: "Upload media",
  source_url: "Source URL",
  have_rights: "I have rights",
  job_slug: "Job slug",
  target_language: "Target language",
  source_language: "Source language",
  max_speakers: "Max speakers",
  stage: "Stage",
  engine: "Clone engine",
  keep_bed: "Keep original bed",
  spoken_disclosure: "Spoken disclosure",
  // First-party widgets that used to render as their raw snake_case name,
  // and the input sockets a graph hands in (latent, vae, bed). The
  // single-letter EZContextJoin sockets stay out of the map: a one-letter
  // key would relabel an unrelated node's widget.
  act: "Act",
  assets: "Assets",
  audio_01: "Audio 1",
  backend: "Voice engine",
  bed: "Music bed",
  bpm: "Tempo (BPM)",
  brief: "Brief",
  camera_fov: "Camera FOV",
  camera_look: "Camera look-at",
  camera_pos: "Camera position",
  cap_seconds: "Max length (seconds)",
  catalog: "Catalog",
  cfg_weight: "Guidance (CFG)",
  conditioning: "Conditioning",
  context: "Context",
  cover: "Album cover",
  crossover_hz: "Crossover (Hz)",
  dilate: "Matte expand (px)",
  disclosure: "Disclosure",
  enable: "Describe image",
  exaggeration: "Exaggeration",
  family: "Model family",
  feather: "Matte feather (px)",
  fetch_links: "Follow links",
  filename: "Choose image",
  filename_2: "Choose image 2",
  filename_3: "Choose image 3",
  has_image: "Use image",
  hdri: "HDRI lighting",
  identity: "Identity",
  input_path: "Input file",
  inventory: "Inventory",
  iterate: "Repeat",
  job_id: "Job id",
  label: "Guide label",
  label_a: "Context label A",
  label_b: "Context label B",
  label_c: "Context label C",
  label_d: "Context label D",
  latent: "Latent",
  layer: "Render layer",
  lock: "Keep constant",
  max_refs: "Max reference stills",
  overlap_bars: "Beat overlap (bars)",
  overwrite: "Overwrite existing",
  params_json: "Parameters (JSON)",
  plate: "Plate folder",
  positive: "Positive prompt",
  prefix: "Filename prefix",
  run_summary: "Run summary",
  scene_id: "Scene id",
  script: "Script",
  shot: "Shot",
  shot_id: "Shot id",
  size_src: "Size reference",
  slug: "Slug",
  sources: "Source files",
  speech: "Speech",
  speaker_a_ref: "Speaker A reference WAV",
  speaker_b_ref: "Speaker B reference WAV",
  status: "Model status",
  subject: "Subject",
  text: "Text",
  tool_id: "Tool",
  use_references: "Use reference stills",
  xfade_cs: "Crossfade (centiseconds)",
  upscale: "Upscale by",
  vae: "VAE",
  backdrop: "Cutout backdrop",
  // Core ComfyUI and VHS widgets the graphs leave unlabelled.
  sampler_name: "Sampler",
  scheduler: "Scheduler",
  denoise: "Denoise",
  ckpt_name: "Model checkpoint",
  clip_name: "Text encoder",
  vae_name: "VAE",
  noise_seed: "Seed",
  filename_prefix: "Output filename",
  frame_rate: "Frame rate",
  loop_count: "Loop count",
  pingpong: "Ping-pong loop",
  save_metadata: "Save metadata",
  bitrate: "Bitrate",
  images: "Images",
};

/**
 * Fallback titles for node classes the shipped graphs leave unnamed or name
 * with the raw class name. Measured over workflows/_lab: `KSampler` is the only
 * type that wears its class name (880 of its 1552 nodes), while `VAEDecode` and
 * `LTXVConditioning` are the only types any graph leaves with no title at all
 * (31 nodes each). A title a graph already carries always wins, so a type
 * listed here stays untouched in every graph that authors one, and an entry
 * here is only a fallback.
 */
const NODE_TITLES = {
  KSampler: "Sampling",
  VAEDecode: "Decode latent to pixels",
  LTXVConditioning: "Motion conditioning",
};

/** Where the last title this chrome applied is cached, so a repaint is idempotent. */
const EZ_APPLIED_TITLE = "__ezStudioAppliedTitle";

/**
 * Occupancy -> the line the chip prints after "stop". The keys are the
 * occupancies the stamper accepts, so a graph stamped with one this table lacks
 * reads the fallback instead of its real line.
 * @type {Record<string, string>}
 */
const OCCUPANCY_STOP = {
  none: "nothing GPU",
  llm: "nothing GPU",
  klein: "Wan, LTX, podcast, music",
  wan: "LTX, podcast, music",
  ltx: "Wan, podcast, music, other LTX",
  trellis: "Blender desk, LTX, Wan, Klein denoise",
  film: "everything else on that Spark",
  audio: "Klein / Wan / LTX session",
};

/** Handoff steps the chip spells out; the rest are counted, not swallowed. */
const HANDOFF_SHOWN = 3;

const SAVE_TYPES = new Set([
  "SaveImage",
  "VHS_VideoCombine",
  "SaveAudio",
  "SaveAudioMP3",
  "SaveGLB",
  "EZFilmConcat",
  "EZClipConcat",
  "EZAlbumPack",
  "EZAudioMetadata",
]);

const BANNER_ID = "ez-studio-app-banner";
const DESC_STYLE_ID = "ez-studio-app-desc-wrap";
const CHECK_STYLE_ID = "ez-studio-app-check-models";
const CHIP_STATE_KEY = "ez-comfy.studio-app-chip";
const CHIP_STATES = new Set(["open", "min", "closed"]);

/**
 * Widget on a graph node, as the relabeller reads it. LiteGraph owns the rest.
 * @typedef {Object} EzWidget
 * @property {string=} name Widget name LABELS maps onto a friendly label.
 * @property {string=} label Text shown beside the widget.
 */

/**
 * Graph node as the relabeller reads it: a class to switch on and widgets to
 * stamp. LiteGraph owns everything else on the node.
 * @typedef {Object} EzNode
 * @property {string|number=} id Node id, keyed with the widget name to find a
 *   stamped label.
 * @property {string=} type Node class as LiteGraph names it.
 * @property {string=} comfyClass Nodes 2.0 alias for type.
 * @property {string=} title Title on the node; absent or equal to type means
 *   nobody has titled it, which is what relabelTitle tests before writing.
 * @property {((string) => void)=} setTitle LiteGraph repaint hook; present
 *   on a real node, absent on the plain object the tests hand in.
 * @property {EzWidget[]=} widgets Widgets on the node, in graph order.
 */

/**
 * extra.lab_app_mode block on the loaded graph: the chip renders occupancy and
 * the handoff lines out of it.
 * @typedef {Object} EzAppMode
 * @property {boolean=} enabled App Mode chrome on for this graph.
 * @property {string=} occupancy Heavy job the host holds for this graph.
 * @property {string[]=} handoff Next steps; the chip spells out the first
 *   HANDOFF_SHOWN and counts what it drops.
 */
let modelCheckText = "";
let lastStatus = "";

/**
 * Occupancy chip visibility stored for this browser.
 * @returns {"open"|"min"|"closed"}
 */
function readChipState() {
  try {
    const stored = localStorage.getItem(CHIP_STATE_KEY);
    if (stored && CHIP_STATES.has(stored)) {
      return stored;
    }
  } catch {
    // Private mode or a blocked storage API.
  }
  return "open";
}

let chipState = readChipState();

/**
 * Remember occupancy chip visibility for this browser.
 * @param {"open"|"min"|"closed"} next
 * @returns {void}
 */
function setChipState(next) {
  chipState = next;
  try {
    localStorage.setItem(CHIP_STATE_KEY, next);
  } catch {
    // Quota or private mode: keep the in-memory choice.
  }
}

/**
 * A closed chip comes back as a pill on the next run or App load.
 * Idle setup leaves a stored "closed" hidden.
 * @returns {void}
 */
function revealClosedChip() {
  if (chipState === "closed") {
    setChipState("min");
  }
}

const CHIP = [
  "padding:10px 12px",
  "border-radius:10px",
  "background:rgba(12,16,24,0.92)",
  "color:#e8eef7",
  "font:12px/1.4 ui-sans-serif,system-ui,sans-serif",
  "box-shadow:0 8px 24px rgba(0,0,0,0.35)",
  "pointer-events:auto",
  "white-space:normal",
].join(";");

/**
 * extra.lab_app_mode from the loaded graph, or null.
 * @returns {EzAppMode|null}
 */
function labAppMode() {
  return app.graph?.extra?.lab_app_mode || null;
}

/**
 * Widget labels stamped in extra.linearData.inputs (nodeId:widgetName).
 * @returns {Map<string, string>}
 */
function stampedLabels() {
  // Persist is [nodeId, widgetName, config]. App panel titles use widget.label.
  const labels = new Map();
  const inputs = app.graph?.extra?.linearData?.inputs || [];
  for (const entry of inputs) {
    const nodeId = entry?.[0];
    const widgetName = entry?.[1];
    const config = entry?.[2];
    if (nodeId == null || !widgetName || !config?.label) {
      continue;
    }
    labels.set(`${nodeId}:${widgetName}`, config.label);
  }
  return labels;
}

/**
 * Node class, however this frontend names it. Nodes 2.0 hands comfyClass and
 * leaves type empty, so every class switch has to read both.
 * @param {EzNode|undefined} node
 * @returns {string}
 */
function nodeClass(node) {
  return node?.comfyClass || node?.type || "";
}

/**
 * Widget labels that depend on the node class, keyed "Class:widget". A name
 * three shipped classes share for three different things cannot live in the
 * class-agnostic LABELS map without lying about two of them.
 * @type {Record<string, string>}
 */
const CLASS_LABELS = {
  "EZPodcastScript:flavor": "Script format",
  "EZCinemaRack:flavor": "Prompt model",
  "EZAudioRack:flavor": "Track type",
};

/**
 * Apply stamped or generic labels onto a node's widgets.
 * @param {EzNode} node
 * @returns {void}
 */
function relabelWidgets(node) {
  if (!node?.widgets) {
    return;
  }
  const labels = stampedLabels();
  const ntype = nodeClass(node);
  for (const widget of node.widgets) {
    const stamped = labels.get(`${node.id}:${widget.name}`);
    if (stamped) {
      widget.label = stamped;
      continue;
    }
    if (ntype === "EZNegativePromptEnhance" && widget.name === "enhance") {
      widget.label = "Rewrite negative";
      continue;
    }
    const scoped = CLASS_LABELS[`${ntype}:${widget.name}`];
    if (scoped) {
      widget.label = scoped;
      continue;
    }
    const generic = LABELS[widget.name];
    if (generic) {
      widget.label = generic;
    }
  }
}

/**
 * Write a title onto a node, keeping this chrome out of the way of a title
 * someone else owns. LiteGraph's setTitle repaints; plain assignment is the
 * fallback for a node that does not expose it.
 * @param {EzNode} node
 * @param {string} next Title to apply, or "" to restore the class default
 * @returns {void}
 */
function writeTitle(node, next) {
  if (node[EZ_APPLIED_TITLE] === next) {
    return;
  }
  node[EZ_APPLIED_TITLE] = next;
  if (typeof node.setTitle === "function") {
    node.setTitle(next);
    return;
  }
  node.title = next;
}

/**
 * Give a node a human title when its graph left it wearing the class name.
 * Authored titles win, and two fallbacks of the same class are numbered so a
 * two-pass graph reads "Sampling" and "Sampling - pass 2".
 * @param {EzNode} node
 * @param {Map<string, number>=} seen Fallback titles applied per class so far; when
 *   omitted the count is taken from the nodes already carrying this fallback
 * @returns {void}
 */
function relabelTitle(node, seen) {
  if (!node) {
    return;
  }
  const ntype = nodeClass(node);
  const authored = node.title && node.title !== ntype ? node.title : "";
  if (authored) {
    if (node[EZ_APPLIED_TITLE] === undefined || node[EZ_APPLIED_TITLE] === "") {
      // Never rewrote it, or restored it already: leave the author's words alone.
      node[EZ_APPLIED_TITLE] = authored;
    }
    return;
  }
  const base = NODE_TITLES[ntype];
  if (!base) {
    if (node[EZ_APPLIED_TITLE]) {
      writeTitle(node, "");
    }
    return;
  }
  if (!seen) {
    // A node created after load: count the siblings already wearing this title.
    seen = new Map();
    for (const other of app.graph?.nodes || []) {
      if (other === node || typeof other[EZ_APPLIED_TITLE] !== "string") {
        continue;
      }
      if (other[EZ_APPLIED_TITLE] === base || other[EZ_APPLIED_TITLE].startsWith(`${base} - pass `)) {
        seen.set(ntype, (seen.get(ntype) || 0) + 1);
      }
    }
  }
  const count = (seen.get(ntype) || 0) + 1;
  seen.set(ntype, count);
  writeTitle(node, count === 1 ? base : `${base} - pass ${count}`);
}

/**
 * Relabel every node on the live graph.
 * @returns {void}
 */
function relabelGraph() {
  const seen = new Map();
  for (const node of app.graph?.nodes || []) {
    relabelWidgets(node);
    relabelTitle(node, seen);
  }
}

/**
 * Count save/output nodes used for the occupancy chip progress line.
 * @returns {number}
 */
function countSaveNodes() {
  const nodes = app.graph?.nodes || [];
  return nodes.filter((n) => SAVE_TYPES.has(nodeClass(n))).length;
}

/**
 * Reuse or create the occupancy chip element.
 * @returns {HTMLElement}
 */
function ensureBanner() {
  let el = document.getElementById(BANNER_ID);
  if (el) {
    return el;
  }
  el = document.createElement("div");
  el.id = BANNER_ID;
  el.setAttribute("role", "status");
  document.body.appendChild(el);
  return el;
}

/**
 * Stick the chip into the App widgets host, else pin it under the header.
 * @param {HTMLElement} el
 * @returns {void}
 */
function mountBanner(el) {
  const compact =
    el.dataset.state === "min" ? "padding:4px 10px;width:max-content;cursor:pointer" : "";
  const host = document.querySelector("[data-testid=linear-widgets]");
  if (host) {
    el.style.cssText = [
      "position:sticky",
      "top:0",
      "z-index:5",
      "margin:8px 8px 4px",
      CHIP,
      compact,
    ]
      .filter(Boolean)
      .join(";");
    if (el.parentElement !== host) {
      host.insertBefore(el, host.firstChild);
    }
    return;
  }
  el.style.cssText = [
    "position:fixed",
    "left:12px",
    "top:56px",
    "z-index:40",
    "max-width:min(420px,calc(100vw - 24px))",
    CHIP,
    compact,
  ]
    .filter(Boolean)
    .join(";");
  if (el.parentElement !== document.body) {
    document.body.appendChild(el);
  }
}

/**
 * Escape text for innerHTML banner lines.
 * @param {string|number|null|undefined} value
 * @returns {string}
 */
function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

/**
 * Inject CSS so App Mode widget descriptions wrap instead of truncating.
 * @returns {void}
 */
function ensureDescriptionCss() {
  if (document.getElementById(DESC_STYLE_ID)) {
    return;
  }
  const style = document.createElement("style");
  style.id = DESC_STYLE_ID;
  style.textContent = `
[data-testid="linear-widgets"] .p-form-helper-text,
[data-testid="linear-widgets"] [class*="description"],
[data-testid="linear-widgets"] .widget-info,
[data-testid="linear-widgets"] small {
  white-space: normal !important;
  overflow: visible !important;
  text-overflow: unset !important;
  height: auto !important;
  max-height: none !important;
}
`;
  document.head.appendChild(style);
}

/**
 * Style the occupancy-chip Check models button.
 * @returns {void}
 */
function ensureCheckCss() {
  if (document.getElementById(CHECK_STYLE_ID)) {
    return;
  }
  const style = document.createElement("style");
  style.id = CHECK_STYLE_ID;
  style.textContent = `
#${BANNER_ID} [data-ez-check-models] {
  margin-top: 8px;
  padding: 4px 10px;
  border-radius: 6px;
  border: 1px solid var(--border-color, rgba(255,255,255,0.18));
  background: var(--comfy-menu-bg, rgba(255,255,255,0.08));
  color: inherit;
  font: inherit;
  cursor: pointer;
}
#${BANNER_ID} [data-ez-check-result] {
  margin-top: 6px;
  white-space: pre-wrap;
}
#${BANNER_ID} [data-ez-chip-bar] {
  display: flex;
  justify-content: flex-end;
  gap: 4px;
  margin: -2px -2px 6px;
}
#${BANNER_ID} [data-ez-chip-min],
#${BANNER_ID} [data-ez-chip-close],
#${BANNER_ID} [data-ez-chip-pill] {
  border: 1px solid transparent;
  background: transparent;
  color: inherit;
  font: inherit;
  cursor: pointer;
  pointer-events: auto;
}
#${BANNER_ID} [data-ez-chip-min],
#${BANNER_ID} [data-ez-chip-close] {
  padding: 0 6px;
  border-radius: 4px;
  line-height: 1.4;
}
#${BANNER_ID} [data-ez-chip-pill] {
  padding: 0;
  border: 0;
}
#${BANNER_ID}[data-state="min"] {
  width: max-content;
  cursor: pointer;
}
`;
  document.head.appendChild(style);
}

/**
 * Wire Check models plus minimize, close, and the collapsed pill.
 * @param {HTMLElement} el
 * @returns {void}
 */
function bindChipControls(el) {
  const btn = el.querySelector("[data-ez-check-models]");
  if (btn) {
    btn.addEventListener("click", async (event) => {
      event.preventDefault();
      event.stopPropagation();
      btn.disabled = true;
      modelCheckText = "Checking models...";
      renderBanner(lastStatus);
      try {
        const api = window.ezComfyModelCheck;
        if (!api || typeof api.postCheck !== "function") {
          modelCheckText = "Check models is unavailable (reload Comfy).";
        } else {
          const payload = await api.postCheck(app.graph);
          modelCheckText = String(payload.message || (payload.ok ? "Ready." : "Missing models."));
        }
      } catch (err) {
        modelCheckText = `Check failed: ${err && err.message ? err.message : err}`;
      }
      renderBanner(lastStatus);
    });
  }
  const minimize = el.querySelector("[data-ez-chip-min]");
  if (minimize) {
    minimize.addEventListener("click", (event) => {
      event.preventDefault();
      event.stopPropagation();
      setChipState("min");
      renderBanner(lastStatus);
    });
  }
  const close = el.querySelector("[data-ez-chip-close]");
  if (close) {
    close.addEventListener("click", (event) => {
      event.preventDefault();
      event.stopPropagation();
      setChipState("closed");
      renderBanner(lastStatus);
    });
  }
  const pill = el.querySelector("[data-ez-chip-pill]");
  if (pill) {
    pill.addEventListener("click", (event) => {
      event.preventDefault();
      event.stopPropagation();
      setChipState("open");
      renderBanner(lastStatus);
    });
  }
}

/**
 * Show occupancy, run status, and handoff copy when App Mode is enabled.
 * @param {string} status
 * @returns {void}
 */
function renderBanner(status) {
  lastStatus = status || "";
  const mode = labAppMode();
  const el = ensureBanner();
  if (!mode?.enabled) {
    el.style.display = "none";
    return;
  }
  el.dataset.state = chipState;
  if (chipState === "closed") {
    el.style.display = "none";
    return;
  }
  el.style.display = "block";
  ensureCheckCss();
  mountBanner(el);
  const occupancy = mode.occupancy || "none";
  if (chipState === "min") {
    el.title = "Show occupancy";
    el.innerHTML =
      `<button type="button" data-ez-chip-pill title="Show occupancy">App - ${escapeHtml(occupancy)}</button>`;
    bindChipControls(el);
    return;
  }
  // Own keys only: a bare object answers "constructor" with a function, which
  // would print as a stop line.
  const stop = Object.prototype.hasOwnProperty.call(OCCUPANCY_STOP, occupancy)
    ? OCCUPANCY_STOP[occupancy]
    : "check the Note";
  const chain = Array.isArray(mode.handoff) ? mode.handoff : [];
  const shown = chain.slice(0, HANDOFF_SHOWN);
  const dropped = chain.length - shown.length;
  const handoff =
    shown.join(" - ") +
    (dropped > 0 ? ` (+${dropped} more in the graph Note)` : "");
  const extra = app.graph?.extra || {};
  const summary = String(extra.lab_description || "").trim();
  const qualityCaption = String(extra.lab_quality_caption || "").trim();
  const lines = [
    `<strong>${escapeHtml(occupancy)}</strong> - stop ${escapeHtml(stop)}. One GB10 job.`,
  ];
  if (summary) {
    lines.push(escapeHtml(summary));
  }
  if (qualityCaption) {
    lines.push(escapeHtml(qualityCaption));
  }
  if (status) {
    lines.push(escapeHtml(status));
  }
  if (handoff) {
    lines.push(`Next: ${escapeHtml(handoff)}`);
  }
  const album = extra.lab_album;
  if (album?.role === "album" && album.artist_slug && album.album_slug) {
    lines.push(
      `Full album: bazelisk run //:manage -- album-render --album ${escapeHtml(album.artist_slug)}/${escapeHtml(album.album_slug)} --art skip|upload|generate`,
    );
  }
  el.title = summary || qualityCaption || "";
  const checkResult = modelCheckText
    ? `<div data-ez-check-result>${escapeHtml(modelCheckText).replaceAll("\n", "<br>")}</div>`
    : "";
  el.innerHTML = [
    '<div data-ez-chip-bar>',
    '<button type="button" data-ez-chip-min title="Minimize" aria-label="Minimize">-</button>',
    '<button type="button" data-ez-chip-close title="Close" aria-label="Close">x</button>',
    "</div>",
    lines.join("<br>"),
    checkResult,
    '<div><button type="button" data-ez-check-models>Check models</button></div>',
  ].join("");
  bindChipControls(el);
}

app.registerExtension({
  name: "ez_studio_app.chrome",
  /**
   * Relabel widgets as each node is created.
   * @param {EzNode} node
   * @returns {Promise<void>}
   */
  async nodeCreated(node) {
    relabelWidgets(node);
    relabelTitle(node);
  },
  /**
   * Mount the occupancy chip and subscribe to graph/execution events.
   * @returns {Promise<void>}
   */
  async setup() {
    ensureDescriptionCss();
    ensureCheckCss();
    let done = 0;
    const api = app.api;
    const graph = app.graph;
    if (graph?.addEventListener) {
      graph.addEventListener("configured", () => {
        relabelGraph();
        revealClosedChip();
        renderBanner("");
      });
    }
    const observer = new MutationObserver(() => {
      const el = document.getElementById(BANNER_ID);
      if (el && el.style.display !== "none") {
        mountBanner(el);
      }
    });
    observer.observe(document.body, { childList: true, subtree: true });
    if (!api?.addEventListener) {
      renderBanner("");
      return;
    }
    api.addEventListener("execution_start", () => {
      done = 0;
      const total = countSaveNodes();
      revealClosedChip();
      renderBanner(total ? `Running - 0 of ${total} outputs` : "Running...");
    });
    api.addEventListener("executed", ({ detail }) => {
      const node = app.graph?.getNodeById?.(detail?.node);
      if (node && SAVE_TYPES.has(nodeClass(node))) {
        done += 1;
      }
      const total = countSaveNodes();
      if (total) {
        revealClosedChip();
        renderBanner(`Still ${Math.min(done, total)} of ${total}`);
      }
    });
    api.addEventListener("execution_success", () => {
      const total = countSaveNodes();
      revealClosedChip();
      renderBanner(total ? `Done - ${total} of ${total}` : "Done");
    });
    api.addEventListener("execution_error", () => {
      revealClosedChip();
      renderBanner("Run failed - open the graph Note for occupancy and next steps.");
    });
    relabelGraph();
    renderBanner("");
  },
});
