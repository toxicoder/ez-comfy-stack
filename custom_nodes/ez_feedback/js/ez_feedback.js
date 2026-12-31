/**
 * Header chrome for ez-comfy reports: two buttons, error capture, no blocking.
 *
 * Mounts "Report a bug" and "Request a feature" into the App widgets host
 * (`[data-testid=linear-widgets]`), or a fixed-position fallback, and keeps
 * them mounted through a MutationObserver on `document.body` the way the
 * occupancy chip does. That observer also watches for the frontend's
 * "Loading aborted due to error reloading workflow data" modal and adds one
 * "Report this error" button to it, so a graph that will not open is still
 * reportable. Prefill comes from the live graph (`extra.lab_*`), failures go
 * into the shared ring buffer, and every dialog/banner lives in
 * `ez_feedback_core.js`, reached through `window.EzFeedback` at click time so
 * extension load order cannot break this file.
 *
 * Nodes 2.0 safe: no LiteGraph widget hooks, no canvas resize, no queue hook,
 * and nothing here can delay a run. The `loadGraphData` wrapper only observes
 * and rethrows, so an aborted load aborts exactly as it did before.
 */
import { app } from "../../scripts/app.js";
/**
 * Raw value a report field may carry before the core stringifies it.
 * @typedef {string|number|boolean|null|undefined} EzFieldValue
 */

/**
 * Context or Environment input: `[[label, value], ...]` or a plain object.
 * @typedef {Array<Array<*>>|Object<string, *>} EzPairSource
 */

/**
 * Opaque handle on `window.EzFeedback`; the core is loaded lazily.
 * @typedef {Object<string, *>} EzFeedbackCore
 */

/**
 * ComfyUI `app.api`, untyped under `--noResolve`.
 * @typedef {Object<string, *>} EzApi
 */

/**
 * `node.graph.extra`: keys the frontend owns, this pack only reads.
 * @typedef {Object<string, *>} EzGraphExtra
 */

/**
 * The App Mode block stamped on the graph (`extra.lab_app_mode`).
 * @typedef {Object<string, *>} EzAppMode
 */

/**
 * Parsed `/system_stats` response; the frontend owns its shape.
 * @typedef {Object<string, *>} EzSystemStats
 */

/**
 * Environment facts a report carries, one string per fact.
 * @typedef {Object<string, string>} EzSystemFacts
 */

/**
 * ComfyUI event or its `detail`; the frontend owns the shape.
 * @typedef {Object<string, *>} EzComfyEvent
 */

/**
 * Failure detail normalized out of a ComfyUI execution error.
 * @typedef {Object} EzFailureDetail
 * @property {string} [prompt_id] Prompt the failure belongs to.
 * @property {string|number} [node_id] Failing node id.
 * @property {string} [node_type] Failing node type.
 * @property {string} [exception_type] Exception class name.
 * @property {string} [exception_message] Exception message.
 * @property {string} [traceback] Traceback text.
 * @property {EzJsonMap} [current_inputs] Widget values of the failing node.
 * @property {EzJsonMap} [current_outputs] Outputs of the failing node.
 */

/**
 * Open-ended JSON bag; the sender owns keys this file cannot pin down.
 * @typedef {Object<string, *>} EzJsonMap
 */

/**
 * Overrides a caller layers onto an auto-built report.
 * @typedef {Object} EzReportOverrides
 * @property {string} [summary] One-line issue summary.
 * @property {EzPairSource} [context] Context pairs.
 * @property {string} [traceback] Traceback text.
 */

/**
 * Report as the core's dialog takes it in; every field is optional.
 * @typedef {Object} EzReportPartial
 * @property {string} [kind] `bug` or `enhancement`.
 * @property {string} [surface] Shared surface id; `global` when omitted.
 * @property {string} [app] `extra.lab_rel` when the surface is the App.
 * @property {string} [summary] One-line issue summary.
 * @property {EzPairSource} [context] Caller-supplied context pairs.
 * @property {EzPairSource} [environment] Caller-supplied environment pairs.
 * @property {string} [traceback] Traceback rendered as a fenced block.
 */


