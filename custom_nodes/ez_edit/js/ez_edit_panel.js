/**
 * Editing lane panel: agent chat, timeline, browser renderer, laptop MCP.
 *
 * Hand-rolled DOM only (the way the Outputs and Feedback sidebars are): no
 * component library, nothing that can block a queue. Every class is
 * `.ez-edit*`; the stylesheet is `ez_edit.css` with an inline fallback when the
 * static file 404s. The panel registers a tab in the ComfyUI sidebar rail
 * through `app.extensionManager` when the frontend offers it - which side that
 * rail sits on is the user's ComfyUI sidebar setting - and falls back to a
 * right-docked floating aside otherwise, so it survives older frontends.
 *
 * Contract: only the pinned routes are called (/ez_edit/state, /ops, /import,
 * /render, /chat, /exec/pending, /exec/result, /local_tools/*, /export_edl).
 * Every fetch is relative, so it hits the same origin as ComfyUI. Server text
 * is rendered with textContent only - never innerHTML, never eval.
 *
 * Cutting does not need the agent: the Clips table is selectable and the Clip
 * and Graphics rows post the same ordered op list the agent and the MCP
 * server send, so trim, reorder, track, gain, transition, overlay, caption,
 * and EDL handoff all work with the model sidecar down.
 *
 * The client executor draws the timeline onto a canvas (track stacking,
 * fade/wipe transitions, text/image overlays, captions) and records it with
 * MediaRecorder. The laptop-local MCP section speaks Streamable-HTTP MCP
 * straight from the browser and refuses any endpoint that is not loopback.
 */
import { app } from "../../scripts/app.js";

/**
 * Transition entering a clip, as the server stores it.
 * @typedef {Object} EzTransition
 * @property {string=} kind cut, fade, or wipe.
 * @property {number=} duration_s Seconds the transition takes.
 */

/**
 * One clip of an edit project, as the state route returns it.
 * @typedef {Object} EzClip
 * @property {string=} id Clip id the video pool keys on.
 * @property {string=} label Name shown in the timeline table.
 * @property {string=} source Output-relative path of the clip media.
 * @property {number=} in_s First source second the clip uses.
 * @property {number=} out_s Last source second the clip uses.
 * @property {number=} track Compositing plane; 0 is the base.
 * @property {number=} gain Clip audio gain; 1 when absent.
 * @property {EzTransition=} transition Transition entering this clip.
 */

/**
 * Text or image overlay the client renderer paints over the timeline.
 * @typedef {Object} EzOverlay
 * @property {string=} id Overlay id the remove op names.
 * @property {string=} kind text or image.
 * @property {string=} text Words to draw when kind is text.
 * @property {string=} source Output-relative path when kind is image.
 * @property {number=} at_s Timeline second it appears.
 * @property {number=} dur_s Seconds it stays up.
 * @property {number=} x Left edge, 0..1 of the frame width.
 * @property {number=} y Top edge, 0..1 of the frame height.
 * @property {number=} size Height as a fraction of the frame.
 */

/**
 * One caption line of the caption band.
 * @typedef {Object} EzCaption
 * @property {string=} id Caption id the remove op names.
 * @property {number=} at_s Timeline second it appears.
 * @property {number=} dur_s Seconds it stays up.
 * @property {string=} text Words to draw.
 */

/**
 * Edit project as /ez_edit/state returns it. The panel never writes a field
 * back, so all of them stay optional.
 * @typedef {Object} EzProject
 * @property {string=} id Project id the panel pins to the URL.
 * @property {string=} title Title; slugged into the download filename.
 * @property {number=} fps Frame rate the client renderer records at.
 * @property {number=} width Stage width in px.
 * @property {number=} height Stage height in px.
 * @property {EzClip[]=} clips Clips in timeline order.
 * @property {EzOverlay[]=} overlays Overlays to paint per frame.
 * @property {EzCaption[]=} captions Caption band lines.
 */

/**
 * One plan segment buildPlan laid out on the timeline.
 * @typedef {Object} EzPlanSeg
 * @property {EzClip=} clip The clip this segment came from.
 * @property {number=} inS First source second, floored at 0.
 * @property {number=} outS Last source second, never below inS.
 * @property {number=} dur Timeline seconds the segment occupies.
 * @property {number=} start Timeline second the segment starts.
 * @property {number=} track Compositing plane; 0 is the base.
 * @property {number=} gain Clip audio gain.
 */

/**
 * Normalized transition transitionOf hands back to the renderer.
 * @typedef {Object} EzTransitionSpec
 * @property {string} kind cut, fade, or wipe.
 * @property {number} duration_s Non-negative seconds the transition takes.
 */

/**
 * One chat transcript row the panel keeps in memory.
 * @typedef {Object} EzThreadRow
 * @property {string=} kind user, assistant, tool, or error.
 * @property {string=} text Row text, rendered with textContent only.
 */

/**
 * One chat history turn posted to /ez_edit/chat.
 * @typedef {Object} EzHistoryTurn
 * @property {string=} role user or assistant.
 * @property {string=} content Turn text.
 */

/**
 * One job row the state route lists.
 * @typedef {Object} EzJob
 * @property {string=} id Job id the executor claims and reports on.
 * @property {string=} project_id Project the job renders.
 * @property {string=} kind Job kind shown in the jobs table.
 * @property {string=} state pending, ok, or failed.
 * @property {string=} mode server or client renderer.
 * @property {string=} message Failure or result text.
 */

/**
 * One tool the laptop-local MCP endpoint exposed, ready for the sync route.
 * @typedef {Object} EzDiscoveredTool
 * @property {string=} server_id host-port id the tool came from.
 * @property {string=} server_url endpoint it was discovered on.
 * @property {string=} name Tool name.
 * @property {string=} description Tool description.
 * @property {EzJsonMap=} input_schema JSON Schema for the arguments.
 */

/**
 * One laptop-local MCP server row stored under the MCP pref.
 * @typedef {Object} EzServerRow
 * @property {string} url Streamable-HTTP endpoint, loopback only.
 * @property {string=} id host-port id shown in the list.
 * @property {boolean=} enabled Whether the relay may call this server.
 * @property {EzDiscoveredTool[]=} tools Last discovered tool list.
 * @property {string=} error Reason the last discovery failed, or "".
 * @property {string=} updated_at ISO stamp of the last discovery.
 */

/**
 * One local tool call the relay route handed this browser.
 * @typedef {Object} EzToolCall
 * @property {string=} call_id Id to report the result against.
 * @property {string=} server_url Endpoint to call.
 * @property {string=} name Tool to invoke.
 * @property {EzJsonMap=} args Tool arguments.
 */

/**
 * One tool call the agent loop traced back from /ez_edit/chat.
 * @typedef {Object} EzToolTrace
 * @property {string=} name Tool name.
 * @property {boolean=} ok Whether the call returned without error.
 * @property {string=} summary One-line result, truncated for the chat row.
 */

/**
 * Error apiError raises for any route failure, so a catch can report where it
 * came from.
 * @typedef {Object} EzCallError
 * @property {string=} message Human-readable failure.
 * @property {string=} endpoint Route that failed.
 * @property {number=} status HTTP status, 0 when the route never answered.
 */

/**
 * JSON body this panel POSTs to an ez_edit route. Each route documents its own
 * keys, so the map stays open and is serialized straight to the route.
 * @typedef {Object<string, *>} EzJsonBody
 */

/**
 * Open JSON object a route or MCP endpoint round-trips; the panel reads a
 * couple of keys and hands the rest back untouched.
 * @typedef {Object<string, *>} EzJsonMap
 */

/**
 * Parsed body of an ez_edit route. Every route fills only its own keys, so all
 * of them stay optional.
 * @typedef {Object} EzRouteBody
 * @property {boolean=} ok false when the route refused.
 * @property {string=} error Reason the route refused.
 * @property {EzProject=} project Project /ez_edit/state loaded.
 * @property {EzJob[]=} jobs Jobs /ez_edit/state listed.
 * @property {EzHistoryTurn[]=} history Chat history to carry forward.
 * @property {string=} reply Assistant text from /ez_edit/chat.
 * @property {EzToolTrace[]=} trace Tool calls the agent loop made.
 * @property {EzToolCall[]=} calls Local tool calls awaiting this browser.
 * @property {EzClip=} clip Clip /ez_edit/import added.
 * @property {EzJob=} job Job /ez_edit/render queued.
 * @property {string=} path Handoff file /ez_edit/export_edl wrote.
 * @property {string=} format EDL container /ez_edit/export_edl wrote ("json" or "cmx").
 */

/**
 * One JSON-RPC message this panel sends a local MCP endpoint.
 * @typedef {Object} EzMcpRequest
 * @property {string=} jsonrpc Protocol marker, always "2.0".
 * @property {number|string=} id Request id to match the answer on.
 * @property {string=} method Method to run.
 * @property {EzJsonMap=} params Method parameters.
 */

/**
 * One JSON-RPC answer parsed out of a JSON or SSE body.
 * @typedef {Object} EzMcpPayload
 * @property {number|string=} id Request id this payload answers.
 * @property {EzJsonMap=} result Success payload.
 * @property {EzJsonMap=} error Failure payload.
 */

/**
 * mcpPost result: the JSON-RPC answer plus the session header to reuse.
 * @typedef {Object} EzMcpReply
 * @property {EzMcpPayload} body The matching JSON-RPC payload.
 * @property {string} sessionId Mcp-Session-Id to send next time.
 */

/**
 * Clip media the renderer draws: an HTMLVideoElement or an HTMLImageElement,
 * read for videoWidth/naturalWidth, so the open map shape is the honest one.
 * @typedef {Object<string, *>} EzMediaSource
 */

/**
 * One tool a local MCP endpoint listed in tools/list.
 * @typedef {Object} EzMcpTool
 * @property {string=} name Tool name.
 * @property {string=} description Tool description.
 * @property {EzJsonMap=} inputSchema JSON Schema for the arguments.
 */

/**
 * One per-clip gain node the audio rig holds while a run plays.
 * @typedef {Object} EzGainEntry
 * @property {EzPlanSeg} seg Segment this gain belongs to.
 * @property {GainNode} gain Gain node driving that clip.
 */

/**
 * Audio graph attachAudio builds for one run, kept so gains can follow the
 * playing clip.
 * @typedef {Object} EzAudioRig
 * @property {AudioContext} ctx Context the nodes live in.
 * @property {MediaStreamAudioDestinationNode} dest Recorder destination.
 * @property {EzGainEntry[]} gains One gain per clip with audio.
 */

/**
 * Options stepTimeline takes for one play or record pass.
 * @typedef {Object} EzStepOpts
 * @property {number=} token playToken this pass must still own to continue.
 * @property {((seg: EzPlanSeg) => void)=} onSegment Called as each starts.
 * @property {number=} fps Frames per second to pace against.
 */

/**
 * Options refreshState takes.
 * @typedef {Object} EzRefreshOpts
 * @property {boolean=} quiet Keep the status line as it is.
 */

/**
 * Labelled input row makeField built.
 * @typedef {Object} EzField
 * @property {HTMLElement} row Row wrapper holding label and input.
 * @property {HTMLInputElement} input The input element.
 */

/**
 * Titled section makeSection built.
 * @typedef {Object} EzSection
 * @property {HTMLElement} section The section element.
 * @property {HTMLElement} body Body the caller fills.
 */

/**
 * Captioned key/value table makeTable built.
 * @typedef {Object} EzTable
 * @property {HTMLElement} wrap Wrapper holding the caption and table.
 * @property {HTMLElement} body The tbody rows go into.
 */

/**
 * Mounted UI references the panel paints into. mount() fills the fields one at
 * a time, so each of them is absent until the mount reaches it.
 * @typedef {Object} EzUi
 * @property {HTMLElement=} root Panel element the mount built.
 * @property {HTMLElement=} status Status line.
 * @property {HTMLElement=} chatList Chat transcript list.
 * @property {HTMLTextAreaElement=} chatInput Chat box.
 * @property {HTMLElement=} stage Stage the video and canvas sit in.
 * @property {HTMLCanvasElement=} canvas Timeline canvas the renderer draws on.
 * @property {HTMLElement=} clipsBody tbody of the clips table.
 * @property {HTMLElement=} overlaysBody tbody of the overlays table.
 * @property {HTMLElement=} captionsBody tbody of the captions table.
 * @property {HTMLElement=} jobsBody tbody of the jobs table.
 * @property {HTMLElement=} mcpList Local MCP server list.
 * @property {HTMLButtonElement[]=} modeButtons Server/client chips.
 * @property {HTMLElement=} selectedLine Names the clip the controls act on.
 * @property {HTMLInputElement=} trimIn Clip in-point field, seconds.
 * @property {HTMLInputElement=} trimOut Clip out-point field, seconds.
 * @property {HTMLInputElement=} trackField Compositing plane field.
 * @property {HTMLInputElement=} gainField Clip audio gain field.
 * @property {HTMLSelectElement=} transitionKind cut, fade, or wipe.
 * @property {HTMLInputElement=} transitionDur Transition length, seconds.
 * @property {HTMLButtonElement=} transitionButton Set transition (never clip 1).
 * @property {HTMLButtonElement[]=} clipButtons Disabled until a clip is picked.
 * @property {HTMLInputElement=} graphicsText Overlay or caption text.
 * @property {HTMLInputElement=} graphicsAt Appears at, seconds.
 * @property {HTMLInputElement=} graphicsDur Stays up, seconds.
 * @property {HTMLInputElement=} importLabel Label for the next import.
 * @property {HTMLInputElement=} importTrack Track for the next import.
 * @property {HTMLSelectElement=} edlFormat json or cmx handoff.
 */

/**
 * Panel state, shared by every mounted copy of the panel.
 * @typedef {Object} EzPanelState
 * @property {string} projectId Project the panel shows.
 * @property {EzProject|null} project Loaded project, or null.
 * @property {EzJob[]} jobs Jobs the state route listed.
 * @property {boolean} enabled Editing lane on for this ComfyUI.
 * @property {string} mode server or client renderer for this project.
 * @property {EzHistoryTurn[]} history Chat history carried to the route.
 * @property {EzThreadRow[]} thread Chat transcript in memory.
 * @property {boolean} chatBusy A chat turn is in flight.
 * @property {string} busy Label of the action in flight, "" when idle.
 * @property {string} note Last status note.
 * @property {boolean} execConnected A client executor is polling.
 * @property {boolean} execBusy This browser is rendering a job.
 * @property {boolean} relayOn The local-tool relay is running.
 * @property {boolean} relayBusy A relay poll is in flight.
 * @property {EzServerRow[]} servers Laptop-local MCP servers.
 * @property {boolean} playing A preview is running.
 * @property {number} playToken Owner token of the current play pass.
 * @property {boolean} docked Panel docked in the sidebar.
 * @property {number} tick Poll counter.
 * @property {number} timer Poll interval handle.
 * @property {string} clientId Stable per-tab client id.
 * @property {string} selectedClipId Clip the clip controls act on, "" none.
 * @property {string} selectedOverlayId Overlay the graphics controls remove.
 * @property {string} selectedCaptionId Caption the graphics controls remove.
 * @property {AudioContext=} audioCtx Audio context, made on first render.
 * @property {Set<string>=} seenJobs Job ids already claimed.
 */

