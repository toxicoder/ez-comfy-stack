"""Tests for scripts/lib/model_packs.py and the config/model-packs.json lock."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))

from model_packs import (  # noqa: E402
    PACK_CLASSES,
    Pack,
    _main,
    gate,
    load_packs,
    resolve_order,
)

LOCK = REPO_ROOT / "config" / "model-packs.json"


MANIFEST = REPO_ROOT / "config" / "model-manifest.yaml"


def test_lock_exists_and_parses() -> None:
    packs = load_packs()
    assert len(packs) == 49
    assert sum(len(p["files"]) for p in packs.values()) == 96


def test_every_pack_is_off_by_default() -> None:
    """Ground rule 3: the default download pack does not change."""
    for pack_id, pack in load_packs().items():
        assert pack["default"] is False, pack_id


def test_classes_are_known() -> None:
    packs = load_packs()
    seen = {p["cls"] for p in packs.values()}
    assert seen <= set(PACK_CLASSES)
    assert seen == {"open", "capped", "deferred"}


def test_every_file_carries_a_pinned_revision_and_digest() -> None:
    """The lock is only useful if each file names the commit and the digest."""
    for pack_id, pack in load_packs().items():
        for row in pack["files"]:
            assert len(row["revision"]) == 40, (pack_id, row["path"])
            assert row["sha256"], (pack_id, row["path"])
            assert row["bytes"] > 0, (pack_id, row["path"])


def test_dest_has_no_split_files_prefix() -> None:
    """`dest` is the path with any leading `split_files/` removed."""
    for pack_id, pack in load_packs().items():
        for row in pack["files"]:
            assert not row["dest"].startswith("split_files/"), (pack_id, row["dest"])
            assert row["dest"].endswith((".safetensors", ".pt", ".gguf")), row["dest"]


def test_open_set_is_about_426_gb() -> None:
    """The brief's figure for why there is no `--all`."""
    packs = load_packs()
    open_bytes = sum(p["bytes"] for p in packs.values() if p["cls"] == "open")
    assert 420e9 < open_bytes < 432e9, open_bytes


def test_dependencies_name_real_packs() -> None:
    packs = load_packs()
    for pack_id, pack in packs.items():
        for dep in pack["depends"]:
            assert dep in packs, (pack_id, dep)
            assert dep != pack_id


def test_ltx_layout_needs_the_upscaler() -> None:
    assert resolve_order("ltx-layout", load_packs()) == ["ltx-upscaler"]


def test_seedvr_packs_need_the_vae() -> None:
    packs = load_packs()
    assert resolve_order("seedvr2-7b", packs) == ["seedvr2-vae"]
    assert resolve_order("seedvr2-3b", packs) == ["seedvr2-vae"]


def test_wan_14b_packs_need_wan_shared() -> None:
    packs = load_packs()
    for pack_id in ("wan-i2v-a14b", "wan-fun-vace", "wan-fun-control", "wan-vace-1.3b"):
        assert "wan-shared" in resolve_order(pack_id, packs), pack_id


def test_resolve_order_puts_the_root_last_and_deps_first(tmp_path: Path) -> None:
    """C depends on B depends on A: fetch A, then B, never the pack asked for."""
    row = {
        "repo": "a/b",
        "revision": "0" * 40,
        "path": "x",
        "dest": "x",
        "bytes": 1,
        "sha256": "a" * 64,
    }
    lock = tmp_path / "chain.json"
    lock.write_text(
        json.dumps({"packs": {
            "c": {"class": "open", "depends": ["b"], "files": [row]},
            "b": {"class": "open", "depends": ["a"], "files": [row]},
            "a": {"class": "open", "files": [row]},
        }}),
        encoding="utf-8",
    )
    packs = load_packs(lock)
    assert resolve_order("c", packs) == ["a", "b"]
    assert resolve_order("b", packs) == ["a"]
    assert resolve_order("a", packs) == []


def test_resolve_order_rejects_an_unknown_pack() -> None:
    with pytest.raises(ValueError, match="unknown pack"):
        resolve_order("nope", load_packs())


def test_gate_refuses_deferred_and_unaccepted_capped() -> None:
    packs = load_packs()
    assert gate("ming-image", packs, frozenset()) == ""
    capped = "ltx-layout"
    assert "deferred" not in gate(capped, packs, frozenset())
    assert "--accept-license" in gate(capped, packs, frozenset())
    for deferred in ("minimax-music3", "stable-audio-3"):
        assert "deferred" in gate(deferred, packs, frozenset({deferred}))


