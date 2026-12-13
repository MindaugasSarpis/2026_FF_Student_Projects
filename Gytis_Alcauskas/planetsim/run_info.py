"""Small helpers shared by the step scripts."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import numpy as np

from . import __version__
from .settings import ROOT, Settings


def git_commit() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def record_step(settings: Settings, step: str, seconds: float) -> None:
    path = settings.results_dir / "run_info.json"
    info = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if info.get("settings_hash") != settings.hash():
        info = {}
    info.update({
        "settings_hash": settings.hash(),
        "settings": settings.raw,
        "planetsim_version": __version__,
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "computer": platform.platform(),
        "git_commit": git_commit(),
    })
    info.setdefault("steps", {})[step] = {
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "seconds": round(seconds, 2),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(info, indent=2), encoding="utf-8", newline="\n")


def require(path: Path, made_by: str) -> Path:
    if not path.exists():
        raise SystemExit(
            f"Missing {path.relative_to(ROOT)}. It is made by {made_by}: run that first "
            "(or run everything with: python run_all.py)"
        )
    return path
