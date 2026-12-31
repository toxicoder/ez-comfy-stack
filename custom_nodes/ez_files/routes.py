"""Fail-soft PromptServer routes for the Files browser panel.

Hermetic import: aiohttp / ``server.PromptServer`` are optional. Tests call
:func:`handle_tree`, :func:`handle_search`, :func:`handle_rename`,
:func:`handle_move`, and :func:`handle_delete` with plain dicts. The client
sends a root id, never a path, and every answer is a 200 or a 400: a
:class:`~ez_files.browser.FilesError` answers with its own ``code``, and
anything unexpected answers ``internal`` rather than a 500.
"""

from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable, Mapping
from typing import TYPE_CHECKING, Protocol

from .browser import (
    MAX_SEARCH_MATCHES,
    MAX_TREE_ENTRIES,
    Entry,
    FilesError,
    SearchHit,
    delete_entry,
    list_tree,
    move_entry,
    rename_entry,
    root_for,
    search_files,
)

if TYPE_CHECKING:
    from ez_common import Json, JsonMap


class JsonResponder(Protocol):
    """aiohttp ``web.json_response`` or a test stand-in for it."""

    def __call__(self, payload: JsonMap, *, status: int = ...) -> object:
        """Build one route response.

        Args:
            payload: JSON-serialisable body.
            status: HTTP status code.

        Returns:
            Whatever the server framework expects.
        """
        ...


def _refuse(code: str, message: str) -> tuple[int, dict[str, Json]]:
    """Build the one refusal body every route in this pack answers with.

    Args:
        code: Stable machine code: a :class:`FilesError` code or ``internal``.
        message: One-line operator-facing reason.

    Returns:
        ``(400, {ok: False, error, message})``.
    """
    return 400, {"ok": False, "error": code, "message": message}


def _one_line(exc: Exception) -> str:
    """Collapse an exception into a single wire-safe line.

    Args:
        exc: The exception a handler caught.

    Returns:
        Its text with every run of whitespace folded to one space, or the
        exception class name when it carries no text at all.
    """
    text = " ".join(str(exc).split())
    return text or type(exc).__name__


def _text(args: Mapping[str, Json], key: str) -> str:
    """Read one string field out of a query or body.

    Args:
        args: Query or body mapping.
        key: Field name.

    Returns:
        The stripped value, or ``""`` when the field is absent or not a
        string. A missing ``root`` then refuses as ``bad-root`` downstream
        rather than guessing a root.
    """
    raw = args.get(key)
    return raw.strip() if isinstance(raw, str) else ""


def _rels(args: Mapping[str, Json]) -> list[str]:
    """Collect ``rels`` (a list) or ``rel`` (one string) from a body.

    Prefers a non-empty ``rels`` list. Falls back to a single ``rel`` string
    so the panel can delete one row or a whole selection with one route.

    Args:
        args: Body mapping.

    Returns:
        Relative paths (may be empty, which ``delete_entry`` refuses).
    """
    raw = args.get("rels")
    if isinstance(raw, list):
        found = [str(item).strip() for item in raw if str(item).strip()]
        if found:
            return found
    rel = _text(args, "rel")
    return [rel] if rel else []


def _entry_row(entry: Entry) -> dict[str, Json]:
    """Translate one browser row onto the wire.

    The wire key is ``isDir``; the Python key is ``is_dir``. The translation
    happens here and nowhere else, so no Python key name reaches the client.

    Args:
        entry: One row from :func:`~ez_files.browser.list_tree`.

    Returns:
        The row with camelCase wire keys.
    """
    return {
        "rel": entry["rel"],
        "name": entry["name"],
        "kind": entry["kind"],
        "size": entry["size"],
        "mtime": entry["mtime"],
        "isDir": entry["is_dir"],
    }


def _hit_row(hit: SearchHit) -> dict[str, Json]:
    """Translate one search hit onto the wire.

    Args:
        hit: One hit from :func:`~ez_files.browser.search_files`.

    Returns:
        The hit with wire keys. A hit is always a file, so it carries no
        ``isDir``.
    """
    return {
        "rel": hit["rel"],
        "name": hit["name"],
        "kind": hit["kind"],
        "size": hit["size"],
        "mtime": hit["mtime"],
    }