const TAB_ID = "ez-edit";
const STYLE_ID = "ez-edit-css";
const FLOAT_ID = "ez-edit-floating";
// App Mode replaces the node canvas with a widget form and drops the sidebar
// rail, so the tab has nowhere to live: the launcher and pane below are the
// way in when the widgets host is what the page renders.
const APP_HOST_SELECTOR = "[data-testid=linear-widgets]";
const APP_LAUNCH_ID = "ez-edit-app-launch";
const APP_PANE_ID = "ez-edit-app-pane";
const PREF_MODE = "ez-comfy.edit.mode.";
const PREF_SERVERS = "ez-comfy.edit.mcp";
const KEY_CLIENT = "ez-comfy.edit.client_id";
const POLL_MS = 1000;
const STATE_EVERY = 5;
const LOAD_WAIT_MS = 4000;
const DEFAULT_FPS = 24;
const MAX_RENDER_MS = 300000;
const MCP_PROTOCOL_VERSION = "2024-11-05";
const MCP_ACCEPT = "application/json, text/event-stream";
const LOOPBACK_HOSTS = ["127.0.0.1", "localhost", "::1"];
const RECORDER_MIMES = [
  "video/webm;codecs=vp9,opus",
  "video/webm;codecs=vp8,opus",
  "video/webm;codecs=vp9",
  "video/webm;codecs=vp8",
  "video/webm",
];

const FALLBACK_CSS = `
.ez-edit { display:flex; flex-direction:column; gap:8px; padding:8px; height:100%; overflow:auto; box-sizing:border-box; font:12px/1.45 ui-sans-serif,system-ui,sans-serif; }
.ez-edit [hidden] { display:none; }
.ez-edit h3 { margin:0 0 4px; font-size:12px; }
.ez-edit button, .ez-edit input, .ez-edit textarea { font:inherit; }
.ez-edit-row { display:flex; gap:6px; flex-wrap:wrap; align-items:center; }
.ez-edit-btn { padding:3px 8px; border-radius:6px; border:1px solid rgba(255,255,255,.16); background:rgba(255,255,255,.06); cursor:pointer; }
.ez-edit-btn:disabled { opacity:.45; cursor:not-allowed; }
.ez-edit-table tbody tr[role="button"] { cursor:pointer; }
.ez-edit-table tr.ez-edit-row-selected td { background:rgba(120,170,255,.22); }
.ez-edit-chip.is-active { outline:1px solid currentColor; }
.ez-edit-chat { display:flex; flex-direction:column; gap:4px; max-height:220px; overflow:auto; }
.ez-edit-msg { padding:4px 6px; border-radius:6px; background:rgba(255,255,255,.05); white-space:pre-wrap; }
.ez-edit-msg.is-error { color:#f0a0a0; }
.ez-edit-msg.is-tool { opacity:.8; }
.ez-edit-stage { position:relative; background:#000; }
.ez-edit-video, .ez-edit-canvas { display:block; width:100%; height:auto; }
.ez-edit-canvas { position:absolute; inset:0; pointer-events:none; }
.ez-edit-table { width:100%; border-collapse:collapse; }
.ez-edit-table td { padding:2px 4px; border-bottom:1px solid rgba(255,255,255,.08); }
.ez-edit-floating { position:fixed; top:0; right:0; height:100vh; width:min(420px,100vw); z-index:9999; overflow:auto; background:var(--comfy-menu-bg,#1e1e1e); border-left:1px solid rgba(255,255,255,.14); }
.ez-edit-topbar { position:fixed; top:8px; right:8px; z-index:9998; }
`;

/**
 * Panel state, shared by every mounted copy of the panel.
 * @type {EzPanelState}
 */
const state = {
  projectId: "",
  project: null,
  jobs: [],
  enabled: true,
  mode: "server",
  history: [],
  thread: [],
  chatBusy: false,
  busy: "",
  note: "",
  execConnected: false,
  execBusy: false,
  relayOn: false,
  relayBusy: false,
  servers: [],
  playing: false,
  playToken: 0,
  docked: false,
  tick: 0,
  timer: 0,
  clientId: "",
  selectedClipId: "",
  selectedOverlayId: "",
  selectedCaptionId: "",
};

/**
 * The mounted UI references, or null while unmounted.
 * @type {EzUi|null}
 */
let ui = null;

/**
 * The App Mode chrome handles. The pane can leave the document with the widgets
 * host that took it, so the handles are the second guard behind the id lookup,
 * and the watcher and the graph listener are held so destroy can stop both, and
 * a second setup cannot arm a second of either.
 * @typedef {Object} EzAppChrome
 * @property {HTMLElement|null} launch The fixed launcher, null in graph mode.
 * @property {HTMLElement|null} pane The docked pane, null in graph mode.
 * @property {MutationObserver|null} observer The watcher that re-checks the host.
 * @property {(() => void)|null} listener The graph `configured` listener.
 * @property {boolean} filled True once the pane body has been rendered.
 * @property {boolean} destroyed True once destroy has taken the chrome down.
 */
/**
 * What the panel publishes for an operator to take the chrome down again.
 * @typedef {Object} EzAppChromeHandle
 * @property {() => void} destroy Removes the launcher and the pane.
 */
/**
 * @type {EzAppChrome}
 */
const appChrome = {
  launch: null,
  pane: null,
  observer: null,
  listener: null,
  filled: false,
  destroyed: false,
};

/** Pool of one detached <video> per clip id, reused across plays. */
const videoPool = new Map();

/** Cache of decoded overlay images by source. */
const imagePool = new Map();

/**
 * Backend URL, honoring Comfy's api prefix when present.
 * @param {string} path Root-relative route path.
 * @returns {string} The fetchable URL.
 */
function apiUrl(path) {
  if (app && app.api && typeof app.api.apiURL === "function") {
    return app.api.apiURL(path);
  }
  return path;
}

/**
 * Comfy /view URL for a path under the output dir.
 * @param {string} rel Output-relative path.
 * @returns {string} The view URL.
 */
function viewUrl(rel) {
  const parts = String(rel || "").replace(/\\/g, "/").split("/").filter(Boolean);
  const filename = parts.pop() || "";
  const subfolder = parts.join("/");
  const query = new URLSearchParams();
  query.set("filename", filename);
  query.set("type", "output");
  query.set("subfolder", subfolder);
  return apiUrl("/view?" + query.toString());
}

/**
 * Playable URL for a clip or overlay source (path under COMFY_OUTPUT_DIR).
 * @param {string} source Clip/overlay source path.
 * @returns {string} A URL, or "" when there is nothing to play.
 */
function mediaUrl(source) {
  const raw = String(source || "").trim();
  if (!raw) {
    return "";
  }
  if (/^(https?:|blob:|data:)/i.test(raw)) {
    return raw;
  }
  const slashed = raw.replace(/\\/g, "/");
  const marker = "/outputs/";
  const at = slashed.lastIndexOf(marker);
  const rel = at >= 0 ? slashed.slice(at + marker.length) : slashed.replace(/^\/+/, "");
  return viewUrl(rel);
}

/**
 * Persist a localStorage string; ignore quota / private-mode failures.
 * @param {string} key Storage key.
 * @param {string} value Stored value.
 * @returns {void}
 */
function storePref(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch (_err) {
    /* private mode must not break the panel */
  }
}

/**
 * Read a localStorage string.
 * @param {string} key Storage key.
 * @returns {string} The stored value, or "".
 */
function readPref(key) {
  try {
    return String(localStorage.getItem(key) || "");
  } catch (_err) {
    return "";
  }
}

/**
 * Read a JSON preference with a fallback.
 * @param {string} key Storage key.
 * @template T Value shape the caller expects.
 * @param {T} fallback Value when absent or unparsable.
 * @returns {T} The parsed value.
 */
function readJsonPref(key, fallback) {
  const raw = readPref(key);
  if (!raw) {
    return fallback;
  }
  try {
    const parsed = JSON.parse(raw);
    return parsed == null ? fallback : parsed;
  } catch (_err) {
    return fallback;
  }
}

/**
 * Write a JSON preference.
 * @param {string} key Storage key.
 * @param {EzServerRow[]} value Value to serialize.
 * @returns {void}
 */
function writeJsonPref(key, value) {
  try {
    storePref(key, JSON.stringify(value));
  } catch (_err) {
    /* ignore */
  }
}

/**
 * Fresh random id (crypto when present, Math.random otherwise).
 * @returns {string} An id string.
 */
function newId() {
  try {
    if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
      return String(crypto.randomUUID());
    }
  } catch (_err) {
    /* fall through */
  }
  return "c-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
}

/**
 * Stable per-tab client id (sessionStorage, so reloads keep it).
 * @returns {string} The client id.
 */
function clientId() {
  if (state.clientId) {
    return state.clientId;
  }
  let id = "";
  try {
    id = String(sessionStorage.getItem(KEY_CLIENT) || "");
  } catch (_err) {
    id = "";
  }
  if (!id) {
    id = newId();
    try {
      sessionStorage.setItem(KEY_CLIENT, id);
    } catch (_err) {
      /* in-memory only for this tab */
    }
  }
  state.clientId = id;
  return id;
}

/**
 * localStorage key that pins the render mode for one project.
 * @param {string} projectId Project id.
 * @returns {string} Storage key.
 */
function modeKey(projectId) {
  return PREF_MODE + String(projectId || "default");
}

/**
 * Stored render mode for a project.
 * @param {string} projectId Project id.
 * @returns {string} "server" or "client".
 */
function loadMode(projectId) {
  return readPref(modeKey(projectId)) === "client" ? "client" : "server";
}

/**
 * Persist the render mode for a project.
 * @param {string} projectId Project id.
 * @param {string} mode "server" or "client".
 * @returns {void}
 */
function saveMode(projectId, mode) {
  storePref(modeKey(projectId), mode === "client" ? "client" : "server");
}

/**
 * Seconds as "12.3s".
 * @param {string|number|null|undefined} value Seconds.
 * @returns {string} Display text.
 */
function formatSeconds(value) {
  const num = Number(value);
  if (!Number.isFinite(num)) {
    return "-";
  }
  return num.toFixed(1) + "s";
}

/**
 * Clamp a size read from user input.
 * @param {string|number|null|undefined} value Requested size.
 * @param {number} min Lower bound.
 * @param {number} max Upper bound.
 * @param {number} fallback Value when unusable.
 * @returns {number} The clamped integer.
 */
function clampSize(value, min, max, fallback) {
  const num = Math.round(Number(value));
  if (!Number.isFinite(num) || num <= 0) {
    return fallback;
  }
  return Math.min(max, Math.max(min, num));
}

/**
 * Monotonic-ish wall clock in ms, safe without performance.now.
 * @returns {number} Milliseconds.
 */
function nowMs() {
  try {
    if (typeof performance !== "undefined" && typeof performance.now === "function") {
      return performance.now();
    }
  } catch (_err) {
    /* fall through */
  }
  return Date.now();
}

/**
 * Await a bounded sleep.
 * @param {number} ms Milliseconds.
 * @returns {Promise<void>} Resolves after the delay.
 */
function sleep(ms) {
  return new Promise((resolve) => {
    window.setTimeout(resolve, Math.max(0, Number(ms) || 0));
  });
}

/**
 * Await roughly one frame at the project frame rate.
 * @param {number} fps Target frames per second.
 * @returns {Promise<void>} Resolves on the next frame or the frame budget.
 */
function nextFrame(fps) {
  const frameMs = 1000 / (Number(fps) > 0 ? Number(fps) : DEFAULT_FPS);
  return new Promise((resolve) => {
    let done = false;
    const finish = () => {
      if (done) {
        return;
      }
      done = true;
      resolve();
    };
    window.setTimeout(finish, frameMs);
    if (typeof requestAnimationFrame === "function") {
      requestAnimationFrame(finish);
    }
  });
}

/**
 * Attach the stylesheet once, with an inline fallback on 404.
 * @returns {void}
 */
function ensureCss() {
  if (document.getElementById(STYLE_ID)) {
    return;
  }
  const link = document.createElement("link");
  link.id = STYLE_ID;
  link.rel = "stylesheet";
  try {
    link.href = new URL("./ez_edit.css", import.meta.url).href;
  } catch (_err) {
    link.href = "";
  }
  link.addEventListener("error", () => {
    if (document.getElementById(STYLE_ID + "-inline")) {
      return;
    }
    const style = document.createElement("style");
    style.id = STYLE_ID + "-inline";
    style.textContent = FALLBACK_CSS;
    document.head.appendChild(style);
  });
  document.head.appendChild(link);
}

/**
 * Create a panel button.
 * @param {string} label Button text.
 * @param {string} className Class list.
 * @param {function(Event=): void} onClick Click handler.
 * @returns {HTMLButtonElement} The button.
 */
function makeButton(label, className, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = className;
  button.textContent = label;
  if (typeof onClick === "function") {
    button.addEventListener("click", onClick);
  }
  return button;
}

/**
 * Create an element with a class and optional text.
 * @param {string} tag Tag name.
 * @param {string} className Class list.
 * @param {string} [text] textContent to set.
 * @returns {HTMLElement} The element.
 */
function makeEl(tag, className, text) {
  const el = document.createElement(tag);
  if (className) {
    el.className = className;
  }
  if (text != null) {
    el.textContent = String(text);
  }
  return el;
}

/**
 * Create a labelled input row.
 * @param {string} label Field label.
 * @param {string} type Input type.
 * @param {string} value Initial value.
 * @param {string} placeholder Placeholder text.
 * @returns {EzField} `{row, input}` elements.
 */
function makeField(label, type, value, placeholder) {
  const row = makeEl("div", "ez-edit-row");
  if (label) {
    row.appendChild(makeEl("span", "ez-edit-label", label));
  }
  const input = document.createElement("input");
  input.type = type || "text";
  input.className = "ez-edit-input";
  input.value = value == null ? "" : String(value);
  if (placeholder) {
    input.placeholder = placeholder;
  }
  input.setAttribute("aria-label", label || placeholder || "input");
  row.appendChild(input);
  return { row, input };
}

/**
 * Create a labelled select row.
 * @param {string} label Label text.
 * @param {string[]} options Values the select may carry.
 * @param {string} [value] Initial value.
 * @returns {{row: HTMLElement, input: HTMLSelectElement}} `{row, input}` elements.
 */
function makeSelect(label, options, value) {
  const row = makeEl("div", "ez-edit-row");
  if (label) {
    row.appendChild(makeEl("span", "ez-edit-label", label));
  }
  const select = document.createElement("select");
  select.className = "ez-edit-input";
  options.forEach((option) => {
    const item = document.createElement("option");
    item.value = String(option);
    item.textContent = String(option);
    select.appendChild(item);
  });
  if (value != null) {
    select.value = String(value);
  }
  select.setAttribute("aria-label", label || "select");
  row.appendChild(select);
  return { row, input: select };
}

/**
 * Create a titled section.
 * @param {string} title Heading text.
 * @returns {EzSection} `{section, body}` elements.
 */
