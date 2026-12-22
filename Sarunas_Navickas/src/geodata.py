"""Country borders for the map, using Natural Earth's "Ukraine point of view"
(Crimea is part of Ukraine).

Plotly's built-in map uses Natural Earth's default *de facto* borders, which draw
Crimea as Russian. Natural Earth also publishes official point-of-view versions of
the 10 m country file; this module downloads the Ukrainian one (~4.7 MB zip, cached
in data/geo/), reads the shapefile (no extra packages needed), clips it to Europe,
simplifies it and returns a GeoJSON FeatureCollection that make_map.py embeds in the HTML.

If the download is impossible, download the file manually from
    https://www.naturalearthdata.com/downloads/10m-cultural-vectors/
    ("Admin 0 - Countries point-of-views" -> "Download countries (Ukraine POV)")
and put the zip into  data/geo/  (any file name containing 'ukr').
"""
from __future__ import annotations

import struct
import zipfile
from pathlib import Path

import numpy as np

ZIP_NAME = "ne_10m_admin_0_countries_ukr.zip"
POV_URLS = [
    "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_0_countries_ukr.zip",
]
# clip window (lon_min, lat_min, lon_max, lat_max): a bit larger than the visible map
REGION = (-34.0, 22.0, 66.0, 76.0)
SIMPLIFY_TOL = 0.025        # degrees (~2.5 km) - Douglas-Peucker tolerance
MIN_SIZE = 0.04             # drop islets whose bounding box is smaller than this (degrees)
CODE_FIX = {"KOS": "XKX"}   # Natural Earth's code for Kosovo -> the code used in common.py


# --------------------------------------------------------------------------
# getting the file
# --------------------------------------------------------------------------
def ensure_zip(geo_dir: Path) -> Path | None:
    geo_dir = Path(geo_dir)
    geo_dir.mkdir(parents=True, exist_ok=True)
    target = geo_dir / ZIP_NAME
    if target.exists() and zipfile.is_zipfile(target):
        return target
    for p in sorted(geo_dir.glob("*ukr*.zip")):          # manually placed file
        if zipfile.is_zipfile(p):
            return p
    import requests
    for url in POV_URLS:
        try:
            print(f"  downloading Ukraine-POV borders from {url} ...")
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (StudentDataAnalysisProject/1.0)"},
                             timeout=(10, 180))
            r.raise_for_status()
            tmp = target.with_name(target.name + ".part")
            tmp.write_bytes(r.content)
            if not zipfile.is_zipfile(tmp):
                tmp.unlink(missing_ok=True)
                raise ValueError("downloaded file is not a zip archive")
            tmp.replace(target)
            return target
        except Exception as exc:                          # noqa: BLE001 - report and try next
            print(f"  [warn] download failed: {exc}")
    return None


# --------------------------------------------------------------------------
# minimal shapefile reader (polygons only)
# --------------------------------------------------------------------------
def parse_dbf(b: bytes) -> list:
    nrec = struct.unpack_from("<I", b, 4)[0]
    hlen, rlen = struct.unpack_from("<HH", b, 8)
    fields, off = [], 32
    while b[off] != 0x0D:
        name = b[off:off + 11].split(b"\0")[0].decode("ascii", "ignore")
        fields.append((name, b[off + 16]))
        off += 32
    recs, pos = [], hlen
    for _ in range(nrec):
        rec = b[pos:pos + rlen]
        pos += rlen
        if rec[:1] == b"*":                               # deleted record, keep alignment
            recs.append(None)
            continue
        row, o = {}, 1
        for name, flen in fields:
            raw = rec[o:o + flen]
            o += flen
            try:
                row[name] = raw.decode("utf-8").strip()
            except UnicodeDecodeError:
                row[name] = raw.decode("cp1252", errors="replace").strip()
        recs.append(row)
    return recs


