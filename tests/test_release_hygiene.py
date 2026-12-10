"""Hygiène de distribution : pas de chemins personnels ni d'infra en clair."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED_PREFIXES = (
    "Plan Offline/",
    "tests/",
    ".github/",
    "admin/vendor/",
    "backup-20261118/",
)
EXCLUDED_FILES = {"sources/datasets_index.json", "scripts/publish.sh"}


def _tracked() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return [line for line in out.stdout.splitlines() if line]


def _shipped_texts():
    for name in _tracked():
        if name.startswith(EXCLUDED_PREFIXES) or name in EXCLUDED_FILES:
            continue
        path = ROOT / name
        try:
            yield name, path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue


def test_release_archive_excludes_internal_material():
    rules = (ROOT / ".gitattributes").read_text(encoding="utf-8").replace('"', "")
    for entry in ("Plan Offline/**", ".github/**", "docker-compose.override.yml", "nginx.conf"):
        assert f"{entry} export-ignore" in rules, entry


def test_no_personal_home_path_in_shipped_files():
    offenders = [name for name, text in _shipped_texts() if "/home/" in text]
    assert not offenders, f"chemins personnels dans: {offenders}"


def test_no_lan_address_in_shipped_files():
    offenders = [name for name, text in _shipped_texts() if "10.10.10." in text]
    assert not offenders, f"adresses LAN dans: {offenders}"


def test_admin_placeholders_are_generic():
    js = (ROOT / "admin" / "js" / "apikeys.js").read_text(encoding="utf-8")
    assert "/home/" not in js
    assert "~/.agent-reach/" in js


def test_nginx_is_untracked_but_an_example_ships():
    tracked = set(_tracked())
    assert "nginx.conf" not in tracked
    assert (ROOT / "nginx.conf.example").is_file()
    example = (ROOT / "nginx.conf.example").read_text(encoding="utf-8")
    assert "neva-ci" not in example
    assert "10.10.10." not in example