function makeSection(title) {
  const section = makeEl("section", "ez-edit-section");
  const head = makeEl("h3", "ez-edit-heading", title);
  const body = makeEl("div", "ez-edit-body");
  section.appendChild(head);
  section.appendChild(body);
  return { section, body };
}

/**
 * Normalize a route failure into an Error with the endpoint attached.
 * @param {EzRouteBody} data Parsed body.
 * @param {string} path Route path.
 * @param {number} [status] HTTP status.
 * @returns {Error} The error to throw.
 */
function apiError(data, path, status) {
  const message = (data && data.error) || "request failed";
  const error = new Error(String(message));
  error.endpoint = path;
  error.status = Number(status) || 0;
  return error;
}

/**
 * Fetch JSON from an ez_edit route.
 * @param {string} path Root-relative route.
 * @param {RequestInit} [init] Fetch init.
 * @returns {Promise<EzRouteBody>} The parsed body.
 */
async function fetchJson(path, init) {
  const response = await fetch(apiUrl(path), init);
  let data = {};
  try {
    data = await response.json();
  } catch (_err) {
    data = {};
  }
  if (!response.ok) {
    throw apiError(data, path, response.status);
  }
  return data;
}

/**
 * POST a JSON body to an ez_edit route.
 * @param {string} path Root-relative route.
 * @param {EzJsonBody} body Request body.
 * @returns {Promise<EzRouteBody>} The parsed body.
 */
function postJson(path, body) {
  return fetchJson(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });
}

/**
 * One-line rendering of a caught error.
 * @param {EzCallError|null|undefined} err The caught value.
 * @returns {string} Display text.
 */
function errLine(err) {
  const base = String((err && err.message) || err || "failed");
  const endpoint = err && err.endpoint ? " (" + err.endpoint + ")" : "";
  const status = err && err.status ? " HTTP " + err.status : "";
  return base + status + endpoint;
}

/**
 * One tool-trace line from the agent loop.
 * @param {EzToolTrace} trace A ToolCallTrace.
 * @returns {string} Display text.
 */
function traceLine(trace) {
  const name = String((trace && trace.name) || "?");
  const ok = trace && trace.ok ? "ok" : "FAILED";
  const summary = String((trace && trace.summary) || "").replace(/\s+/g, " ").slice(0, 300);
  return name + " [" + ok + "] " + summary;
}

/**
 * Post a status note and repaint.
 * @param {string} text Status text.
 * @returns {void}
 */
function setStatus(text) {
  state.note = String(text || "");
  renderStatus();
}

/**
 * Lay the clips out sequentially for preview and client render.
 *
 * One lane, array order; `track` is the compositing order (0 = base plane).
 * @param {EzProject} project The edit project.
 * @returns {EzPlanSeg[]} Segments `{clip, inS, outS, dur, start, track, gain}`.
 */
function buildPlan(project) {
  const clips = project && Array.isArray(project.clips) ? project.clips : [];
  const out = [];
  let cursor = 0;
  clips.forEach((clip) => {
    const inS = Math.max(0, Number(clip && clip.in_s) || 0);
    const outS = Math.max(inS, Number(clip && clip.out_s) || 0);
    const span = outS - inS;
    const dur = span > 0 ? span : 0.2;
    out.push({
      clip,
      inS,
      outS,
      dur,
      start: cursor,
      track: Number(clip && clip.track) || 0,
      gain: Number.isFinite(Number(clip && clip.gain)) ? Number(clip.gain) : 1,
    });
    cursor += dur;
  });
  return out;
}

/**
 * Transition entering a clip, normalized.
 * @param {EzPlanSeg} seg A plan segment.
 * @returns {EzTransitionSpec} `{kind, duration_s}`.
 */
function transitionOf(seg) {
  const raw = (seg && seg.clip && seg.clip.transition) || {};
  const kind = String(raw.kind || "cut");
  const duration = Number(raw.duration_s);
  return { kind, duration_s: Number.isFinite(duration) ? Math.max(0, duration) : 0 };
}

/**
 * Segments visible at a timeline second, base plane first.
 * @param {EzPlanSeg[]} plan Segments from buildPlan.
 * @param {number} t Timeline seconds.
 * @returns {EzPlanSeg[]} Active segments, ascending track.
 */
function activeSegments(plan, t) {
  const active = plan.filter((seg) => t >= seg.start && t < seg.start + seg.dur);
  const first = active[0];
  const index = first ? plan.indexOf(first) : -1;
  if (first && index > 0) {
    const entering = t - first.start < transitionOf(first).duration_s;
    const kind = transitionOf(first).kind;
    if (entering && (kind === "fade" || kind === "wipe")) {
      const prev = plan[index - 1];
      if (prev && active.indexOf(prev) < 0) {
        active.unshift(prev);
      }
    }
  }
  return active.slice().sort((a, b) => a.track - b.track);
}

/**
 * The pooled <video> for a segment, created once per clip id.
 * @param {EzPlanSeg} seg A plan segment.
 * @returns {HTMLVideoElement|null} The element, or null without a source.
 */
function videoFor(seg) {
  const source = seg && seg.clip ? seg.clip.source : "";
  const id = String((seg && seg.clip && seg.clip.id) || source || "");
  if (!id) {
    return null;
  }
  const existing = videoPool.get(id);
  const url = mediaUrl(source);
  if (existing && existing._ezEditSrc === url) {
    return existing;
  }
  const video = document.createElement("video");
  video.className = "ez-edit-video";
  video.preload = "auto";
  video.muted = true;
  video.playsInline = true;
  video.crossOrigin = "anonymous";
  video._ezEditSrc = url;
  video._ezEditSeg = seg;
  if (url) {
    video.src = url;
  }
  videoPool.set(id, video);
  return video;
}

/**
 * Pause and detach every pooled video.
 * @returns {void}
 */
function pauseAllVideos() {
  videoPool.forEach((video) => {
    try {
      video.pause();
    } catch (_err) {
      /* detached elements are fine */
    }
    if (video.parentNode) {
      video.parentNode.removeChild(video);
    }
  });
}

/**
 * Wait for a clip to have playable data; never rejects.
 * @param {HTMLVideoElement|null} video The element.
 * @param {number} timeoutMs Upper bound in ms.
 * @returns {Promise<boolean>} True when readyState reached HAVE_CURRENT_DATA.
 */
function waitReady(video, timeoutMs) {
  return new Promise((resolve) => {
    if (!video) {
      resolve(false);
      return;
    }
    if (Number(video.readyState) >= 2) {
      resolve(true);
      return;
    }
    let done = false;
    const finish = (ready) => {
      if (done) {
        return;
      }
      done = true;
      clearTimeout(timer);
      video.removeEventListener("loadeddata", onReady);
      resolve(Boolean(ready));
    };
    const onReady = () => finish(true);
    const timer = window.setTimeout(() => finish(false), Math.max(0, Number(timeoutMs) || 0));
    video.addEventListener("loadeddata", onReady);
  });
}

/**
 * Seek a clip and wait for the seek to land.
 * @param {HTMLVideoElement} video The element.
 * @param {number} seconds Source seconds.
 * @returns {Promise<void>} Resolves when seeked (or after the grace period).
 */
function seekTo(video, seconds) {
  return new Promise((resolve) => {
    let done = false;
    const finish = () => {
      if (done) {
        return;
      }
      done = true;
      clearTimeout(timer);
      video.removeEventListener("seeked", finish);
      resolve();
    };
    const timer = window.setTimeout(finish, 500);
    video.addEventListener("seeked", finish);
    try {
      video.currentTime = Math.max(0, Number(seconds) || 0);
    } catch (_err) {
      finish();
    }
  });
}

/**
 * Play a clip without ever throwing.
 * @param {HTMLVideoElement|null} video The element.
 * @returns {void}
 */
function safePlay(video) {
  if (!video) {
    return;
  }
  try {
    const started = video.play();
    if (started && typeof started.catch === "function") {
      started.catch(() => undefined);
    }
  } catch (_err) {
    /* autoplay policy: preview simply shows the canvas */
  }
}

/**
 * Pause a clip without ever throwing.
 * @param {HTMLVideoElement|null} video The element.
 * @returns {void}
 */
function safePause(video) {
  if (!video) {
    return;
  }
  try {
    video.pause();
  } catch (_err) {
    /* ignore */
  }
}

/**
 * Cached decoded image for an image overlay.
 * @param {string} source Overlay source path.
 * @returns {HTMLImageElement|null} The image once decoded, else null.
 */
function imageFor(source) {
  const url = mediaUrl(source);
  if (!url) {
    return null;
  }
  let image = imagePool.get(url);
  if (!image) {
    image = new Image();
    image.crossOrigin = "anonymous";
    image.decoding = "async";
    image.src = url;
    imagePool.set(url, image);
  }
  return image.complete && Number(image.naturalWidth) > 0 ? image : null;
}

/**
 * Draw media letterboxed into the frame.
 * @param {CanvasRenderingContext2D} ctx The context.
 * @param {EzMediaSource} media A video or image with videoWidth/naturalWidth.
 * @param {number} w Frame width.
 * @param {number} h Frame height.
 * @returns {void}
 */
function drawCover(ctx, media, w, h) {
  const mw = Number(media.videoWidth || media.naturalWidth || 0);
  const mh = Number(media.videoHeight || media.naturalHeight || 0);
  if (!mw || !mh) {
    return;
  }
  const scale = Math.min(w / mw, h / mh);
  const dw = mw * scale;
  const dh = mh * scale;
  try {
    ctx.drawImage(media, (w - dw) / 2, (h - dh) / 2, dw, dh);
  } catch (_err) {
    /* a clip still loading must not throw the whole frame */
  }
}

/**
 * Build the painter closure for a run.
 * @param {CanvasRenderingContext2D} ctx The context.
 * @param {EzProject} project The edit project.
 * @param {EzPlanSeg[]} plan Segments from buildPlan.
 * @returns {function(number): void} Painter taking timeline seconds.
 */
function makePainter(ctx, project, plan) {
  return (t) => paintTime(ctx, project, plan, t);
}

/**
 * Draw a single frame of the timeline.
 * @param {CanvasRenderingContext2D} ctx The context.
 * @param {EzProject} project The edit project.
 * @param {EzPlanSeg[]} plan Segments from buildPlan.
 * @param {number} t Timeline seconds.
 * @returns {void}
 */
function paintTime(ctx, project, plan, t) {
  const w = Number(ctx.canvas.width) || 0;
  const h = Number(ctx.canvas.height) || 0;
  if (!w || !h) {
    return;
  }
  ctx.save();
  ctx.globalAlpha = 1;
  ctx.fillStyle = "#000000";
  ctx.fillRect(0, 0, w, h);
  activeSegments(plan, t).forEach((seg) => {
    const video = videoFor(seg);
    if (!video || Number(video.readyState) < 2) {
      return;
    }
    const local = Math.max(0, t - seg.start);
    const kind = String((seg.clip && seg.clip.transition && seg.clip.transition.kind) || "cut");
    const span = Math.min(
      Number((seg.clip && seg.clip.transition && seg.clip.transition.duration_s) || 0),
      seg.dur,
    );
    const entering = span > 0 && local < span;
    ctx.save();
    if (kind === "wipe" && entering) {
      const progress = Math.min(1, Math.max(0, local / span));
      ctx.beginPath();
      ctx.rect(0, 0, Math.round(w * progress), h);
      ctx.clip();
      drawCover(ctx, video, w, h);
    } else {
      ctx.globalAlpha = kind === "fade" && entering ? Math.min(1, Math.max(0, local / span)) : 1;
      drawCover(ctx, video, w, h);
    }
    ctx.restore();
  });
  drawOverlays(ctx, project, t, w, h);
  drawCaptions(ctx, project, t, w, h);
  ctx.restore();
}

/**
 * Draw the text/image overlays visible at a timeline second.
 * @param {CanvasRenderingContext2D} ctx The context.
 * @param {EzProject} project The edit project.
 * @param {number} t Timeline seconds.
 * @param {number} w Frame width.
 * @param {number} h Frame height.
 * @returns {void}
 */
function drawOverlays(ctx, project, t, w, h) {
  const overlays = project && Array.isArray(project.overlays) ? project.overlays : [];
  overlays.forEach((overlay) => {
    const at = Number(overlay && overlay.at_s) || 0;
    const dur = Number(overlay && overlay.dur_s) || 0;
    if (t < at || t > at + dur) {
      return;
    }
    const kind = String((overlay && overlay.kind) || "text");
    const x = (Number(overlay && overlay.x) || 0) * w;
    const y = (Number(overlay && overlay.y) || 0) * h;
    const size = Number(overlay && overlay.size) || 0.08;
    try {
      if (kind === "image") {
        const image = imageFor(overlay.source);
        if (image) {
          const iw = Math.max(1, size * w);
          const ih = Math.max(1, iw * (image.naturalHeight / image.naturalWidth || 0.5));
          ctx.drawImage(image, x, y, iw, ih);
        }
        return;
      }
      const text = String((overlay && overlay.text) || "");
      if (!text) {
        return;
      }
      const px = Math.max(8, Math.round(size * h));
      ctx.font = px + "px ui-sans-serif, system-ui, sans-serif";
      ctx.textBaseline = "top";
      ctx.textAlign = "left";
      ctx.fillStyle = "#ffffff";
      ctx.shadowColor = "rgba(0,0,0,0.8)";
      ctx.shadowBlur = Math.max(2, Math.round(px / 8));
      ctx.fillText(text, x, y);
      ctx.shadowBlur = 0;
    } catch (_err) {
      /* a bad overlay must not stop the frame */
    }
  });
}

/**
 * Draw the caption band visible at a timeline second.
 * @param {CanvasRenderingContext2D} ctx The context.
 * @param {EzProject} project The edit project.
 * @param {number} t Timeline seconds.
 * @param {number} w Frame width.
 * @param {number} h Frame height.
 * @returns {void}
 */
function drawCaptions(ctx, project, t, w, h) {
  const captions = project && Array.isArray(project.captions) ? project.captions : [];
  captions.forEach((caption) => {
    const at = Number(caption && caption.at_s) || 0;
    const dur = Number(caption && caption.dur_s) || 0;
    const text = String((caption && caption.text) || "");
    if (t < at || t > at + dur || !text) {
      return;
    }
    try {
      const px = Math.max(12, Math.round(h * 0.05));
      ctx.font = px + "px ui-sans-serif, system-ui, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "alphabetic";
      const y = Math.round(h * 0.9);
      const box = ctx.measureText(text);
      const pad = Math.round(px * 0.4);
      ctx.fillStyle = "rgba(0,0,0,0.55)";
      ctx.fillRect(w / 2 - box.width / 2 - pad, y - px, box.width + pad * 2, px + pad);
      ctx.fillStyle = "#ffffff";
      ctx.fillText(text, w / 2, y);
    } catch (_err) {
      /* captions are decorative */
    }
  });
}

/**
 * The shared AudioContext, created on demand.
 * @returns {AudioContext|null} The context, or null without Web Audio.
 */
function audioCtx() {
  if (state.audioCtx && state.audioCtx.state !== "closed") {
    return state.audioCtx;
  }
  const Ctor = typeof window !== "undefined" && (window.AudioContext || window.webkitAudioContext);
  if (!Ctor) {
    return null;
  }
  try {
    state.audioCtx = new Ctor();
    return state.audioCtx;
  } catch (_err) {
    return null;
  }
}

