---
title: Conventions
description: The house rules for shell, Python, Docker, tests, and docs pages, with the Bazel command that enforces each one.
tags: [conventions, contributing, safety, shell, google-style]
---

# Conventions

**What's on this page**

- **Principles** - the eight rules every other section follows
- **Bazel-first workflow** - which gate to run after which edit
- **Repo layout** - what lives where, and what is generated
- **Shell style** - Google Shell Style Guide, plus the five documented deviations
- **Docker** - the layer cache contract and the compose policy
- **Testing** - TDD, the 100% coverage gate, and the shell function inventory
- **Branches** - branch from `main`, land with a merge commit
- **Docs publish** - the docs build, the site chrome contract, and page formatting
- **Related** - the pages that expand each of these

**What this enables**

- **Writing** a contribution that passes review the first time
- **Matching** the shell style reviewers expect on remote DGX Spark hosts
- **Keeping** first-party Python annotated, documented, and fully covered
- **Building** Fumadocs pages operators can **scan**, not only search

This is the second page in Contribute, after [Contributing](contribute/contributing.md) and
before [How we land changes](learn/merges.md). Read [Contributing](contribute/contributing.md)
first if you have not opened a PR here; it is the short checklist, and this page is the reasoning
behind it.

Open this page when a reviewer or a gate asks you to change something and you want the rule
behind it. Each section names the gate that enforces it, so you fix the cause rather than the
symptom. Scan the tables: the left column is the area or the file, the right column is the rule
and the command that checks it.

## Principles

Every rule below traces back to one of these eight.

| Principle | Meaning |
| --- | --- |
| Stability first | SSH stays usable under load |
| Explicit resources | Docker mem limits always set |
| No auto-start | `restart: "no"` |
| Hermetic tests | BATS/pytest/Pyright/mypy without real Spark |
| Docs as code | Fumadocs pages with required sections |
| Keep it small | No K8s/Ansible/dashboard/NCCL |
| Bazel-first | `bazelisk run //:validate`; Makefile is a shim |
| Style as gate | ShellCheck + shfmt + Pyright (Pylance) + mypy + `tsc --checkJs` on every change |

## Bazel-first workflow

Bazel is the **official** test/lint/docs entry point. The `Makefile` is a thin compatibility
shim. Run the lane that matches what you just edited; the table below maps edit to command.

```bash
bazelisk run //:validate                    # git-aware: core + docs slices
bazelisk run //:validate -- --all           # full suite before merge
bazelisk run //:fix                         # buildifier + shfmt
bazelisk test //:test-fast                  # CI core (BATS + pytest + typecheck)
bazelisk test //:lint --test_tag_filters=manual
bazelisk run //:manage -- doctor
bazelisk run //docs:docs
```

| After editing | Run |
| --- | --- |
| Any source change (before PR) | `bazelisk run //:validate` |
| `BUILD.bazel` or `.bzl` | `bazelisk run //:fix` |
| Shell structured comments | `bazelisk run //docs:docs` |

See [Building with Bazel](contribute/building-with-bazel.md). Runtime is still Docker Compose - Bazel does not add K3s, a dashboard, or NCCL.

## Repo layout

Operator CLI, shared libraries, utilities, image, graphs, and tests all live in one repo.
Generated output is called out below - never hand-edit it.

```mermaid
flowchart TB
  Root["ez-comfy-stack"]
  Root --> Manage["scripts/manage.sh<br/>operator CLI"]
  Root --> Lib["scripts/lib/*<br/>common - compose - paths - safety"]
  Root --> Util["scripts/utilities/*<br/>download-image - download-wan - download-ltx - download-limit - download-dub - concat-shots - blender-guide - blender-stills - spark-farm - blender-mcp - research-mcp - studio-mcp"]
  Root --> Docker["docker/*<br/>compose - Dockerfile - entrypoint - patch"]
  Root --> Cfg["config/resource-policy.yaml"]
  Root --> Docs["docs/ - docs-site/ Fumadocs"]
  Root --> Tests["tests/bats - tests/python"]
  Root --> Wf["workflows/_lab/<lane> shipped JSON<br/>workflows/_user local only<br/>workflows/shorts YAML"]
  Manage --> Lib
  Manage --> Util
  Manage --> Docker
```

