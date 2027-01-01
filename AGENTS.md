# ez-comfy-stack

Single-Spark ComfyUI Compose demo. US-safe local studio. Not a cluster product.
Do not add K3s, a dashboard, or multi-node NCCL. New model families enter only through an opt-in pack that carries a license row.

Style: [docs/project-conventions.md](docs/project-conventions.md).
Shell: [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html)
(deviations only as documented there).

## Punctuation

Keep committed text files free of confusable Unicode punctuation (the
editor "could be confused with an ASCII character" warnings): en/em/minus
dashes (U+2010-U+2015, U+2212) become `-`, curly quotes U+2018-U+201D become
straight quotes, ellipsis U+2026 becomes `...`, arrows U+2190-U+2194 become
`<-` / `->` / `<->`, U+00D7 becomes `x`, U+00F7 becomes `div`, U+00B1 becomes
`+/-`, U+2248 becomes `~`, U+2260/U+2264/U+2265 become `!=`/`<=`/`>=`,
superscripts U+00B2/U+00B3 become `^2`/`^3`, middle dot U+00B7 and bullet
U+2022 become `-`, and narrow/no-break spaces become plain spaces. Content letters (accents in dub sample strings, CJK
punctuation in fixtures) and functional glyphs (progress-bar cells,
box-drawing banners, U+2713 check marks) are exempt. Enforced by
`tests/python/test_unicode_confusables.py` in validate.

## Commands

Bazelisk is the ingress for code, tests, builds, and docs. Make targets are shims.

- host bootstrap: `bash scripts/setup-host.sh` (or `bazelisk run //:setup-host`) - installs
  bazelisk plus the lint toolchain; the lint lane now fails loudly under Bazel when a tool
  is missing, so this is the documented repair. `--check` also flags a tool that is present
  but below its pin
- everything (one command, every gate): `bazelisk run //:everything` - host probe, `build
  //... --nobuild`, `//:test-all` minus the container visual lane, that visual lane (skipped
  with a stated reason when Docker or the committed baselines are absent), then the docs build
  and render check; `--skip-bootstrap` for CI or an already-provisioned host
- validate: `bazelisk run //:validate`
- test (fast): `bazelisk test //:test-fast`
- test (every gate, incl. manual linters, visual, compose; needs host linters + npm + docker): `bazelisk test //:test-all`
- one bats suite: `bazelisk test //tests:bats_<suite>_test`
- lint: `bazelisk test //:lint --test_tag_filters=manual`
- fmt: `bazelisk run //:fix`  (`make fmt` / `make lint` are shims)
- types: `bazelisk test //tests:typecheck` (Pyright + mypy; `disallow_untyped_defs`)
- coverage: `bazelisk test //:coverage`
- file ownership: `bazelisk test //:owned_files_check` (every tracked file is mapped into a target,
  and every `srcs` / `data` / `deps` list names its files instead of globbing)
- doc command references: `bazelisk test //:bazel_docs_check` (docs, comments, printed strings, and
  lab-graph notes name Bazel targets rather than raw scripts)
- compose config: `bazelisk test //docker:compose_config`
- docs serve: `bazelisk run //docs:serve`
- docs export: `bazelisk run //docs:docs`
- docs generators only: `bazelisk run //docs:generate`
- one docs generator only: `bazelisk run //docs:generate_shell|generate_workflow|generate_cinema|generate_audio`
- regenerate derived JS: `bazelisk run //tests:build_quality_js`
- doctor: `bazelisk run //:manage -- doctor`
- operator console (TUI over every verb, guard-checked): `bazelisk run //:studio-tui`; headless
  audit of the catalog: `bazelisk run //:studio-tui -- --check`
- stack: `bazelisk run //:manage -- setup|download-models|start|stop`; `./scripts/manage.sh <verb>`
  stays the operator escape hatch for those host-mutating verbs (docker, sudo, GPU, `$HOME`)
- Python tools: `pip install -r tests/requirements.txt`

Done means `bazelisk run //:validate` is green. Type errors are defects.

## Structure