const BAR_ID = "ez-fb-bar";
const HOST_SELECTOR = "[data-testid=linear-widgets]";
const SYSTEM_PATH = "/system_stats";
const NOTE_MAX = 240;
const MESSAGE_MAX = 1000;
const DETAIL_MAX = 1000;
const SUMMARY_MAX = 120;
const MODAL_TEXT_MAX = 2000;
const LOAD_SCAN_MS = 250;
// A modal can be inserted before its text lands, so the scan keeps the hosts it
// saw and re-checks them. The ladder is bounded: it stops once a modal is
// caught, and only a real DOM mutation re-arms it after that.
const LOAD_SCAN_RETRY_MS = 1500;
const LOAD_SCAN_RETRY_MAX = 3;
const LOAD_CANDIDATE_MAX = 8;
const LOAD_FILER_LABEL = "Report this error";
const LOAD_FILER_ATTR = "ezFbLoadFiler";
const LOAD_ABORT_TEXT = "Loading aborted due to error reloading workflow data";
const DIALOG_SELECTOR = '[role="dialog"], .comfy-modal, .comfy-dialog, .p-dialog';
const GITHUB_URL = "https://github.com";
const FALLBACK_REPO = "toxicoder/ez-comfy-stack";
const ERROR_KEYS = [
  "prompt_id",
  "node_id",
  "node_type",
  "exception_type",
  "exception_message",
];

/**
 * The shared machinery, resolved lazily so load order cannot break us.
 * @returns {EzFeedbackCore|null} `window.EzFeedback`, or null before it loads.
 */
function core() {
  return (typeof window !== "undefined" && window.EzFeedback) || null;
}

/**
 * The new-issue URL both report buttons hand off to.
 *
 * The core owns it (`ISSUES_NEW` in `ez_feedback_core.js`), so a repo rename or
 * a moved issue template moves every report path at once. `FALLBACK_REPO` is
 * the one literal this file keeps and only for the branch where that module
 * never loaded: this file may not import it (the pack ships one import), and
 * with no core on the page nothing else can name the repo. A stale tab beats a
 * button that does nothing.
 * @returns {string} New-issue URL, without a query string.
 */
function issuesBaseUrl() {
  const fb = core();
  const shared = fb && typeof fb.ISSUES_NEW === "string" ? fb.ISSUES_NEW : "";
  return shared || GITHUB_URL + "/" + FALLBACK_REPO + "/issues/new";
}

/**
 * Comfy API client when the frontend exposes one.
 * @returns {EzApi|null} `app.api`.
 */
function apiClient() {
  return (app && app.api) || null;
}

/**
 * Backend URL, honoring Comfy's api prefix when present.
 * @param {string} path Route path.
 * @param {string} unprefixed Fallback when there is no api client.
 * @returns {string} Fetchable path.
 */
function apiUrl(path, unprefixed) {
  const client = apiClient();
  if (client && typeof client.apiURL === "function") {
    return client.apiURL(path);
  }
  return unprefixed;
}

/**
 * Collapse whitespace and cap a field so a report line stays short.
 * @param {EzFieldValue} value Raw text.
 * @param {number} max Maximum length, including the trailing dots when trimmed.
 * @returns {string} Single-line text.
 */
function clip(value, max) {
  const text = String(value === undefined || value === null ? "" : value)
    .split(/\s+/)
    .join(" ")
    .trim();
  if (text.length <= max) {
    return text;
  }
  if (max < 2) {
    return "";
  }
  return text.slice(0, max - 3) + "...";
}

/**
 * `extra` of the graph that is open right now.
 * @returns {EzGraphExtra} Graph extra, or `{}`.
 */
function graphExtra() {
  return (app && app.graph && app.graph.extra) || {};
}

/**
 * Name of the workflow the workflow manager has active.
 * @returns {string} Workflow name, or `""`.
 */
function activeWorkflowName() {
  return (app && app.workflowManager && app.workflowManager.activeWorkflow
    && app.workflowManager.activeWorkflow.name) || "";
}

/**
 * Count of nodes on the current graph.
 * @returns {number} Node count.
 */
function nodeCount() {
  const nodes = (app && app.graph && app.graph.nodes) || [];
  return Array.isArray(nodes) ? nodes.length : 0;
}

/**
 * The App Mode block stamped on the graph.
 * @returns {EzAppMode} `{lane, occupancy, default_view}` shaped data.
 */
