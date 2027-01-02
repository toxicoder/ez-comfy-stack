---
title: Generated shell reference
description: Auto-generated manage.sh and utility reference from structured comments in scripts/.
tags: [cli, manage, generated, reference]
---

# Generated shell reference

**What's on this page**

- **Commands and helpers** extracted from `# ##`, `# @command`, and `# @function` comments
- **Usage fences** that keep session variables such as `${SPARK_HOST}` and `${MODELS_DIR}`
- **Safety notes** turned into admonitions

**What this enables**

- **Looking up** a verb next to the comment that ships in the script
- **Keeping** [manage.sh reference](../../manage-cli.md) a scan catalog while this page stays generated

> Generated from structured comments in `scripts/`. Edit the source comments and re-run
> `bazelisk run //docs:docs`. Do not hand-edit this file.

<!-- source: scripts/manage.sh -->
## manage

Operator CLI for the ez-comfy-stack unified Visual Generative AI demo
(ComfyUI US-safe local studio on a single NVIDIA DGX Spark).

Purpose:
  Single entrypoint for day-to-day stack lifecycle: preflight (doctor), status,
  start/stop/restart, logs, model downloads (bandwidth-limited by default), and
  cleanup of the Comfy state volume. Keeps heavy GPU work explicit and safe for
  remote-SSH operation.

```bash
Usage:
  bazelisk run //:manage -- help|doctor|status|logs|cleanup
  bazelisk run //:manage -- setup
  bazelisk run //:manage -- start
  bazelisk run //:manage -- stop
  bazelisk run //:manage -- restart
  bazelisk run //:manage -- download-models [--limit auto|N|off] [--drop-incomplete]|download-podcast [--tier analog|acestep|chatterbox|qwen3tts|all] [--limit auto|N|off]|download-dub [--tier asr|clone|all] [--limit auto|N|off]|download-music [--tier turbo|xl|all] [--limit auto|N|off]|download-llm [--tier enhance|qwen36-35b-a3b|all] [--limit auto|N|off]
  bazelisk run //:manage -- reset-hf-partials [--yes] [--force]
  bazelisk run //:manage -- download-limit status|run|clear|wrap ...

```

!!! warning

    Safety:
      - Manual start only (compose restart: "no")
      - Heavy confirmation for start/restart
      - Host free-memory/disk headroom checks before start
      - Model downloads default to bandwidth-limited (download-limit auto @ 85%)
      - Always stop before node reboot
      - setup may use sudo only to create/chown MODELS_DIR#
    Environment:
      See .env.example - MODELS_DIR, HF_TOKEN, MEM_LIMIT, DOWNLOAD_LIMIT,
      LAB_NON_INTERACTIVE, LAB_CONFIRM_TOKEN, MIN_HOST_FREE_GIB, etc.
      BUILD_WORKSPACE_DIRECTORY - set by `bazel run`; names the git checkout used
      as REPO_ROOT so compose bind mounts never come from bazel-out.

Exit codes:
  0 - success or interactive user abort on confirm
  1 - hard failure (preflight, docker, missing confirm token, unknown command)

### Command: manage

### Command: help

Print the human-facing command list and environment pointer to stdout.
Globals:
  See file header / caller environment.
Arguments:
  None
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  Always 0.

### Command: setup

Bootstrap host prerequisites for doctor/download/start.
Creates .env from example if missing; prepares MODELS_DIR (sudo mkdir/chown);
installs Docker CE when missing (confirm / --install-docker); installs hf CLI
when missing; soft-checks GPU; then runs doctor.
Side effects: May write .env; may sudo for MODELS_DIR and package install.
Globals:
  REPO_ROOT, MODELS_DIR, LAB_NO_SUDO, SETUP_INSTALL_DOCKER, SETUP_YES
Arguments:
  Optional: --install-docker  force docker install path
            --yes             skip install confirmation
Outputs:
  Status via log/warn/err on stderr
Returns:
  0 when doctor passes; 1 when host still not ready

### Command: doctor

Run operator preflight checks without starting the stack.
Validates Docker + Compose, optional nvidia-smi, hf CLI presence (soft),
MEM_LIMIT budget warning, host free RAM/disk headroom, MODELS_DIR presence,
flux/ltx readiness JSON, and existence of the compose file.
Side effects: May invoke docker, nvidia-smi, download-*-status (no network pull).
Globals:
  See file header / caller environment.
Arguments:
  None
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  0 when all hard checks pass; 1 if any hard check fails.

### Command: status

Show human-readable or JSON status of the Compose project.
Globals:
  See file header / caller environment.
Arguments:
  $1  Optional `--json` for machine-readable compose_status_json on stdout.
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  0 after printing; docker failures are warned, not always fatal.

### Command: start

Confirm, check headroom, then start the unified studio Compose stack.
Returns after compose up -d + verify; the stack is not tied to this shell.
Side effects: May build/start containers; requires operator confirmation.
Globals:
  See file header / caller environment.
Arguments:
  None
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  0 on success or interactive abort; 1 on failed confirm/headroom/compose.

### Command: stop

Stop stack containers while retaining volumes and the host model cache.
Globals:
  See file header / caller environment.
Arguments:
  None
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  Exit status of stack_stop.

### Command: restart

Stop then start (re-runs full start confirmation and headroom checks).
Globals:
  See file header / caller environment.
Arguments:
  None
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  Exit status of the final start path.

### Command: update-stack

Redeploy the stack from the branch currently checked out.
Fetches and fast-forwards the checkout, resolves the GHCR image lane that belongs
to this branch (main -> us-safe-studio, anything else -> the development lane),
then restarts or recreates through the normal start path so the heavy confirm and
the headroom preflight still run. Refuses a dirty tree, a detached HEAD, and an
image lane that does not match the branch, unless the operator opts in.
Globals:
  REPO_ROOT, EZ_COMFY_IMAGE, LAB_STACK_FORCE_BUILD, LAB_NON_INTERACTIVE,
  LAB_CONFIRM_TOKEN, LAB_GIT_BRANCH
Arguments:
  $@  update-stack flags (see scripts/utilities/update-stack.sh header)
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  0 ok or nothing to do; 1 failure; 2 usage; 3 guardrail refusal; 5 no repo root.

### Command: logs

Follow Docker Compose logs for the stack.
Globals:
  See file header / caller environment.
Arguments:
  $@  Extra args for `compose logs -f` (service filter, --tail, etc.).
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  0 on success; non-zero on failure where applicable.

### Command: clear-hf-locks

Clear stale Hugging Face download locks under MODELS_DIR.
Globals:
  MODELS_DIR
Arguments:
  None
Outputs:
  Status via log/warn
Returns:
  0

### Command: reset-hf-partials

Delete HF *.incomplete partials so a hung resume can start that file fresh.
Refuses while hf download is running unless --force.
Globals:
  MODELS_DIR, LAB_NON_INTERACTIVE, LAB_MOCK_HF_RUNNING
Arguments:
  Optional: --yes  skip confirm; --force  allow while hf is running
Outputs:
  Status via log/warn/err
Returns:
  0 on success or abort; 1 on usage error or running hf without --force

### Command: download-models

Download lab weights under MODELS_DIR with bandwidth limits.
DOWNLOAD_LIMIT (auto|N|off) is the default; --limit overrides for this run.
wrap always clears shaping on exit. off|0 skips throttle (SSH risk).
Globals:
  DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
Arguments:
  Optional: --limit auto|N|off
Outputs:
  Status via log/warn/err on stderr
Returns:
  0 when lab files are ready; 1 on usage error or incomplete weights

### Command: download-podcast

Opt-in podcast weights under MODELS_DIR with the same download-limit wrap.
Missing analog pack is not a doctor failure. Does not change download-models.
Globals:
  DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
Arguments:
  Optional: --tier analog|acestep|chatterbox|qwen3tts|all
            --limit auto|N|off
Outputs:
  Status via log/warn/err
Returns:
  0 on success; 1 on usage or download failure

### Command: download-dub

Opt-in dub weights under MODELS_DIR with the same download-limit wrap.
Missing ASR/clone pack is not a doctor failure. Does not change download-models.
With compose up, pip-installs faster-whisper, the llama-cpp-python CPU
wheel, then the Chatterbox V3 zip.
Globals:
  DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
Arguments:
  Optional: --tier asr|clone|all
            --limit auto|N|off
Outputs:
  Status via log/warn/err
Returns:
  0 on success; 1 on usage or download failure

### Command: download-music

Opt-in ACE-Step music weights under MODELS_DIR with the same download-limit wrap.
Missing turbo AIO is not a doctor failure. Does not change download-models.
turbo dest is the podcast acestep snapshot (do not pull the 10 GB AIO twice).
Globals:
  DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
Arguments:
  Optional: --tier turbo|xl|all
            --limit auto|N|off
Outputs:
  Status via log/warn/err
Returns:
  0 on success; 1 on usage or download failure

### Command: download-limit

Proxy remaining argv to scripts/utilities/download-limit.sh.
Globals:
  See file header / caller environment.
Arguments:
  $@  Forwarded subcommand and flags (status|run|clear|wrap ...).
Outputs:
  Status via log/warn/err on stderr unless noted.
Returns:
  0 on success; non-zero on failure where applicable.

### Command: print-shot

Dispatch print-shot to utilities/print-shot.sh.
Globals:
  REPO_ROOT
Arguments:
  $@  film id [shot id] [--quality RUNG]
Outputs:
  print-shot logs
Returns:
  print-shot status

### Command: film-resume

Resume a film (skip ok shots with valid duration).
Globals:
  REPO_ROOT
Arguments:
  $@  film id [--quality RUNG]
Outputs:
  print-shot logs
Returns:
  print-shot status

### Command: film-export-otio

Export OTIO timeline from a film jobstore.
Globals:
  REPO_ROOT
Arguments:
  $1  film id
Returns:
  film-export-otio status

### Command: film-proxies

NVENC proxies for a film (refuse if compose is up).
Globals:
  REPO_ROOT
Arguments:
  $@  film id and flags
Returns:
  film-proxies status

### Command: take-promote

Promote a take into shots/NN.mp4.
Globals:
  REPO_ROOT
Arguments:
  $1  film
  $2  shot id
  $3  take number

### Command: promote-workflow

Copy a live user graph into the repo lab tree. Does not commit.
Globals:
  REPO_ROOT
Arguments:
  $@  promote-workflow flags
Returns:
  promote-workflow status

### Command: nvidia-lab

Query or install one opt-in NVIDIA lab row. Never pulls into the image.
Globals:
  REPO_ROOT
Arguments:
  $@  nvidia-lab flags
Returns:
  nvidia-lab status

### Command: album-render

Queue a shipped music album then zip the output folder.
Globals:
  REPO_ROOT
Arguments:
  $@  album-render flags
Returns:
  album-render status

### Command: download-restore

Opt-in restore pack download (SeedVR2-3B). Does not reap. Not download-models.
Globals:
  REPO_ROOT
Arguments:
  $@  download-restore flags
Returns:
  download-restore status

### Command: download-pack

Opt-in locked model pack fetch. Never part of download-models.
Globals:
  REPO_ROOT, MODELS_DIR, DOWNLOAD_LIMIT
Arguments:
  $@  download-pack subcommand, --pack, --accept-license, --json
Outputs:
  Pack status, then the fetch under the download-limit wrap when set
