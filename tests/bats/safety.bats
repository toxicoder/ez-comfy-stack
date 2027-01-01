#!/usr/bin/env bats
#
# ## safety.bats
#
# Purpose:
#   Static and runtime safety invariants: compose restart no, mem_limit, MODELS_DIR default, heavy confirm, resource-policy.
#
# Hermetic:
#   Uses test_helper mocks; no GPU, sudo, or network required.
#

load 'test_helper'

setup() {
  setup_repo_env
}

teardown() {
  teardown_repo_env
}

@test "compose restart is no" {
  run grep -E 'restart:.*"no"' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
}

@test "llm-desk does not weaken restart mem_limit or bake llama-server" {
  run grep -E 'restart:.*"no"' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -E 'mem_limit:.*90g|MEM_LIMIT:-90g' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -E 'min_host_free_gib: 28' "${REPO_ROOT}/config/resource-policy.yaml"
  [ "$status" -eq 0 ]
  run grep -E 'llm-desk: \{compose: parked, blender: off, heavy: true\}' \
    "${REPO_ROOT}/config/resource-policy.yaml"
  [ "$status" -eq 0 ]
  run grep -E 'llama-server' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -ne 0 ]
  run grep -E 'llm-sidecar|llama-server' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -ne 0 ]
  run grep -F 'host.docker.internal:host-gateway' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
}

@test "Dockerfile never vendors nvdiffrast blender or SuperSplat" {
  local df="${REPO_ROOT}/docker/Dockerfile"
  run grep -iE 'nvdiffrast|nvdiffrec|supersplat' "${df}"
  [ "${status}" -ne 0 ]
  run grep -iE 'blender' "${df}"
  [ "${status}" -ne 0 ]
}

@test "Dockerfile defaults to public Docker Hub CUDA base not nvcr" {
  # Builder default is runtime (wheels); devel is an override, not the ARG default.
  run grep -E 'ARG CUDA_BASE_IMAGE=nvidia/cuda:.*runtime' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -eq 0 ]
  run grep -E 'ARG CUDA_RUNTIME_IMAGE=nvidia/cuda:.*runtime' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -eq 0 ]
  run grep -E 'FROM \$\{CUDA_BASE_IMAGE\}' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -eq 0 ]
  run grep -E 'FROM \$\{CUDA_RUNTIME_IMAGE\}' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -eq 0 ]
  # Multi-stage: torch/comfy/nodes prebuild, runtime is the published stage
  run grep -E 'AS torch|AS comfy|AS nodes|AS runtime' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -eq 0 ]
  # Hardcoded FROM nvcr.io as sole base would re-break unauthenticated builds
  run grep -E '^FROM nvcr\.io/' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -ne 0 ]
  run grep -E 'CUDA_BASE_IMAGE' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -E 'CUDA_RUNTIME_IMAGE' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -E 'nvidia/cuda:.*-devel' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -ne 0 ]
}

@test "Dockerfile runtime installs gcc g++ for Triton JIT" {
  local df="${REPO_ROOT}/docker/Dockerfile"
  # Runtime stage must ship CC + Python.h (Torch 2.13 Triton cuda_utils JIT)
  run awk '
    /^FROM .* AS runtime/ { in_rt=1; next }
    in_rt && /^FROM / { in_rt=0 }
    in_rt { print }
  ' "${df}"
  [ "$status" -eq 0 ]
  [[ "${output}" == *gcc* ]]
  [[ "${output}" == *g++* || "${output}" == *g\+\+* || "${output}" == *"g++"* ]]
  [[ "${output}" == *python3-dev* ]]
  [[ "${output}" == *pythonpath* ]]
  # Guard against re-slimming away the compiler/headers without replacement
  run grep -E 'Triton|C compiler|Failed to find C compiler|Python\.h' "${df}"
  [ "$status" -eq 0 ]
}