function appMode() {
  const mode = graphExtra().lab_app_mode;
  return mode && typeof mode === "object" ? mode : {};
}

let systemFacts = {};
let lastFailure = null;
let lastLoadFailure = null;
let loadScanTimer = 0;
let loadScanRetryTimer = 0;
let loadScanTries = 0;
let loadGraphWrapped = false;
const pendingLoadNodes = [];
// Modals the scan saw before their text landed, re-checked on every later scan.
const loadCandidates = [];

/**
 * Pick the torch / CUDA / GPU / OS facts a report should carry.
 * @param {EzSystemStats} data Parsed `/system_stats` payload.
 * @returns {EzSystemFacts} Fact map; empty keys are dropped later.
 */
function pickSystemFacts(data) {
  const payload = data && typeof data === "object" ? data : {};
  const system = payload.system && typeof payload.system === "object" ? payload.system : {};
  const devices = Array.isArray(payload.devices) ? payload.devices : [];
  const device = devices[0] || {};
  return {
    comfyui: payload.comfyui_version || system.comfyui_version || "",
    os: system.os || "",
    python: system.python_version || "",
    gpu: device.name || "",
    device_type: device.type || "",
    torch: device.torch_version || "",
    cuda: device.cuda_version || "",
  };
}

/**
 * Environment pairs from the last best-effort `/system_stats` read.
 * @returns {Array<Array<string>>} Pairs; empty when the route was absent.
 */
function systemPairs() {
  const labels = {
    comfyui: "ComfyUI",
    os: "OS",
    python: "Python",
    gpu: "GPU",
    device_type: "Device",
    torch: "torch",
    cuda: "CUDA",
  };
  const pairs = [];
  Object.keys(labels).forEach((key) => {
    const value = String(systemFacts[key] || "").trim();
    if (value) {
      pairs.push([labels[key], value]);
    }
  });
  return pairs;
}

/**
 * Fetch `/system_stats` once per setup; absent or offline degrades silently.
 * @returns {Promise<object>} The facts that resolved.
 */
async function loadSystemStats() {
  try {
    const response = await fetch(apiUrl(SYSTEM_PATH, "/api" + SYSTEM_PATH), {
      headers: { Accept: "application/json" },
    });
    if (!response.ok) {
      return systemFacts;
    }
    const data = await response.json();
    systemFacts = pickSystemFacts(data);
  } catch (_err) {
    systemFacts = {};
  }
  return systemFacts;
}

/**
 * Surface id for a report: the App when a lab graph is open, else global.
 * @returns {string} "app" or "global".
 */
function currentSurface() {
  return String(graphExtra().lab_rel || "").trim() ? "app" : "global";
}

/**
 * Context pairs describing the graph behind the report.
 *
 * Reads `extra.lab_rel`, `lab_app_mode` (lane, occupancy, default_view),
 * `lab_description`, `lab_note` (clipped), `lab_quality_caption`,
 * `lab_album`, the node count, and the active workflow name. Everything is
 * behind optional access so a bare graph is fine.
 * @returns {Array<Array<string>>} Label/value pairs for `## Context`.
 */
function graphContext() {
  const extra = graphExtra();
  const mode = appMode();
  const pairs = [];
  const push = (label, value) => {
    const text = String(value === undefined || value === null ? "" : value).trim();
    if (text) {
      pairs.push([label, text]);
    }
  };
  push("App", extra.lab_rel);
  push("Workflow", activeWorkflowName());
  push("Lane", mode.lane);
  push("Occupancy", mode.occupancy);
  push("Default view", mode.default_view);
  push("Description", clip(extra.lab_description, NOTE_MAX));
  push("Note", clip(extra.lab_note, NOTE_MAX));
  push("Quality", extra.lab_quality_caption);
  push("Album", extra.lab_album);
  push("Nodes", nodeCount());
  return pairs;
}

/**
 * Build the partial report a click should open.
 * @param {string} kind "bug" or "enhancement".
 * @param {EzReportOverrides} [extra] `{summary, context, traceback}` overrides.
 * @returns {EzReportPartial} Partial report for the core dialog.
 */
