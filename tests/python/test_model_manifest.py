"""Parse config/model-manifest.yaml (stdlib only)."""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))

import model_manifest as mm  # noqa: E402

MANIFEST = ROOT / "config" / "model-manifest.yaml"
LICENSE = ROOT / "LICENSE-MODELS.md"
WAN_SCRIPT = ROOT / "scripts" / "utilities" / "download-wan.sh"

DEFAULT_FILES = (
    "flux-2-klein-4b-fp8.safetensors",
    "qwen_3_4b.safetensors",
    "flux2-vae.safetensors",
    "wan2.2_ti2v_5B_fp16.safetensors",
    "wan2.2_vae.safetensors",
    "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
    "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors",
    "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors",
    "ltx-2.5-video-vae-bf16.safetensors",
    "ltx-2.5-audio-vae-bf16.safetensors",
    "Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
)


FLUX3_REPO_DIR = "black-forest-labs__flux-3-image-klein-comfy"

# pack name -> (min_gb, tier suffix, basenames, cmd)
FLUX3_PACKS: dict[str, tuple[int, str, list[str], str]] = {
    "flux3-klein-distilled-int8": (
        6,
        "flux3",
        ["flux3-image-klein-int8-convrot.safetensors"],
        "download-image --tier flux3",
    ),
    "flux3-klein-base-int8": (
        6,
        "flux3-base",
        ["flux3-image-klein-base-int8-convrot.safetensors"],
        "download-image --tier flux3-base",
    ),
    "flux3-klein-base-nvfp4": (
        6,
        "flux3-nvfp4",
        ["flux3-image-klein-base-nvfp4.safetensors"],
        "download-image --tier flux3-nvfp4",
    ),
    "flux3-klein-base-bf16": (
        12,
        "flux3-bf16",
        ["flux3-image-klein-base-bf16.safetensors"],
        "download-image --tier flux3-bf16",
    ),
    "flux3-qwen3vl-te": (
        5,
        "flux3-te",
        ["qwen3vl_4b_int8_convrot.safetensors"],
        "download-image --tier flux3-te",
    ),
    "flux3-prompt-upsampler": (
        10,
        "flux3-pup",
        ["qwen3.5_9b_flux3_prompt_upsampler_int8_convrot.safetensors"],
        "download-image --tier flux3-pup",
    ),
}

QWEN_ORG_REPO_DIR = "Comfy-Org__Qwen-Image-2.1"
QWEN_NVFP4_REPO_DIR = "BennyDaBall__Qwen-Image-2.1-NVFP4"
QWEN_TURBO_NVFP4_REPO_DIR = "BennyDaBall__Qwen-Image-2.1-Turbo-NVFP4"

# pack name -> (min_gb, tier dir, basenames, shares, cmd)
QWEN_PACKS: dict[str, tuple[int, str, list[str], list[str], str]] = {
    "qwen-image": (
        8,
        f"{QWEN_ORG_REPO_DIR}_qwen-image",
        ["qwen_image_2.1_int8_convrot.safetensors"],
        ["qwen-image-te", "qwen-image-vae"],
        "download-image --tier qwen-image",
    ),
    "qwen-image-turbo": (
        8,
        f"{QWEN_ORG_REPO_DIR}_qwen-image-turbo",
        ["qwen_image_2.1_turbo_int8_convrot.safetensors"],
        ["qwen-image-te", "qwen-image-vae"],
        "download-image --tier qwen-image-turbo",
    ),
    "qwen-image-nvfp4": (
        12,
        f"{QWEN_NVFP4_REPO_DIR}_qwen-image-nvfp4",
        [
            "qwen_image_2.1_nvfp4.safetensors",
            "qwen3vl_8b_nvfp4.safetensors",
        ],
        ["qwen-image-vae"],
        "download-image --tier qwen-image-nvfp4",
    ),
    "qwen-image-turbo-nvfp4": (
        15,
        f"{QWEN_TURBO_NVFP4_REPO_DIR}_qwen-image-turbo-nvfp4",
        [
            "qwen_image_2.1_turbo_nvfp4.safetensors",
            "qwen3vl_8b_turbo_nvfp4.safetensors",
        ],
        ["qwen-image-vae"],
        "download-image --tier qwen-image-turbo-nvfp4",
    ),
    "qwen-image-te": (
        10,
        f"{QWEN_ORG_REPO_DIR}_qwen-image-te",
        ["qwen3vl_8b_int8_convrot.safetensors"],
        [],
        "download-image --tier qwen-image-te",
    ),
    "qwen-image-vae": (
        1,
        f"{QWEN_ORG_REPO_DIR}_qwen-image-vae",
        ["qwen_image_2.1_vae_bf16.safetensors"],
        [],
        "download-image --tier qwen-image-vae",
    ),
}