def handle_tree(args: Mapping[str, Json]) -> tuple[int, dict[str, Json]]:
    """Body for ``GET /ez_files/tree``.

    Args:
        args: Query with ``root`` (a root id) and optional ``path`` (a
            directory relative to that root; ``""`` is the root itself).

    Returns:
        ``(200, {ok, root, rootPath, path, entries, truncated})``, where each
        entry carries ``rel``, ``name``, ``kind``, ``size``, ``mtime``, and
        ``isDir``. ``truncated`` is true at the row cap. A refusal is
        ``(400, {ok, error, message})``.
    """
    root_id = _text(args, "root")
    rel = _text(args, "path")
    try:
        base = root_for(root_id)
        entries = list_tree(root_id, rel)
    except FilesError as exc:
        return _refuse(exc.code, exc.message)
    except Exception as exc:  # noqa: BLE001 - a route never answers 500
        return _refuse("internal", _one_line(exc))
    rows: list[Json] = [_entry_row(entry) for entry in entries]
    return 200, {
        "ok": True,
        "root": root_id,
        "rootPath": str(base),
        "path": rel,
        "entries": rows,
        "truncated": len(entries) >= MAX_TREE_ENTRIES,
    }


def handle_search(args: Mapping[str, Json]) -> tuple[int, dict[str, Json]]:
    """Body for ``GET /ez_files/search``.

    Args:
        args: Query with ``root`` (a root id) and ``q`` (the needle).

    Returns:
        ``(200, {ok, root, q, matches, truncated})``, where each match carries
        ``rel``, ``name``, ``kind``, ``size``, and ``mtime``. ``truncated`` is
        true at the hit cap. A refusal is ``(400, {ok, error, message})``.
    """
    root_id = _text(args, "root")
    needle = _text(args, "q")
    try:
        hits = search_files(root_id, needle)
    except FilesError as exc:
        return _refuse(exc.code, exc.message)
    except Exception as exc:  # noqa: BLE001 - a route never answers 500
        return _refuse("internal", _one_line(exc))
    matches: list[Json] = [_hit_row(hit) for hit in hits]
    return 200, {
        "ok": True,
        "root": root_id,
        "q": needle,
        "matches": matches,
        "truncated": len(hits) >= MAX_SEARCH_MATCHES,
    }


def handle_rename(body: Mapping[str, Json]) -> tuple[int, dict[str, Json]]:
    """Body for ``POST /ez_files/rename``.

    Args:
        body: Body with ``root`` (a root id), ``rel``, and ``name``.

    Returns:
        ``(200, {ok, root, rel})`` with the new relative path, or
        ``(400, {ok, error, message})``.
    """
    root_id = _text(body, "root")
    rel = _text(body, "rel")
    name = _text(body, "name")
    try:
        new_rel = rename_entry(root_id, rel, name)
    except FilesError as exc:
        return _refuse(exc.code, exc.message)
    except Exception as exc:  # noqa: BLE001 - a route never answers 500
        return _refuse("internal", _one_line(exc))
    return 200, {"ok": True, "root": root_id, "rel": new_rel}


def handle_move(body: Mapping[str, Json]) -> tuple[int, dict[str, Json]]:
    """Body for ``POST /ez_files/move``.

    ``rel`` in the answer is relative to ``toRoot``, which is what
    :func:`~ez_files.browser.move_entry` returns; ``root`` echoes the source
    root id the request carried.

    Args:
        body: Body with ``root``, ``rel``, ``toRoot``, and ``toDir``.

    Returns:
        ``(200, {ok, root, rel})``, or ``(400, {ok, error, message})``.
    """
    root_id = _text(body, "root")
    rel = _text(body, "rel")
    to_root = _text(body, "toRoot")
    to_dir = _text(body, "toDir")
    try:
        new_rel = move_entry(root_id, rel, to_root, to_dir)
    except FilesError as exc:
        return _refuse(exc.code, exc.message)
    except Exception as exc:  # noqa: BLE001 - a route never answers 500
        return _refuse("internal", _one_line(exc))
    return 200, {"ok": True, "root": root_id, "rel": new_rel}