function reportFor(kind, extra) {
  const options = extra && typeof extra === "object" ? extra : {};
  const rel = String(graphExtra().lab_rel || "").trim();
  const context = Array.isArray(options.context) ? options.context : graphContext();
  return {
    kind,
    surface: rel ? "app" : "global",
    app: rel,
    summary: options.summary || "",
    context,
    environment: systemPairs(),
    traceback: options.traceback || "",
  };
}

/**
 * Pull the fields the frontend sends on an execution event.
 * @param {EzComfyEvent} event Comfy event, or its `detail`.
 * @returns {EzFailureDetail} Normalized failure detail.
 */
function failureDetail(event) {
  const raw = (event && event.detail) || event || {};
  const detail = {};
  ERROR_KEYS.forEach((key) => {
    if (raw[key] !== undefined && raw[key] !== null && raw[key] !== "") {
      detail[key] = raw[key];
    }
  });
  detail.traceback = raw.traceback;
  detail.current_inputs = raw.current_inputs;
  detail.current_outputs = raw.current_outputs;
  return detail;
}

/**
 * One-line detail for the ring buffer entry.
 * @param {EzFailureDetail} detail Normalized failure detail.
 * @returns {string} Compact text.
 */
function failureLine(detail) {
  const bits = [];
  if (detail.prompt_id) {
    bits.push("prompt " + detail.prompt_id);
  }
  if (detail.node_id !== undefined) {
    bits.push("node " + detail.node_id);
  }
  if (detail.node_type) {
    bits.push("type " + detail.node_type);
  }
  if (detail.exception_type) {
    bits.push(String(detail.exception_type));
  }
  return clip(bits.join(" "), DETAIL_MAX);
}

/**
 * Textual traceback for the report, from the event's `traceback` field.
 * @param {EzFailureDetail} detail Normalized failure detail.
 * @returns {string} Traceback text, or `""`.
 */
function failureTraceback(detail) {
  const raw = detail.traceback;
  if (Array.isArray(raw)) {
    return raw.map((line) => String(line)).join("\n").trim();
  }
  return String(raw || "").trim();
}

/**
 * JSON dump of the failing node inputs and outputs for `## Context`.
 * @param {EzFailureDetail} detail Normalized failure detail.
 * @returns {Array<Array<string>>} Context pairs from the event.
 */
function failureContext(detail) {
  const pairs = graphContext();
  const dump = (value) => {
    try {
      return clip(JSON.stringify(value), DETAIL_MAX);
    } catch (_err) {
      return String(value);
    }
  };
  if (detail.current_inputs) {
    pairs.push(["Failing inputs", dump(detail.current_inputs)]);
  }
  if (detail.current_outputs) {
    pairs.push(["Produced outputs", dump(detail.current_outputs)]);
  }
  return pairs;
}

/**
 * Record a failed or interrupted execution and offer the report banner.
 *
 * Additive only: this never throws into the frontend and never touches the
 * queue path, so a run cannot be blocked by report machinery.
 * @param {string} kind Report kind, "bug" for both failure events.
 * @param {string} headline Banner line.
 * @param {EzComfyEvent} event Comfy execution event.
 * @returns {void}
 */
function captureFailure(kind, headline, event) {
  try {
    const detail = failureDetail(event);
    const message = clip(
      detail.exception_message || detail.exception_type || headline,
      MESSAGE_MAX
    );
    const entry = {
      ts: new Date().toISOString(),
      surface: currentSurface(),
      message,
      detail: failureLine(detail),
    };
    const fb = core();
    if (!fb) {
      return;
    }
    fb.recordError(entry);
    lastFailure = {
      headline,
      summary: message,
      context: failureContext(detail),
      traceback: failureTraceback(detail),
    };
    fb.showBanner(reportFor(kind, lastFailure), { message: headline });
    const toast = app && app.extensionManager && app.extensionManager.toast;
    if (toast && typeof toast.addToast === "function") {
      toast.addToast({ title: "ez-comfy", detail: headline, type: "error", timeout: 6000 });
    }
  } catch (_err) {
    // Report chrome must never break a run.
  }
}

/**
 * Remember an aborted workflow load: the ring entry a report quotes, and the
 * message / stack the modal filer needs when the operator clicks later.
 * @param {*} err The thrown value, or a rejected promise reason.
 * @returns {void}
 */