def parse_shp(b: bytes) -> list:
    """Return, per record, a list of rings (arrays of x,y) or None for null shapes."""
    shapes, pos, n = [], 100, len(b)
    while pos + 8 <= n:
        _, clen = struct.unpack_from(">ii", b, pos)
        pos += 8
        end = pos + clen * 2
        stype = struct.unpack_from("<i", b, pos)[0]
        if stype in (5, 15, 25):                          # Polygon, PolygonZ, PolygonM
            nparts, npts = struct.unpack_from("<ii", b, pos + 36)
            parts = struct.unpack_from(f"<{nparts}i", b, pos + 44)
            pts = np.frombuffer(b, dtype="<f8", count=2 * npts,
                                offset=pos + 44 + 4 * nparts).reshape(-1, 2)
            rings = []
            for i, s0 in enumerate(parts):
                s1 = parts[i + 1] if i + 1 < nparts else npts
                rings.append(pts[s0:s1].copy())
            shapes.append(rings)
        else:
            shapes.append(None)
        pos = end
    return shapes


# --------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------
def _signed_area(r: np.ndarray) -> float:
    x, y = r[:, 0], r[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def _clip_ring(pts: np.ndarray, win) -> np.ndarray:
    """Sutherland-Hodgman clipping of an open ring against an axis-aligned window."""
    xmin, ymin, xmax, ymax = win
    P = [tuple(p) for p in pts]

    def run(P, inside, inter):
        if not P:
            return P
        out, prev = [], P[-1]
        for cur in P:
            if inside(cur):
                if not inside(prev):
                    out.append(inter(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(inter(prev, cur))
            prev = cur
        return out

    def ix(x0):
        return lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]))

    def iy(y0):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / (b[1] - a[1]), y0)

    P = run(P, lambda p: p[0] >= xmin, ix(xmin))
    P = run(P, lambda p: p[0] <= xmax, ix(xmax))
    P = run(P, lambda p: p[1] >= ymin, iy(ymin))
    P = run(P, lambda p: p[1] <= ymax, iy(ymax))
    return np.array(P, dtype=float).reshape(-1, 2)


def _dp(pts: np.ndarray, tol: float) -> np.ndarray:
    n = len(pts)
    keep = np.zeros(n, bool)
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, b = pts[i], pts[j]
        seg = pts[i + 1:j]
        dx, dy = b - a
        L = np.hypot(dx, dy)
        if L == 0:
            dist = np.hypot(seg[:, 0] - a[0], seg[:, 1] - a[1])
        else:
            dist = np.abs(dx * (seg[:, 1] - a[1]) - dy * (seg[:, 0] - a[0])) / L
        m = int(dist.argmax())
        if dist[m] > tol:
            k = i + 1 + m
            keep[k] = True
            stack.append((i, k))
            stack.append((k, j))
    return pts[keep]


def _simplify_ring(pts: np.ndarray, tol: float) -> np.ndarray:
    if len(pts) <= 4:
        return pts
    d = np.hypot(pts[:, 0] - pts[0, 0], pts[:, 1] - pts[0, 1])
    k = int(d.argmax())
    a = _dp(pts[:k + 1], tol)
    b = _dp(np.vstack([pts[k:], pts[:1]]), tol)
    return np.vstack([a[:-1], b[:-1]])