def test_gate_accepts_a_capped_dependency_too() -> None:
    """ltx-upscaler ships its own capped license, so ltx-layout alone is not enough."""
    packs = load_packs()
    capped = "ltx-layout"
    reason = gate(capped, packs, frozenset({capped}))
    assert "ltx-upscaler" in reason
    assert gate(capped, packs, frozenset({capped, "ltx-upscaler"})) == ""


def test_gate_rejects_an_unknown_pack() -> None:
    assert "unknown pack" in gate("nope", load_packs(), frozenset())


def test_lock_records_the_gated_ltx_repos() -> None:
    packs = load_packs()
    gated = {
        row["repo"] for p in packs.values() for row in p["files"] if row["gated"]
    }
    assert gated == {
        "Lightricks/LTX-2.5",
        "Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render",
        "Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler",
        "Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen",
        "Lightricks/LTX-2.5-22b-IC-LoRA-Clean-Plate",
    }


def test_describe_pack_names_the_apache_vision_model() -> None:
    pack = load_packs()["describe-qwen3vl"]
    assert pack["cls"] == "open"
    assert pack["license"] == "Apache-2.0"
    assert [row["dest"] for row in pack["files"]] == [
        "llm/Qwen3VL-4B-Instruct-Q4_K_M.gguf",
        "llm/mmproj-Qwen3VL-4B-Instruct-Q8_0.gguf",
    ]


def test_per_file_license_overrides_are_applied() -> None:
    """A license in parentheses overrides the pack license for that file."""
    packs = load_packs()
    void = {row["path"]: row["license"] for row in packs["void"]["files"]}
    assert any("BSD-3-Clause" in lic for lic in void.values())
    assert packs["void"]["license"] == "Apache-2.0"


def test_missing_lock_raises(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="not found"):
        load_packs(tmp_path / "absent.json")


def test_malformed_lock_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError, match="not valid JSON"):
        load_packs(bad)


def test_unknown_class_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text(
        json.dumps({"packs": {"p": {"class": "weird", "files": [{"repo": "a/b"}]}}}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="class"):
        load_packs(bad)


def test_unknown_dependency_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    row = {
        "repo": "a/b",
        "revision": "0" * 40,
        "path": "x",
        "dest": "x",
        "bytes": 1,
        "sha256": "a" * 64,
    }
    bad.write_text(
        json.dumps({"packs": {"p": {"class": "open", "depends": ["ghost"], "files": [row]}}}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown ids"):
        load_packs(bad)


def test_dependency_cycle_raises(tmp_path: Path) -> None:
    row = {
        "repo": "a/b",
        "revision": "0" * 40,
        "path": "x",
        "dest": "x",
        "bytes": 1,
        "sha256": "a" * 64,
    }
    bad = tmp_path / "bad.json"
    bad.write_text(
        json.dumps({"packs": {
            "a": {"class": "open", "depends": ["b"], "files": [row]},
            "b": {"class": "open", "depends": ["a"], "files": [row]},
        }}),
        encoding="utf-8",
    )
    packs = load_packs(bad)
    with pytest.raises(ValueError, match="cycle"):
        resolve_order("a", packs)


def test_traversal_in_dest_or_path_raises(tmp_path: Path) -> None:
    """A locked dest reaches `ln -s`, so `..` must be refused at load time."""
    for field in ("dest", "path"):
        bad = tmp_path / f"evil-{field}.json"
        row = {
            "repo": "a/b",
            "revision": "0" * 40,
            "path": "x",
            "dest": "x",
            "bytes": 1,
            "sha256": "a" * 64,
        }
        row[field] = "../../../pwn"
        bad.write_text(
            json.dumps({"packs": {"p": {"class": "open", "files": [row]}}}),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="outside the models tree"):
            load_packs(bad)


def test_absolute_dest_or_path_raises(tmp_path: Path) -> None:
    for field in ("dest", "path"):
        bad = tmp_path / f"abs-{field}.json"
        row = {
            "repo": "a/b",
            "revision": "0" * 40,
            "path": "x",
            "dest": "x",
            "bytes": 1,
            "sha256": "a" * 64,
        }
        row[field] = "/etc/pwn"
        bad.write_text(
            json.dumps({"packs": {"p": {"class": "open", "files": [row]}}}),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="outside the models tree"):
            load_packs(bad)


def test_missing_or_malformed_sha256_raises(tmp_path: Path) -> None:
    """An absent digest would let pack_verify_sha256 skip the blob silently."""
    for digest in (None, "", "abc123", "A" * 64, "g" * 64):
        bad = tmp_path / f"digest-{digest!r}.json"
        row = {
            "repo": "a/b",
            "revision": "0" * 40,
            "path": "x",
            "dest": "x",
            "bytes": 1,
        }
        if digest is not None:
            row["sha256"] = digest
        bad.write_text(
            json.dumps({"packs": {"p": {"class": "open", "files": [row]}}}),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="expected 64 lowercase hex characters"):
            load_packs(bad)


def test_every_locked_path_names_a_weight_extension() -> None:
    """CI has no network, so the shape of the path is the hermetic check.

    A path with no weight extension makes `hf download --include` match nothing
    and the run fetch zero files, which is how 92 of the 96 locked paths first
    shipped. The upstream existence check lives in the Spark smoke run.
    """
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    for pack_id, pack in lock["packs"].items():
        for row in pack["files"]:
            assert Path(row["path"]).suffix, (pack_id, row["path"])
            assert row["dest"].endswith(Path(row["path"]).suffix), (pack_id, row["dest"])


def test_dest_is_the_path_with_split_files_removed() -> None:
    """The brief's rule: dest equals path minus any leading split_files/."""
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    for pack_id, pack in lock["packs"].items():
        for row in pack["files"]:
            stripped = row["path"].removeprefix("split_files/")
            if row["path"].startswith("split_files/"):
                assert row["dest"] == stripped, (pack_id, row["path"], row["dest"])
            else:
                assert Path(row["dest"]).name == Path(row["path"]).name, (
                    pack_id,
                    row["path"],
                    row["dest"],
                )


def test_non_object_document_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="must be an object"):
        load_packs(bad)


def test_missing_packs_object_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"schema": 1}), encoding="utf-8")
    with pytest.raises(ValueError, match="no packs object"):
        load_packs(bad)


