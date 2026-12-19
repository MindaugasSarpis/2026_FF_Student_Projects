"""planetsim: the reusable code behind the project."""

import sys

if sys.version_info < (3, 12):
    raise SystemExit(
        f"This project needs Python 3.12 or newer, but you are running {sys.version.split()[0]}. "
        "Install a newer Python from https://www.python.org/downloads/ and try again."
    )

__version__ = "0.2.0"