def _inside(pt, ring: np.ndarray) -> bool:
    x, y = pt
    xs, ys = ring[:, 0], ring[:, 1]
    xs2, ys2 = np.roll(xs, -1), np.roll(ys, -1)
    cond = (ys > y) != (ys2 > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        xint = (xs2 - xs) * (y - ys) / (ys2 - ys) + xs
    return bool(np.count_nonzero(cond & (x < xint)) % 2)


def _process_ring(ring: np.ndarray, win, tol: float):
    pts = ring[:-1] if np.allclose(ring[0], ring[-1]) else ring
    if len(pts) < 3:
        return None
    x0, y0 = pts.min(axis=0)
    x1, y1 = pts.max(axis=0)
    if x1 < win[0] or x0 > win[2] or y1 < win[1] or y0 > win[3]:
        return None                                        # entirely outside the map region
    if x0 < win[0] or x1 > win[2] or y0 < win[1] or y1 > win[3]:
        pts = _clip_ring(pts, win)
        if len(pts) < 3:
            return None
    pts = _simplify_ring(pts, tol)
    pts = np.round(pts, 3)
    keep = np.ones(len(pts), bool)
    keep[1:] = np.any(pts[1:] != pts[:-1], axis=1)         # drop repeated points
    pts = pts[keep]
    if len(pts) < 3 or abs(_signed_area(pts)) < 1e-9:
        return None
    return pts


def _feature_polygons(rings, win, tol):
    """Group rings into polygons: clockwise = exterior (ESRI), counter-clockwise = hole."""
    exteriors, holes = [], []
    for r in rings:
        orient = _signed_area(r)
        p = _process_ring(r, win, tol)
        if p is None:
            continue
        if orient < 0:                                     # exterior
            if (p[:, 0].max() - p[:, 0].min() < MIN_SIZE and p[:, 1].max() - p[:, 1].min() < MIN_SIZE):
                continue
            exteriors.append(p)
        else:
            holes.append(p)
    polys = [[e] for e in exteriors]
    for h in holes:
        for poly in polys:
            if _inside(h[0], poly[0]):
                poly.append(h)
                break
    return polys


def _close(ring: np.ndarray) -> list:
    pts = ring.tolist()
    pts.append(pts[0])
    return pts


# --------------------------------------------------------------------------
# public function
# --------------------------------------------------------------------------
def load_europe_geojson(geo_dir, region=REGION, tol=SIMPLIFY_TOL):
    """Return a GeoJSON FeatureCollection (feature id = ISO-3 code) or None."""
    zp = ensure_zip(geo_dir)
    if zp is None:
        print("  [warn] Ukraine-POV borders not available -> using Plotly's built-in map "
              "(Crimea will be drawn as Russia). See the note at the top of geodata.py.")
        return None
    with zipfile.ZipFile(zp) as z:
        names = {Path(n).suffix.lower(): n for n in z.namelist() if not n.endswith("/")}
        shapes = parse_shp(z.read(names[".shp"]))
        recs = parse_dbf(z.read(names[".dbf"]))
    feats, by_id, n_pts = [], {}, 0
    for rings, rec in zip(shapes, recs):
        if rings is None or rec is None:
            continue
        code = (rec.get("ADM0_A3") or rec.get("ISO_A3") or "").strip()
        if not code or code == "-99":
            continue
        code = CODE_FIX.get(code, code)
        name = rec.get("NAME") or rec.get("ADMIN") or code
        polys = _feature_polygons(rings, region, tol)
        if not polys:
            continue
        coords = [[_close(r) for r in poly] for poly in polys]
        n_pts += sum(len(r) for poly in coords for r in poly)
        if code in by_id:                                  # duplicate id: merge geometry
            by_id[code]["geometry"]["coordinates"].extend(coords)
            continue
        f = {"type": "Feature", "id": code, "properties": {"name": name},
             "geometry": {"type": "MultiPolygon", "coordinates": coords}}
        by_id[code] = f
        feats.append(f)
    fc = {"type": "FeatureCollection", "features": feats}

    # sanity check: central Crimea (34.0 E, 45.0 N) must belong to Ukraine in this file
    ukr = by_id.get("UKR")
    ok = bool(ukr) and any(_inside((34.0, 45.0), np.array(poly[0]))
                           for poly in ukr["geometry"]["coordinates"])
    print(f"  borders: {len(feats)} features, {n_pts:,} points from {zp.name}; "
          f"Crimea is part of Ukraine: {'yes' if ok else 'NO - wrong file?'}")
    if not ok:
        print("  [warn] this file does not show Crimea as Ukrainian - use the 'Ukraine POV' download.")
    return fc