function recordLoadFailure(err) {
  try {
    const text = String(
      (err && err.message) || (err && err.toString ? err.toString() : err) || "",
    ).trim();
    if (!text) {
      return;
    }
    lastLoadFailure = {
      message: clip(text, MESSAGE_MAX),
      stack: String((err && err.stack) || text),
    };
    const fb = core();
    if (fb && typeof fb.recordError === "function") {
      fb.recordError({
        ts: new Date().toISOString(),
        surface: "load-error",
        message: clip(text, MESSAGE_MAX),
        detail: "workflow load aborted",
      });
    }
  } catch (_err) {
    // Capture must never change how the load itself fails.
  }
}

/**
 * Wrap `app.loadGraphData` once so an aborted workflow load is recorded.
 *
 * The rethrow is what keeps the frontend's own error path intact: this only
 * observes. The guard flag makes repeat setup calls (hot reload, a second
 * registerExtension pass) idempotent.
 * @returns {void}
 */
function wrapLoadGraphData() {
  if (loadGraphWrapped || !app || typeof app.loadGraphData !== "function") {
    return;
  }
  loadGraphWrapped = true;
  const original = app.loadGraphData;
  app.loadGraphData = function loadGraphData(graphData, ...rest) {
    try {
      const result = original.apply(app, [graphData].concat(rest));
      if (result && typeof result.then === "function") {
        return result.then(undefined, (err) => {
          recordLoadFailure(err);
          throw err;
        });
      }
      return result;
    } catch (err) {
      recordLoadFailure(err);
      throw err;
    }
  };
}

/**
 * Does this element carry the frontend's workflow-load abort text?
 * @param {Element} node Candidate element.
 * @returns {boolean} True when the modal says the load was aborted.
 */
function carriesLoadAbort(node) {
  return String((node && node.textContent) || "").indexOf(LOAD_ABORT_TEXT) >= 0;
}

/**
 * The dialog an element belongs to, or the element itself when it stands alone.
 * @param {Element} node Added node.
 * @returns {Element} The element the filer button should live in.
 */
function loadErrorHost(node) {
  if (node && typeof node.closest === "function") {
    const dialog = node.closest(DIALOG_SELECTOR);
    if (dialog) {
      return dialog;
    }
  }
  return node;
}

/**
 * Open the report dialog for the aborted load, with the modal text attached.
 * @param {string} modalText Text the modal showed.
 * @returns {void}
 */
function openLoadErrorReport(modalText) {
  const fb = core();
  if (!fb || typeof fb.openReport !== "function") {
    return;
  }
  const text = String(modalText || "").split(/\s+/).join(" ").trim();
  const cut = text.indexOf(LOAD_ABORT_TEXT);
  const tail = clip(cut >= 0 ? text.slice(cut + LOAD_ABORT_TEXT.length) : text, MODAL_TEXT_MAX);
  const summary = clip(
    tail || (lastLoadFailure && lastLoadFailure.message) || LOAD_ABORT_TEXT,
    SUMMARY_MAX
  );
  const context = graphContext();
  context.push(["Modal text", tail || LOAD_ABORT_TEXT]);
  fb.openReport({
    kind: "bug",
    surface: "load-error",
    summary,
    context,
    environment: systemPairs(),
    traceback: (lastLoadFailure && lastLoadFailure.stack) || text || LOAD_ABORT_TEXT,
  });
}

/**
 * Add the one "Report this error" button to a load-abort modal.
 * @param {Element} host The modal element.
 * @returns {void}
 */
function injectLoadFiler(host) {
  if (!host || !host.dataset || host.dataset[LOAD_FILER_ATTR] === "1") {
    return;
  }
  host.dataset[LOAD_FILER_ATTR] = "1";
  const modalText = String(host.textContent || "");
  const button = document.createElement("button");
  button.type = "button";
  button.className = "ez-fb-btn ez-fb-btn-report";
  button.setAttribute("data-ez-fb-load-filer", "1");
  appendIcon(button);
  button.appendChild(document.createTextNode(LOAD_FILER_LABEL));
  button.addEventListener("click", () => {
    openLoadErrorReport(modalText);
  });
  host.appendChild(button);
}

