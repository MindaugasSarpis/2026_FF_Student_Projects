"""Minimal client for the NASA/JPL Horizons API (state vectors only)."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import numpy as np

API_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"
USER_AGENT = "planetsim-course-project/0.1 (educational; python-urllib)"


class HorizonsError(RuntimeError):
    """Raised when Horizons returns an error or an unparseable result."""


def build_params(command: str, start: str, stop: str, step_days: int) -> dict[str, str]:
    def q(value) -> str:
        return f"'{value}'"

    return {
        "format": "json",
        "COMMAND": q(command),
        "OBJ_DATA": q("NO"),
        "MAKE_EPHEM": q("YES"),
        "EPHEM_TYPE": q("VECTORS"),
        "CENTER": q("500@0"),
        "START_TIME": q(start),
        "STOP_TIME": q(stop),
        "STEP_SIZE": q(f"{int(step_days)} d"),
        "VEC_TABLE": q("2"),
        "REF_PLANE": q("ECLIPTIC"),
        "REF_SYSTEM": q("ICRF"),
        "OUT_UNITS": q("AU-D"),
        "TIME_TYPE": q("TDB"),
        "CSV_FORMAT": q("YES"),
        "VEC_LABELS": q("NO"),
    }


def cache_path(cache_dir: Path, command: str, start: str, stop: str, step_days: int) -> Path:
    return cache_dir / f"horizons_body{command}_{start}_{stop}_{int(step_days)}d.json"


def fetch_vectors(command: str, start: str, stop: str, step_days: int,
                  cache_dir: Path, refresh: bool = False, timeout: float = 60.0) -> dict:
    path = cache_path(cache_dir, command, start, stop, step_days)
    if path.exists() and not refresh:
        return json.loads(path.read_text(encoding="utf-8"))

    params = build_params(command, start, stop, step_days)
    url = f"{API_URL}?{urlencode(params, quote_via=quote)}"
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.load(response)
    except HTTPError as err:
        body = err.read().decode(errors="replace")
        raise HorizonsError(f"HTTP {err.code} from Horizons: {body[:500]}") from err
    except URLError as err:
        raise HorizonsError(
            f"Could not reach NASA/JPL Horizons ({err.reason}). Check your internet "
            "connection, or work offline: open settings.toml and set source = \"elements\"."
        ) from err

    if "error" in payload:
        raise HorizonsError(payload["error"])

    record = {
        "request_url": url,
        "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "params": params,
        "response": payload,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=1), encoding="utf-8", newline="\n")
    time.sleep(0.5)
    return record


def parse_vectors(result_text: str) -> np.ndarray:
    start = result_text.find("$$SOE")
    end = result_text.find("$$EOE")
    if start < 0 or end < 0:
        preview = "\n".join(result_text.strip().splitlines()[:15])
        raise HorizonsError(f"No $$SOE/$$EOE data block in Horizons output:\n{preview}")

    rows = []
    for line in result_text[start + len("$$SOE"):end].strip().splitlines():
        fields = [f.strip() for f in line.split(",") if f.strip()]
        if len(fields) < 8:
            raise HorizonsError(f"Unexpected row (expected 8 fields): {line!r}")
        rows.append([float(fields[0])] + [float(f) for f in fields[2:8]])
    if not rows:
        raise HorizonsError("Horizons returned an empty data block")
    return np.array(rows)