/**
 * MediaElementSource for a clip, created at most once per element.
 * @param {HTMLVideoElement} video The element.
 * @param {AudioContext} ctx The audio context.
 * @returns {MediaElementAudioSourceNode|null} The source node.
 */
function elementSource(video, ctx) {
  if (video._ezEditSource && video._ezEditSourceCtx === ctx) {
    return video._ezEditSource;
  }
  if (video._ezEditSource) {
    return null;
  }
  try {
    video._ezEditSource = ctx.createMediaElementSource(video);
    video._ezEditSourceCtx = ctx;
    return video._ezEditSource;
  } catch (_err) {
    return null;
  }
}

/**
 * Route clip audio through per-clip gains into the recorder and the speakers.
 * @param {EzPlanSeg[]} plan Segments from buildPlan.
 * @param {MediaStream|null} stream Recorder stream to add audio tracks to.
 * @returns {EzAudioRig|null} `{ctx, dest, gains}` for gains.
 */
function attachAudio(plan, stream) {
  const ctx = audioCtx();
  if (!ctx) {
    return null;
  }
  try {
    if (typeof ctx.resume === "function") {
      ctx.resume().catch(() => undefined);
    }
    const dest = ctx.createMediaStreamDestination();
    const gains = [];
    plan.forEach((seg) => {
      const video = videoFor(seg);
      if (!video) {
        return;
      }
      const source = elementSource(video, ctx);
      if (!source) {
        return;
      }
      const gain = ctx.createGain();
      gain.gain.value = 0;
      source.connect(gain);
      gain.connect(dest);
      try {
        gain.connect(ctx.destination);
      } catch (_err) {
        /* monitoring is optional */
      }
      gains.push({ seg, gain });
    });
    if (stream && dest.stream && typeof stream.addTrack === "function") {
      dest.stream.getAudioTracks().forEach((track) => {
        try {
          stream.addTrack(track);
        } catch (_err) {
          /* a missing audio track still yields video */
        }
      });
    }
    return { ctx, dest, gains };
  } catch (_err) {
    return null;
  }
}

/**
 * Silence every clip but the one now playing.
 * @param {EzAudioRig|null} rig The rig from attachAudio.
 * @param {EzPlanSeg} seg The active segment.
 * @returns {void}
 */
function setSegmentGain(rig, seg) {
  if (!rig || !Array.isArray(rig.gains)) {
    return;
  }
  rig.gains.forEach((entry) => {
    const same = entry.seg === seg;
    const value = same ? Math.max(0, Number(entry.seg.gain) || 0) : 0;
    try {
      entry.gain.gain.value = value;
    } catch (_err) {
      /* ignore */
    }
  });
}

/**
 * Tear down the gain nodes of a finished run.
 * @param {EzAudioRig|null} rig The rig from attachAudio.
 * @returns {void}
 */
function detachAudio(rig) {
  if (!rig || !Array.isArray(rig.gains)) {
    return;
  }
  rig.gains.forEach((entry) => {
    try {
      entry.gain.disconnect();
    } catch (_err) {
      /* ignore */
    }
  });
  try {
    if (rig.dest && typeof rig.dest.disconnect === "function") {
      rig.dest.disconnect();
    }
  } catch (_err) {
    /* ignore */
  }
}

/**
 * First MediaRecorder container/codec the browser supports.
 * @returns {string} A mimeType for MediaRecorder.
 */
function pickMime() {
  if (typeof MediaRecorder === "undefined" || typeof MediaRecorder.isTypeSupported !== "function") {
    return RECORDER_MIMES[RECORDER_MIMES.length - 1];
  }
  for (let i = 0; i < RECORDER_MIMES.length; i += 1) {
    try {
      if (MediaRecorder.isTypeSupported(RECORDER_MIMES[i])) {
        return RECORDER_MIMES[i];
      }
    } catch (_err) {
      /* keep probing */
    }
  }
  return RECORDER_MIMES[RECORDER_MIMES.length - 1];
}

/**
 * Size the stage canvas to the project and return its context.
 * @param {EzProject} project The edit project.
 * @returns {CanvasRenderingContext2D|null} The 2d context, or null.
 */
function ensureStage(project) {
  if (!ui || !ui.canvas) {
    return null;
  }
  const w = clampSize(project && project.width, 16, 3840, 1280);
  const h = clampSize(project && project.height, 16, 2160, 720);
  const canvas = ui.canvas;
  if (canvas.width !== w) {
    canvas.width = w;
  }
  if (canvas.height !== h) {
    canvas.height = h;
  }
  if (!canvas.parentNode && ui.stage) {
    ui.stage.appendChild(canvas);
  }
  try {
    return canvas.getContext("2d");
  } catch (_err) {
    return null;
  }
}

/**
 * Step every clip in order, painting each frame, driven by the wall clock.
 *
 * Clips that never load are skipped after the wait window: the frame keeps
 * painting (black plane plus overlays) so preview and render never throw.
 * @param {EzPlanSeg[]} plan Segments from buildPlan.
 * @param {EzProject} project The edit project.
 * @param {function(number): void} paint Draws one timeline second.
 * @param {EzStepOpts} opts `{token, onSegment, fps}`.
 * @returns {Promise<boolean>} False when cancelled or over budget.
 */
async function stepTimeline(plan, project, paint, opts) {
  const token = Number(opts && opts.token);
  const fps = Number(opts && opts.fps) > 0 ? Number(opts.fps) : DEFAULT_FPS;
  const onSegment = opts && typeof opts.onSegment === "function" ? opts.onSegment : null;
  const runStart = nowMs();
  for (let i = 0; i < plan.length; i += 1) {
    if (token !== state.playToken) {
      return false;
    }
    const seg = plan[i];
    const video = videoFor(seg);
    showStageVideo(video);
    const ready = await waitReady(video, LOAD_WAIT_MS);
    if (ready) {
      await seekTo(video, seg.inS);
      try {
        video.playbackRate = 1;
      } catch (_err) {
        /* read-only on some engines */
      }
      safePlay(video);
    }
    if (onSegment) {
      onSegment(seg);
    }
    const segStart = nowMs();
    for (;;) {
      if (token !== state.playToken) {
        safePause(video);
        return false;
      }
      const elapsed = (nowMs() - segStart) / 1000;
      paint(Math.min(seg.start + elapsed, seg.start + seg.dur));
      const played = (nowMs() - runStart) / 1000;
      if (played > MAX_RENDER_MS / 1000) {
        safePause(video);
        return false;
      }
      const mediaDone =
        ready && elapsed > 0.2 && (Number(video.currentTime) >= seg.outS - 0.03 || video.ended);
      if (elapsed >= seg.dur || mediaDone) {
        break;
      }
      await nextFrame(fps);
    }
    safePause(video);
  }
  return true;
}

/**
 * Record the timeline to a webm Blob using canvas + MediaRecorder.
 * @param {EzPlanSeg[]} plan Segments from buildPlan.
 * @param {EzProject} project The edit project.
 * @returns {Promise<Blob>} The recorded blob.
 */
async function recordTimeline(plan, project) {
  const canvas = ui && ui.canvas ? ui.canvas : null;
  if (!canvas || typeof canvas.captureStream !== "function") {
    throw new Error("canvas.captureStream is unavailable in this browser");
  }
  if (typeof MediaRecorder === "undefined") {
    throw new Error("MediaRecorder is unavailable in this browser");
  }
  const ctx = ensureStage(project);
  if (!ctx) {
    throw new Error("the preview canvas could not be created");
  }
  const fps = Number(project && project.fps) > 0 ? Number(project.fps) : DEFAULT_FPS;
  const stream = canvas.captureStream(fps);
  const rig = attachAudio(plan, stream);
  const mimeType = pickMime();
  let recorder = null;
  try {
    recorder = new MediaRecorder(stream, { mimeType });
  } catch (_err) {
    recorder = new MediaRecorder(stream);
  }
  const chunks = [];
  recorder.ondataavailable = (event) => {
    if (event && event.data && event.data.size > 0) {
      chunks.push(event.data);
    }
  };
  const stopped = new Promise((resolve) => {
    recorder.onstop = () => resolve();
    recorder.onerror = () => resolve();
  });
  const token = ++state.playToken;
  const paint = makePainter(ctx, project, plan);
  try {
    recorder.start(250);
    await stepTimeline(plan, project, paint, {
      token,
      fps,
      onSegment: (seg) => setSegmentGain(rig, seg),
    });
    await sleep(150);
  } finally {
    try {
      if (recorder.state !== "inactive") {
        recorder.stop();
      }
    } catch (_err) {
      /* the blob may still hold frames */
    }
    await stopped;
    pauseAllVideos();
    detachAudio(rig);
  }
  const type = String(recorder.mimeType || mimeType).split(";")[0];
  return new Blob(chunks, { type: type || "video/webm" });
}

/**
 * Hand a blob to the browser as a download.
 * @param {Blob} blob The recorded media.
 * @param {string} name File name.
 * @returns {void}
 */
function downloadBlob(blob, name) {
  try {
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = name || "ez-edit.webm";
    link.rel = "noopener";
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => {
      try {
        URL.revokeObjectURL(url);
      } catch (_err) {
        /* the tab close frees it */
      }
    }, 5000);
  } catch (_err) {
    /* a blocked download must not fail the job report */
  }
}

/**
 * Filesystem-safe stem for a project title.
 * @param {EzProject} project The edit project.
 * @returns {string} A slug.
 */
function slugFor(project) {
  const raw = String((project && project.title) || (project && project.id) || "edit");
  const slug = raw
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
  return slug || "edit";
}

/* ------------------------------------------------------------------ MCP --- */

/**
 * Loopback host of a URL, or "" when the endpoint is not laptop-local.
 * @param {string} raw An http(s) URL as typed.
 * @returns {string} The hostname when allowed, else "".
 */
function loopbackHost(raw) {
  try {
    const parsed = new URL(String(raw || "").trim());
    if (parsed.protocol !== "http:") {
      return "";
    }
    const host = String(parsed.hostname || "").replace(/^\[|\]$/g, "").toLowerCase();
    return LOOPBACK_HOSTS.indexOf(host) >= 0 ? host : "";
  } catch (_err) {
    return "";
  }
}

/**
 * Stable short id for a local MCP endpoint (host + port).
 * @param {string} raw An http(s) URL.
 * @returns {string} The server_id sent in LocalToolDef.
 */
function serverIdFromUrl(raw) {
  try {
    const parsed = new URL(String(raw || "").trim());
    const host = String(parsed.hostname || "").replace(/^\[|\]$/g, "").toLowerCase();
    const port = parsed.port || (parsed.protocol === "https:" ? "443" : "80");
    return (host + "-" + port).replace(/[^a-z0-9.-]+/g, "-");
  } catch (_err) {
    return "local-" + newId().slice(0, 8);
  }
}

/**
 * Split an SSE body into its JSON payloads.
 * @param {string} text Raw response text.
 * @returns {EzMcpPayload[]} Parsed payloads, in arrival order.
 */
function parseSse(text) {
  const payloads = [];
  String(text || "")
    .split(/\r?\n/)
    .forEach((line) => {
      const trimmed = line.trim();
      if (!trimmed.startsWith("data:")) {
        return;
      }
      const chunk = trimmed.slice(5).trim();
      if (!chunk || chunk === "[DONE]") {
        return;
      }
      try {
        payloads.push(JSON.parse(chunk));
      } catch (_err) {
        /* ignore keep-alive and comment lines */
      }
    });
  return payloads;
}

/**
 * Pull the JSON-RPC answer for one id out of a JSON or SSE body.
 * @param {string} text Raw response text.
 * @param {string} contentType Content-Type header.
 * @param {number|string} id Request id to match.
 * @returns {EzMcpPayload} The matching payload, or `{}`.
 */
function parseMcpBody(text, contentType, id) {
  const raw = String(text || "");
  const isSse = /text\/event-stream/i.test(String(contentType || "")) || /^\s*(event:|data:)/m.test(raw);
  if (isSse) {
    const payloads = parseSse(raw);
    const match = payloads.filter((row) => row && (row.id === id || String(row.id) === String(id)));
    if (match.length) {
      return match[match.length - 1];
    }
    const answered = payloads.filter((row) => row && (row.result || row.error));
    return answered.length ? answered[answered.length - 1] : {};
  }
  if (!raw.trim()) {
    return {};
  }
  try {
    return JSON.parse(raw) || {};
  } catch (_err) {
    return {};
  }
}

/**
 * POST one JSON-RPC message to a local MCP endpoint.
 * @param {string} url The Streamable-HTTP endpoint.
 * @param {EzMcpRequest} payload The JSON-RPC message.
 * @param {string} sessionId Mcp-Session-Id from initialize, when any.
 * @returns {Promise<EzMcpReply>} `{body, sessionId}`.
 */
async function mcpPost(url, payload, sessionId) {
  const headers = {
    "Content-Type": "application/json",
    Accept: MCP_ACCEPT,
  };
  if (sessionId) {
    headers["Mcp-Session-Id"] = sessionId;
  }
  const response = await fetch(url, {
    method: "POST",
    headers,
    body: JSON.stringify(payload),
  });
  let text = "";
  try {
    text = await response.text();
  } catch (_err) {
    text = "";
  }
  if (!response.ok) {
    throw apiError({ error: "MCP HTTP " + response.status + " from " + url }, url, response.status);
  }
  const contentType = response.headers ? response.headers.get("content-type") || "" : "";
  let returned = "";
  try {
    returned = (response.headers && response.headers.get("mcp-session-id")) || "";
  } catch (_err) {
    returned = "";
  }
  return {
    body: parseMcpBody(text, contentType, payload.id),
    sessionId: returned || sessionId || "",
  };
}

/**
 * The Streamable-HTTP handshake: initialize, then notifications/initialized.
 * @param {string} url The MCP endpoint (must already be loopback-checked).
 * @returns {Promise<string>} The session id, or "".
 */
async function mcpInitialize(url) {
  const first = await mcpPost(
    url,
    {
      jsonrpc: "2.0",
      id: 1,
      method: "initialize",
      params: {
        protocolVersion: MCP_PROTOCOL_VERSION,
        capabilities: {},
        clientInfo: { name: "ez-edit-panel", version: "1" },
      },
    },
    "",
  );
  if (first.body && first.body.error) {
    throw apiError({ error: String(first.body.error.message || "initialize failed") }, url);
  }
  try {
    await mcpPost(url, { jsonrpc: "2.0", method: "notifications/initialized" }, first.sessionId);
  } catch (_err) {
    /* some servers close the stream after initialize */
  }
  return first.sessionId;
}

/**
 * tools/list against a local MCP endpoint.
 * @param {string} url The MCP endpoint.
 * @param {string} sessionId Session id from initialize.
 * @returns {Promise<EzMcpTool[]>} The tool descriptors.
 */
async function mcpListTools(url, sessionId) {
  const reply = await mcpPost(url, { jsonrpc: "2.0", id: 2, method: "tools/list", params: {} }, sessionId);
  if (reply.body && reply.body.error) {
    throw apiError({ error: String(reply.body.error.message || "tools/list failed") }, url);
  }
  const tools = reply.body && reply.body.result ? reply.body.result.tools : null;
  return Array.isArray(tools) ? tools : [];
}

