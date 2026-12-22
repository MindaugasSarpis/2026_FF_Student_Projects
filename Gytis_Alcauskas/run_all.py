"""Run the whole project with one command."""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent

if "--check" in sys.argv:
    sys.exit(subprocess.run([sys.executable, str(ROOT / "tools" / "check_submission.py")]).returncode)

from planetsim.environment import use_project_python

use_project_python()


def run_tests() -> int:
    print("\nRunning the automatic checks in tests/ ...", flush=True)
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ROOT).returncode


def main() -> int:
    if "--test" in sys.argv:
        return run_tests()

    import step1_get_data
    import step2_simulate
    import step3_analyse
    import step4_make_figures
    import step5_build_website_data
    from planetsim.nasa_horizons import HorizonsError
    from planetsim.settings import load_settings

    settings = load_settings()
    start = time.perf_counter()
    try:
        step1_get_data.run(settings, refresh="--refresh" in sys.argv)
    except HorizonsError as err:
        print(f"\nProblem getting NASA data: {err}")
        return 1
    step2_simulate.run(settings)
    step3_analyse.run(settings)
    step4_make_figures.run(settings)
    step5_build_website_data.run(settings)

    if run_tests():
        print("\nSome checks failed: read the messages above.")
        return 1
    print(f"\nAll done in {time.perf_counter() - start:.0f} s. "
          "Open website/index.html in your browser to see the result.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
