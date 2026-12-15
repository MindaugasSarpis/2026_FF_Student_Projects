"""Download the Vilnius GTFS timetable into data/raw/ (skipped if it is already there)."""
import datetime as dt
import hashlib
import sys
import urllib.request
from pathlib import Path

#so that python finds our own code in the src folder
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute.config import ROOT, load_config  # noqa: E402

cfg = load_config()
url = cfg["gtfs"]["url"]
target = ROOT / cfg["gtfs"]["file"]
if target.exists():
    print("Already have {}; delete it to download a fresh copy.".format(target.name))
    sys.exit(0)
try:
    with urllib.request.urlopen(url, timeout=60) as r:
        data = r.read()
except Exception as e:  #no internet, site down, ...
    sys.exit("Could not download {}: {}\nDownload it in a browser and save it as {}".format(
        url, e, cfg["gtfs"]["file"]))
target.parent.mkdir(parents=True, exist_ok=True)
target.write_bytes(data)
#sha256 = fingerprint of the file, so anyone can check they have exactly the same timetable
sha = hashlib.sha256(data).hexdigest()
now = dt.datetime.now().isoformat(timespec="seconds")
with open(target.with_suffix(".SOURCE.txt"), "w", encoding="utf-8") as f:
    f.write("url: {}\ndownloaded: {}\nbytes: {}\nsha256: {}\n".format(url, now, len(data), sha))
print("Saved {} ({:.1f} MB, sha256 {}...)".format(target.name, len(data) / 1e6, sha[:12]))