Shipped Comfy graphs live under `workflows/_lab/<lane>/` - nine use-case lanes in
browse order (`photos`, `video`, `social`, `business`, `film`, `audio`, `3d`,
`guides`, `labs`), one definition in `tests/python/_lab_paths.py`
(`LANE_REGISTRY`). Filenames drop lane prefixes and the old `-lab-example` suffix (`photos/still-draft.json`). Nested folders under a lane are allowed. Social platform Apps nest as `_lab/social/<kind>/<stem>.json` (`social/stills/youtube-channel-icon`). Business pack Apps nest as `_lab/business/<vertical>/<stem>.json` (`business/ecommerce/pdp-on-white`). Video printers nest as `_lab/video/silent|loops|av/`; the audio-video desk that grew up in the stills lane is `video/av/talking-head`. Labs splits into `_lab/labs/assist/` (writers' room desks) and `_lab/labs/opt-in/` (model families you add on purpose); the meshes sit in `3d/`. Film JSON lives under `_lab/film/` (shot YAML stays in `workflows/shorts/`). Music catalogs nest as `_lab/audio/albums/<artist>/<album-slug>/` with numbered tracks plus `cover.json` and `album.json`. Tags carry artist/album/title; SaveAudio stem is `NN - Song Title`. Graph `id` is the file stem; `extra.lab_rel` is the unique `_lab`-relative id; `extra.workflowRendererVersion` is `Vue-corrected` (Nodes 2.0 canonical coordinates - never stamp `"Vue"`). Node `pos` is spaced for Vue widget height (`tests/python/_lab_layout.py`: `organize_stages` then estimated AABB + `NODE_GAP`, groups keep `GROUP_TITLE_INSET`; DCC and TRELLIS are not exempt). The operator **Note** is the top-left node (`LAB_X0`, `LAB_NODE_Y0`); **Check models** and **Quality** share that header row to the right; remaining nodes flow left-to-right in MODEL / INPUT / PROMPT / SETTINGS / OUTPUT columns (named SHOT / Beat / RACK groups stay named and shift as blocks under the header). `finalize_layout` is the builder contract. Do not pack to LiteGraph `size` alone. Per-graph node/parameter pages are generated (`bazelisk run //docs:generate`, encyclopedia `docs/workflow_nodes.py`) into `docs/generated/workflows/` - do not hand-edit them. Shot YAML stays in `workflows/shorts/*.shots.yaml`. `workflows/_user/` is a local convention only - live private graphs are on `${COMFY_OUTPUT_DIR}/comfy-user/default/workflows/_user/` (plus `_user/_rescued/` for explicit in-place lab Saves). `start` does not clone the shipped catalog into live `_user/`. Do not commit `_user/` contents.

## Shell style

**Primary reference:** [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html).

This project follows that guide for executables and libraries, with the **intentional deviations** below. When the guide and this page conflict, this page wins for the listed deviations only.

### Rules we follow (summary)

| Area | Rule |
| --- | --- |
| Language | Bash only for executables |
| STDERR | `log` / `warn` / `err` -> stderr; data/JSON -> stdout |
| Progress | Long jobs: start banner, TTY rewrite or periodic newline, end + elapsed. `scripts/lib/progress.sh` + `scripts/lib/operator_log.py`. `EZ_COMFY_PROGRESS=0` disables bars |
| Comments | File overview header; every library function documented |
| Function docs | Google-style **Globals / Arguments / Outputs / Returns** blocks |
| Indent | 2 spaces; no tabs (`shfmt -i 2 -ci`) |
| Control flow | `; then` / `; do` on same line as `if` / `for` / `while` |
| Tests | Prefer `[[ ... ]]`; use `-z` / `-n` for empty strings; `==` for equality |
| Command subst | `$(...)` only (never backticks) |
| Quoting | Quote expansions: `"${var}"`, `"${array[@]}"`, `"$@"` |
| Arrays | Use arrays for argument lists; expand with `"${arr[@]}"` |
| Arithmetic | `$((...))` / `((...))`; not `let` / `expr` / `$[...]` |
| Eval / aliases | Forbidden in scripts |
| Pipes to while | Prefer process substitution: `while read; do ...; done < <(cmd)` |
| Locals | `local` in functions; split `local x` / `x="$(cmd)"` when exit status of `cmd` matters |
| Constants | `UPPER_SNAKE`; prefer `readonly` when set once |
| Naming | Functions/vars `lower_snake_case`; `name()` without `function` keyword |
| Structure | Helpers grouped; multi-function scripts use `main` + source guard |
| Libraries | `scripts/lib/*.sh` - `.sh` extension, **not** executable |
| Entry scripts | `*.sh`, executable, `set -euo pipefail` |
| ShellCheck | Clean at warning level (`bazelisk test //:lint --test_tag_filters=manual`) |
| Pyright | Clean at `standard` plus the extra rules in `pyrightconfig.json` over production (`bazelisk test //tests:typecheck`); the pytest tree ratchets against `lints/pyright_tests_baseline.json` (`bazelisk test //lints:pyright_tests`) |
| mypy | Clean under `mypy.ini` (production, incl. `disallow_any_explicit`) (`bazelisk test //tests:typecheck`); the pytest tree ratchets under `mypy-tests.ini` against `lints/mypy_tests_baseline.json` (`bazelisk test //lints:mypy_tests`) |
| SUID/SGID | Forbidden |

### Intentional deviations from Google

| Google guide | This project | Why |
| --- | --- | --- |
| Shebang `#!/bin/bash` | `#!/usr/bin/env bash` | Works on macOS (Homebrew bash) and Linux Spark without assuming `/bin/bash` is modern |
| Prefer scripts \<= ~100 lines or rewrite | Modular multi-file shell ops surface | Operator tooling is intentionally Bash; split by domain (`lib/*`, utilities) |
| Function banner style only | Globals/Arguments/Outputs/Returns labels (Google fields) | Clearer API docs; optional `# @command` on CLI entrypoints for help discoverability |
| Hard 80-column lines | Prefer \<=80; soft max ~100 | Long HF repo ids and one-line JSON status payloads |
| Package functions with `::` | Flat `verb_noun` names | Single small repository |

### Function comment template

```bash
#######################################
# One-line summary of behavior.
# Longer notes if needed for non-obvious safety or side effects.
# Globals:
#   MODELS_DIR (read)
# Arguments:
#   $1 - tier id (fast|quality|...)
# Outputs:
#   Writes human status to stderr; JSON to stdout when --json
# Returns:
#   0 on success, 1 on error
#######################################
some_func() {
  local tier="${1}"
  ...
}
```

### Python types and docstrings

First-party Python (`custom_nodes`, `docker`, `docs/*.py`, `scripts/lib/*.py`, `studio-ui`, `tools`) is annotated and Google-style documented. Pytest `test_*` bodies and one-off `Fake*` stubs are typed but do not need rich docstrings.

| Rule | Detail |
| --- | --- |
| Annotations | Every def, including `_private` and nested. `from __future__ import annotations` |
| mypy | Production: `mypy.ini` - `disallow_untyped_defs`, `disallow_incomplete_defs`, `disallow_any_generics`, **`disallow_any_explicit`**, `warn_return_any`, `warn_unused_ignores`, `ignore-without-code`. Pytest tree: `mypy-tests.ini` (same, minus `disallow_any_explicit`) under a committed ledger |
| Pyright | `standard` plus `reportMissingTypeArgument`, `reportUnreachable`, `reportUnnecessaryComparison`, `reportImplicitOverride` (not the `reportUnknown*` family - Comfy/torch/bpy ship no stubs here; and not `reportUnnecessaryTypeIgnoreComment`, which scores mypy-coded ignores against Pyright's own rule names - mypy's `warn_unused_ignores` owns that) |
| `Any` | Only inside a module `mypy.ini` declares as a boundary (a third-party edge, each with a stated reason) or lists as debt (unfinished first-party work, counted by `DEBT_MODULE_BUDGET`). Elsewhere it is a defect: use a `TypedDict`, a `Literal`, `object`, or a `TYPE_CHECKING` alias of the real third-party class |
| `object` | Legal where a value is opaque and only passes through, and it is the documented shape of a validator (`def parse_x(raw: object) -> X`). Not free: counted by `PRODUCTION_OBJECT_BUDGET`, so a shape that could have been named and was not still fails. Prefer a `TypedDict`, a frozen `dataclass`, a `Literal`, a closed union, or the `ez_common.json_value` vocabulary - `JsonMap` / `JsonList` to read a parsed document, `JsonObject` / `JsonArray` to build one |
| Tensors and optional deps | `TYPE_CHECKING` alias of the real class (`ImageTensor: TypeAlias = "torch.Tensor"`), never `Any` - the hermetic lane installs no torch, numpy, or bpy |
| Behavioral seams | `typing.Protocol` (PEP 544). Small capability interfaces (`ProgressReporter`, `ToolHandler`, `ChatCompleter`, `MediaProbe`). Classes satisfy them structurally - do not inherit. `Callable[..., Any]` is banned |
| Data records | `TypedDict` for JSON/YAML shapes (`Turn`, `JobState`, `ToolSpec`, `HouseLayout`). Do not wrap records in a Protocol |
| ABC | Not used. Prefer Protocol over `abc.ABC` |
| Comfy `INPUT_TYPES` | Return `ComfyInputTypes` from `ez_common` via `TYPE_CHECKING` import (no runtime sibling import at module load) |
| Comfy graphs | `ComfyUiGraph` for shipped `_lab` JSON, `ComfyApiGraph` for `/prompt` payloads, `NodeId` for ids (`ez_common/comfy_graph.py`) |
| Docstrings | Module + class + every non-dunder function. `Args:` when there are params besides `self`/`cls`; `Returns:` when the annotation is not `None` |
| Constants | PEP 257 attribute docstring, or one `#` group comment above a contiguous `UPPER_SNAKE` block |
| Inventory | `tests/python/test_production_docstrings.py`; broad-type boundaries: `tests/python/test_strong_types.py` ([Strong types](contribute/typing.md)) |

```python
def output_root(*, default: str | Path | None = _DEFAULT_OUTPUT) -> Path:
    """Resolve the durable Comfy output directory.

    Args:
        default: Last-resort path when nothing else is set.

    Returns:
        Directory path (may not exist yet).
    """
```

Custom-node frontends under `custom_nodes/*/js/` use a file `/**` banner and JSDoc `@param` / `@returns` on every `function`, each carrying a **type expression** (`@param {NodeId} id`), and each pack declares its record shapes with `@typedef {object}` (`tests/python/test_jsdoc.py`, `bazelisk test //lints:js_types`). A `{object}` or `{*}` left in a `@param` / `@returns` / `@type` / `@property` slot is counted as debt by `lints/js_object_baseline.json`; the `@typedef` line that names a shape is not, because naming is the fix. Docs site widgets live in `docs-site/components/` and are plain TypeScript under `tsconfig.json` `strict`. Policy and recipes: [Strong types](contribute/typing.md).

### Entry script skeleton

```bash
#!/usr/bin/env bash
#
# ## tool-name
#
# Overview, usage, safety, exit codes.

set -euo pipefail

# sources, constants (readonly where fixed)

#######################################
# ...
#######################################
helper() { ...; }

#######################################
# CLI dispatcher.
# Arguments:
#   $@ - CLI args
#######################################
main() {
  ...
}

# shfmt -s may leave ${BASH_SOURCE[0]} unquoted inside [[ ]]; that is intentional.
if [[ ${BASH_SOURCE[0]} == "${0}" ]]; then
  main "$@"
fi
```

### Operator progress

Long-running operator commands must not look hung. Shared helpers:

- Shell: `scripts/lib/progress.sh` (sourced from `common.sh`) - `log_step`, `log_ok`, `progress_bar`, `run_with_heartbeat`, `run_ffmpeg_logged`
- Python: `scripts/lib/operator_log.py` - same prefix and TTY rewrite
- In-canvas: `custom_nodes/ez_common` - Comfy `ProgressBar` when importable

| Variable | Default | Meaning |
| --- | --- | --- |
| `EZ_COMFY_PROGRESS` | `1` | `0` disables bars/heartbeats (`log`/`warn`/`err` stay) |
| `EZ_COMFY_PROGRESS_INTERVAL` | `2` | Heartbeat seconds (ffmpeg/blender/rsync/docker) |
| `HF_PROGRESS` / `HF_PROGRESS_INTERVAL` | `1` / `10` | HF disk-growth line (hub/tqdm stay off) |
| `EZ_COMFY_LOG_LEVEL` | `info` | `debug` == `LAB_DEBUG=1` |
| `NO_COLOR` | unset | No ANSI when set or when stderr is not a TTY |

Hermetic tests set `EZ_COMFY_PROGRESS=0` and `HF_PROGRESS=0` so suites never sleep on progress monitors.

### Utility contract

Utilities under `scripts/utilities/` implement at least:

| Subcommand | Contract |
| --- | --- |
| `status [--json]` | Read-only; exit 0 when reporting succeeds |
| `run` | Idempotent where practical |
| Extra | `clear` / `wrap` allowed for download-limit |

```mermaid
flowchart LR
  Status["status --json<br/>read-only"] --> Ready["Report readiness"]
  Run["run"] --> Work["Idempotent work"]
  Extra["clear / wrap<br/>download-limit only"] --> Safety["Always clear on exit"]
```

## Docker

One Compose service, one multi-stage image. The bullets below are the layer-cache and policy
contracts; regressing one costs a cold rebuild, or a container that starts itself.

- One compose service for the unified stack
- Multi-stage image: **runtime** builder stages + **runtime** final (no secrets/models; `CUDA_BASE_IMAGE=...devel` is an override)
- **Layer cache contract** (do not regress):
  - Torch stage `COPY` is only `install-comfy/core.sh` + `phase-venv-torch.sh` (not `common.sh` / Comfy pins)
  - Named stages `torch` -> `comfy` -> `nodes`; pin `ARG`s declared in the stage that uses them
  - Runtime: `COPY --link` `/opt/parts/venv` then `venv-extra` then `app` **before** entrypoint/install/patch
  - Validated pins: `TORCH_VERSION`, `COMFYUI_REF`, `COMFYUI_MANAGER_REF`, `COMFYUI_NUNCHAKU_NODE_REF` (see operate/models-packs.md)
  - BuildKit `# syntax=docker/dockerfile:1`, `COPY --link`, `COPY --chmod`, pip + apt cache mounts
  - Compose bind-mounts ops scripts + `install-comfy/` for zero-rebuild iteration
  - `docker/.dockerignore` is **whitelist-only** (`*` then `!exceptions`). Every `COPY` source from the build context must have a matching `!` line or GHCR/`docker build` fails with `not found`
- GHCR channel by long-lived branch: publish tags `us-safe-studio` (`main`) and `us-safe-studio-development`; `manage.sh` pulls the tag for the current git branch (every short-lived branch uses the development channel). The `/development/` docs alias stops publishing when an operator deletes the `development` branch. The image channel does **not** retire with it: `stack_image_tag_for_branch` keeps sending every non-`main` branch at `us-safe-studio-development`, and `publish-image.yml` rebuilds that tag only on a push to `development`, so deleting the branch freezes it while every short-lived branch keeps pulling it. Move short-lived branches onto `us-safe-studio` before deleting `development`. Old `flux-to-ltx*` tags freeze on the previous image.
- Contributor Dev Container (`.devcontainer/`, `ghcr.io/toxicoder/ez-comfy-devcontainer`) is a separate image - not the Comfy CUDA tags. See [Contributor Dev Container](contribute/devcontainer.md).
- Scripts as real files (not inline ConfigMap YAML)
- Host model cache + named volume for Comfy state
- Compose `restart: "no"`; explicit `mem_limit` / `mem_reservation`

```mermaid
flowchart TB
  Compose["docker-compose.yml"] --> Svc["comfyui service"]
  Svc --> Restart["restart: no"]
  Svc --> Mem["mem_limit / mem_reservation"]
  Svc --> Models["bind MODELS_DIR"]
  Svc --> State["volume comfy-state"]
  Svc --> Scripts["bind entrypoint - install - patch"]
```

## Testing

Red, green, refactor, and the tests land in the same commit as the code. The gates below are why a
missing test is a red build rather than a review comment.

- TDD for behavior changes
- BATS for shell; pytest for Python; **Pyright** (Pylance) and **mypy** for first-party Python; **`tsc --checkJs`** for the custom-node JSDoc frontends
- **Hermetic by default**: `test_helper.bash` sets `LAB_HERMETIC=1`, speed/probe mocks, and `HF_PROGRESS=0` (no real curl/speedtest, no progress-monitor sleeps)
- **Parallel BATS**: `bats --jobs` across files when GNU `parallel` is installed (`BATS_JOBS` override); serialize within files
- `bazelisk test //:test-fast` (and `bazelisk test //:coverage`) enforces:
  - **100% Python line coverage** on all first-party production packages (`custom_nodes`, `docker`, `docs`, `scripts/lib`, `studio-ui`, `tools`)
  - **Pyright** clean at `standard` plus the extra rules, and **mypy** clean under `mypy.ini` (production - `disallow_untyped_defs` **and** `disallow_any_explicit`) (`bazelisk test //tests:typecheck`; Comfy/torch/bpy imports are not required). The pytest tree runs both checkers under the same rules against committed ledgers that only shrink (`bazelisk test //lints:mypy_tests //lints:pyright_tests`)
  - **Production docstring inventory**: every production class/function has a Google-style docstring (`Args:` / `Returns:` when the signature needs them); constants have a group comment or attribute docstring (`tests/python/test_production_docstrings.py`)
  - **Custom-node JSDoc**: file banner + JSDoc on `function` declarations, a type expression on every `@param` / `@returns`, and one `@typedef` vocabulary per pack (`tests/python/test_jsdoc.py`, `bazelisk test //lints:js_types`)
  - **No broad types**: `Any` in production Python only inside a module `mypy.ini` declares as a boundary (stated reason) or lists as debt (budgeted), and `object` only where a value is genuinely opaque, with `PRODUCTION_ANY_BUDGET`, `PRODUCTION_CAST_BUDGET`, `PRODUCTION_OBJECT_BUDGET`, and `DEBT_MODULE_BUDGET` all ratcheted down (`tests/python/test_strong_types.py`); policy in [Strong types](contribute/typing.md)
  - **Strict shell inventory**: every function in `scripts/**/*.sh` and `docker/**/*.sh` must be **invoked by a test** under `tests/` (production-only references do not count)
  - Full BATS suite green
- **Tests ship with production code** - same commit as the files under test
- **Test shell style**: `tests/bats/*.bats`, `tests/bats/*.bash`, and `tests/*.sh` follow the Google Shell Style Guide where applicable (quoted `"${var}"`, `[[ ... ]]`, Google-style helper comments in `test_helper.bash`, 2-space indent / shfmt for `.sh` runners)
- **Host test tools**: `bazelisk run //:setup-host` first - it installs bazelisk plus the lint toolchain. `pip install -r tests/requirements.txt` (pytest, pytest-cov, pyright, mypy) is the bare-host fallback for the Python tools when Bazel cannot run

```mermaid
flowchart LR
  Red["Red<br/>failing BATS / pytest"] --> Green["Green<br/>minimum production change"]
  Green --> Refactor["Refactor<br/>keep green"]
  Refactor --> Commit["Same commit<br/>tests + production"]
```

```mermaid
flowchart TB
  Cov["bazelisk test //:test-fast"] --> Py["100% line - first-party Python"]
  Cov --> Pyright["Pyright + mypy: production zero-error,<br/>pytest tree ratcheted"]
  Cov --> DocsInv["Production Google docs + JSDoc inventory"]
  Cov --> JsTypes["tsc --checkJs on custom_nodes/**/*.js<br/>ratcheted baselines"]
  Cov --> Shell["Every scripts/** + docker/** function<br/>invoked under tests/"]
  Cov --> Bats["Full BATS suite green"]
  Lint["bazelisk test //:lint"] --> SC["ShellCheck warnings = defects"]
  Lint --> Fmt["shfmt"]
  Lint --> Pyright
```

## Branches

Trunk-based: `main` is the trunk. Every change branch merges into it, and it publishes
the production image and the `/latest/` docs alias. `development` is retired as an
integration branch.

- Every change cuts a short-lived branch from the tip of `main` before its first
  edit: `feat/<slug>` `fix/<slug>` `refactor/<slug>` `docs/<slug>` `chore/<slug>` `ci/<slug>`
  `test/<slug>`. The prefix set is the commit-type set. Lifetime target 14 days, deleted on
  merge. The `feature/` prefix is retired; `feat/` replaces it.
- Rebase your own branch when trunk moves. Never rebase a branch someone else is working on.
- Environments are not branches: unfinished work ships behind a flag that defaults off.
- Conventional commit titles
- PR into `main` first
- Land with a **merge commit** whose base is `main`. Stacked PRs: retarget each PR to `main` after the PR below it lands. Details: [How we land changes](learn/merges.md)

```mermaid
flowchart LR
  Feat["feat/* - fix/* - refactor/* - docs/*<br/>chore/* - ci/* - test/*"] --> Main["main<br/>the trunk"]
```

## Docs publish

Contributor how-to (scan + voice): [Docs style](contribute/docs-style.md). How docs tests work: [Testing docs](contribute/testing-docs.md). Comment-derived CLI: [Generated shell reference](generated/shell/reference.md). **AI-drafted docs still need a human pass** before merge.

- Local / PR: `bazelisk run //docs:docs` - generators then Fumadocs static export into `docs-site/out/`
- Dev server: `bazelisk run //docs:serve` at http://localhost:3005
- Public site (per long-lived branch) via one Next export per GitHub Pages deploy:
  - `main` -> [latest](https://toxicoder.github.io/ez-comfy-stack/latest/)
  - `development` -> [development](https://toxicoder.github.io/ez-comfy-stack/development/)
- Workflow: `.github/workflows/deploy-docs.yml` (push to `main`/`development` with docs paths, or `workflow_dispatch`)
- Stack is **Fumadocs** on Next.js 16 (`docs-site/`). Content stays in `docs/`. Node 22+, `npm ci --legacy-peer-deps` inside `docs-site/`. Python `docs/requirements.txt` is generators only. Sidebar groups live in `docs-site/lib/nav.json`.
- Navigation is one traditional left-hand menu: the seven sections live in the sidebar (`#nd-sidebar`) as collapsible folders - plain folders from `buildPageTree` in `docs-site/lib/nav.ts` with `defaultOpen: true` and no `root` flag - the section level stays open, inner groups may stay collapsed until the reader opens them, and fumadocs auto-opens the section the reader is in. The right-hand "On this page" list (`DocsPage` `toc`, plus `[data-toc-popover]` on narrow screens) tracks the current page. Do **not** reintroduce a header dropdown selector for the sections: a dropdown hides where the reader is and costs an extra click to switch sections. The sticky header keeps the wordmark, the search trigger, and the sidebar toggle, and nothing is autohidden or `display: none`d - do **not** hide the header (`translateY(-100%)` / autohide) or the sidebar. Chrome lives in `docs-site/app/global.css` (Overeazy Voltage `--color-fd-*`). Article copy is `0.875rem`; do not raise `html` font-size. Do not add `display: none` hide rules (theme tests).
- Code appearance matches [nvidia-dgx-spark-lab](https://github.com/toxicoder/nvidia-dgx-spark-lab) text styling, not their body type scale: **Roboto Mono** / `ui-monospace` stack; fenced `article pre > code` uses `line-height: 1.55` and extra padding; prose / table / list `code` is terminal green `rgb(134, 183, 55)`. Do **not** paint `pre > code` solid green. Do **not** copy spark-lab table `overflow: hidden` (breaks `.ez-table-pin`) or their `0.82rem` typeset.
- Table headers: `docs-site/components/table-chrome.tsx` clones `table:not([class]) thead` into a `.ez-table-pin` overlay that sits under the navbar while scrolling, then releases so the last row and 25% (`0.25`) of the previous row stay visible. Hide the pin **and** the h-scroll bar once the table is fully above the navbar or below the viewport (`inStickyBand`) so a `position: fixed` clone cannot stay stuck after the table has scrolled past. The clone pans with wrap `scrollLeft` (`translateX`) so column labels stay aligned while the table scrolls horizontally. When the table is wider than the article **and** taller than the viewport, the native wrap bar sits off-screen at wrap bottom - the component mirrors it with a `position: fixed` `.ez-table-hscroll` bar at the viewport bottom (same `scrollLeft`). Do **not** use `position: sticky` on `th` or the h-scroll bar. Keep **`display: table`** and **overflow visible** on the table. Do not `position: fixed` the original thead (the overlay is the fixed clone).
- Prefer **relative** links between pages and to in-repo paths so they stay correct on every git branch and under each published version prefix
- Branch-stamped at build time via `docs-site/lib/site.ts` (`EZ_DOCS_VERSION` / `DGX_DOCS_VERSION`; optional `EZ_DOCS_GIT_REF` override):
  - Edit links (`edit/<ref>/docs/`)
  - This-repo GitHub `blob` / `tree` URLs
  - Operator Setup git ref: write `__DOCS_GIT_REF__` in source (e.g. `git clone -b __DOCS_GIT_REF__`); the app stamps `main` or `development` to match the published alias
- Operator docs that mean "the branch for **these** docs" must use `__DOCS_GIT_REF__`, not a hardcoded long-lived branch name. Contributor workflow text ("branch from `main`") stays literal.
- **Last published** chip (`.ez-published-chip`): site-wide build stamp for the published alias, injected beside the page `h1` by `docs-site/components/published-chip.tsx` (not per-page git history, not the site header). Deploy sets `EZ_DOCS_PUBLISHED_AT` (UTC ISO) in `.github/workflows/deploy-docs.yml`; local / PR `bazelisk run //docs:docs` falls back to `SOURCE_DATE_EPOCH` then git HEAD. Invalid or missing stamps omit the chip - never wall-clock `now()`. The chip rewrites the visible `<time>` to a relative label ("2 days ago"); the `datetime` attribute stays absolute UTC. Do not hide the chip with `display: none`.

### Docs formatting (human readability)

Readers **scan**. Prefer inverted pyramid: outcome and commands first, theory and edge cases later.

**Source spacing** (enforced by `tests/python/test_docs_markdown.py`): no trailing whitespace (including two-space hard breaks), at most one blank line between blocks, files end with a single newline, ATX headings and column-0 fences/tables/admonitions sit next to a blank line. Do not hand-edit `docs/generated/shell/reference.md` - `bazelisk run //docs:generate` collapses extra blanks.

**Required page chrome** (every `docs/*.md` / `docs/*.mdx` page, including `docs/learn/`):

1. YAML frontmatter: `title`, `description`, `tags`
2. **What's on this page** (bullet list)
3. **What this enables** (bullet list)

Author those two lists as **bold + bullets** in source. The Fumadocs remark plugin (and hermetic `docs/page_brief.py`) wraps the first pair after the page `h1` into `.ez-page-brief`: a two-column scan card (stacked under `44.99em`). Titles stay `<p>`, not headings, so they do not enter the TOC. Do not rewrite pages as a fence, admonition, or card grid. Trailing `**Who this is for:**` stays outside the card. Quote YAML scalars that contain a colon (`description: "US-safe ...: ..."`).

**Nav (Diátaxis-shaped, sections of the left menu):** seven sections, in reader order - Home, Learn (explanation + [glossary](glossary.md)), Get started (tutorial), Studio (how-to), Operate (how-to + reference), Reference, Contribute. Each section is one collapsible folder of the left menu and holds groups that read as a progression, so a folder stays scannable in one glance. The tree lives in `docs-site/lib/nav.json`; a new page has to be filed in exactly one group (`tests/python/test_docs_nav_coverage.py`). Keep a page in the section its task belongs to: do not mix a command catalog into Getting Started (`manage-cli.md`) or a workflow spreadsheet into the playbook (`studio-workflows.md`).

**Glossary (definition modal):**

- Source of truth: `includes/glossary.json` (JSON, not YAML - CI pytest does not install PyYAML)
- Unique `id` (`[a-z0-9-]+`) and unique case-insensitive `aliases`
- `short` is one line (CSS hover bubble via `data-short` / `data-category`, dialog body, and `title=` fallback); `long` is markdown on [glossary.md](glossary.md)
- First occurrence per term **per page**; skip `code` / `pre` / headings / links / the glossary page itself
- `docs/glossary.py` wraps HTML for hermetic tests; `docs-site/lib/remark-glossary.ts` + `EzTerm` open a native `<dialog>` with a category line
- Do **not** enable Material `abbr` + snippets `auto_append` (hover-only, double-wraps)

**Rich formatting patterns** (Fumadocs - see `docs-site/components/mdx-components.tsx`):

| Pattern | Use for |
| --- | --- |
| Numbered steps | Operator sequences (`setup` -> `start` -> `stop`) |
| Tables | Defaults, symptom -> action, file basenames |
| `<Callout type="info\|warning\|error">` | Side notes that must not break narrative flow |
| `<details>` | Advanced, optional, "how it works", long diagrams |
| `<Tabs>` / `<Tab>` | Mutually exclusive paths (interactive vs non-interactive; image vs video) |
| Task lists `- [ ]` | Prerequisites the operator can check off |
| Mermaid | Architecture / decision trees - **after** actionable commands when the reader's job is to run something |
| Page brief (`.ez-page-brief`) | Required What's on this page / What this enables lists, rendered as a two-column scan card |
| Bold first phrase in list items | Scan anchors |

Generated `docs/generated/**/*.md` may still use `!!! warning`; `remarkAdmonition` still parses those fences. New authored pages use `<Callout>`.

**Getting Started** is the primary operator path: keep the happy path short; park image-layer, cold-start, and lab-internals content in collapsible blocks.

**Session variables:** operator command fences **and inline `code`** should reuse `SPARK_HOST`, `SPARK_USER`, `MODELS_DIR`, `COMFY_OUTPUT_DIR`, `COMFY_PORT`, `DOWNLOAD_LIMIT` (defaults from `.env.example`) so blocks are paste-and-run. Do not hardcode `<spark-ip>`. `docs-site/lib/command-vars.ts` substitutes `${VAR}` and `${VAR:-default}` at runtime from `localStorage` (`ez-comfy.cmdvars`) and renders each known token as an editable `.ez-var` chip. Token split lives in `docs/commands.py` (`split_var_template`) - keep the TypeScript regex in sync.

**Interactive commands (`ezcmd`):** flagged download examples use `<EzCommand id="..." />` on authored MDX, or a fenced `ezcmd` block whose body is `id: <recipe>` matching `includes/command-builder.json` (generated `.md` still uses the fence). Recipes and substitution live in `docs/commands.py` - keep `command-vars.ts` aligned with `substitute_vars` / `render_command`. `--tier` is a per-utility **pack id**; document it on [Download tiers](download-tiers.md), not as a global quality flag.

**Your Spark panel:** injected by command-vars into the article (not the site header). Do not add `display: none` to `docs-site/app/global.css` (theme tests). Collapse with `<details>` / the `hidden` attribute.

**Default stack vocabulary:** Klein 4B + Wan 2.2 5B + LTX-2.5. Lab CLIP is `qwen_3_4b` (type `flux2`) and LTX-2.5 `CLIPLoader` Gemma4-with-proj. Klein 9B is opt-in FLUX Non-Commercial (`download-image --tier 9b`), not a lab UNET pin. Old `flux-to-ltx*` GHCR tags are frozen mentions only.

```bash
bazelisk run //docs:docs   # Fumadocs export must stay green
```

## Related

| Need | Page |
| --- | --- |
| The short PR checklist this page backs | [Contributing](contribute/contributing.md) |
| Merge commit, squash, rebase, stacked PRs | [How we land changes](learn/merges.md) |
| Every Bazel target named above | [Building with Bazel](contribute/building-with-bazel.md) |
| The docs gates in detail | [Testing docs](contribute/testing-docs.md) |
| Page template, ezcmd, glossary, session vars | [Docs style](contribute/docs-style.md) |