/**
 * tools/call against a local MCP endpoint and flatten the answer to text.
 * @param {string} url The MCP endpoint.
 * @param {string} name Tool name.
 * @param {EzJsonMap} args Tool arguments.
 * @returns {Promise<string>} The tool output as text.
 */
async function mcpCallTool(url, name, args) {
  const reply = await mcpPost(
    url,
    { jsonrpc: "2.0", id: 3, method: "tools/call", params: { name, arguments: args || {} } },
    "",
  );
  if (reply.body && reply.body.error) {
    throw apiError({ error: String(reply.body.error.message || "tools/call failed") }, url);
  }
  const result = (reply.body && reply.body.result) || {};
  const content = Array.isArray(result.content) ? result.content : [];
  const texts = content
    .filter((part) => part && typeof part.text === "string")
    .map((part) => part.text);
  if (texts.length) {
    return texts.join("\n");
  }
  if (typeof result.text === "string") {
    return result.text;
  }
  try {
    return JSON.stringify(result);
  } catch (_err) {
    return "";
  }
}

/**
 * Stored local MCP servers.
 * @returns {EzServerRow[]} Rows of `{url, id, enabled, tools}`.
 */
function loadServers() {
  const rows = readJsonPref(PREF_SERVERS, []);
  if (!Array.isArray(rows)) {
    return [];
  }
  return rows
    .filter((row) => row && typeof row.url === "string")
    .map((row) => ({
      url: row.url,
      id: String(row.id || serverIdFromUrl(row.url)),
      enabled: row.enabled !== false,
      tools: Array.isArray(row.tools) ? row.tools : [],
      error: String(row.error || ""),
      updated_at: String(row.updated_at || ""),
    }));
}

/**
 * Persist the local MCP server list.
 * @returns {void}
 */
function saveServers() {
  writeJsonPref(PREF_SERVERS, state.servers);
}

/* ---------------------------------------------------------------- render --- */

/**
 * Repaint the status line (busy text wins, then the note, then state).
 * @returns {void}
 */
function renderStatus() {
  if (!ui || !ui.status) {
    return;
  }
  const bits = [];
  if (state.enabled === false) {
    bits.push("editing lane disabled (EZ_EDIT_ENABLED=0)");
  }
  if (state.project) {
    bits.push(String(state.project.title || state.project.id) + " / " + state.mode);
    bits.push(
      (Array.isArray(state.project.clips) ? state.project.clips.length : 0) + " clips",
    );
  } else {
    bits.push("no project loaded");
  }
  if (state.execConnected) {
    bits.push("executor on");
  }
  if (state.relayOn) {
    bits.push("mcp relay on");
  }
  if (state.chatBusy || state.execBusy || state.relayBusy || state.busy) {
    bits.push("busy: " + (state.chatBusy ? "chat" : state.execBusy ? "render" : state.relayBusy ? "relay" : state.busy));
  }
  if (state.note) {
    bits.push(state.note);
  }
  ui.status.textContent = bits.join(" | ");
}

/**
 * Repaint the transcript.
 * @returns {void}
 */
function renderChat() {
  if (!ui || !ui.chatList) {
    return;
  }
  ui.chatList.replaceChildren();
  state.thread.forEach((row) => {
    const line = makeEl("div", "ez-edit-msg is-" + row.kind, row.text);
    ui.chatList.appendChild(line);
  });
  ui.chatList.scrollTop = ui.chatList.scrollHeight;
}

/**
 * Repaint the server/client mode chips.
 * @returns {void}
 */
function renderMode() {
  if (!ui || !Array.isArray(ui.modeButtons)) {
    return;
  }
  ui.modeButtons.forEach((button) => {
    const on = button.dataset.mode === state.mode;
    button.classList.toggle("is-active", on);
    button.setAttribute("aria-pressed", on ? "true" : "false");
  });
}

/**
 * Add one transcript row.
 * @param {string} kind "user" | "assistant" | "tool" | "error".
 * @param {string} text Row text.
 * @returns {void}
 */
function pushThread(kind, text) {
  state.thread.push({ kind: String(kind || "assistant"), text: String(text || "") });
  if (state.thread.length > 200) {
    state.thread.splice(0, state.thread.length - 200);
  }
  renderChat();
}

/**
 * Append a table row of plain text cells.
 * @param {HTMLElement} body The tbody.
 * @param {Array<string|number>} cells Cell texts.
 * @param {string} [className] Extra class.
 * @returns {HTMLElement} The row that was appended.
 */
function appendRow(body, cells, className) {
  const tr = document.createElement("tr");
  if (className) {
    tr.className = className;
  }
  cells.forEach((cell) => {
    const td = document.createElement("td");
    td.textContent = String(cell == null ? "" : cell);
    tr.appendChild(td);
  });
  body.appendChild(tr);
  return tr;
}

/**
 * Make one table row pickable by mouse and keyboard.
 *
 * The row stops its own Enter/Space so the panel-wide shortcut handler does
 * not also start a preview on the same keystroke.
 *
 * @param {HTMLElement} tr Row element built by `appendRow`.
 * @param {string} rowId Id the pick reports.
 * @param {boolean} selected Whether this row carries the current selection.
 * @param {(rowId: string) => void} onPick Called with the id when picked.
 * @returns {void}
 */
function wireRow(tr, rowId, selected, onPick) {
  if (selected) {
    tr.classList.add("ez-edit-row-selected");
  }
  tr.setAttribute("role", "button");
  tr.tabIndex = 0;
  tr.setAttribute("aria-selected", selected ? "true" : "false");
  const pick = () => {
    onPick(rowId);
  };
  tr.addEventListener("click", pick);
  tr.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      event.stopPropagation();
      pick();
    }
  });
}

/**
 * Repaint the clips, overlays, and captions tables.
 * @returns {void}
 */
function renderTimeline() {
  if (!ui) {
    return;
  }
  const project = state.project;
  const clips = project && Array.isArray(project.clips) ? project.clips : [];
  ui.clipsBody.replaceChildren();
  if (!clips.length) {
    appendRow(ui.clipsBody, ["no clips yet"], "is-empty");
  }
  clips.forEach((clip, index) => {
    const transition = clip.transition
      ? String(clip.transition.kind || "cut") + " " + formatSeconds(clip.transition.duration_s)
      : "cut";
    const tr = appendRow(ui.clipsBody, [
      index + 1,
      clip.label || clip.id || "clip",
      formatSeconds(clip.in_s) + " - " + formatSeconds(clip.out_s),
      "T" + (Number(clip.track) || 0),
      transition,
    ]);
    wireRow(tr, String(clip.id || ""), String(clip.id || "") === state.selectedClipId, selectClip);
  });

  const overlays = project && Array.isArray(project.overlays) ? project.overlays : [];
  ui.overlaysBody.replaceChildren();
  if (!overlays.length) {
    appendRow(ui.overlaysBody, ["none"], "is-empty");
  }
  overlays.forEach((overlay) => {
    const tr = appendRow(ui.overlaysBody, [
      overlay.kind || "text",
      overlay.text || overlay.source || "",
      "@" + formatSeconds(overlay.at_s) + " for " + formatSeconds(overlay.dur_s),
    ]);
    wireRow(
      tr,
      String(overlay.id || ""),
      String(overlay.id || "") === state.selectedOverlayId,
      (rowId) => {
        state.selectedOverlayId = rowId;
        renderTimeline();
      },
    );
  });

  const captions = project && Array.isArray(project.captions) ? project.captions : [];
  ui.captionsBody.replaceChildren();
  if (!captions.length) {
    appendRow(ui.captionsBody, ["none"], "is-empty");
  }
  captions.forEach((caption) => {
    const tr = appendRow(ui.captionsBody, [
      caption.text || "",
      "@" + formatSeconds(caption.at_s) + " for " + formatSeconds(caption.dur_s),
    ]);
    wireRow(
      tr,
      String(caption.id || ""),
      String(caption.id || "") === state.selectedCaptionId,
      (rowId) => {
        state.selectedCaptionId = rowId;
        renderTimeline();
      },
    );
  });
}

/**
 * Repaint the jobs table.
 * @returns {void}
 */
function renderJobs() {
  if (!ui) {
    return;
  }
  const jobs = Array.isArray(state.jobs) ? state.jobs : [];
  ui.jobsBody.replaceChildren();
  if (!jobs.length) {
    appendRow(ui.jobsBody, ["no jobs"], "is-empty");
    return;
  }
  jobs
    .slice()
    .reverse()
    .slice(0, 25)
    .forEach((job) => {
      appendRow(
        ui.jobsBody,
        [job.kind || "?", job.state || "?", job.mode || "", String(job.message || "").slice(0, 120)],
        job.state === "failed" ? "is-bad" : job.state === "ok" ? "is-ok" : "",
      );
    });
}

/**
 * Repaint the laptop-local MCP server list.
 * @returns {void}
 */
function renderMcp() {
  if (!ui || !ui.mcpList) {
    return;
  }
  ui.mcpList.replaceChildren();
  const rows = Array.isArray(state.servers) ? state.servers : [];
  if (!rows.length) {
    ui.mcpList.appendChild(
      makeEl("p", "ez-edit-hint", "Add a laptop-local MCP endpoint (http://127.0.0.1:<port>/<path>)."),
    );
  }
  rows.forEach((server) => {
    const row = makeEl("div", "ez-edit-mcp-row" + (server.error ? " is-bad" : ""));
    const label = makeEl(
      "span",
      "ez-edit-mcp-url",
      server.url + " (" + (server.tools ? server.tools.length : 0) + " tools)",
    );
    row.appendChild(label);
    const enable = document.createElement("input");
    enable.type = "checkbox";
    enable.checked = server.enabled !== false;
    enable.setAttribute("aria-label", "Enable " + server.url);
    enable.addEventListener("change", () => {
      server.enabled = enable.checked;
      saveServers();
      renderStatus();
    });
    row.appendChild(enable);
    row.appendChild(makeButton("Discover", "ez-edit-btn ez-edit-btn-sm", () => {
      discoverServer(server);
    }));
    row.appendChild(makeButton("Remove", "ez-edit-btn ez-edit-btn-sm", () => {
      state.servers = state.servers.filter((item) => item !== server);
      saveServers();
      renderMcp();
      renderStatus();
    }));
    row.appendChild(makeEl("span", "ez-edit-mcp-note", server.error || server.updated_at || ""));
    ui.mcpList.appendChild(row);
  });
}

/**
 * Repaint every section.
 * @returns {void}
 */
function renderAll() {
  renderStatus();
  renderChat();
  renderMode();
  renderTimeline();
  renderClipControls();
  renderJobs();
  renderMcp();
}

/* --------------------------------------------------------------- actions --- */

/**
 * Refuse an action while the lane is disabled or a run is in flight.
 * @param {string} label Action name for the status line.
 * @returns {boolean} True when the caller may proceed.
 */
function allowAction(label) {
  if (state.enabled === false) {
    setStatus("Editing lane is disabled (EZ_EDIT_ENABLED=0)");
    return false;
  }
  if (state.busy) {
    setStatus("Busy: " + state.busy);
    return false;
  }
  state.busy = label;
  renderStatus();
  return true;
}

/**
 * Clear the busy flag and repaint.
 * @returns {void}
 */
function endAction() {
  state.busy = "";
  renderStatus();
}

/**
 * The clips of the loaded project, defensively.
 * @returns {EzClip[]} Clips in timeline order.
 */
function clipsOf() {
  const project = state.project;
  return project && Array.isArray(project.clips) ? project.clips : [];
}

/**
 * Position of the selected clip in the strip.
 * @returns {number} Index, or -1 when nothing is selected or it vanished.
 */
function selectedIndex() {
  if (!state.selectedClipId) {
    return -1;
  }
  return clipsOf().findIndex((clip) => clip && clip.id === state.selectedClipId);
}

/**
 * Read a numeric field, falling back when it is blank or junk.
 * @param {{value: string}|undefined} input The field to read.
 * @param {number} fallback Value to use when the field does not parse.
 * @returns {number} The number to send.
 */
function numberValue(input, fallback) {
  const raw = Number(input ? input.value : NaN);
  return Number.isFinite(raw) ? raw : fallback;
}

/**
 * Post one ordered op list through the ops route, then repaint.
 *
 * This is the only way the panel mutates a timeline: the same reducer the
 * agent and the MCP server drive, so a mouse cut and a tool cut agree.
 *
 * @param {EzJsonMap[]} ops Ops to apply, in order.
 * @param {string} label Action label for the busy flag and the status line.
 * @returns {Promise<void>} Resolves once the state refreshed.
 */
async function postOps(ops, label) {
  if (!Array.isArray(ops) || !ops.length) {
    return;
  }
  if (!allowAction(label)) {
    return;
  }
  try {
    const data = await postJson("/ez_edit/ops", {
      project_id: state.projectId,
      ops: ops,
    });
    if (!data || data.ok === false) {
      throw apiError(data || {}, "/ez_edit/ops");
    }
    state.project = data.project || null;
    setStatus(label + ": done");
  } catch (err) {
    setStatus(errLine(err));
  }
  endAction();
  await refreshState({ quiet: true });
}

/**
 * Drop any selection whose row is no longer in the project.
 * @returns {void}
 */
function pruneSelection() {
  const project = state.project || {};
  const stillThere = (rows, chosen) =>
    Boolean(chosen) &&
    Array.isArray(rows) &&
    rows.some((row) => row && row.id === chosen);
  if (!stillThere(project.clips, state.selectedClipId)) {
    state.selectedClipId = "";
  }
  if (!stillThere(project.overlays, state.selectedOverlayId)) {
    state.selectedOverlayId = "";
  }
  if (!stillThere(project.captions, state.selectedCaptionId)) {
    state.selectedCaptionId = "";
  }
}

/**
 * Repaint the clip controls to match the current selection.
 * @returns {void}
 */
function renderClipControls() {
  if (!ui) {
    return;
  }
  const index = selectedIndex();
  const clip = index < 0 ? null : clipsOf()[index];
  if (ui.selectedLine) {
    ui.selectedLine.textContent = clip
      ? "Selected: " + String(clip.label || clip.id) + " (#" + String(index + 1) + ")"
      : "Select a clip row to edit it.";
  }
  if (clip) {
    if (ui.trimIn) {
      ui.trimIn.value = String(Number(clip.in_s) || 0);
    }
    if (ui.trimOut) {
      ui.trimOut.value = String(Number(clip.out_s) || 0);
    }
    if (ui.trackField) {
      ui.trackField.value = String(Number(clip.track) || 0);
    }
    if (ui.gainField) {
      ui.gainField.value = String(clip.gain == null ? 1 : Number(clip.gain));
    }
    if (ui.transitionKind) {
      ui.transitionKind.value = String((clip.transition && clip.transition.kind) || "cut");
    }
    if (ui.transitionDur) {
      ui.transitionDur.value = String(
        Number(clip.transition && clip.transition.duration_s) || 0.5,
      );
    }
  }
  const buttons = Array.isArray(ui.clipButtons) ? ui.clipButtons : [];
  buttons.forEach((button) => {
    button.disabled = !clip;
  });
  if (ui.transitionButton) {
    ui.transitionButton.disabled = !clip || index === 0;
  }
}

