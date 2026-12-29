# Contributing

Thanks for improving **ez-comfy-stack**.

## Workflow

1. Bootstrap the host once: `bash scripts/setup-host.sh` (or `bazelisk run //:setup-host`) - it installs bazelisk plus the linters `//:lint` shells out to, so a skipped linter is a defect, not a silent pass
2. Cut a short-lived branch from the tip of trunk `development` **before your first edit**: fetch, `git switch development`, `git pull --ff-only`, then `git switch -c <prefix>/<slug>`. Prefixes are the commit types from step 7: `feat/` `fix/` `refactor/` `docs/` `chore/` `ci/` `test/`
3. Prefer TDD (`bazelisk test //:test-fast`)
4. **Commit tests with the production files they cover** (same commit)
5. Run the gates through bazelisk: `bazelisk run //:validate`, `bazelisk test //:lint --test_tag_filters=manual`, `bazelisk run //:fix`, and `bazelisk run //docs:docs` (the `make` targets are shims over these)
6. Before you ship a Bazel-side change, run the whole sweep once: `bazelisk run //:everything` probes the host toolchain, load/analysis-checks every target, runs every gate plus the docs-site visual lane, then builds and render-checks the docs, and prints the failing target name. The visual lane is the one gate that needs a container runtime: without a reachable Docker daemon or committed baselines it is reported as a `SKIP` with the reason, and `bazelisk test //:test-all` stays the unfiltered form
7. Commit as `<type>: <imperative summary>` using `feat`, `fix`, `docs`, `test`, `chore`, `ci`, `refactor`
8. Open a PR into `development`

## Trunk-based model

`development` is the only long-lived work branch. `main` is the production promotion
target and takes merges from `development` alone.

- Cut every branch from the tip of `development` before the first edit; never commit on
  `development` or `main` directly, and never base a branch on `main` except an explicit
  production hotfix.
- Merge by pull request, land with a merge commit, then delete the branch on merge.
- **Lifetime target: 14 days.** At 14 days a branch is merged, split, or deleted.
- Rebase your own branch when trunk moves. Never rebase a branch someone else is on.
- No force-push on `development` or `main`.
- Environments are not branches. An unfinished change ships behind a flag that defaults
  off (see `EZ_EDIT_ENABLED` in `.env.example`), so trunk stays deployable at every commit.
- The `feature/` prefix is retired; `feat/` replaces it.

This model is audited by the operator's `/ez-trunk-based-repo` slash command, a Grok skill
installed beside the agent rather than a script in this repo.

How merge commits, squash, rebase, and stacked PRs work: [docs/learn/merges.md](docs/learn/merges.md). Land each PR **into `development`**. A GitHub Merged badge on a PR whose base is another topic branch does not update `development`.

Install Python test tools once (`bash scripts/setup-host.sh` does this too): `pip install -r tests/requirements.txt`.

To ship a keeper from a live `_user` graph (does **not** commit):

```bash
bazelisk run //:manage -- promote-workflow \
  --from "${COMFY_OUTPUT_DIR}/comfy-user/default/workflows/_user/my-hook.json" \
  --lane stills \
  --id my-hook
```

Destination is `workflows/_lab/<lane>/<id>.json` (optional `--subdir`). Do not repeat lane tokens in the filename. Must not contain MiniMax / Seedance / Kling / z_image_turbo, and must not pin Klein 9B / FLUX.2-dev as the UNETLoader widget. Then stamp App Mode, add or adjust `_build_*.py` / tests, and `bazelisk test //:test-fast`. Never copy `_lab` into `_user`.

```mermaid
flowchart TB
  A["Branch from development"] --> B["TDD: red -> green -> refactor"]
  B --> C["Commit tests + production together"]
  C --> D["bazelisk run //:validate<br/>Pyright + mypy inside test-fast + lint"]
  D --> E["PR into development"]
```

## Editor

