#!/usr/bin/env bash
#
# ## download-pack
#
# Fetch one locked model pack from config/model-packs.json. Every pack is
# opt-in and default: false; the default download-models pack is unchanged.
# Routes each file by the lock's `dest`, never by guessing from the filename.
#
# Usage:
#   bazelisk run //scripts:run-utility -- download-pack list
#   bazelisk run //scripts:run-utility -- download-pack status --pack rife [--json]
#   bazelisk run //scripts:run-utility -- download-pack run --pack rife
#   bazelisk run //scripts:run-utility -- download-pack cleanup --pack rife
#
# Environment:
#   MODELS_DIR, HF_TOKEN, LAB_MOCK_HF_DOWNLOAD
#
# Safety:
#   `capped` packs need --accept-license <id>; `deferred` packs are refused.
#   There is no --all: the open set alone is about 426 GB.
#
# @command download-pack

set -euo pipefail

# shellcheck source=../lib/paths.sh disable=SC1091
source "$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)/../lib/paths.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
# shellcheck source=../lib/common.sh disable=SC1091
source "${REPO_ROOT}/scripts/lib/common.sh"

MODELS_DIR=${MODELS_DIR:-"/mnt/models"}
PACK_READER="${REPO_ROOT}/scripts/lib/model_packs.py"
CMD="list"
PACK=""
JSON_FLAG=""
ACCEPTED=()
declare -a PACK_ROWS=()

#######################################
# Run the stdlib pack reader.
# Globals:
#   PACK_READER
# Arguments:
#   $@  Reader subcommand and flags
# Outputs:
#   Reader stdout
# Returns:
#   Reader exit code
#######################################
pack_reader() {
  python3 "${PACK_READER}" "$@"
}

#######################################
# Tab-separated file rows for a pack, dependencies first.
# Globals:
#   PACK_READER
# Arguments:
#   $@  Pack id plus any --accept-license flags
# Outputs:
#   One row per file: pack, repo, revision, path, dest, bytes, sha256, gated,
#   license
# Returns:
#   0 on success; non-zero when the license gate refuses the pack
#######################################
pack_rows_for() {
  pack_reader rows "$@"
}

#######################################
# Prerequisites the lock does not carry, named as the command that has them.
# Globals:
#   PACK_READER
# Arguments:
#   $1  Pack id
# Outputs:
#   One prerequisite per line
# Returns:
#   0
#######################################
pack_requires_for() {
  pack_reader requires --pack "${1}"
}

#######################################
# Snapshot directory that holds one repo's locked files.
# Globals:
#   MODELS_DIR
# Arguments:
#   $1  Hugging Face repo id
# Outputs:
#   Absolute directory path
# Returns:
#   0
#######################################
pack_snapdir() {
  echo "${MODELS_DIR}/packs/${1//\//__}"
}

#######################################
# Absolute on-disk path of one locked file inside its snapshot dir.
# Globals:
#   MODELS_DIR
# Arguments:
#   $1  Repo id
#   $2  Repo-relative path from the lock
# Outputs:
#   Absolute file path
# Returns:
#   0
#######################################
pack_file_path() {
  echo "$(pack_snapdir "${1}")/${2}"
}

#######################################
# True when a locked file is already on disk.
# Presence answers "do I have it"; pack_verify_sha256 answers "is it right",
# so a truncated blob is caught by the digest rather than by a size guess.
# Globals:
#   None
# Arguments:
#   $1  Absolute file path
# Outputs:
#   None
# Returns:
#   0 when present and non-empty; 1 otherwise
#######################################
pack_file_present() {
  local file="${1:?pack_file_present requires a path}"
  [[ -s ${file} ]]
}

