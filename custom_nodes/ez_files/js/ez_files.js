/**
 * Files sidebar: browse the output and input folders.
 *
 * Two roots, both resolved server-side by id (ez_files/browser.py), so the
 * client never sends a path it has not seen: a row carries the root id it came
 * from, and the panel only ever asks for a rel under the root it is showing.
 * Listing is lazy - a directory row fetches its own children on the first
 * click - because the output root holds every generation the stack has ever
 * written and walking it on open would be one request per folder.
 *
 * Search replaces the list rather than filtering it, because a search spans the
 * whole root while the list shows one directory. Delete is the one destructive
 * verb and the only one that asks twice: the confirm step names how many rows it
 * will take and says the removal is permanent, because the route unlinks with
 * no trash and no move to a backup.
 *
 * App Mode takes the sidebar rail with it, so the launcher and the pane are
 * page-level elements of their own and exist only while the widgets host is in
 * the document. No canvas nodes and no LiteGraph widgets: nothing here touches
 * the graph but the "configured" event the mount re-evaluates on.
 */
import { app } from "../../scripts/app.js";

/**
 * One file or directory a tree or search route returned. Every field is read
 * defensively, so all stay optional.
 * @typedef {Object} EzFilesEntry
 * @property {string=} rel "/"-separated path under the root.
 * @property {string=} name Filename or directory name the row shows.
 * @property {string=} kind image, video, audio, text, model, or other.
 * @property {number=} size Bytes on disk; 0 for a directory.
 * @property {number=} mtime Unix seconds; 0.0 for a directory.
 * @property {boolean=} isDir True for a directory row.
 */

/**
 * One file the delete route refused while handling the rest of the batch.
 * @typedef {Object} EzFilesDeleteError
 * @property {string=} rel File the route could not delete.
 * @property {string=} error Why the route said no.
 */

/**
 * Parsed JSON body an /ez_files route answers with. Each route fills in only
 * the fields it owns, so the rest stay optional.
 * @typedef {Object} EzFilesPayload
 * @property {boolean=} ok True when the route accepted the call.
 * @property {string=} error Refuse code the route sent with a false ok.
 * @property {string=} message One line the operator reads on a refuse.
 * @property {string=} root Root id the route resolved.
 * @property {string=} rootPath Absolute directory the root resolved to.
 * @property {string=} path Directory the tree call listed; "" at the root.
 * @property {string=} q Needle the search call ran on.
 * @property {EzFilesEntry[]=} entries Files and directories the tree call listed.
 * @property {EzFilesEntry[]=} matches Files the search call matched.
 * @property {boolean=} truncated True when the route hit its cap.
 * @property {string=} rel Path a rename or move produced.
 * @property {string[]=} deleted Rels the delete route removed.
 * @property {EzFilesDeleteError[]=} errors Per-file the delete route refused.
 */

/**
 * Request init a mutation route is called with.
 * @typedef {Object} EzFilesRequestInit
 * @property {string=} method HTTP verb.
 * @property {{[header: string]: string}=} headers Request headers.
 * @property {string=} body Serialised JSON body.
 */

/**
 * Body the rename route takes.
 * @typedef {Object} EzFilesRenameBody
 * @property {string} root Root id the file lives under.
 * @property {string} rel Path of the file to rename.
 * @property {string} name New filename.
 */

/**
 * Body the move route takes.
 * @typedef {Object} EzFilesMoveBody
 * @property {string} root Root id the file lives under.
 * @property {string} rel Path of the file to move.
 * @property {string} toRoot Root id the file moves into.
 * @property {string} toDir Relative directory inside toRoot; "" is the root.
 */

/**
 * Body the delete route takes.
 * @typedef {Object} EzFilesDeleteBody
 * @property {string} root Root id the files live under.
 * @property {string[]} rels Paths to delete permanently.
 */

/**
 * The tab descriptor registerSidebarTab takes. The frontend accepts exactly
 * these keys for a tab this file renders.
 * @typedef {Object} EzFilesTabDescriptor
 * @property {string} id Stable tab id.
 * @property {string} icon PrimeIcons class the sidebar shows.
 * @property {string} title Label the sidebar shows.
 * @property {string} tooltip Hover text.
 * @property {string} type "custom" for a pane this file renders.
 * @property {((el: HTMLElement) => void)} render Draw the pane into el.
 */

/**
 * The frontend slice this pane registers with. It stays optional: the
 * extension manager can be absent, or missing the sidebar API.
 * @typedef {Object} EzFilesFrontendHost
 * @property {((tab: EzFilesTabDescriptor) => void)=} registerSidebarTab Add a tab.
 */

/**
 * The graph slice the App Mode mount listens on and unlists from. removeEventListener
 * is optional because a graph that never offers one cannot be unlisted from, and
 * appDestroyed is what keeps a late event inert instead.
 * @typedef {Object} EzFilesGraphHandle
 * @property {((type: string, handler: (event: {type?: string}) => void) => void)=} addEventListener
 *   Listen for one event.
 * @property {((type: string, handler: (event: {type?: string}) => void) => void)=} removeEventListener
 *   Stop listening for one event.
 */

/**
 * Tone the refusal line takes. The sheet tints exactly these three, so the
 * panel picks the one that matches what happened and nothing else.
 * @typedef {"ok"|"warn"|"bad"} EzFilesToastTone
 */

/**
 * What a panel mount asks of the element it draws into.
 * @typedef {Object} EzFilesMountOptions
 * @property {(() => void)=} onClose The close affordance the head draws when
 *   the caller has somewhere to close to. The sidebar tab passes none, so its
 *   head carries no close button.
 */