@test "dockerignore allowlists every Dockerfile COPY from the build context" {
  local di="${REPO_ROOT}/docker/.dockerignore"
  local df="${REPO_ROOT}/docker/Dockerfile"
  [[ -f ${di} ]]
  [[ -f ${df} ]]
  # Whitelist-only context (`*` then `!exceptions`). Directory trees need both
  # `!dir/` and `!dir/**` or COPY dir/ fails at build (pythonpath, install-comfy).
  run grep -E '^!pythonpath/' "${di}"
  [ "$status" -eq 0 ]
  run grep -E '^!pythonpath/\*\*' "${di}"
  [ "$status" -eq 0 ]
  [[ -f ${REPO_ROOT}/docker/pythonpath/sitecustomize.py ]]
  run grep -E '^!patch_magcache_compat\.py$' "${di}"
  [ "$status" -eq 0 ]
  run grep -E '^!patch_vhs_widget_inputs\.py$' "${di}"
  [ "$status" -eq 0 ]
  run grep -E '^!patch_common\.py$' "${di}"
  [ "$status" -eq 0 ]
  run grep -E '^!seed_clay_inputs\.py$' "${di}"
  [ "$status" -eq 0 ]
  [[ -f ${REPO_ROOT}/docker/patch_magcache_compat.py ]]
  [[ -f ${REPO_ROOT}/docker/patch_vhs_widget_inputs.py ]]
  [[ -f ${REPO_ROOT}/docker/patch_common.py ]]
  [[ -f ${REPO_ROOT}/docker/seed_clay_inputs.py ]]
  # Guard future COPY lines: every context source must have a `!` exception.
  run python3 -c '
import pathlib
import re
import sys

df_text = pathlib.Path(sys.argv[1]).read_text()
di_lines = pathlib.Path(sys.argv[2]).read_text().splitlines()
exceptions = [ln[1:] for ln in di_lines if ln.startswith("!")]

joined = []
buf = ""
for raw in df_text.splitlines():
    s = raw.rstrip()
    if buf:
        s = buf + " " + s.lstrip()
        buf = ""
    if s.endswith("\\"):
        buf = s[:-1].rstrip()
        continue
    joined.append(s)

sources = []
for line in joined:
    if not re.match(r"^\s*COPY\s+", line):
        continue
    if "--from=" in line:
        continue
    rest = re.sub(r"^\s*COPY\s+", "", line)
    parts = [tok for tok in rest.split() if not tok.startswith("--")]
    if len(parts) < 2:
        continue
    sources.extend(parts[:-1])


def allowed(src):
    names = {src, src.rstrip("/"), src.rstrip("/") + "/"}
    if names.intersection(exceptions):
        return True
    parts = src.rstrip("/").split("/")
    for i in range(len(parts) - 1):
        parent = "/".join(parts[: i + 1])
        if f"{parent}/**" in exceptions or f"{parent}/" in exceptions:
            return True
    return False


missing = [src for src in sources if not allowed(src)]
if missing:
    sys.stdout.write("\n".join(missing))
    sys.exit(1)
' "${df}" "${di}"
  [ "$status" -eq 0 ]
  [ -z "${output}" ]
  # Shared helper imported by every Spark patch must ship in the image
  # and on the compose bind, or python3 /opt/ez-comfy/patch_*.py ImportError
  # is swallowed by entrypoint || true.
  run python3 -c '
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1])
docker = root / "docker"
di = (docker / ".dockerignore").read_text()
df = (docker / "Dockerfile").read_text()
compose = (docker / "docker-compose.yml").read_text()
joined = []
buf = ""
for raw in df.splitlines():
    s = raw.rstrip()
    if buf:
        s = buf + " " + s.lstrip()
        buf = ""
    if s.endswith("\\"):
        buf = s[:-1].rstrip()
        continue
    joined.append(s)
copy_text = "\n".join(joined)
missing = []
if "!patch_common.py" not in di.splitlines():
    missing.append("dockerignore")
if not re.search(r"COPY\s+.*\bpatch_common\.py\b", copy_text):
    missing.append("Dockerfile")
if "patch_common.py:/opt/ez-comfy/patch_common.py" not in compose:
    missing.append("compose")
