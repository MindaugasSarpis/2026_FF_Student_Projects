"""Gives the project its own private Python in the folder .venv, set up automatically."""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
REQUIREMENTS = ROOT / "requirements.txt"
STAMP = VENV / "installed-requirements.sha256"


def venv_python() -> Path:
    return VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def _requirements_hash() -> str:
    return hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()


def _up_to_date() -> bool:
    return venv_python().exists() and STAMP.exists() and STAMP.read_text().strip() == _requirements_hash()


def _install() -> None:
    if venv_python().exists():
        print("requirements.txt has changed: updating the packages in .venv ...", flush=True)
    else:
        print("Setting up (first time only, about a minute): installing the exact package versions\n"
              "from requirements.txt into this project's own Python, in the folder .venv ...", flush=True)
    if not venv_python().exists():
        try:
            venv.EnvBuilder(with_pip=True).create(VENV)
        except Exception as err:
            raise SystemExit(f"Could not create .venv: {err}\n"
                             "On Ubuntu/Debian, install the missing part with: sudo apt install python3-venv")
    pip = [str(venv_python()), "-m", "pip", "install", "--disable-pip-version-check", "--quiet",
           "-r", str(REQUIREMENTS)]
    if subprocess.run(pip).returncode:
        raise SystemExit("Installing the packages failed (see the message above). "
                         "Check your internet connection, then run the same command again.")
    STAMP.write_text(_requirements_hash())
    print("Setup done.\n", flush=True)


def use_project_python() -> None:
    if os.environ.get("PLANET_SIM_NO_VENV") == "1":
        return
    inside = Path(sys.prefix).resolve() == VENV.resolve()
    if not _up_to_date():
        _install()
    if not inside:
        finished = subprocess.run([str(venv_python()), *sys.argv])
        raise SystemExit(finished.returncode)