const TAB_ID = "ez-files";
const TITLE = "Files";
const TOOLTIP = "Browse the output and input folders";
const TAB_ICON = "pi pi-folder";
const TAB_TYPE = "custom";

const ID_SEARCH = "ez-files-search";
const ID_RESULTS = "ez-files-results";
const ID_ACTIONS = "ez-files-actions";
const ID_RENAME = "ez-files-rename";
const ID_MOVE = "ez-files-move";
const ID_DELETE = "ez-files-delete";
const ID_CONFIRM = "ez-files-confirm";

const ROW_ATTR = "data-ez-files-row";
const SELECTED_ATTR = "data-ez-files-selected";
const EXPANDED_ATTR = "data-ez-files-expanded";
// A directory row carries this so the sheet can reach it by attribute, and the
// indent comes from the --ez-files-depth custom property the row writes, which
// is the one number the sheet reads per row.
const DIR_ATTR = "data-ez-files-dir";
const REL_ATTR = "data-rel";
const ROOT_ATTR = "data-root";
// The note a capped listing carries names itself by attribute, so the mark is
// readable from the DOM and not only from the class the sheet styles.
const CAPPED_ATTR = "data-ez-files-capped";

const ROOT_OUTPUT = "output";
const ROOT_INPUT = "input";
const ROOTS = [ROOT_OUTPUT, ROOT_INPUT];
// The frontend hangs registerSidebarTab off extensionManager inside the Vue
// root component's setup, not in the ComfyApp constructor, so setup() can run
// first. The retry is bounded and short: a tab that never appears is worse than
// a tab that appears a beat late.
const REGISTER_ATTEMPTS = 3;
const REGISTER_GAP_MS = 100;
// Search debounces at 200 ms: one request per pause in typing, not per keystroke.
const SEARCH_MS = 200;

// App Mode replaces the canvas with a widget form and takes the sidebar rail
// with it, so the launcher and the pane are page-level elements of their own.
const APP_HOST_SELECTOR = "[data-testid=linear-widgets]";
const APP_LAUNCH_ID = "ez-files-app-launch";
const APP_LAUNCH_CLASS = "ez-files-app-launch";
const APP_PANE_ID = "ez-files-app-pane";
const APP_PANE_CLASS = "ez-files-app-pane";
// With no host to anchor into, the same pane docks to the viewport. The class
// carries the whole fixed column - the anchor and the width included - so the
// JS writes no inline geometry and a refresh cannot rewrite what the sheet
// already owns.
const APP_FALLBACK_CLASS = "ez-files-fallback";

/**
 * One-line text for a caught value, matching how this pane reports elsewhere.
 * @param {{message?: string}=} err The caught value; its message wins.
 * @returns {string} Its message, or the value itself.
 */
function errLine(err) {
  return String(err && err.message ? err.message : err);
}

/**
 * Bytes as a short human number.
 * @param {number=} bytes Byte count; a missing count reads as zero.
 * @returns {string} The formatted size.
 */
function formatSize(bytes) {
  const value = Number(bytes) || 0;
  if (value < 1024) {
    return value + " B";
  }
  const units = ["KB", "MB", "GB", "TB"];
  let scaled = value;
  let at = -1;
  while (scaled >= 1024 && at < units.length - 1) {
    scaled = scaled / 1024;
    at += 1;
  }
  return scaled.toFixed(1) + " " + units[at];
}

/**
 * One line of detail a row shows beside its name.
 * @param {EzFilesEntry} entry The row's record.
 * @returns {string} The kind, plus the size for anything that is not a directory.
 */
function metaText(entry) {
  const kind = String(entry.kind || "other");
  if (entry.isDir) {
    return kind + " folder";
  }
  return kind + " - " + formatSize(entry.size);
}

/**
 * The last segment of a "/"-separated relative path.
 * @param {string} rel Path under a root.
 * @returns {string} Its last segment, or the whole path when there is none.
 */
function baseName(rel) {
  const text = String(rel || "");
  const at = text.lastIndexOf("/");
  return at < 0 ? text : text.slice(at + 1);
}

/**
 * The one-character mark a row's glyph slot carries. The sheet gives that slot
 * a fixed column, so a file's empty mark still holds the alignment, and the
 * directory's is the only one that changes: it opens and closes.
 * @param {EzFilesEntry} entry The row's record.
 * @param {boolean} isOpen True once the row is a directory already expanded.
 * @returns {string} "-", "+", or "".
 */
function glyphFor(entry, isOpen) {
  if (!entry.isDir) {
    return "";
  }
  return isOpen ? "-" : "+";
}

/**
 * The tree route URL for one directory of one root.
 * @param {string} rootId Root id the server resolves.
 * @param {string} rel Directory relative to the root; "" is the root itself.
 * @returns {string} The request URL.
 */
function treeUrl(rootId, rel) {
  return (
    "/ez_files/tree?root=" +
    encodeURIComponent(rootId) +
    "&path=" +
    encodeURIComponent(rel || "")
  );
}

/**
 * The search route URL for one root.
 * @param {string} rootId Root id the server resolves.
 * @param {string} needle Text to match against every filename under the root.
 * @returns {string} The request URL.
 */
function searchUrl(rootId, needle) {
  return (
    "/ez_files/search?root=" +
    encodeURIComponent(rootId) +
    "&q=" +
    encodeURIComponent(needle)
  );
}