importers = []
for path in sorted(docker.glob("patch_*.py")):
    if path.name == "patch_common.py":
        continue
    text = path.read_text()
    if re.search(r"^(from patch_common import|import patch_common)\b", text, re.M):
        importers.append(path.name)
        if not re.search(rf"COPY\s+.*\b{re.escape(path.name)}\b", copy_text):
            missing.append(f"COPY {path.name}")
        needle = f"{path.name}:/opt/ez-comfy/{path.name}"
        if needle not in compose:
            missing.append(f"compose {path.name}")
if not importers:
    missing.append("no patch_*.py imports patch_common")
if missing:
    sys.stdout.write("\n".join(missing))
    sys.exit(1)
' "${REPO_ROOT}"
  [ "$status" -eq 0 ]
  [ -z "${output}" ]
}

@test "Dockerfile layer order keeps multi-GB prebuild cache stable" {
  local df="${REPO_ROOT}/docker/Dockerfile"
  local torch_stage comfy_stage runtime_stage torch_copy torch_pins
  local venv_line extra_line app_line entry_line
  # BuildKit syntax for COPY --chmod and cache mounts
  run grep -E '^# syntax=docker/dockerfile' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'mount=type=cache,target=/root/\.cache/pip' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'mount=type=cache,target=/var/cache/apt' "${df}"
  [ "$status" -eq 0 ]
  # Phased module sources (not monolithic install-comfy.sh before torch)
  run grep -E 'phase-venv-torch\.sh|phase_venv|phase_torch' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'phase-comfy\.sh|phase_comfy' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'phase-nodes\.sh|phase_nodes' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'install-comfy/core\.sh' "${df}"
  [ "$status" -eq 0 ]

  torch_stage="$(awk '
    /^FROM .* AS torch[[:space:]]*$/ {p=1; print; next}
    p && /^FROM / {exit}
    p {print}
  ' "${df}")"
  # Instruction lines only - comments may mention files that must not be bound.
  torch_copy="$(printf '%s\n' "${torch_stage}" | grep -E '^COPY ' || true)"
  torch_bind="$(printf '%s\n' "${torch_stage}" | grep -E 'mount=type=bind' || true)"
  torch_pins="$(printf '%s\n' "${torch_stage}" | grep -E '^(ARG|ENV) ' || true)"
  [[ "${torch_bind}" == *core.sh* ]]
  [[ "${torch_bind}" == *phase-venv-torch* ]]
  [[ "${torch_bind}" != *common.sh* ]]
  [[ "${torch_bind}" != *phase-nodes* ]]
  [[ "${torch_bind}" != *chatterbox-tts* ]]
  [[ "${torch_copy}" != *common.sh* ]]
  [[ "${torch_copy}" != *phase-nodes* ]]
  [[ "${torch_copy}" != *entrypoint* ]]
  [[ "${torch_copy}" != *patch_get_free_memory* ]]
  [[ "${torch_copy}" != *patch_unified_memory_copy* ]]
  [[ "${torch_copy}" != *patch_magcache_compat* ]]
  [[ "${torch_copy}" != *patch_vhs_widget_inputs* ]]
  [[ "${torch_copy}" != *patch_common* ]]
  [[ "${torch_copy}" != *seed_clay_inputs* ]]
  [[ "${torch_copy}" != *install-comfy.sh* ]]
  [[ "${torch_pins}" == *TORCH_VERSION* ]]
  [[ "${torch_pins}" != *COMFYUI_REF* ]]
  [[ "${torch_pins}" != *COMFYUI_MANAGER* ]]

  comfy_stage="$(awk '
    /^FROM .* AS comfy[[:space:]]*$/ {p=1; print; next}
    p && /^FROM / {exit}
    p {print}
  ' "${df}")"
  [[ "${comfy_stage}" == *COMFYUI_REF* ]]
  [[ "${comfy_stage}" != *COMFYUI_MANAGER_REF* ]]

  runtime_stage="$(awk '
    /^FROM .* AS runtime[[:space:]]*$/ {p=1; print; next}
    p && /^FROM / {exit}
    p {print}
  ' "${df}")"
  [[ "${runtime_stage}" == *"--link"* ]]
  [[ "${runtime_stage}" == *"/opt/parts/venv-extra"* ]]

  # Runtime: split parts COPY --link (torch venv, extra, app) before entrypoint
  venv_line="$(grep -n 'COPY --link --from=torch /opt/parts/venv' "${df}" | head -1 | cut -d: -f1)"
  extra_line="$(grep -n 'COPY --link --from=nodes /opt/parts/venv-extra' "${df}" | head -1 | cut -d: -f1)"
  app_line="$(grep -n 'COPY --link --from=nodes /opt/parts/app' "${df}" | head -1 | cut -d: -f1)"
  entry_line="$(grep -n 'COPY.*entrypoint\.sh' "${df}" | head -1 | cut -d: -f1)"
  [ -n "${venv_line}" ]
  [ -n "${extra_line}" ]
  [ -n "${app_line}" ]
  [ -n "${entry_line}" ]
  [ "${venv_line}" -lt "${extra_line}" ]
  [ "${extra_line}" -lt "${app_line}" ]
  [ "${app_line}" -lt "${entry_line}" ]

  # Validated non-empty default pins
  run grep -E 'ARG COMFYUI_REF=v0\.' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'ARG COMFYUI_MANAGER_REF=' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'ARG COMFYUI_NUNCHAKU_NODE_REF=v' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'ARG TORCH_VERSION=' "${df}"
  [ "$status" -eq 0 ]
  # VideoHelperSuite pin surface + runtime ffmpeg for VHS
  run grep -E 'ARG COMFYUI_VHS_REF=' "${df}"
  [ "$status" -eq 0 ]
  # OpenCut retired: the image must not carry an in-browser editor node pin.
  run grep -E 'ARG COMFYUI_OPENCUT_REF' "${df}"
  [ "$status" -ne 0 ]
  run grep -E 'ARG COMFYUI_MAGCACHE_REF=[0-9a-f]{7,}' "${df}"
  [ "$status" -eq 0 ]
  run grep -E 'ARG COMFYUI_LTX_DIRECTOR_REF=[0-9a-f]{7,}' "${df}"
  [ "$status" -eq 0 ]
  run grep -E '^\s*ffmpeg\s*$|ffmpeg \\' "${df}"
  [ "$status" -eq 0 ]
}

