"""Browse, rename, move, and permanently delete files under two roots.

Hermetic: stdlib only. Comfy ``folder_paths`` and ``ez_common`` are optional.
Reads follow symlinks but report ``lstat`` bytes, so a link never lies about
its own size. Every mutation refuses a symlink, and delete is permanent:
``Path.unlink()``, never a move to a trash or ``.bak`` name.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import TypedDict

MAX_TREE_ENTRIES = 500
"""Largest number of rows :func:`list_tree` returns for one directory."""

MAX_SEARCH_MATCHES = 200
"""Largest number of hits :func:`search_files` returns for one needle."""

_IMAGE_SUFFIXES = frozenset({".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"})
"""Still suffixes reported as the ``image`` kind."""

_VIDEO_SUFFIXES = frozenset({".mp4", ".webm", ".mkv", ".mov", ".avi"})
"""Video suffixes reported as the ``video`` kind."""

_AUDIO_SUFFIXES = frozenset({".wav", ".flac", ".mp3", ".m4a", ".ogg", ".aac"})
"""Audio suffixes reported as the ``audio`` kind."""

_TEXT_SUFFIXES = frozenset(
    {".txt", ".md", ".json", ".yaml", ".yml", ".csv", ".log", ".py"}
)
"""Plain-text suffixes reported as the ``text`` kind."""

_MODEL_SUFFIXES = frozenset(
    {".safetensors", ".ckpt", ".pt", ".pth", ".bin", ".gguf", ".onnx", ".glb"}
)
"""Weight and mesh suffixes reported as the ``model`` kind."""


class FilesError(ValueError):
    """Operator-facing refuse carrying a stable machine code.

    Attributes:
        code: One of ``bad-root``, ``path-escapes-root``, ``missing``,
            ``not-a-directory``, ``not-a-file``, ``symlink-refused``,
            ``bad-name``, ``destination-exists``, ``cap-exceeded``, or
            ``empty-batch``. The client switches on this, never on the text.
        message: One-line operator-facing reason.
    """

    code: str
    message: str

    def __init__(self, code: str, message: str) -> None:
        """Record one refuse.

        Args:
            code: Stable machine code for the client.
            message: Operator-facing reason.
        """
        super().__init__(message)
        self.code = code
        self.message = message


class Entry(TypedDict):
    """One row of a directory listing.

    Attributes:
        rel: Path relative to the root, ``/``-separated.
        name: File or directory name.
        kind: ``image``, ``video``, ``audio``, ``text``, ``model``, or
            ``other``. A directory is always ``other``; ``is_dir`` says so.
        size: Byte length from ``lstat``. 0 for a directory.
        mtime: Unix mtime (seconds) from ``lstat``. 0.0 for a directory.
        is_dir: True for a directory, symlinks included.
    """

    rel: str
    name: str
    kind: str
    size: int
    mtime: float
    is_dir: bool


class SearchHit(TypedDict):
    """One file whose name matched a search needle.

    Attributes:
        rel: Path relative to the root, ``/``-separated.
        name: File name.
        kind: ``image``, ``video``, ``audio``, ``text``, ``model``, or
            ``other``.
        size: Byte length from ``lstat``.
        mtime: Unix mtime (seconds) from ``lstat``.
    """

    rel: str
    name: str
    kind: str
    size: int
    mtime: float


def root_for(root_id: str) -> Path:
    """Resolve a root id to its directory.

    The client sends an id, never a path. An unknown id is a refuse, never a
    fallback to the output root.

    Args:
        root_id: ``output`` or ``input``.

    Returns:
        Root directory (may not exist yet).

    Raises:
        FilesError: ``bad-root`` for any id other than the two above.
    """
    if root_id == "output":
        try:
            from ez_common import output_root

            return output_root(default="/outputs")
        except Exception:  # noqa: BLE001 - Comfy optional in unit tests
            env = (os.environ.get("COMFY_OUTPUT_DIR") or "").strip()
            if env:
                return Path(env)
            try:
                import folder_paths

                return Path(folder_paths.get_output_directory())
            except Exception:  # noqa: BLE001 - Comfy optional in unit tests
                return Path("/outputs")
    if root_id == "input":
        try:
            import folder_paths

            raw = folder_paths.get_input_directory()
            if raw:
                return Path(raw)
        except Exception:  # noqa: BLE001 - Comfy optional in unit tests
            pass
        # The output branch above cannot raise bad-root, so this terminates.
        return root_for("output") / "input"
    raise FilesError("bad-root", f"unknown root: {root_id}")


def _kind_of(name: str) -> str:
    """Return the browser kind token for one file name.

    Args:
        name: File name (no directory).

    Returns:
        ``image``, ``video``, ``audio``, ``text``, ``model``, or ``other``.
    """
    suffix = Path(name).suffix.lower()
    if suffix in _IMAGE_SUFFIXES:
        return "image"
    if suffix in _VIDEO_SUFFIXES:
        return "video"
    if suffix in _AUDIO_SUFFIXES:
        return "audio"
    if suffix in _TEXT_SUFFIXES:
        return "text"
    if suffix in _MODEL_SUFFIXES:
        return "model"
    return "other"


def _row(path: Path, base: Path) -> Entry:
    """Build one listing row for ``path`` under ``base``.

    ``is_dir`` follows a symlink, but ``size`` and ``mtime`` come from
    ``lstat`` so a link reports its own bytes, not its target's.

    Args:
        path: Entry path.
        base: Resolved root the row is relative to.

    Returns:
        The row, with ``rel`` relative to ``base``.
    """
    is_dir = path.is_dir()
    if is_dir:
        size, mtime = 0, 0.0
    else:
        info = path.lstat()
        size, mtime = int(info.st_size), float(info.st_mtime)
    return {
        "rel": path.relative_to(base).as_posix(),
        "name": path.name,
        "kind": "other" if is_dir else _kind_of(path.name),
        "size": size,
        "mtime": mtime,
        "is_dir": is_dir,
    }


def _resolve(base: Path, rel: str) -> Path:
    """Return ``rel`` inside ``base``, refusing anything that leaves it.

    Args:
        base: Resolved root directory.
        rel: Relative path using ``/`` or the OS separator.

    Returns:
        The path inside the root (``base`` itself when ``rel`` is empty).

    Raises:
        FilesError: ``path-escapes-root`` for a ``.`` or ``..`` segment or a
            path that resolves outside the root.
    """
    text = str(rel or "").replace("\\", "/").lstrip("/")
    if text in {".", ".."} or ".." in Path(text).parts:
        raise FilesError("path-escapes-root", f"path escapes the root: {rel}")
    path = base / text
    try:
        path.resolve().relative_to(base)
    except ValueError as exc:
        raise FilesError("path-escapes-root", f"path escapes the root: {rel}") from exc
    return path


def _resolve_editable(base: Path, rel: str) -> Path:
    """Return the regular file ``rel`` names, refusing links and directories.

    Mutations never touch a symlink: the link is a pointer someone else owns,
    so editing through it would write outside the browser's reach.

    Args:
        base: Resolved root directory.
        rel: Relative path.

    Returns:
        The existing regular file.

    Raises:
        FilesError: ``path-escapes-root``, ``symlink-refused``, ``missing``,
            or ``not-a-file``.
    """
    path = _resolve(base, rel)
    if path.is_symlink():
        raise FilesError("symlink-refused", f"refusing symlink: {rel}")
    if not path.exists():
        raise FilesError("missing", f"missing: {rel}")
    if path.is_dir():
        raise FilesError("not-a-file", f"not a file: {rel}")
    return path


def list_tree(root_id: str, rel: str = "") -> list[Entry]:
    """List one directory under a root.

    Only the immediate children are returned: the panel expands a directory
    lazily instead of walking the whole tree. Rows stop at
    :data:`MAX_TREE_ENTRIES`, so a caller can report a truncated listing.

    Args:
        root_id: ``output`` or ``input``.
        rel: Directory relative to the root; ``""`` is the root itself.

    Returns:
        Rows sorted directories first, then by name, case-insensitively.

    Raises:
        FilesError: ``bad-root``, ``path-escapes-root``, ``missing``, or
            ``not-a-directory``.
    """
    base = root_for(root_id).resolve()
    path = _resolve(base, rel)
    if not path.exists():
        raise FilesError("missing", f"missing: {rel or '/'}")
    if not path.is_dir():
        raise FilesError("not-a-directory", f"not a directory: {rel}")
    entries: list[Entry] = []
    for child in sorted(
        path.iterdir(), key=lambda item: (not item.is_dir(), item.name.lower())
    ):
        entries.append(_row(child, base))
        if len(entries) >= MAX_TREE_ENTRIES:
            break
    return entries


def search_files(root_id: str, needle: str) -> list[SearchHit]:
    """Find files under a root whose name contains ``needle``.

    The match is a case-folded substring of the file name only, so a search
    for a directory name returns nothing: rows are files the panel can act on.
    Hits stop at :data:`MAX_SEARCH_MATCHES`.

    Args:
        root_id: ``output`` or ``input``.
        needle: Search text; at least 2 characters once stripped.

    Returns:
        Hits in directory-walk order.

    Raises:
        FilesError: ``bad-root`` or ``bad-name``.
    """
    text = (needle or "").strip().lower()
    if len(text) < 2:
        raise FilesError("bad-name", "search needs at least 2 characters")
    base = root_for(root_id).resolve()
    hits: list[SearchHit] = []
    for path in base.rglob("*"):
        if path.is_dir():
            continue
        if text not in path.name.lower():
            continue
        if len(hits) >= MAX_SEARCH_MATCHES:
            break
        row = _row(path, base)
        hits.append(
            {
                "rel": row["rel"],
                "name": row["name"],
                "kind": row["kind"],
                "size": row["size"],
                "mtime": row["mtime"],
            }
        )
    return hits


def rename_entry(root_id: str, rel: str, name: str) -> str:
    """Rename one file in place. Never overwrites.

    Args:
        root_id: ``output`` or ``input``.
        rel: File relative to the root.
        name: New file name; no directory part allowed.

    Returns:
        The new relative path.

    Raises:
        FilesError: ``bad-root``, ``bad-name``, ``path-escapes-root``,
            ``symlink-refused``, ``missing``, ``not-a-file``, or
            ``destination-exists``.
    """
    if not name or "/" in name or "\\" in name or "\0" in name:
        raise FilesError("bad-name", f"bad file name: {name!r}")
    if name in {".", ".."}:
        raise FilesError("bad-name", f"bad file name: {name!r}")
    base = root_for(root_id).resolve()
    src = _resolve_editable(base, rel)
    dest = src.parent / name
    if dest.exists() or dest.is_symlink():
        raise FilesError("destination-exists", f"already exists: {name}")
    src.rename(dest)
    return dest.relative_to(base).as_posix()


def move_entry(root_id: str, rel: str, to_root: str, to_dir: str) -> str:
    """Move one file into a directory under another root. Never overwrites.

    Args:
        root_id: Source root, ``output`` or ``input``.
        rel: File relative to the source root.
        to_root: Destination root id.
        to_dir: Destination directory relative to ``to_root``; ``""`` is the
            destination root itself.

    Returns:
        The new relative path, relative to ``to_root``.

    Raises:
        FilesError: ``bad-root``, ``path-escapes-root``, ``symlink-refused``,
            ``missing``, ``not-a-file``, ``not-a-directory``, or
            ``destination-exists``.
    """
    base = root_for(root_id).resolve()
    src = _resolve_editable(base, rel)
    dest_base = root_for(to_root).resolve()
    dest_dir = _resolve(dest_base, to_dir)
    if not dest_dir.exists():
        raise FilesError("missing", f"missing: {to_dir}")
    if not dest_dir.is_dir():
        raise FilesError("not-a-directory", f"not a directory: {to_dir}")
    dest = dest_dir / src.name
    if dest.exists() or dest.is_symlink():
        raise FilesError("destination-exists", f"already exists: {to_dir}/{src.name}")
    src.rename(dest)
    return dest.relative_to(dest_base).as_posix()


def delete_entry(
    root_id: str, rels: list[str]
) -> tuple[list[str], list[dict[str, str]]]:
    """Permanently unlink files under one root.

    ``Path.unlink()`` is the whole operation: there is no trash, no ``.bak``,
    and no move-aside, so the confirm step in the panel has to say so. One
    refuse does not abort the batch; it and any ``OSError`` from ``unlink``
    land in ``errors`` instead, so one row never costs the whole batch.

    Args:
        root_id: ``output`` or ``input``.
        rels: Relative paths; blank and duplicate entries are dropped.

    Returns:
        ``(deleted, errors)`` where errors are ``{rel, error}`` in the order
        the batch listed them.

    Raises:
        FilesError: ``bad-root``, ``empty-batch``, or ``cap-exceeded``.
    """
    cleaned: list[str] = []
    seen: set[str] = set()
    for raw in rels:
        text = str(raw or "").strip()
        if not text or text in seen:
            continue
        seen.add(text)
        cleaned.append(text)
    if not cleaned:
        raise FilesError("empty-batch", "nothing to delete")
    if len(cleaned) > MAX_TREE_ENTRIES:
        raise FilesError("cap-exceeded", f"too many files: {len(cleaned)}")
    base = root_for(root_id).resolve()
    deleted: list[str] = []
    errors: list[dict[str, str]] = []
    for rel in cleaned:
        try:
            path = _resolve_editable(base, rel)
            path.unlink()
        except FilesError as exc:
            errors.append({"rel": rel, "error": exc.message})
            continue
        except OSError as exc:
            errors.append({"rel": rel, "error": str(exc)})
            continue
        deleted.append(rel)
    return deleted, errors