/**
 * Call one route and read the payload it answers with.
 *
 * A refuse, a body that is not JSON, and a network failure all come back as a
 * payload with ok false, so every caller reads ok and none of them has to
 * catch: the routes answer 400 for a refuse, and the panel has nothing to
 * recover from one.
 * @param {string} path Route path, query string included.
 * @param {EzFilesRequestInit=} init Request init; a GET with no body when absent.
 * @returns {Promise<EzFilesPayload>} The parsed payload, or a local refusal.
 */
async function callRoute(path, init) {
  try {
    const response = await fetch(path, init);
    const payload = await response.json();
    if (payload && typeof payload === "object") {
      return /** @type {EzFilesPayload} */ (payload);
    }
  } catch (err) {
    return { ok: false, message: "ez_files: " + errLine(err) };
  }
  return { ok: false, message: "ez_files: the route answered with no payload" };
}

/**
 * POST one JSON body to a mutation route.
 * @param {string} path Route path.
 * @param {EzFilesRenameBody|EzFilesMoveBody|EzFilesDeleteBody} body The body.
 * @returns {Promise<EzFilesPayload>} The parsed payload, or a local refusal.
 */
function postRoute(path, body) {
  return callRoute(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

/**
 * Read the frontend handle without letting a throwing getter escape setup().
 * @returns {EzFilesFrontendHost|null} The manager, or null when it is absent.
 */
function managerOrNull() {
  try {
    return /** @type {EzFilesFrontendHost|null} */ (app && app.extensionManager) || null;
  } catch (_err) {
    return null;
  }
}

/**
 * Wait between registration attempts.
 * @param {number} ms Milliseconds to wait.
 * @returns {Promise<void>} Resolves when the timer fires.
 */
function waitMs(ms) {
  return new Promise((resolve) => {
    setTimeout(() => resolve(), ms);
  });
}

/**
 * Ask the frontend for the Files sidebar tab once.
 * @returns {boolean} True when the tab was registered.
 */
function tryRegisterTab() {
  const mgr = managerOrNull();
  if (!mgr || typeof mgr.registerSidebarTab !== "function") {
    return false;
  }
  try {
    mgr.registerSidebarTab({
      id: TAB_ID,
      icon: TAB_ICON,
      title: TITLE,
      tooltip: TOOLTIP,
      type: TAB_TYPE,
      render: renderTab,
    });
    return true;
  } catch (err) {
    console.warn("ez_files: registerSidebarTab threw: " + errLine(err));
    return false;
  }
}

/**
 * Ask the frontend for the Files sidebar tab, retrying briefly.
 * A missing handle can mean "the Vue root has not mounted yet" as easily as
 * "this frontend has none", so the retry is bounded and short.
 * @returns {Promise<boolean>} True once the tab is registered.
 */
async function registerTab() {
  for (let attempt = 1; attempt <= REGISTER_ATTEMPTS; attempt += 1) {
    if (tryRegisterTab()) {
      return true;
    }
    if (attempt < REGISTER_ATTEMPTS) {
      await waitMs(REGISTER_GAP_MS);
    }
  }
  console.warn(
    "ez_files: no sidebar tab - extensionManager.registerSidebarTab is unavailable",
  );
  return false;
}

/**
 * Render the tab, warning instead of leaving the operator a blank pane.
 * @param {HTMLElement} el Host element the frontend hands the tab.
 * @returns {void}
 */
function renderTab(el) {
  try {
    mount(el);
  } catch (err) {
    console.warn("ez_files: panel render threw: " + errLine(err));
  }
}

/**
 * Index of one child among its parent's children.
 * @param {HTMLElement} parent Parent element.
 * @param {Element} node Child to find.
 * @returns {number} Its index, or -1 when it is not a child.
 */
function childIndex(parent, node) {
  const kids = parent.children;
  for (let at = 0; at < kids.length; at += 1) {
    if (kids[at] === node) {
      return at;
    }
  }
  return -1;
}

/**
 * Take a node this file put in the page back out of it.
 * @param {Element} node Node to remove.
 * @returns {void}
 */
function detachFromPage(node) {
  const parent = node.parentNode;
  if (parent && typeof parent.removeChild === "function") {
    parent.removeChild(node);
  }
}

/**
 * Build one button of the panel. Every button carries the sheet's button class,
 * and the destructive one adds the danger tint on top of it. An empty id is how
 * a button the sheet does not key on says so.
 * @param {string} id Element id, or "" for one no selector names.
 * @param {string} label Text the button shows.
 * @param {string} extra Space-separated class beyond the button class.
 * @param {(() => void)} onClick What a click runs.
 * @returns {HTMLButtonElement} The button.
 */
function makeActionButton(id, label, extra, onClick) {
  const button = /** @type {HTMLButtonElement} */ (document.createElement("button"));
  button.type = "button";
  if (id) {
    button.id = id;
  }
  button.className = extra ? "ez-files-btn " + extra : "ez-files-btn";
  button.textContent = label;
  button.addEventListener("click", () => {
    onClick();
  });
  return button;
}

/**
 * Build the file browser inside one host element.
 *
 * The whole panel lives in this closure: the current root and directory, the
 * listed entries, the selection, and the set of directories already expanded.
 * Nothing is stored on window and nothing is read back on a re-render, so two
 * mounted panes (the tab and the App Mode pane) never share a selection.
 * @param {HTMLElement} el Host element to draw into.
 * @param {EzFilesMountOptions=} options What the caller wants the head to offer.
 * @returns {void}
 */
function mount(el, options) {
  /** @type {EzFilesMountOptions} */
  const opts = options || {};
  el.replaceChildren();
  el.classList.add("ez-files");
  el.setAttribute("aria-label", TITLE);

  /** @type {string} */
  let root = ROOT_OUTPUT;
  /** @type {string} */
  let path = "";
  /** @type {EzFilesEntry[]} */
  let entries = [];
  /** @type {Set<string>} */
  const selected = new Set();
  /** @type {Set<string>} */
  const expanded = new Set();
  /** @type {string} */
  let query = "";
  /** @type {number} */
  let searchTimer = 0;
  /** @type {string} */
  let editorMode = "";
  /** @type {boolean} */
  let busy = false;
  // The confirm sheet is the one modal step the panel has, and the rows behind
  // it stay in the document, so the flag is what keeps a click from widening
  // the set the sheet already named.
  /** @type {boolean} */
  let confirming = false;
  // Last absolute directory a route resolved the current root to. The search
  // route carries no rootPath, so the line outlives the payload that set it.
  /** @type {string} */
  let rootPathSeen = "";
  // True while the listing in entries is the one a route cut at its cap. It
  // always describes entries, so a refusal that keeps the rows keeps the mark.
  /** @type {boolean} */
  let truncated = false;

  const head = document.createElement("div");
  head.className = "ez-files-head";

  const title = document.createElement("span");
  title.className = "ez-files-title";
  title.textContent = TITLE;
  head.appendChild(title);

  /** @type {HTMLElement[]} */
  const rootButtons = [];
  for (const id of ROOTS) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "ez-files-btn";
    button.textContent = id === ROOT_OUTPUT ? "Output" : "Input";
    button.setAttribute(ROOT_ATTR, id);
    // aria-current carries the active root, so no class outside the sheet's set
    // has to describe the state.
    button.setAttribute("aria-current", id === root ? "true" : "false");
    button.addEventListener("click", () => {
      setRoot(id);
    });
    head.appendChild(button);
    rootButtons.push(button);
  }

  if (opts.onClose) {
    const close = document.createElement("button");
    close.type = "button";
    close.className = "ez-files-close";
    close.textContent = "x";
    close.setAttribute("aria-label", "Close");
    close.addEventListener("click", () => {
      opts.onClose();
    });
    head.appendChild(close);
  }

  const rootPath = document.createElement("span");
  rootPath.className = "ez-files-root-path";
  head.appendChild(rootPath);
  el.appendChild(head);

  const searchbar = document.createElement("div");
  searchbar.className = "ez-files-searchbar";
  const search = document.createElement("input");
  search.id = ID_SEARCH;
  search.className = "ez-files-search";
  search.type = "search";
  search.placeholder = "Search this root";
  search.addEventListener("input", () => {
    queueSearch(search.value);
  });
  searchbar.appendChild(search);
  el.appendChild(searchbar);

  const results = document.createElement("div");
  results.id = ID_RESULTS;
  results.className = "ez-files-results";
  el.appendChild(results);

  const loading = document.createElement("div");
  loading.className = "ez-files-loading";
  loading.setAttribute("hidden", "");
  loading.setAttribute("aria-label", "Loading");
  const loadingBar = document.createElement("div");
  loadingBar.className = "ez-files-loading-bar";
  loading.appendChild(loadingBar);

  const actions = document.createElement("div");
  actions.id = ID_ACTIONS;
  actions.className = "ez-files-actions";

  const renameBtn = makeActionButton(ID_RENAME, "Rename", "", () => {
    openEditor("rename");
  });
  const moveBtn = makeActionButton(ID_MOVE, "Move", "", () => {
    openEditor("move");
  });
  const deleteBtn = makeActionButton(ID_DELETE, "Delete", "ez-files-btn-danger", () => {
    showConfirm();
  });
  actions.appendChild(renameBtn);
  actions.appendChild(moveBtn);
  actions.appendChild(deleteBtn);

  const confirm = document.createElement("div");
  confirm.id = ID_CONFIRM;
  confirm.className = "ez-files-confirm";
  confirm.setAttribute("role", "alert");
  confirm.setAttribute("hidden", "");

  const confirmTitle = document.createElement("span");
  confirmTitle.className = "ez-files-confirm-title";
  confirm.appendChild(confirmTitle);

  const confirmNote = document.createElement("span");
  confirmNote.className = "ez-files-confirm-note";
  confirmNote.textContent =
    "This unlinks the files from disk for good. There is no trash and no way to undo it.";
  confirm.appendChild(confirmNote);

  const confirmActions = document.createElement("div");
  confirmActions.className = "ez-files-confirm-actions";
  const confirmYes = makeActionButton("", "Delete permanently", "ez-files-btn-danger", () => {
    runDelete();
  });
  const confirmNo = makeActionButton("", "Cancel", "", () => {
    hideConfirm();
  });
  confirmActions.appendChild(confirmYes);
  confirmActions.appendChild(confirmNo);
  confirm.appendChild(confirmActions);
  actions.appendChild(confirm);

  // Rename and move share one inline field row: both take a single string, and
  // the sheet styles the field class for a field of any kind.
  const editor = document.createElement("div");
  editor.className = "ez-files-searchbar";
  editor.setAttribute("data-ez-files-editor", "");
  editor.setAttribute("hidden", "");

  const editorLabel = document.createElement("span");
  editorLabel.className = "ez-files-meta";
  editor.appendChild(editorLabel);

  const editorInput = document.createElement("input");
  editorInput.className = "ez-files-search";
  editorInput.type = "text";
  editorInput.setAttribute("data-ez-files-editor-field", "");
  editor.appendChild(editorInput);

  const editorApply = makeActionButton("", "Apply", "", () => {
    runEditor();
  });
  const editorCancel = makeActionButton("", "Cancel", "", () => {
    hideEditor();
  });
  editor.appendChild(editorApply);
  editor.appendChild(editorCancel);
  actions.appendChild(editor);
  el.appendChild(actions);

  const toast = document.createElement("div");
  toast.className = "ez-files-toast";
  toast.setAttribute("role", "status");
  toast.setAttribute("hidden", "");
  el.appendChild(toast);

  /**
   * Show one line to the operator, tinted to match what happened. The line
   * lives in the toast itself so the sheet's :empty rule hides it once cleared.
   * @param {string} message The line to show.
   * @param {EzFilesToastTone=} tone Which of the three tints to take.
   * @returns {void}
   */
  function showToast(message, tone) {
    toast.classList.remove("is-ok", "is-warn", "is-bad");
    if (tone) {
      toast.classList.add("is-" + tone);
    }
    toast.textContent = String(message || "");
    if (toast.textContent) {
      toast.removeAttribute("hidden");
    } else {
      toast.setAttribute("hidden", "");
    }
  }

  /**
   * The rels currently selected, in selection order.
   * @returns {string[]} The selected rels.
   */
  function selectedRels() {
    return Array.from(selected);
  }

  /**
   * Enable or disable the action buttons for the current selection. Rename and
   * Move act on one row; Delete acts on any number, including none.
   * @returns {void}
   */
  function paintActions() {
    const count = selected.size;
    renameBtn.disabled = count !== 1;
    moveBtn.disabled = count !== 1;
    deleteBtn.disabled = count === 0;
  }

  /**
   * Build one row element for one record.
   * @param {EzFilesEntry} entry The record.
   * @param {number} depth Tree depth; 0 is the listing itself.
   * @returns {HTMLElement} The row.
   */
  function rowFor(entry, depth) {
    const rel = String(entry.rel || "");
    const isDir = Boolean(entry.isDir);
    const row = document.createElement("div");
    row.className = isDir ? "ez-files-row ez-files-row-dir" : "ez-files-row";
    row.setAttribute(ROW_ATTR, "");
    row.setAttribute(REL_ATTR, rel);
    row.setAttribute(ROOT_ATTR, root);
    row.setAttribute(SELECTED_ATTR, selected.has(rel) ? "true" : "false");
    if (isDir) {
      row.setAttribute(DIR_ATTR, "");
    }
    row.tabIndex = 0;
    // The indent is one number the sheet multiplies out, so a nested row needs
    // no geometry from here and the container query tightens it on its own.
    row.style.setProperty("--ez-files-depth", String(depth));

    const glyph = document.createElement("span");
    glyph.className = "ez-files-glyph";
    glyph.textContent = glyphFor(entry, expanded.has(rel));
    const name = document.createElement("span");
    name.className = "ez-files-name";
    name.textContent = String(entry.name || baseName(rel));
    const meta = document.createElement("span");
    meta.className = "ez-files-meta";
    meta.textContent = metaText(entry);
    row.appendChild(glyph);
    row.appendChild(name);
    row.appendChild(meta);

    row.addEventListener("click", () => {
      onRowClick(row, entry, depth);
    });
    row.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        onRowClick(row, entry, depth);
      }
    });
    return row;
  }

  /**
   * The line a capped listing carries under its rows. The route stops at its own
   * cap and says so in the payload, so the panel can tell a folder that ends
   * from one that was cut off instead of leaving the operator to guess.
   * @returns {HTMLElement} The note.
   */
  function cappedNote() {
    const note = document.createElement("div");
    note.className = "ez-files-empty";
    note.setAttribute(CAPPED_ATTR, "");
    note.textContent =
      "The route capped this listing at " +
      entries.length +
      " rows; the folder may hold more.";
    return note;
  }

  /**
   * Replace the result list with the current entries.
   * @returns {void}
   */
  function paintRows() {
    results.replaceChildren();
    if (!entries.length) {
      const empty = document.createElement("div");
      empty.className = "ez-files-empty";
      empty.textContent = query ? "No match for " + query : "Nothing here yet.";
      results.appendChild(empty);
      paintActions();
      return;
    }
    for (const entry of entries) {
      results.appendChild(rowFor(entry, 0));
    }
    if (truncated) {
      results.appendChild(cappedNote());
    }
    paintActions();
  }

  /**
   * Swap the result list for the loading placeholder while a request runs, so
   * a slow root reads as working rather than as empty. The caller repaints the
   * list once the payload lands.
   * @param {boolean} on True while the request is in flight.
   * @returns {void}
   */
  function setBusy(on) {
    busy = on;
    if (!on) {
      return;
    }
    results.replaceChildren();
    results.appendChild(loading);
  }

  /**
   * Refresh the mark a directory row shows once its open state changes.
   * @param {HTMLElement} row The directory row.
   * @param {EzFilesEntry} entry The directory record.
   * @param {boolean} isOpen True once the row is expanded.
   * @returns {void}
   */
  function paintGlyph(row, entry, isOpen) {
    const slot = row.querySelector(".ez-files-glyph");
    if (slot) {
      slot.textContent = glyphFor(entry, isOpen);
    }
  }

  /**
   * Toggle one row's selection and keep its attribute in step with the set.
   * @param {HTMLElement} row The row the operator clicked.
   * @param {string} rel Path the row stands for.
   * @returns {void}
   */
  function toggleSelect(row, rel) {
    if (selected.has(rel)) {
      selected.delete(rel);
      row.setAttribute(SELECTED_ATTR, "false");
    } else {
      selected.add(rel);
      row.setAttribute(SELECTED_ATTR, "true");
    }
    paintActions();
  }

  /**
   * Handle one row click: select it, and expand it when it is a directory.
   *
   * The rows stay in the document while the confirm sheet is open, so a click
   * landing behind it is refused outright: the count the sheet named has to be
   * the count the destructive button takes, and a selection that grew behind the
   * sheet is a set the operator never agreed to.
   * @param {HTMLElement} row The row element.
   * @param {EzFilesEntry} entry The record it stands for.
   * @param {number} depth The row's tree depth, which its children step from.
   * @returns {void}
   */
  function onRowClick(row, entry, depth) {
    if (confirming) {
      return;
    }
    toggleSelect(row, String(entry.rel || ""));
    if (entry.isDir) {
      expandDir(row, entry, depth);
    }
  }

  /**
   * Fetch one directory's children and put them under its row.
   *
   * This is the only place a directory is walked, and it runs on the click that
   * asks for it: the panel never lists a folder the operator has not opened.
   * @param {HTMLElement} row The directory row the operator clicked.
   * @param {EzFilesEntry} entry The directory record.
   * @param {number} depth The row's tree depth; its children land one below it.
   * @returns {Promise<void>} Resolves once the children are in the list.
   */
  async function expandDir(row, entry, depth) {
    const rel = String(entry.rel || "");
    if (!rel || expanded.has(rel)) {
      return;
    }
    expanded.add(rel);
    row.setAttribute(EXPANDED_ATTR, "true");
    paintGlyph(row, entry, true);
    const payload = await callRoute(treeUrl(root, rel));
    if (!payload.ok) {
      expanded.delete(rel);
      row.removeAttribute(EXPANDED_ATTR);
      paintGlyph(row, entry, false);
      showToast(payload.message || "the route refused the listing", "bad");
      return;
    }
    const children = Array.isArray(payload.entries) ? payload.entries : [];
    const at = childIndex(results, row) + 1;
    for (let offset = 0; offset < children.length; offset += 1) {
      const kid = rowFor(children[offset], depth + 1);
      results.insertBefore(kid, results.children[at + offset] || null);
    }
  }

  /**
   * List one directory of the current root.
   * @returns {Promise<void>} Resolves once the rows are painted.
   */
  async function reload() {
    expanded.clear();
    selected.clear();
    // The sheet names rows of the listing it opened on, and that listing is
    // being replaced, so the sheet closes with it rather than outliving it.
    hideConfirm();
    setBusy(true);
    const payload = await callRoute(treeUrl(root, path));
    setBusy(false);
    if (!payload.ok) {
      entries = [];
      truncated = false;
      paintRows();
      showToast(payload.message || "the route refused the listing", "bad");
      return;
    }
    entries = Array.isArray(payload.entries) ? payload.entries : [];
    truncated = Boolean(payload.truncated);
    showRootPath(payload);
    paintRows();
  }

  /**
   * Run one search and replace the result list with what it matched.
   *
   * The list is replaced rather than filtered, because a search spans the whole
   * root while the list shows one directory.
   * @param {string} needle Text to match against every filename under the root.
   * @returns {Promise<void>} Resolves once the rows are painted.
   */
  async function runSearch(needle) {
    query = needle;
    if (!needle) {
      await reload();
      return;
    }
    expanded.clear();
    selected.clear();
    hideConfirm();
    setBusy(true);
    const payload = await callRoute(searchUrl(root, needle));
    setBusy(false);
    if (!payload.ok) {
      // setBusy(true) swapped the list for the placeholder and only paintRows
      // takes it back out, so a refusal that returns without repainting leaves a
      // spinner on screen for good. The rows it repaints are the listing the
      // search replaced, which is the definite state the operator left from.
      paintRows();
      showToast(payload.message || "the route refused the search", "bad");
      return;
    }
    entries = Array.isArray(payload.matches) ? payload.matches : [];
    truncated = Boolean(payload.truncated);
    showRootPath(payload);
    paintRows();
  }

  /**
   * Name the absolute directory the route resolved the current root to.
   *
   * The tree route answers with rootPath and the search route does not, so the
   * last one a route told us is kept and an empty field leaves the line standing
   * rather than blanking the operator's "where am I".
   * @param {EzFilesPayload} payload The route's answer.
   * @returns {void}
   */
  function showRootPath(payload) {
    const seen = payload && payload.rootPath ? String(payload.rootPath) : "";
    if (seen) {
      rootPathSeen = seen;
    }
    rootPath.textContent = rootPathSeen;
  }

  /**
   * Queue a search behind the debounce, replacing whatever was pending.
   * @param {string} value Text in the search box.
   * @returns {void}
   */
  function queueSearch(value) {
    clearTimeout(searchTimer);
    const needle = String(value || "");
    searchTimer = setTimeout(() => {
      runSearch(needle);
    }, SEARCH_MS);
  }

  /**
   * Switch to another root and list it from the top.
   * @param {string} next Root id to browse.
   * @returns {void}
   */
  function setRoot(next) {
    root = next;
    path = "";
    query = "";
    // The new root has no resolved directory until its listing lands, and the
    // line must not go on naming the one the previous root resolved to.
    rootPathSeen = "";
    rootPath.textContent = "";
    search.value = "";
    for (const button of rootButtons) {
      button.setAttribute(
        "aria-current",
        button.getAttribute(ROOT_ATTR) === root ? "true" : "false",
      );
    }
    reload();
  }

  /**
   * Show the delete confirm step, naming how many rows it will take. Nothing is
   * posted here: the POST waits for the operator to press the destructive button.
   * @returns {void}
   */
  function showConfirm() {
    const count = selected.size;
    if (!count) {
      showToast("Select a row first.", "warn");
      return;
    }
    confirmTitle.textContent =
      "Permanently delete " + count + (count === 1 ? " row" : " rows") + "?";
    confirming = true;
    confirm.removeAttribute("hidden");
  }

  /**
   * Hide the delete confirm step without deleting anything, and hand the rows
   * back: once the sheet is closed a click may widen the selection again.
   * @returns {void}
   */
  function hideConfirm() {
    confirming = false;
    confirm.setAttribute("hidden", "");
  }

  /**
   * POST the selected rels for permanent deletion.
   * @returns {Promise<void>} Resolves once the list is repainted.
   */
  async function runDelete() {
    const rels = selectedRels();
    if (!rels.length) {
      hideConfirm();
      return;
    }
    const payload = await postRoute("/ez_files/delete", { root: root, rels: rels });
    if (!payload.ok) {
      showToast(payload.message || "the route refused the delete", "bad");
      return;
    }
    hideConfirm();
    const refused = Array.isArray(payload.errors) ? payload.errors.length : 0;
    if (refused) {
      showToast(refused + " of " + rels.length + " rows were refused.", "warn");
    }
    await reload();
  }

  /**
   * Open the inline editor for one selected row.
   * @param {string} mode "rename" or "move"; anything else is ignored.
   * @returns {void}
   */
  function openEditor(mode) {
    const rels = selectedRels();
    if (rels.length !== 1 || (mode !== "rename" && mode !== "move")) {
      return;
    }
    editorMode = mode;
    const rel = rels[0];
    editorLabel.textContent = mode === "move" ? "Move to directory" : "New name";
    editorInput.value = mode === "move" ? "" : baseName(rel);
    editor.removeAttribute("hidden");
  }

  /**
   * Close the inline editor without changing anything.
   * @returns {void}
   */
  function hideEditor() {
    editorMode = "";
    editor.setAttribute("hidden", "");
  }

  /**
   * POST the inline editor's value as a rename or a move.
   * @returns {Promise<void>} Resolves once the list is repainted.
   */
  async function runEditor() {
    const rels = selectedRels();
    if (!rels.length || !editorMode) {
      return;
    }
    const rel = rels[0];
    const value = editorInput.value;
    // A move stays inside the root the operator is browsing: the field names the
    // destination directory, and the root is the one the row came from.
    const payload =
      editorMode === "move"
        ? await postRoute("/ez_files/move", { root: root, rel: rel, toRoot: root, toDir: value })
        : await postRoute("/ez_files/rename", { root: root, rel: rel, name: value });
    if (!payload.ok) {
      showToast(payload.message || "the route refused the change", "bad");
      return;
    }
    hideEditor();
    await reload();
  }

  paintActions();
  reload();
}

