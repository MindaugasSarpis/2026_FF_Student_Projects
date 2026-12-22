from pathlib import Path
from urllib.parse import urlparse
import argparse
import bz2
import datetime
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE = "https://www.eurocontrol.int/performance/data/download/csv"
CURRENT_YEAR = datetime.date.today().year


def years(start, ext="csv"):
    return [f"{y}.{ext}" for y in range(start, CURRENT_YEAR + 1)]


# (dataset folder, filename prefix, first year, extension)
DATASETS = [
    ("all_pre_departure_delays", "all_pre_departure_delays", 2020, "csv"),
    ("atc_pre_departure_delays", "atc_pre_departure_delays", 2016, "csv"),  # optional, from the site list
    #("atfm_slot_adherence", "atfm_slot_adherence", 2016, "csv"),  #Not used in this data analysis project
    ("airport_traffic", "airport_traffic", 2016, "csv"),
    ("airport_arrival_atfm_delays", "apt_dly", 2016, "csv.bz2"),
    ("daily_en-route_delays", "ert_dly_ansp", 2016, "csv.bz2"),
]

DATASET_URLS = {
    folder: [f"{BASE}/{prefix}_{y}.{ext}" for y in range(start, CURRENT_YEAR + 1)]
    for folder, prefix, start, ext in DATASETS
}


def make_session() -> requests.Session:
    s = requests.Session()
    retry = Retry(total=4, backoff_factor=1.5,
                  status_forcelist=(429, 500, 502, 503, 504))
    s.mount("https://", HTTPAdapter(max_retries=retry))
    s.headers["User-Agent"] = "Mozilla/5.0 (StudentDataAnalysisProject/1.0)"
    return s


def decompress_bz2(bz2_path: Path, remove_archive: bool = False) -> Path:
    out_path = bz2_path.with_suffix("")
    tmp = out_path.with_name(out_path.name + ".part")
    try:
        with bz2.open(bz2_path, "rb") as src, open(tmp, "wb") as dst:
            while chunk := src.read(1024 * 1024):
                dst.write(chunk)
        tmp.replace(out_path)
    except (OSError, EOFError):
        tmp.unlink(missing_ok=True)
        raise
    if remove_archive:
        bz2_path.unlink(missing_ok=True)
    return out_path


def download_file(session, url, dest, force=False, remove_bz2=False, timeout=(10, 60)):
    final = dest.with_suffix("") if dest.suffix == ".bz2" else dest
    is_current_year = str(CURRENT_YEAR) in dest.name  # partial year -> always refresh
    up_to_date = final.exists() and final.stat().st_size > 0

    downloaded = False
    if up_to_date and not force and not is_current_year:
        status = f"SKIP (exists): {final.name}"
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".part")
        try:
            with session.get(url, timeout=timeout, stream=True) as resp:
                resp.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=1 << 16):
                        f.write(chunk)
            tmp.replace(dest)
            status = f"OK: {dest.name} ({dest.stat().st_size:,} bytes)"
            downloaded = True
        except requests.RequestException as exc:
            tmp.unlink(missing_ok=True)
            return f"FAIL: {url} -> {exc}"

    if dest.suffix == ".bz2" and dest.exists() and (downloaded or not up_to_date):
        try:
            decompress_bz2(dest, remove_archive=remove_bz2)
            status += f" -> DECOMPRESSED: {final.name}"
        except (OSError, EOFError) as exc:
            status += f" -> DECOMPRESS FAIL: {exc}"
    return status


def main() -> None:
    p = argparse.ArgumentParser(description="Download EUROCONTROL CSV datasets.")
    p.add_argument("--out-dir", type=Path,
                   default=Path(__file__).resolve().parent.parent / "data")
    p.add_argument("--force", action="store_true")
    p.add_argument("--remove-bz2", action="store_true")
    p.add_argument("--delay", type=float, default=0.5)
    args = p.parse_args()

    session = make_session()
    for name, urls in DATASET_URLS.items():
        print(f"\n=== {name} ===")
        for url in urls:
            dest = args.out_dir / name / Path(urlparse(url).path).name
            print(download_file(session, url, dest, args.force, args.remove_bz2))
            time.sleep(args.delay)


if __name__ == "__main__":
    main()