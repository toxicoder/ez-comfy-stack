/**
 * @file Client contract for the EZImageMode stills-desk extension, run under
 * `node --test`.
 *
 * LiteGraph builds a graph one node at a time inside the synchronous
 * LGraph.configure(), and it calls onNodeCreated from the middle of that
 * pass. The desk classes bindPreviewWatchers() walks can therefore still be
 * missing while the EZImageMode node is being created (and can be absent
 * from the graph for good on a plain text-to-image workflow). Binding during
 * onNodeCreated asked for classes that did not exist yet: it threw, and the
 * frontend reported the throw as "Loading aborted due to error reloading
 * workflow data" and cancelled the whole load.
 *
 * So the Mode node binds itself synchronously and defers the graph-wide walk
 * one macrotask; the graph "configured" event re-runs it. A missing class is
 * a clean no-op, and a class that shows up late still gets its watchers.
 */

import assert from "node:assert/strict";
import { mkdtemp, readFile, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { describe, test } from "node:test";
import { pathToFileURL } from "node:url";

import { app as frontendApp, getExtensions, resetFrontend } from "./ez_frontend_stub.mjs";
import {
  REPO_ROOT,
  editWidget,
  loadExtension,
  makeGraph,
  makeNode,
  makeWidget,
  widgetValue,
} from "./harness.mjs";

const MODE_JS = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_image",
  "js",
  "ez_image_mode.js",
);
const MODES_JSON = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_image",
  "js",
  "modes.json",
);

const STUDIO_LAB = "photos/image-studio";
const PREVIEW_ROUTE = "/ez_image/studio-preview";
/** Longer than the extension's 200ms preview debounce. */
const DEBOUNCE_WAIT_MS = 400;
/** Longer than the extension's 0ms deferred-bind timer. */
const DEFER_WAIT_MS = 25;

/** Make a widget callback observable without changing what it returns. */
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/**
 * Serve the pack catalog and record every preview POST.
 * Arguments:
 *   preview - payload answered for the preview route (default: failure, so
 *             nothing is written back onto the widgets under test)
 * Returns:
 *   {previewBodies, restore} - recorded request bodies and the fetch restorer.
 */
async function stubFetch(preview = { ok: false }) {
  const catalog = JSON.parse(await readFile(MODES_JSON, "utf8"));
  const previewBodies = [];
  const original = globalThis.fetch;
  globalThis.fetch = async (url, init) => {
    if (String(url).includes(PREVIEW_ROUTE)) {
      previewBodies.push(JSON.parse(init.body));
      return { ok: true, json: async () => preview };
    }
    return { ok: true, json: async () => catalog };
  };
  return { previewBodies, restore: () => { globalThis.fetch = original; } };
}

/** The stills-desk Mode node, as the seeded graph authors it. */
function makeModeNode() {
  return makeNode("EZImageMode", [
    makeWidget("category", "generate", { values: ["generate", "edit_scene"] }),
    makeWidget("mode", "Photoreal still", { values: ["Photoreal still"] }),
    makeWidget("iterate", false),
    makeWidget("run_summary", ""),
  ]);
}

/** The other classes watchWidget() walks, each with one watched widget. */
function makeFormatNode() {
  return makeNode("EZImageFormat", [
    makeWidget("format", "square"),
    makeWidget("size_mode", "preset"),
    makeWidget("look", "none"),
    makeWidget("width", 1024),
    makeWidget("height", 1024),
    makeWidget("batch_size", 1),
  ]);
}

function makeOptionalImageNode() {
  return makeNode("EZOptionalImage", [makeWidget("filename", "")]);
}

function makeEnhanceNode() {  return makeNode("EZKleinPromptEnhance", [
    makeWidget("prompt", "a fennec fox at dusk"),
    makeWidget("sample", "custom"),
    makeWidget("style", "none"),
    makeWidget("enhance", "auto"),
  ]);
}

function makeSampler() {
  return makeNode("KSampler", [
    makeWidget("seed", 42),
    makeWidget("control_after_generate", "fixed"),
    makeWidget("steps", 8),
    makeWidget("cfg", 1),
  ]);
}

function makeUnetLoader() {
  return makeNode("UNETLoader", [
    makeWidget("unet_name", "z_image_turbo_bf16.safetensors"),
  ]);
}

/**
 * Run the frontend's node-creation path for EZImageMode: beforeRegisterNodeDef
 * wraps the class, then LiteGraph calls onNodeCreated while the node is still
 * the only one of its kind the graph can see.
 */
async function createModeNode(ext, node) {
  const nodeType = { prototype: {} };
  await ext.beforeRegisterNodeDef(nodeType, { name: "EZImageMode" });
  nodeType.prototype.onNodeCreated.call(node);
}