// The App Mode watchers. The flag says the mount has been torn down: the graph
// offers no way to unregister a listener this file did not store, so
// appDestroyed is what makes a late "configured" event inert, and it is cleared
// only by a fresh setup().
let appDestroyed = false;
let appWatchersOn = false;
/** @type {((event: {type?: string}) => void)|null} */
let appGraphListener = null;
/** @type {MutationObserver|null} */
let appObserver = null;

/**
 * The graph handle, or null when the app has none or reading it throws.
 * @returns {EzFilesGraphHandle|null} The graph.
 */
function graphOrNull() {
  try {
    return /** @type {EzFilesGraphHandle|null} */ (app && app.graph) || null;
  } catch (_err) {
    return null;
  }
}

/**
 * The App Mode widget host, when this DOM can answer a query at all.
 * Graph mode has no such host, and a host with no query installed answers the
 * same way, so "cannot ask" reads as "no host".
 * @returns {HTMLElement|null} The host element, or null.
 */
function appHostOrNull() {
  try {
    return /** @type {HTMLElement|null} */ (document.querySelector(APP_HOST_SELECTOR));
  } catch (_err) {
    return null;
  }
}

/**
 * Reuse or create the launcher the App Mode rail used to carry.
 * Guarded by its id, so a second pass reuses the one already in the page
 * instead of adding a second way in.
 * @returns {HTMLElement} The launcher element.
 */
