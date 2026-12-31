/**
 * @file Behavioural tests for the Outputs sidebar explorer (ez_outputs).
 *
 * The panel is hand-built DOM, so this suite installs a small fake document,
 * mounts the real extension through the shared frontend stub, then drives it
 * the way an operator does: clicks, keystrokes, and resize.
 */

import { describe, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import path from "node:path";
import { loadExtension, REPO_ROOT } from "./harness.mjs";

const PANEL_JS = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_outputs",
  "js",
  "ez_outputs.js",
);

const PANEL_CSS = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_outputs",
  "js",
  "ez_outputs.css",
);

// The wait registerTabWithRetry takes between attempts (ez_outputs.js:215
// REGISTER_GAP_MS). Tests read the timer queue for this one delay to tell a
// vueAppReady wait apart from a retry, which no other timing can do.
const REGISTER_GAP_MS = 100;

/**
 * Minimal element the explorer's DOM calls actually need.
 * @param {string} tag Element tag name.
 * @param {string=} ns Namespace for SVG creation.
 * @returns {object} A fake element.
 */
function makeElement(tag, ns) {
  const el = {
    tagName: String(tag).toUpperCase(),
    namespace: ns || null,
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
    checked: false,
    value: "",
    disabled: false,
    clientWidth: 800,
    offsetWidth: 800,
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
  el.focus = () => {
    document.activeElement = el;
  };
  el.blur = () => {};
  el.select = () => {};
  el.contains = (node) =>
    node === el || el.children.some((child) => child.contains(node));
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
 * Match one compound selector (tag, .class, [attr], in any combination).
 * @param {object} el Element to test.
 * @param {string} want One comma-free selector.
 * @returns {boolean} True when the element matches.
 */
function matchesCompound(el, want) {
  // An attribute value may be quoted or bare, the way a CSS parser takes it:
  // the App Mode host is looked up as "[data-testid=linear-widgets]".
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
    createElementNS: (ns, tag) => makeElement(tag, ns),
    createTextNode: (text) => {
      const node = makeElement("#text");
      node._text = String(text);
      return node;
    },
    // The App Mode mount is guarded by id, so an answer that is always null
    // would let a duplicate through instead of finding the one in the page.
    getElementById: (id) =>
      everyNode(doc).find((n) => n.id === id || n.getAttribute("id") === id) || null,
    querySelectorAll: (selector) => everyNode(doc).filter((n) => n.matches(selector)),
    querySelector: (selector) => everyNode(doc).filter((n) => n.matches(selector))[0] || null,
    execCommand: () => false,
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
  globalThis.matchMedia = () => ({ matches: false });
  globalThis.IntersectionObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  };
  globalThis.ResizeObserver = class {
    constructor(cb) {
      this.cb = cb;
    }
    observe() {}
    disconnect() {}
  };
  globalThis.confirm = () => true;
  globalThis.open = () => null;
  // The App Mode mount re-evaluates on a body change; the tests drive that by
  // hand, so the instance is recorded rather than wired to anything.
  globalThis.MutationObserver = class {
    constructor(cb) {
      this.cb = cb;
      installedObservers.push(this);
    }
    observe() {}
    disconnect() {}
  };
  return doc;
}

/**
 * Build deterministic OutputRow fixtures.
 * @param {number} count Number of files.
 * @returns {Array<object>} Catalog-shaped rows.
 */
function makeRows(count) {
  return Array.from({ length: count }, (_unused, index) => ({
    rel: index % 3 === 0 ? `film/shot${index}.png` : `still${index}.png`,
    name: `img${index}.png`,
    kind: index % 5 === 0 ? "video" : index % 7 === 0 ? "audio" : "image",
    size: 1024 * (index + 1),
    mtime: 1700000000 + index,
    suffix: ".png",
    parent: index % 3 === 0 ? "film" : "",
  }));
}

/** Let queued promise callbacks run. */
async function settle() {
  for (let i = 0; i < 5; i += 1) {
    await new Promise((resolve) => setImmediate(resolve));
  }
}

/**
 * Mount the explorer with a stubbed list route.
 * @param {object} [opts] Options.
 * @param {Array<object>} [opts.items] Rows the first page returns.
 * @param {boolean} [opts.truncated] Whether the page was clipped.
 * @param {string} [opts.outputRoot] Absolute output root the route reports.
 * @param {number} [opts.width] Panel width in px, which picks the tier.
 * @param {boolean} [opts.fail] Answer every request with a 500.
 * @param {boolean} [opts.defer] Hold the response until `release()`.
 * @returns {Promise<object>} `{el, tab, urls, release, setResponse}`.
 */
async function mountOutputs(opts = {}) {
  const {
    items = makeRows(12),
    truncated = false,
    outputRoot = "/outputs",
    width = 800,
    fail = false,
    defer = false,
  } = opts;
  installDom();
  const doc = globalThis.document;
  Object.defineProperty(globalThis, "navigator", {
    configurable: true,
    writable: true,
    value: {},
  });
  const urls = [];
  /** @type {Array<object>} */
  const pages = [{ items, truncated, count: items.length, output_root: outputRoot }];
  let responseIndex = 0;
  /** @type {Array<Function>} */
  const waiting = [];

  globalThis.fetch = async (url) => {
    urls.push(String(url));
    if (fail) {
      return {
        ok: false,
        status: 500,
        statusText: "boom",
        json: async () => ({ error: "outputs exploded" }),
      };
    }
    let payload = pages[Math.min(responseIndex, pages.length - 1)];
    responseIndex += 1;
    if (defer) {
      await new Promise((resolve) => waiting.push(resolve));
    }
    return { ok: true, status: 200, json: async () => payload };
  };

  const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
  const tabs = [];
  app.extensionManager = { registerSidebarTab: (tab) => tabs.push(tab) };
  await ext.setup();
  const tab = tabs[0];
  const el = makeElement("div");
  el.clientWidth = width;
  el.offsetWidth = width;
  tab.render(el);
  await settle();
  return {
    el,
    tab,
    doc,
    urls,
    release: () => waiting.splice(0).forEach((resolve) => resolve()),
    setResponse: (page) => {
      pages.push(page);
    },
  };
}

/**
 * Find a button by its exact label.
 * @param {object} el Panel root.
 * @param {string} label Button text.
 * @returns {object|null} The button.
 */
function button(el, label) {
  return (
    el.walk().find((n) => n.tagName === "BUTTON" && n.textContent.trim() === label) || null
  );
}

/** Send one keystroke through the single panel keydown handler.
 * @param {object} el Panel root.
 * @param {string} key Key value.
 * @param {object} [extra] Extra event fields.
 */
function key(el, key, extra = {}) {
  el.dispatch("keydown", { key, ...extra });
}

/**
 * The rows the pane currently renders.
 * @param {object} el Panel root.
 * @returns {Array<object>} Card or row elements.
 */
function cards(el) {
  return el.querySelectorAll(".ez-out-card").length
    ? el.querySelectorAll(".ez-out-card")
    : el.querySelectorAll(".ez-out-row-item");
}

/** Answer every route call with an empty page so a docked panel stays quiet. */
function stubFetch() {
  globalThis.fetch = async () => ({
    ok: true,
    status: 200,
    json: async () => ({ items: [], count: 0, truncated: false, output_root: "/outputs" }),
  });
}

/**
 * The page-level container the extension docks into when it gets no tab.
 * @returns {object|null} The container, or null when nothing was docked.
 */
function fallbackDock() {
  return (
    globalThis.document.body.children.find((n) => n.classList.contains("ez-out-fallback")) ||
    null
  );
}

/**
 * The docked pane's rule as it ships in the sheet.
 * @returns {string} The `.ez-out-fallback` declaration block.
 */
function fallbackCssRule() {
  const css = readFileSync(PANEL_CSS, "utf8");
  const at = css.indexOf(".ez-out-fallback {");
  assert.notEqual(at, -1, "the sheet must style the class the dock carries");
  return css.slice(at, css.indexOf("}", at));
}

/**
 * Record every timer the panel schedules while it is installed.
 * @param {((ms: number) => void)=} onTimer Called with each delay as it is asked for.
 * @returns {{delays: Array<number>, stop: () => void}} Recorded delays and the restore.
 */
function watchTimers(onTimer) {
  const delays = [];
  const real = globalThis.setTimeout;
  globalThis.setTimeout = (fn, ms) => {
    const delay = Number(ms);
    delays.push(delay);
    if (onTimer) {
      onTimer(delay);
    }
    return real(fn, ms);
  };
  return {
    delays,
    stop: () => {
      globalThis.setTimeout = real;
    },
  };
}

describe("ez_outputs tab", () => {
  test("registers the sidebar tab the frontend asks for", async () => {
    const { tab } = await mountOutputs();
    // The frontend accepts exactly these keys for a custom tab, so a key it
    // never reads fails the suite instead of riding along unnoticed.
    assert.deepStrictEqual(Object.keys(tab), [
      "id",
      "icon",
      "title",
      "tooltip",
      "type",
      "render",
    ]);
    assert.deepStrictEqual(
      { ...tab, render: typeof tab.render },
      {
        id: "ez-outputs",
        icon: "pi pi-images",
        title: "Outputs",
        tooltip: "Browse saved generations",
        type: "custom",
        render: "function",
      },
    );
  });

  test("a frontend without the sidebar API is not an error", async () => {
    installDom();
    stubFetch();
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = {};
    await assert.doesNotReject(ext.setup(), "a frontend with no registerSidebarTab is survivable");
    const dock = fallbackDock();
    assert.ok(dock, "the operator is left with a reachable pane, not silence");
    assert.ok(dock.querySelector(".ez-out"), "the pane left behind is the real explorer");
  });

  test("waits for vueAppReady before asking for the tab", async () => {
    installDom();
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    const tabs = [];
    app.extensionManager = {};
    // Asked is stamped inside the registration so the timer log can be cut at
    // the first ask: the retry loop registers on a later attempt all by
    // itself, so only a registration-gap wait before the first ask proves the
    // setup() went to the retry instead of to vueAppReady.
    let askedAt = -1;
    const timers = watchTimers();
    app.vueAppReady = Promise.resolve().then(() => {
      app.extensionManager = {
        registerSidebarTab: (tab) => {
          if (askedAt < 0) {
            askedAt = timers.delays.length;
          }
          tabs.push(tab);
        },
      };
    });
    try {
      await ext.setup();
      assert.equal(tabs.length, 1, "the tab registers once the API has appeared");
      assert.equal(fallbackDock(), null, "a late API needs no docked panel");
      const beforeFirstAsk = askedAt < 0 ? timers.delays.length : askedAt;
      assert.ok(
        !timers.delays.slice(0, beforeFirstAsk).includes(REGISTER_GAP_MS),
        `asking before vueAppReady resolved, so it retried instead: ${timers.delays.join(",")}`,
      );
    } finally {
      timers.stop();
      app.vueAppReady = undefined;
    }
  });

  test("a manager that appears between attempts still registers the tab", async () => {
    installDom();
    stubFetch();
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    const tabs = [];
    app.extensionManager = {};
    // The frontend grows the API only after the second gap has been asked
    // for, so the tab can land on a later attempt and nothing without a retry
    // loop (or a shorter REGISTER_ATTEMPTS) can register it at all.
    const timers = watchTimers((ms) => {
      if (ms === REGISTER_GAP_MS && timers.delays.length >= 2) {
        app.extensionManager = { registerSidebarTab: (tab) => tabs.push(tab) };
      }
    });
    try {
      await ext.setup();
    } finally {
      timers.stop();
    }
    assert.equal(tabs.length, 1, "a late extensionManager still gets the tab");
    assert.ok(
      timers.delays.includes(REGISTER_GAP_MS),
      `the tab must have taken more than one attempt, timers: ${timers.delays.join(",")}`,
    );
    assert.equal(fallbackDock(), null, "a tab that lands needs no docked panel");
  });

  // Bounded so a regression in the vueAppReady ceiling fails instead of hanging.
  test("a vueAppReady that never settles still docks the panel", { timeout: 10000 }, async () => {
    installDom();
    stubFetch();
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = {};
    app.vueAppReady = new Promise(() => {});
    try {
      await ext.setup();
      assert.ok(fallbackDock(), "a Vue root that never mounts still leaves a reachable panel");
    } finally {
      app.vueAppReady = undefined;
    }
  });

  test("a registerSidebarTab that throws docks the panel and toasts", async () => {
    installDom();
    stubFetch();
    const toasts = [];
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = {
      toast: { addToast: (t) => toasts.push(t) },
      registerSidebarTab: () => {
        throw new Error("sidebar registry is sealed");
      },
    };
    await ext.setup();
    const dock = fallbackDock();
    assert.ok(dock, "the explorer docks when registration throws");
    assert.ok(dock.querySelector(".ez-out"), "the docked panel is the same mount");
    assert.equal(toasts.length, 1, "the operator is told in a toast");
    assert.match(String(toasts[0].detail), /sidebar registry is sealed/);
  });

  test("a missing sidebar API docks the panel and warns on the console", async () => {
    installDom();
    stubFetch();
    const warnings = [];
    const warn = console.warn;
    console.warn = (...args) => warnings.push(args.map(String).join(" "));
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = {};
    try {
      await ext.setup();
    } finally {
      console.warn = warn;
    }
    const dock = fallbackDock();
    assert.ok(dock, "the explorer docks when the API never appears");
    assert.ok(dock.querySelector(".ez-out"), "the docked panel is the same mount");
    assert.ok(
      warnings.some((w) => /ez_outputs/.test(w) && /registerSidebarTab/.test(w)),
      `a warning must name the pack and the reason, got: ${warnings.join(" | ")}`,
    );
  });

  test("a render that throws docks the panel instead of a blank tab", async () => {
    installDom();
    stubFetch();
    const warnings = [];
    const warn = console.warn;
    console.warn = (...args) => warnings.push(args.map(String).join(" "));
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    const tabs = [];
    app.extensionManager = {
      registerSidebarTab: (tab) => tabs.push(tab),
      toast: { addToast: () => {} },
    };
    try {
      await ext.setup();
      assert.equal(tabs.length, 1, "the tab still registers");
      const el = makeElement("div");
      el.appendChild = () => {
        throw new Error("host refused the panel");
      };
      tabs[0].render(el);
      assert.ok(fallbackDock(), "a failed render docks the panel");
      assert.ok(
        warnings.some((w) => /ez_outputs/.test(w) && /host refused the panel/.test(w)),
        `a warning must name the render failure, got: ${warnings.join(" | ")}`,
      );
    } finally {
      console.warn = warn;
    }
  });

  test("the dock carries a dismiss control the operator can use", async () => {
    installDom();
    stubFetch();
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = {};
    await ext.setup();
    const dock = fallbackDock();
    assert.ok(dock, "the explorer docks when the API never appears");
    const note = dock.querySelector(".ez-out-fallback-note");
    assert.ok(note, "the dock header names why the pane is there");
    const dismiss = note.querySelector("button");
    assert.ok(dismiss, "the dock header offers a control that takes it away");
    assert.equal(dismiss.tagName, "BUTTON", "the control is focusable by keyboard");
    assert.equal(dismiss.tabIndex, 0, "the control is in the tab order");
    assert.match(String(dismiss.getAttribute("aria-label")), /Outputs/, "an accessible name");
    assert.ok(dismiss.textContent.trim(), "the control carries a visible label");
    dismiss.click();
    assert.equal(fallbackDock(), null, "dismissing removes the dock from the page");
    await ext.setup();
    assert.ok(fallbackDock(), "a later failure can dock again once it was dismissed");
  });

  test("the docked pane is a left column under the top bar", async () => {
    installDom();
    stubFetch();
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = {};
    await ext.setup();
    const dock = fallbackDock();
    assert.ok(dock, "the explorer docks when the API never appears");
    // The inline anchor is the copy that lands when the sheet never loaded,
    // which is the failure that makes the dock matter at all.
    assert.equal(dock.style.getPropertyValue("position"), "fixed");
    assert.equal(dock.style.getPropertyValue("left"), "16px", "the pane anchors left");
    assert.equal(dock.style.getPropertyValue("right"), "", "the pane is no corner popover");
    assert.equal(dock.style.getPropertyValue("top"), "56px", "it starts under the top bar");
    assert.equal(dock.style.getPropertyValue("bottom"), "16px", "and runs the full height");
    assert.equal(dock.style.getPropertyValue("width"), "min(420px, 92vw)");
    // The edge is inline for the same reason the anchor is: with the sheet 404
    // the pane still has to read as a column, not a frameless list of files.
    assert.equal(
      dock.style.getPropertyValue("border"),
      "1px solid var(--border-color, rgba(255, 255, 255, 0.18))",
      "the pane keeps a readable edge with no sheet at all",
    );
    assert.equal(dock.style.getPropertyValue("border-radius"), "8px", "rounded like the sheet");
    assert.equal(
      dock.style.getPropertyValue("box-shadow"),
      "0 8px 28px rgba(0, 0, 0, 0.45)",
      "and lifted off the canvas like the sheet",
    );
    // The sheet carries the same geometry for everything the inline copy drops.
    const rule = fallbackCssRule();
    assert.match(rule, /left:\s*16px/, `.ez-out-fallback must anchor left: ${rule}`);
    assert.match(rule, /top:\s*56px/, "the sheet starts the column under the top bar");
    assert.match(rule, /bottom:\s*16px/, "the sheet runs it the full height");
    assert.match(rule, /width:\s*min\(420px,\s*92vw\)/, "the sheet matches the inline width");
    assert.doesNotMatch(rule, /(^|[\s;])right:/m, "the sheet anchors it left only");
    assert.doesNotMatch(rule, /max-height/, "the anchors set the height, so no cap fights them");
    // Both copies must spell the edge the same way, or a sheet that finally
    // loads repaints the border out from under the operator.
    for (const prop of ["border", "border-radius", "box-shadow"]) {
      const declared = rule.match(new RegExp("(?:^|[\\s;])" + prop + ":\\s*([^;]+);", "m"));
      assert.ok(declared, `.ez-out-fallback must declare ${prop}: ${rule}`);
      assert.equal(
        dock.style.getPropertyValue(prop),
        declared[1].trim(),
        `the inline ${prop} must match the sheet`,
      );
    }
  });

  test("the tab taking over takes the docked panel down", async () => {
    installDom();
    stubFetch();
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = {};
    await ext.setup();
    assert.ok(fallbackDock(), "the explorer docks while there is no tab");
    // The frontend hands the tab a host after the fact: two live panes means
    // two selections and one Queue listener that only feeds the last mount.
    const tabs = [];
    app.extensionManager = { registerSidebarTab: (tab) => tabs.push(tab) };
    await ext.setup();
    assert.equal(tabs.length, 1, "the tab registers on the second pass");
    const el = makeElement("div");
    tabs[0].render(el);
    await settle();
    assert.ok(el.classList.contains("ez-out"), "the tab host carries the live panel");
    assert.ok(el.querySelector(".ez-out-toolbar"), "the tab pane built its chrome");
    assert.equal(fallbackDock(), null, "the dock comes down before the tab mounts");
    assert.equal(
      globalThis.document.body.querySelectorAll(".ez-out").length,
      0,
      "no docked copy of the pane is left in the page beside the tab",
    );
  });

  test("a dock that cannot attach does not claim it docked", async () => {
    installDom();
    stubFetch();
    const warnings = [];
    const toasts = [];
    const warn = console.warn;
    console.warn = (...args) => warnings.push(args.map(String).join(" "));
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = { toast: { addToast: (t) => toasts.push(t) } };
    const body = globalThis.document.body;
    const realAppend = body.appendChild;
    body.appendChild = () => {
      throw new Error("the page refused the dock");
    };
    try {
      await ext.setup();
    } finally {
      body.appendChild = realAppend;
      console.warn = warn;
    }
    assert.equal(fallbackDock(), null, "a dock that never attached is not in the page");
    assert.ok(
      warnings.some((w) => /ez_outputs/.test(w) && /the page refused the dock/.test(w)),
      `the dock failure itself must reach the console, got: ${warnings.join(" | ")}`,
    );
    assert.ok(
      toasts.every((t) => !/Docked the panel instead/.test(String(t.detail))),
      `no toast may promise a pane that is not there: ${toasts.map((t) => t.detail).join(" | ")}`,
    );
    await ext.setup();
    assert.ok(fallbackDock(), "a refused dock does not block the next attempt");
  });

  test("a harness with no window still reaches the fallback", async () => {
    installDom();
    stubFetch();
    const warnings = [];
    const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
    app.extensionManager = {};
    const warn = console.warn;
    console.warn = (...args) => warnings.push(args.map(String).join(" "));
    const windowSlot = Object.getOwnPropertyDescriptor(globalThis, "window");
    // A thenable vueAppReady as well, so the windowless run crosses both waits
    // the setup makes, not just the one between registration attempts.
    app.vueAppReady = Promise.resolve();
    try {
      // notifyOperator already treats a windowless host as possible; the two
      // waits have to read their timer the same way or setup() dies first.
      globalThis.window = undefined;
      await assert.doesNotReject(ext.setup(), "no window must not reject setup()");
    } finally {
      if (windowSlot) {
        Object.defineProperty(globalThis, "window", windowSlot);
      }
      app.vueAppReady = undefined;
      console.warn = warn;
    }
    assert.ok(
      warnings.some((w) => /ez_outputs/.test(w) && /registerSidebarTab/.test(w)),
      `the missing API must still be named, got: ${warnings.join(" | ")}`,
    );
    assert.ok(fallbackDock(), "the fallback is still reached without a window");
  });
});

describe("ez_outputs layout", () => {
  test("pins chrome around one scrolling pane", async () => {
    const { el } = await mountOutputs();
    assert.ok(el.querySelector(".ez-out-head"), "header");
    assert.ok(el.querySelector(".ez-out-toolbar"), "toolbar");
    assert.ok(el.querySelector(".ez-out-body"), "body row");
    const body = el.querySelector(".ez-out-body");
    assert.ok(body.querySelector(".ez-out-tree"), "folder rail inside body");
    assert.ok(body.querySelector(".ez-out-scroll"), "scroll pane inside body");
    assert.equal(
      el.children.indexOf(el.querySelector(".ez-out-status")),
      el.children.length - 3,
      "footer sits above the two dialogs",
    );
  });

  test("publishes the width tier it measured", async () => {
    assert.equal((await mountOutputs({ width: 320 })).el.dataset.tier, "compact");
    assert.equal((await mountOutputs({ width: 460 })).el.dataset.tier, "cozy");
    assert.equal((await mountOutputs({ width: 800 })).el.dataset.tier, "wide");
  });

  test("the status footer is a live region", async () => {
    const { el } = await mountOutputs();
    const status = el.querySelector(".ez-out-status");
    assert.equal(status.getAttribute("role"), "status");
    assert.equal(status.getAttribute("aria-live"), "polite");
  });

  test("breadcrumb, summary, and shortcut trigger are in the header", async () => {
    const { el } = await mountOutputs();
    const head = el.querySelector(".ez-out-head");
    assert.ok(head.querySelector(".ez-out-crumb"));
    assert.ok(head.querySelector(".ez-out-summary"));
    assert.ok(button(el, "Shortcuts"));
  });
});

describe("ez_outputs first page", () => {
  test("asks for the first page only", async () => {
    const { urls } = await mountOutputs();
    assert.match(urls[0], /\/ez_outputs\/list/);
    assert.match(urls[0], /limit=200/);
    assert.match(urls[0], /kind=all/);
  });

  test("shows skeletons while the page is in flight", async () => {
    const { el, release } = await mountOutputs({ defer: true });
    assert.equal(el.querySelectorAll(".ez-out-skeleton").length, 1);
    assert.ok(el.querySelectorAll(".ez-out-skeleton-card").length > 0);
    release();
    await settle();
    assert.equal(el.querySelectorAll(".ez-out-skeleton").length, 0);
    assert.equal(el.querySelectorAll(".ez-out-grid").length, 1);
  });

  test("renders one accessible card per file", async () => {
    const { el } = await mountOutputs({ items: makeRows(6) });
    const tiles = el.querySelectorAll(".ez-out-card");
    assert.equal(tiles.length, 6);
    tiles.forEach((tile) => {
      assert.equal(tile.getAttribute("role"), "gridcell");
      const box = tile.querySelector("input[type=\"checkbox\"]");
      assert.equal(box.type, "checkbox");
      assert.match(box.getAttribute("aria-label"), /Select /);
    });
    assert.match(el.querySelector(".ez-out-grid").getAttribute("aria-label"), /6 tiles/);
  });

  test("a clipped page grows on Load more", async () => {
    const { el, urls } = await mountOutputs({ items: makeRows(20), truncated: true });
    const more = el.querySelector(".ez-out-load-more");
    assert.ok(more, "load more button");
    more.click();
    await settle();
    assert.equal(urls.length, 2);
    assert.match(urls[1], /limit=400/);
  });

  test("list view shows sortable columns and grid hides them", async () => {
    const { el } = await mountOutputs({ items: makeRows(4) });
    assert.equal(el.querySelector(".ez-out-listhead"), null, "no header in grid view");
    key(el, "l");
    assert.equal(el.querySelectorAll(".ez-out-row-item").length, 4);
    const cols = el.querySelectorAll(".ez-out-col");
    assert.equal(cols.length, 3);
    cols.forEach((col) => assert.ok(col.hasAttribute("aria-sort")));
    key(el, "g");
    assert.equal(el.querySelectorAll(".ez-out-card").length, 4);
  });
});

describe("ez_outputs folders", () => {
  test("the rail lists every folder with a count", async () => {
    const { el } = await mountOutputs({ items: makeRows(9) });
    const items = el.querySelectorAll(".ez-out-tree-item");
    const labels = items.map((n) => n.querySelector(".ez-out-tree-label").textContent);
    assert.deepEqual(labels, ["All files", "root", "film"]);
    items.forEach((item) =>
      assert.match(item.querySelector(".ez-out-tree-count").textContent, /^\d+$/),
    );
  });

  test("picking a folder filters and remembers it", async () => {
    const { el } = await mountOutputs({ items: makeRows(9) });
    const film = el
      .querySelectorAll(".ez-out-tree-item")
      .find((n) => n.querySelector(".ez-out-tree-label").textContent === "film");
    film.click();
    assert.equal(localStorage.getItem("ez-comfy.outputs.folder"), "film");
    assert.equal(el.querySelectorAll(".ez-out-card").length, 3);
    assert.match(el.querySelector(".ez-out-crumb").textContent, /film/);
  });

  test("active filters become removable pills", async () => {
    const { el } = await mountOutputs({ items: makeRows(6) });
    assert.equal(el.querySelector(".ez-out-active").hasAttribute("hidden"), true);
    button(el, "Stills").click();
    await settle();
    const pills = el.querySelectorAll(".ez-out-pill");
    assert.equal(pills.length, 1);
    assert.match(pills[0].textContent, /Type: Still/);
  });
});

describe("ez_outputs selection", () => {
  test("click selects one file and owns the only tab stop", async () => {
    const { el } = await mountOutputs({ items: makeRows(5) });
    const tiles = el.querySelectorAll(".ez-out-card");
    tiles[1].click();
    const stops = el.querySelectorAll("[data-rel]").filter((n) => n.tabIndex === 0);
    assert.equal(stops.length, 1);
    assert.equal(stops[0], tiles[1]);
    assert.equal(tiles[1].getAttribute("aria-selected"), "true");
  });

  test("shift and arrow extends the selection instead of replacing it", async () => {
    const { el } = await mountOutputs({ items: makeRows(6) });
    const tiles = el.querySelectorAll(".ez-out-card");
    tiles[0].click();
    key(el, "ArrowRight");
    key(el, "ArrowRight", { shiftKey: true });
    key(el, "ArrowRight", { shiftKey: true });
    const chosen = el.querySelectorAll("[aria-selected=\"true\"]").length;
    assert.ok(chosen >= 3, `expected a growing range, got ${chosen}`);
  });

  test("selection survives a kind, folder, and view change", async () => {
    const { el } = await mountOutputs({ items: makeRows(9) });
    const tiles = el.querySelectorAll(".ez-out-card");
    tiles[0].click();
    tiles[3].dispatch("click", { ctrlKey: true });
    key(el, "l");
    key(el, "g");
    assert.equal(el.querySelectorAll("[aria-selected=\"true\"]").length, 2);
    assert.equal(el.querySelector(".ez-out-bulk-count").textContent, "2 files selected");
  });

  test("Select all takes the visible files and opens the bulk bar", async () => {
    const { el } = await mountOutputs({ items: makeRows(5) });
    button(el, "Select all").click();
    assert.equal(el.querySelectorAll("[aria-selected=\"true\"]").length, 5);
    assert.ok(el.querySelector(".ez-out-bulk").classList.contains("is-open"));
    assert.match(el.querySelector(".ez-out-bulk-count").textContent, /5 files selected/);
  });
});

describe("ez_outputs keyboard", () => {
  test("slash jumps to the filter box", async () => {
    const { el, doc } = await mountOutputs();
    doc.activeElement = null;
    key(el, "/");
    assert.equal(doc.activeElement, el.querySelector(".ez-out-search"));
  });

  test("? opens the shortcut sheet and Escape closes it", async () => {
    const { el } = await mountOutputs();
    key(el, "?");
    const help = el.querySelector(".ez-out-help");
    assert.equal(help.getAttribute("role"), "dialog");
    assert.ok(help.classList.contains("is-open"));
    assert.ok(help.querySelectorAll(".ez-out-kbd").length >= 10);
    key(el, "Escape");
    assert.ok(!help.classList.contains("is-open"));
  });

  test("g and l switch the view and persist it", async () => {
    const { el } = await mountOutputs({ items: makeRows(3) });
    key(el, "l");
    assert.equal(localStorage.getItem("ez-comfy.outputs.view"), "list");
    key(el, "g");
    assert.equal(localStorage.getItem("ez-comfy.outputs.view"), "grid");
  });

  test("Home and End jump to the ends", async () => {
    const { el } = await mountOutputs({ items: makeRows(6) });
    key(el, "End");
    const stops = el.querySelectorAll("[data-rel]").filter((n) => n.tabIndex === 0);
    assert.equal(stops[0], el.querySelectorAll(".ez-out-card")[5]);
    key(el, "Home");
    const back = el.querySelectorAll("[data-rel]").filter((n) => n.tabIndex === 0);
    assert.equal(back[0], el.querySelectorAll(".ez-out-card")[0]);
  });

  test("Escape clears the selection before it clears filters", async () => {
    const { el } = await mountOutputs({ items: makeRows(4) });
    el.querySelectorAll(".ez-out-card")[0].click();
    key(el, "Escape");
    assert.equal(el.querySelectorAll("[aria-selected=\"true\"]").length, 0);
    assert.ok(button(el, "Stills"), "filters survive while nothing is selected");
  });

  test("a keystroke inside the filter box is left alone", async () => {
    const { el } = await mountOutputs({ items: makeRows(3) });
    const search = el.querySelector(".ez-out-search");
    search.dispatch("keydown", { key: "g" });
    assert.equal(el.querySelectorAll(".ez-out-row-item").length, 0, "view did not flip");
  });
});

describe("ez_outputs density", () => {
  test("auto is the default and follows the tier", async () => {
    const { el } = await mountOutputs({ width: 800 });
    assert.match(el.style.getPropertyValue("--ez-out-thumb"), /^160px$/);
    assert.equal(button(el, "Size: Auto 160") !== null, true);
  });

  test("the Size button cycles and stores the choice", async () => {
    const { el } = await mountOutputs({ width: 800 });
    const sizeBtn = el
      .walk()
      .find((n) => n.tagName === "BUTTON" && n.textContent.startsWith("Size:"));
    sizeBtn.click();
    assert.equal(localStorage.getItem("ez-comfy.outputs.thumb"), "96");
    assert.equal(el.style.getPropertyValue("--ez-out-thumb"), "96px");
    sizeBtn.click();
    assert.equal(localStorage.getItem("ez-comfy.outputs.thumb"), "128");
  });

  test("plus, minus, and zero adjust and reset the density", async () => {
    const { el } = await mountOutputs({ width: 800 });
    key(el, "-");
    assert.equal(el.style.getPropertyValue("--ez-out-thumb"), "152px");
    key(el, "0");
    assert.equal(localStorage.getItem("ez-comfy.outputs.thumb"), "auto");
    assert.equal(el.style.getPropertyValue("--ez-out-thumb"), "160px");
  });
});

describe("ez_outputs preview", () => {
  test("double click opens a modal preview and moves focus in", async () => {
    const { el, doc } = await mountOutputs({ items: makeRows(3) });
    el.querySelectorAll(".ez-out-card")[0].dispatch("dblclick", {});
    const lightbox = el.querySelector(".ez-out-lightbox");
    assert.ok(lightbox.classList.contains("is-open"));
    assert.equal(lightbox.getAttribute("role"), "dialog");
    assert.equal(lightbox.getAttribute("aria-modal"), "true");
    assert.ok(lightbox.contains(doc.activeElement), "focus is inside the dialog");
  });

  test("Tab stays inside the preview and Escape restores focus", async () => {
    const { el, doc } = await mountOutputs({ items: makeRows(3) });
    const card = el.querySelectorAll(".ez-out-card")[1];
    card.dispatch("dblclick", {});
    const lightbox = el.querySelector(".ez-out-lightbox");
    key(el, "Tab");
    assert.ok(lightbox.contains(doc.activeElement), "tab is trapped");
    key(el, "Tab", { shiftKey: true });
    assert.ok(lightbox.contains(doc.activeElement), "shift-tab is trapped");
    key(el, "Escape");
    assert.ok(!lightbox.classList.contains("is-open"));
    assert.equal(doc.activeElement, card, "focus returned to the card");
  });

  test("arrows step through the preview", async () => {
    const { el } = await mountOutputs({ items: makeRows(3) });
    el.querySelectorAll(".ez-out-card")[0].dispatch("dblclick", {});
    const first = el.querySelector(".ez-out-lightbox-title").textContent;
    key(el, "ArrowRight");
    const second = el.querySelector(".ez-out-lightbox-title").textContent;
    assert.notEqual(first, second);
  });
});

describe("ez_outputs states", () => {
  test("a failed list drops stale rows and offers Retry", async () => {
    const { el, urls } = await mountOutputs({ items: makeRows(4) });
    assert.equal(cards(el).length, 4);
    globalThis.fetch = async (url) => {
      urls.push(String(url));
      return {
        ok: false,
        status: 500,
        statusText: "boom",
        json: async () => ({ error: "outputs exploded" }),
      };
    };
    button(el, "Refresh").click();
    await settle();
    assert.equal(cards(el).length, 0, "no stale rows");
    const fail = el.querySelector(".ez-out-fail");
    assert.ok(fail, "failure pane");
    assert.match(fail.textContent, /Retry/);
    assert.match(fail.textContent, /Report this problem/);
  });

  test("no files and filtered-nothing read differently", async () => {
    const empty = await mountOutputs({ items: [] });
    assert.equal(empty.el.querySelector(".ez-out-empty").dataset.variant, "nofiles");
    assert.match(empty.el.querySelector(".ez-out-empty").textContent, /History does not/);

    const filtered = await mountOutputs({ items: [] });
    button(filtered.el, "Video").click();
    await settle();
    const pane = filtered.el.querySelector(".ez-out-empty");
    assert.equal(pane.dataset.variant, "filtered");
    assert.match(pane.textContent, /No files match/);
    const clear = button(filtered.el, "Clear filters");
    assert.ok(clear, "clear affordance");
    clear.click();
    await settle();
    assert.equal(
      filtered.el.querySelector(".ez-out-empty").dataset.variant,
      "nofiles",
      "filters were reset",
    );
  });

  test("copy paths still reports when the clipboard is blocked", async () => {
    const { el } = await mountOutputs({ items: makeRows(2) });
    el.querySelectorAll(".ez-out-card")[0].click();
    button(el, "Copy paths").click();
    await settle();
    assert.match(el.querySelector(".ez-out-status").textContent, /[Cc]lipboard/);
  });

  test("the details preference tightens the card meta", async () => {
    const { el } = await mountOutputs({ items: makeRows(2) });
    button(el, "More").click();
    button(el, "Show details").click();
    assert.equal(localStorage.getItem("ez-comfy.outputs.meta"), "off");
    assert.ok(el.querySelector(".ez-out-card-meta.is-compact"));
  });

  test("the handoff reads the issues URL the core publishes", async () => {
    // A core with no openReport is the degraded core: the explorer still hands
    // off, and it hands off to the URL the core names rather than a copy.
    globalThis.EzFeedback = { ISSUES_NEW: "https://github.com/example/renamed/issues/new" };
    const opened = [];
    const original = globalThis.open;
    try {
      const { el } = await mountOutputs({ items: makeRows(2) });
      // installDom() parks its own open stub, so the capture goes on afterwards.
      globalThis.open = (url) => {
        opened.push(String(url));
        return null;
      };
      button(el, "Report a problem").click();
      await settle();

      assert.equal(opened.length, 1, "one handoff opened");
      assert.ok(
        opened[0].startsWith("https://github.com/example/renamed/issues/new?"),
        `handoff used ${opened[0]}`,
      );
      assert.ok(opened[0].includes("labels=bug"), opened[0]);
    } finally {
      globalThis.open = original;
      globalThis.EzFeedback = undefined;
    }
  });
});

/**
 * Rows that carry server-probed detail lines: three takes of one plate, a
 * still with its producing prompt, and a song master with its album tags.
 * @returns {Array<object>} Catalog-shaped rows.
 */
function detailRows() {
  const takes = [1, 2, 3].map((n) => ({
    rel: `film/ez_breakwater_b12_s1_ltx_video_${String(n).padStart(5, "0")}_.mp4`,
    name: `ez_breakwater_b12_s1_ltx_video_${String(n).padStart(5, "0")}_.mp4`,
    kind: "video",
    size: 4096,
    mtime: 1700000000 + n,
    suffix: ".mp4",
    parent: "film",
    lines: ["1280 x 720", "5.0 s at 24 fps", "silent - no audio track"],
  }));
  return [
    ...takes,
    {
      rel: "ez_still_hero_00001_.png",
      name: "ez_still_hero_00001_.png",
      kind: "image",
      size: 2048,
      mtime: 1700000010,
      suffix: ".png",
      parent: "",
      lines: ["1024 x 768", "seed 4611686018427387904", '"a lighthouse at dawn"'],
    },
    {
      rel: "albums/Beatwater/Drift/01 - Drift.mp3",
      name: "01 - Drift.mp3",
      kind: "audio",
      size: 8192,
      mtime: 1700000009,
      suffix: ".mp3",
      parent: "albums/Beatwater/Drift",
      lines: ["3:02", "44.1 kHz", "Beatwater - Drift - Drift"],
    },
  ];
}

/**
 * The rendered card or row for one rel.
 * @param {object} el Panel root.
 * @param {string} rel Relative path.
 * @returns {object} The item element.
 */
function cardFor(el, rel) {
  const found = el
    .querySelectorAll(".ez-out-card, .ez-out-row-item, .ez-out-take")
    .find((node) => node.dataset.rel === rel);
  assert.ok(found, `no pane item rendered for ${rel}`);
  return found;
}

describe("ez_outputs results that fit the output type", () => {
  test("the header names the absolute output root once", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    const roots = el.querySelectorAll(".ez-out-root");
    assert.equal(roots.length, 1, "the root is printed once, not per card");
    assert.equal(roots[0].textContent.trim(), "Files in /outputs");
    assert.equal(roots[0].title, "/outputs");
  });

  test("a card renders a human title and keeps the slug in the facts line", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    const card = cardFor(el, "ez_still_hero_00001_.png");
    const title = card.querySelector(".ez-out-name").textContent.trim();
    assert.equal(title, "Still Hero");
    assert.equal(card.querySelectorAll(".ez-out-take-label").length, 1);
    assert.equal(card.querySelector(".ez-out-take-label").textContent.trim(), "take 1");
    assert.match(card.querySelector(".ez-out-sub").textContent, /ez_still_hero_00001_\.png/);
  });

  test("a card renders the probed lines for still, video, and audio", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    assert.deepEqual(
      cardFor(el, "ez_still_hero_00001_.png")
        .querySelectorAll(".ez-out-line")
        .map((node) => node.textContent.trim()),
      ["1024 x 768", "seed 4611686018427387904", '"a lighthouse at dawn"'],
    );
    assert.deepEqual(
      cardFor(el, "albums/Beatwater/Drift/01 - Drift.mp3")
        .querySelectorAll(".ez-out-line")
        .map((node) => node.textContent.trim()),
      ["3:02", "44.1 kHz", "Beatwater - Drift - Drift"],
    );
  });

  test("N takes of one plate render as one card carrying N files", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    const tiles = el.querySelectorAll(".ez-out-card");
    assert.equal(tiles.length, 3, "three takes collapse into one batch card");
    const batch = tiles.find((node) => node.classList.contains("ez-out-group"));
    assert.ok(batch, "the takes render as a batch card");
    assert.equal(batch.querySelector(".ez-out-batch").textContent.trim(), "3 files");
    assert.equal(batch.querySelector(".ez-out-name").textContent.trim(), "Breakwater B12 S1 Ltx Video");
    const takes = batch.querySelectorAll(".ez-out-take");
    assert.deepEqual(
      takes.map((node) => node.querySelector(".ez-out-take-name").textContent.trim()),
      ["take 3", "take 2", "take 1"],
    );
    assert.deepEqual(
      takes.map((node) => node.getAttribute("data-rel")),
      [
        "film/ez_breakwater_b12_s1_ltx_video_00003_.mp4",
        "film/ez_breakwater_b12_s1_ltx_video_00002_.mp4",
        "film/ez_breakwater_b12_s1_ltx_video_00001_.mp4",
      ],
    );
  });

  test("the batch checkbox selects every take it stands for", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    const batch = el
      .querySelectorAll(".ez-out-card")
      .find((node) => node.classList.contains("ez-out-group"));
    batch.querySelector("input[type=\"checkbox\"]").click();
    assert.equal(el.querySelector(".ez-out-bulk-count").textContent, "3 files selected");
    assert.equal(batch.getAttribute("aria-selected"), "true");
    batch.querySelector("input[type=\"checkbox\"]").click();
    assert.equal(el.querySelector(".ez-out-bulk-count").textContent, "0 files selected");
    assert.equal(batch.getAttribute("aria-selected"), "false");
  });

  test("one take inside a batch selects alone and keeps one tab stop", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    const take = cardFor(el, "film/ez_breakwater_b12_s1_ltx_video_00002_.mp4");
    take.click();
    assert.equal(el.querySelector(".ez-out-bulk-count").textContent, "1 file selected");
    const stops = el.querySelectorAll("[data-rel]").filter((node) => node.tabIndex === 0);
    assert.equal(stops.length, 1, "the cursor stays a single tab stop");
    assert.equal(stops[0], take);
  });

  test("copy path copies the file under the reported output root", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    key(el, "l");
    const written = [];
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      writable: true,
      value: { clipboard: { writeText: async (text) => written.push(text) } },
    });
    const row = cardFor(el, "ez_still_hero_00001_.png");
    row
      .querySelectorAll("button")
      .find((node) => node.textContent.trim() === "Copy path")
      .click();
    await settle();
    assert.deepEqual(written, ["/outputs/ez_still_hero_00001_.png"]);
    assert.match(el.querySelector(".ez-out-status").textContent, /Copied 1 path/);
  });

  test("one Copy to input reads the single-rel reply the route answers with", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    /** @type {Array<{url: string, body: string}>} */
    const posts = [];
    globalThis.fetch = async (url, init) => {
      posts.push({ url: String(url), body: String((init && init.body) || "") });
      // The single-rel route answers {ok, name, rel} with no `copied` array,
      // and `rel` is the name it wrote rather than the source.
      return {
        ok: true,
        status: 200,
        json: async () => ({
          ok: true,
          name: "ez_still_hero_00001_-2.png",
          rel: "ez_still_hero_00001_-2.png",
        }),
      };
    };
    cardFor(el, "ez_still_hero_00001_.png").click();
    await settle();
    el.querySelectorAll("button")
      .find((node) => node.textContent.trim() === "Copy to input")
      .click();
    await settle();
    assert.equal(posts.length, 1, "one selected file posts one request");
    assert.equal(posts[0].url, "/ez_outputs/to-input");
    // One rel goes out in the single form, which is the reply shape under test.
    assert.match(posts[0].body, /"rel":"ez_still_hero_00001_\.png"/);
    const status = el.querySelector(".ez-out-status").textContent;
    // The single-rel reply has no `copied` array, so the pane must read `name`:
    // that is also the value it hands the LoadImage widget.
    assert.equal(status, "Copied ez_still_hero_00001_-2.png to input");
  });

  test("a bulk Copy to input counts the rows the route staged", async () => {
    const { el } = await mountOutputs({ items: detailRows() });
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({
        ok: true,
        copied: [
          { rel: "ez_still_hero_00001_.png", name: "ez_still_hero_00001_.png" },
          { rel: "ez_still_hero_00002_.png", name: "ez_still_hero_00002_-2.png" },
        ],
        errors: [],
      }),
    });
    cardFor(el, "ez_still_hero_00001_.png").click();
    await settle();
    el.querySelectorAll("button")
      .find((node) => node.textContent.trim() === "Copy to input")
      .click();
    await settle();
    assert.match(
      el.querySelector(".ez-out-status").textContent,
      /Copied 2 to input/,
    );
  });

  test("a row with no probed lines still renders without them", async () => {
    const { el } = await mountOutputs({ items: makeRows(3) });
    assert.equal(el.querySelectorAll(".ez-out-line").length, 0);
    assert.equal(el.querySelectorAll(".ez-out-card").length, 3);
  });
});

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
 * A graph carrying the event hooks the panel listens on and nothing else, the
 * same shape tests/js/harness.mjs builds: no removeEventListener, so a torn
 * down mount can only be kept down by the watchers flag.
 * @returns {object} A graph-shaped object.
 */
