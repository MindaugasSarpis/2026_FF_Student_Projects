"""Check the project against the course's submission checklist."""

from __future__ import annotations

import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_MB = 5
JUNK = [r"(^|/)__pycache__/", r"\.py[cod]$", r"(^|/)\.ipynb_checkpoints/", r"(^|/)\.DS_Store$",
        r"(^|/)Thumbs\.db$", r"(^|/)desktop\.ini$", r"(^|/)\.pytest_cache/", r"(^|/)\.?venv/", r"(^|/)env/",
        r"(^|/)\.vscode/", r"(^|/)\.idea/"]
SECRET_FILES = [r"(^|/)\.env(\.|$)", r"\.pem$", r"\.key$", r"(^|/)secrets?\.", r"credentials.*\.json$"]
SECRET_TEXT = [r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bghp_[A-Za-z0-9]{30,}", r"\bsk-[A-Za-z0-9]{20,}",
               r"\bAKIA[0-9A-Z]{16}\b", r"(?i)(api[_-]?key|password|secret)\s*[:=]\s*['\"][^'\"]{8,}['\"]"]
PYPI_NAMES = {"PIL": "pillow", "yaml": "pyyaml", "sklearn": "scikit-learn", "cv2": "opencv-python",
              "bs4": "beautifulsoup4", "dateutil": "python-dateutil"}

results: list[tuple[str, bool, str]] = []


