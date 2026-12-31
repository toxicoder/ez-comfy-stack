"""Hermetic tests for :mod:`ez_files.routes` (the ``/ez_files/*`` lane).

No aiohttp, no PromptServer, no socket: the five handlers are called with
plain dicts, the route table is attached to a stand-in that records every
registration, and the one seam each handler touches (:mod:`ez_files.browser`)
is patched inside the ``routes`` namespace, so a :class:`FilesError` refuse and
an unexpected crash are both exercised without a Comfy install.
"""

from __future__ import annotations

import asyncio
import sys
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import ez_common
import pytest
from ez_files import routes
from ez_files.routes import (
    handle_delete,
    handle_move,
    handle_rename,
    handle_search,
    handle_tree,
    register_routes,
)

EXPECTED_ROUTES: tuple[tuple[str, str], ...] = (
    ("get", "/ez_files/tree"),
    ("get", "/ez_files/search"),
    ("post", "/ez_files/rename"),
    ("post", "/ez_files/move"),
    ("post", "/ez_files/delete"),
)
"""The five pinned paths, by method, in registration order."""

REFUSE_KEYS = {"ok", "error", "message"}
"""Wire keys of every refusal body, on every route."""

ENTRY_KEYS = {"rel", "name", "kind", "size", "mtime", "isDir"}
"""Wire keys of one tree row. ``isDir`` is the camelCase of ``is_dir``."""

HIT_KEYS = {"rel", "name", "kind", "size", "mtime"}
"""Wire keys of one search hit. A hit is a file, so it carries no ``isDir``."""


def _touch(path: Path, data: bytes = b"x") -> Path:
    """Create ``path`` with ``data``, making parent directories first.

    Args:
        path: File to create.
        data: Bytes to write.

    Returns:
        The created path.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


@pytest.fixture
def out_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the ``output`` root at a private directory.

    Args:
        tmp_path: Per-test scratch directory.
        monkeypatch: Fixture that restores ``ez_common`` afterwards.

    Returns:
        The empty output root.
    """
    root = tmp_path / "out"
    root.mkdir()
    monkeypatch.setattr(ez_common, "output_root", lambda *, default=None: root)
    return root


class _Recorder:
    """``web.json_response`` stand-in that captures status and payload."""

    def __init__(self) -> None:
        """Seed the capture table."""
        self.calls: list[tuple[int, object]] = []

    def __call__(self, payload: object, *, status: int = 200) -> object:
        """Record one response.

        Args:
            payload: JSON-serialisable body.
            status: HTTP status code.

        Returns:
            ``(status, payload)``, the pair an endpoint hands back.
        """
        self.calls.append((status, payload))
        return status, payload


class _Adder:
    """``routes.get`` / ``routes.post`` stand-in that records registrations."""

    def __init__(self) -> None:
        """Seed empty capture tables."""
        self.registered: list[tuple[str, str]] = []
        self.endpoints: dict[str, Callable[[Any], Any]] = {}

    def _decorator(self, method: str, path: str) -> Callable[[Any], Any]:
        """Return the decorator aiohttp would apply.

        Args:
            method: HTTP method.
            path: Route path.

        Returns:
            Decorator that records the endpoint.
        """

        def wrap(fn: Callable[[Any], Any]) -> Callable[[Any], Any]:
            """Store one endpoint.

            Args:
                fn: Endpoint coroutine function.

            Returns:
                The same endpoint.
            """
            self.registered.append((method, path))
            self.endpoints[path] = fn
            return fn

        return wrap

    def get(self, path: str) -> Callable[[Any], Any]:
        """Register a GET route.

        Args:
            path: Route path.

        Returns:
            Decorator that records the endpoint.
        """
        return self._decorator("get", path)

    def post(self, path: str) -> Callable[[Any], Any]:
        """Register a POST route.

        Args:
            path: Route path.

        Returns:
            Decorator that records the endpoint.
        """
        return self._decorator("post", path)


class _Request:
    """aiohttp request stand-in (``query`` mapping plus a ``json`` body)."""

    def __init__(
        self,
        query: dict[str, str] | None = None,
        body: Any = None,
        *,
        boom: bool = False,
        sync: bool = False,
    ) -> None:
        """Seed the query and body.

        Args:
            query: Query mapping for GET routes.
            body: Parsed JSON body for POST routes.
            boom: Raise from ``json`` (an unreadable body).
            sync: Answer ``json`` synchronously instead of awaiting.
        """
        self.query = dict(query or {})
        self._body = body
        self._boom = boom
        self._sync = sync

    def json(self) -> Any:
        """Return the body the way aiohttp does.

        Returns:
            The body, or an awaitable of it.

        Raises:
            ValueError: When ``boom`` is set.
        """
        if self._boom:
            raise ValueError("unreadable body")
        if self._sync:
            return self._body

        async def awaited() -> Any:
            """Return the body one await later.

            Returns:
                The body.
            """
            return self._body

        return awaited()


