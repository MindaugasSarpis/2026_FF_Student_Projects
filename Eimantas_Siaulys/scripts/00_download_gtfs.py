"""Download the Vilnius GTFS timetable into data/raw/ (skipped if it is already there)."""
import datetime as dt
import hashlib
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute.config import ROOT, load_config  # noqa: E402

cfg = load_config()
url = cfg["gtfs"]["url"]
target = ROOT / cfg["gtfs"]["file"]
if target.exists():
    print(f"Already have {target.name}; delete it to download a fresh copy.")
    sys.exit(0)
try:
    with urllib.request.urlopen(url, timeout=60) as r:
        data = r.read()
except Exception as e:  # no internet, site down, ...
    sys.exit(f"Could not download {url}: {e}\nDownload it in a browser and save it as {cfg['gtfs']['file']}")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_bytes(data)
sha = hashlib.sha256(data).hexdigest()
target.with_suffix(".SOURCE.txt").write_text(
    f"url: {url}\ndownloaded: {dt.datetime.now().isoformat(timespec='seconds')}\n"
    f"bytes: {len(data)}\nsha256: {sha}\n", encoding="utf-8")
print(f"Saved {target.name} ({len(data) / 1e6:.1f} MB, sha256 {sha[:12]}...)")