def test_pack_row_must_be_an_object(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"packs": {"p": []}}), encoding="utf-8")
    with pytest.raises(ValueError, match="'p' is not an object"):
        load_packs(bad)


def test_pack_without_files_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"packs": {"p": {"class": "open", "files": []}}}), encoding="utf-8")
    with pytest.raises(ValueError, match="has no files"):
        load_packs(bad)


def test_file_row_must_be_an_object(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text(
        json.dumps({"packs": {"p": {"class": "open", "files": ["a/b"]}}}), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="file row"):
        load_packs(bad)


def test_shared_dependency_is_fetched_once(tmp_path: Path) -> None:
    """Two dependents of one pack name it a single time in the order."""
    row = {
        "repo": "a/b",
        "revision": "0" * 40,
        "path": "x",
        "dest": "x",
        "bytes": 1,
        "sha256": "a" * 64,
    }
    lock = tmp_path / "diamond.json"
    lock.write_text(
        json.dumps({"packs": {
            "left": {"class": "open", "depends": ["base"], "files": [row]},
            "right": {"class": "open", "depends": ["base"], "files": [row]},
            "base": {"class": "open", "files": [row]},
            "top": {"class": "open", "depends": ["left", "right"], "files": [row]},
        }}),
        encoding="utf-8",
    )
    order = resolve_order("top", load_packs(lock))
    assert order.count("base") == 1
    assert order[-1] == "left" or order[-1] == "right"


def test_cli_lists_packs(capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(["list"]) == 0
    rows = capsys.readouterr().out.splitlines()
    assert len(rows) == 49
    assert rows[0].startswith("ace-xl\topen\t")


def test_cli_lists_packs_as_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(["list", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert isinstance(rows, list)
    assert rows[0]["id"] == "ace-xl"


def test_cli_shows_and_orders_a_pack(capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(["show", "--pack", "rife"]) == 0
    assert json.loads(capsys.readouterr().out)["license"] == "MIT"
    assert _main(["order", "--pack", "ltx-layout", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == ["ltx-upscaler"]


def test_cli_gates_a_pack(capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(["gate", "--pack", "ming-image"]) == 0
    assert json.loads(capsys.readouterr().out) == {"pack": "ming-image", "reason": ""}


def test_cli_requires_a_pack_id(capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(["show"]) == 2
    assert "--pack is required" in capsys.readouterr().err


def test_cli_reports_an_unknown_pack(capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(["order", "--pack", "nope"]) == 2
    assert "unknown pack" in capsys.readouterr().err


def test_cli_emits_fetch_rows(capsys: pytest.CaptureFixture[str]) -> None:
    """Rows name every file, dependencies first, tab-separated for the shell."""
    assert _main(["rows", "--pack", "seedvr2-7b"]) == 0
    rows = capsys.readouterr().out.splitlines()
    assert len(rows) == 2
    fields = [row.split("\t") for row in rows]
    assert [f[0] for f in fields] == ["seedvr2-vae", "seedvr2-7b"]
    assert fields[0][4] == "vae/seedvr2_ema_vae_fp16.safetensors"
    assert len(fields[0]) == 9


def test_cli_rows_respect_the_license_gate(capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(["rows", "--pack", "ltx-layout"]) == 2
    assert "--accept-license" in capsys.readouterr().err
    assert _main(["rows", "--pack", "ltx-layout", "--accept-license", "ltx-layout"]) == 2
    assert "ltx-upscaler" in capsys.readouterr().err
    assert (
        _main(
            [
                "rows",
                "--pack",
                "ltx-layout",
                "--accept-license",
                "ltx-layout",
                "--accept-license",
                "ltx-upscaler",
            ]
        )
        == 0
    )
    owners = [row.split("\t")[0] for row in capsys.readouterr().out.splitlines()]
    assert owners == ["ltx-upscaler", "ltx-layout"]


def test_cli_lists_external_prerequisites(capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(["requires", "--pack", "wan-i2v-a14b"]) == 0
    assert "download-wan" in capsys.readouterr().out
    assert _main(["requires", "--pack", "rife", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_cli_reports_a_bad_lock(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import model_packs as mp

    broken = tmp_path / "bad.json"
    broken.write_text("{oops", encoding="utf-8")
    monkeypatch.setattr(mp, "DEFAULT_PATH", broken)
    assert _main(["list"]) == 2
    assert "not valid JSON" in capsys.readouterr().err


def test_every_pack_is_mirrored_into_the_manifest() -> None:
    """reap-models and disk-wizard read the manifest, so every pack needs a row."""
    sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))
    import model_manifest as mm

    packs = load_packs()
    man = mm.load_manifest(MANIFEST)
    missing = sorted(set(packs) - set(man["packs"]))
    assert not missing, f"packs absent from {MANIFEST.name}: {missing}"


def test_manifest_rows_name_every_locked_basename() -> None:
    """A pack row must list each file the lock fetches, or reap cannot see it."""
    sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))
    import model_manifest as mm

    packs = load_packs()
    man = mm.load_manifest(MANIFEST)
    for pack_id, pack in sorted(packs.items()):
        row = man["packs"][pack_id]
        want = sorted({f["dest"].split("/")[-1] for f in pack["files"]})
        assert sorted(row["files"]) == want, pack_id
        assert row["cmd"] == f"download-pack --pack {pack_id}", pack_id


def test_no_pack_row_joins_the_default_keep_set() -> None:
    """Ground rule 3: the default download-models pack does not change."""
    sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))
    import model_manifest as mm

    packs = load_packs()
    man = mm.load_manifest(MANIFEST)
    for pack_id in sorted(packs):
        assert packs[pack_id]["default"] is False, pack_id
        assert man["packs"][pack_id]["default"] is False, pack_id
    locked = {f["dest"].split("/")[-1] for p in packs.values() for f in p["files"]}
    assert not (locked & mm.default_keep_set(man))


def test_locked_basenames_are_unique_across_packs() -> None:
    """The manifest keep-set is basename-keyed, so a clash would blur two packs."""
    packs = load_packs()
    seen: dict[str, str] = {}
    for pack_id, pack in sorted(packs.items()):
        for row in pack["files"]:
            name = row["dest"].split("/")[-1]
            assert name not in seen, f"{name} is in both {seen[name]} and {pack_id}"
            seen[name] = pack_id


def test_deferred_packs_are_mirrored_but_never_default() -> None:
    """A deferred pack still gets a row so a stale copy on disk can be reaped."""
    packs = load_packs()
    deferred = sorted(pid for pid, p in packs.items() if p["cls"] == "deferred")
    assert deferred == ["minimax-music3", "stable-audio-3"]
    sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))
    import model_manifest as mm

    man = mm.load_manifest(MANIFEST)
    for pack_id in deferred:
        assert man["packs"][pack_id]["default"] is False


def test_pack_shape_is_typed() -> None:
    """The TypedDict keys the rest of the phase builds on."""
    pack: Pack = load_packs()["rife"]
    assert set(pack) == {
        "cls",
        "license",
        "default",
        "depends",
        "requires",
        "bytes",
        "files",
    }