- `scripts/manage.sh` - operator CLI. Prefer this over raw docker compose.
- `scripts/lib/*.sh` - shared shell. Tests: `tests/bats/lib_unit.bats`
- `scripts/lib/tui/` - operator console (curses confined to `screen.py`). Tests:
  `tests/python/test_tui_*.py`
- `scripts/utilities/<name>.sh` - tests: `tests/bats/<name>.bats`
- `docker/` - Compose + `patch_*.py`. Tests: `tests/python/*`, `tests/bats/safety.bats`
- `workflows/` - graphs. Lab: `workflows/_lab/<lane>/<id>.json`. Never copy `_lab` into `_user`.
- `custom_nodes/`, `config/`, `studio-ui/`
- `docs/`, `docs-site/` - Fumadocs. `main` publishes `/latest/`, `development` publishes `/development/`
- `tests/bats/`, `tests/python/`

Prefer relative paths. Operator actions go through `./scripts/manage.sh`.

## Branching

- Trunk-based. `main` is the trunk: it is the default branch, it publishes the production
  image and the `/latest/` docs alias, and every change branches from it.
- Every change: fetch, checkout `main`, `git pull --ff-only`, then cut
  `feat/...` `fix/...` `refactor/...` `docs/...` `chore/...` `ci/...` `test/...` from that
  tip **before the first edit**. The prefix set is the commit-type set, so every branch can
  carry a conforming title. The `feature/...` prefix is retired.
- PR into `main`, land with a merge commit, delete the branch on merge.
- Lifetime target 14 days: at 14 days a branch is merged, split, or deleted. Rebase your own
  branch when trunk moves; never rebase a shared one.
- Environments are not branches. Unfinished work ships behind a flag that defaults off, so
  trunk stays deployable at every commit.
- Do not commit on `main` directly.
- `development` is retired as an integration branch. Nothing branches from it and no PR
  targets it; it stays on the remote only until an operator deletes it.
- No force-push on `main` or `development`.
- Commits: `feat:|fix:|docs:|test:|chore:|ci:|refactor:` + imperative summary.
- This model is audited by the operator's `/ez-trunk-based-repo` slash command, a Grok skill
  installed beside the agent rather than a script in this repo.

## Tests

TDD for non-trivial work: red (failing bats/pytest) -> green (minimum change) -> refactor.
Ship tests in the **same commit** as the production files they cover.

- New shell functions must be named and exercised under `tests/` in that commit.
- First-party Python: 100% coverage fail-under, Pyright clean, mypy clean.
- No `eval` or aliases in scripts. Prefer `"${var}"`, `[[ ]]`, `$(...)`.
- Document new shell functions: Globals / Arguments / Outputs / Returns.

## Safety

Do not weaken, and state impact if you touch any of:

- `restart: "no"`
- heavy confirm on start
- headroom preflight
- download-limit clear-on-exit for wrap

`download-limit auto` = 85% of measured Mbps. Occupancy is XOR: one heavy GPU job.
Models stay US-safe: Klein 4B stills, Wan 2.2 silent motion, LTX-2.5 distilled AV, plus any family the repo ships an opt-in pack and a license row for.
Do not pin MiniMax, Seedance, or other non-catalog models in promoted workflows.

Promote a live graph with `bazelisk run //:manage -- promote-workflow` into
`workflows/_lab/<lane>/<id>.json`, then update `_build_*.py` + tests. Never copy `_lab` -> `_user`.

## Docs

If operator behavior, CLI, env vars, safety, or failure modes change, update docs in
the **same change**. Keep YAML frontmatter (`title`, `description`, `tags`).
Add symptoms to [docs/troubleshooting.mdx](docs/troubleshooting.mdx).
Relative in-repo links only.

# Parent vs children
- Parent is the dispatcher. No bulk Grep/Read/Edit on the parent once children exist.
- One child per disjoint file cluster. At most four at once.
- Child return: <=20 lines. Files, command, result. No source dumps.
- Parent verifies with one targeted test or diff, not by re-reading every file.
- If the task is one file or one function, do not spawn. A child is overhead.