function ensureAppLauncher() {
  const found = document.getElementById(APP_LAUNCH_ID);
  if (found) {
    return found;
  }
  const el = document.createElement("div");
  el.id = APP_LAUNCH_ID;
  el.className = APP_LAUNCH_CLASS;
  el.setAttribute("role", "toolbar");
  el.setAttribute("aria-label", TITLE);
  const button = document.createElement("button");
  button.type = "button";
  button.className = APP_LAUNCH_CLASS + "-btn";
  button.textContent = TITLE;
  button.setAttribute("aria-expanded", "false");
  button.addEventListener("click", () => {
    toggleAppPane();
  });
  el.appendChild(button);
  const host = document.body || document.documentElement;
  if (host) {
    host.appendChild(el);
  }
  return el;
}

/**
 * Reuse or create the closed pane the launcher opens.
 * The sheet styles the pane visible at rest and honours [hidden], so the
 * attribute is the whole of its open state and no inline geometry is written.
 * @returns {HTMLElement} The pane element.
 */
function ensureAppPane() {
  const found = document.getElementById(APP_PANE_ID);
  if (found) {
    return found;
  }
  const el = document.createElement("div");
  el.id = APP_PANE_ID;
  el.className = APP_PANE_CLASS;
  el.setAttribute("role", "complementary");
  el.setAttribute("aria-label", TITLE);
  el.setAttribute("hidden", "");
  return el;
}