describe("ez_image_mode graph load", () => {
  test("creating the Mode node on a half-built desk does not abort the load", async () => {
    const { restore } = await stubFetch();
    try {
      const { ext, app } = await loadExtension(MODE_JS, "ez_image.mode");
      const mode = makeModeNode();
      // Mid-configure: EZOptionalImage / EZImageFormat / the Enhance node have
      // not been created yet, so nodeByType() answers undefined for them.
      const graph = makeGraph({
        lab_rel: STUDIO_LAB,
        nodes: [mode, makeUnetLoader(), makeSampler()],
      });
      app.graph = graph;

      await createModeNode(ext, mode);

      // The Mode node binds itself inline; only the graph-wide walk waits, so
      // it can no longer ask LiteGraph for a class it has not built yet.
      assert.equal(mode._ezModeBound, true, "the Mode node binds on create");
      const sampler = graph.nodes.find((n) => n.type === "KSampler");
      const unet = graph.nodes.find((n) => n.type === "UNETLoader");
      assert.equal(sampler.widgets[0]._ezStudioWatch, undefined);
      assert.equal(unet.widgets[0]._ezStudioWatch, undefined);

      await wait(DEFER_WAIT_MS);

      assert.equal(sampler.widgets[0]._ezStudioWatch, true);
      assert.equal(unet.widgets[0]._ezStudioWatch, true);
    } finally {
      restore();
    }
  });

  test("watchers land on the classes that appear after the Mode node", async () => {
    const { previewBodies, restore } = await stubFetch();
    try {
      const { ext, app } = await loadExtension(MODE_JS, "ez_image.mode");
      const mode = makeModeNode();
      const graph = makeGraph({
        lab_rel: STUDIO_LAB,
        nodes: [
          mode,
          makeFormatNode(),
          makeOptionalImageNode(),
          makeEnhanceNode(),
          makeUnetLoader(),
          makeSampler(),
        ],
      });
      app.graph = graph;
      await ext.afterConfigureGraph();

      const optional = graph.nodes.find((n) => n.type === "EZOptionalImage");
      assert.equal(optional.widgets[0]._ezStudioWatch, true);

      const format = graph.nodes.find((n) => n.type === "EZImageFormat");
      editWidget(format, "width", 1152);
      await wait(DEBOUNCE_WAIT_MS);

      const last = previewBodies.at(-1);
      assert.equal(last.width, 1152);
      assert.equal(last.lab_rel, STUDIO_LAB);
      assert.equal(last.unet, "z_image_turbo_bf16.safetensors");
      assert.equal(last.steps, 8);
      assert.ok(
        widgetValue(mode, "run_summary").startsWith("Preview unavailable"),
        "the Mode node still reports what Queue will send",
      );
    } finally {
      restore();
    }
  });

  test("a plain text-to-image graph binds nothing and previews nothing", async () => {
    const { previewBodies, restore } = await stubFetch();
    try {
      const { ext, app } = await loadExtension(MODE_JS, "ez_image.mode");
      // The reported bare z-image workflow: no EZImageMode, no desk stamp.
      const graph = makeGraph({
        lab_rel: "photos/z-image-turbo.json",
        nodes: [makeUnetLoader(), makeSampler()],
      });
      app.graph = graph;

      await ext.afterConfigureGraph();
      await wait(DEBOUNCE_WAIT_MS);

      assert.deepEqual(previewBodies, []);
      const sampler = graph.nodes.find((n) => n.type === "KSampler");
      assert.equal(sampler.widgets[0]._ezStudioWatch, undefined);
    } finally {
      restore();
    }
  });

  test("the graph configured event binds what the create pass could not", async () => {
    const { previewBodies, restore } = await stubFetch();
    try {
      const { ext, app } = await loadExtension(MODE_JS, "ez_image.mode");
      const mode = makeModeNode();
      // No onNodeCreated here, so the deferred timer never runs: the graph
      // "configured" listener is the only thing that can bind these watchers.
      const graph = makeGraph({ lab_rel: STUDIO_LAB, nodes: [mode] });
      app.graph = graph;
      ext.setup();

      // LiteGraph returns from configure and the rest of the desk appears.
      graph.addNode(makeFormatNode());
      graph.addNode(makeSampler());
      graph.dispatchEvent({ type: "configured" });

      const format = graph.nodes.find((n) => n.type === "EZImageFormat");
      assert.equal(format.widgets[0]._ezStudioWatch, true);
      const sampler = graph.nodes.find((n) => n.type === "KSampler");
      assert.equal(sampler.widgets[0]._ezStudioWatch, true);

      editWidget(format, "width", 1152);
      await wait(DEBOUNCE_WAIT_MS);
      assert.equal(previewBodies.at(-1).width, 1152);
    } finally {
      restore();
    }
  });

  test("a class absent from the graph is skipped and binds once it lands", async () => {
    const { previewBodies, restore } = await stubFetch();
    try {
      const { ext, app } = await loadExtension(MODE_JS, "ez_image.mode");
      const mode = makeModeNode();
      // An image-studio graph with no EZKleinPromptEnhance and no
      // EZOptionalImage: watchWidget() must no-op on those two, not throw.
      const graph = makeGraph({
        lab_rel: STUDIO_LAB,
        nodes: [mode, makeFormatNode(), makeUnetLoader(), makeSampler()],
      });
      app.graph = graph;

      await ext.afterConfigureGraph();

      const format = graph.nodes.find((n) => n.type === "EZImageFormat");
      assert.equal(format.widgets[0]._ezStudioWatch, true);

      // The two classes arrive later; the next bind pass must still catch them.
      const enhance = graph.addNode(makeEnhanceNode());
      const optional = graph.addNode(makeOptionalImageNode());
      await ext.afterConfigureGraph();

      assert.equal(enhance.widgets[0]._ezStudioWatch, true);
      assert.equal(optional.widgets[0]._ezStudioWatch, true);

      const typed = "a fennec fox at dusk under a streetlamp";
      editWidget(enhance, "prompt", typed);
      await wait(DEBOUNCE_WAIT_MS);
      assert.equal(previewBodies.at(-1).prompt, typed);
    } finally {
      restore();
    }
  });
});

