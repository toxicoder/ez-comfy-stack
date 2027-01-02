#!/usr/bin/env python3
"""Reader for config/model-packs.json (stdlib only).

The pack lock is JSON on purpose: the repo installs no PyYAML in the test lane,
the same reason `scripts/lib/model_manifest.py` hand-parses its restricted YAML.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import TypedDict

REPO_ROOT = Path(__file__).resolve().parents[2]
"""Checkout root; the pack lock lives under it."""

DEFAULT_PATH = REPO_ROOT / "config" / "model-packs.json"
"""Pack lock every caller reads unless it names another path."""

PACK_CLASSES = ("open", "capped", "deferred")
"""Every license class a pack may carry."""

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
"""Shape of the lowercase hex digest the lock pins for every file."""


class PackFile(TypedDict):
    """One locked file inside a pack."""

    repo: str
    """Hugging Face repo id."""

    revision: str
    """Pinned commit the file is resolved at."""

    path: str
    """Path inside the repo, with the `.safetensors` rule already applied."""

    dest: str
    """Destination relative to the Comfy models root."""

    bytes: int
    """Blob size in bytes."""

    sha256: str
    """Blob sha256 as 64 lowercase hex characters, never empty."""

    gated: bool
    """Whether the repo needs a token to fetch the blob."""

    license: str
    """License that governs this file, override applied."""


class Pack(TypedDict):
    """One model pack."""

    cls: str
    """License class: `open`, `capped`, or `deferred`."""

    license: str
    """Pack-level license name."""

    default: bool
    """Always False: no pack joins the default download."""

    depends: list[str]
    """Other pack ids this pack needs first."""

    requires: list[str]
    """Prerequisites the lock does not carry, named as the command that has them."""

    bytes: int
    """Total blob size in bytes."""

    files: list[PackFile]
    """The locked files."""


def _safe_relative(field: str, pack_id: str, value: str) -> str:
    """Reject a lock path that escapes the tree it is joined onto.

    The lock is data, but `dest` reaches `ln -s` and `path` reaches a repo
    snapshot directory, so a `..` segment or a leading `/` would write outside
    `${MODELS_DIR}`. Refusing it here keeps every consumer from re-checking.

    Args:
        field: Name of the field, for the error message.
        pack_id: Pack the offending row belongs to.
        value: The value read from the lock.

    Returns:
        The value unchanged when it is a safe relative path.

    Raises:
        ValueError: The value is absolute or carries a `..` segment.
    """
    if value.startswith("/") or ".." in Path(value).parts:
        raise ValueError(f"pack {pack_id!r} has {field} {value!r} outside the models tree")
    return value


def load_packs(path: Path | str = DEFAULT_PATH) -> dict[str, Pack]:
    """Read the pack lock.

    Args:
        path: Pack lock location.

    Returns:
        Pack id to pack row.

    Raises:
        ValueError: The document is missing, malformed, or carries an unknown
            class or an unknown dependency.
    """
    target = Path(path)
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"pack lock not found: {target}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"pack lock is not valid JSON: {target}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ValueError(f"pack lock must be an object: {target}")
    packs_raw = raw.get("packs")
    if not isinstance(packs_raw, dict):
        raise ValueError(f"pack lock has no packs object: {target}")

    packs: dict[str, Pack] = {}
    for pack_id in sorted(packs_raw):
        entry = packs_raw[pack_id]
        if not isinstance(entry, dict):
            raise ValueError(f"pack {pack_id!r} is not an object")
        cls = entry.get("cls", entry.get("class"))
        if cls not in PACK_CLASSES:
            raise ValueError(f"pack {pack_id!r} has class {cls!r}, expected one of {PACK_CLASSES}")
        files_raw = entry.get("files")
        if not isinstance(files_raw, list) or not files_raw:
            raise ValueError(f"pack {pack_id!r} has no files")
        files: list[PackFile] = []
        for row in files_raw:
            if not isinstance(row, dict):
                raise ValueError(f"pack {pack_id!r} has a file row that is not an object")
            digest = str(row.get("sha256") or "")
            if not SHA256_RE.fullmatch(digest):
                raise ValueError(
                    f"pack {pack_id!r} file {row.get('path')!r} has sha256 "
                    f"{digest!r}, expected 64 lowercase hex characters"
                )
            files.append(
                PackFile(
                    repo=str(row["repo"]),
                    revision=str(row["revision"]),
                    path=_safe_relative("path", pack_id, str(row["path"])),
                    dest=_safe_relative("dest", pack_id, str(row["dest"])),
                    bytes=int(row["bytes"]),
                    sha256=digest,
                    gated=bool(row.get("gated", False)),
                    license=str(row.get("license", "")),
                )
            )
        depends = [str(d) for d in entry.get("depends", [])]
        packs[pack_id] = Pack(
            cls=str(cls),
            license=str(entry.get("license", "")),
            default=bool(entry.get("default", False)),
            depends=depends,
            requires=[str(r) for r in entry.get("requires", [])],
            bytes=int(entry.get("bytes", 0)),
            files=files,
        )

    unknown = {d for p in packs.values() for d in p["depends"]} - set(packs)
    if unknown:
        raise ValueError(f"packs depend on unknown ids: {sorted(unknown)}")
    return packs


def resolve_order(pack_id: str, packs: dict[str, Pack]) -> list[str]:
    """Return the packs to fetch before `pack_id`, dependencies first.

    Args:
        pack_id: Pack the operator asked for.
        packs: Loaded pack lock.

    Returns:
        Dependency pack ids in fetch order, excluding `pack_id` itself.

    Raises:
        ValueError: The pack is unknown, or the dependency graph has a cycle.
    """
    if pack_id not in packs:
        raise ValueError(f"unknown pack: {pack_id}")
    order: list[str] = []
    seen: set[str] = set()

    def visit(current: str, stack: tuple[str, ...]) -> None:
        """Depth-first append of one pack after every pack it depends on.

        Args:
            current: Pack id to visit.
            stack: Ids on the current path, for the cycle message.
        """
        if current in seen:
            return
        if current in stack:
            cycle = " -> ".join((*stack, current))
            raise ValueError(f"dependency cycle: {cycle}")
        for dep in packs[current]["depends"]:
            visit(dep, (*stack, current))
        seen.add(current)
        order.append(current)

    visit(pack_id, ())
    order.remove(pack_id)
    return order


def gate(pack_id: str, packs: dict[str, Pack], accepted: frozenset[str]) -> str:
    """Decide whether a pack may be fetched, dependencies included.

    A dependency ships bytes under its own license, so accepting the root pack
    does not accept `ltx-upscaler` on its behalf. Every id the fetch would touch
    is checked, root first, so the operator is told about the pack they named
    before the one they did not.

    Args:
        pack_id: Pack the operator asked for.
        packs: Loaded pack lock.
        accepted: Pack ids the operator passed to `--accept-license`.

    Returns:
        Empty when the pack may run, otherwise the reason it may not.
    """
    if pack_id not in packs:
        return f"unknown pack: {pack_id}"
    order = [pack_id, *resolve_order(pack_id, packs)]
    for member in order:
        cls = packs[member]["cls"]
        if cls == "deferred":
            return f"pack {member!r} is deferred and cannot be fetched"
        if cls == "capped" and member not in accepted:
            return f"pack {member!r} is capped; pass --accept-license {member}"
    return ""


def accepted_packs(values: list[str] | None) -> frozenset[str]:
    """Build the acceptance set from repeated `--accept-license` values.

    Args:
        values: Pack ids the operator accepted, or None.

    Returns:
        Frozenset of accepted pack ids.
    """
    return frozenset(values or [])


def _rows(pack_id: str, packs: dict[str, Pack]) -> list[str]:
    """Render every file to fetch for a pack, dependencies first.

    Args:
        pack_id: Pack the operator asked for.
        packs: Loaded pack lock.

    Returns:
        Tab-separated rows: pack, repo, revision, path, dest, bytes, sha256,
        gated, license. An empty sha256 renders as an empty field.
    """
    order = [*resolve_order(pack_id, packs), pack_id]
    rows: list[str] = []
    for current in order:
        for row in packs[current]["files"]:
            rows.append(
                "\t".join((
                    current,
                    row["repo"],
                    row["revision"],
                    row["path"],
                    row["dest"],
                    str(row["bytes"]),
                    str(row["sha256"] or ""),
                    "1" if row["gated"] else "0",
                    row["license"],
                ))
            )
    return rows


def _main(argv: list[str] | None = None) -> int:
    """CLI entry point.

    Args:
        argv: Argument list, or None for `sys.argv`.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(description="Inspect config/model-packs.json.")
    parser.add_argument("command", choices=("list", "show", "order", "gate", "rows", "requires"))
    parser.add_argument("--pack", default="", help="Pack id for every command but list.")
    parser.add_argument(
        "--accept-license",
        action="append",
        default=[],
        metavar="PACK",
        help="Accept a capped pack's license. Repeatable.",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON.")
    args = parser.parse_args(argv)

    try:
        # Read DEFAULT_PATH at call time so a test can point the CLI elsewhere.
        packs = load_packs(DEFAULT_PATH)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.command == "list":
        rows = [
            {"id": pid, "class": p["cls"], "bytes": p["bytes"], "files": len(p["files"])}
            for pid, p in sorted(packs.items())
        ]
        if args.json:
            print(json.dumps(rows, indent=1))
        else:
            print("\n".join(f"{r['id']}\t{r['class']}\t{r['bytes']}\t{r['files']}" for r in rows))
        return 0

    if not args.pack:
        print("error: --pack is required", file=sys.stderr)
        return 2

    accepted = accepted_packs(args.accept_license)
    try:
        payload: Pack | list[str] | dict[str, str]
        if args.command == "show":
            payload = packs[args.pack]
        elif args.command == "order":
            payload = resolve_order(args.pack, packs)
        elif args.command == "rows":
            gate_reason = gate(args.pack, packs, accepted)
            if gate_reason:
                print(f"error: {gate_reason}", file=sys.stderr)
                return 2
            file_rows = _rows(args.pack, packs)
            print("\n".join(file_rows))
            return 0
        elif args.command == "requires":
            requires = packs[args.pack]["requires"]
            print("\n".join(requires) if not args.json else json.dumps(requires))
            return 0
        else:
            payload = {"pack": args.pack, "reason": gate(args.pack, packs, accepted)}
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(payload, indent=1))
    else:
        print(json.dumps(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
