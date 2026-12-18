"""Test de l'installation du pipeline tmux persistant (dry-run)."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_install_collect_tmux_dry_run(tmp_path):
    script = ROOT / "scripts" / "install-collect-tmux.sh"
    proc = subprocess.run(
        [
            "bash",
            str(script),
            "--dry-run",
            "--corpus-dir", str(tmp_path / "corpus"),
            "--corpus-repo", str(tmp_path / "repo"),
            "--data-dir", str(tmp_path / "data"),
            "--python", str(ROOT / "venv" / "bin" / "python"),
        ],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    out = proc.stdout
    assert "nws-collect-tmux.service" in out
    assert "nws-collect" in out
    assert "Restart=always" in out
    assert str(tmp_path / "corpus") in out
    assert not (tmp_path / "data").exists()