def handle_delete(body: Mapping[str, Json]) -> tuple[int, dict[str, Json]]:
    """Body for ``POST /ez_files/delete``.

    A delete is permanent and one refuse does not abort the batch, so a 200
    can still carry per-row ``errors``: the request was accepted and answered,
    and the rows that refused are named in the body.

    Args:
        body: Body with ``root`` and either ``rel`` or ``rels``.

    Returns:
        ``(200, {ok, root, deleted, errors})``, or ``(400, {ok, error,
        message})`` for a batch-level refuse such as ``empty-batch``.
    """
    root_id = _text(body, "root")
    rels = _rels(body)
    try:
        deleted, errors = delete_entry(root_id, rels)
    except FilesError as exc:
        return _refuse(exc.code, exc.message)
    except Exception as exc:  # noqa: BLE001 - a route never answers 500
        return _refuse("internal", _one_line(exc))
    names: list[Json] = [str(item) for item in deleted]
    rows: list[Json] = [{"rel": item["rel"], "error": item["error"]} for item in errors]
    return 200, {
        "ok": True,
        "root": root_id,
        "deleted": names,
        "errors": rows,
    }


async def request_json(request: object) -> Json:
    """Read a JSON body from an aiohttp-like request.

    Args:
        request: Object with an optional ``json`` callable (async or sync).

    Returns:
        Parsed body, or ``{}`` when missing or invalid.
    """
    json_fn: Callable[[], Json | Awaitable[Json]] | None = getattr(
        request, "json", None
    )
    if not callable(json_fn):
        return {}
    try:
        raw = json_fn()
        if inspect.isawaitable(raw):
            return await raw
        return raw
    except Exception:  # noqa: BLE001 - empty/invalid body
        return {}


def register_routes(
    *,
    server: object | None = None,
    json_response: JsonResponder | None = None,
) -> bool:
    """Attach ``/ez_files/*`` when PromptServer (or a stand-in) exists.

    Args:
        server: Optional PromptServer stand-in with ``routes.get`` / ``post``.
        json_response: Optional ``(payload, status=)`` factory. Defaults to
            aiohttp ``web.json_response`` when that import works.

    Returns:
        True when all five routes were registered.
    """
    responder = json_response
    if responder is None:
        try:
            from aiohttp import web

            responder = web.json_response
        except Exception:  # noqa: BLE001 - optional in pytest
            return False
    inst = server
    if inst is None:
        try:
            server_mod = __import__("server")
            prompt_server = getattr(server_mod, "PromptServer", None)
            inst = getattr(prompt_server, "instance", None)
        except Exception:  # noqa: BLE001 - Comfy optional in pytest
            return False
        if inst is None:
            return False
    routes = getattr(inst, "routes", None)
    if routes is None:
        return False

    async def tree_handler(request: object) -> object:
        """Serve ``GET /ez_files/tree``.

        Args:
            request: aiohttp request with a ``query`` mapping.

        Returns:
            JSON response from :func:`handle_tree`.
        """
        query = getattr(request, "query", {}) or {}
        status, payload = handle_tree(dict(query))
        return responder(payload, status=status)

    async def search_handler(request: object) -> object:
        """Serve ``GET /ez_files/search``.

        Args:
            request: aiohttp request with a ``query`` mapping.

        Returns:
            JSON response from :func:`handle_search`.
        """
        query = getattr(request, "query", {}) or {}
        status, payload = handle_search(dict(query))
        return responder(payload, status=status)

    async def rename_handler(request: object) -> object:
        """Serve ``POST /ez_files/rename``.

        Args:
            request: aiohttp request with a JSON body.

        Returns:
            JSON response from :func:`handle_rename`.
        """
        body = await request_json(request)
        if not isinstance(body, dict):
            body = {}
        status, payload = handle_rename(body)
        return responder(payload, status=status)

    async def move_handler(request: object) -> object:
        """Serve ``POST /ez_files/move``.

        Args:
            request: aiohttp request with a JSON body.

        Returns:
            JSON response from :func:`handle_move`.
        """
        body = await request_json(request)
        if not isinstance(body, dict):
            body = {}
        status, payload = handle_move(body)
        return responder(payload, status=status)

    async def delete_handler(request: object) -> object:
        """Serve ``POST /ez_files/delete``.

        Args:
            request: aiohttp request with a JSON body.

        Returns:
            JSON response from :func:`handle_delete`.
        """
        body = await request_json(request)
        if not isinstance(body, dict):
            body = {}
        status, payload = handle_delete(body)
        return responder(payload, status=status)

    adder_get = getattr(routes, "get", None)
    adder_post = getattr(routes, "post", None)
    if adder_get is None or adder_post is None:
        return False
    adder_get("/ez_files/tree")(tree_handler)
    adder_get("/ez_files/search")(search_handler)
    adder_post("/ez_files/rename")(rename_handler)
    adder_post("/ez_files/move")(move_handler)
    adder_post("/ez_files/delete")(delete_handler)
    return True