/**
 * Select a clip and repaint every table and control.
 * @param {string} clipId Clip id to select.
 * @returns {void}
 */
function selectClip(clipId) {
  state.selectedClipId = String(clipId || "");
  renderTimeline();
  renderClipControls();
}

/**
 * Say so when a clip control is used with nothing selected.
 * @returns {boolean} True when a clip is selected and the caller may proceed.
 */
function requireClip() {
  if (selectedIndex() < 0) {
    setStatus("Select a clip row first");
    return false;
  }
  return true;
}

/**
 * Trim the selected clip to the in and out fields.
 * @returns {void}
 */
function applyTrim() {
  if (!requireClip()) {
    return;
  }
  const clip = clipsOf()[selectedIndex()];
  postOps(
    [
      {
        op: "trim_clip",
        args: {
          clip_id: String(clip.id),
          in_s: numberValue(ui && ui.trimIn, Number(clip.in_s) || 0),
          out_s: numberValue(ui && ui.trimOut, Number(clip.out_s) || 0),
        },
      },
    ],
    "trim",
  );
}

/**
 * Slide the selected clip earlier or later in the strip.
 * @param {number} delta -1 for earlier, +1 for later.
 * @returns {void}
 */
function nudgeClip(delta) {
  if (!requireClip()) {
    return;
  }
  const index = selectedIndex();
  const target = index + delta;
  if (target < 0) {
    setStatus("Already the first clip");
    return;
  }
  if (target >= clipsOf().length) {
    setStatus("Already the last clip");
    return;
  }
  postOps(
    [{ op: "move_clip", args: { clip_id: String(clipsOf()[index].id), index: target } }],
    "move",
  );
}

/**
 * Move the selected clip onto the plane the Track field names.
 * @returns {void}
 */
function applyTrack() {
  if (!requireClip()) {
    return;
  }
  const clip = clipsOf()[selectedIndex()];
  postOps(
    [
      {
        op: "set_track",
        args: { clip_id: String(clip.id), track: numberValue(ui && ui.trackField, 0) },
      },
    ],
    "set track",
  );
}

/**
 * Set the audio gain of the selected clip.
 * @returns {void}
 */
function applyGain() {
  if (!requireClip()) {
    return;
  }
  const clip = clipsOf()[selectedIndex()];
  postOps(
    [
      {
        op: "set_gain",
        args: { clip_id: String(clip.id), gain: numberValue(ui && ui.gainField, 1) },
      },
    ],
    "set gain",
  );
}

/**
 * Set the transition entering the selected clip.
 * @returns {void}
 */
function applyTransition() {
  if (!requireClip()) {
    return;
  }
  const index = selectedIndex();
  if (index === 0) {
    setStatus("The first clip has no entering transition");
    return;
  }
  const clip = clipsOf()[index];
  const kind = ui && ui.transitionKind ? String(ui.transitionKind.value || "cut") : "cut";
  postOps(
    [
      {
        op: "set_transition",
        args: {
          clip_id: String(clip.id),
          kind: kind,
          duration_s: numberValue(ui && ui.transitionDur, 0.5),
        },
      },
    ],
    "set transition",
  );
}

/**
 * Drop the selected clip from the timeline.
 * @returns {void}
 */
function removeSelectedClip() {
  if (!requireClip()) {
    return;
  }
  const clip = clipsOf()[selectedIndex()];
  state.selectedClipId = "";
  postOps([{ op: "remove_clip", args: { clip_id: String(clip.id) } }], "remove clip");
}

/**
 * Add a text overlay or a caption from the graphics fields.
 * @param {string} kind "overlay" or "caption".
 * @returns {void}
 */
function addGraphics(kind) {
  if (!state.project) {
    setStatus("Create a project first");
    return;
  }
  const text = ui && ui.graphicsText ? String(ui.graphicsText.value || "").trim() : "";
  if (!text) {
    setStatus("Type the text to put on screen first");
    return;
  }
  const atS = numberValue(ui && ui.graphicsAt, 0);
  const durS = numberValue(ui && ui.graphicsDur, 3);
  const id = newId();
  const ops =
    kind === "caption"
      ? [{ op: "add_caption", args: { caption: { id, at_s: atS, dur_s: durS, text } } }]
      : [
          {
            op: "add_overlay",
            args: { overlay: { id, kind: "text", at_s: atS, dur_s: durS, text } },
          },
        ];
  postOps(ops, kind === "caption" ? "add caption" : "add overlay");
}

/**
 * Remove the selected (or last) overlay.
 * @returns {void}
 */
function removeGraphics(kind) {
  const project = state.project || {};
  const key = kind === "caption" ? "captions" : "overlays";
  const rows = Array.isArray(project[key]) ? project[key] : [];
  const chosen = kind === "caption" ? state.selectedCaptionId : state.selectedOverlayId;
  const target = rows.find((row) => row && row.id === chosen) || rows[rows.length - 1];
  if (!target || !target.id) {
    setStatus("Nothing to remove yet");
    return;
  }
  const op = kind === "caption" ? "remove_caption" : "remove_overlay";
  const arg = kind === "caption" ? "caption_id" : "overlay_id";
  const ops = [{ op: op, args: { [arg]: String(target.id) } }];
  if (kind === "caption") {
    state.selectedCaptionId = "";
  } else {
    state.selectedOverlayId = "";
  }
  postOps(ops, op);
}

/**
 * Load state for the current (or most recent) project.
 * @param {EzRefreshOpts} [opts] `{quiet: true}` keeps the note.
 * @returns {Promise<void>} Resolves once painted.
 */
async function refreshState(opts) {
  const quiet = Boolean(opts && opts.quiet);
  try {
    const query = "?project_id=" + encodeURIComponent(state.projectId || "");
    const data = await fetchJson("/ez_edit/state" + query);
    if (data && data.ok === false) {
      state.enabled = false;
      if (!quiet) {
        setStatus(String(data.error || "route refused"));
      }
      return;
    }
    state.enabled = true;
    state.project = data.project || null;
    state.jobs = Array.isArray(data.jobs) ? data.jobs : [];
    if (state.project && state.project.id) {
      state.projectId = state.project.id;
      state.mode = loadMode(state.projectId);
    }
    if (!quiet) {
      state.note = "";
    }
    pruneSelection();
    renderAll();
  } catch (err) {
    state.enabled = Number(err && err.status) === 403 ? false : state.enabled;
    if (!quiet) {
      setStatus(errLine(err));
    }
    renderAll();
  }
}

/**
 * Send one chat turn (or a canned instruction) to the agent.
 * @param {string} message The user message.
 * @returns {Promise<void>} Resolves when the reply is painted.
 */
async function sendChatTurn(message) {
  const text = String(message || "").trim();
  if (!text || state.chatBusy) {
    return;
  }
  pushThread("user", text);
  state.chatBusy = true;
  renderStatus();
  try {
    const data = await postJson("/ez_edit/chat", {
      message: text,
      history: Array.isArray(state.history) ? state.history : [],
      client_id: clientId(),
    });
    if (!data || data.ok === false) {
      throw apiError(data || {}, "/ez_edit/chat");
    }
    const trace = Array.isArray(data.trace) ? data.trace : [];
    trace.forEach((item) => pushThread("tool", traceLine(item)));
    const reply = String(data.reply == null ? "(no reply)" : data.reply);
    pushThread("assistant", reply);
    if (Array.isArray(data.history)) {
      state.history = data.history;
    } else {
      state.history = state.history.concat([
        { role: "user", content: text },
        { role: "assistant", content: reply },
      ]);
    }
  } catch (err) {
    pushThread("error", errLine(err));
  } finally {
    state.chatBusy = false;
  }
  await refreshState({ quiet: true });
  renderStatus();
}

/**
 * Ask for a title/fps/size and create a project through the ops route.
 * @returns {Promise<void>} Resolves when the project is loaded.
 */
async function newProject() {
  if (!allowAction("new project")) {
    return;
  }
  let title = "";
  let fps = "";
  let width = "";
  let height = "";
  try {
    title = window.prompt("Project title", "Untitled edit");
    if (title == null) {
      endAction();
      return;
    }
    fps = window.prompt("Frames per second", String(DEFAULT_FPS));
    width = window.prompt("Frame width", "1280");
    height = window.prompt("Frame height", "720");
  } catch (_err) {
    endAction();
    setStatus("This browser blocked the prompt dialog");
    return;
  }
  const ops = [
    {
      op: "project_create",
      args: {
        title: String(title || "Untitled edit"),
        fps: Number(fps) > 0 ? Number(fps) : DEFAULT_FPS,
        width: clampSize(width, 16, 3840, 1280),
        height: clampSize(height, 16, 2160, 720),
      },
    },
  ];
  try {
    const data = await postJson("/ez_edit/ops", { project_id: "", ops });
    if (!data || data.ok === false) {
      throw apiError(data || {}, "/ez_edit/ops");
    }
    state.project = data.project || null;
    state.projectId = (data.project && data.project.id) || "";
    state.mode = loadMode(state.projectId);
    setStatus("Project created");
  } catch (err) {
    setStatus(errLine(err));
  }
  endAction();
  await refreshState({ quiet: true });
}

/**
 * Import a media file under the output dir as a clip.
 * @param {string} rawPath Path as typed.
 * @param {string} [rawLabel] Label to give the clip; defaults to the basename.
 * @param {number} [track] Compositing plane to land on.
 * @returns {Promise<void>} Resolves when the state refreshed.
 */
async function importClip(rawPath, rawLabel, track) {
  const path = String(rawPath || "").trim();
  if (!path) {
    setStatus("Type a media path under the Comfy output dir first");
    return;
  }
  if (!allowAction("import")) {
    return;
  }
  const label = String(rawLabel || "").trim();
  const plane = Number.isFinite(Number(track)) && track !== undefined ? Number(track) : 0;
  try {
    const data = await postJson("/ez_edit/import", { path, label, track: plane });
    if (!data || data.ok === false) {
      throw apiError(data || {}, "/ez_edit/import");
    }
    setStatus("Imported " + String((data.clip && data.clip.label) || path) + " on T" + String(plane));
  } catch (err) {
    setStatus(errLine(err));
  }
  endAction();
  await refreshState({ quiet: true });
}

/**
 * Queue a render on the Spark or for the browser executor.
 * @param {string} mode "server" or "client".
 * @returns {Promise<void>} Resolves when the job row is queued.
 */
async function startRender(mode) {
  const kind = mode === "client" ? "client" : "server";
  if (!allowAction("render " + kind)) {
    return;
  }
  const body = { project_id: state.projectId, mode: kind };
  if (kind === "client") {
    body.client_id = clientId();
  }
  try {
    const data = await postJson("/ez_edit/render", body);
    if (!data || data.ok === false) {
      throw apiError(data || {}, "/ez_edit/render");
    }
    const job = data.job || {};
    setStatus(
      kind === "client"
        ? "Client job " + String(job.id || "?") + " queued - connect the executor to run it"
        : "Server job " + String(job.id || "?") + " queued",
    );
  } catch (err) {
    setStatus(errLine(err));
  }
  endAction();
  await refreshState({ quiet: true });
}

/**
 * Write the EDL handoff file through its own route.
 *
 * This does not go through the agent: the export is a file write, and it has
 * to work with the model sidecar down. `json` is this lane's own handoff
 * document; `cmx` is CMX 3600 text an external NLE imports.
 *
 * @returns {Promise<void>} Resolves when the route answers.
 */
async function exportEdl() {
  if (!allowAction("export edl")) {
    return;
  }
  const format = ui && ui.edlFormat ? String(ui.edlFormat.value || "json") : "json";
  try {
    const data = await postJson("/ez_edit/export_edl", {
      project_id: state.projectId,
      format: format,
    });
    if (!data || data.ok === false) {
      throw apiError(data || {}, "/ez_edit/export_edl");
    }
    setStatus("EDL written to " + String(data.path || "?"));
  } catch (err) {
    setStatus(errLine(err));
  }
  endAction();
}

/**
 * Put one clip in the visible stage, keeping the overlay canvas on top.
 * @param {HTMLVideoElement|null} video The clip element to show.
 * @returns {void}
 */
function showStageVideo(video) {
  if (!ui || !ui.stage) {
    return;
  }
  try {
    ui.stage.replaceChildren();
    if (video) {
      ui.stage.appendChild(video);
    }
    if (ui.canvas && ui.canvas.parentNode !== ui.stage) {
      ui.stage.appendChild(ui.canvas);
    }
  } catch (_err) {
    /* the stage is decorative */
  }
}

/* ------------------------------------------------------- client executor --- */

/**
 * Render one exec_client job in this browser and report it back.
 * @param {EzJob} job The JobRecord claimed from /ez_edit/exec/pending.
 * @returns {Promise<void>} Resolves once the result is posted.
 */
async function runClientJob(job) {
  state.execBusy = true;
  setStatus("Rendering " + String(job.id || "?") + " in the browser");
  const jobId = String(job.id || "");
  let ok = false;
  let outPath = "";
  let message = "";
  try {
    if (job.project_id && job.project_id !== state.projectId) {
      state.projectId = String(job.project_id);
      await refreshState({ quiet: true });
    }
    const plan = buildPlan(state.project);
    if (!plan.length) {
      throw new Error("the project has no clips to render");
    }
    const blob = await recordTimeline(plan, state.project);
    if (!blob || blob.size <= 0) {
      throw new Error("MediaRecorder produced no data");
    }
    downloadBlob(blob, slugFor(state.project) + "-" + (jobId || newId().slice(0, 8)) + ".webm");
    ok = true;
    message = "webm recorded in browser (download)";
  } catch (err) {
    message = errLine(err);
  }
  try {
    await postJson("/ez_edit/exec/result", {
      job_id: jobId,
      ok,
      out_path: outPath,
      message,
    });
  } catch (err) {
    setStatus("Could not report the job: " + errLine(err));
  }
  state.execBusy = false;
  await refreshState({ quiet: true });
  setStatus((ok ? "Client render done: " : "Client render failed: ") + message);
}

/**
 * Claim and run any pending browser jobs for this tab.
 * @returns {Promise<void>} Resolves when the queue is drained.
 */
async function handleExecJobs() {
  if (state.execBusy) {
    return;
  }
  state.execBusy = true;
  try {
    const data = await fetchJson(
      "/ez_edit/exec/pending?client_id=" + encodeURIComponent(clientId()),
    );
    const jobs = data && Array.isArray(data.jobs) ? data.jobs : [];
    state.seenJobs = state.seenJobs || new Set();
    for (let i = 0; i < jobs.length; i += 1) {
      const job = jobs[i];
      const id = String((job && job.id) || "");
      if (!id || state.seenJobs.has(id)) {
        continue;
      }
      state.seenJobs.add(id);
      state.execBusy = false;
      await runClientJob(job);
      state.execBusy = true;
    }
  } catch (_err) {
    /* a dropped poll tick is not worth surfacing */
  } finally {
    state.execBusy = false;
  }
}