@test "compose bind-mounts ops scripts for zero-rebuild iteration" {
  local compose="${REPO_ROOT}/docker/docker-compose.yml"
  local ref_count
  run grep -E 'entrypoint\.sh:/opt/ez-comfy/entrypoint\.sh' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'install-comfy\.sh:/opt/ez-comfy/install-comfy\.sh' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'install-comfy:/opt/ez-comfy/install-comfy' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'patch_get_free_memory\.py:/opt/ez-comfy/patch_get_free_memory\.py' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'patch_unified_memory_copy\.py:/opt/ez-comfy/patch_unified_memory_copy\.py' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'patch_magcache_compat\.py:/opt/ez-comfy/patch_magcache_compat\.py' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'patch_vhs_widget_inputs\.py:/opt/ez-comfy/patch_vhs_widget_inputs\.py' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'patch_common\.py:/opt/ez-comfy/patch_common\.py' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'seed_clay_inputs\.py:/opt/ez-comfy/seed_clay_inputs\.py' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'pythonpath:/opt/ez-comfy/pythonpath' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'LAB_DISABLE_TORCH_NATIVE_TRITON' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'cache_from:' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'COMFYUI_REF:.*v0\.' "${compose}"
  [ "$status" -eq 0 ]
  # Build-arg AND runtime env (stamp-present pin refresh on the named volume)
  ref_count="$(grep -cE 'COMFYUI_REF:' "${compose}" || true)"
  [ "${ref_count}" -ge 2 ]
}