def _boom(name: str) -> Callable[..., object]:
    """Build a stand-in that crashes instead of answering.

    Args:
        name: Name reported in the assertion message.

    Returns:
        A callable raising :class:`RuntimeError`.
    """

    def crash(*_args: Any, **_kwargs: Any) -> Any:
        """Raise the unexpected failure.

        Raises:
            RuntimeError: Always, with a message spread over two lines so the
                refusal has to fold it back onto one.
        """
        raise RuntimeError(f"{name}\n went boom")

    return crash


def _silent_boom(*_args: Any, **_kwargs: Any) -> Any:
    """Raise a failure that carries no text at all.

    Raises:
        RuntimeError: Always, with an empty message, so the ``internal``
            refusal has to fall back to the exception class name.
    """
    raise RuntimeError()


def _rows(payload: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """Read one list-of-objects field off a response body.

    The wire body is typed as parsed JSON, so a row arrives as ``Json``; this
    narrows it once so the assertions can read a field off a row.

    Args:
        payload: Response body.
        key: Field name holding the rows.

    Returns:
        The rows, each as a plain mapping.

    Raises:
        AssertionError: When the field is not a list of objects.
    """
    raw = payload[key]
    assert isinstance(raw, list)
    rows: list[dict[str, Any]] = []
    for row in raw:
        assert isinstance(row, dict)
        rows.append(row)
    return rows


def _internal_message(status: int, payload: dict[str, Any]) -> str:
    """Return the ``message`` of an ``internal`` refusal.

    Args:
        status: HTTP status the handler answered.
        payload: Response body.

    Returns:
        The refusal message.

    Raises:
        AssertionError: When the answer is not a 400 ``internal`` refusal.
    """
    assert status == 400
    assert payload["ok"] is False
    assert payload["error"] == "internal"
    return str(payload["message"])


# --- tree ---------------------------------------------------------------------


def test_tree_answers_with_wire_keys(out_root: Path) -> None:
    """``GET /ez_files/tree`` returns the pinned ok body."""
    _touch(out_root / "clip.mp4", b"1234")
    (out_root / "sub").mkdir()

    status, payload = handle_tree({"root": "output"})

    assert status == 200
    assert set(payload) == {"ok", "root", "rootPath", "path", "entries", "truncated"}
    assert payload["ok"] is True
    assert payload["root"] == "output"
    assert payload["rootPath"] == str(out_root)
    assert payload["path"] == ""
    assert payload["truncated"] is False
    rows = _rows(payload, "entries")
    assert [row["name"] for row in rows] == ["sub", "clip.mp4"]
    assert {key for row in rows for key in row} == ENTRY_KEYS
    assert {row["isDir"] for row in rows} == {True, False}


def test_tree_answers_one_directory(out_root: Path) -> None:
    """``path`` is echoed back and scoped to that directory."""
    _touch(out_root / "sub" / "note.txt")

    status, payload = handle_tree({"root": "output", "path": "sub"})

    assert status == 200
    assert payload["path"] == "sub"
    assert [row["name"] for row in _rows(payload, "entries")] == ["note.txt"]


def test_tree_refuses_an_unknown_root() -> None:
    """An unknown root id is a ``bad-root`` refuse, never a fallback."""
    status, payload = handle_tree({"root": "models"})

    assert status == 400
    assert set(payload) == REFUSE_KEYS
    assert payload["ok"] is False
    assert payload["error"] == "bad-root"


def test_tree_refuses_an_escaping_path(out_root: Path) -> None:
    """A ``..`` segment is refused before it touches the filesystem."""
    status, payload = handle_tree({"root": "output", "path": "../etc"})

    assert status == 400
    assert payload["error"] == "path-escapes-root"


def test_tree_answers_internal_when_the_browser_crashes(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unexpected exception is a 400 ``internal``, never a 500."""
    monkeypatch.setattr(routes, "list_tree", _boom("list_tree"))

    status, payload = handle_tree({"root": "output"})

    assert status == 400
    assert payload["error"] == "internal"
    assert payload["message"] == "list_tree went boom"


# --- search -------------------------------------------------------------------


def test_search_answers_with_wire_keys(out_root: Path) -> None:
    """``GET /ez_files/search`` returns the pinned ok body."""
    _touch(out_root / "clip-one.mp4")
    _touch(out_root / "other.png")

    status, payload = handle_search({"root": "output", "q": "clip"})

    assert status == 200
    assert set(payload) == {"ok", "root", "q", "matches", "truncated"}
    assert payload["ok"] is True
    assert payload["root"] == "output"
    assert payload["q"] == "clip"
    assert payload["truncated"] is False
    hits = _rows(payload, "matches")
    assert [hit["name"] for hit in hits] == ["clip-one.mp4"]
    assert {key for hit in hits for key in hit} == HIT_KEYS


def test_search_refuses_a_short_needle(out_root: Path) -> None:
    """A one-character needle is a ``bad-name`` refuse."""
    status, payload = handle_search({"root": "output", "q": "c"})

    assert status == 400
    assert set(payload) == REFUSE_KEYS
    assert payload["ok"] is False
    assert payload["error"] == "bad-name"


def test_search_answers_internal_when_the_browser_crashes(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unexpected exception is a 400 ``internal``, never a 500."""
    monkeypatch.setattr(routes, "search_files", _boom("search_files"))

    status, payload = handle_search({"root": "output", "q": "clip"})

    assert status == 400
    assert payload["error"] == "internal"
    assert payload["message"] == "search_files went boom"


# --- rename -------------------------------------------------------------------


def test_rename_answers_with_the_new_rel(out_root: Path) -> None:
    """``POST /ez_files/rename`` returns the new relative path."""
    _touch(out_root / "old.png")

    status, payload = handle_rename(
        {"root": "output", "rel": "old.png", "name": "new.png"}
    )

    assert status == 200
    assert set(payload) == {"ok", "root", "rel"}
    assert payload["ok"] is True
    assert payload["root"] == "output"
    assert payload["rel"] == "new.png"
    assert (out_root / "new.png").is_file()


def test_rename_refuses_a_name_with_a_separator(out_root: Path) -> None:
    """A directory part in the name is a ``bad-name`` refuse."""
    _touch(out_root / "old.png")

    status, payload = handle_rename(
        {"root": "output", "rel": "old.png", "name": "sub/new.png"}
    )

    assert status == 400
    assert set(payload) == REFUSE_KEYS
    assert payload["ok"] is False
    assert payload["error"] == "bad-name"


def test_rename_answers_internal_when_the_browser_crashes(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unexpected exception is a 400 ``internal``, never a 500."""
    monkeypatch.setattr(routes, "rename_entry", _boom("rename_entry"))

    status, payload = handle_rename({"root": "output", "rel": "a", "name": "b"})

    assert status == 400
    assert payload["error"] == "internal"
    assert payload["message"] == "rename_entry went boom"


# --- move ---------------------------------------------------------------------


def test_move_answers_with_the_new_rel(out_root: Path) -> None:
    """``POST /ez_files/move`` returns the path relative to ``toRoot``."""
    _touch(out_root / "clip.mp4")
    dest = out_root / "input"
    dest.mkdir()

    status, payload = handle_move(
        {
            "root": "output",
            "rel": "clip.mp4",
            "toRoot": "input",
            "toDir": "",
        }
    )

    assert status == 200
    assert set(payload) == {"ok", "root", "rel"}
    assert payload["ok"] is True
    assert payload["root"] == "output"
    assert payload["rel"] == "clip.mp4"
    assert (dest / "clip.mp4").is_file()


def test_move_refuses_an_unknown_destination_root(out_root: Path) -> None:
    """An unknown ``toRoot`` is a ``bad-root`` refuse."""
    _touch(out_root / "clip.mp4")

    status, payload = handle_move(
        {"root": "output", "rel": "clip.mp4", "toRoot": "models", "toDir": ""}
    )

    assert status == 400
    assert set(payload) == REFUSE_KEYS
    assert payload["ok"] is False
    assert payload["error"] == "bad-root"


def test_move_answers_internal_when_the_browser_crashes(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unexpected exception is a 400 ``internal``, never a 500."""
    monkeypatch.setattr(routes, "move_entry", _boom("move_entry"))

    status, payload = handle_move(
        {"root": "output", "rel": "a", "toRoot": "output", "toDir": ""}
    )

    assert status == 400
    assert payload["error"] == "internal"
    assert payload["message"] == "move_entry went boom"


# --- delete -------------------------------------------------------------------


def test_delete_answers_with_the_batch(out_root: Path) -> None:
    """``POST /ez_files/delete`` returns ``deleted`` and per-row ``errors``."""
    _touch(out_root / "gone.png")
    _touch(out_root / "kept.png")

    status, payload = handle_delete({"root": "output", "rels": ["gone.png", "no.png"]})

    assert status == 200
    assert set(payload) == {"ok", "root", "deleted", "errors"}
    assert payload["ok"] is True
    assert payload["root"] == "output"
    assert payload["deleted"] == ["gone.png"]
    assert not (out_root / "gone.png").exists()
    errors = _rows(payload, "errors")
    assert len(errors) == 1
    assert set(errors[0]) == {"rel", "error"}
    assert errors[0]["rel"] == "no.png"


def test_delete_accepts_a_single_rel(out_root: Path) -> None:
    """A lone ``rel`` string is accepted where ``rels`` is a list."""
    _touch(out_root / "one.png")

    status, payload = handle_delete({"root": "output", "rel": "one.png"})

    assert status == 200
    assert payload["deleted"] == ["one.png"]


def test_delete_falls_back_to_rel_when_rels_is_empty(out_root: Path) -> None:
    """An empty ``rels`` list does not shadow a non-empty ``rel``."""
    _touch(out_root / "one.png")

    status, payload = handle_delete({"root": "output", "rels": [], "rel": "one.png"})

    assert status == 200
    assert payload["deleted"] == ["one.png"]


def test_delete_refuses_an_empty_batch(out_root: Path) -> None:
    """A batch with nothing in it is an ``empty-batch`` refuse."""
    status, payload = handle_delete({"root": "output", "rels": []})

    assert status == 400
    assert set(payload) == REFUSE_KEYS
    assert payload["ok"] is False
    assert payload["error"] == "empty-batch"


def test_delete_answers_internal_when_the_browser_crashes(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unexpected exception is a 400 ``internal``, never a 500."""
    monkeypatch.setattr(routes, "delete_entry", _boom("delete_entry"))

    status, payload = handle_delete({"root": "output", "rel": "one.png"})

    assert status == 400
    assert payload["error"] == "internal"
    assert payload["message"] == "delete_entry went boom"


# --- field reading ------------------------------------------------------------


def test_a_non_string_root_refuses_as_bad_root() -> None:
    """A root that is not a string reads as empty, then refuses."""
    status, payload = handle_tree({"root": 7})

    assert status == 400
    assert payload["error"] == "bad-root"


def test_a_missing_root_refuses_as_bad_root() -> None:
    """An absent root never guesses the output root."""
    status, payload = handle_search({"q": "clip"})

    assert status == 400
    assert payload["error"] == "bad-root"


def test_an_exception_without_text_answers_the_class_name(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A message-less crash still names itself on the wire."""
    monkeypatch.setattr(routes, "list_tree", _silent_boom)

    status, payload = handle_tree({"root": "output"})

    assert _internal_message(status, payload) == "RuntimeError"


# --- request_json -------------------------------------------------------------


def test_request_json_reads_every_body_shape() -> None:
    """Missing, async, sync, and raising bodies all read as a usable value."""
    assert asyncio.run(routes.request_json(SimpleNamespace())) == {}
    assert asyncio.run(routes.request_json(_Request(body={"a": 1}))) == {"a": 1}
    assert asyncio.run(routes.request_json(_Request(body=["x"], sync=True))) == ["x"]
    assert asyncio.run(routes.request_json(_Request(boom=True))) == {}


# --- registration -------------------------------------------------------------


def test_register_routes_fails_soft_without_comfy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No aiohttp, no PromptServer, no route table: every case says False."""
    adder = _Adder()
    monkeypatch.setitem(sys.modules, "aiohttp", None)
    assert register_routes(server=SimpleNamespace(routes=adder)) is False
    assert adder.registered == []

    monkeypatch.setitem(sys.modules, "server", None)
    assert register_routes(json_response=_Recorder()) is False

    monkeypatch.setitem(
        sys.modules,
        "aiohttp",
        SimpleNamespace(web=SimpleNamespace(json_response=_Recorder())),
    )
    assert register_routes() is False
    assert register_routes(server=SimpleNamespace()) is False
    assert (
        register_routes(server=SimpleNamespace(routes=None), json_response=_Recorder())
        is False
    )
    assert (
        register_routes(
            server=SimpleNamespace(routes=SimpleNamespace()),
            json_response=_Recorder(),
        )
        is False
    )
    half = SimpleNamespace(routes=SimpleNamespace(get=adder.get))
    assert register_routes(server=half, json_response=_Recorder()) is False


def test_register_routes_stops_when_the_instance_is_absent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A ``server`` module with no live PromptServer instance says False."""
    monkeypatch.setitem(
        sys.modules,
        "aiohttp",
        SimpleNamespace(web=SimpleNamespace(json_response=_Recorder())),
    )
    monkeypatch.setitem(
        sys.modules, "server", SimpleNamespace(PromptServer=SimpleNamespace())
    )
    assert register_routes(json_response=None) is False
    monkeypatch.setitem(
        sys.modules,
        "server",
        SimpleNamespace(PromptServer=SimpleNamespace(instance=None)),
    )
    assert register_routes(json_response=_Recorder()) is False


def test_register_routes_uses_the_comfy_instance(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With a PromptServer stand-in, the pack finds its own route table."""
    adder = _Adder()
    instance = SimpleNamespace(routes=adder)
    monkeypatch.setitem(
        sys.modules,
        "server",
        SimpleNamespace(PromptServer=SimpleNamespace(instance=instance)),
    )

    assert register_routes(json_response=_Recorder()) is True
    assert adder.registered == list(EXPECTED_ROUTES)


def test_register_routes_records_exactly_the_five_paths(
    out_root: Path,
) -> None:
    """The stand-in records the five pinned paths and nothing else."""
    adder = _Adder()
    recorder = _Recorder()

    registered = register_routes(
        server=SimpleNamespace(routes=adder), json_response=recorder
    )

    assert registered is True
    assert adder.registered == list(EXPECTED_ROUTES)
    assert sorted(adder.endpoints) == sorted(path for _method, path in EXPECTED_ROUTES)


def test_registered_endpoints_answer(out_root: Path) -> None:
    """Each attached path answers through its own handler."""
    adder = _Adder()
    recorder = _Recorder()
    assert (
        register_routes(server=SimpleNamespace(routes=adder), json_response=recorder)
        is True
    )
    _touch(out_root / "clip.mp4")
    (out_root / "kept").mkdir()

    async def run() -> None:
        """Drive one GET per read route and one POST per write route."""
        listed = await adder.endpoints["/ez_files/tree"](
            _Request(query={"root": "output"})
        )
        assert listed[0] == 200
        assert listed[1]["ok"] is True
        assert listed[1]["rootPath"] == str(out_root)

        found = await adder.endpoints["/ez_files/search"](
            _Request(query={"root": "output", "q": "clip"})
        )
        assert found[1]["matches"][0]["name"] == "clip.mp4"

        renamed = await adder.endpoints["/ez_files/rename"](
            _Request(body={"root": "output", "rel": "clip.mp4", "name": "a.mp4"})
        )
        assert renamed[1]["rel"] == "a.mp4"

        moved = await adder.endpoints["/ez_files/move"](
            _Request(
                body={
                    "root": "output",
                    "rel": "a.mp4",
                    "toRoot": "output",
                    "toDir": "kept",
                }
            )
        )
        assert moved[1]["rel"] == "kept/a.mp4"

        deleted = await adder.endpoints["/ez_files/delete"](
            _Request(body={"root": "output", "rel": "kept/a.mp4"}, sync=True)
        )
        assert deleted[1]["deleted"] == ["kept/a.mp4"]

    asyncio.run(run())
    assert [status for status, _payload in recorder.calls] == [200] * 5


def test_a_body_that_is_not_a_dict_is_handled(out_root: Path) -> None:
    """A JSON array or string body reads as empty instead of raising."""
    adder = _Adder()
    assert (
        register_routes(server=SimpleNamespace(routes=adder), json_response=_Recorder())
        is True
    )
    expected = (
        ("/ez_files/rename", ["not", "a"], "bad-name"),
        ("/ez_files/move", ["not", "a"], "bad-root"),
        ("/ez_files/delete", ["not", "a"], "empty-batch"),
        ("/ez_files/delete", "nope", "empty-batch"),
    )

    async def run() -> list[tuple[int, dict[str, Any]]]:
        """POST a non-dict body to each mutating route.

        Returns:
            One ``(status, payload)`` pair per case, in ``expected`` order.
        """
        answers: list[tuple[int, dict[str, Any]]] = []
        for path, body, _code in expected:
            answers.append(await adder.endpoints[path](_Request(body=body, sync=True)))
        return answers

    for (path, _body, code), (status, payload) in zip(expected, asyncio.run(run())):
        assert status == 400, path
        assert payload["ok"] is False, path
        assert payload["error"] == code, path