/**
 * Put the pane where it belongs.
 *
 * Inside the widgets host the pane is part of the form and anchors nothing of
 * its own. With no host to anchor into, the same pane takes the fallback class,
 * whose rule carries the fixed column the rail would have provided.
 * @param {HTMLElement} el The pane element.
 * @returns {void}
 */
function mountAppPane(el) {
  const host = appHostOrNull();
  if (!host) {
    el.classList.add(APP_FALLBACK_CLASS);
    const body = document.body || document.documentElement;
    if (body && el.parentElement !== body) {
      body.appendChild(el);
    }
    return;
  }
  el.classList.remove(APP_FALLBACK_CLASS);
  if (el.parentElement !== host) {
    host.appendChild(el);
  }
}

/**
 * Show or hide the pane, keeping the launcher's expanded state with it.
 * @param {boolean} open Whether the pane should be visible.
 * @returns {void}
 */
function setAppPaneOpen(open) {
  const el = document.getElementById(APP_PANE_ID);
  if (!el) {
    return;
  }
  if (open) {
    el.removeAttribute("hidden");
  } else {
    el.setAttribute("hidden", "");
  }
  const launcher = document.getElementById(APP_LAUNCH_ID);
  const button = launcher ? launcher.querySelector("button") : null;
  if (button) {
    button.setAttribute("aria-expanded", open ? "true" : "false");
  }
}