#######################################
# Verify a downloaded blob against the sha256 the lock names.
# Globals:
#   LAB_MOCK_HF_DOWNLOAD
# Arguments:
#   $1  Absolute file path
#   $2  Expected sha256 (empty skips)
# Outputs:
#   log/warn on mismatch
# Returns:
#   0 when the digest matches or the lock names none; 1 on mismatch
#######################################
pack_verify_sha256() {
  local file="${1:?pack_verify_sha256 requires a path}"
  local want="${2:-}"
  if [[ -z ${want} ]]; then
    return 0
  fi
  if [[ -n ${LAB_MOCK_HF_DOWNLOAD:-} ]]; then
    log "sha256 skipped under LAB_MOCK_HF_DOWNLOAD for ${file##*/}"
    return 0
  fi
  local tool="" actual got
  if command -v sha256sum >/dev/null 2>&1; then
    tool="sha256sum"
  elif command -v shasum >/dev/null 2>&1; then
    tool="shasum -a 256"
  else
    err "download-pack: no sha256sum or shasum on PATH; cannot verify ${file##*/}"
    return 1
  fi
  actual="$(${tool} "${file}" 2>/dev/null || true)"
  got="${actual%% *}"
  if [[ ${got} != "${want}" ]]; then
    err "download-pack: sha256 mismatch for ${file##*/}"
    return 1
  fi
  return 0
}

#######################################
# Symlink one locked file into the Comfy models tree at the lock's dest.
# Globals:
#   MODELS_DIR
# Arguments:
#   $1  Repo id
#   $2  Repo-relative path
#   $3  Dest relative to the Comfy models root
# Outputs:
#   log line per link
# Returns:
#   0 on success; 1 when the source blob is missing
#######################################
pack_link_dest() {
  local src dest
  src="$(pack_file_path "${1}" "${2}")"
  dest="${MODELS_DIR}/comfy/${3}"
  if [[ ! -f ${src} ]]; then
    err "download-pack: missing blob ${src}"
    return 1
  fi
  if ! ln_sfn_relative "${src}" "${dest}"; then
    err "download-pack: could not link ${3}"
    return 1
  fi
  log "linked ${3}"
  return 0
}

#######################################
# Parse CLI.
# Globals:
#   CMD, PACK, JSON_FLAG, ACCEPTED
# Arguments:
#   $@  Operator flags
# Outputs:
#   Usage on -h
# Returns:
#   0; exits non-zero on an unknown flag
#######################################
parse_pack_args() {
  while [[ $# -gt 0 ]]; do
    case "${1}" in
      --json) JSON_FLAG="--json" ;;
      --pack)
        PACK="${2:?--pack requires an id}"
        shift
        ;;
      --pack=*) PACK="${1#--pack=}" ;;
      --accept-license)
        ACCEPTED+=("${2:?--accept-license requires a pack id}")
        shift
        ;;
      --accept-license=*) ACCEPTED+=("${1#--accept-license=}") ;;
      list | status | run | cleanup) CMD="${1}" ;;
      -h | --help)
        cat <<'EOF' >&2
Usage: download-pack list
       download-pack status --pack <id> [--json]
       download-pack run --pack <id> [--accept-license <id>]...
       download-pack cleanup --pack <id> [--json]
  Packs come from config/model-packs.json. Every pack is opt-in.
  capped packs need --accept-license; deferred packs are refused.
  There is no --all: the open set alone is about 426 GB.
EOF
        exit 0
        ;;
      *)
        err "Unknown download-pack flag: $1"
        exit 1
        ;;
    esac
    shift
  done
}

#######################################
# Readiness of one pack: every locked file present at its locked size.
# Globals:
#   None
# Arguments:
#   $@  Pack id plus any --accept-license flags
# Outputs:
#   Prints "ready missing" where missing is a count
# Returns:
#   0 when the gate allowed the pack (ready may still be false)
#######################################
pack_rows_into() {
  # Fills PACK_ROWS with the locked file rows, or returns the gate's failure.
  local out=""
  if ! out="$(pack_rows_for "$@")"; then
    return 1
  fi
  PACK_ROWS=()
  if [[ -n ${out} ]]; then
    mapfile -t PACK_ROWS <<<"${out}"
  fi
  return 0
}