@test "LTX Director license gate stays off by default on every path" {
  local compose="${REPO_ROOT}/docker/docker-compose.yml"
  local dockerfile="${REPO_ROOT}/docker/Dockerfile"

  # phase_nodes reads the flag at image build time and in the container, so the
  # key must sit inside build.args: AND inside environment:. Grepping the whole
  # file would stay green with the key in only one of the two blocks.
  run sed -n '/^    build:/,/^    image:/p' "${compose}"
  [ "$status" -eq 0 ]
  [[ ${output} == *'LAB_ENABLE_LTX_DIRECTOR: ${LAB_ENABLE_LTX_DIRECTOR:-0}'* ]]

  run sed -n '/^    environment:/,/^    volumes:/p' "${compose}"
  [ "$status" -eq 0 ]
  [[ ${output} == *'LAB_ENABLE_LTX_DIRECTOR: ${LAB_ENABLE_LTX_DIRECTOR:-0}'* ]]

  # The Dockerfile declares the ARG and re-exports it, so the build RUN sees it.
  run grep -F 'ARG LAB_ENABLE_LTX_DIRECTOR=0' "${dockerfile}"
  [ "$status" -eq 0 ]
  run grep -F 'LAB_ENABLE_LTX_DIRECTOR=${LAB_ENABLE_LTX_DIRECTOR}' "${dockerfile}"
  [ "$status" -eq 0 ]
}

@test "workflow mount is outside COMFY_HOME tree" {
  # Host workflows/ tree -> image path (not under comfy-state volume)
  run grep -E 'workflows:/opt/ez-comfy/workflows' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -E 'workflows:.*/comfy-state/ComfyUI/' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -ne 0 ]
}

@test "prompt-enhance nodes mount outside COMFY_HOME and no xAI key" {
  local compose="${REPO_ROOT}/docker/docker-compose.yml"
  run grep -E 'custom_nodes:/opt/ez-comfy/custom_nodes' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'custom_nodes:.*/comfy-state/ComfyUI/' "${compose}"
  [ "$status" -ne 0 ]
  run grep -E 'XAI_API_KEY:' "${compose}"
  [ "$status" -ne 0 ]
  run grep -E 'EZ_LLM_GGUF:' "${compose}"
  [ "$status" -eq 0 ]
  run grep -iE '^(ENV|ARG).*XAI_API_KEY' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -ne 0 ]
}

@test "compose bind-mounts generated media to host COMFY_OUTPUT_DIR" {
  local compose="${REPO_ROOT}/docker/docker-compose.yml"
  run grep -F 'COMFY_OUTPUT_DIR:-/mnt/comfy-output}:/outputs' "${compose}"
  [ "$status" -eq 0 ]
  run grep -F 'COMFY_OUTPUT_DIR:-/mnt/comfy-output}/input:/inputs' "${compose}"
  [ "$status" -eq 0 ]
  run grep -F 'COMFY_OUTPUT_DIR:-/mnt/comfy-output}/comfy-user:/comfy-state/ComfyUI/user' "${compose}"
  [ "$status" -eq 0 ]
  run grep -F 'COMFY_OUTPUT_DIR:-/mnt/comfy-output}/custom-nodes-user:/comfy-state/ComfyUI/custom_nodes/_user' "${compose}"
  [ "$status" -eq 0 ]
  # Container env is the bind, not the host interpolation.
  run grep -E '^[[:space:]]+COMFY_OUTPUT_DIR: /outputs$' "${compose}"
  [ "$status" -eq 0 ]
  run grep -F 'COMFY_OUTPUT_DIR: ${COMFY_OUTPUT_DIR:-/mnt/comfy-output}' "${compose}"
  [ "$status" -ne 0 ]
  run grep -E 'output-directory|/outputs' "${REPO_ROOT}/docker/entrypoint.sh"
  [ "$status" -eq 0 ]
  run grep -F -- '--input-directory' "${REPO_ROOT}/docker/entrypoint.sh"
  [ "$status" -eq 0 ]
  run grep -F -- '--user-directory' "${REPO_ROOT}/docker/entrypoint.sh"
  [ "$status" -eq 0 ]
  run grep -E 'down -v' "${REPO_ROOT}/scripts/lib/compose.sh"
  [ "$status" -eq 0 ]
  run grep -E 'COMFY_OUTPUT_DIR are NOT deleted' "${REPO_ROOT}/scripts/lib/compose.sh"
  [ "$status" -eq 0 ]
  run grep -E 'prepare_comfy_output_dir "\$\{COMFY_OUTPUT_DIR\}"' \
    "${REPO_ROOT}/scripts/lib/compose.sh"
  [ "$status" -eq 0 ]
  run grep -E 'ensure_comfy_output_dir "\$\{COMFY_OUTPUT_DIR\}"' \
    "${REPO_ROOT}/scripts/lib/compose.sh"
  [ "$status" -ne 0 ]
}