/**
 * Open the pane, filling it the first time, or close it.
 * The fill is guarded by the pane already having a child, so opening it twice
 * reuses the one browser instead of mounting a second one beside it.
 * @returns {void}
 */
function toggleAppPane() {
  const el = ensureAppPane();
  if (!el.hasAttribute("hidden")) {
    setAppPaneOpen(false);
    return;
  }
  // The pane is a token host in its own right, so the browser is drawn straight
  // into it and the head's close button closes the pane it lives in.
  if (!el.children.length) {
    try {
      mount(el, { onClose: () => setAppPaneOpen(false) });
    } catch (err) {
      console.warn(
        "ez_files: app pane render threw: " + errLine(err) + "; the pane stayed closed",
      );
      return;
    }
  }
  setAppPaneOpen(true);
}

/**
 * Put the launcher and the pane where they belong, or take them back down.
 * A panel that cannot be placed must not take setup() down with it, and a torn
 * down mount must not be rebuilt by a refresh that is still in flight.
 * @returns {void}
 */
function refreshAppMount() {
  if (appDestroyed) {
    return;
  }
  try {
    if (!appHostOrNull()) {
      // Graph mode: the sidebar rail still carries the tab, so a launcher beside
      // it would be a second way in. Whatever App Mode left behind comes down.
      dropAppMount();
      return;
    }
    ensureAppLauncher();
    mountAppPane(ensureAppPane());
  } catch (err) {
    console.warn("ez_files: app mode mount failed: " + errLine(err));
  }
}