WAN_REPO_DIR = "Comfy-Org__Wan_2.2_ComfyUI_Repackaged"

# pack name -> (min_gb, tier dir, basenames, cmd)
WAN_PACKS: dict[str, tuple[int, str, list[str], str]] = {
    "wan-i2v-a14b": (
        20,
        f"{WAN_REPO_DIR}_a14b",
        [
            "wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors",
            "wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors",
            "wan_2.1_vae.safetensors",
            "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
            "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors",
            "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors",
        ],
        "download-wan --tier a14b",
    ),
    "wan-vace": (
        4,
        "Comfy-Org__Wan-2.1_vace",
        ["wan2.1_vace_1.3B_fp16.safetensors", "wan_2.1_vae.safetensors"],
        "download-wan --tier vace",
    ),
    "wan-s2v": (
        15,
        "Comfy-Org__Wan-2.2_s2v",
        [
            "wan2.2_s2v_14B_fp8_scaled.safetensors",
            "wav2vec2_large_english_fp16.safetensors",
        ],
        "download-wan --tier s2v",
    ),
    "wan-fun-inp": (
        26,
        "Comfy-Org__Wan-2.2_fun-inp",
        [
            "wan2.2_fun_inpaint_high_noise_14B_fp8_scaled.safetensors",
            "wan2.2_fun_inpaint_low_noise_14B_fp8_scaled.safetensors",
        ],
        "download-wan --tier fun-inp",
    ),
}

# Two upstream files ride a second Wan tier, so both of their rows name them:
# the UMT5 encoder the 5b and a14b tiers pull from one repo, and the 2.1 VAE the
# a14b and VACE tiers pull from theirs. Every other Wan basename is one row's.
WAN_SHARED_FILES: dict[str, tuple[str, str]] = {
    "umt5_xxl_fp8_e4m3fn_scaled.safetensors": ("wan-i2v-a14b", "wan-ti2v-5b"),
    "wan_2.1_vae.safetensors": ("wan-i2v-a14b", "wan-vace"),
}

# pack id -> the ``--tier`` its download-wan row names. ``wan-ti2v-5b`` carries
# no cmd:, so the row cannot name its own tier and the map states it instead.
WAN_TIERS: dict[str, str] = {
    "wan-ti2v-5b": "5b",
    "wan-i2v-a14b": "a14b",
    "wan-vace": "vace",
    "wan-s2v": "s2v",
    "wan-fun-inp": "fun-inp",
}


def test_flux3_klein_packs_are_opt_in() -> None:
    """FLUX 3 Image Klein packs exist, are opt-in, and pin their tier dir."""
    man = mm.load_manifest(MANIFEST)
    packs = man["packs"]
    for name, (min_gb, tier, files, cmd) in FLUX3_PACKS.items():
        assert name in packs, name
        pack = packs[name]
        assert pack["default"] is False, name
        assert pack["min_gb"] == min_gb, name
        assert pack["tier_dir"] == f"{FLUX3_REPO_DIR}_{tier}", name
        assert pack["files"] == files, name
        assert pack["cmd"] == cmd, name
    for name in ("flux3-klein-distilled-int8", "flux3-klein-base-int8"):
        assert "flux2-vae" in packs[name]["shares"], name
        assert "flux3-qwen3vl-te" in packs[name]["shares"], name


