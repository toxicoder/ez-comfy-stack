"""Hermetic tests for the ez_files browser filesystem layer.

Every refuse is asserted on its machine ``code``, never on the message text:
the client switches on the code. No Comfy and no aiohttp is imported here.
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType

import pytest

import ez_common
from ez_files import browser
from ez_files.browser import (
    MAX_SEARCH_MATCHES,
    MAX_TREE_ENTRIES,
    FilesError,
    delete_entry,
    list_tree,
    move_entry,
    rename_entry,
    root_for,
    search_files,
)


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


def _fake_folder_paths(
    monkeypatch: pytest.MonkeyPatch, *, out: str = "", inp: str = ""
) -> None:
    """Install a stand-in ``folder_paths`` module.

    Args:
        monkeypatch: Fixture that restores ``sys.modules`` afterwards.
        out: Value ``get_output_directory`` returns.
        inp: Value ``get_input_directory`` returns.
    """
    module = ModuleType("folder_paths")
    setattr(module, "get_output_directory", lambda: out)
    setattr(module, "get_input_directory", lambda: inp)
    monkeypatch.setitem(sys.modules, "folder_paths", module)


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


def test_caps_are_the_pinned_pair() -> None:
    assert MAX_TREE_ENTRIES == 500
    assert MAX_SEARCH_MATCHES == 200


def test_root_for_known_ids(out_root: Path) -> None:
    assert root_for("output") == out_root
    assert root_for("input") == out_root / "input"


def test_root_for_unknown_id_is_a_refuse() -> None:
    with pytest.raises(FilesError) as exc:
        root_for("models")
    assert exc.value.code == "bad-root"


def test_root_output_env_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "ez_common", None)
    monkeypatch.delenv("COMFY_OUTPUT", raising=False)
    monkeypatch.setenv("COMFY_OUTPUT_DIR", str(tmp_path / "env-out"))
    assert root_for("output") == tmp_path / "env-out"


def test_root_output_folder_paths_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "ez_common", None)
    monkeypatch.delenv("COMFY_OUTPUT_DIR", raising=False)
    monkeypatch.delenv("COMFY_OUTPUT", raising=False)
    _fake_folder_paths(monkeypatch, out=str(tmp_path / "comfy-out"))
    assert root_for("output") == tmp_path / "comfy-out"


def test_root_output_default_when_comfy_is_absent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(sys.modules, "ez_common", None)
    monkeypatch.delenv("COMFY_OUTPUT_DIR", raising=False)
    monkeypatch.delenv("COMFY_OUTPUT", raising=False)
    monkeypatch.setitem(sys.modules, "folder_paths", None)
    assert root_for("output") == Path("/outputs")


def test_root_input_from_folder_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _fake_folder_paths(monkeypatch, inp=str(tmp_path / "comfy-in"))
    assert root_for("input") == tmp_path / "comfy-in"


def test_root_input_falls_back_to_output_child(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _fake_folder_paths(monkeypatch, inp="")
    assert root_for("input") == out_root / "input"


def test_list_tree_sorts_dirs_first(out_root: Path) -> None:
    _touch(out_root / "beta.png", b"1234")
    _touch(out_root / "Alpha.txt", b"1")
    (out_root / "Zed").mkdir()
    (out_root / "alpha-dir").mkdir()
    rows = list_tree("output")
    assert [row["name"] for row in rows] == [
        "alpha-dir",
        "Zed",
        "Alpha.txt",
        "beta.png",
    ]
    assert rows[0] == {
        "rel": "alpha-dir",
        "name": "alpha-dir",
        "kind": "other",
        "size": 0,
        "mtime": 0.0,
        "is_dir": True,
    }
    assert rows[-1] == {
        "rel": "beta.png",
        "name": "beta.png",
        "kind": "image",
        "size": 4,
        "mtime": (out_root / "beta.png").stat().st_mtime,
        "is_dir": False,
    }


def test_list_tree_lists_one_level(out_root: Path) -> None:
    _touch(out_root / "sub" / "deep.png")
    assert [row["name"] for row in list_tree("output")] == ["sub"]
    assert [row["rel"] for row in list_tree("output", "sub")] == ["sub/deep.png"]


def test_list_tree_classifies_kinds(out_root: Path) -> None:
    for name in (
        "still.PNG",
        "clip.mp4",
        "song.flac",
        "notes.txt",
        "wan.safetensors",
        "blob.dat",
    ):
        _touch(out_root / name)
    rows = {row["name"]: row["kind"] for row in list_tree("output")}
    assert rows == {
        "still.PNG": "image",
        "clip.mp4": "video",
        "song.flac": "audio",
        "notes.txt": "text",
        "wan.safetensors": "model",
        "blob.dat": "other",
    }


def test_list_tree_reports_lstat_bytes_for_a_symlink(out_root: Path) -> None:
    target = _touch(out_root / "target.png", b"0123456789")
    link = out_root / "link.png"
    link.symlink_to(target)
    rows = {row["name"]: row for row in list_tree("output")}
    assert rows["link.png"]["rel"] == "link.png"
    assert rows["link.png"]["is_dir"] is False
    assert rows["link.png"]["size"] == link.lstat().st_size
    assert rows["link.png"]["size"] != target.stat().st_size
    assert rows["link.png"]["mtime"] == link.lstat().st_mtime


def test_list_tree_refuses_missing_and_file(out_root: Path) -> None:
    _touch(out_root / "plain.png")
    with pytest.raises(FilesError) as exc:
        list_tree("output", "nope")
    assert exc.value.code == "missing"
    with pytest.raises(FilesError) as exc:
        list_tree("output", "plain.png")
    assert exc.value.code == "not-a-directory"


@pytest.mark.parametrize("rel", [".", "..", "a/../b", "/../etc", "sub/.."])
def test_list_tree_refuses_traversal(out_root: Path, rel: str) -> None:
    with pytest.raises(FilesError) as exc:
        list_tree("output", rel)
    assert exc.value.code == "path-escapes-root"


def test_list_tree_refuses_a_link_outside_the_root(
    out_root: Path, tmp_path: Path
) -> None:
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (out_root / "escape").symlink_to(elsewhere, target_is_directory=True)
    with pytest.raises(FilesError) as exc:
        list_tree("output", "escape")
    assert exc.value.code == "path-escapes-root"


def test_list_tree_stops_at_the_cap(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for index in range(3):
        _touch(out_root / f"row{index}.png")
    monkeypatch.setattr(browser, "MAX_TREE_ENTRIES", 2)
    assert len(list_tree("output")) == 2


def test_search_files_matches_case_folded_names(out_root: Path) -> None:
    _touch(out_root / "sub" / "MyClip.MP4", b"video")
    _touch(out_root / "other.png")
    hits = search_files("output", "CLIP")
    assert [hit["rel"] for hit in hits] == ["sub/MyClip.MP4"]
    assert hits[0] == {
        "rel": "sub/MyClip.MP4",
        "name": "MyClip.MP4",
        "kind": "video",
        "size": 5,
        "mtime": (out_root / "sub" / "MyClip.MP4").stat().st_mtime,
    }
    assert search_files("output", "nosuchname") == []


@pytest.mark.parametrize("needle", ["", "a", "   ", " x "])
def test_search_files_refuses_a_short_needle(out_root: Path, needle: str) -> None:
    with pytest.raises(FilesError) as exc:
        search_files("output", needle)
    assert exc.value.code == "bad-name"


def test_search_files_stops_at_the_cap(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for index in range(3):
        _touch(out_root / f"hit{index}.png")
    monkeypatch.setattr(browser, "MAX_SEARCH_MATCHES", 2)
    assert len(search_files("output", "hit")) == 2


def test_rename_entry_renames_in_place(out_root: Path) -> None:
    _touch(out_root / "sub" / "old.png", b"data")
    assert rename_entry("output", "sub/old.png", "new.png") == "sub/new.png"
    assert (out_root / "sub" / "new.png").read_bytes() == b"data"
    assert not (out_root / "sub" / "old.png").exists()


@pytest.mark.parametrize("name", ["", "a/b.png", "a\\b.png", "a\0b.png", ".", ".."])
def test_rename_entry_refuses_a_bad_name(out_root: Path, name: str) -> None:
    _touch(out_root / "old.png")
    with pytest.raises(FilesError) as exc:
        rename_entry("output", "old.png", name)
    assert exc.value.code == "bad-name"
    assert (out_root / "old.png").exists()


def test_rename_entry_refuses_missing_source(out_root: Path) -> None:
    with pytest.raises(FilesError) as exc:
        rename_entry("output", "ghost.png", "new.png")
    assert exc.value.code == "missing"


def test_rename_entry_refuses_a_directory(out_root: Path) -> None:
    (out_root / "sub").mkdir()
    with pytest.raises(FilesError) as exc:
        rename_entry("output", "sub", "new.png")
    assert exc.value.code == "not-a-file"


def test_rename_entry_never_overwrites(out_root: Path) -> None:
    _touch(out_root / "old.png", b"old")
    _touch(out_root / "taken.png", b"taken")
    with pytest.raises(FilesError) as exc:
        rename_entry("output", "old.png", "taken.png")
    assert exc.value.code == "destination-exists"
    assert (out_root / "old.png").read_bytes() == b"old"


def test_rename_entry_refuses_a_dangling_destination(out_root: Path) -> None:
    _touch(out_root / "old.png")
    (out_root / "taken.png").symlink_to(out_root / "gone.png")
    with pytest.raises(FilesError) as exc:
        rename_entry("output", "old.png", "taken.png")
    assert exc.value.code == "destination-exists"


def test_rename_entry_refuses_a_symlink(out_root: Path) -> None:
    _touch(out_root / "target.png", b"target")
    (out_root / "link.png").symlink_to(out_root / "target.png")
    with pytest.raises(FilesError) as exc:
        rename_entry("output", "link.png", "renamed.png")
    assert exc.value.code == "symlink-refused"
    assert (out_root / "target.png").exists()


def test_move_entry_into_another_root(out_root: Path) -> None:
    (out_root / "input").mkdir()
    _touch(out_root / "clip.mp4", b"video")
    assert move_entry("output", "clip.mp4", "input", "") == "clip.mp4"
    assert (out_root / "input" / "clip.mp4").read_bytes() == b"video"
    assert not (out_root / "clip.mp4").exists()


def test_move_entry_into_a_subdirectory(out_root: Path) -> None:
    (out_root / "input" / "kept").mkdir(parents=True)
    _touch(out_root / "clip.mp4", b"video")
    assert move_entry("output", "clip.mp4", "input", "kept") == "kept/clip.mp4"
    assert (out_root / "input" / "kept" / "clip.mp4").read_bytes() == b"video"


def test_move_entry_refuses_a_missing_directory(out_root: Path) -> None:
    (out_root / "input").mkdir()
    _touch(out_root / "clip.mp4")
    with pytest.raises(FilesError) as exc:
        move_entry("output", "clip.mp4", "input", "nowhere")
    assert exc.value.code == "missing"


def test_move_entry_refuses_a_file_as_destination(out_root: Path) -> None:
    _touch(out_root / "input" / "blocker.png")
    _touch(out_root / "clip.mp4")
    with pytest.raises(FilesError) as exc:
        move_entry("output", "clip.mp4", "input", "blocker.png")
    assert exc.value.code == "not-a-directory"


def test_move_entry_never_overwrites(out_root: Path) -> None:
    (out_root / "input").mkdir()
    _touch(out_root / "clip.mp4", b"new")
    _touch(out_root / "input" / "clip.mp4", b"old")
    with pytest.raises(FilesError) as exc:
        move_entry("output", "clip.mp4", "input", "")
    assert exc.value.code == "destination-exists"
    assert (out_root / "clip.mp4").read_bytes() == b"new"


def test_move_entry_refuses_a_dangling_destination(out_root: Path) -> None:
    (out_root / "input").mkdir()
    _touch(out_root / "clip.mp4")
    (out_root / "input" / "clip.mp4").symlink_to(out_root / "input" / "gone.png")
    with pytest.raises(FilesError) as exc:
        move_entry("output", "clip.mp4", "input", "")
    assert exc.value.code == "destination-exists"


def test_move_entry_refuses_a_symlink(out_root: Path) -> None:
    (out_root / "input").mkdir()
    _touch(out_root / "target.png", b"target")
    (out_root / "link.png").symlink_to(out_root / "target.png")
    with pytest.raises(FilesError) as exc:
        move_entry("output", "link.png", "input", "")
    assert exc.value.code == "symlink-refused"
    assert (out_root / "target.png").exists()


def test_delete_entry_unlinks_and_deduplicates(out_root: Path) -> None:
    _touch(out_root / "a.png")
    _touch(out_root / "b.png")
    deleted, errors = delete_entry("output", ["a.png", "b.png", "a.png", "  "])
    assert deleted == ["a.png", "b.png"]
    assert errors == []
    assert not (out_root / "a.png").exists()
    assert not (out_root / "b.png").exists()


def test_delete_entry_reports_each_refuse_and_keeps_the_batch(
    out_root: Path,
) -> None:
    _touch(out_root / "keep.png")
    _touch(out_root / "target.png", b"target")
    (out_root / "sub").mkdir()
    (out_root / "link.png").symlink_to(out_root / "target.png")
    deleted, errors = delete_entry(
        "output", ["keep.png", "link.png", "sub", "ghost.png"]
    )
    assert deleted == ["keep.png"]
    assert [row["rel"] for row in errors] == ["link.png", "sub", "ghost.png"]
    assert all(row["error"] for row in errors)
    assert (out_root / "target.png").exists()
    assert (out_root / "sub").is_dir()


def test_delete_entry_reports_an_oserror_row_and_keeps_the_batch(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One unreadable member costs that row only; the rest of the batch lands.

    ``Path.unlink`` raising is the read-only-directory and vanished-file case:
    the exception is not a ``FilesError``, so the loop has to catch it per row
    or the batch dies and the already-unlinked rows vanish from ``deleted``.
    """
    _touch(out_root / "a" / "gone.txt")
    _touch(out_root / "b" / "kept.txt")
    _touch(out_root / "c" / "also.txt")
    orig_unlink = Path.unlink

    def blocked(self: Path, missing_ok: bool = False) -> None:
        if self.name == "kept.txt":
            raise PermissionError(13, "Permission denied", self)
        orig_unlink(self, missing_ok=missing_ok)

    monkeypatch.setattr(Path, "unlink", blocked)
    deleted, errors = delete_entry("output", ["a/gone.txt", "b/kept.txt", "c/also.txt"])
    assert deleted == ["a/gone.txt", "c/also.txt"]
    assert [row["rel"] for row in errors] == ["b/kept.txt"]
    assert "Permission denied" in errors[0]["error"]
    assert not (out_root / "a" / "gone.txt").exists()
    assert (out_root / "b" / "kept.txt").exists()
    assert not (out_root / "c" / "also.txt").exists()


@pytest.mark.parametrize("rels", [[], ["", "   "]])
def test_delete_entry_refuses_an_empty_batch(out_root: Path, rels: list[str]) -> None:
    with pytest.raises(FilesError) as exc:
        delete_entry("output", rels)
    assert exc.value.code == "empty-batch"


def test_delete_entry_refuses_an_oversized_batch(
    out_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(browser, "MAX_TREE_ENTRIES", 2)
    with pytest.raises(FilesError) as exc:
        delete_entry("output", ["a.png", "b.png", "c.png"])
    assert exc.value.code == "cap-exceeded"


def test_delete_entry_refuses_a_bad_root() -> None:
    with pytest.raises(FilesError) as exc:
        delete_entry("models", ["a.png"])
    assert exc.value.code == "bad-root"