/**
 * Re-evaluate the mount on the graph's "configured" event and on any change to
 * the body, because entering or leaving App Mode does not always raise a graph
 * event. Arming refuses once the mount has been torn down.
 * @returns {void}
 */
function watchAppMode() {
  if (appDestroyed || appWatchersOn) {
    return;
  }
  appWatchersOn = true;
  const reevaluate = () => {
    if (appDestroyed) {
      return;
    }
    refreshAppMount();
  };
  const graph = graphOrNull();
  if (graph && typeof graph.addEventListener === "function") {
    appGraphListener = reevaluate;
    graph.addEventListener("configured", appGraphListener);
  }
  if (typeof MutationObserver === "function" && document.body) {
    appObserver = new MutationObserver(() => {
      reevaluate();
    });
    appObserver.observe(document.body, { childList: true, subtree: true });
  }
}

/**
 * Take the launcher and the pane out of the page. Both are guarded by their
 * ids, so a later App Mode entry rebuilds them from an empty page instead of
 * reusing a detached copy.
 * @returns {void}
 */
function dropAppMount() {
  for (const id of [APP_LAUNCH_ID, APP_PANE_ID]) {
    const el = document.getElementById(id);
    if (el) {
      detachFromPage(el);
    }
  }
}

/**
 * Take the launcher and the pane out of the page, take the stored graph
 * listener down with them, and stop watching. The flag goes first: a
 * "configured" event still in flight must not mount them back, and every event
 * after this stays inert until a fresh setup() clears it.
 * @returns {void}
 */
function destroyAppMount() {
  appDestroyed = true;
  appWatchersOn = false;
  if (appObserver) {
    appObserver.disconnect();
    appObserver = null;
  }
  const graph = graphOrNull();
  if (appGraphListener && graph && typeof graph.removeEventListener === "function") {
    graph.removeEventListener("configured", appGraphListener);
  }
  appGraphListener = null;
  dropAppMount();
}

/**
 * Forget a previous teardown so a fresh setup() can mount again.
 * @returns {void}
 */
function resetAppMount() {
  appDestroyed = false;
}

app.registerExtension({
  name: "ez.files",
  /**
   * Register the Files sidebar tab, then mount the App Mode launcher and pane.
   * The tab goes first: a frontend that has no sidebar API still gets its
   * launcher, and a frontend that has one still gets its tab when the mount
   * below fails.
   * @returns {Promise<void>} Resolves once the tab and the mount are placed.
   */
  async setup() {
    resetAppMount();
    await registerTab();
    refreshAppMount();
    watchAppMode();
  },
  /**
   * Take the App Mode launcher and the pane back out of the page.
   * @returns {void}
   */
  destroy() {
    destroyAppMount();
  },
});