def test_flux3_klein_files_stay_out_of_default_keep_set() -> None:
    """Nothing FLUX 3 ships in download-models; Klein 4B stays the default."""
    man = mm.load_manifest(MANIFEST)
    default_keep = mm.default_keep_set(man)
    for _, _, files, _ in FLUX3_PACKS.values():
        for name in files:
            assert name not in default_keep, name
    assert "flux-2-klein-4b-fp8.safetensors" in default_keep
    keep = mm.keep_set(man)
    assert "flux3-image-klein-int8-convrot.safetensors" in keep


def test_qwen_image_21_packs_are_opt_in() -> None:
    """Qwen-Image-2.1 packs exist, are opt-in, and pin their tier dir.

    All six carry the Qwen RESEARCH LICENSE AGREEMENT (no commercial use
    without a separate paid license), so none may be a default pack.
    """
    man = mm.load_manifest(MANIFEST)
    packs = man["packs"]
    for name, (min_gb, tier_dir, files, shares, cmd) in QWEN_PACKS.items():
        assert name in packs, name
        pack = packs[name]
        assert pack["default"] is False, name
        assert pack["min_gb"] == min_gb, name
        assert pack["tier_dir"] == tier_dir, name
        assert pack["files"] == files, name
        assert pack["shares"] == shares, name
        assert pack["cmd"] == cmd, name


def test_qwen_image_21_files_stay_out_of_default_keep_set() -> None:
    """Nothing Qwen-Image-2.1 ships in download-models; Klein 4B stays the default."""
    man = mm.load_manifest(MANIFEST)
    default_keep = mm.default_keep_set(man)
    for name, (_, _, files, _, _) in QWEN_PACKS.items():
        for filename in files:
            assert filename not in default_keep, f"{name}:{filename}"
    assert "flux-2-klein-4b-fp8.safetensors" in default_keep
    keep = mm.keep_set(man)
    assert "qwen_image_2.1_int8_convrot.safetensors" in keep


def test_qwen_image_21_shares_resolve_to_real_packs() -> None:
    """Every shares: target names a pack that actually exists."""
    man = mm.load_manifest(MANIFEST)
    packs = man["packs"]
    for name, (_, _, _, shares, _) in QWEN_PACKS.items():
        for target in shares:
            assert target in packs, f"{name} shares {target}"


def test_qwen_image_21_upstream_names_are_recorded() -> None:
    """The pack comments name the upstream prose models and both repo owners."""
    text = MANIFEST.read_text(encoding="utf-8")
    for needle in (
        "Comfy-Org/Qwen-Image-2.1",
        "BennyDaBall/Qwen-Image-2.1-NVFP4",
        "BennyDaBall/Qwen-Image-2.1-Turbo-NVFP4",
        "Qwen/Qwen-Image-2.1",
        "Qwen/Qwen-Image-2.1-Turbo",
        "RESEARCH LICENSE",
    ):
        assert needle in text, needle


def test_wan_rows_are_pinned_and_opt_in() -> None:
    """The a14b row and the three repointed Wan rows pin their tier dir and files.

    ``wan-ti2v-5b`` stays the default Wan motion. Every row here is a pull the
    operator asks for by name, so none of them may become a default pack.
    """
    man = mm.load_manifest(MANIFEST)
    packs = man["packs"]
    for name, (min_gb, tier_dir, files, cmd) in WAN_PACKS.items():
        assert name in packs, name
        pack = packs[name]
        assert pack["default"] is False, name
        assert pack["min_gb"] == min_gb, name
        assert pack["tier_dir"] == tier_dir, name
        assert pack["files"] == files, name
        assert pack["cmd"] == cmd, name
    assert packs["wan-ti2v-5b"]["default"] is True