/**
 * The widget reads that abort a load when the node is gone.
 *
 * A production load died on `TypeError: Cannot read properties of undefined
 * (reading 'widgets')` out of a `widgetByName` helper: the optional chain sat
 * after `.widgets`, so it protected the array but not the node, and a caller
 * handed it the undefined a class the graph never built answers with. Every
 * case below drives one of those readers with the class absent from the graph,
 * or with the node itself gone, and requires the load to finish.
 *
 * The three preview/pick frontends import `api` or `ComfyWidgets`, which
 * tests/js/ez_frontend_stub.mjs does not export, so they cannot come through
 * loadExtension(): the rewritten copy fails to link. loadWithShims() applies
 * the harness's rewrite and writes those two modules into os.tmpdir(), against
 * the same shared app stub.
 */

const FORMAT_JS = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_image",
  "js",
  "ez_image_format.js",
);
const VIDEO_FORMAT_JS = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_image",
  "js",
  "ez_video_format.js",
);
const MEDIA_PICK_JS = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_image",
  "js",
  "ez_media_pick.js",
);
const PROMPT_ENHANCE_JS = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_prompt_enhance",
  "js",
  "ez_prompt_enhance.js",
);
const DUB_STATUS_JS = path.join(
  REPO_ROOT,
  "custom_nodes",
  "ez_dub",
  "js",
  "ez_dub_status.js",
);

const STUB_URL = new URL("./ez_frontend_stub.mjs", import.meta.url).href;
const shimRootPromise = mkdtemp(path.join(tmpdir(), "ez-widget-guard-"));
let shimSeq = 0;

/**
 * Write one frontend shim module into the scratch dir.
 * Arguments:
 *   name - file name under the scratch dir
 *   body - module source
 * Returns:
 *   The absolute path of the written module.
 */
async function writeShim(name, body) {
  const root = await shimRootPromise;
  const file = path.join(root, name);
  await writeFile(file, body, "utf8");
  return file;
}

/**
 * Load an extension whose frontend imports past what the stub exports.
 * Arguments:
 *   sourcePath - absolute path to the extension .js under custom_nodes/
 *   extensionName - the name it passes to app.registerExtension
 * Returns:
 *   {ext, app} - the registered extension object and the shared app stub.
 */
