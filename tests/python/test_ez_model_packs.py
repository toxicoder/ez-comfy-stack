"""The pack index in ez_quality must never drift from config/model-packs.json.

Hermetic: stdlib only. No download, no container.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CUSTOM = ROOT / "custom_nodes"
if str(CUSTOM) not in sys.path:
    sys.path.insert(0, str(CUSTOM))

from ez_quality.check import command_for_filename  # noqa: E402
from ez_quality.pack_index import (  # noqa: E402
    LOCK_PATH,
    PACK_COMMAND,
    PACK_IDS,
    pack_command,
)

DEFERRED_CLASSES = ("deferred",)


def _locked_rows() -> list[tuple[str, str, str]]:
    """Return (basename, pack id, class) for every file in the lock.

    Reads config/model-packs.json through the same path the index module names,
    so a lock edit that the table missed shows up here first.

    Returns:
        One row per locked file.
    """
    doc = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), "the pack lock must be a JSON object"
    packs = doc["packs"]
    assert isinstance(packs, dict), "the pack lock must carry a packs object"
    rows: list[tuple[str, str, str]] = []
    for pack_id, pack in packs.items():
        assert isinstance(pack, dict), f"pack {pack_id} must be an object"
        files = pack["files"]
        assert isinstance(files, list), f"pack {pack_id} must carry a files list"
        for entry in files:
            assert isinstance(entry, dict), f"pack {pack_id} has a non-object file row"
            dest = str(entry["dest"])
            rows.append((dest.rsplit("/", 1)[-1], str(pack_id), str(pack["class"])))
    return rows


def test_index_covers_every_non_deferred_lock_file() -> None:
    want = {base: pid for base, pid, cls in _locked_rows() if cls not in DEFERRED_CLASSES}
    assert dict(PACK_IDS) == want


def test_index_omits_every_deferred_lock_file() -> None:
    deferred = {pid for _base, pid, cls in _locked_rows() if cls in DEFERRED_CLASSES}
    assert deferred, "the lock should still carry deferred packs to omit"
    assert deferred.isdisjoint(set(PACK_IDS.values()))


def test_index_basenames_are_unique_in_the_lock() -> None:
    bases = [base for base, _pid, _cls in _locked_rows()]
    assert len(bases) == len(set(bases))


def test_pack_command_prefix_matches_the_manage_verb() -> None:
    assert PACK_COMMAND == "bazelisk run //:manage -- download-pack run --pack"


def test_pack_command_appends_the_pack_id() -> None:
    assert pack_command("rife_v4.26.safetensors") == f"{PACK_COMMAND} rife"


def test_pack_command_accepts_a_destination_path() -> None:
    assert pack_command("frame_interpolation/rife_v4.26.safetensors") == f"{PACK_COMMAND} rife"


def test_pack_command_is_empty_for_an_unlocked_basename() -> None:
    assert pack_command("some-body-shop.safetensors") == ""


def test_resolver_prefers_the_lock_over_the_default_pack() -> None:
    from ez_quality.check import WAN_VAE

    assert command_for_filename(WAN_VAE) == "bazelisk run //:manage -- download-models"


def test_resolver_names_the_pack_for_a_locked_basename() -> None:
    cmd = command_for_filename("diffusion_models/seedvr2_7b_int8_convrot.safetensors")
    assert cmd == f"{PACK_COMMAND} seedvr2-7b"


def test_locked_seedvr_beats_the_restore_tier_arm() -> None:
    from ez_quality.check import CMD_RESTORE

    assert command_for_filename("seedvr2_3b_int8_convrot.safetensors") != CMD_RESTORE


def test_locked_wan_vace_beats_the_wan_tier_arm() -> None:
    from ez_quality.check import CMD_WAN_VACE

    assert command_for_filename("wan2.1_vace_1.3B_fp16.safetensors") != CMD_WAN_VACE


def test_unlocked_wan_tier_names_keeps_its_own_arm() -> None:
    from ez_quality.check import CMD_WAN_S2V

    assert command_for_filename("wan_s2v.safetensors") == CMD_WAN_S2V


def test_every_indexed_basename_resolves_through_the_resolver() -> None:
    for base, pack_id in PACK_IDS.items():
        assert command_for_filename(base) == f"{PACK_COMMAND} {pack_id}"
