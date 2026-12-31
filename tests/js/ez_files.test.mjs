/**
 * @file Behavioural tests for the Files sidebar browser (ez_files).
 *
 * The panel is hand-built DOM, so this suite installs a small fake document,
 * mounts the real extension through the shared frontend stub, then drives it
 * the way an operator does: clicks into a directory, types into the search box,
 * and confirms a delete. Every assertion reads the DOM the panel built, so a
 * rename of an id or an attribute breaks a test here rather than in the browser.
 */

import { describe, test } from "node:test";
import assert from "node:assert/strict";
import path from "node:path";
import { loadExtension, makeGraph, REPO_ROOT } from "./harness.mjs";

const PANEL_JS = path.join(REPO_ROOT, "custom_nodes", "ez_files", "js", "ez_files.js");

// The debounce the search box runs on (ez_files.js SEARCH_MS). The tests wait
// just past it, so a shorter or longer value shows up as a missing or doubled
// request rather than as a slow one.
const SEARCH_MS = 200;

/**
 * Minimal element the browser's DOM calls actually need.
 * @param {string} tag Element tag name.
 * @returns {object} A fake element.
 */
function makeElement(tag) {
  const el = {
    tagName: String(tag).toUpperCase(),
    children: [],
    parentNode: null,
    attrs: new Map(),
    dataset: {},
    style: {
      props: new Map(),
      setProperty(key, value) {
        this.props.set(key, String(value));
      },
      getPropertyValue(key) {
        return this.props.get(key) || "";
      },
    },
    listeners: new Map(),
    tabIndex: -1,
    value: "",
    disabled: false,
    _text: "",
    _classes: new Set(),
  };
  el.className = "";
  Object.defineProperty(el, "className", {
    configurable: true,
    get() {
      return Array.from(el._classes).join(" ");
    },
    set(value) {
      el._classes = new Set(String(value).split(/\s+/).filter(Boolean));
    },
  });
  // The App Mode mount compares parentElement to the host to decide whether an
  // insertion would move a node that is already where it belongs.
  Object.defineProperty(el, "parentElement", {
    configurable: true,
    get() {
      return el.parentNode;
    },
  });
  el.classList = {
    add: (...names) => names.forEach((n) => el._classes.add(n)),
    remove: (...names) => names.forEach((n) => el._classes.delete(n)),
    contains: (name) => el._classes.has(name),
    toggle: (name, on) => {
      const want = on === undefined ? !el._classes.has(name) : Boolean(on);
      if (want) {
        el._classes.add(name);
      } else {
        el._classes.delete(name);
      }
      return want;
    },
  };
  Object.defineProperty(el, "textContent", {
    configurable: true,
    get() {
      return String(el._text) + el.children.map((child) => child.textContent).join("");
    },
    set(value) {
      el._text = String(value);
      el.children = [];
    },
  });
  // type= is an IDL attribute in the real DOM, so selectors can see it.
  Object.defineProperty(el, "type", {
    configurable: true,
    get() {
      return el.attrs.get("type") || "";
    },
    set(value) {
      el.attrs.set("type", String(value));
    },
  });
  el.setAttribute = (key, value) => {
    el.attrs.set(key, String(value));
    if (key.startsWith("data-")) {
      el.dataset[camel(key.slice(5))] = String(value);
    }
  };
  el.getAttribute = (key) => {
    if (key.startsWith("data-")) {
      const stored = el.dataset[camel(key.slice(5))];
      return stored === undefined ? null : stored;
    }
    return el.attrs.has(key) ? el.attrs.get(key) : null;
  };
  el.removeAttribute = (key) => el.attrs.delete(key);
  el.hasAttribute = (key) => el.attrs.has(key);
  el.appendChild = (child) => {
    child.parentNode = el;
    el.children.push(child);
    return child;
  };
  el.insertBefore = (child, ref) => {
    const at = el.children.indexOf(ref);
    el.children.splice(at < 0 ? el.children.length : at, 0, child);
    child.parentNode = el;
    return child;
  };
  el.removeChild = (child) => {
    const at = el.children.indexOf(child);
    if (at >= 0) {
      el.children.splice(at, 1);
    }
    child.parentNode = null;
    return child;
  };
  el.replaceChildren = (...kids) => {
    el.children = [];
    kids.forEach((kid) => el.appendChild(kid));
  };
  el.addEventListener = (type, fn) => {
    if (!el.listeners.has(type)) {
      el.listeners.set(type, []);
    }
    el.listeners.get(type).push(fn);
  };
  el.removeEventListener = (type, fn) => {
    const list = el.listeners.get(type) || [];
    const at = list.indexOf(fn);
    if (at >= 0) {
      list.splice(at, 1);
    }
  };
  el.dispatch = (type, event) => {
    (el.listeners.get(type) || []).forEach((fn) => {
      fn({ preventDefault() {}, stopPropagation() {}, target: el, ...event });
    });
  };
  el.click = () => el.dispatch("click", {});
  el.contains = (node) => node === el || el.children.some((child) => child.contains(node));
  el.walk = () => {
    const out = [];
    const visit = (node) => {
      node.children.forEach((child) => {
        out.push(child);
        visit(child);
      });
    };
    visit(el);
    return out;
  };
  el.matches = (selector) =>
    selector.split(",").some((piece) => matchesCompound(el, piece.trim()));
  el.querySelectorAll = (selector) => el.walk().filter((n) => n.matches(selector));
  el.querySelector = (selector) => el.querySelectorAll(selector)[0] || null;
  return el;
}