pack_readiness() {
  local -a rows=()
  local line
  local missing=0
  rows=("${PACK_ROWS[@]+"${PACK_ROWS[@]}"}")
  for line in "${rows[@]}"; do
    IFS=$'\t' read -r _pk repo _rev path dest _bytes sha _gated _lic <<<"${line}"
    local src
    src="$(pack_file_path "${repo}" "${path}")"
    # Presence alone would call a truncated blob ready while run rejects it.
    if ! pack_file_present "${src}" || ! pack_verify_sha256 "${src}" "${sha}"; then
      missing=$((missing + 1))
    fi
  done
  if [[ ${missing} -eq 0 ]]; then
    echo "true 0"
  else
    echo "false ${missing}"
  fi
}

#######################################
# Status for one pack.
# Globals:
#   MODELS_DIR, PACK, JSON_FLAG
# Arguments:
#   None
# Outputs:
#   JSON or a log line
# Returns:
#   0; exits 1 when the pack is unknown or the gate refuses it
#######################################
cmd_pack_status() {
  local -a gate_args=(--pack "${PACK}")
  local a
  for a in "${ACCEPTED[@]+"${ACCEPTED[@]}"}"; do
    gate_args+=(--accept-license "${a}")
  done
  local -a rows=()
  local line
  pack_rows_into "${gate_args[@]}" || exit 1
  rows=("${PACK_ROWS[@]+"${PACK_ROWS[@]}"}")
  local ready missing
  read -r ready missing <<<"$(pack_readiness)" || exit 1
  local requires
  requires="$(pack_requires_for "${PACK}" | paste -sd '; ' -)"
  if [[ ${JSON_FLAG} == "--json" ]]; then
    printf '{"pack":"%s","ready":%s,"missing":%s,"files":%s,"requires":"%s"}\n' \
      "${PACK}" "${ready}" "${missing}" "${#rows[@]}" "${requires}"
  else
    log "${PACK}: ready=${ready} missing=${missing} files=${#rows[@]}"
    if [[ -n ${requires} ]]; then
      log "${PACK} also needs: ${requires}"
    fi
  fi
}

