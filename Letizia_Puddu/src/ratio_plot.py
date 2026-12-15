"""Keep the original command for the yield-ratio analysis."""

from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("ratio_systematics.py")), run_name="__main__")
