#!/usr/bin/env python3
"""Reader for config/model-packs.json (stdlib only).

The pack lock is JSON on purpose: the repo installs no PyYAML in the test lane,
the same reason `scripts/lib/model_manifest.py` hand-parses its restricted YAML.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import TypedDict

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PATH = REPO_ROOT / "config" / "model-packs.json"

PACK_CLASSES = ("open", "capped", "deferred")
"""Every license class a pack may carry."""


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

    sha256: int | str | None
    """Blob sha256, or None when the repo exposes none."""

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
            files.append(
                PackFile(
                    repo=str(row["repo"]),
                    revision=str(row["revision"]),
                    path=str(row["path"]),
                    dest=str(row["dest"]),
                    bytes=int(row["bytes"]),
                    sha256=row.get("sha256"),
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
    """Decide whether a pack may be fetched.

    Args:
        pack_id: Pack the operator asked for.
        packs: Loaded pack lock.
        accepted: Pack ids the operator passed to `--accept-license`.

    Returns:
        Empty when the pack may run, otherwise the reason it may not.
    """
    if pack_id not in packs:
        return f"unknown pack: {pack_id}"
    cls = packs[pack_id]["cls"]
    if cls == "deferred":
        return f"pack {pack_id!r} is deferred and cannot be fetched"
    if cls == "capped" and pack_id not in accepted:
        return f"pack {pack_id!r} is capped; pass --accept-license {pack_id}"
    return ""


def _main(argv: list[str] | None = None) -> int:
    """CLI entry point.

    Args:
        argv: Argument list, or None for `sys.argv`.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(description="Inspect config/model-packs.json.")
    parser.add_argument("command", choices=("list", "show", "order", "gate"))
    parser.add_argument("--pack", default="", help="Pack id for show, order, or gate.")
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
        print(json.dumps(rows, indent=1) if args.json else "\n".join(
            f"{r['id']}\t{r['class']}\t{r['bytes']}\t{r['files']}" for r in rows
        ))
        return 0

    if not args.pack:
        print("error: --pack is required", file=sys.stderr)
        return 2

    try:
        if args.command == "show":
            payload: object = packs[args.pack]
        elif args.command == "order":
            payload = resolve_order(args.pack, packs)
        else:
            payload = {"pack": args.pack, "reason": gate(args.pack, packs, frozenset())}
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(payload, indent=1) if args.json else json.dumps(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