Returns:
  0 on success; non-zero on a gate refusal or a digest mismatch

### Command: download-3d

Opt-in 3D packs (TRELLIS.2 native, DA3-BASE, BiRefNet matte).

### Command: download-llm

Opt-in / default LLM GGUF packs with the same download-limit wrap.
enhance is already in download-models. qwen36-35b-a3b is occupancy llm-desk.
Missing 35B pack is not a doctor failure.
Globals:
  DOWNLOAD_LIMIT, MODELS_DIR, REPO_ROOT
Arguments:
  Optional: --tier enhance|qwen36-35b-a3b|all
            --limit auto|N|off
Outputs:
  Status via log/warn/err
Returns:
  0 on success; 1 on usage or download failure

### Command: occupancy

Occupancy desk (park / enter / status).

### Command: llm-sidecar

Host llama-server sidecar (occupancy llm-desk).

### Command: blender-mcp

In-tree Blender MCP (typed tools, occupancy-aware).

### Command: research-mcp

In-tree creative research MCP (typed tools, occupancy-aware).

### Command: studio-mcp

In-tree studio MCP (clone lab graphs into _user/; no Queue).

### Command: edit-mcp

In-tree editing MCP (typed timeline tools; drives the /ez_edit routes).

### Command: agent-model

Host Qwen3.8-Flash-Next agent sidecar for the editing lane (127.0.0.1).

### Command: blender-llm

Optional on-box Qwen3-4B CPU client for blender-mcp.

### Command: blender

Host Blender sidecar (refuses if Comfy is a heavy job).

### Command: blender-install

Host apt install of Ubuntu blender (never in docker/Dockerfile).

### Command: export-guides

Occupancy-gated Blender guide-pack dump (P0). Godot is P2.
Globals:
  REPO_ROOT
Arguments:
  $@  blender-guide.sh flags
Returns:
  blender-guide status (2 if compose is up)

### Command: blender-stills

Occupancy-gated Blender still-pack dump (P0). Godot is P2.
Globals:
  REPO_ROOT
Arguments:
  $@  blender-stills.sh flags
Returns:
  blender-stills status (2 if compose is up)

### Command: house-views

Occupancy-gated Blender Instagram clay dump (P0). Godot is P2.
Globals:
  REPO_ROOT
Arguments:
  $@  house-views.sh flags
Returns:
  house-views status (2 if compose is up)

### Command: asset-ls

Read-only Asset Bible catalog (outputs under COMFY_OUTPUT_DIR/assets).
Globals:
  REPO_ROOT
Arguments:
  $@  asset-ls.sh flags (--json, --output-dir DIR)
Outputs:
  Catalog listing or JSON on stdout
Returns:
  asset-ls.sh status

### Command: film-accept

Fail-closed accept gate before 90s concat.

### Command: shot-sheet

Write films/<slug>/shots.yaml with shot-card defaults.

### Command: overlay-qc

Clay vs look overlay QC (host ffmpeg, no GPU).

### Command: film-animatic

Cheap 90s animatic from clay or held stills.

### Command: stem-mix

Picture-lock stem mix (CPU ffmpeg).

### Command: audio-still-video

Mux a still + audio master to YouTube MP4 (CPU ffmpeg).
Globals:
  REPO_ROOT
Arguments:
  $@  audio-still-video.sh flags (--audio, --image, --out, --size, --fit)
Outputs:
  Status on stderr; MP4 on disk
Returns:
  audio-still-video.sh status

### Command: export-song

DAW hand-off bundle for one song: MIDI, MusicXML, timeline JSON, stems.
Globals:
  REPO_ROOT
Arguments:
  $@  export-song.sh flags (AUDIO, OUT_DIR, --title, --beats-per-bar,
      --no-stems, --no-quantize)
Outputs:
  Bundle summary on stdout; files under OUT_DIR/<slug>/
Returns:
  export-song.sh status (1 on a bad path or a failed ffprobe)

### Command: icon-pack

Sellable Android adaptive icon pack from the in-tree catalog.
Globals:
  REPO_ROOT
Arguments:
  $@  icon-pack.sh flags (--out, --catalog, --icon, --category, --art-dir,
      --pack-name, --pack-version, --validate-only, --scaffold, --name,
      --package, --glyph, --dry-run)
Outputs:
  Build report on stdout; project under --out
Returns:
  icon-pack.sh status (1 on a usage error or a failed compliance gate)

### Command: watch-face

Submittable Wear OS watch face project plus the compliance gate.
Globals:
  REPO_ROOT
Arguments:
  $@  watch-face.sh flags (--out, --face, --style, --catalog, --wff-version,
      --preview-edge, --size-variants, --validate-only, --dry-run)
Outputs:
  One line per face plus every finding on stdout; project under --out
Returns:
  watch-face.sh status (1 on a usage error or any error-severity finding)

### Command: tones-pack

Android ringtone, notification, and alarm pack from the tone catalog.
Globals:
  REPO_ROOT
Arguments:
  $@  tones-pack.sh flags (--out, --kind, --tone, --catalog, --template,
      --pack-name, --version, --sample-rate, --dry-run)
Outputs:
  Build report on stdout; pack under --out
Returns:
  tones-pack.sh status (1 on a usage error or a failed encode)

### Command: download-longcat

Opt-in LongCat-Video (MIT, no NCCL).

### Command: download-dreamx

Opt-in DreamX-Creator 1.0 (Apache; not World).

### Command: spark-timing

Kitchen smoke wall-clock table (operator-measured; CI has no GPU).
Globals:
  REPO_ROOT
Arguments:
  $@  show|record --klein N --wan N --ltx N [--json]
Outputs:
  Status on stderr; JSON on stdout with --json
Returns:
  spark-timing.sh status

### Command: models-status

Print keep-set / refuse from the disk bible (does not delete).
Globals:
  REPO_ROOT
Arguments:
  $@  models-manifest.sh args
Outputs:
  status logs
Returns:
  0

### Command: reap-models

Dispatch reap-models (default --plan).
Globals:
  REPO_ROOT
Arguments:
  $@  reap-models flags
Outputs:
  plan/apply logs
Returns:
  reap-models status

### Command: disk-wizard

Dispatch disk-wizard (default --plan / TTY wizard).
Globals:
  REPO_ROOT
Arguments:
  $@  disk-wizard flags
Outputs:
  plan/apply logs
Returns:
  disk-wizard status

### Command: setup-client

Operator laptop bootstrap (tools + SSH Host ez-spark). Does not start Comfy.
Globals:
  REPO_ROOT
Arguments:
  $@  setup-client.sh flags
Outputs:
  Status via log
Returns:
  setup-client.sh status

### Command: onboard

Spark setup locally, or laptop client plus remote doctor. Never auto-start.
Globals:
  REPO_ROOT
Arguments:
  $@  --download and setup-client flags
Outputs:
  Status via log
Returns:
  setup-client.sh status

### Command: spark-ui

Foreground SSH LocalForward to Host ez-spark. Stack must already be started.
Globals:
  REPO_ROOT
Arguments:
  $@  unused
Outputs:
  Status via log; may exec ssh
Returns:
  setup-client.sh status

### Command: cleanup

After DELETE confirmation, remove Compose volumes (Comfy install state only).
Globals:
  See file header / caller environment.
Arguments:
  None
Outputs:
  Status via log/warn/err
Returns:
  0 on success/abort; 1 on hard confirm failure

### Command: report-bug

Print, save, and link a bug report for a CLI or bazelisk failure.

The host twin of the browser pack's Report a bug button: the same section
headings, filled from what the operator can name instead of from a live
graph. Nothing is submitted here - the markdown goes to stdout so it can be
redirected, and the saved path plus the prefilled GitHub URL go to stderr.
Globals:
  EZ_BUG_REPO, EZ_BUG_REPORT_DIR (see lib/bug_report.sh)
Arguments:
  --surface NAME  cli (default) | bazel | compose | download | tui
  --command CMD   the failing command line, quoted
  --exit N        the status it returned (default 1)
  --log FILE      log whose tail is attached as ## Command output
  --title TEXT    summary; a [cli:<surface>] prefix is added when absent
Outputs:
  Markdown template on stdout; saved path and URL on stderr
Returns:
  0 on success; 2 on a bad flag or a non-numeric --exit

<!-- source: scripts/setup-host.sh -->
## setup-host - one-time host bootstrap: Bazelisk + the lint toolchain.

The only script in this repo meant to run straight from a shell, and the one
that has to: Bazel is the ingress for every other entry point, and a host
with no bazelisk cannot run a single target.

The lint gate is the reason it exists. scripts/lib/check_tool.sh prints
"<tool> missing - skipping (resilient; ...)" and exits 0 when a linter is
off PATH, so on a host that never installed shellcheck, shfmt, buildifier,
pyright or mypy, `bazelisk test //:lint` goes GREEN having checked nothing.
One command that installs those binaries is what makes that gate mean
something; after it runs, a skipped linter is a real defect.

What it probes for is the set of binaries the Bazel targets shell out to:

- bazelisk: every entry point (bazelisk test|run ...); without it nothing runs

- shellcheck: //lints:shell, and //:fix

- shfmt: //lints:shfmt, and //:fix

- buildifier: //lints:buildifier, and //:fix

- pyright + mypy: //lints:pyright, //lints:mypy, and //tests:typecheck

- node: //tests:js (tests/run_js.sh needs Node 22+) and the docs-site targets

- git + python3: the checkout itself, and the interpreter the pip tools live in

Every version comes from .devcontainer/tool-versions.env, the repo's declared
single source of truth, sourced the way .github/actions/setup-bazel/action.yml
sources it (set -a / source / set +a). Nothing in this script names a
version: a bump there moves the devcontainer, CI and this bootstrap together.
A required pin that is absent is a hard error, and the Node tarball is
checked against its sha256 pin before anything is installed, so a swapped or
truncated download cannot land on the host.

Linux takes shellcheck, git and python3 from apt (the tools that have a
package) and fetches the pinned upstream release for bazelisk, shfmt and
buildifier; macOS takes all of them from Homebrew. Both paths install into
the first writable candidate of /usr/local/bin, ${HOME}/bin, and print which
one was chosen. The Python lane is always pip from tests/requirements.txt,
which is what //tests:typecheck and //tests:pytest read.

Usage (both forms work from any directory):
  bash scripts/setup-host.sh            # install what is missing, then re-probe
  bash scripts/setup-host.sh --check    # report only; exit 1 when something is missing
  bash scripts/setup-host.sh --dry-run  # print the plan; touch nothing

Options:
  --check     probe and report only; writes nothing and exits 1 listing every
              missing tool with the source it would come from
  --dry-run   print what would be installed and from where; touch nothing
  -h, --help  print this help and exit 0