/* ------------------------------------------------------------ local MCP --- */

/**
 * Run the handshake + tools/list for one server, then sync the tool list.
 * @param {EzServerRow} server The server row.
 * @returns {Promise<void>} Resolves when synced or refused.
 */
async function discoverServer(server) {
  if (!loopbackHost(server.url)) {
    server.error = "refused: only loopback hosts (127.0.0.1, localhost, ::1) are allowed";
    server.tools = [];
    saveServers();
    renderMcp();
    setStatus("Refused a non-loopback MCP endpoint");
    return;
  }
  try {
    const sessionId = await mcpInitialize(server.url);
    const tools = await mcpListTools(server.url, sessionId);
    server.tools = tools.map((tool) => ({
      server_id: serverIdFromUrl(server.url),
      server_url: server.url,
      name: String((tool && tool.name) || ""),
      description: String((tool && tool.description) || ""),
      input_schema: (tool && tool.inputSchema) || {},
    }));
    server.error = "";
    server.updated_at = new Date().toISOString();
    saveServers();
    const data = await postJson("/ez_edit/local_tools/sync", {
      client_id: clientId(),
      tools: server.tools,
    });
    if (!data || data.ok === false) {
      throw apiError(data || {}, "/ez_edit/local_tools/sync");
    }
    setStatus("Synced " + server.tools.length + " tool(s) from " + server.id);
    if (server.enabled !== false) {
      state.relayOn = true;
      ensurePolling();
    }
  } catch (err) {
    server.error = errLine(err);
    saveServers();
    setStatus("MCP discover failed: " + server.error);
  }
  renderMcp();
  renderStatus();
}

/**
 * Add a local MCP endpoint after the loopback guardrail.
 * @param {string} raw URL as typed.
 * @returns {void}
 */
function addServer(raw) {
  const url = String(raw || "").trim();
  if (!url) {
    setStatus("Type an MCP endpoint URL first");
    return;
  }
  if (!loopbackHost(url)) {
    setStatus("Refused " + url + ": only 127.0.0.1, localhost, and ::1 are allowed");
    state.servers = state.servers.concat([
      {
        url,
        id: serverIdFromUrl(url),
        enabled: false,
        tools: [],
        error: "refused: host is not loopback",
        updated_at: new Date().toISOString(),
      },
    ]);
    saveServers();
    renderMcp();
    return;
  }
  const id = serverIdFromUrl(url);
  if (state.servers.filter((row) => row.url === url).length) {
    setStatus("Already listed: " + id);
    return;
  }
  state.servers = state.servers.concat([
    { url, id, enabled: true, tools: [], error: "", updated_at: "" },
  ]);
  saveServers();
  renderMcp();
  setStatus("Added " + id + " - press Discover to sync its tools");
}

/**
 * Execute queued local tool calls on behalf of the agent.
 * @returns {Promise<void>} Resolves when the batch is answered.
 */
async function handleRelayCalls() {
  state.relayBusy = true;
  renderStatus();
  try {
    const data = await fetchJson(
      "/ez_edit/local_tools/pending?client_id=" + encodeURIComponent(clientId()),
    );
    const calls = data && Array.isArray(data.calls) ? data.calls : [];
    for (let i = 0; i < calls.length; i += 1) {
      const call = calls[i] || {};
      const callId = String(call.call_id || "");
      let ok = false;
      let text = "";
      try {
        if (!loopbackHost(call.server_url)) {
          throw new Error("refused: server_url host is not loopback");
        }
        text = await mcpCallTool(call.server_url, String(call.name || ""), call.args || {});
        ok = true;
      } catch (err) {
        text = errLine(err);
      }
      try {
        await postJson("/ez_edit/local_tools/result", {
          call_id: callId,
          ok,
          text: String(text || "").slice(0, 20000),
        });
      } catch (err) {
        setStatus("Could not report a local tool call: " + errLine(err));
      }
    }
  } catch (_err) {
    /* the agent may simply have nothing queued */
  } finally {
    state.relayBusy = false;
    renderStatus();
  }
}

/* ------------------------------------------------------------- poll loop --- */

/**
 * One poll tick: browser jobs, relay calls, and a slow state refresh.
 * @returns {Promise<void>} Resolves when the tick is done.
 */
async function tick() {
  state.tick += 1;
  if (state.execConnected) {
    await handleExecJobs();
  }
  if (state.relayOn) {
    await handleRelayCalls();
  }
  if (state.enabled !== false && state.tick % STATE_EVERY === 0) {
    await refreshState({ quiet: true });
  }
}

/**
 * Start the 1s poll loop unless it is already running.
 * @returns {void}
 */
function ensurePolling() {
  if (state.timer) {
    return;
  }
  state.timer = window.setInterval(() => {
    tick().catch(() => undefined);
  }, POLL_MS);
}

/**
 * Toggle the browser executor that claims exec_client jobs.
 * @returns {void}
 */
function toggleExecutor() {
  state.execConnected = !state.execConnected;
  if (state.execConnected) {
    state.seenJobs = new Set();
    ensurePolling();
    handleExecJobs().catch(() => undefined);
    setStatus("Executor connected as " + clientId().slice(0, 8));
  } else {
    setStatus("Executor disconnected");
  }
  renderStatus();
}

/**
 * Toggle the relay that answers agent-dispatched local tool calls.
 * @returns {void}
 */
function toggleRelay() {
  state.relayOn = !state.relayOn;
  if (state.relayOn) {
    ensurePolling();
    handleRelayCalls().catch(() => undefined);
  }
  renderStatus();
}

/**
 * Play or stop the timeline preview.
 * @returns {Promise<void>} Resolves when playback ends.
 */
async function previewToggle() {
  if (state.playing) {
    state.playToken += 1;
    state.playing = false;
    pauseAllVideos();
    showStageVideo(null);
    renderStatus();
    return;
  }
  const plan = buildPlan(state.project);
  if (!plan.length) {
    setStatus("Nothing to play: import a clip or create a project first");
    return;
  }
  const ctx = ensureStage(state.project);
  if (!ctx) {
    setStatus("This browser has no canvas 2d context");
    return;
  }
  const fps =
    Number(state.project && state.project.fps) > 0 ? Number(state.project.fps) : DEFAULT_FPS;
  const token = ++state.playToken;
  state.playing = true;
  setStatus("Preview running - press Play again to stop");
  const rig = attachAudio(plan, null);
  const paint = makePainter(ctx, state.project, plan);
  try {
    await stepTimeline(plan, state.project, paint, {
      token,
      fps,
      onSegment: (seg) => setSegmentGain(rig, seg),
    });
  } catch (err) {
    setStatus("Preview stopped: " + errLine(err));
  } finally {
    pauseAllVideos();
    detachAudio(rig);
    state.playing = false;
    showStageVideo(null);
    renderStatus();
  }
}

/**
 * Switch render mode for the current project.
 * @param {string} mode "server" or "client".
 * @returns {void}
 */
function setMode(mode) {
  state.mode = mode === "client" ? "client" : "server";
  saveMode(state.projectId, state.mode);
  renderMode();
  renderStatus();
}

/* ---------------------------------------------------------------- mount --- */

/**
 * Build a small key/value table with a caption.
 * @param {string} caption Heading shown above the table.
 * @param {string[]} heads Column headers.
 * @returns {EzTable} `{wrap, body}` where body is the tbody.
 */
function makeTable(caption, heads) {
  const wrap = makeEl("div", "ez-edit-table-wrap");
  wrap.appendChild(makeEl("h4", "ez-edit-subhead", caption));
  const table = document.createElement("table");
  table.className = "ez-edit-table";
  const thead = document.createElement("thead");
  const headRow = document.createElement("tr");
  heads.forEach((head) => {
    const th = document.createElement("th");
    th.textContent = head;
    headRow.appendChild(th);
  });
  thead.appendChild(headRow);
  const body = document.createElement("tbody");
  table.appendChild(thead);
  table.appendChild(body);
  wrap.appendChild(table);
  return { wrap, body };
}

/**
 * Render the editing panel into el.
 * @param {HTMLElement} el Host element (sidebar tab or floating aside body).
 * @returns {void}
 */
function mount(el) {
  if (!el) {
    return;
  }
  ensureCss();
  el.replaceChildren();
  el.classList.add("ez-edit");
  el.tabIndex = 0;

  /** @type {EzUi} */
  const local = { root: el };

  local.status = makeEl("p", "ez-edit-status", "loading...");
  el.appendChild(local.status);

  // --- chat ---
  const chat = makeSection("Agent chat");
  local.chatList = makeEl("div", "ez-edit-chat");
  local.chatList.setAttribute("aria-live", "polite");
  chat.body.appendChild(local.chatList);
  const chatRow = makeEl("div", "ez-edit-row");
  local.chatInput = document.createElement("textarea");
  local.chatInput.className = "ez-edit-input ez-edit-chat-input";
  local.chatInput.rows = 2;
  local.chatInput.placeholder = "Ask the editing agent to cut, trim, caption...";
  local.chatInput.setAttribute("aria-label", "Message for the editing agent");
  local.chatInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      const text = local.chatInput.value;
      local.chatInput.value = "";
      sendChatTurn(text);
    }
  });
  chatRow.appendChild(local.chatInput);
  chatRow.appendChild(
    makeButton("Send", "ez-edit-btn", () => {
      const text = local.chatInput.value;
      local.chatInput.value = "";
      sendChatTurn(text);
    }),
  );
  chatRow.appendChild(
    makeButton("Clear", "ez-edit-btn", () => {
      state.thread = [];
      state.history = [];
      renderChat();
    }),
  );
  chat.body.appendChild(chatRow);
  el.appendChild(chat.section);

  // --- timeline ---
  const timeline = makeSection("Timeline");
  const modeRow = makeEl("div", "ez-edit-row");
  modeRow.appendChild(makeEl("span", "ez-edit-label", "Render"));
  local.modeButtons = ["server", "client"].map((mode) => {
    const chip = makeButton(mode === "server" ? "Server" : "Client", "ez-edit-btn ez-edit-chip", () => {
      setMode(mode);
    });
    chip.dataset.mode = mode;
    modeRow.appendChild(chip);
    return chip;
  });
  modeRow.appendChild(
    makeButton("Refresh", "ez-edit-btn", () => {
      refreshState();
    }),
  );
  modeRow.appendChild(
    makeButton("New project", "ez-edit-btn", () => {
      newProject();
    }),
  );
  timeline.body.appendChild(modeRow);

  const importField = makeField("Media path", "text", "", "edit/imports/clip01.mp4");
  timeline.body.appendChild(importField.row);
  const labelField = makeField("Label", "text", "", "B-roll 1");
  const trackField = makeField("Track", "number", "0", "0");
  const importRowAt = makeEl("div", "ez-edit-row");
  importRowAt.appendChild(labelField.row);
  importRowAt.appendChild(trackField.row);
  timeline.body.appendChild(importRowAt);
  local.importLabel = labelField.input;
  local.importTrack = trackField.input;
  const edlFormat = makeSelect("EDL format", ["json", "cmx"], "json");
  timeline.body.appendChild(edlFormat.row);
  local.edlFormat = edlFormat.input;
  const importRow = makeEl("div", "ez-edit-row");
  importRow.appendChild(
    makeButton("Import", "ez-edit-btn", () => {
      importClip(
        importField.input.value,
        labelField.input.value,
        Number(trackField.input.value),
      );
    }),
  );
  importRow.appendChild(
    makeButton("Play", "ez-edit-btn", () => {
      previewToggle();
    }),
  );
  importRow.appendChild(
    makeButton("Render server", "ez-edit-btn", () => {
      startRender("server");
    }),
  );
  importRow.appendChild(
    makeButton("Render client", "ez-edit-btn", () => {
      startRender("client");
    }),
  );
  importRow.appendChild(
    makeButton("Export EDL", "ez-edit-btn", () => {
      exportEdl();
    }),
  );
  timeline.body.appendChild(importRow);

  local.stage = makeEl("div", "ez-edit-stage");
  local.canvas = document.createElement("canvas");
  local.canvas.className = "ez-edit-canvas";
  local.canvas.width = 1280;
  local.canvas.height = 720;
  local.stage.appendChild(local.canvas);
  timeline.body.appendChild(local.stage);

  const clips = makeTable("Clips", ["#", "Label", "In / Out", "Track", "Transition"]);
  local.clipsBody = clips.body;
  timeline.body.appendChild(clips.wrap);

  // --- clip actions: the mouse path over the very ops the agent sends ---
  local.selectedLine = makeEl("p", "ez-edit-hint", "Select a clip row to edit it.");
  timeline.body.appendChild(local.selectedLine);
  /** @type {HTMLButtonElement[]} */
  const clipButtons = [];
  const addAction = (label, onClick) => {
    const button = makeButton(label, "ez-edit-btn ez-edit-btn-sm", onClick);
    button.disabled = true;
    clipButtons.push(button);
    return button;
  };

  const trimIn = makeField("In (s)", "number", "0", "0");
  const trimOut = makeField("Out (s)", "number", "2", "2");
  const trimRow = makeEl("div", "ez-edit-row");
  trimRow.appendChild(trimIn.row);
  trimRow.appendChild(trimOut.row);
  trimRow.appendChild(addAction("Set trim", applyTrim));
  timeline.body.appendChild(trimRow);
  local.trimIn = trimIn.input;
  local.trimOut = trimOut.input;

  const clipTrack = makeField("Track", "number", "0", "0");
  const clipGain = makeField("Gain", "number", "1", "1");
  const planeRow = makeEl("div", "ez-edit-row");
  planeRow.appendChild(clipTrack.row);
  planeRow.appendChild(clipGain.row);
  planeRow.appendChild(addAction("Set track", applyTrack));
  planeRow.appendChild(addAction("Set gain", applyGain));
  timeline.body.appendChild(planeRow);
  local.trackField = clipTrack.input;
  local.gainField = clipGain.input;

  const transitionKind = makeSelect("Transition", ["cut", "fade", "wipe"], "cut");
  const transitionDur = makeField("Dur (s)", "number", "0.5", "0.5");
  const transitionRow = makeEl("div", "ez-edit-row");
  transitionRow.appendChild(transitionKind.row);
  transitionRow.appendChild(transitionDur.row);
  local.transitionButton = addAction("Set transition", applyTransition);
  transitionRow.appendChild(local.transitionButton);
  timeline.body.appendChild(transitionRow);
  local.transitionKind = transitionKind.input;
  local.transitionDur = transitionDur.input;

  const moveRow = makeEl("div", "ez-edit-row");
  moveRow.appendChild(addAction("Move earlier", () => nudgeClip(-1)));
  moveRow.appendChild(addAction("Move later", () => nudgeClip(1)));
  moveRow.appendChild(addAction("Remove clip", removeSelectedClip));
  timeline.body.appendChild(moveRow);
  local.clipButtons = clipButtons;

  // --- graphics: text planes the client render draws ---
  const graphicsText = makeField("Text", "text", "", "Lower third");
  const graphicsAt = makeField("At (s)", "number", "0", "0");
  const graphicsDur = makeField("For (s)", "number", "3", "3");
  timeline.body.appendChild(graphicsText.row);
  const graphicsRow = makeEl("div", "ez-edit-row");
  graphicsRow.appendChild(graphicsAt.row);
  graphicsRow.appendChild(graphicsDur.row);
  graphicsRow.appendChild(
    makeButton("Add overlay", "ez-edit-btn ez-edit-btn-sm", () => addGraphics("overlay")),
  );
  graphicsRow.appendChild(
    makeButton("Add caption", "ez-edit-btn ez-edit-btn-sm", () => addGraphics("caption")),
  );
  graphicsRow.appendChild(
    makeButton("Remove overlay", "ez-edit-btn ez-edit-btn-sm", () =>
      removeGraphics("overlay"),
    ),
  );
  graphicsRow.appendChild(
    makeButton("Remove caption", "ez-edit-btn ez-edit-btn-sm", () =>
      removeGraphics("caption"),
    ),
  );
  timeline.body.appendChild(graphicsRow);
  local.graphicsText = graphicsText.input;
  local.graphicsAt = graphicsAt.input;
  local.graphicsDur = graphicsDur.input;

  const overlays = makeTable("Overlays", ["Kind", "Text / Source", "Timing"]);
  local.overlaysBody = overlays.body;
  timeline.body.appendChild(overlays.wrap);
  const captions = makeTable("Captions", ["Text", "Timing"]);
  local.captionsBody = captions.body;
  timeline.body.appendChild(captions.wrap);
  const jobs = makeTable("Jobs", ["Kind", "State", "Mode", "Message"]);
  local.jobsBody = jobs.body;
  timeline.body.appendChild(jobs.wrap);
  el.appendChild(timeline.section);

  // --- client render + local MCP ---
  const client = makeSection("This browser");
  const execRow = makeEl("div", "ez-edit-row");
  execRow.appendChild(
    makeButton("Connect executor", "ez-edit-btn", () => {
      toggleExecutor();
    }),
  );
  execRow.appendChild(
    makeButton("Relay local tools", "ez-edit-btn", () => {
      toggleRelay();
    }),
  );
  execRow.appendChild(makeEl("span", "ez-edit-hint", "client id " + clientId().slice(0, 8)));
  client.body.appendChild(execRow);

  const mcpField = makeField(
    "MCP endpoint",
    "text",
    "",
    "http://127.0.0.1:3000/mcp",
  );
  client.body.appendChild(mcpField.row);
  const mcpRow = makeEl("div", "ez-edit-row");
  mcpRow.appendChild(
    makeButton("Add", "ez-edit-btn", () => {
      addServer(mcpField.input.value);
      mcpField.input.value = "";
    }),
  );
  mcpRow.appendChild(
    makeButton("Discover all", "ez-edit-btn", () => {
      state.servers
        .filter((row) => row.enabled !== false)
        .forEach((row) => {
          discoverServer(row);
        });
    }),
  );
  client.body.appendChild(mcpRow);
  local.mcpList = makeEl("div", "ez-edit-mcp");
  client.body.appendChild(local.mcpList);
  client.body.appendChild(
    makeEl(
      "p",
      "ez-edit-hint",
      "Only loopback endpoints (127.0.0.1, localhost, ::1) are contacted from the browser.",
    ),
  );
  el.appendChild(client.section);

  // Space previews and Delete cuts, but only away from a field or a button.
  el.addEventListener("keydown", (event) => {
    const target = /** @type {HTMLElement} */ (event.target);
    const tag = String((target && target.tagName) || "").toUpperCase();
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || tag === "BUTTON") {
      return;
    }
    if (event.key === " ") {
      event.preventDefault();
      previewToggle();
      return;
    }
    if (event.key === "Delete" || event.key === "Backspace") {
      event.preventDefault();
      removeSelectedClip();
    }
  });

  ui = local;
  renderAll();
  refreshState({ quiet: true });
}