def test_wan_i2v_a14b_files_stay_out_of_the_default_keep_set() -> None:
    """download-models never pulls the a14b tier; the default stays the 5B pull."""
    man = mm.load_manifest(MANIFEST)
    default_keep = mm.default_keep_set(man)
    a14b = WAN_PACKS["wan-i2v-a14b"][2]
    own = sorted(set(a14b) - set(WAN_SHARED_FILES))
    assert len(own) == 4, own
    for filename in own:
        assert filename not in default_keep, filename
    keep = mm.keep_set(man)
    for filename in a14b:
        assert filename in keep, filename
    assert "flux-2-klein-4b-fp8.safetensors" in default_keep


def test_no_two_wan_rows_share_a_basename() -> None:
    """Each Wan row names the files its own tier fetches.

    ``keep_set()`` unions ``files`` by basename, so while ``wan-vace``,
    ``wan-s2v`` and ``wan-fun-inp`` all listed
    ``diffusion_pytorch_model.safetensors`` the union held one entry for three
    different weights under three different tier dirs, and a keep-set hit could
    not say which tier a file belonged to. Each row now names the Comfy-Org
    single file its tier pulls. The two rows in ``WAN_SHARED_FILES`` are the
    declared exception: one upstream file, two tiers, both rows naming it.
    """
    man = mm.load_manifest(MANIFEST)
    owners: dict[str, list[str]] = {}
    for name, pack in man["packs"].items():
        if not name.startswith("wan-"):
            continue
        for filename in pack["files"]:
            owners.setdefault(filename, []).append(name)
    for filename, rows in owners.items():
        expected = WAN_SHARED_FILES.get(filename)
        if expected is not None:
            assert tuple(sorted(rows)) == expected, (
                f"{filename} is claimed by {sorted(rows)}, expected {list(expected)}"
            )
            continue
        assert len(rows) == 1, f"{filename} is claimed by {sorted(rows)}"
    assert "diffusion_pytorch_model.safetensors" not in owners


# The floors live in a shell ``case`` - one ``<tier>) echo <gbs> ;;`` line per
# tier plus a ``*) echo 0`` catch-all - so the cross-check reads that body with
# a regex instead of sourcing a script it does not own.
WAN_TIER_FLOOR_RE = re.compile(
    r"^\s*([A-Za-z0-9-]+|\*)\)\s*echo\s+(\d+)\s*;;$", re.MULTILINE
)


def script_min_gbs(path: Path) -> dict[str, int]:
    """Floors ``download-wan`` states for its own tiers.

    Args:
        path: The downloader shell script.

    Returns:
        Tier name to floor in GiB, catch-all excluded, in script order.
    """
    body = path.read_text(encoding="utf-8").split("tier_min_gb()", 1)[1]
    floors = {
        match.group(1): int(match.group(2))
        for match in WAN_TIER_FLOOR_RE.finditer(body.split("esac", 1)[0])
    }
    floors.pop("*", None)
    return floors


def test_wan_min_gb_matches_the_downloader() -> None:
    """The manifest budget and the downloader floor are the same number.

    Nothing else joined the two, and both are load-bearing: the manifest floor
    is what ``download-models`` and ``models-status`` budget against, and the
    script floor is what ``tier_files_ready`` and ``cmd_status`` compare a pull
    to. A tier whose two figures disagree reads ready or not-ready depending on
    which one asked, so the repoint to the Comfy-Org single files - smaller than
    the repos they replaced - had to move both sides together.
    """
    man = mm.load_manifest(MANIFEST)
    floors = script_min_gbs(WAN_SCRIPT)
    assert set(floors) == set(WAN_TIERS.values()), sorted(floors)
    for pack_id, tier in WAN_TIERS.items():
        budget = man["packs"][pack_id]["min_gb"]
        assert budget == floors[tier], (
            f"{pack_id} budgets {budget} GiB but {WAN_SCRIPT.name} floors the "
            f"{tier} tier at {floors[tier]} GiB"
        )