def report(item: str, ok: bool, detail: str = "") -> None:
    results.append((item, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {item}")
    if detail:
        for line in detail.splitlines():
            print(f"       {line}")


def run(cmd: list[str], cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def tail(proc: subprocess.CompletedProcess, n: int = 15) -> str:
    lines = (proc.stdout + proc.stderr).strip().splitlines()
    return "\n".join(lines[-n:])


def git(*args: str) -> subprocess.CompletedProcess:
    return run(["git", *args], ROOT, timeout=120)


def check_fresh_clone(keep: bool) -> None:
    item1 = "1. Runs from start to finish on a fresh clone in a new environment, with no errors"
    item2 = "2. Produces the results you submitted"
    tmp = Path(tempfile.mkdtemp(prefix="planet-sim-check-"))
    top = Path(git("rev-parse", "--show-toplevel").stdout.strip())
    prefix = git("rev-parse", "--show-prefix").stdout.strip()
    repo_clone = tmp / "repo"
    clone = repo_clone / prefix if prefix else repo_clone
    try:
        print(f"... cloning your last commit into {repo_clone}")
        proc = run(["git", "clone", "--quiet", str(top), str(repo_clone)], tmp)
        if proc.returncode:
            report(item1, False, "git clone failed:\n" + tail(proc))
            report(item2, False, "not checked (no clone)")
            return

        print("... running python run_all.py in the fresh copy: new environment, steps 1-5, tests (2-3 min)")
        env = {k: v for k, v in os.environ.items() if k not in ("PLANET_SIM_NO_VENV", "VIRTUAL_ENV")}
        proc_run = subprocess.run([sys.executable, "run_all.py"], cwd=clone, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=1800, env=env)
        last = [line for line in proc_run.stdout.splitlines() if "passed" in line]
        report(item1, proc_run.returncode == 0,
               ("python run_all.py OK; tests: " + last[-1].strip()) if proc_run.returncode == 0 and last
               else "python run_all.py failed:\n" + tail(proc_run))
        if proc_run.returncode:
            report(item2, False, "not checked (the run failed)")
            return
        proc = run([sys.executable, "tools/check_results_unchanged.py"], clone)
        report(item2, proc.returncode == 0, tail(proc, 30))
    finally:
        if keep:
            print(f"... kept {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)


def check_dependencies(tracked: list[str]) -> None:
    item = "3. All dependencies are listed"
    req_file = ROOT / "requirements.txt"
    if "requirements.txt" not in tracked:
        report(item, False, "requirements.txt is not in git")
        return
    listed, unpinned = set(), []
    for line in req_file.read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if not line:
            continue
        name = re.split(r"[=<>!~\[; ]", line)[0].lower().replace("_", "-")
        listed.add(name)
        if "==" not in line:
            unpinned.append(line)

    local = {Path(p).stem for p in tracked if p.endswith(".py")} | {Path(p).parts[0] for p in tracked if "/" in p}
    used = set()
    for rel in tracked:
        if not rel.endswith(".py"):
            continue
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"), filename=rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                used.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                used.add(node.module.split(".")[0])
    third_party = sorted(m for m in used if m not in sys.stdlib_module_names and m not in local)
    missing = [m for m in third_party if PYPI_NAMES.get(m, m).lower().replace("_", "-") not in listed]
    detail = f"imported packages: {', '.join(third_party)}"
    if missing:
        detail += f"\nmissing from requirements.txt: {', '.join(missing)}"
    if unpinned:
        detail += f"\nnot pinned to an exact version (use ==): {', '.join(unpinned)}"
    report(item, not missing and not unpinned, detail)


def check_readme(tracked: list[str]) -> None:
    item = "4. The folder has a README.md explaining how to run the project"
    if "README.md" not in tracked:
        report(item, False, "README.md is not in git")
        return
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    needed = ["run_all.py", "requirements.txt"]
    missing = [w for w in needed if w not in text]
    report(item, not missing, f"README.md does not mention: {', '.join(missing)}" if missing else "")


def check_files(tracked: list[str]) -> None:
    item = "5. No large data files, credentials or temporary files are committed"
    junk = [p for p in tracked if any(re.search(r, p) for r in JUNK)]
    secret_files = [p for p in tracked if any(re.search(r, p) for r in SECRET_FILES)]
    large = [f"{p} ({(ROOT / p).stat().st_size / 1e6:.1f} MB)" for p in tracked
             if (ROOT / p).is_file() and (ROOT / p).stat().st_size > MAX_FILE_MB * 1e6]
    secret_text = []
    for p in tracked:
        path = ROOT / p
        if path.is_file() and path.stat().st_size < 2e6 and path.suffix in {".py", ".toml", ".json", ".js", ".md", ".txt", ".yml", ".yaml", ".cfg", ".ini"}:
            text = path.read_text(encoding="utf-8", errors="replace")
            if p != "tools/check_submission.py" and any(re.search(r, text) for r in SECRET_TEXT):
                secret_text.append(p)
    lines = []
    if junk:
        lines.append("temporary files in git: " + ", ".join(junk[:10]) +
                     "\n  fix: git rm -r --cached <file>   (and check .gitignore)")
    if secret_files or secret_text:
        lines.append("possible passwords/keys in git: " + ", ".join(secret_files + secret_text))
    if large:
        lines.append(f"files over {MAX_FILE_MB} MB: " + ", ".join(large))
    biggest = max(((ROOT / p).stat().st_size, p) for p in tracked if (ROOT / p).is_file())
    report(item, not lines, "\n".join(lines) or f"{len(tracked)} files in git; largest is {biggest[1]} ({biggest[0] / 1e6:.2f} MB)")


def check_here() -> None:
    item1 = "1. Runs from start to finish on a fresh clone in a new environment, with no errors"
    item2 = "2. Produces the results you submitted"
    if os.environ.get("GITHUB_ACTIONS") == "true":
        report(item1, True, "this GitHub run started from a fresh clone in a new environment, "
                            "and the tests and run_all.py finished without errors")
    else:
        print(f"[ -- ] {item1}\n       not checked with --here; run `python run_all.py --check` for the full test")
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule":
        print(f"[ -- ] {item2}\n       not checked on the weekly fresh-download run")
        return
    proc = run([sys.executable, str(ROOT / "tools" / "check_results_unchanged.py")], ROOT)
    report(item2, proc.returncode == 0, tail(proc, 30))


def main() -> int:
    keep = "--keep" in sys.argv
    if git("rev-parse", "--is-inside-work-tree").returncode:
        print("This folder is not a git repository yet. Save it in git first:\n"
              "    git init\n    git add .\n    git commit -m \"First version\"\nthen run this check again.")
        return 1
    changed = git("status", "--porcelain").stdout.strip()
    if changed:
        print("Note: you have changes that are not committed yet. This check tests your LAST COMMIT:\n" +
              "\n".join("    " + line for line in changed.splitlines()[:10]) + "\n")
    tracked = git("ls-files").stdout.splitlines()

    check_files(tracked)
    check_readme(tracked)
    check_dependencies(tracked)
    if "--here" in sys.argv:
        check_here()
    else:
        check_fresh_clone(keep)

    passed = sum(ok for _, ok, _ in results)
    print(f"\n{passed} of {len(results)} checked items pass.")
    if passed < len(results):
        print("Fix the FAIL items above, commit, and run this again.")
    elif "--here" in sys.argv and os.environ.get("GITHUB_ACTIONS") != "true":
        print("Quick check passed. Before submitting, run `python run_all.py --check` for the full fresh-clone test.")
    else:
        print("Ready to submit.")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