VS Code / Cursor: open the **repo root**. Accept the recommended extensions (Pylance, mypy, shfmt, ShellCheck, Bazel, Container Tools, GitHub Actions, Tailwind CSS, MDX). Optional: **Dev Containers: Reopen in Container** ([Contributor Dev Container](docs/contribute/devcontainer.md)) for a Linux amd64/arm64 toolchain with Grok Build. **Run Task** -> `validate` is `bazelisk run //:validate`; `doctor` and `docs-serve` wrap `//:manage -- doctor` and `//docs:serve`. Format-on-save is shell (shfmt) and Starlark only. Debug configs run pytest with a relative `PYTHONPATH` only - no `.env`, interpreter path, or host variables are committed. `main` and `development` are branch-protected in the workspace so casual commits on those names prompt first.

File watchers ignore local runtime dumps (`.models`, `comfy-state`, `output` / `outputs`, `input` / `inputs`, venvs, and Bazel `external/`). Pylance reports diagnostics for open files only; workspace-wide Pyright and mypy still run in `bazelisk test //:test-fast`. Bazel CodeLens and the Targets tree are off so the extension does not background-query (`bazel.commandLine.queriesShareServer` is false). Tailwind does not scan `docs/generated` or docs-site build output. If the editor is still heavy: Command Palette -> **Developer: Open Process Explorer** / **Extension Bisect**, starting with Bazel, Tailwind, and MDX.

## Commit messages

```text
<type>: <imperative summary>
```

Types: `feat`, `fix`, `docs`, `test`, `chore`, `ci`, `refactor`.

## Tests ship with production code

```mermaid
flowchart LR
  P["scripts/lib/*.sh"] --> T1["tests/bats/lib_unit.bats"]
  U["scripts/utilities/name.sh"] --> T2["tests/bats/name.bats"]
  M["scripts/manage.sh"] --> T3["tests/bats/manage.bats"]
  D["docker/patch_*.py - safety"] --> T4["tests/python/* - safety.bats"]
```

## PR checklist

- [ ] Tests updated in the same commits as the code they exercise
- [ ] `bazelisk run //:validate` passes (the whole gate set, green)
- [ ] `bazelisk test //:test-fast` (or `bazelisk test //:coverage`) passes (100% first-party Python + Pyright + mypy)
- [ ] `bazelisk test //:lint --test_tag_filters=manual` clean (a missing tool is a defect: `bash scripts/setup-host.sh --check`)
- [ ] `bazelisk run //:fix` leaves the tree clean
- [ ] `bazelisk run //docs:docs` (Fumadocs static export)
- [ ] `bazelisk test //tests:owned_files_check` passes - a file you added is mapped into a build target, and a target you touched lists the files it references instead of reaching for a `glob()`
- [ ] `bazelisk test //tests:bazel_docs_check` passes - docs, comments, printed strings, and graph notes name Bazel targets, not raw scripts
- [ ] Safety impact called out if Docker/resources/download-limit changed
- [ ] Docs updated for operator-facing changes
- [ ] AI-drafted docs still received a human pass

## Published docs

Public site: [latest](https://toxicoder.github.io/ez-comfy-stack/latest/) (`main`) - [development](https://toxicoder.github.io/ez-comfy-stack/development/) (`development`).

- PRs validate with `bazelisk run //docs:docs` (`make docs` shim; generators + Fumadocs export into `docs-site/out/`).
- After merge to `main` or `development`, `.github/workflows/deploy-docs.yml` publishes one Next export per run -> `gh-pages` (`/latest/` from `main`, `/development/` from `development`). Each alias shows a **Last published** chip stamped at that deploy (`EZ_DOCS_PUBLISHED_AT`).
- Prefer **relative** in-repo doc links (`docs/...`, same-folder page links) so they work on the branch you are viewing and under each published version path.
- Docs app: Node 22+ and `bazelisk run //docs-site:install` (npm inside `docs-site/`). Python `docs/requirements.txt` is generators only.

## Style

See [docs/project-conventions.md](docs/project-conventions.md), [docs/contribute/docs-style.md](docs/contribute/docs-style.mdx), and [AGENTS.md](AGENTS.md). **AI-drafted docs still need a human pass** before merge.
