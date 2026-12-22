"""STEP 1 of 5: get the starting positions of the Sun and planets."""

from planetsim.environment import use_project_python

use_project_python()

import sys
import time

from planetsim import data_sources, run_info
from planetsim.nasa_horizons import HorizonsError
from planetsim.settings import ROOT, load_settings


def run(settings, refresh=False):
    start = time.perf_counter()
    out_folder = data_sources.prepare(settings, refresh=refresh)
    print(f"Step 1/5  got {settings.source} data for {settings.epoch} -> {out_folder.relative_to(ROOT)}/")
    run_info.record_step(settings, "step1_get_data", time.perf_counter() - start)


if __name__ == "__main__":
    try:
        run(load_settings(), refresh="--refresh" in sys.argv)
    except HorizonsError as err:
        sys.exit(f"Problem getting NASA data: {err}")