function makeEventGraph() {
  const listeners = new Map();
  return {
    addEventListener(type, fn) {
      if (!listeners.has(type)) {
        listeners.set(type, []);
      }
      listeners.get(type).push(fn);
    },
    dispatchEvent(event) {
      for (const fn of listeners.get(event.type) || []) {
        fn(event);
      }
    },
  };
}

/**
 * An app.api carrying the two listener methods mount() uses, plus the count
 * and the dispatch the Queue assertions read. Unlike makeEventGraph() this one
 * has removeEventListener, because the listener has to come back off it.
 * @returns {object} A bus-shaped object.
 */
function makeEventBus() {
  const listeners = new Map();
  return {
    addEventListener(type, fn) {
      if (!listeners.has(type)) {
        listeners.set(type, []);
      }
      listeners.get(type).push(fn);
    },
    removeEventListener(type, fn) {
      const list = listeners.get(type) || [];
      const at = list.indexOf(fn);
      if (at >= 0) {
        list.splice(at, 1);
      }
    },
    dispatchEvent(event) {
      for (const fn of listeners.get(event.type) || []) {
        fn(event);
      }
    },
    count(type) {
      return (listeners.get(type) || []).length;
    },
  };
}

/**
 * Mount the extension with the App Mode mount live.
 * @param {object} [opts] Options.
 * @param {boolean} [opts.host] Install the widget host before setup runs.
 * @param {boolean} [opts.graph] Hang a graph the extension can listen on.
 * @param {boolean} [opts.tab] Give the frontend a sidebar registry.
 * @param {boolean} [opts.api] Hang an app.api the mount can register on.
 * @returns {Promise<object>} `{ext, app, doc, host, tabs, bus}`.
 */