def test_default_filenames_in_keep_set() -> None:
    man = mm.load_manifest(MANIFEST)
    keep = mm.default_keep_set(man)
    for name in DEFAULT_FILES:
        assert name in keep, name
    text = LICENSE.read_text(encoding="utf-8")
    for name in DEFAULT_FILES:
        assert name in text
    refuse = " ".join(man["refuse"])
    assert "MiniMax-H3" in refuse
    assert "FLUX.2-klein-9b" not in refuse
    assert "FLUX.2-dev" not in refuse
    assert "DA3-LARGE" in refuse
    packs = man["packs"]
    assert packs["klein-9b-fp8"]["default"] is False
    assert "flux-2-klein-9b-fp8.safetensors" in packs["klein-9b-fp8"]["files"]
    assert packs["flux2-dev"]["default"] is False
    assert "Inria-3DGS" in refuse
    assert "Pixal3D-as-default" in refuse


def test_cli_keep_set() -> None:
    assert mm._cli(["--manifest", str(MANIFEST), "keep-set"]) == 0  # noqa: SLF001
    assert mm._cli(["--manifest", str(MANIFEST), "default-keep-set"]) == 0  # noqa: SLF001
    assert mm._cli(["--manifest", str(MANIFEST), "refuse"]) == 0  # noqa: SLF001
    assert mm._cli(["--manifest", str(MANIFEST), "json"]) == 0  # noqa: SLF001
    assert mm._cli(["--manifest", str(MANIFEST), "pack", "ltx-2.5"]) == 0  # noqa: SLF001
    assert mm._cli(["--manifest", str(MANIFEST), "pack", "nope"]) == 1  # noqa: SLF001


