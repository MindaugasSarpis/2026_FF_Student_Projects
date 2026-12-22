"""Do the results in this folder match the ones saved in git?"""

from __future__ import annotations

import csv
import io
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL_TOL = 1e-5
CHECKED = ["data/processed/*.csv", "data/processed/*.json", "results/tables/*.csv",
           "results/analysis.json", "website/simulation_data.js"]


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def committed(rel: str) -> str | None:
    out = git("show", f"HEAD:./{rel}")
    return out.stdout if out.returncode == 0 else None


def numbers_match(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if math.isnan(a) and math.isnan(b):
            return True
        return math.isclose(a, b, rel_tol=REL_TOL, abs_tol=1e-12)
    return a == b


def compare_json(old, new, where: str, problems: list[str]) -> None:
    if isinstance(old, dict) and isinstance(new, dict):
        for key in sorted(set(old) | set(new)):
            if key not in old or key not in new:
                problems.append(f"{where}.{key}: only in {'new' if key in new else 'committed'} version")
            else:
                compare_json(old[key], new[key], f"{where}.{key}", problems)
    elif isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            problems.append(f"{where}: {len(old)} items committed, {len(new)} now")
        else:
            for i, (o, n) in enumerate(zip(old, new)):
                compare_json(o, n, f"{where}[{i}]", problems)
    elif not numbers_match(old, new):
        problems.append(f"{where}: {old!r} -> {new!r}")


def as_number(text: str):
    try:
        return float(text)
    except ValueError:
        return text


def compare_csv(old: str, new: str, name: str, problems: list[str]) -> None:
    old_rows = list(csv.DictReader(io.StringIO(old)))
    new_rows = list(csv.DictReader(io.StringIO(new)))
    if old_rows and new_rows and list(old_rows[0]) != list(new_rows[0]):
        problems.append(f"{name}: columns changed")
        return
    rows = [{k: as_number(v) for k, v in r.items()} for r in old_rows]
    news = [{k: as_number(v) for k, v in r.items()} for r in new_rows]
    compare_json(rows, news, name, problems)


def load_js_data(text: str):
    start = text.index("=") + 1
    return json.loads(text[start:].strip().rstrip(";"))


def main() -> int:
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        print("This folder is not a git repository yet, so there is nothing to compare with.\n"
              "Save your project in git first: git init, git add ., git commit -m \"first version\".")
        return 1

    old_meta = committed("results/analysis.json")
    if old_meta is None:
        print("results/analysis.json is not in git yet. Run `python run_all.py`, commit results/, then try again.")
        return 1
    new_meta = json.loads((ROOT / "results" / "analysis.json").read_text(encoding="utf-8"))
    old_hash = json.loads(old_meta)["meta"].get("settings_hash")
    if old_hash != new_meta["meta"].get("settings_hash"):
        print("FAIL: the results saved in git were made with different settings than settings.toml.\n"
              "Fix: run `python run_all.py`, then commit settings.toml and results/ together.")
        return 1

    problems: list[str] = []
    files = sorted({p for pattern in CHECKED for p in ROOT.glob(pattern)})
    tracked = set(git("ls-files").stdout.splitlines())
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        old = committed(rel)
        if old is None:
            problems.append(f"{rel}: not saved in git yet (commit it)")
            continue
        new = path.read_text(encoding="utf-8")
        if rel.endswith(".csv"):
            compare_csv(old, new, rel, problems)
        elif rel.endswith(".js"):
            compare_json(load_js_data(old), load_js_data(new), rel, problems)
        else:
            compare_json(json.loads(old), json.loads(new), rel, problems)
    for rel in sorted(tracked):
        if any(Path(rel).match(p) for p in CHECKED) and not (ROOT / rel).exists():
            problems.append(f"{rel}: in git but no longer produced")

    if problems:
        print(f"FAIL: {len(problems)} difference(s) between these results and the ones in git:")
        for line in problems[:25]:
            print("  " + line)
        if len(problems) > 25:
            print(f"  ... and {len(problems) - 25} more")
        if any("fetched_utc" in p or "url" in p for p in problems):
            print("Hint: the NASA data was downloaded again. Commit data/raw/ so every run reuses the same download.")
        return 1
    print(f"OK: all {len(files)} result files match the versions in git.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