async function mountAppMode(opts = {}) {
  const { host = false, graph = false, tab = true, api = false } = opts;
  installDom();
  stubFetch();
  const doc = globalThis.document;
  const widgets = host ? addAppHost(doc) : null;
  const { ext, app } = await loadExtension(PANEL_JS, "ez.outputs");
  if (graph) {
    app.graph = makeEventGraph();
  }
  // The stub app outlives the test that filled it, so the bus is set on every
  // pass rather than only when one asks for it.
  const bus = makeEventBus();
  app.api = api ? bus : undefined;
  const tabs = [];
  app.extensionManager = tab ? { registerSidebarTab: (t) => tabs.push(t) } : {};
  await ext.setup();
  return { ext, app, doc, host: widgets, tabs, bus };
}

/**
 * Count the elements one class names in the page.
 * @param {object} doc The fake document.
 * @param {string} cls Class name.
 * @returns {number} How many are in the page.
 */
function countClass(doc, cls) {
  return doc.querySelectorAll("." + cls).length;
}

describe("ez_outputs App Mode", () => {
  test("graph mode keeps the rail and gets no launcher", async () => {
    const { doc } = await mountAppMode();
    // The sidebar tab is the way in here, so a second one beside it is noise.
    assert.equal(doc.getElementById("ez-out-app-launch"), null);
    assert.equal(doc.getElementById("ez-out-app-pane"), null);
    assert.equal(countClass(doc, "ez-out-app-launch"), 0);
    assert.equal(countClass(doc, "ez-out-app-pane"), 0);
  });

  test("the launcher reaches the page once the widget host is there", async () => {
    const { doc, host } = await mountAppMode({ host: true });
    const launcher = doc.getElementById("ez-out-app-launch");
    assert.ok(launcher, "with the rail gone, the panel still has a way in");
    assert.equal(launcher.parentElement, doc.body, "the launcher is a page-level element");
    assert.equal(launcher.style.getPropertyValue("position"), "fixed");
    const button = launcher.querySelector("button");
    assert.ok(button, "the launcher carries one button");
    assert.match(button.textContent.trim(), /Outputs/, "the button names the panel");
    assert.equal(button.getAttribute("aria-expanded"), "false", "the pane starts closed");
    const pane = doc.getElementById("ez-out-app-pane");
    assert.equal(pane.parentElement, host, "and the pane arrives inside the host");
    // In the host the pane is part of the form, so the placement it carries is
    // static and it anchors nothing of its own.
    assert.equal(pane.style.getPropertyValue("position"), "static", "static in the host");
    assert.equal(pane.style.getPropertyValue("left"), "", "the pane anchors nothing");
    assert.equal(pane.style.getPropertyValue("top"), "", "and is not pinned under a bar");
  });

  test("the pane starts closed and the launcher button toggles it", async () => {
    const { doc } = await mountAppMode({ host: true });
    const pane = doc.getElementById("ez-out-app-pane");
    const button = doc.getElementById("ez-out-app-launch").querySelector("button");
    assert.equal(pane.hasAttribute("hidden"), true, "closed by default");
    assert.equal(pane.children.length, 0, "a closed pane has not been filled yet");
    button.click();
    assert.equal(pane.hasAttribute("hidden"), false, "opening shows it");
    assert.ok(pane.classList.contains("is-open"));
    assert.equal(button.getAttribute("aria-expanded"), "true");
    assert.ok(pane.querySelector(".ez-out"), "filled by the mount() the tab uses");
    button.click();
    assert.equal(pane.hasAttribute("hidden"), true, "closing hides it");
    assert.ok(!pane.classList.contains("is-open"));
    assert.equal(countClass(doc, "ez-out"), 1, "closing empties nothing");
  });

  test("opening twice never leaves a second explorer", async () => {
    const { doc } = await mountAppMode({ host: true });
    const pane = doc.getElementById("ez-out-app-pane");
    const button = doc.getElementById("ez-out-app-launch").querySelector("button");
    button.click();
    await settle();
    button.click();
    button.click();
    await settle();
    assert.equal(countClass(doc, "ez-out-app-pane"), 1, "one pane in the page");
    assert.equal(pane.children.length, 1, "one body to fill");
    assert.equal(pane.querySelectorAll(".ez-out").length, 1, "one explorer inside it");
  });

  test("leaving App Mode takes the launcher and the pane back down", async () => {
    const { app, doc, host } = await mountAppMode({ host: true, graph: true });
    assert.ok(doc.getElementById("ez-out-app-launch"), "App Mode mounted it");
    doc.body.removeChild(host);
    app.graph.dispatchEvent({ type: "configured" });
    assert.equal(doc.getElementById("ez-out-app-launch"), null, "the host is gone");
    assert.equal(doc.getElementById("ez-out-app-pane"), null);
    const again = addAppHost(doc);
    app.graph.dispatchEvent({ type: "configured" });
    assert.equal(
      doc.getElementById("ez-out-app-pane").parentElement,
      again,
      "re-entry rebuilds cleanly into the new host",
    );
    assert.equal(countClass(doc, "ez-out-app-launch"), 1, "and builds exactly one launcher");
  });

  test("the graph's configured event re-evaluates the mount", async () => {
    const { app, doc } = await mountAppMode({ graph: true });
    assert.equal(doc.getElementById("ez-out-app-pane"), null, "no host yet");
    const host = addAppHost(doc);
    app.graph.dispatchEvent({ type: "configured" });
    assert.equal(doc.getElementById("ez-out-app-pane").parentElement, host, "the pane moved in");
    assert.equal(countClass(doc, "ez-out-app-launch"), 1, "and the launcher was not duplicated");
  });

  test("a body change re-evaluates the mount", async () => {
    const { doc } = await mountAppMode();
    const host = addAppHost(doc);
    fireMutations();
    assert.equal(doc.getElementById("ez-out-app-pane").parentElement, host);
  });

  test("setup twice leaves exactly one launcher and one pane", async () => {
    const { ext, doc } = await mountAppMode({ host: true });
    doc.getElementById("ez-out-app-launch").querySelector("button").click();
    await ext.setup();
    await ext.setup();
    assert.equal(countClass(doc, "ez-out-app-launch"), 1);
    assert.equal(countClass(doc, "ez-out-app-pane"), 1);
    assert.equal(countClass(doc, "ez-out"), 1, "the second setup mounted no second explorer");
    assert.equal(
      doc.getElementById("ez-out-app-launch").querySelectorAll("button").length,
      1,
      "one button, so one click handler",
    );
  });

  test("the sidebar tab registration path is untouched", async () => {
    const { doc, tabs } = await mountAppMode({ tab: true });
    assert.equal(tabs.length, 1, "the tab still registers");
    assert.equal(tabs[0].id, "ez-outputs");
    assert.equal(typeof tabs[0].render, "function");
    assert.equal(fallbackDock(), null, "a working tab needs no dock");
    assert.equal(doc.getElementById("ez-out-app-launch"), null, "graph mode, so no launcher");
  });

  test("destroy takes the launcher and the pane out of the page", async () => {
    const { app, doc, ext } = await mountAppMode({ host: true, graph: true });
    ext.destroy();
    assert.equal(doc.getElementById("ez-out-app-launch"), null);
    assert.equal(doc.getElementById("ez-out-app-pane"), null);
    // The graph offers no removeEventListener, so the watchers flag is what
    // keeps a late event from mounting the panel back.
    app.graph.dispatchEvent({ type: "configured" });
    assert.equal(doc.getElementById("ez-out-app-launch"), null, "a torn-down mount stays down");
  });

  test("destroy takes the Queue listener down with the pane", async () => {
    const { bus, doc, ext } = await mountAppMode({ host: true, graph: true, api: true });
    doc.getElementById("ez-out-app-launch").querySelector("button").click();
    await settle();
    assert.equal(bus.count("executed"), 1, "the mount hung a Queue listener");
    ext.destroy();
    // The listener hangs off app.api and not off the page, so taking the pane
    // out is not enough on its own.
    assert.equal(bus.count("executed"), 0, "destroy left the listener on a pane gone");
    const timers = watchTimers();
    try {
      bus.dispatchEvent({ type: "executed" });
      assert.deepEqual(timers.delays, [], "a queue step refreshed nothing");
    } finally {
      timers.stop();
    }
  });

  test("a queue step after destroy leaves zero launcher and zero pane", async () => {
    const { bus, doc, ext } = await mountAppMode({ host: true, graph: true, api: true });
    ext.destroy();
    bus.dispatchEvent({ type: "executed" });
    await settle();
    assert.equal(countClass(doc, "ez-out-app-launch"), 0, "zero launcher");
    assert.equal(countClass(doc, "ez-out-app-pane"), 0, "zero pane");
    assert.equal(countClass(doc, "ez-out"), 0, "and no explorer behind either");
  });

  test("a failed tab registration does not dock beside the live pane", async () => {
    const { doc } = await mountAppMode({ host: true, tab: false });
    assert.ok(doc.getElementById("ez-out-app-launch"), "App Mode gave a way in");
    assert.equal(fallbackDock(), null, "the dock must not build a second explorer");
    doc.getElementById("ez-out-app-launch").querySelector("button").click();
    await settle();
    assert.equal(countClass(doc, "ez-out"), 1, "one explorer, in the pane the launcher opens");
  });
});