@test "prebuilt image defaults to GHCR and never bakes HF_TOKEN in Dockerfile" {
  run grep -E 'ghcr.io/.*/ez-comfy:us-safe-studio' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -E 'comfy-prebuilt|EZ_COMFY_PREBUILD' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -eq 0 ]
  # Secrets must not appear as Dockerfile ENV/ARG assignments
  run grep -iE '^(ENV|ARG).*HF_TOKEN|^(ENV|ARG).*API_KEY|COPY.*\.env' "${REPO_ROOT}/docker/Dockerfile"
  [ "$status" -ne 0 ]
  run grep -E 'ghcr.io' "${REPO_ROOT}/.github/workflows/publish-image.yml"
  [ "$status" -eq 0 ]
  run grep -iE 'dockerhub|docker\.io/.*push|DOCKERHUB' "${REPO_ROOT}/.github/workflows/publish-image.yml"
  [ "$status" -ne 0 ]
  # Publish uses GHCR registry cache (GHA 10GB is too small for torch intermediates)
  run grep -E 'cache-from:.*type=registry|type=registry,ref=.*buildcache' "${REPO_ROOT}/.github/workflows/publish-image.yml"
  [ "$status" -eq 0 ]
  run grep -E 'cache-to:.*type=registry' "${REPO_ROOT}/.github/workflows/publish-image.yml"
  [ "$status" -eq 0 ]
  # GHA cache is 10GB shared - do not probe it for multi-GB torch layers.
  run grep -E 'type=gha' "${REPO_ROOT}/.github/workflows/publish-image.yml"
  [ "$status" -ne 0 ]
}

@test "compose has mem_limit" {
  run grep -E 'mem_limit' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
}

@test "studio-ui profile is optional no GPU 512m restart no" {
  local compose="${REPO_ROOT}/docker/docker-compose.yml"
  run grep -F 'profiles:' "${compose}"
  [ "$status" -eq 0 ]
  run grep -F 'ez-comfy-studio-ui' "${compose}"
  [ "$status" -eq 0 ]
  run grep -F 'mem_limit: 512m' "${compose}"
  [ "$status" -eq 0 ]
  run grep -E 'postgres|redis' "${compose}"
  [ "$status" -ne 0 ]
}

@test "compose soft cpus is 16 not 12" {
  run grep -E 'cpus: 16.0' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -E 'cpus: 12' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -ne 0 ]
  run grep -E 'cpu: "16"' "${REPO_ROOT}/config/resource-policy.yaml"
  [ "$status" -eq 0 ]
}

@test "compose and entrypoint use Kitchen not Sage and not highvram" {
  # Argv tokens are their own printf lines; comments may mention banned flags.
  run grep -E '^[[:space:]]*--use-ck-attention([[:space:]]|\\|$)' "${REPO_ROOT}/docker/entrypoint.sh"
  [ "$status" -eq 0 ]
  run grep -E '^[[:space:]]*--use-sage-attention([[:space:]]|\\|$)' "${REPO_ROOT}/docker/entrypoint.sh"
  [ "$status" -ne 0 ]
  run grep -E '^[[:space:]]*--highvram([[:space:]]|\\|$)' "${REPO_ROOT}/docker/entrypoint.sh"
  [ "$status" -ne 0 ]
  run grep -E '^[[:space:]]*--gpu-only([[:space:]]|\\|$)' "${REPO_ROOT}/docker/entrypoint.sh"
  [ "$status" -ne 0 ]
  run grep -E '^[[:space:]]*--normalvram([[:space:]]|\\|$)' "${REPO_ROOT}/docker/entrypoint.sh"
  [ "$status" -ne 0 ]
  run grep -E 'mem_limit:.*90g|MEM_LIMIT:-90g' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -F 'TORCH_COMPILE_DISABLE' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
  run grep -F 'OMP_NUM_THREADS' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
}