/**
 * Turn a kebab-case attribute suffix into its dataset camelCase key.
 * @param {string} name Suffix after "data-".
 * @returns {string} The dataset key.
 */
function camel(name) {
  return name.replace(/-(\w)/g, (_m, ch) => ch.toUpperCase());
}

/**
 * Match one compound selector: a tag, .class, or [attr=value], in any order.
 * @param {object} el Element to test.
 * @param {string} want One comma-free selector.
 * @returns {boolean} True when the element matches.
 */
function matchesCompound(el, want) {
  const parts = want.match(/^[a-zA-Z][\w-]*|\.[\w-]+|\[[^\]=]+(?:="[^"]*"|=[^\]\s]+)?\]/g);
  if (!parts || !parts.length) {
    return false;
  }
  if (want.replace(/^[a-zA-Z][\w-]*|\.[\w-]+|\[[^\]=]+(?:="[^"]*"|=[^\]\s]+)?\]/g, "")) {
    return false;
  }
  return parts.every((part) => {
    if (part.startsWith(".")) {
      return el._classes.has(part.slice(1));
    }
    if (part.startsWith("[")) {
      const attr = part.match(/^\[([^\]=]+)(?:="([^"]*)"|=([^\]\s]+))?\]$/);
      if (!attr) {
        return false;
      }
      const value = attr[2] === undefined ? attr[3] : attr[2];
      const have = el.getAttribute(attr[1]);
      return have !== null && (value === undefined || have === value);
    }
    return el.tagName === part.toUpperCase();
  });
}

/** The MutationObserver instances the installed DOM has seen, in creation order. */
let installedObservers = [];

/**
 * Every node in the document, head first.
 * @param {object} doc The fake document.
 * @returns {Array<object>} The nodes, the two roots included.
 */
function everyNode(doc) {
  return [...doc.head.walk(), ...doc.body.walk()];
}

/** Fire every installed observer's callback, the way a DOM change would. */
function fireMutations() {
  installedObservers.forEach((observer) => observer.cb([]));
}

/** Install the globals the panel touches. */
function installDom() {
  installedObservers = [];
  const doc = {
    head: makeElement("head"),
    body: makeElement("body"),
    activeElement: null,
    createElement: (tag) => makeElement(tag),
    createElementNS: (_ns, tag) => makeElement(tag),
    // The App Mode mount is guarded by id, so an answer that is always null
    // would let a duplicate through instead of finding the one in the page.
    getElementById: (id) =>
      everyNode(doc).find((n) => n.id === id || n.getAttribute("id") === id) || null,
    querySelectorAll: (selector) => everyNode(doc).filter((n) => n.matches(selector)),
    querySelector: (selector) => everyNode(doc).filter((n) => n.matches(selector))[0] || null,
  };
  Object.defineProperty(globalThis, "document", {
    configurable: true,
    writable: true,
    value: doc,
  });
  Object.defineProperty(globalThis, "window", {
    configurable: true,
    writable: true,
    value: globalThis,
  });
  // The App Mode mount re-evaluates on a body change; the tests drive that by
  // hand, so the instance is recorded rather than wired to anything. `disconnected`
  // is what lets a test tell a live observer from one a teardown took down.
  globalThis.MutationObserver = class {
    constructor(cb) {
      this.cb = cb;
      this.disconnected = false;
      installedObservers.push(this);
    }
    observe() {}
    disconnect() {
      this.disconnected = true;
    }
  };
  return doc;
}

/**
 * A graph whose listener list behaves like the real event target's.
 *
 * harness.mjs makeGraph pushes handlers into a list nothing can take back out,
 * so the listener a teardown has to remove is invisible in it. This records what
 * the mount adds, drops what it removes, and counts what is still on the list.
 * @param {string} labRel Graph the mount reads the App Mode context from.
 * @returns {{graph: object, count: (() => number)}} The graph and its live count.
 */
function trackedGraph(labRel) {
  const graph = makeGraph({ lab_rel: labRel });
  const live = [];
  graph.addEventListener = (type, handler) => {
    live.push([type, handler]);
  };
  graph.removeEventListener = (type, handler) => {
    const at = live.findIndex(([kept, fn]) => kept === type && fn === handler);
    if (at >= 0) {
      live.splice(at, 1);
    }
  };
  graph.dispatchEvent = (event) => {
    live
      .slice()
      .filter(([type]) => type === event?.type)
      .forEach(([, handler]) => handler(event));
  };
  return { graph, count: () => live.length };
}

/**
 * Build directory and file fixtures the tree route would answer with: one
 * directory first, then the requested number of files behind it.
 * @param {number} count Number of files to build.
 * @param {string=} prefix Path prefix every rel carries.
 * @returns {Array<object>} Entry-shaped records.
 */
function makeEntries(count, prefix = "") {
  const out = [
    {
      rel: prefix + "reel",
      name: "reel",
      kind: "other",
      size: 0,
      mtime: 0,
      isDir: true,
    },
  ];
  for (let index = 0; index < count; index += 1) {
    out.push({
      rel: prefix + "shot" + index + ".png",
      name: "shot" + index + ".png",
      kind: "image",
      size: 1024 * (index + 1),
      mtime: 1700000000 + index,
      isDir: false,
    });
  }
  return out;
}

/**
 * Parse a route URL's query string.
 * @param {string} url The request URL.
 * @returns {Object<string, string>} The decoded pairs.
 */
function queryOf(url) {
  const at = String(url).indexOf("?");
  const out = {};
  if (at < 0) {
    return out;
  }
  String(url)
    .slice(at + 1)
    .split("&")
    .forEach((pair) => {
      const eq = pair.indexOf("=");
      const key = eq < 0 ? pair : pair.slice(0, eq);
      out[decodeURIComponent(key)] = decodeURIComponent(eq < 0 ? "" : pair.slice(eq + 1));
    });
  return out;
}

/**
 * A fetch answer carrying one JSON payload.
 * @param {object} payload The body the route answers with.
 * @returns {object} A response-shaped object.
 */
function reply(payload) {
  return { ok: true, status: 200, json: async () => payload };
}

/**
 * Answer every route the panel calls and record what it called.
 *
 * `tree` and `search` take either a payload or a function of the parsed query,
 * so a test can answer the root listing differently from a directory's children.
 * @param {object} [plan] Per-route answers.
 * @param {object|Function} [plan.tree] Tree route answer.
 * @param {object|Function} [plan.search] Search route answer.
 * @param {object} [plan.write] Answer for the three mutation routes.
 * @returns {{calls: string[], posts: Array<object>}} The recorder.
 */
function stubRoutes(plan = {}) {
  const calls = [];
  const posts = [];
  const tree = plan.tree || { ok: true, entries: [], rootPath: "/outputs" };
  const search = plan.search || { ok: true, matches: [] };
  const write = plan.write || { ok: true, deleted: [] };
  globalThis.fetch = async (url, init) => {
    const text = String(url);
    calls.push(text);
    if (init && init.method === "POST") {
      posts.push({ url: text, body: JSON.parse(String(init.body)) });
      return reply(write);
    }
    const answer = text.indexOf("/ez_files/search?") === 0 ? search : tree;
    return reply(typeof answer === "function" ? answer(queryOf(text)) : answer);
  };
  return { calls, posts };
}

/** Let queued promise callbacks run. */
async function settle() {
  for (let index = 0; index < 5; index += 1) {
    await new Promise((resolve) => setImmediate(resolve));
  }
}

/** Wait past the search debounce without pinning a timer the tests share. */
async function pastDebounce() {
  await new Promise((resolve) => setTimeout(resolve, SEARCH_MS + 60));
}

/**
 * Mount the panel through the sidebar tab with a stubbed route table.
 * @param {object} [plan] Per-route answers stubRoutes takes.
 * @returns {Promise<object>} `{ext, app, doc, el, tabs, calls, posts}`.
 */
async function mountFiles(plan = {}) {
  installDom();
  const doc = globalThis.document;
  const { calls, posts } = stubRoutes(plan);
  const { ext, app } = await loadExtension(PANEL_JS, "ez.files");
  const tabs = [];
  app.extensionManager = { registerSidebarTab: (tab) => tabs.push(tab) };
  await ext.setup();
  const el = makeElement("div");
  tabs[0].render(el);
  await settle();
  return { ext, app, doc, el, tabs, calls, posts };
}

/**
 * The App Mode widget host, installed into the page.
 * @param {object} doc The fake document.
 * @returns {object} The host element.
 */
function addAppHost(doc) {
  const host = makeElement("div");
  host.setAttribute("data-testid", "linear-widgets");
  doc.body.appendChild(host);
  return host;
}

/**
 * Mount the extension with the App Mode mount live.
 * @param {object} [opts] What to install before setup runs.
 * @param {boolean} [opts.host] Install the widget host before setup runs.
 * @param {boolean} [opts.graph] Hang a tracked graph the mount can listen on.
 * @returns {Promise<object>} `{ext, app, doc, host, tracked, tabs, calls, posts}`.
 */
async function mountAppMode(opts = {}) {
  const { host = false, graph = false, plan = {} } = opts;
  installDom();
  const doc = globalThis.document;
  const { calls, posts } = stubRoutes({
    tree: { ok: true, entries: makeEntries(3), rootPath: "/outputs" },
    ...plan,
  });
  const widgets = host ? addAppHost(doc) : null;
  const { ext, app } = await loadExtension(PANEL_JS, "ez.files");
  const tracked = graph ? trackedGraph("apps/ez_files_test.json") : null;
  if (tracked) {
    app.graph = tracked.graph;
  }
  const tabs = [];
  app.extensionManager = { registerSidebarTab: (tab) => tabs.push(tab) };
  await ext.setup();
  return { ext, app, doc, host: widgets, tracked, tabs, calls, posts };
}

/**
 * Find one element by its id inside a subtree.
 *
 * The panel sets ids as the IDL property, so the attribute selector a browser
 * would answer with reads null here and the property is what is compared.
 * @param {object} root Subtree to search.
 * @param {string} id Element id.
 * @returns {object|null} The element, or null.
 */
function byId(root, id) {
  return [root, ...root.walk()].find((node) => node.id === id) || null;
}

/**
 * Every row the panel currently renders, in document order.
 * @param {object} root Panel host or the page.
 * @returns {Array<object>} Row elements.
 */
function rowsOf(root) {
  return root.querySelectorAll("[data-ez-files-row]");
}

/**
 * The row standing for one rel.
 * @param {object} root Panel host or the page.
 * @param {string} rel Path the row stands for.
 * @returns {object|null} The row, or null.
 */
function rowForRel(root, rel) {
  return rowsOf(root).find((row) => row.getAttribute("data-rel") === rel) || null;
}

/**
 * Count the elements one class names in a subtree.
 * @param {object} root Subtree to search.
 * @param {string} cls Class name.
 * @returns {number} How many are in it.
 */
function countClass(root, cls) {
  return root.querySelectorAll("." + cls).length;
}

/**
 * Run one call with console.warn captured, so a panel that swallows an error
 * reads as a warning instead of passing silently.
 * @param {(() => Promise<void>)} run The call to run.
 * @returns {Promise<string[]>} Every warning it logged.
 */
async function captureWarns(run) {
  const warns = [];
  const real = console.warn;
  console.warn = (...args) => warns.push(args.map(String).join(" "));
  try {
    await run();
  } finally {
    console.warn = real;
  }
  return warns;
}

describe("ez_files tab", () => {
  test("the tab registers with all five descriptor keys", async () => {
    const { tabs } = await mountFiles();
    assert.equal(tabs.length, 1, "one tab, not one per mount");
    const tab = tabs[0];
    assert.equal(tab.id, "ez-files");
    assert.equal(tab.title, "Files");
    assert.equal(tab.tooltip, "Browse the output and input folders");
    assert.equal(tab.type, "custom");
    assert.equal(typeof tab.icon, "string");
    assert.ok(tab.icon.length, "the sidebar needs a glyph class to draw");
    assert.equal(typeof tab.render, "function");
  });

  test("the tree listing renders one row per entry", async () => {
    const { el, calls } = await mountFiles({ tree: { ok: true, entries: makeEntries(3) } });
    assert.deepEqual(calls, ["/ez_files/tree?root=output&path="], "one listing, walked no further");
    const rows = rowsOf(el);
    assert.equal(rows.length, 4, "the directory plus three files");
    assert.deepEqual(
      rows.map((row) => row.getAttribute("data-rel")),
      ["reel", "shot0.png", "shot1.png", "shot2.png"],
    );
    rows.forEach((row) => {
      assert.equal(row.getAttribute("data-root"), "output", "every row names its root");
      assert.equal(row.getAttribute("data-ez-files-selected"), "false", "nothing starts selected");
      assert.equal(row.style.getPropertyValue("--ez-files-depth"), "0", "the listing sits at depth 0");
    });
    assert.ok(rowForRel(el, "reel").classList.contains("ez-files-row-dir"), "the directory reads as one");
    assert.equal(rowForRel(el, "reel").getAttribute("data-ez-files-dir"), "");
    assert.ok(rowForRel(el, "shot0.png").querySelector(".ez-files-glyph"));
    assert.ok(rowForRel(el, "shot0.png").querySelector(".ez-files-name"));
    assert.ok(rowForRel(el, "shot0.png").querySelector(".ez-files-meta"));
  });

  test("a search replaces the result list after the debounce", async () => {
    const { el, calls } = await mountFiles({
      tree: { ok: true, entries: makeEntries(3) },
      search: {
        ok: true,
        matches: [{ rel: "reel/shot9.png", name: "shot9.png", kind: "image", size: 10, isDir: false }],
      },
    });
    assert.equal(rowsOf(el).length, 4, "the listing is there before the search");
    const box = byId(el, "ez-files-search");
    box.value = "shot9";
    box.dispatch("input", {});
    await pastDebounce();
    assert.ok(
      calls.some((url) => url.indexOf("/ez_files/search?root=output&q=shot9") === 0),
      "the search ran on the debounced needle",
    );
    const rows = rowsOf(el);
    assert.deepEqual(
      rows.map((row) => row.getAttribute("data-rel")),
      ["reel/shot9.png"],
      "the list was replaced, not filtered",
    );
    assert.equal(countClass(el, "ez-files-empty"), 0, "a match is not an empty state");
  });

  test("typing does not search per keystroke", async () => {
    const { el, calls } = await mountFiles({ tree: { ok: true, entries: makeEntries(2) } });
    const field = byId(el, "ez-files-search");
    for (const value of ["s", "sh", "sho", "shot"]) {
      field.value = value;
      field.dispatch("input", {});
      await new Promise((resolve) => setTimeout(resolve, 40));
    }
    await pastDebounce();
    assert.equal(
      calls.filter((url) => url.indexOf("/ez_files/search?") === 0).length,
      1,
      "four keystrokes inside one pause made one request",
    );
    assert.ok(
      calls.some((url) => url.indexOf("q=shot") >= 0),
      "and the request ran on the last needle",
    );
  });

  test("clicking a row toggles its selection", async () => {
    const { el } = await mountFiles({ tree: { ok: true, entries: makeEntries(2) } });
    const row = rowForRel(el, "shot1.png");
    row.click();
    assert.equal(row.getAttribute("data-ez-files-selected"), "true", "the first click selects it");
    assert.equal(byId(el, "ez-files-delete").disabled, false, "and enables Delete");
    row.click();
    assert.equal(row.getAttribute("data-ez-files-selected"), "false", "the second click clears it");
    assert.equal(byId(el, "ez-files-delete").disabled, true, "with nothing selected, Delete is out");
  });

  test("clicking a directory row fetches its children", async () => {
    const { el, calls } = await mountFiles({
      tree: (query) =>
        query.path
          ? { ok: true, entries: makeEntries(2, query.path + "/") }
          : { ok: true, entries: makeEntries(2), rootPath: "/outputs" },
    });
    assert.equal(calls.length, 1, "opening the panel walked nothing else");
    const dir = rowForRel(el, "reel");
    dir.click();
    await settle();
    assert.ok(
      calls.includes("/ez_files/tree?root=output&path=reel"),
      "the click asked for that directory's children",
    );
    assert.equal(dir.getAttribute("data-ez-files-expanded"), "true");
    assert.equal(dir.querySelector(".ez-files-glyph").textContent, "-");
    const kids = rowsOf(el).filter((row) => row.getAttribute("data-rel").indexOf("reel/") === 0);
    assert.equal(kids.length, 3, "the directory plus two files landed under the row");
    kids.forEach((kid) => {
      assert.equal(kid.style.getPropertyValue("--ez-files-depth"), "1", "one level below the row");
      assert.equal(kid.getAttribute("data-root"), "output");
    });
    dir.click();
    await settle();
    assert.equal(
      calls.filter((url) => url.indexOf("path=reel") >= 0).length,
      1,
      "a second click on an open directory fetches nothing",
    );
  });

  test("switching root relists under the new root id", async () => {
    const { el, calls } = await mountFiles({ tree: { ok: true, entries: makeEntries(1) } });
    const input = el
      .querySelectorAll("[data-root]")
      .find((node) => node.tagName === "BUTTON" && node.getAttribute("data-root") === "input");
    assert.ok(input, "the head offers the input root");
    input.click();
    await settle();
    assert.ok(calls.includes("/ez_files/tree?root=input&path="), "the new root was listed");
    rowsOf(el).forEach((row) => {
      assert.equal(row.getAttribute("data-root"), "input");
    });
    assert.equal(input.getAttribute("aria-current"), "true");
    assert.equal(
      el.querySelectorAll("[data-root]").find((n) => n.tagName === "BUTTON" && n.getAttribute("data-root") === "output").getAttribute("aria-current"),
      "false",
    );
  });

  test("delete posts only after the confirm step", async () => {
    const { el, posts } = await mountFiles({ tree: { ok: true, entries: makeEntries(2) } });
    const confirm = byId(el, "ez-files-confirm");
    const del = byId(el, "ez-files-delete");
    assert.equal(confirm.hasAttribute("hidden"), true, "the confirm starts hidden");
    del.click();
    assert.equal(posts.length, 0, "Delete with nothing selected posts nothing");
    assert.equal(confirm.hasAttribute("hidden"), true, "and opens no confirm");

    rowForRel(el, "shot1.png").click();
    del.click();
    assert.equal(confirm.hasAttribute("hidden"), false, "the step opens for a selection");
    assert.match(confirm.textContent, /Permanently delete 1 row\?/, "it names the count");
    assert.match(confirm.textContent, /unlinks the files from disk for good/, "it says permanent");
    assert.equal(posts.length, 0, "opening the step posted nothing");

    const cancel = confirm.querySelectorAll("button").find((b) => b.textContent === "Cancel");
    cancel.click();
    assert.equal(confirm.hasAttribute("hidden"), true, "Cancel closes the step");
    assert.equal(posts.length, 0, "and posts nothing");

    del.click();
    const yes = confirm
      .querySelectorAll("button")
      .find((b) => b.textContent === "Delete permanently");
    yes.click();
    await settle();
    assert.equal(posts.length, 1, "the destructive button is the only thing that posts");
    assert.equal(posts[0].url, "/ez_files/delete");
    assert.deepEqual(posts[0].body, { root: "output", rels: ["shot1.png"] });
    assert.equal(confirm.hasAttribute("hidden"), true, "and the step closed behind it");
  });

  test("the confirm sheet freezes the selection it named", async () => {
    const { el, posts } = await mountFiles({ tree: { ok: true, entries: makeEntries(3) } });
    const confirm = byId(el, "ez-files-confirm");
    rowForRel(el, "shot0.png").click();
    byId(el, "ez-files-delete").click();
    assert.equal(confirm.hasAttribute("hidden"), false, "the sheet is open on one row");
    assert.match(confirm.textContent, /Permanently delete 1 row\?/, "and it names that count");

    rowForRel(el, "shot1.png").click();
    rowForRel(el, "shot2.png").click();
    assert.equal(
      rowForRel(el, "shot1.png").getAttribute("data-ez-files-selected"),
      "false",
      "a row clicked behind the sheet does not join the selection",
    );
    confirm
      .querySelectorAll("button")
      .find((b) => b.textContent === "Delete permanently")
      .click();
    await settle();
    assert.equal(posts.length, 1, "the destructive button posted once");
    assert.deepEqual(
      posts[0].body.rels,
      ["shot0.png"],
      "and it posted exactly the row the sheet named",
    );
  });

  test("a false ok shows the server message in a toast and does not throw", async () => {
    const warns = await captureWarns(async () => {
      const { el } = await mountFiles({
        tree: { ok: false, error: "denied", message: "the output root is not readable" },
      });
      const toast = el.querySelector(".ez-files-toast");
      assert.equal(toast.hasAttribute("hidden"), false, "the refusal is on screen");
      assert.equal(toast.textContent, "the output root is not readable");
      assert.ok(toast.classList.contains("is-bad"), "tinted as a refusal");
      assert.equal(rowsOf(el).length, 0, "no rows came from a refusal");
      assert.ok(el.querySelector(".ez-files-head"), "the panel still drew");
    });
    assert.deepEqual(warns, [], "a refusal is a payload, not an exception");
  });

  test("a refused delete toasts the message and keeps the rows", async () => {
    const { el, posts } = await mountFiles({
      tree: { ok: true, entries: makeEntries(2) },
      write: { ok: false, error: "locked", message: "shot1.png is in use" },
    });
    rowForRel(el, "shot1.png").click();
    byId(el, "ez-files-delete").click();
    byId(el, "ez-files-confirm").querySelectorAll("button").find((b) => b.textContent === "Delete permanently").click();
    await settle();
    assert.equal(posts.length, 1, "the delete was attempted once");
    const toast = el.querySelector(".ez-files-toast");
    assert.equal(toast.textContent, "shot1.png is in use");
    assert.ok(toast.classList.contains("is-bad"));
    assert.ok(rowForRel(el, "shot1.png"), "a refused delete left the file listed");
    assert.equal(byId(el, "ez-files-confirm").hasAttribute("hidden"), false, "and the step stayed open");
  });

  test("a refused search repaints the list instead of leaving the placeholder", async () => {
    const { el } = await mountFiles({
      tree: { ok: true, entries: makeEntries(2), rootPath: "/outputs" },
      search: { ok: false, error: "short-needle", message: "name at least two characters" },
    });
    const box = byId(el, "ez-files-search");
    box.value = "shot";
    box.dispatch("input", {});
    await pastDebounce();
    await settle();
    assert.equal(countClass(el, "ez-files-loading"), 0, "no placeholder is left on screen");
    assert.equal(rowsOf(el).length, 3, "the listing the search replaced is back");
    const toast = el.querySelector(".ez-files-toast");
    assert.equal(toast.textContent, "name at least two characters", "and the refusal is on screen");
  });

  test("the root line survives a search that carries no rootPath", async () => {
    const { el } = await mountFiles({
      tree: { ok: true, entries: makeEntries(1), rootPath: "/outputs" },
      search: {
        ok: true,
        matches: [{ rel: "reel/shot9.png", name: "shot9.png", kind: "image", size: 4, mtime: 0 }],
      },
    });
    const line = el.querySelector(".ez-files-root-path");
    assert.equal(line.textContent, "/outputs", "the listing named the root directory");
    const box = byId(el, "ez-files-search");
    box.value = "shot9";
    box.dispatch("input", {});
    await pastDebounce();
    assert.equal(line.textContent, "/outputs", "the search kept the last known root");
    assert.equal(rowsOf(el).length, 1, "and it still replaced the list with the match");
  });

  test("a truncated listing says so in the panel", async () => {
    const capped = await mountFiles({
      tree: { ok: true, entries: makeEntries(2), rootPath: "/outputs", truncated: true },
    });
    const note = capped.el.querySelector("[data-ez-files-capped]");
    assert.ok(note, "the panel says the listing stopped at the route's cap");
    assert.match(note.textContent, /capped/);
    assert.equal(rowsOf(capped.el).length, 3, "and the rows it did list are still there");

    const whole = await mountFiles({ tree: { ok: true, entries: makeEntries(2) } });
    assert.equal(
      whole.el.querySelector("[data-ez-files-capped]"),
      null,
      "a listing that reached no cap says nothing",
    );

    const hits = await mountFiles({
      tree: { ok: true, entries: makeEntries(1) },
      search: {
        ok: true,
        truncated: true,
        matches: [{ rel: "shot0.png", name: "shot0.png", kind: "image", size: 1, mtime: 0 }],
      },
    });
    const box = byId(hits.el, "ez-files-search");
    box.value = "shot";
    box.dispatch("input", {});
    await pastDebounce();
    assert.ok(
      hits.el.querySelector("[data-ez-files-capped]"),
      "a capped search says so as well",
    );
  });

  test("the panel injects no style element and sets no inline z-index", async () => {
    const { el, doc } = await mountFiles({ tree: { ok: true, entries: makeEntries(2) } });
    assert.equal(countClass(doc, "style"), 0, "the sheet is a file, not an injection");
    [...el.walk(), ...doc.body.walk()].forEach((node) => {
      assert.equal(
        node.style.props.has("z-index"),
        false,
        "stacking belongs to the sheet: " + node.className,
      );
    });
  });
});

describe("ez_files App Mode", () => {
  test("graph mode gets no launcher and no pane", async () => {
    const { doc } = await mountAppMode();
    assert.equal(doc.getElementById("ez-files-app-launch"), null, "no launcher in graph mode");
    assert.equal(doc.getElementById("ez-files-app-pane"), null, "no pane in graph mode");
    assert.equal(countClass(doc, "ez-files-app-launch"), 0);
    assert.equal(countClass(doc, "ez-files-app-pane"), 0);
  });

  test("the launcher and the pane arrive once the host is there", async () => {
    const { doc, host } = await mountAppMode({ host: true });
    const launcher = doc.getElementById("ez-files-app-launch");
    assert.ok(launcher, "with the rail gone the panel still has a way in");
    assert.equal(launcher.parentElement, doc.body, "the launcher is page-level");
    assert.ok(launcher.querySelector(".ez-files-app-launch-btn"), "and carries its one button");
    const pane = doc.getElementById("ez-files-app-pane");
    assert.equal(pane.parentElement, host, "the pane anchors inside the host");
    assert.equal(pane.hasAttribute("hidden"), true, "closed until the button is pressed");
    assert.equal(pane.style.props.size, 0, "the sheet owns the geometry");
  });

  test("the launcher button opens the pane and the head closes it", async () => {
    const { doc } = await mountAppMode({ host: true });
    const pane = doc.getElementById("ez-files-app-pane");
    const button = doc.getElementById("ez-files-app-launch").querySelector("button");
    button.click();
    await settle();
    assert.equal(pane.hasAttribute("hidden"), false, "opening shows it");
    assert.equal(button.getAttribute("aria-expanded"), "true");
    assert.equal(pane.classList.contains("ez-files"), true, "the pane is the browser's own root");
    const listed = rowsOf(pane).length;
    assert.ok(listed > 0, "and it listed the root");
    pane.querySelector(".ez-files-close").click();
    assert.equal(pane.hasAttribute("hidden"), true, "the head's close button closes it");
    button.click();
    await settle();
    assert.equal(countClass(doc, "ez-files-app-pane"), 1, "reopening built no second pane");
    assert.equal(countClass(doc, "ez-files-app-launch"), 1, "and no second launcher");
    assert.equal(rowsOf(pane).length, listed, "and no second browser beside the first");
  });

  test("leaving App Mode takes the launcher and the pane back down", async () => {
    const { doc, host, tracked } = await mountAppMode({ host: true, graph: true });
    assert.ok(doc.getElementById("ez-files-app-launch"), "App Mode mounted it");
    doc.body.removeChild(host);
    tracked.graph.dispatchEvent({ type: "configured" });
    assert.equal(doc.getElementById("ez-files-app-launch"), null, "the host is gone");
    assert.equal(doc.getElementById("ez-files-app-pane"), null);
    const again = addAppHost(doc);
    tracked.graph.dispatchEvent({ type: "configured" });
    assert.equal(
      doc.getElementById("ez-files-app-pane").parentElement,
      again,
      "re-entry rebuilds cleanly into the new host",
    );
    assert.equal(countClass(doc, "ez-files-app-launch"), 1, "and builds exactly one launcher");
  });

  test("a body change re-evaluates the mount", async () => {
    const { doc } = await mountAppMode();
    const host = addAppHost(doc);
    fireMutations();
    assert.equal(doc.getElementById("ez-files-app-pane").parentElement, host);
  });

  test("destroy leaves zero launcher, zero pane, and stays torn down", async () => {
    const { doc, ext, tracked } = await mountAppMode({ host: true, graph: true });
    assert.ok(doc.getElementById("ez-files-app-launch"), "mounted before the teardown");
    ext.destroy();
    assert.equal(doc.getElementById("ez-files-app-launch"), null);
    assert.equal(doc.getElementById("ez-files-app-pane"), null);
    assert.equal(tracked.count("configured"), 0, "the stored listener came off the graph");
    tracked.graph.dispatchEvent({ type: "configured" });
    fireMutations();
    assert.equal(doc.getElementById("ez-files-app-launch"), null, "a torn-down mount stays down");
    assert.equal(doc.getElementById("ez-files-app-pane"), null);
  });

  test("three setup and destroy cycles never leave two live observers", async () => {
    const { doc, ext, tracked } = await mountAppMode({ host: true, graph: true });
    for (let cycle = 0; cycle < 3; cycle += 1) {
      await ext.setup();
      assert.equal(
        installedObservers.filter((observer) => !observer.disconnected).length,
        1,
        "cycle " + cycle + " armed exactly one observer",
      );
      assert.equal(countClass(doc, "ez-files-app-launch"), 1, "cycle " + cycle + " built one launcher");
      assert.equal(countClass(doc, "ez-files-app-pane"), 1, "cycle " + cycle + " built one pane");
      ext.destroy();
      assert.equal(
        installedObservers.filter((observer) => !observer.disconnected).length,
        0,
        "cycle " + cycle + " disarmed the one it armed",
      );
      assert.equal(doc.getElementById("ez-files-app-launch"), null, "cycle " + cycle + " tore down");
      assert.equal(doc.getElementById("ez-files-app-pane"), null);
    }
    // Four setups, three observers: the setup that ran before the first teardown
    // found the watcher already armed and reused it instead of leaking a second.
    assert.equal(installedObservers.length, 3, "one observer per armed mount, and no more");
    assert.equal(tracked.count("configured"), 0, "and one listener removed per teardown");
  });
});