async function loadWithShims(sourcePath, extensionName) {
  const apiShim = await writeShim(
    "api_shim.mjs",
    `export { app } from ${JSON.stringify(STUB_URL)};\n` +
      "export const api = { apiURL: (value) => value, fetchApi: async () => ({ ok: true }) };\n",
  );
  const widgetShim = await writeShim(
    "widgets_shim.mjs",
    `export { app } from ${JSON.stringify(STUB_URL)};\n` +
      "export const ComfyWidgets = { STRING(node, name) {\n" +
      "  const widget = { name, value: \"\", options: {} };\n" +
      "  node.widgets = node.widgets || [];\n" +
      "  node.widgets.push(widget);\n" +
      "  return { widget };\n" +
      "} };\n",
  );
  /** Frontend specifier -> the module the rewritten copy imports it from. */
  const shims = {
    "../../scripts/api.js": pathToFileURL(apiShim).href,
    "../../scripts/widgets.js": pathToFileURL(widgetShim).href,
  };
  const source = await readFile(sourcePath, "utf8");
  const rewritten = source.replace(
    /(["'])\.\.\/\.\.\/scripts\/(app|api|widgets)\.js\1/g,
    (whole, quote, name) =>
      `${quote}${shims[`../../scripts/${name}.js`] || STUB_URL}${quote}`,
  );
  const root = await shimRootPromise;
  shimSeq += 1;
  const file = path.join(
    root,
    `${path.basename(sourcePath, ".js")}_under_test_${shimSeq}.mjs`,
  );
  await writeFile(file, rewritten, "utf8");
  resetFrontend();
  await import(pathToFileURL(file).href);
  const registered = getExtensions();
  const ext =
    registered.find((entry) => entry?.name === extensionName) || registered[0];
  return { ext, app: frontendApp };
}

/**
 * Wrap one node class the way the frontend does before it is registered.
 * Arguments:
 *   ext - the loaded extension
 *   className - the class name nodeData carries
 * Returns:
 *   The nodeType whose prototype hooks the extension installed.
 */
async function wrapClass(ext, className) {
  const nodeType = { prototype: {} };
  await ext.beforeRegisterNodeDef(nodeType, { name: className });
  return nodeType;
}

describe("widget reads on a node that is not there", () => {
  test("EZImageFormat binds nothing when the class is off the graph", async () => {
    const { restore } = await stubFetch();
    try {
      const { ext, app } = await loadExtension(FORMAT_JS, "ez_image.format");
      const unet = makeUnetLoader();
      // Pass one: no EZImageFormat on the graph at all, so every lookup the
      // bind pass makes answers undefined.
      app.graph = makeGraph({ nodes: [unet, makeSampler()] });
      await ext.afterConfigureGraph();
      assert.equal(unet._ezFormatBound, undefined, "the loader is left alone");

      // Pass two: the class is on the graph, its widgets are not built yet.
      const halfBuilt = makeNode("EZImageFormat", []);
      app.graph = makeGraph({ nodes: [unet, halfBuilt] });
      await ext.afterConfigureGraph();
      assert.equal(
        halfBuilt._ezFormatBound,
        true,
        "a widget-less Format node still binds itself",
      );
    } finally {
      restore();
    }
  });

  test("EZVideoFormat binds nothing when the class is off the graph", async () => {
    const { restore } = await stubFetch();
    try {
      const { ext, app } = await loadExtension(
        VIDEO_FORMAT_JS,
        "ez_image.video_format",
      );
      const unet = makeUnetLoader();
      app.graph = makeGraph({ nodes: [unet, makeSampler()] });
      await ext.afterConfigureGraph();
      assert.equal(unet._ezVideoFormatBound, undefined, "the loader is left alone");

      const halfBuilt = makeNode("EZVideoFormat", []);
      app.graph = makeGraph({ nodes: [unet, halfBuilt] });
      await ext.afterConfigureGraph();
      assert.equal(
        halfBuilt._ezVideoFormatBound,
        true,
        "a widget-less Video Format node still binds itself",
      );
    } finally {
      restore();
    }
  });

  test("EZMediaPick leaves a load class with no widget alone", async () => {
    const { ext, app } = await loadWithShims(MEDIA_PICK_JS, "ez_image.mediaPick");
    const nodeType = await wrapClass(ext, "LoadImage");
    const bare = makeNode("LoadImage", []);
    app.graph = makeGraph({ nodes: [bare] });

    assert.doesNotThrow(() => {
      nodeType.prototype.onNodeCreated.call(bare);
    }, "a picker with no widget to bind is a clean no-op");
    assert.equal(bare._ezMediaPickBound, undefined, "nothing was bound");
  });

  test("EZPromptEnhance seeds nothing when the node is gone", async () => {
    const { ext } = await loadWithShims(
      PROMPT_ENHANCE_JS,
      "ez_prompt_enhance.preview",
    );
    const nodeType = await wrapClass(ext, "EZKleinPromptEnhance");

    assert.doesNotThrow(() => {
      nodeType.prototype.onNodeCreated.call(undefined);
    }, "the create hook with no node is a no-op, not an aborted load");
  });

  test("EZDubStatus seeds nothing when the node is gone", async () => {
    const { ext } = await loadWithShims(DUB_STATUS_JS, "ez_dub.statusPreview");
    const nodeType = await wrapClass(ext, "EZDubScript");

    assert.doesNotThrow(() => {
      nodeType.prototype.onNodeCreated.call(undefined);
    }, "the create hook with no node is a no-op, not an aborted load");

    const node = makeNode("EZDubScript", []);
    nodeType.prototype.onNodeCreated.call(node);
    assert.deepEqual(
      node.widgets.map((widget) => widget.name),
      ["Turns JSON", "Dub status"],
      "a real dub node is still seeded",
    );
  });
});
