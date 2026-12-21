"""Test de l'installation du timer des livraisons Muse (dry-run)."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_install_livraisons_timer_dry_run(tmp_path):
    script = ROOT / "scripts" / "install-livraisons-timer.sh"
    proc = subprocess.run(
        [
            "bash",
            str(script),
            "--dry-run",
            "--corpus-dir", str(tmp_path / "corpus"),
            "--corpus-repo", str(tmp_path / "repo"),
            "--data-dir", str(tmp_path / "data"),
            "--livraisons-repo", str(tmp_path / "nws-livraisons"),
            "--python", str(ROOT / "venv" / "bin" / "python"),
        ],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    out = proc.stdout
    assert "nws-livraisons.service" in out
    assert "nws-livraisons.timer" in out
    assert "OnCalendar=*-*-* 09:30:00 Europe/Paris" in out
    assert str(tmp_path / "nws-livraisons") in out
    assert "import_livraisons.py" in out
    assert not (tmp_path / "data").exists()