/**
 * Create (once) the right-docked floating panel used without an extension host.
 * @returns {HTMLElement} The floating host element.
 */
function ensureFloating() {
  const existing = document.getElementById(FLOAT_ID);
  if (existing) {
    return existing;
  }
  const host = makeEl("aside", "ez-edit-floating");
  host.id = FLOAT_ID;
  host.setAttribute("hidden", "");
  host.setAttribute("role", "complementary");
  host.setAttribute("aria-label", "EZ editing lane");
  const bar = makeEl("div", "ez-edit-row ez-edit-float-bar");
  bar.appendChild(makeEl("strong", "ez-edit-title", "EZ Edit"));
  bar.appendChild(
    makeButton("Close", "ez-edit-btn", () => {
      host.setAttribute("hidden", "");
    }),
  );
  host.appendChild(bar);
  const inner = makeEl("div", "ez-edit-inner");
  host.appendChild(inner);
  document.body.appendChild(host);
  mount(inner);
  return host;
}

/**
 * Show or hide the floating panel.
 * @returns {void}
 */
function toggleFloating() {
  const host = ensureFloating();
  if (host.hasAttribute("hidden")) {
    host.removeAttribute("hidden");
  } else {
    host.setAttribute("hidden", "");
  }
}

/**
 * Open the panel: the docked sidebar tab when available, else the floating one.
 * @returns {void}
 */
function openPanel() {
  const mgr = app && app.extensionManager;
  if (state.docked && mgr) {
    const names = ["toggleSidebarTab", "activateSidebarTab", "setActiveSidebarTab"];
    for (let i = 0; i < names.length; i += 1) {
      if (typeof mgr[names[i]] === "function") {
        try {
          mgr[names[i]](TAB_ID);
          return;
        } catch (_err) {
          /* try the next shape */
        }
      }
    }
  }
  toggleFloating();
}

/**
 * Register the topbar command, trying every command API the frontend offers.
 * @returns {string} The API used, or "" when the caller must add a button.
 */
function registerTopbarCommand() {
  const store = app && app.commandStore;
  if (store && typeof store.registerCommand === "function") {
    try {
      store.registerCommand({
        id: "ez.edit.toggle",
        title: "Toggle EZ Edit panel",
        category: "ez-comfy",
        description: "Agent chat, timeline, browser render, laptop MCP",
        icon: "pi pi-video",
        execute: openPanel,
      });
      return "commandStore";
    } catch (_err) {
      /* fall through to the legacy API */
    }
  }
  if (app && typeof app.registerCommand === "function") {
    try {
      app.registerCommand({
        id: "ez.edit.toggle",
        title: "Toggle EZ Edit panel",
        handler: openPanel,
      });
      return "registerCommand";
    } catch (_err) {
      /* fall through to the header button */
    }
  }
  return "";
}

/**
 * Add a header button when no command API exists.
 * @returns {void}
 */
function addHeaderButton() {
  const menu = document.querySelector(".comfy-menu") || document.querySelector(".comfy-menu-holder");
  const host = menu || document.body;
  const button = makeButton("EZ Edit", "ez-edit-btn ez-edit-topbar-btn", openPanel);
  button.title = "Open the EZ editing lane panel";
  if (menu) {
    menu.appendChild(button);
    return;
  }
  button.classList.add("ez-edit-topbar");
  document.body.appendChild(button);
}

/**
 * The App widgets host ComfyUI renders in App Mode, or null while the graph
 * view owns the page. The sidebar rail belongs to the graph view, so this is
 * the only surface a panel can reach in App Mode.
 * @returns {Element|null} The widgets host, when it is on screen.
 */
function appHost() {
  return document.querySelector(APP_HOST_SELECTOR);
}

/**
 * Place the pane where it landed. Inside the widgets host it is part of the App
 * Mode form, so it goes static there; only the body fallback keeps the fixed
 * left column under the header, the anchor the Outputs dock settled on. Both
 * are inline, the way that dock anchors itself, so the pane stays legible when
 * ez_edit.css never loads; the stacking order stays in the sheet.
 * @param {HTMLElement} pane The pane element.
 * @param {Element|null} host The widgets host it was placed in, when there is one.
 * @returns {void}
 */
function anchorAppPane(pane, host) {
  const style = pane.style;
  if (host) {
    // Inline style beats the sheet, so the fallback's anchor has to come off:
    // left here it would stand the pane over the app's own widget form.
    style.setProperty("position", "static");
    style.removeProperty("left");
    style.removeProperty("top");
    style.removeProperty("bottom");
    return;
  }
  style.setProperty("position", "fixed");
  style.setProperty("left", "16px");
  style.setProperty("top", "56px");
  style.setProperty("bottom", "16px");
}

/**
 * Create (once) the App Mode pane, closed until the launcher opens it. Its
 * body is filled by `mount()`, the same render entry point the sidebar tab
 * uses, so there is only ever one Agent chat on the page.
 * @returns {HTMLElement} The pane element.
 */
function ensureAppPane() {
  const found = document.getElementById(APP_PANE_ID) || appChrome.pane;
  if (found) {
    return found;
  }
  const pane = makeEl("aside", "ez-edit-app-pane");
  pane.id = APP_PANE_ID;
  pane.setAttribute("hidden", "");
  pane.setAttribute("role", "complementary");
  pane.setAttribute("aria-label", "EZ editing lane");
  pane.style.setProperty("display", "flex");
  pane.style.setProperty("flex-direction", "column");
  // The width and the readable-text properties are the same in both placements,
  // so they live here; the placement itself belongs to anchorAppPane().
  pane.style.setProperty("width", "min(420px, 92vw)");
  pane.style.setProperty("background", "var(--comfy-menu-bg, #1e1e1e)");
  pane.style.setProperty("color", "var(--fg-color, #e8e8e8)");
  const bar = makeEl("div", "ez-edit-app-pane-bar");
  bar.appendChild(makeEl("strong", "ez-edit-app-pane-title", "EZ Edit"));
  bar.appendChild(
    makeButton("Close", "ez-edit-btn ez-edit-app-pane-close", () => {
      pane.setAttribute("hidden", "");
    }),
  );
  pane.appendChild(bar);
  pane.appendChild(makeEl("div", "ez-edit-app-pane-body"));
  document.body.appendChild(pane);
  appChrome.pane = pane;
  return pane;
}

/**
 * Create (once) the fixed App Mode launcher holding the button that opens the
 * pane. It sits under the pane's own anchor, and the sheet stacks it above the
 * pane so it stays reachable while the pane is open.
 * @returns {HTMLElement} The launcher element.
 */
function ensureAppLauncher() {
  const found = document.getElementById(APP_LAUNCH_ID) || appChrome.launch;
  if (found) {
    return found;
  }
  const launch = makeEl("div", "ez-edit-app-launch");
  launch.id = APP_LAUNCH_ID;
  launch.style.setProperty("position", "fixed");
  launch.style.setProperty("left", "16px");
  launch.style.setProperty("bottom", "16px");
  launch.appendChild(makeButton("EZ Edit", "ez-edit-btn ez-edit-app-launch-btn", toggleAppPane));
  document.body.appendChild(launch);
  appChrome.launch = launch;
  return launch;
}

/**
 * Show or hide the App Mode pane, filling its body on the first open. This is
 * its own pair of handles: the floating toggle keeps the right-docked aside
 * and the two never share an element.
 * @returns {void}
 */
function toggleAppPane() {
  const pane = ensureAppPane();
  if (!pane.hasAttribute("hidden")) {
    pane.setAttribute("hidden", "");
    return;
  }
  const body = /** @type {HTMLElement|null} */ (pane.querySelector(".ez-edit-app-pane-body"));
  if (body && !appChrome.filled) {
    appChrome.filled = true;
    mount(body);
  }
  pane.removeAttribute("hidden");
}

/**
 * Put the chrome on the page while App Mode is on, and take it off again when
 * it is not: in graph mode the sidebar rail already carries the panel, so a
 * launcher there would be a second way in.
 * @returns {void}
 */
function refreshAppChrome() {
  if (appChrome.destroyed) {
    // destroy() is the operator's take-down, so a later graph event has to
    // leave the page alone rather than build the chrome back up.
    return;
  }
  const host = appHost();
  if (!host) {
    removeAppChrome();
    return;
  }
  ensureAppLauncher();
  const pane = ensureAppPane();
  if (pane.parentNode !== host) {
    host.appendChild(pane);
  }
  anchorAppPane(pane, host);
}

/**
 * Watch for App Mode. Entering or leaving it does not always raise a graph
 * event, so the widgets host is re-checked on the graph `configured` event
 * and on every DOM change.
 * @returns {void}
 */
function installAppChrome() {
  appChrome.destroyed = false;
  refreshAppChrome();
  // setup() can run twice in one session, and each watcher is held by one
  // handle: arming a second would leave destroy() able to stop only the newest.
  if (!appChrome.listener && app.graph && typeof app.graph.addEventListener === "function") {
    appChrome.listener = () => {
      refreshAppChrome();
    };
    app.graph.addEventListener("configured", appChrome.listener);
  }
  if (!appChrome.observer && typeof MutationObserver === "function" && document.body) {
    appChrome.observer = new MutationObserver(() => {
      refreshAppChrome();
    });
    appChrome.observer.observe(document.body, { childList: true, subtree: true });
  }
}

/**
 * Take the launcher and the pane off the page and drop their handles, so a
 * later App Mode pass builds them again from scratch. The watcher stays: it
 * is the thing that notices the next App Mode.
 * @returns {void}
 */
function removeAppChrome() {
  [appChrome.launch, appChrome.pane].forEach((el) => {
    if (el && el.parentNode) {
      el.parentNode.removeChild(el);
    }
  });
  appChrome.launch = null;
  appChrome.pane = null;
  appChrome.filled = false;
}

/**
 * Take the App Mode chrome off the page and stop watching for a host, so a
 * later graph event cannot bring it back.
 * @returns {void}
 */
function destroyAppChrome() {
  appChrome.destroyed = true;
  if (appChrome.observer) {
    appChrome.observer.disconnect();
    appChrome.observer = null;
  }
  if (appChrome.listener && app.graph && typeof app.graph.removeEventListener === "function") {
    app.graph.removeEventListener("configured", appChrome.listener);
  }
  appChrome.listener = null;
  removeAppChrome();
}

app.registerExtension({
  name: "ez_edit.panel",
  /**
   * Register the Edit sidebar tab, wire the topbar entry point, and put the
   * App Mode launcher and pane on the page.
   * @returns {Promise<void>} Resolves once registered.
   */
  async setup() {
    state.servers = loadServers();
    const mgr = app && app.extensionManager;
    if (mgr && typeof mgr.registerSidebarTab === "function") {
      try {
        mgr.registerSidebarTab({
          id: TAB_ID,
          icon: "pi pi-video",
          title: "Edit",
          tooltip: "Agent chat, timeline, browser render, laptop MCP",
          type: "custom",
          render: mount,
        });
        state.docked = true;
      } catch (_err) {
        state.docked = false;
      }
    }
    if (!registerTopbarCommand()) {
      addHeaderButton();
    }
    installAppChrome();
    if (typeof window !== "undefined") {
      // The destroy path is the operator's escape hatch, not a frontend hook.
      // window declares no type for the key, so the write goes through
      // Object.assign rather than a property assignment tsc cannot check.
      /** @type {EzAppChromeHandle} */
      const handle = { destroy: destroyAppChrome };
      Object.assign(window, { __ezEditAppChrome: handle });
    }
    refreshState({ quiet: true });
  },
});