@test "phase-nodes does not pip install sageattention from PyPI" {
  run grep -E 'pip_install sageattention' "${REPO_ROOT}/docker/install-comfy/phase-nodes.sh"
  [ "$status" -ne 0 ]
  run grep -F 'install_sage_wheel_if_pinned' "${REPO_ROOT}/docker/install-comfy/phase-nodes.sh"
  [ "$status" -eq 0 ]
}

@test "compose does not use restart always" {
  run grep -E 'restart:.*always' "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -ne 0 ]
}

@test "default MODELS_DIR is /mnt/models" {
  run grep -E '/mnt/models' "${REPO_ROOT}/.env.example"
  [ "$status" -eq 0 ]
  run grep -E 'MODELS_DIR:-/mnt/models|MODELS_DIR:-"/mnt/models"' \
    "${REPO_ROOT}/scripts/manage.sh" \
    "${REPO_ROOT}/scripts/utilities/download-image.sh" \
    "${REPO_ROOT}/docker/docker-compose.yml"
  [ "$status" -eq 0 ]
}

@test "heavy confirm present in manage start" {
  run grep -n 'require_heavy_confirm' "${REPO_ROOT}/scripts/manage.sh"
  [ "$status" -eq 0 ]
}

@test "parse_gib_from_mem_limit" {
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/paths.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/common.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/safety.sh"
  run parse_gib_from_mem_limit 90g
  [ "$output" = "90" ]
  run parse_gib_from_mem_limit 2048m
  [ "$output" = "2" ]
}

@test "check_host_headroom fails when low" {
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/paths.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/common.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/safety.sh"
  export LAB_MOCK_FREE_MEM_GIB=1
  export LAB_MOCK_DISK_FREE_GIB=100
  export MIN_HOST_FREE_GIB=28
  run check_host_headroom
  [ "$status" -ne 0 ]
}

@test "check_host_headroom ok when high" {
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/paths.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/common.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/safety.sh"
  export LAB_MOCK_FREE_MEM_GIB=64
  export LAB_MOCK_DISK_FREE_GIB=100
  export MIN_HOST_FREE_GIB=28
  run check_host_headroom
  [ "$status" -eq 0 ]
}

@test "require_heavy_confirm noninteractive" {
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/paths.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/common.sh"
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/safety.sh"
  export LAB_NON_INTERACTIVE=1
  export LAB_CONFIRM_TOKEN=yes
  run require_heavy_confirm "test"
  [ "$status" -eq 0 ]
  export LAB_CONFIRM_TOKEN=
  run require_heavy_confirm "test"
  [ "$status" -eq 1 ]
}

@test "paths helpers" {
  # shellcheck disable=SC1091
  source "${REPO_ROOT}/scripts/lib/paths.sh"
  export REPO_ROOT
  run lab_repo_root
  [ "$status" -eq 0 ]
  [[ "$output" == *"ez-comfy-stack"* ]]
  run lab_models_dir
  [ "$status" -eq 0 ]
}

@test "resource policy documents studio memory limits" {
  run grep -E 'studio|flux-to-ltx|90g' "${REPO_ROOT}/config/resource-policy.yaml"
  [ "$status" -eq 0 ]
}

@test "cleanup help still says it does not delete weights" {
  run bash "${MANAGE_SH}" help
  [ "$status" -eq 0 ]
  [[ "${output}" == *"comfy-state volume only"* ]]
  [[ "${output}" != *"cleanup"*"delete weights"* ]]
  run grep -F 'reap-models' "${MANAGE_SH}"
  [ "$status" -eq 0 ]
}