Environment (also the hooks tests/bats/setup_host.bats drives this script with):
  SETUP_HOST_ROOT            checkout root (default: this script's parent)
  SETUP_HOST_VERSIONS_FILE   pin file (default: <root>/.devcontainer/tool-versions.env)
  SETUP_HOST_BIN_DIR         where binaries land (default: first writable of
                             /usr/local/bin, ${HOME}/bin)
  SETUP_HOST_NODE_PREFIX     prefix the pinned Node tarball is extracted into
                             (default: ${HOME}/.local)
  LAB_NO_SUDO=1              never call sudo (hermetic tests / restricted hosts)

Exit codes: 0 when every tool is present (--check, --dry-run, or a completed
install); 1 when a pin is missing, the pin file cannot be read, an install was
asked for and something stayed missing after the re-probe, or --check found a
tool missing.

!!! warning

    Safety: installs pinned release binaries, apt packages and pip packages only.
    It starts no stack, pulls no model weights, touches no model directory and
    runs no GPU job. sudo is used only for apt, and only when it is available.

### Command: setup-host

@description Install the host binaries the Bazel targets shell out to: bazelisk, shellcheck, shfmt, buildifier, pyright, mypy, node, git, python3.

```bash
Usage: bash scripts/setup-host.sh [--check | --dry-run]
```

!!! warning

    Safety: Installs pinned releases and pip packages; starts nothing, downloads
      no models, and runs no GPU job.

<!-- source: scripts/lib/blender_host.sh -->
## blender_host

Resolve a host Blender binary for Workbench dumps. Never in docker/Dockerfile.
Source after scripts/lib/common.sh (uses err). Not executable.

!!! warning

    Safety:
      Does not start Compose. Does not apt-install unless blender-install.sh
      is invoked. Does not weaken restart: "no", headroom, or download-limit.

<!-- source: scripts/lib/bug_report.sh -->
## bug_report helper

Turns a command-line or bazelisk failure into a bug report the operator can
file in one click. It is the host twin of the browser pack's "Report a bug"
button (custom_nodes/ez_feedback/): the same section headings, filled from
what the host can name without a live graph.

Two ways in:

  - automatic: die() in lib/common.sh, the manage.sh EXIT trap, and the
    gate()/slice traps in everything.sh and validate.sh call
    bug_report_hint, which stays quiet unless a human is watching.

  - explicit: `bazelisk run //:manage -- report-bug` prints the template,
    saves it, and prints the prefilled URL.

Nothing here submits anything. The prefilled URL is a handoff; the saved
markdown file is the complete artefact and the one to attach when the URL
says the body was shortened.

### Function `bug_report_hint`

```bash
Usage:
```

  source "$(dirname "$0")/lib/bug_report.sh"
  bug_report_hint "bazel" "bazelisk test //:test-all" 1 /tmp/test-all.log

!!! warning

    Safety: Read-only probes behind a timeout, one 0600 file under
      EZ_BUG_REPORT_DIR, and a URL string. No network, no sudo, no docker, no
      GPU, and .env is never read. Only the whitelisted keys below are printed,
      token-shaped values become [redacted], and $HOME becomes ~.

<!-- source: scripts/lib/check_tool.sh -->
## check_tool helper

Resilient tool checker used by lints/run_*.sh and CI installers.
By default, a missing tool prints a message and exits 0 so local runs can
continue when optional linters are not installed.

When CI=true or REQUIRE_LINT_TOOLS=1, a missing tool is fatal (exit 1).

### Function `check_tool`

```bash
Usage:
```

  source "$(dirname "$0")/../lib/check_tool.sh"
  check_tool shellcheck "apt install shellcheck"

!!! warning

    Safety: Read-only PATH probe. No GPU, Docker, or network.

<!-- source: scripts/lib/client_os.sh -->
### Function `detect_client_os`

<!-- source: scripts/lib/common.sh -->
## common

Shared logging, fatal helpers, and environment loading for ez-comfy-stack.

Purpose:
  Keep operator diagnostics consistent (prefixed; always on stderr) so stdout
  remains free for machine-readable data such as --json payloads.

Audience:
  Sourced by manage.sh and utilities after paths.sh. Not executable alone.

Style:
  Google Shell Style Guide (project deviations in docs/project-conventions.md).
  All error/status messages go to STDERR (Google S3).

<!-- source: scripts/lib/compose.sh -->
## compose

Docker Compose wrappers for the unified ComfyUI US-safe studio stack.

Purpose:
  Isolate every docker/compose invocation behind helpers that pin the project
  file (`docker/docker-compose.yml`) and project name (`ez-comfy`). This keeps
  manage.sh thin and makes hermetic tests able to inject COMPOSE_BIN mocks.

Audience:
  Sourced by manage.sh after paths.sh and common.sh.

Environment:
  MODELS_DIR, COMFY_PORT, MEM_LIMIT, MEM_RESERVATION - exported into compose
  COMPOSE_BIN - optional full command override for tests (space-separated ok)
  LAB_STACK_FOLLOW - 1 = stream logs until UI port is open (default 0: detach)

!!! warning

    Safety:
      stack_start does not ask for confirmation (caller must require_heavy_confirm).
      stack_start ignores SIGHUP so an SSH drop does not abort compose up.
      stack_start returns after up -d + verify; it does not stay bound to the shell.
      stack_cleanup_state removes named volumes but never deletes host MODELS_DIR.
      restart: "no" is unchanged - logout is not a reboot and does not auto-start.

<!-- source: scripts/lib/disk_scan.sh -->
## disk_scan

Read-only filesystem / docker survey helpers for disk-wizard.
Source after common.sh. Not executable.

!!! warning

    Safety:
      Does not delete. Realpath jail. Hermetic tests set LAB_HERMETIC=1 and
      DISK_WIZARD_HOME so $HOME is never walked on a developer laptop.

<!-- source: scripts/lib/films.sh -->
## films

Shared film catalog helpers for host utilities (slug, cap, shot count).

Purpose:
  One lookup for shipped film ids so concat / accept / compile / print-shot
  do not copy go-see|still-here|switchyard case maps. Reads
  custom_nodes/ez_film/catalog.py via python3.

Audience:
  Sourced by film utilities after common.sh. Requires REPO_ROOT.

Style:
  Google Shell Style Guide (project deviations in docs/project-conventions.md).

<!-- source: scripts/lib/models.sh -->
## models

Shared keep-set / realpath / MODELS_DIR safety for reap-models.

Audience: sourced by reap-models.sh and models-manifest.sh.

<!-- source: scripts/lib/occupancy.sh -->
## occupancy

Mode machine for one heavy GPU job on GB10.
Source after scripts/lib/compose.sh. Not executable.

!!! warning

    Safety:
      One heavy GPU job: klein / trellis / wan / ltx, or host NVENC, or llm-desk.
      blender-desk is Workbench after POST /free (parked Comfy), not a second CUDA job.
      llm-desk is host llama-server after POST /free, XOR with blender-desk and visual.
      Does not weaken restart: "no", mem_limit 90g, or headroom.

<!-- source: scripts/lib/paths.sh -->
## paths

Path resolution helpers for ez-comfy-stack operator scripts and utilities.

Purpose:
  Provide a single way to locate the repository root, Docker Compose file, and
  shared model cache without hard-coding absolute paths.

Audience:
  Sourced by entry scripts under scripts/ and scripts/utilities/. Not executable.

Style:
  Follows the Google Shell Style Guide with project deviations documented in
  docs/project-conventions.md (notably #!/usr/bin/env bash).

Environment:
  REPO_ROOT   - optional override for the repository root (must be a directory)
  MODELS_DIR  - optional override for the shared model cache (default /mnt/models)

<!-- source: scripts/lib/progress.sh -->
## progress

Shared operator progress (bars, heartbeats, ffmpeg) for ez-comfy-stack.
Sourced from common.sh after log/warn/err. Not executable alone.

Contract: live updates on stderr only. Stdout stays --json / data.
TTY rewrites one line; non-TTY (CI, pipes) emits periodic newlines.

<!-- source: scripts/lib/safety.sh -->
## safety

Preflight checks, heavy confirmation, and host headroom for remote Spark safety.

Purpose:
  DGX Spark hosts are often operated over the internet without physical access.
  Starting a 90 GiB-class ComfyUI stack without free RAM/disk headroom can make
  SSH unresponsive. This library enforces explicit operator consent and minimum
  free resources before heavy work begins.

Invariants:

  - Heavy workloads never auto-start (Compose restart policy is "no"; this lib
    only gates explicit start paths).

  - Interactive start requires typing "yes" (case-insensitive full word).

  - Non-interactive automation requires LAB_NON_INTERACTIVE=1 and a matching
    LAB_CONFIRM_TOKEN (yes for start, DELETE for cleanup).

Audience:
  Sourced by manage.sh (and tests). Depends on common.sh (log/warn/err) and
  paths.sh (lab_models_dir) being available in the caller.

Environment (defaults applied if unset):
  MIN_HOST_FREE_GIB   - minimum free host RAM in GiB (default 28)
  MIN_DISK_FREE_GIB   - minimum free disk on models path in GiB (default 40)
  MEM_LIMIT           - Docker mem_limit string, e.g. 90g (default 90g)
  LAB_MOCK_FREE_MEM_GIB / LAB_MOCK_DISK_FREE_GIB - hermetic test overrides
  LAB_NON_INTERACTIVE / LAB_CONFIRM_TOKEN - automation confirm path

<!-- source: scripts/utilities/agent-model.sh -->
## agent-model

Host launcher for the optional Qwen3.8-Flash-Next editing agent: the
MiaAI-Lab TensorFold recipe pinned to one commit lane, run on a single
DGX Spark as a unified-memory co-tenant beside ComfyUI.

This utility owns the operator path only: preflight, consent, the pinned
clone/update, the co-tenant profile env, and the recipe's own start.sh /
stop.sh. The recipe owns the container and the weights.

```bash
Usage:
  bazelisk run //scripts:run-utility -- agent-model status [--json]
  bazelisk run //scripts:run-utility -- agent-model run
  bazelisk run //scripts:run-utility -- agent-model stop

```

Environment:
  AGENT_MODEL_HOME, AGENT_MODEL_REPO, AGENT_MODEL_REF, AGENT_MODEL_PORT,
  AGENT_MODEL_HOST (or HOST), AGENT_MODEL_READY_S, AGENT_MODEL_MIN_DISK_GB,
  AGENT_MODEL_MIN_MEM_GIB, AGENT_MODEL_MEMINFO_FILE, AGENT_MODEL_ASSUME_YES,
  AGENT_MODEL_POLL_INTERVAL_S, AGENT_MODEL_CURL_MAX_TIME_S, HF_HOME,
  COMFY_OUTPUT_DIR, LAB_NON_INTERACTIVE, LAB_CONFIRM_TOKEN, and the external
  command indirections AGENT_MODEL_{GIT,DOCKER,CURL,DF}_BIN.

!!! warning

    Safety:
      Bind 127.0.0.1 only - a non-loopback HOST is refused. Heavy confirm before
      the ~160 GB download. Refuses while a heavy GPU occupancy mode (wan / ltx /
      trellis / klein) holds the Spark. Does not start Compose. Does not touch
      restart: "no", mem_limit, or the headroom preflight.

Exit codes:
  0 ok; 1 usage or general error; 2 occupancy refuse; 4 preflight refuse
  (tool, bind, disk, memory); 5 the operator declined the heavy confirm.

### Command: agent-model

<!-- source: scripts/utilities/album-render.sh -->
## album-render

Queue one shipped music album on local ComfyUI, then zip the folder.

Purpose:
  One-go album: optional Klein cover, then each ACE-Step track, then pack.
  Sequential occupancy (klein XOR audio). Does not start compose. Each POST
  sends the graph the Detail ladder overlaid, so a CLI run posts what the
  browser would queue.

```bash
Usage:
  bazelisk run //scripts:run-utility -- album-render status [--json]
  bazelisk run //scripts:run-utility -- album-render run --album ARTIST/SLUG
```

      [--art skip|upload|generate] [--image FILE] [--out DIR]
      [--quality RUNG] [--dry-run]

```bash
  bazelisk run //scripts:run-utility -- album-render pack --album ARTIST/SLUG [--out DIR]

```

Environment:
  COMFY_OUTPUT_DIR, COMFY_PORT (default 8188), COMFY_URL, REPO_ROOT
  EZ_QUALITY - Detail rung (draft|standard|final) when --quality is absent
  (empty = the rung the graph records, else standard)

!!! warning

    Safety:
      Does not start Docker. Does not change restart: "no". Sequential Queue.
      generate unloads models (POST /free) between cover and tracks.

Exit codes:
  0 success / dry-run; 1 usage / missing compose / quality overlay / queue
  failure.

### Command: album-render

<!-- source: scripts/utilities/asset-ls.sh -->
## asset-ls

Read-only Asset Bible catalog (status-like). Lists slugs under
COMFY_OUTPUT_DIR/assets. Does not download, Queue, or write.

```bash
Usage:
  bazelisk run //scripts:run-utility -- asset-ls [--json] [--output-dir DIR]

```

Environment:
  COMFY_OUTPUT_DIR - default catalog is ${COMFY_OUTPUT_DIR}/assets

!!! warning

    Safety:
      Assets are outputs, never MODELS_DIR. Occupancy unchanged.

### Command: asset-ls

<!-- source: scripts/utilities/audio-still-video.sh -->
## audio-still-video

Mux a user-supplied still with an audio master into a YouTube-ready MP4.
Host ffmpeg (libx264 stillimage + AAC). Does not change audio lab graphs.

Purpose:
  After Queue, turn FLAC/MP3 + a cover/thumbnail into H.264+AAC with
  +faststart so YouTube ingest accepts a still-image video.

```bash
Usage:
  bazelisk run //scripts:run-utility -- audio-still-video status [--json]
  bazelisk run //scripts:run-utility -- audio-still-video run --audio FILE --image FILE [--out FILE]
```

      [--size 1920x1080|1280x720|1080x1920] [--fit letterbox|crop|stretch]
      [--loudnorm off|youtube] [--dry-run]

Environment:
  COMFY_OUTPUT_DIR (not required; default --out is next to --audio)

!!! warning

    Safety:
      Does not start Docker. CPU encode; compose may stay up. Fails if ffmpeg
      is missing. Does not load ACE-Step / Klein / Wan / LTX.

Exit codes:
  0 success or dry-run; 1 usage / missing ffmpeg / mux failure.

### Command: audio-still-video

<!-- source: scripts/utilities/blender-guide.sh -->
## blender-guide

Occupancy-gated Blender dump of an ez.guide.shot.v1 pack (clay / depth /
first+last at 1280x704, 120 frames @ 24 fps). Never in docker/Dockerfile.

```bash
Usage:
  bazelisk run //scripts:run-utility -- blender-guide --film go-see --shot 12 [--blend FILE]
  bazelisk run //scripts:run-utility -- blender-guide --engine blender --film go-see --shot 12

```

!!! warning

    Safety:
      Host GPU job. Dies with exit 2 if compose is up. Does not start Comfy.
      Software ffmpeg mux (pack-frames.sh) - not NVENC.

Exit codes:
  0 success; 1 usage / missing blender / QC fail; 2 compose running

### Command: export-guides

<!-- source: scripts/utilities/blender-install.sh -->
## blender-install

Host apt install of Ubuntu blender for Workbench dumps. Never in
docker/Dockerfile. Occupancy does not install Blender.

```bash
Usage:
  bazelisk run //scripts:run-utility -- blender-install
  bazelisk run //:manage -- blender-install

```

!!! warning

    Safety:
      Host package only. Does not start Compose. Does not weaken restart: "no",
      headroom, or download-limit clear-on-exit. Does not fetch unofficial
      aarch64 CUDA tarballs.

Environment:
  BLENDER_BIN, LAB_MOCK_BLENDER_INSTALL, LAB_MOCK_BLENDER_BIN_DIR, LAB_NO_SUDO

### Command: blender-install

<!-- source: scripts/utilities/blender-llm.sh -->
## blender-llm

Optional on-box Qwen3-4B CPU client for blender-mcp. Fail-soft: if host
llama.cpp is missing, print the Path D hint (laptop MCP client).
Never GPU-offload. Never in docker/Dockerfile.

```bash
Usage:
  bazelisk run //scripts:run-utility -- blender-llm "greybox mug on a table"
```

### Command: blender-llm

<!-- source: scripts/utilities/blender-mcp.sh -->
## blender-mcp

In-tree Blender MCP (typed tools, no execute_code, no telemetry).
Host only - never in docker/Dockerfile. bpy tools require blender-desk.

```bash
Usage:
  bazelisk run //scripts:run-utility -- blender-mcp [--stdio]
  bazelisk run //scripts:run-utility -- blender-mcp --list-tools
  bazelisk run //scripts:run-utility -- blender-mcp --call TOOL [JSON]
```

### Command: blender-mcp

<!-- source: scripts/utilities/blender-stills.sh -->
## blender-stills

Occupancy-gated Blender dump of an ez.guide.still.v1 plate (single-frame
clay / depth / canny at creator sizes). Never in docker/Dockerfile.

```bash
Usage:
  bazelisk run //scripts:run-utility -- blender-stills --film go-see --plate mug --blend FILE
  bazelisk run //scripts:run-utility -- blender-stills --film go-see --plate mug --size 1024x1024

```

!!! warning

    Safety:
      Host GPU job. Dies with exit 2 if compose is up. Does not start Comfy.
      --install-inputs copies first.png into COMFY_OUTPUT_DIR/input (compose may stay up).

Exit codes:
  0 success; 1 usage / missing blender / QC fail; 2 compose running

### Command: blender-stills

<!-- source: scripts/utilities/blender.sh -->
## blender

Host Blender sidecar. Dies if compose is a heavy job (occupancy).
blender-desk (parked via POST /free) allows Workbench. Never in
docker/Dockerfile - GB10 DCC stays on the host. See docs/occupancy.md.

```bash
Usage:
  bazelisk run //scripts:run-utility -- blender [--] [blender args]
```

### Command: blender

<!-- source: scripts/utilities/compile-film.sh -->
## compile-film

Compile workflows/shorts/{film}.shots.yaml into films/<slug>/ jobstore.

Purpose:
  Emit film.yaml, state.json (18 pending shots), and shots/NN.json stubs
  from the YAML bible. Does not Queue Comfy. Does not start Docker.

```bash
Usage:
  bazelisk run //scripts:run-utility -- compile-film FILM

```

Environment:
  COMFY_OUTPUT_DIR - default /mnt/comfy-output

Exit codes:
  0 success; 1 usage / parse error

### Command: compile-film

<!-- source: scripts/utilities/compress-cinema-clip.sh -->
## compress-cinema-clip

Re-encode a Cinema Rack illustration MP4 to muted 854x480 H.264 and
write a JPEG poster. Host ffmpeg. Does not start Docker.

Purpose:
  Keep encyclopedia clips small enough for Git LFS (target <=512KiB).

```bash
Usage:
  bazelisk run //scripts:run-utility -- compress-cinema-clip --in FILE --out FILE
```

      [--poster FILE] [--crf 28] [--max-bytes 524288] [--dry-run]

!!! warning

    Safety:
      Does not start Docker. CPU encode; compose may stay up. Fails if
      ffmpeg is missing.

Exit codes:
  0 success or dry-run; 1 usage / missing ffmpeg / size cap.

### Command: compress-cinema-clip

<!-- source: scripts/utilities/concat-shots.sh -->
## concat-shots

Concatenate approved 5 s lab MP4s with ffmpeg (host / spark-farm fallback).

Purpose:
  Concatenate approved 5.00 s lab MP4s. Default glob is six ez_shot_01..06
  files. --film joins a catalog film in beat/shot order (18x5s / 90s, or
  90x5s / 450s) and caps at the film's publish_cap_s. Video is
  libx264 CRF 18 (stream-copy fallback); audio is AAC + YouTube loudnorm +
  faststart (same contract as EZFilmConcat).

```bash
Usage:
  bazelisk run //scripts:run-utility -- concat-shots [--dir DIR] [--out FILE] [--dry-run|--yes]
  bazelisk run //scripts:run-utility -- concat-shots --files a.mp4,b.mp4 [--out FILE]
  bazelisk run //scripts:run-utility -- concat-shots --film FILM [--yes]
  bazelisk run //scripts:run-utility -- concat-shots --film go-see --xfade 10 --yes

```

Environment:
  COMFY_OUTPUT_DIR - default /mnt/comfy-output
  Default glob: ez_shot_0{1..6}*.mp4
  --film: ez_<slug>_b{1..beats}_s{1..3}_ltx_video*.mp4 (prefers *-audio.mp4; fallback _wan_video)
  --cap-seconds: publish cap (default from catalog, else 90)

!!! warning

    Safety:
      Does not start Docker. Dry-run by default unless --yes.

Exit codes:
  0 success / dry-run; 1 usage or ffmpeg failure.

### Command: concat-shots

<!-- source: scripts/utilities/disk-wizard.sh -->
## disk-wizard

Guided, plan-first reclaim for leftover AI experiment files on a DGX Spark.
Does not overload manage.sh cleanup (volume-only) or reap-models (MODELS_DIR).

```bash
Usage:
  bazelisk run //scripts:run-utility -- disk-wizard --plan
  bazelisk run //scripts:run-utility -- disk-wizard --json
  bazelisk run //scripts:run-utility -- disk-wizard --apply --yes
  bazelisk run //scripts:run-utility -- disk-wizard restore --from .disk-quarantine/<utc>

```

!!! warning

    Safety:
      Default is --plan (read-only). --apply requires --yes.
      Review-class items quarantine. Dangerous / keep-set / ez-comfy-state refused.
      Never offers docker system prune -a --volumes.
      Does not weaken restart: no, start confirm, headroom, or download-limit.

### Command: disk-wizard

<!-- source: scripts/utilities/download-3d.sh -->
## download-3d

Opt-in 3D packs: native Comfy-Org TRELLIS.2 INT8 (MIT, no nvdiffrast),
DA3-BASE (Apache), and the BiRefNet matte that preps a photo for image-to-3D
(MIT, opt-in, feeds the EZCutout node). Never part of download-models.
occupancy enter trellis first (unload LTX). SuperSplat is a host viewer
(docs/splat-sidecar.md).

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-3d status|run [--tier trellis2|da3-base|birefnet|all] [--json]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      Occupancy: do not coreside with LTX/Wan denoise. DA3-LARGE is refused.

### Command: download-3d

<!-- source: scripts/utilities/download-dreamx.sh -->
## download-dreamx

Opt-in DreamX-Creator 1.0 (Apache joint AV). Never DreamX-World.
Not download-models. Unload LTX first.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-dreamx status|run [--tier creator|all] [--json]
```

### Command: download-dreamx

<!-- source: scripts/utilities/download-dub.sh -->
## download-dub

Opt-in Hugging Face pull for US-safe dub (ASR + multilingual clone) weights.

Purpose:
  Selective download of Silero VAD, faster-whisper large-v3, and Chatterbox
  Multilingual V3. Never part of download-models. Missing pack is not a
  doctor failure.

Audience:
  Operators on the Spark host. Prefer manage.sh download-dub.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-dub status|run|cleanup [--tier asr|clone|all] [--json]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      Opt-in only. Use download-limit wrap on remote SSH.
      Refuses F5-TTS, XTTS, Fish, MiniMax H3, NLLB, SeamlessM4T, Wav2Lip,
      TTS-Audio-Suite, celebrity clone flags.

Exit codes:
  0 success; 1 usage/tier/CLI errors.

### Command: download-dub

<!-- source: scripts/utilities/download-image.sh -->
## download-image

Download Apache FLUX.2 Klein 4B (and optional stills) into MODELS_DIR.

Purpose:
  Selective Hugging Face pull for the studio still generator.
  Default: Klein 4B distilled FP8 + Qwen3-4B TE + flux2 VAE (Apache 2.0).
  Opt-in FLUX Non-Commercial: 9b / 9b-base / 9b-nvfp4 / flux2-dev (gated, not YouTube-ok).
  Opt-in FLUX 3 Image Klein (Kommunity, gated, revision-pinned):
  flux3 / flux3-base / flux3-nvfp4 / flux3-bf16 / flux3-te / flux3-pup.
  Opt-in Qwen Image 2.1 (Qwen Research License, public ungated repos, revision-pinned):
  qwen-image / qwen-image-turbo / qwen-image-nvfp4 / qwen-image-turbo-nvfp4 plus the
  shared companions qwen-image-te / qwen-image-vae. Klein 4B stays the Apache default;
  the pinned ComfyUI (v0.50.0) loads these natively (upstream support landed in v0.37.0).

Audience:
  Operators on the Spark host. Prefer manage.sh download-models.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-image status [--tier fast|nvfp4|base|zimage|all|9b|9b-base|9b-nvfp4|small-vae|flux2-dev|flux3|flux3-base|flux3-nvfp4|flux3-bf16|flux3-te|flux3-pup|qwen-image|qwen-image-turbo|qwen-image-nvfp4|qwen-image-turbo-nvfp4|qwen-image-te|qwen-image-vae] [--json]
  bazelisk run //scripts:run-utility -- download-image run [--tier ...]
  bazelisk run //scripts:run-utility -- download-image cleanup [--tier ...] [--dry-run|--yes]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      Large downloads - use download-limit wrap on remote SSH.

Exit codes:
  0 success; 1 usage/tier/CLI errors.

### Command: download-image

<!-- source: scripts/utilities/download-limit.sh -->
## download-limit

Limit host download bandwidth so multi-GB model pulls cannot starve remote SSH.

Purpose:
  Apply kernel traffic shaping via wondershaper on the default-route interface.
  Supports fixed Mbps caps and an **auto** mode that measures download Mbps
  (duration HTTP probe first, then Ookla, then speedtest-cli) and applies
  floor(0.85 x measured_download_mbps). Auto measurements are cached 24h on the
  host (not MODELS_DIR). Apply is verified via tc qdisc (or mocks).
  The wrap subcommand always clears limits on EXIT/INT/TERM so a killed download
  cannot leave the host permanently throttled. If apply fails, wrap soft-fails
  (warn + continue unthrottled) unless DOWNLOAD_LIMIT_REQUIRE=1.

Audience:
  Operators on remotely managed DGX Spark nodes; also invoked by manage.sh
  download-models.

```bash
Usage:
```

  download-limit.sh status [--json] [--refresh]
  download-limit.sh run --limit auto|N [--fallback N] [--refresh]
  download-limit.sh clear
  download-limit.sh wrap --limit auto|N [--refresh] -- <command...>

Requirements:

  - sudo (unless LAB_NO_SUDO=1 for mocks)

  - wondershaper (best-effort auto-install on apt/dnf/pacman)

  - HTB/sch_* kernel modules for real shaping

  - speedtest-cli or Ookla speedtest for auto mode (optional with fallback)

Test hooks:
  LAB_MOCK_IFACE, LAB_MOCK_WONDERSHAPER, LAB_MOCK_SPEEDTEST_MBPS,
  LAB_MOCK_HTTP_SPEED_MBPS, LAB_MOCK_LIMITS_ACTIVE, LAB_NO_SUDO,
  DOWNLOAD_LIMIT_REQUIRE, DOWNLOAD_LIMIT_CACHE_DIR, DOWNLOAD_LIMIT_CACHE_TTL_SEC

Units:
  Limits are megabits per second (Mbps), not MB/s. 40 Mbps ~ 5 MB/s.
  Wondershaper rates are clamped to a legal HTB kbps range.

Exit codes:
  0 success (or wrap soft-fail with command success); 1 invalid args,
  missing interface, or hard apply failure (run / REQUIRE wrap).

### Command: download-limit

<!-- source: scripts/utilities/download-llm.sh -->
## download-llm

Download on-box GGUF packs: default prompt-enhance 4B, optional 35B desk.

Purpose:
  Selective Hugging Face pull. Apache 2.0. File-level include - not the
  full Unsloth GGUF tree. Default enhance pack is part of download-models.
  Opt-in qwen36-35b-a3b is occupancy llm-desk only (not download-models).
  Opt-in describe is Qwen2.5-VL-3B + mmproj for EZImageDescribe.

Audience:
  Operators on the Spark host. Prefer manage.sh download-llm / download-models.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-llm status|run|cleanup|link [--tier enhance|qwen36-35b-a3b|describe|all] [--json]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      enhance ~3 GB (in download-models). 35B ~23 GB opt-in. Use download-limit
      wrap on remote SSH. Does not weaken restart: "no", headroom, or
      download-limit clear-on-exit.

Exit codes:
  0 success; 1 usage/tier/CLI errors.

### Command: download-llm

<!-- source: scripts/utilities/download-longcat.sh -->
## download-longcat

Opt-in LongCat-Video (MIT). Second stack, not download-models.
Context-parallel two-Spark only behind LAB_ALLOW_CONTEXT_PARALLEL=1.
NCCL is out of this sample stack.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-longcat status|run [--tier video|avatar|all] [--json]
```

### Command: download-longcat

<!-- source: scripts/utilities/download-ltx.sh -->
## download-ltx

Download LTX-2.5 distilled INT8-convrot (default) or LTX-2.3 fallback.

Purpose:
  Fetch the small distilled AV set for lab graphs (not the 400 GB monorepo).
  Default 2.5: Lightricks/LTX-2.5 INT8-convrot + Gemma4-with-proj + VAEs.
  Fallback 2.3: Kijai/LTX2.3_comfy distilled FP8 + Gemma 3 DualCLIP.
  LTX Community License ($10M company-revenue cap) - not Apache. Gated HF.

Audience:
  Operators preparing a Spark host for manage.sh start. Prefer
  manage.sh download-models for throttled sequential flux+ltx pulls.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-ltx status [--tier 2.5|2.3|balanced|quality|gemma|iclora|all] [--json]
  bazelisk run //scripts:run-utility -- download-ltx run [--tier ...]
  bazelisk run //scripts:run-utility -- download-ltx cleanup [--tier ...] [--dry-run|--yes]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD - same semantics as download-flux.
  LTX_FULL_REPO=1 - download entire Kijai/LTX2.3_comfy snapshot (all variants).

!!! warning

    Safety:
      Multi-GB transfer - use download-limit when on remote SSH.
      cleanup defaults to --dry-run; --yes deletes only non-selective files under
      the tier local-dir (never other MODELS_DIR trees like FLUX).

Exit codes:
  0 success; 1 usage/tier/CLI errors.

### Command: download-ltx

<!-- source: scripts/utilities/download-music.sh -->
## download-music

Opt-in Hugging Face pull for US-safe local ACE-Step music weights.

Purpose:
  Selective download of ACE-Step 1.5 turbo AIO (default) and optional XL
  split files. Never part of download-models. Turbo reuses the podcast
  acestep snapshot so the ~10 GB AIO is not pulled twice.

Audience:
  Operators on the Spark host. Prefer manage.sh download-music.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-music status|run|cleanup [--tier turbo|xl|all] [--json]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      Opt-in only. Use download-limit wrap on remote SSH.
      Refuses MiniMax Music 3, MiniMax H3, Suno, Udio, Stable Audio partner.

Exit codes:
  0 success; 1 usage/tier/CLI errors.

### Command: download-music

<!-- source: scripts/utilities/download-pack.sh -->
## download-pack

Fetch one locked model pack from config/model-packs.json. Every pack is
opt-in and default: false; the default download-models pack is unchanged.
Routes each file by the lock's `dest`, never by guessing from the filename.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-pack list
  bazelisk run //scripts:run-utility -- download-pack status --pack rife [--json]
  bazelisk run //scripts:run-utility -- download-pack run --pack rife
  bazelisk run //scripts:run-utility -- download-pack cleanup --pack rife

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      `capped` packs need --accept-license <id>; `deferred` packs are refused.
      There is no --all: the open set alone is about 426 GB.

### Command: download-pack

<!-- source: scripts/utilities/download-podcast.sh -->
## download-podcast

Opt-in Hugging Face pull for US-safe local podcast weights.

Purpose:
  Selective download of Kokoro ONNX (analog), native ACE-Step 1.5 beds,
  and optional Chatterbox / Qwen3-TTS extras. Never part of download-models.

Audience:
  Operators on the Spark host. Prefer manage.sh download-podcast.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-podcast status|run|cleanup [--tier analog|acestep|chatterbox|qwen3tts|all] [--json]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      Opt-in only. Use download-limit wrap on remote SSH.
      Refuses F5-TTS, XTTS, Fish, MiniMax H3, Music 3, TTS-Audio-Suite, OldTimeRadio.

Exit codes:
  0 success; 1 usage/tier/CLI errors.

### Command: download-podcast

<!-- source: scripts/utilities/download-restore.sh -->
## download-restore

Opt-in post-concat restore pack (SeedVR2-3B Apache). Never part of
download-models. Unload Comfy denoise first (occupancy).

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-restore status [--tier seedvr2-3b] [--json]
  bazelisk run //scripts:run-utility -- download-restore run [--tier seedvr2-3b]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      ~15 GB. Not default. Do not coreside with LTX/Wan denoise.

### Command: download-restore

<!-- source: scripts/utilities/download-wan.sh -->
## download-wan

Download Apache Wan 2.2 Comfy-Org split files into MODELS_DIR.

Purpose:
  Selective pull of Wan 2.2 TI2V-5B (default silent motion) plus optional A14B
  and Fun InP A14B (first-last-frame, Apache). Not the whole Comfy-Org monorepo.
  No Wan 2.5+ API models.

Audience:
  Operators on the Spark host. Prefer manage.sh download-models.

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-wan status [--tier 5b|a14b|fun-inp|all] [--json]
  bazelisk run //scripts:run-utility -- download-wan run [--tier ...]
  bazelisk run //scripts:run-utility -- download-wan cleanup [--tier ...] [--dry-run|--yes]

```

Environment:
  MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD

!!! warning

    Safety:
      Large downloads - use download-limit wrap on remote SSH.

Exit codes:
  0 success; 1 usage/tier/CLI errors.

### Command: download-wan

<!-- source: scripts/utilities/dub-fetch.sh -->
## dub-fetch

Optional URL ingest for the dub lane (yt-dlp). Writes into COMFY_OUTPUT_DIR/input.

Purpose:
  Pull operator-owned / licensed media into COMFY_OUTPUT_DIR/input so
  EZDubIngest Source file can select it. YouTube ToS still applies.
  Not baked into the Docker image.

Audience:
  Operators on the Spark host.

```bash
Usage:
  bazelisk run //scripts:run-utility -- dub-fetch status|run --url URL [--out DIR]

```

Environment:
  COMFY_OUTPUT_DIR, LAB_MOCK_YT_DLP

!!! warning

    Safety:
      Opt-in. Does not start Docker. Refuses empty/non-http URLs.
      Does not commit cookies. Occupancy unchanged.

Exit codes:
  0 success; 1 usage / missing yt-dlp / fetch failure.

### Command: dub-fetch

<!-- source: scripts/utilities/edit-mcp.sh -->
## edit-mcp

In-tree editing-lane MCP: host thin client of the ComfyUI /ez_edit routes.
One typed tool per protocol.TOOL_CATALOG name, one HTTP call per tool.
No execute_code, no telemetry, no arbitrary fetch_url, no Queue of its own.

```bash
Usage:
  bazelisk run //scripts:run-utility -- edit-mcp [--stdio]
  bazelisk run //scripts:run-utility -- edit-mcp --list-tools
  bazelisk run //scripts:run-utility -- edit-mcp --call TOOL [JSON]
  bazelisk run //scripts:run-utility -- edit-mcp status [--json]

```

The ComfyUI origin is EZ_EDIT_COMFY_URL, else http://127.0.0.1:${COMFY_PORT:-8188}.

### Command: edit-mcp

<!-- source: scripts/utilities/export-song.sh -->
## export-song

Hand a generated or imported song over to a human sequencer: MIDI, MusicXML,
the timeline JSON, per-lane MIDI and band-limited WAV stems, and an import
guide, all in one bundle folder.

Purpose:
  The stack prototypes a track with AI. Finishing it needs the notes, not a
  flattened mix, so this verb runs the stdlib transcriber over one master and
  writes the whole DAW hand-off at once. CPU only; no GPU, no ComfyUI queue.

```bash
Usage:
  bazelisk run //scripts:run-utility -- export-song AUDIO OUT_DIR
  bazelisk run //scripts:run-utility -- export-song AUDIO OUT_DIR --title NAME
  bazelisk run //scripts:run-utility -- export-song AUDIO OUT_DIR --no-stems
  bazelisk run //scripts:run-utility -- export-song AUDIO OUT_DIR --no-quantize

```

Flags:
  AUDIO              master audio file to convert (wav, flac, mp3, m4a)
  OUT_DIR            folder the bundle is written into (created if missing)
  --title NAME       song title, defaulting to the file's tag or filename
  --beats-per-bar N  bar length used when engraving the MusicXML (default 4)
  --no-stems         skip the band-limited WAV stems
  --no-quantize      keep the transcriber's raw note timing

Environment:
  COMFY_OUTPUT_DIR   suggested parent for OUT_DIR when the operator passes none

Outputs:
  <OUT_DIR>/<slug>/ with <slug>.mid, <slug>.musicxml, timeline.json,
  stems/NN-<lane>.{mid,wav}, audio/<master>, project.md, manifest.json.

!!! warning

    Safety:
      Read-only on the input. Does not start Docker, does not queue ComfyUI, does
      not touch occupancy, restart: "no", or the headroom preflight. ffmpeg and
      ffprobe are required on PATH and are the only external commands.

Exit codes:
  0 bundle written; 1 bad arguments, missing master, or a failed probe.

### Command: export-song

<!-- source: scripts/utilities/film-accept.sh -->
## film-accept

Fail-closed accept gate before 90s concat (duration, 1280x704, LTX audio).

```bash
Usage:
  bazelisk run //scripts:run-utility -- film-accept go-see|still-here|switchyard

```

Environment:
  COMFY_OUTPUT_DIR

### Command: film-accept

<!-- source: scripts/utilities/film-animatic.sh -->
## film-animatic

Cheap 90s animatic from clay.mp4 or held stills. Host ffmpeg, no GPU.
May run while compose is up. Reads guides/<film-id>/ (go-see), the same
directory blender-guide writes. Uses guides/<output-prefix>/ (gosee) only
when the film-id directory is absent. films/<prefix>/ is unchanged.

```bash
Usage:
  bazelisk run //scripts:run-utility -- film-animatic --film SLUG [--yaml PATH] [--guides DIR]

```

Exit codes:
  0 written; 1 usage / missing sources / ffmpeg fail.

### Command: film-animatic

<!-- source: scripts/utilities/film-export-otio.sh -->
## film-export-otio

Write films/<slug>/publish/<slug>.otio from jobstore state.json.

```bash
Usage:
  bazelisk run //scripts:run-utility -- film-export-otio go-see|still-here|switchyard

```

Environment:
  COMFY_OUTPUT_DIR

### Command: film-export-otio

<!-- source: scripts/utilities/film-proxies.sh -->
## film-proxies

Host h264_nvenc proxies for a film jobstore. Never rewrite masters.

```bash
Usage:
  bazelisk run //scripts:run-utility -- film-proxies go-see|still-here|switchyard [--yes]

```

!!! warning

    Safety:
      Refuses if compose comfyui is running. Dry-run by default.
      Proxies are 960x528 ~2 Mbps under films/<slug>/proxies/.

### Command: film-proxies

<!-- source: scripts/utilities/house-views.sh -->
## house-views

Occupancy-gated Blender dump of an ez.house.views.v1 pack (ten Instagram
4:5 Workbench clay + depth stills + greybox GLB). Never in docker/Dockerfile.

```bash
Usage:
  bazelisk run //scripts:run-utility -- house-views --slug lab-penthouse
  bazelisk run //scripts:run-utility -- house-views --slug lab-penthouse --layout FILE

```

!!! warning

    Safety:
      Host GPU job. Dies with exit 2 if compose is up. Does not start Comfy.
      Do not weaken restart: "no", headroom, or download-limit clear-on-exit.

Exit codes:
  0 success; 1 usage / missing blender / QC fail; 2 compose running

### Command: house-views

<!-- source: scripts/utilities/icon-pack.sh -->
## icon-pack

Build a sellable Android adaptive-icon pack from the in-tree catalog: one
vector foreground plus density-rasterized PNGs per app, the launcher content
provider JSON, the drawable sets Play requires, and a listing draft.

Purpose:
  Turning a set of app icons into a shippable pack is mostly compliance

```bash
  work - adaptive layers, every launcher density, the appfilter XML, the
```

  512 px store icon. This verb owns that structure; the catalog owns which
  apps exist and how each glyph is drawn.

```bash
Usage:
  bazelisk run //scripts:run-utility -- icon-pack --out DIR
  bazelisk run //scripts:run-utility -- icon-pack --out DIR --icon SLUG
  bazelisk run //scripts:run-utility -- icon-pack --out DIR --category NAME
  bazelisk run //scripts:run-utility -- icon-pack --catalog FILE --out DIR
  bazelisk run //scripts:run-utility -- icon-pack --validate-only --out DIR
  bazelisk run //scripts:run-utility -- icon-pack --scaffold new-app-slug

```

Flags:
  --out DIR           project directory to write
  --catalog FILE      operator JSON merged over the shipped catalog
  --icon SLUG         publish only this slug (repeatable)
  --category NAME     publish only this category (repeatable)
  --art-dir DIR       directory of <slug>.png master art to prefer
  --pack-name NAME    pack name for the listing and strings
  --pack-version VER  pack version for the manifest
  --validate-only     run the compliance gate over a built pack and report
  --scaffold SLUG     print the override row a new app needs, then exit
  --name LABEL        human label used with --scaffold
  --package ID        application id used with --scaffold
  --glyph ID          recipe id used with --scaffold
  --dry-run           report the file list, write nothing

Environment:
  COMFY_OUTPUT_DIR   suggested parent for --out when the operator passes none

!!! warning

    Safety:
      Does not start Docker, does not queue ComfyUI, does not touch occupancy or
      the headroom preflight. Writes only inside --out. Never embeds a trademarked
      logo: the catalog holds generated geometric recipes only.

Exit codes:
  0 pack written or gate clean; 1 usage error or a compliance failure.

### Command: icon-pack

<!-- source: scripts/utilities/llm-sidecar.sh -->
## llm-sidecar

Host llama-server for the opt-in Qwen3.6-35B-A3B writing desk.
Occupancy llm-desk is the public path. Never in docker/Dockerfile.

```bash
Usage:
  bazelisk run //scripts:run-utility -- llm-sidecar status [--json]
  bazelisk run //scripts:run-utility -- llm-sidecar start
  bazelisk run //scripts:run-utility -- llm-sidecar stop

```

Environment:
  MODELS_DIR, COMFY_OUTPUT_DIR, EZ_LLM_SIDECAR_PORT, EZ_LLM_SIDECAR_CTX,
  EZ_LLM_SIDECAR_HOST, LAB_MOCK_LLAMA_SERVER, LAB_HERMETIC

!!! warning

    Safety:
      Bind 127.0.0.1 only. GPU-offload is allowed here (llm-desk XOR).
      Does not start Compose. Does not GPU-offload the in-canvas 4B.

### Command: llm-sidecar

<!-- source: scripts/utilities/models-manifest.sh -->
## models-manifest

status | keep-set | render for config/model-manifest.yaml

```bash
Usage:
  bazelisk run //scripts:run-utility -- models-manifest status|keep-set|render
```

### Command: models-manifest

<!-- source: scripts/utilities/nvenc-preview.sh -->
## nvenc-preview

Host h264_nvenc preview encode. Never rewrite film masters.

Purpose:
  Encode a preview MP4 with the Spark NVENC engine when ComfyUI is stopped
  so preview encode does not fight LTX/Wan denoise for the encoder.

```bash
Usage:
  bazelisk run //scripts:run-utility -- nvenc-preview --in MASTER.mp4 --out PREVIEW.mp4 [--yes]

```

!!! warning

    Safety:
      Refuses if compose comfyui is running. Dry-run by default.
      Does not start Docker. Does not delete inputs.

Exit codes:
  0 success / dry-run; 1 usage or refuse; 2 compose running

### Command: nvenc-preview

<!-- source: scripts/utilities/nvidia-lab.sh -->
## nvidia-lab

Operator CLI for the opt-in NVIDIA lab tier (one Spark, GB10 unverified).

Purpose:
  The tier is a catalog of NVIDIA lab rows (ArtiFixer, 3DGRUT, Lyra, GEN3C,
  NuRec, ...) that are off by default and download nothing at boot. This CLI
  is the only host door for that catalog: it lists rows, prints the verdict
  for a row, plans the artifact fetch, and installs or runs a row the operator
  opted into. Every catalog read goes through the Python reader in
  scripts/lib/nvidia_lab.py, which owns schema validation; this script never
  parses the catalog JSON itself.

Audience:
  Operators of a remotely managed DGX Spark. Wired into manage.sh as the
  nvidia-lab verb; also sourced by tests/bats/nvidia_lab.bats.

```bash
Usage:
  bazelisk run //:manage -- nvidia-lab list
  bazelisk run //:manage -- nvidia-lab status ID
  bazelisk run //:manage -- nvidia-lab plan ID
  bazelisk run //:manage -- nvidia-lab install ID
  bazelisk run //:manage -- nvidia-lab uninstall ID
  bazelisk run //:manage -- nvidia-lab run ID --input PATH [--params JSON]
  bazelisk run //:manage -- nvidia-lab check

```

Invariants:

  - install / uninstall / run refuse any row whose status is not opt-in, and
    print that row's status, gate_notes, and reopen sentence.

  - install and run require the heavy confirm (require_heavy_confirm) and the
    host headroom preflight (check_host_headroom), and refuse while occupancy
    holds a heavy GPU mode or a live desk sidecar. These rows put work on the
    same GB10 outside the Comfy process, so the one-heavy-GPU-job XOR holds.

  - install runs only the row's own cmd when it is non-empty; otherwise it
    pulls artifact_ref (docker-pull) or clones artifact_ref into the lab home
    (git-clone). pip-install and none rows refuse with a stated reason.

  - Artifacts land under ${EZ_NVIDIA_LAB_HOME:-$HOME/.ez-comfy/nvidia-lab}/ID:
    never in the repo, never in a Comfy bind.

  - run prints the exact command it would execute and executes it only when
    EZ_NVIDIA_LAB_EXECUTE=1. The tier is unverified on GB10 and stays honest
    about that.

  - Nothing here touches docker-compose, the restart policy, mem_limit, the
    headroom thresholds, or the download-limit trap.

Test hooks:
  EZ_NVIDIA_LAB_CATALOG - catalog JSON path handed to the reader as --catalog
  EZ_NVIDIA_LAB_EXECUTE - 1 lets run execute the command it printed
  EZ_NVIDIA_LAB_HOME    - clone root (default $HOME/.ez-comfy/nvidia-lab)

Exit codes:
  0 ok; 1 usage or reader failure; 2 refuse (unknown or non-opt-in row,
  occupancy busy, headroom short, install kind this CLI will not run);
  5 heavy confirm declined.

### Command: nvidia-lab

<!-- source: scripts/utilities/occupancy.sh -->
## occupancy

Occupancy desk: park Comfy, run host Workbench Blender, then restore a
heavy graph family (klein / trellis / wan / ltx). One GB10 GPU job.

```bash
Usage:
  bazelisk run //scripts:run-utility -- occupancy status [--json]
  bazelisk run //scripts:run-utility -- occupancy enter blender-desk|llm-desk|klein|trellis|wan|ltx|idle [--yes]

```

!!! warning

    Safety:
      Does not start Compose (start still types yes). Does not weaken
      restart: "no", mem_limit 90g, headroom, or download-limit clear-on-exit.
      NVENC stays XOR with compose-up. blender-desk is POST /free + Workbench.
      llm-desk is POST /free + host llama-server (XOR with blender-desk / visual).

### Command: occupancy

<!-- source: scripts/utilities/overlay-qc.sh -->
## overlay-qc

50% blend of clay first.png vs Klein look plate. Host ffmpeg, no GPU.
May run while compose is up (unlike export-guides).
Pack directory is guides/<film-id>/<shot>/ (go-see), the same directory
blender-guide writes. Uses guides/<output-prefix>/ only when the film-id
directory is absent.

```bash
Usage:
  bazelisk run //scripts:run-utility -- overlay-qc --film SLUG --shot ID --look PATH [--guides DIR]

```

!!! warning

    Safety:
      Does not start Docker. Fail-closed on 1280x704 mismatch.

Exit codes:
  0 overlay written; 1 usage / QC fail.

### Command: overlay-qc

<!-- source: scripts/utilities/pack-frames.sh -->
## pack-frames

Mux a PNG/EXR sequence to 24fps 1280x704 MP4 with software libx264.
Not NVENC - may run while Comfy is up because it does not use the GPU.

```bash
Usage:
  bazelisk run //scripts:run-utility -- pack-frames --in DIR --out FILE [--fps 24] [--pattern '%04d.png']
```

### Command: pack-frames

<!-- source: scripts/utilities/podcast-loudnorm.sh -->
## podcast-loudnorm

ffmpeg loudnorm for podcast / YouTube masters. Comfy cannot LUFS-normalize.

Purpose:
  Target -16 LUFS (podcast) or -14 LUFS (YouTube). Never silently skip.

```bash
Usage:
  bazelisk run //scripts:run-utility -- podcast-loudnorm status [--json]
  bazelisk run //scripts:run-utility -- podcast-loudnorm run --in FILE [--out FILE] [--target podcast|youtube]

```

Environment:
  COMFY_OUTPUT_DIR

!!! warning

    Safety:
      Does not start Docker. Fails if ffmpeg is missing or loudnorm fails.

Exit codes:
  0 success; 1 usage / missing ffmpeg / loudnorm failure.

### Command: podcast-loudnorm

<!-- source: scripts/utilities/print-shot.sh -->
## print-shot

Queue one compiled shot on local ComfyUI and record the take in jobstore.

Purpose:
  POST /prompt for films/<slug>/shots/NN.json, poll /history, copy the
  resulting MP4 to shots/NN.mp4, update state.json. film-resume skips
  ok shots whose duration is 5.00 +/- 0.05 s. Each POST sends the graph the
  Detail ladder overlaid, so a CLI run posts what the browser would queue.

```bash
Usage:
  bazelisk run //scripts:run-utility -- print-shot <film> <id> [--quality RUNG]
  bazelisk run //scripts:run-utility -- print-shot --resume <film> [--quality RUNG]

```

Environment:
  COMFY_OUTPUT_DIR, COMFY_PORT (default 8188), MODELS_DIR
  COMFY_URL - override (tests)
  EZ_QUALITY - Detail rung (draft|standard|final) when --quality is absent
  (empty = the rung the graph records, else standard)

!!! warning

    Safety:
      Does not start compose. Does not Queue the 18-printer canvas.

Exit codes:
  0 success / skip; 1 usage, quality overlay, or Comfy/jobstore error

### Command: print-shot

<!-- source: scripts/utilities/promote-workflow.sh -->
## promote-workflow

Copy one live operator graph into the repo lab tree. Does not commit.

```bash
Usage:
  bazelisk run //scripts:run-utility -- promote-workflow \
    --from PATH --lane LANE --id STEM [--subdir REL]

```

Environment:
  REPO_ROOT (optional)

!!! warning

    Safety:
      Never copies _lab into _user. Refuses banned model strings and a
      missing id.

Exit codes:
  0 success; 1 usage / refuse

### Command: promote-workflow

<!-- source: scripts/utilities/reap-models.sh -->
## reap-models

Plan/apply/restore model cache cleanup. Never overloaded as manage.sh cleanup.

```bash
Usage:
  bazelisk run //scripts:run-utility -- reap-models --plan
  bazelisk run //scripts:run-utility -- reap-models --apply --class junk --yes
  bazelisk run //scripts:run-utility -- reap-models --apply --class superseded --quarantine --yes
  bazelisk run //scripts:run-utility -- reap-models --drop-pack triposplat --quarantine --yes
  bazelisk run //scripts:run-utility -- reap-models restore --from .reap-quarantine/<utc>
  bazelisk run //scripts:run-utility -- reap-models drop-quarantine --older-than 14d --yes

```

!!! warning

    Safety:
      --plan is default. --apply requires --yes.
      Refuses unsafe MODELS_DIR, path escape, compose-up (except junk), hf PID.
      Does not delete shared keep-set files (flux2-vae, ACE-Step AIO).

### Command: reap-models

<!-- source: scripts/utilities/research-mcp.sh -->
## research-mcp

In-tree creative research MCP (typed tools, no execute_code, no telemetry).
CPU GGUF + SSRF-safe HTTPS search. Does not refuse a GPU Comfy session.

```bash
Usage:
  bazelisk run //scripts:run-utility -- research-mcp [--stdio]
  bazelisk run //scripts:run-utility -- research-mcp --list-tools
  bazelisk run //scripts:run-utility -- research-mcp --call TOOL [JSON]
```

### Command: research-mcp

<!-- source: scripts/utilities/runner.sh -->
## Utility runner (Bazel entry)

Dispatches to `scripts/utilities/<name>.sh`.

### Command: run-utility

```bash
Usage:
  bazelisk run //scripts:run-utility -- download-limit status
  bazelisk run //scripts:run-utility -- occupancy status

```

Environment:
  BUILD_WORKSPACE_DIRECTORY - set by `bazel run`; names the git checkout the
  utility runs against. Exported as REPO_ROOT for the utility and its children.

!!! warning

    Safety:
      Only invokes scripts under scripts/utilities/; each utility keeps its
      own confirmations and download-limit clear-on-exit.

<!-- source: scripts/utilities/setup-client.sh -->
## setup-client

Operator laptop bootstrap: tools, SSH Host ez-spark, optional remote Spark
setup. Never auto-starts Comfy (restart: "no", type yes on start).

```bash
Usage:
  bazelisk run //scripts:run-utility -- setup-client [--host H] [--user U] [--port N]
  bazelisk run //scripts:run-utility -- setup-client --onboard [...]
  bazelisk run //scripts:run-utility -- setup-client --ui
```

### Command: setup-client

<!-- source: scripts/utilities/shot-sheet.sh -->
## shot-sheet

Write films/<slug>/shots.yaml from a lab bible with shot-card defaults.
Does not mutate workflows/shorts/*.shots.yaml unless --lab-example.

```bash
Usage:
  bazelisk run //scripts:run-utility -- shot-sheet status [--json] [--film SLUG]
  bazelisk run //scripts:run-utility -- shot-sheet run --film SLUG [--from PATH] [--out PATH] [--lab-example]

```

!!! warning

    Safety:
      Host only. Does not start Docker. No GPU.

Exit codes:
  0 success; 1 usage / parse / write failure.

### Command: shot-sheet

<!-- source: scripts/utilities/spark-farm.sh -->
## spark-farm

Probe independent Comfy workers on multiple Sparks (no NCCL, no H3 farm).

Purpose:
  status: SSH each SPARK_HOSTS entry (docker ps, disk, nvidia-smi, fabric ping).
  sync-models: rsync MODELS_DIR/comfy over SPARK_FABRIC_IPS only (not mgmt NIC).
  run: refuses MiniMax H3 names; operators Queue video/silent/still-to-shot /
  video/av/still-to-shot graphs per host, then concat-shots.sh locally.
  Never starts compose on a remote node - prints the local //:manage start.

```bash
Usage:
  bazelisk run //scripts:run-utility -- spark-farm status [--json]
  bazelisk run //scripts:run-utility -- spark-farm sync-models
  bazelisk run //scripts:run-utility -- spark-farm run [--film go-see] [--seeds 509201,509211,509221]
  bazelisk run //scripts:run-utility -- spark-farm dispatch [--film go-see]
```

    Assign shots 01-06 / 07-12 / 13-18 (or even split). Each host runs
    local manage.sh print-shot. Never SSH-starts compose.

Environment:
  SPARK_HOSTS, SPARK_USER, SPARK_COMFY_URLS, SPARK_FABRIC_IPS, MODELS_DIR, FARM_SHARE
  See config/spark-farm.example.env

!!! warning

    Safety:
      Does not compose up remotely (heavy confirm stays local).
      rsync uses fabric IPs. restart: "no" unchanged.

Exit codes:
  0 success; 1 usage / SSH / rsync / queue errors.

### Command: spark-farm

<!-- source: scripts/utilities/spark-timing.sh -->
## spark-timing

Record wall-clock seconds for the three Kitchen smokes on a real Spark.
CI has no GPU - this file is the operator timing table. Do not invent seconds.

```bash
Usage:
  bazelisk run //scripts:run-utility -- spark-timing show [--json]
  bazelisk run //scripts:run-utility -- spark-timing record --klein N --wan N --ltx N [--json]

```

Environment:
  COMFY_OUTPUT_DIR (JSON lands at spark-timing.json; not git)

### Command: spark-timing

<!-- source: scripts/utilities/stem-mix.sh -->
## stem-mix

Picture-lock stem mix (DX / BG / FX / MX). Duck -15 dB under DX, YouTube loudnorm.
Occupancy: operator must already have stopped Klein/Wan/LTX. This script is CPU ffmpeg.

```bash
Usage:
  bazelisk run //scripts:run-utility -- stem-mix --film SLUG --shot ID [--dx PATH] --bg PATH [--fx PATH] [--mx PATH] [--video PATH]

```

Exit codes:
  0 mix written; 1 usage / missing ffmpeg / mix fail.

### Command: stem-mix

<!-- source: scripts/utilities/studio-mcp.sh -->
## studio-mcp

In-tree studio MCP (typed tools, no execute_code, no telemetry, no Queue).
Clones shipped _lab graphs into live _user/. CPU GGUF optional.
Does not refuse a GPU Comfy session.

```bash
Usage:
  bazelisk run //scripts:run-utility -- studio-mcp [--stdio]
  bazelisk run //scripts:run-utility -- studio-mcp --list-tools
  bazelisk run //scripts:run-utility -- studio-mcp --call TOOL [JSON]
```

### Command: studio-mcp

<!-- source: scripts/utilities/studio-tui.sh -->
## studio-tui

Guarded full-screen operator console for the studio. One curses front end over
every manage.sh verb and every unmanaged utility: stack lifecycle, model tier
downloads, occupancy desk, sidecars, film and cut tools, disk reclaim, and the
lab lane browser.

The console dispatches to the existing scripts. It never builds a docker
command, never writes .occupancy.json, and never sets LAB_NON_INTERACTIVE or
LAB_CONFIRM_TOKEN, so require_heavy_confirm and require_delete_confirm still
run in the child. Heavy actions stay behind the same 28 GiB RAM and 40 GiB
disk floors that gate manage.sh start.

```bash
Usage:
  bazelisk run //:studio-tui
  bazelisk run //:studio-tui -- --check
  bazelisk run //scripts:run-utility -- studio-tui [flags]   (operator escape hatch)

```

Flags:
  --check            validate the catalog and guard wiring, print a report, exit
  --json             with --check, emit the report as JSON
  --dry-run          dispatch prints the argv and does not run it
  --read-only        only observe-only actions may dispatch
  --no-color         monochrome (also honoured via NO_COLOR)
  --group NAME       open on one section instead of the dashboard
  --timeout SECONDS  per-command cap, default 900

Environment:
  MODELS_DIR, COMFY_OUTPUT_DIR, COMFY_PORT, MEM_LIMIT, DOWNLOAD_LIMIT
  NO_COLOR, TERM, TERMINFO

!!! warning

    Safety:
      One console at a time: an flock on ${COMFY_OUTPUT_DIR}/.studio-tui.lock
      refuses the second copy, which is the mutex the CLI itself never had.
      Refuses to draw when stdout is not a TTY; --check is the headless path.

### Command: studio-tui

<!-- source: scripts/utilities/take-promote.sh -->
## take-promote

Promote a take from films/<slug>/takes/<id>/tNNN.mp4 to shots/<id>.mp4.

```bash
Usage:
  bazelisk run //scripts:run-utility -- take-promote <film> <id> <take>

```

Environment:
  COMFY_OUTPUT_DIR

### Command: take-promote

<!-- source: scripts/utilities/tones-pack.sh -->
## tones-pack

Render the in-tree tone catalog and package a sellable Android ringtone,
notification, and alarm pack: WAV masters plus M4A and OGG per tone, the
manifest a launcher imports, and the store listing copy.

Purpose:
  A tone pack that sells is a catalog, three codecs per tone, and the loudness
  discipline that keeps a notification from blowing an ear out. The catalog
  owns the motifs; this verb owns the encoding and the bundle.

```bash
Usage:
  bazelisk run //scripts:run-utility -- tones-pack --out DIR
  bazelisk run //scripts:run-utility -- tones-pack --out DIR --kind notification
  bazelisk run //scripts:run-utility -- tones-pack --out DIR --tone glass-two-note
  bazelisk run //scripts:run-utility -- tones-pack --template FILE
  bazelisk run //scripts:run-utility -- tones-pack --out DIR --dry-run

```

Flags:
  --out DIR             pack directory to write
  --kind KIND           build only this kind; repeatable
  --tone SLUG           build only this tone; repeatable
  --catalog FILE        operator catalog JSON merged over the shipped pack
  --template FILE       write the operator catalog template here and exit
  --pack-name NAME      name stamped on the pack
  --version VER         version stamped on the pack
  --sample-rate HZ      44100 or 48000 for every file
  --dry-run             print the plan, write nothing

Environment:
  COMFY_OUTPUT_DIR   suggested parent for --out when the operator passes none

!!! warning

    Safety:
      Does not start Docker, does not queue ComfyUI, does not touch occupancy or
      the headroom preflight. Writes only inside --out. ffmpeg is required on
      PATH and is the only external command.

Exit codes:
  0 pack written or plan printed; 1 usage error or an encoding failure.

### Command: tones-pack

<!-- source: scripts/utilities/update-stack.sh -->
## update-stack

Redeploy the Compose stack from the branch you are actually standing on.

The published image lane comes from the git branch (scripts/lib/compose.sh):
main publishes us-safe-studio and every other branch publishes
us-safe-studio-development. This flow pins that pairing. It resolves the
checked-out branch, refuses an explicit image from the other lane,
fast-forwards the checkout, and redeploys through manage.sh.

Sequence (the order is the contract; tests pin it):
  1. update_stack_usage / parse_args
  2. prove_repo_root           - BUILD_WORKSPACE_DIRECTORY, else script path
  3. update_stack_preflight    - git present, docker usable
  4. resolve_update_branch     - detached HEAD refuses without --branch
  5. check_image_lane          - branch lane must match the image tag
  6. check_dirty_tree          - dirty worktree refuses without --allow-dirty
  7. guard_interactive_confirm - non-TTY start needs --yes
  8. sync_checkout             - optional switch, fetch, pull --ff-only
  9. changed_deploy_paths      - none | scripts | compose | image
 10. reconcile_env_file        - warn on keys .env lacks; never write it
 11. plan_redeploy             - none | restart | recreate
 12. pull_stack_image          - docker pull; failure is only a warning
 13. redeploy_stack            - manage.sh restart, or stop then start
 14. verify_stack              - manage.sh doctor
 15. promotion_note            - informational, never fails
 16. report_summary            - branch/lane/plan/actions table on stderr

What this script never does:

  - Never merges, rebases, or resets. The pull is --ff-only only.

  - Never calls docker or docker compose for start/stop. It delegates the
    start and the stop to manage.sh so the heavy confirm, the headroom
    preflight, and the restart: "no" policy all stay in one place.

  - Never removes volumes and never runs cleanup.

  - Never writes the operator's .env file; it only reports missing keys.

```bash
Usage:
  bazelisk run //scripts:run-utility -- update-stack --branch development --yes
  bazelisk run //:manage -- update-stack
  bazelisk run //:manage -- update-stack --yes
  bazelisk run //:manage -- update-stack --dry-run
  bazelisk run //scripts:update-stack -- --dry-run

```

Options:
  -h, --help               Print usage and exit 0.
  --dry-run                Print what would run; mutate nothing. Guardrails
                           still execute and read-only git probes still run,
                           so the plan is the real plan.
  --branch NAME            Checkout and update NAME first; also the only way
                           to run on a detached HEAD.
  --allow-dirty            Proceed with a dirty worktree.
  --skip-fetch             Skip git fetch and git pull --ff-only.
  --skip-image-pull        Skip the docker pull.
  --no-restart             Update checkout and image; leave the running
                           stack alone.
  --force-recreate         Always stop+start, even for a scripts-only change.
  --force-build            Export LAB_STACK_FORCE_BUILD=1 for the delegated
                           start.
  --image REF              Explicit image ref; must match the branch lane
                           unless --allow-lane-mismatch.
  --allow-lane-mismatch    Permit an explicit image from another lane.
  --yes                    Automation: exports LAB_NON_INTERACTIVE=1 and
                           LAB_CONFIRM_TOKEN=yes (the supported confirm pair).

Environment:
  EZ_COMFY_IMAGE         Explicit image ref (same effect as --image).
  LAB_GIT_BRANCH         Hermetic branch override read by stack_git_branch.
  LAB_STACK_SKIP_PULL    1 = stack_pull_image declines the pull.
  LAB_STACK_FORCE_BUILD  1 = compose up --build (set by --force-build).
  LAB_NON_INTERACTIVE    1 with LAB_CONFIRM_TOKEN=yes is the automation
  LAB_CONFIRM_TOKEN      confirm path require_heavy_confirm accepts.
  BUILD_WORKSPACE_DIRECTORY  Set by bazel run; preferred repo root.

Exit codes:
  0 success, or nothing to do
  1 failure
  2 usage error
  3 guardrail refusal (dirty tree, detached HEAD without --branch, lane
    mismatch, non-TTY start without --yes)
  5 repo root could not be proven

### Command: update-stack

<!-- source: scripts/utilities/watch-face.sh -->
## watch-face

Emit submittable Wear OS watch face projects in the Watch Face Format: the
`res/raw/watchface.xml` scene, the ambient variant that meets the
illuminated-area rule, previews, the metadata and settings XML, and the
store listing copy.

Purpose:
  A sellable Wear face is a strict XML dialect plus a compliance checklist.
  This verb generates the project and runs the gate over it, so an operator
  ships a folder that the Play console accepts instead of hand-writing XML.

```bash
Usage:
  bazelisk run //scripts:run-utility -- watch-face --out DIR
  bazelisk run //scripts:run-utility -- watch-face --out DIR --face SLUG
  bazelisk run //scripts:run-utility -- watch-face --out DIR --style analog
  bazelisk run //scripts:run-utility -- watch-face --validate-only --out DIR

```

Flags:
  --out DIR            folder the projects are written into (required)
  --face SLUG          build one face; repeatable
  --style NAME         build one style only
  --catalog FILE       JSON override merged over the shipped catalog
  --wff-version N      Watch Face Format version to declare, 1 to 4
  --preview-edge PX    square preview edge, at least the catalog minimum
  --size-variants      also write the round small and large shapes file
  --validate-only      build into scratch, run the compliance gate, report
  --dry-run            compute and report, write nothing

Environment:
  COMFY_OUTPUT_DIR   suggested parent for --out when the operator passes none

!!! warning

    Safety:
      Does not start Docker, does not queue ComfyUI, does not touch occupancy or
      the headroom preflight. Writes only inside --out. The compliance gate is
      fail-closed: a face that misses the ambient, size, or slot limits exits 1.

Exit codes:
  0 projects written or gate clean; 1 usage error or a compliance failure.

### Command: watch-face