#######################################
# Fetch one pack, dependencies first.
# Globals:
#   MODELS_DIR, PACK, ACCEPTED
# Arguments:
#   None
# Outputs:
#   Progress via hf_download; a link per locked file
# Returns:
#   0 when every file verified; 1 on a gate refusal or a digest mismatch
#######################################
cmd_pack_run() {
  local -a gate_args=(--pack "${PACK}")
  local a
  for a in "${ACCEPTED[@]+"${ACCEPTED[@]}"}"; do
    gate_args+=(--accept-license "${a}")
  done
  local -a rows=()
  local line
  pack_rows_into "${gate_args[@]}" || exit 1
  rows=("${PACK_ROWS[@]+"${PACK_ROWS[@]}"}")
  local requires
  requires="$(pack_requires_for "${PACK}" | paste -sd '; ' -)"
  if [[ -n ${requires} ]]; then
    log "${PACK} also needs: ${requires}"
  fi
  check_hf_cli
  prepare_comfy_layout "${MODELS_DIR}" || exit 1
  local fetched=0 total=${#rows[@]}
  for line in "${rows[@]}"; do
    IFS=$'\t' read -r pk repo rev path dest _bytes sha _gated _lic <<<"${line}"
    local src
    src="$(pack_file_path "${repo}" "${path}")"
    if pack_file_present "${src}"; then
      log "skip ${dest}: already present"
    else
      mkdir -p "$(dirname "${src}")"
      log_step 1 "${total}" "pack ${pk}: ${dest}"
      HF_HOME="${MODELS_DIR}" hf_download "${repo}" --local-dir "$(pack_snapdir "${repo}")" \
        --revision "${rev}" --include "${path}" || exit 1
      if [[ ! -f ${src} ]]; then
        err "download-pack: ${repo} did not produce ${path} at revision ${rev}"
        exit 1
      fi
      fetched=$((fetched + 1))
    fi
    pack_verify_sha256 "${src}" "${sha}" || exit 1
    pack_link_dest "${repo}" "${path}" "${dest}" || exit 1
  done
  log "download-pack: ${PACK} ready under ${MODELS_DIR}/comfy (${fetched} fetched, ${total} files)"
}

#######################################
# Remove one pack's symlinks and its blobs.
# Globals:
#   MODELS_DIR, PACK
# Arguments:
#   None
# Outputs:
#   log line per removal
# Returns:
#   0; exits 1 when the gate refuses the pack
#######################################
cmd_pack_cleanup() {
  local -a gate_args=(--pack "${PACK}")
  local a
  for a in "${ACCEPTED[@]+"${ACCEPTED[@]}"}"; do
    gate_args+=(--accept-license "${a}")
  done
  local -a rows=()
  local line
  pack_rows_into "${gate_args[@]}" || exit 1
  rows=("${PACK_ROWS[@]+"${PACK_ROWS[@]}"}")
  local removed=0
  for line in "${rows[@]}"; do
    IFS=$'\t' read -r _pk repo _rev path dest _bytes _sha _gated _lic <<<"${line}"
    local src link
    src="$(pack_file_path "${repo}" "${path}")"
    link="${MODELS_DIR}/comfy/${dest}"
    if [[ -L ${link} ]]; then
      rm -f "${link}"
      log "unlinked ${dest}"
      removed=$((removed + 1))
    fi
    if [[ -f ${src} ]]; then
      # Two packs can name the same repo and path. Drop the blob only once no
      # surviving link still resolves to it, or the other pack dangles.
      local survivors
      survivors="$(find -L "${MODELS_DIR}/comfy" -samefile "${src}" 2>/dev/null | wc -l)"
      if [[ ${survivors} -gt 0 ]]; then
        log "kept ${src#"${MODELS_DIR}/"}: ${survivors} link(s) still resolve to it"
      else
        rm -f "${src}"
        log "removed ${src#"${MODELS_DIR}/"}"
      fi
    fi
  done
  rmdir --parents --ignore-fail-on-non-empty \
    "$(pack_snapdir "${PACK}")" >/dev/null 2>&1 || true
  log "download-pack: ${PACK} cleanup removed ${removed} link(s)"
}

#######################################
# List every pack in the lock.
# Globals:
#   JSON_FLAG
# Arguments:
#   None
# Outputs:
#   TSV or JSON rows
# Returns:
#   Reader exit code
#######################################
cmd_pack_list() {
  if [[ ${JSON_FLAG} == "--json" ]]; then
    pack_reader list --json
  else
    pack_reader list
  fi
}

#######################################
# Dispatcher.
# Globals:
#   CMD, PACK
# Arguments:
#   $@  Operator flags
# Outputs:
#   Subcommand output
# Returns:
#   0 on success; non-zero on failure
#######################################
main() {
  parse_pack_args "$@"
  case "${CMD}" in
    list) cmd_pack_list ;;
    status)
      [[ -n ${PACK} ]] || {
        err "download-pack status requires --pack"
        exit 1
      }
      cmd_pack_status
      ;;
    run)
      [[ -n ${PACK} ]] || {
        err "download-pack run requires --pack"
        exit 1
      }
      cmd_pack_run
      ;;
    cleanup)
      [[ -n ${PACK} ]] || {
        err "download-pack cleanup requires --pack"
        exit 1
      }
      cmd_pack_cleanup
      ;;
    *)
      err "Unknown command: ${CMD}"
      exit 1
      ;;
  esac
}

if [[ ${BASH_SOURCE[0]} == "${0}" ]]; then
  main "$@"
fi