/**
 * Keep a modal the scan reached before its text landed.
 *
 * The frontend fills an abort modal after it inserts the node, so a host that
 * carries no abort text yet is not a miss: it is a candidate. The list is
 * capped, and the oldest host leaves first.
 * @param {Element} host The modal element to re-check.
 * @returns {void}
 */
function rememberLoadCandidate(host) {
  if (!host || loadCandidates.indexOf(host) >= 0) {
    return;
  }
  if (loadCandidates.length >= LOAD_CANDIDATE_MAX) {
    loadCandidates.shift();
  }
  loadCandidates.push(host);
}

/**
 * Find every load-abort modal and offer the filer once on each.
 *
 * Mutation records give the added nodes; the dialog sweep also catches a modal
 * that was already in the DOM when this extension mounted. A host that carried
 * no abort text on the first pass stays a candidate, so a modal whose text
 * arrives late is still caught by the next pass.
 * @returns {void}
 */
function scanLoadErrors() {
  try {
    const hosts = new Set();
    pendingLoadNodes.splice(0, pendingLoadNodes.length).forEach((node) => {
      if (!node.isConnected) {
        return;
      }
      if (carriesLoadAbort(node)) {
        hosts.add(loadErrorHost(node));
      } else {
        rememberLoadCandidate(loadErrorHost(node));
      }
    });
    Array.prototype.forEach.call(document.querySelectorAll(DIALOG_SELECTOR), (modal) => {
      if (carriesLoadAbort(modal)) {
        hosts.add(modal);
      }
    });
    for (let i = loadCandidates.length - 1; i >= 0; i -= 1) {
      const host = loadCandidates[i];
      // A host that left the page or was caught by the sweep stops being owed a
      // pass, so the list drains and the reschedule below goes quiet.
      if (!host.isConnected || hosts.has(host)) {
        loadCandidates.splice(i, 1);
      } else if (carriesLoadAbort(host)) {
        loadCandidates.splice(i, 1);
        hosts.add(host);
      }
    }
    hosts.forEach((host) => injectLoadFiler(host));
    rescheduleLoadScan();
  } catch (_err) {
    // Report chrome never breaks the frontend's own DOM pass.
  }
}

/**
 * Re-sweep while a modal is still waiting for its text, then stop.
 *
 * The ladder is the bounded half of the fix: a modal that never mutates again
 * still gets a few passes, and once every candidate is caught the budget goes
 * back to zero so the next abort modal gets its own.
 * @returns {void}
 */
function rescheduleLoadScan() {
  if (!loadCandidates.length) {
    loadScanTries = 0;
    return;
  }
  if (loadScanTries >= LOAD_SCAN_RETRY_MAX) {
    return;
  }
  loadScanTries += 1;
  window.clearTimeout(loadScanRetryTimer);
  loadScanRetryTimer = window.setTimeout(scanLoadErrors, LOAD_SCAN_RETRY_MS);
}

/**
 * Debounce the modal scan: a graph load appends a burst of nodes.
 * @returns {void}
 */
function scheduleLoadScan() {
  window.clearTimeout(loadScanTimer);
  loadScanTimer = window.setTimeout(scanLoadErrors, LOAD_SCAN_MS);
}

/**
 * Queue nodes the DOM observer saw added, for the debounced modal scan.
 * @param {Array<MutationRecord>} records Observer records.
 * @returns {void}
 */
function noteAddedNodes(records) {
  (Array.isArray(records) ? records : []).forEach((record) => {
    const added = (record && record.addedNodes) || [];
    Array.prototype.forEach.call(added, (node) => {
      if (node && node.nodeType === 1) {
        pendingLoadNodes.push(node);
      } else if (node && node.nodeType === 3 && node.parentElement) {
        pendingLoadNodes.push(node.parentElement);
      }
    });
  });
  // A late fill mutates a node the scan already saw, so a pending candidate is
  // worth a pass even when this burst added nothing of its own.
  if (pendingLoadNodes.length || loadCandidates.length) {
    scheduleLoadScan();
  }
}

/**
 * Reuse or create the header button bar.
 * @returns {HTMLElement} The bar element.
 */
function ensureBar() {
  let el = document.getElementById(BAR_ID);
  if (el) {
    return el;
  }
  el = document.createElement("div");
  el.id = BAR_ID;
  el.setAttribute("role", "toolbar");
  el.setAttribute("aria-label", "ez-comfy feedback");
  document.body.appendChild(el);
  return el;
}