def test_load_manifest_skips_orphan_lines(tmp_path: Path) -> None:
    path = tmp_path / "man.yaml"
    path.write_text(
        "\n".join(
            [
                "schema: 1",
                "refuse:",
                "  - BannedTok",
                "  not-a-token",
                "packs:",
                "  orphan line without colon",
                "  demo:",
                "    default: true",
                "    retired: false",
                "    min_gb: 2",
                "    tier_dir: demo",
                "    cmd: 'echo'",
                "    cleanup: ''",
                "    files:",
                "      - keep-me.safetensors",
                "    shares:",
                "      - share-me.safetensors",
                "    extra: leftover",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    man = mm.load_manifest(path)
    assert man["refuse"] == ["BannedTok"]
    pack = man["packs"]["demo"]
    assert pack["default"] is True
    assert pack["min_gb"] == 2
    assert pack["files"] == ["keep-me.safetensors"]
    assert pack["shares"] == ["share-me.safetensors"]
    assert pack["cmd"] == "echo"
    assert mm.keep_set(man) == {"keep-me.safetensors"}
    assert mm.default_keep_set(man) == {"keep-me.safetensors"}


RESEARCH_TOKENS = (
    "3DGRUT",
    "ArtiFixer",
    "Fixer",
    "Lyra-1",
    "Lyra-2.0",
    "PixelUMM",
    "GEN3C",
    "LuxDiT",
    "InfiniCube",
    "Cosmos-Drive-Dreams",
    "DVLT",
)

# Tokens that stay fail-closed. None of these are NVIDIA, and none of them
# earned a research lane: MiniMax is US-excluded for weights and outputs,
# Arete-27B is a text model with no media lane.
STILL_REFUSED = (
    "MiniMax-H3",
    "DA3-LARGE",
    "Inria-3DGS",
    "Pixal3D-as-default",
    "Arete-27B",
)


def test_research_lane_lists_every_candidate() -> None:
    """The NVIDIA candidates the operator may keep for exploration are listed."""
    man = mm.load_manifest(MANIFEST)
    assert man["schema"] == 2
    assert tuple(mm.research_tokens(man)) == RESEARCH_TOKENS


def test_research_lane_states_license_and_permitted_use() -> None:
    """Every research row names its license and what the output may be used for.

    The lane exists so an operator can tell, before a 90 GB download, whether
    they may publish what it prints. A row with a blank ``use`` would let a
    non-commercial checkpoint into the stack with no warning attached.
    """
    man = mm.load_manifest(MANIFEST)
    for token, row in man["research"].items():
        assert row["upstream"].startswith("https://github.com/"), token
        assert row["weights"], token
        assert row["license"], token
        assert row["use"], token
        assert row["gb10"] in {"plausible", "marginal", "blocked"}, token


def test_research_lane_marks_the_non_commercial_ones() -> None:
    """Non-commercial rows say so in their use text; the clean ones do not."""
    man = mm.load_manifest(MANIFEST)
    non_commercial = (
        "ArtiFixer",
        "Lyra-2.0",
        "PixelUMM",
        "LuxDiT",
        "InfiniCube",
        "DVLT",
    )
    for token in non_commercial:
        use = man["research"][token]["use"].lower()
        assert any(w in use for w in ("not", "non-commercial", "prohibited", "no ")), (
            token
        )
    for token in ("3DGRUT", "Fixer", "Lyra-1", "GEN3C"):
        assert "commercial use" in man["research"][token]["use"].lower(), token


def test_research_tokens_stay_out_of_refuse_and_the_keep_set() -> None:
    """The lane is a disclosure list, not a download list.

    A token in both ``refuse:`` and ``research:`` would be ambiguous, and a
    research token reaching either keep-set would mean the stack treats an
    operator's own research pull as catalog it promised to protect.
    """
    man = mm.load_manifest(MANIFEST)
    assert set(man["research"]).isdisjoint(man["refuse"])
    keep = mm.keep_set(man)
    default_keep = mm.default_keep_set(man)
    for token in man["research"]:
        assert token not in keep, token
        assert token not in default_keep, token
    # The promote guard: the default pack is still the pinned catalog only.
    assert "flux-2-klein-4b-fp8.safetensors" in default_keep


def test_still_refused_tokens_are_untouched() -> None:
    """Relaxing the NVIDIA set did not relax anything else."""
    man = mm.load_manifest(MANIFEST)
    for token in STILL_REFUSED:
        assert token in man["refuse"], token


def test_cli_research(capsys: pytest.CaptureFixture[str]) -> None:
    assert mm._cli(["--manifest", str(MANIFEST), "research"]) == 0  # noqa: SLF001
    tokens = capsys.readouterr().out.split()
    assert tokens == list(RESEARCH_TOKENS)


def test_cli_research_detail_discloses_license_and_use(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """research-detail prints the license and permitted use for each row.

    ``models-status`` renders its disclosure from this line, so a row that
    printed an empty license or use would show the operator a blank where the
    warning should be.
    """
    assert mm._cli(["--manifest", str(MANIFEST), "research-detail"]) == 0  # noqa: SLF001
    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == len(RESEARCH_TOKENS)
    for line in lines:
        token, license_name, use = line.split("\t")
        assert token in RESEARCH_TOKENS, token
        assert license_name.strip(), token
        assert use.strip(), token


def test_load_manifest_parses_research_rows(tmp_path: Path) -> None:
    """A research block parses field by field, and an unknown key is dropped."""
    path = tmp_path / "man.yaml"
    path.write_text(
        "\n".join(
            [
                "schema: 2",
                "refuse:",
                "  - BannedTok",
                "research:",
                "  DemoModel:",
                "    upstream: https://github.com/nv-tlabs/demo",
                "    weights: nvidia/DemoModel",
                '    license: "NVIDIA One-Way Noncommercial License"',
                "    use: research only; no sale",
                "    gb10: marginal",
                "    bogus: dropped",
                "  EmptyModel:",
                "    upstream: https://github.com/nv-tlabs/empty",
                "packs:",
                "  demo:",
                "    default: false",
                "    files:",
                "      - demo.safetensors",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    man = mm.load_manifest(path)
    assert man["schema"] == 2
    assert man["refuse"] == ["BannedTok"]
    assert list(man["research"]) == ["DemoModel", "EmptyModel"]
    row = man["research"]["DemoModel"]
    assert row["upstream"] == "https://github.com/nv-tlabs/demo"
    assert row["weights"] == "nvidia/DemoModel"
    assert row["license"] == "NVIDIA One-Way Noncommercial License"
    assert row["use"] == "research only; no sale"
    assert row["gb10"] == "marginal"
    assert "bogus" not in row
    assert man["research"]["EmptyModel"]["use"] == ""
    assert mm.research_tokens(man) == ["DemoModel", "EmptyModel"]
    # Research rows never reach the keep-set, even with files nearby.
    assert mm.keep_set(man) == {"demo.safetensors"}


# The app builders write model basenames straight into loader widgets and never
# read the manifest, so a rename here or a retired pack leaves a shipped graph
# pointing at a file no pack fetches. filename -> pack that must own it.
BUILDER_PACKS: dict[str, str] = {
    "flux-2-klein-4b-fp8.safetensors": "klein-4b-fp8",
    "qwen_3_4b.safetensors": "klein-qwen-te",
    "flux2-vae.safetensors": "flux2-vae",
    "trellis_2_int8_convrot.safetensors": "trellis2",
    "dino_v3_vit_l.safetensors": "trellis2",
    "trellis_2_shape_vae_bf16.safetensors": "trellis2",
    "trellis_2_texture_vae_bf16.safetensors": "trellis2",
    "ace_step_1.5_turbo_aio.safetensors": "podcast-acestep",
}

# Builders whose loader widgets name a model file. Each is read as source
# below, so a builder that starts shipping a new weight is caught without
# editing this file.
LOADER_BUILDERS = (
    "_build_image_prep.py",
    "_build_upreframe.py",
    "_build_3d_apps.py",
    "_build_podcast_workflows.py",
)

WEIGHT_SUFFIXES = (".safetensors", ".ckpt", ".pth", ".pt", ".gguf", ".bin", ".onnx")

# A widget filename is a bare basename; a space or a path separator means the
# string is prose that merely mentions one.
NOT_BARE = re.compile(r"[\s/]")


def builder_filenames(path: Path) -> dict[str, int]:
    """Model basenames a builder module hardcodes as widget values.

    Args:
        path: Builder module to read.

    Returns:
        Basename to the line it is first written on, keyed in first-seen order.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: dict[str, int] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        value = node.value
        if not value.endswith(WEIGHT_SUFFIXES) or NOT_BARE.search(value):
            continue
        found.setdefault(value, node.lineno)
    return found


def test_builder_filenames_join_their_manifest_pack() -> None:
    """Every loader widget filename a builder emits is in its pack's ``files``.

    The builders never read the manifest, so a rename or a retired pack would
    leave a graph shipping a loader pointed at a file no pack fetches. The join
    is per pack rather than against the keep-set union: a name a sibling pack
    still carries would keep passing after this one lost it, and
    ``ace_step_1.5_turbo_aio.safetensors`` sits in both ``music-turbo`` and
    ``podcast-acestep`` today.

    No builder filename lacks a manifest counterpart today. A new one fails the
    ``BUILDER_PACKS`` lookup below until its owning pack is named there, so an
    exception gets declared instead of passing in silence.
    """
    man = mm.load_manifest(MANIFEST)
    packs = man["packs"]
    emitted: set[str] = set()
    for name in LOADER_BUILDERS:
        path = ROOT / "tests" / "python" / name
        for filename, lineno in builder_filenames(path).items():
            emitted.add(filename)
            pack_id = BUILDER_PACKS.get(filename)
            assert pack_id is not None, (
                f"{name}:{lineno}: loader widget filename {filename} has no "
                f"entry in BUILDER_PACKS; name the pack that owns it"
            )
            assert pack_id in packs, f"pack {pack_id} is not in {MANIFEST.name}"
            assert filename in packs[pack_id]["files"], (
                f"{name}:{lineno}: loader widget filename {filename} is missing "
                f"from pack {pack_id}'s files: in {MANIFEST.name}; rename it "
                f"back or repoint {name}"
            )
    stale = sorted(set(BUILDER_PACKS) - emitted)
    assert not stale, f"BUILDER_PACKS rows no builder emits: {stale}"