/**
 * Prepend the core's GitHub mark and a space, when the core has loaded.
 * @param {HTMLElement} node Button to decorate.
 * @returns {void}
 */
function appendIcon(node) {
  const fb = core();
  const icon = fb && typeof fb.githubIcon === "function" ? fb.githubIcon() : null;
  if (icon) {
    node.appendChild(icon);
    node.appendChild(document.createTextNode(" "));
  }
}

/**
 * One labelled report button for the bar.
 * @param {string} label Button text.
 * @param {string} kind "bug" or "enhancement".
 * @returns {HTMLButtonElement} The button.
 */
function makeReportButton(label, kind) {
  const node = document.createElement("button");
  node.type = "button";
  node.className = "ez-fb-btn";
  node.setAttribute("data-ez-fb-kind", kind);
  appendIcon(node);
  node.appendChild(document.createTextNode(label));
  node.addEventListener("click", () => {
    const fb = core();
    if (fb && typeof fb.openReport === "function") {
      fb.openReport(reportFor(kind));
      return;
    }
    const surface = currentSurface();
    const rel = String(graphExtra().lab_rel || "").trim();
    const params = new URLSearchParams({
      title: clip((kind === "enhancement" ? "Feature request" : "Bug report") + " from " + (rel || surface), 140),
      labels: kind === "enhancement" ? "enhancement" : "bug",
    });
    window.open(issuesBaseUrl() + "?" + params.toString(), "_blank", "noopener");
  });
  return node;
}

/**
 * Fill the bar with the two buttons (re-rendered on every graph change).
 * @param {HTMLElement} el The bar element.
 * @returns {void}
 */
function renderBar(el) {
  el.innerHTML = "";
  el.append(makeReportButton("Report a bug", "bug"), makeReportButton("Request a feature", "enhancement"));
}

/**
 * Stick the bar into the App widgets host, else pin it under the header.
 * @param {HTMLElement} el The bar element.
 * @returns {void}
 */
function mountBar(el) {
  const host = document.querySelector(HOST_SELECTOR);
  if (host) {
    el.className = "ez-fb-bar ez-fb-bar-inline";
    if (el.parentElement !== host) {
      host.appendChild(el);
    }
    return;
  }
  el.className = "ez-fb-bar ez-fb-bar-fixed";
  if (el.parentElement !== document.body) {
    document.body.appendChild(el);
  }
}

/**
 * Re-render and re-mount the bar after the graph or the DOM changed.
 * @returns {void}
 */
function refreshChrome() {
  const el = ensureBar();
  renderBar(el);
  mountBar(el);
}

app.registerExtension({
  name: "ez.feedback.chrome",
  /**
   * Mount the buttons, watch the graph and the DOM, and start error capture.
   * @returns {Promise<void>}
   */
  async setup() {
    const client = apiClient();
    if (client && typeof window !== "undefined") {
      // Core resolves the api prefix through this handle without importing
      // anything ComfyUI-owned.
      window.__ezFeedbackApi = client;
    }
    if (typeof window !== "undefined") {
      // The sidebar panel describes the graph the same way the bar does, and
      // reaches it lazily so load order still cannot break either of them.
      window.__ezFeedbackGraphContext = graphContext;
    }
    wrapLoadGraphData();
    refreshChrome();
    if (app.graph && typeof app.graph.addEventListener === "function") {
      app.graph.addEventListener("configured", () => {
        refreshChrome();
      });
    }
    const observer = new MutationObserver((records) => {
      const el = document.getElementById(BAR_ID);
      if (el) {
        mountBar(el);
      }
      noteAddedNodes(records);
    });
    // characterData as well as childList: a modal filled through a text node
    // mutates without adding one, and that fill is what the filer waits for.
    observer.observe(document.body, { childList: true, subtree: true, characterData: true });
    scanLoadErrors();
    if (client && typeof client.addEventListener === "function") {
      client.addEventListener("execution_error", (event) => {
        captureFailure("bug", "Run failed - report it with the graph context attached.", event);
      });
      client.addEventListener("execution_interrupted", (event) => {
        captureFailure("bug", "Run interrupted - report it if that was not you.", event);
      });
    }
    loadSystemStats();
  },
});
