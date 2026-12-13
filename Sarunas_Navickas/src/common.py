"""Shared helpers for the EUROCONTROL delay project.

* robust CSV reading (some files mix UTF-8 and cp1252 bytes)
* country / ANSP name -> ISO-3 lookups
* load_all(): turns the raw downloads into one tidy table per metric
  with the columns  ent, name, iso, year, month, num, den
  so that   value = sum(num) / sum(den)   is always a correctly weighted average.

Used by make_map.py, and meant to be reused by the plotting script.
"""
from __future__ import annotations

import calendar
import io
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
RESULTS_DIR = PROJECT_DIR / "results"


# --------------------------------------------------------------------------
# Reading CSV files
# --------------------------------------------------------------------------
def read_text_robust(path: Path) -> str:
    """Decode a file as UTF-8; if that fails, decode line by line
    (UTF-8 first, cp1252 as fallback) so mixed-encoding files still work."""
    raw = Path(path).read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        lines = []
        for line in raw.split(b"\n"):
            try:
                lines.append(line.decode("utf-8"))
            except UnicodeDecodeError:
                lines.append(line.decode("cp1252", errors="replace"))
        return "\n".join(lines).lstrip("\ufeff")


def read_csv_robust(path: Path, wanted) -> pd.DataFrame:
    wanted = set(wanted)
    text = read_text_robust(path)
    return pd.read_csv(
        io.StringIO(text),
        usecols=lambda c: c.strip() in wanted,
        low_memory=False,
    )


def load_dataset(data_dir, folder, required, optional=()):
    """Concatenate every *.csv in data_dir/folder. Returns None if there are none."""
    d = Path(data_dir) / folder
    files = sorted(d.glob("*.csv")) if d.is_dir() else []
    if not files:
        return None
    wanted = set(required) | set(optional)
    frames = []
    for p in files:
        try:
            df = read_csv_robust(p, wanted)
        except pd.errors.EmptyDataError:
            print(f"  [warn] {p.name} is empty, skipped")
            continue
        missing = [c for c in required if c not in df.columns]
        if missing:
            raise ValueError(f"{p.name}: expected columns {missing} not found "
                             f"(found: {list(df.columns)})")
        for c in optional:
            if c not in df.columns:
                df[c] = np.nan
        frames.append(df)
    if not frames:
        return None
    return pd.concat(frames, ignore_index=True)


def _to_num(df: pd.DataFrame, cols) -> None:
    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")


# --------------------------------------------------------------------------
# Name lookups
# --------------------------------------------------------------------------
def _norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(.*?\)", " ", s)          # drop "(UNSCR 1244/99)" etc.
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# normalised state name -> (ISO-3 code, display name)
_STATE_LIST = [
    ("albania", "ALB", "Albania"), ("armenia", "ARM", "Armenia"),
    ("austria", "AUT", "Austria"), ("azerbaijan", "AZE", "Azerbaijan"),
    ("belarus", "BLR", "Belarus"), ("belgium", "BEL", "Belgium"),
    ("bosnia and herzegovina", "BIH", "Bosnia and Herzegovina"),
    ("bosnia herzegovina", "BIH", "Bosnia and Herzegovina"),
    ("bulgaria", "BGR", "Bulgaria"), ("croatia", "HRV", "Croatia"),
    ("cyprus", "CYP", "Cyprus"), ("czech republic", "CZE", "Czechia"),
    ("czechia", "CZE", "Czechia"), ("denmark", "DNK", "Denmark"),
    ("estonia", "EST", "Estonia"), ("faroe islands", "FRO", "Faroe Islands"),
    ("finland", "FIN", "Finland"), ("france", "FRA", "France"),
    ("georgia", "GEO", "Georgia"), ("germany", "DEU", "Germany"),
    ("gibraltar", "GIB", "Gibraltar"), ("greece", "GRC", "Greece"),
    ("hungary", "HUN", "Hungary"), ("iceland", "ISL", "Iceland"),
    ("ireland", "IRL", "Ireland"), ("israel", "ISR", "Israel"),
    ("italy", "ITA", "Italy"), ("kosovo", "XKX", "Kosovo"),
    ("latvia", "LVA", "Latvia"), ("lithuania", "LTU", "Lithuania"),
    ("luxembourg", "LUX", "Luxembourg"), ("malta", "MLT", "Malta"),
    ("moldova", "MDA", "Moldova"), ("moldova republic of", "MDA", "Moldova"),
    ("republic of moldova", "MDA", "Moldova"),
    ("montenegro", "MNE", "Montenegro"), ("netherlands", "NLD", "Netherlands"),
    ("north macedonia", "MKD", "North Macedonia"),
    ("macedonia", "MKD", "North Macedonia"),
    ("norway", "NOR", "Norway"), ("poland", "POL", "Poland"),
    ("portugal", "PRT", "Portugal"), ("romania", "ROU", "Romania"),
    ("russia", "RUS", "Russia"), ("russian federation", "RUS", "Russia"),
    ("serbia", "SRB", "Serbia"), ("slovakia", "SVK", "Slovakia"),
    ("slovenia", "SVN", "Slovenia"), ("spain", "ESP", "Spain"),
    ("sweden", "SWE", "Sweden"), ("switzerland", "CHE", "Switzerland"),
    ("turkey", "TUR", "Turkey"), ("turkiye", "TUR", "Turkey"),
    ("ukraine", "UKR", "Ukraine"), ("united kingdom", "GBR", "United Kingdom"),
    ("uk", "GBR", "United Kingdom"), ("morocco", "MAR", "Morocco"),
    ("tunisia", "TUN", "Tunisia"), ("algeria", "DZA", "Algeria"),
    ("egypt", "EGY", "Egypt"), ("jordan", "JOR", "Jordan"),
    ("lebanon", "LBN", "Lebanon"), ("libya", "LBY", "Libya"),
]
_STATE_MAP = {k: (iso, disp) for k, iso, disp in _STATE_LIST}
ISO3_NAME = {iso: disp for _, iso, disp in _STATE_LIST}

# ANSP (air navigation service provider) -> ISO-3. None = multinational (MUAC).
_ANSP_LIST = [
    ("ana lux", "LUX"), ("ans cr", "CZE"), ("armats", "ARM"),
    ("airnav ireland", "IRL"), ("iaa", "IRL"), ("albcontrol", "ALB"),
    ("austro control", "AUT"), ("avinor", "NOR"), ("bulatsa", "BGR"),
    ("croatia control", "HRV"), ("dcac cyprus", "CYP"), ("dcac", "CYP"),
    ("dfs", "DEU"), ("dhmi", "TUR"), ("dsna", "FRA"), ("eans", "EST"),
    ("enaire", "ESP"), ("enav", "ITA"), ("fintraffic", "FIN"),
    ("ans finland", "FIN"), ("hcaa", "GRC"), ("hungarocontrol", "HUN"),
    ("lfv", "SWE"), ("lgs", "LVA"), ("lps", "SVK"), ("lvnl", "NLD"),
    ("m nav", "MKD"), ("mats", "MLT"), ("moldatsa", "MDA"), ("muac", None),
    ("nats", "GBR"), ("nav portugal", "PRT"), ("naviair", "DNK"),
    ("oro navigacija", "LTU"), ("pansa", "POL"), ("romatsa", "ROU"),
    ("skeyes", "BEL"), ("belgocontrol", "BEL"), ("skyguide", "CHE"),
    ("smatsa", "SRB"), ("slovenia control", "SVN"), ("uksatse", "UKR"),
    ("ukrsatse", "UKR"), ("sakaeronavigatsia", "GEO"), ("azans", "AZE"),
    ("bhansa", "BIH"), ("montecontrol", "MNE"), ("belaeronavigatsia", "BLR"),
    ("kfor", "XKX"), ("ans ca", None),
    ("hasp", "GRC"),                       # Hellenic Aviation Service Provider (Greece)
    ("finavia", "FIN"),                    # Finland (ANS operator before Fintraffic)
    ("isavia", "ISL"), ("avians", "ISL"),  # Iceland (Avians = renamed Isavia ANS)
]
_ANSP_MAP = {k: v for k, v in _ANSP_LIST}

UNMAPPED: dict[str, Counter] = {"state": Counter(), "ansp": Counter()}


def _lookup(name, table, kind):
    key = _norm(name)
    if key in table:
        return table[key]
    for k in sorted(table, key=len, reverse=True):      # longest key first
        if len(k) >= 3 and re.search(rf"\b{re.escape(k)}\b", key):
            return table[k]
    UNMAPPED[kind][str(name)] += 1
    return "__unmapped__"


def state_iso3(name):
    if pd.isna(name):
        return ""
    r = _lookup(name, _STATE_MAP, "state")
    return "" if r == "__unmapped__" else r[0]


def ansp_iso3(name):
    if pd.isna(name):
        return ""
    r = _lookup(name, _ANSP_MAP, "ansp")
    return "" if r in ("__unmapped__", None) else r


# --------------------------------------------------------------------------
# Metric definitions
# --------------------------------------------------------------------------
METRIC_SPECS = [
    dict(id="arr_atfm_flt", short="Arrival ATFM delay / arrival",
         label="Arrival ATFM delay per arriving flight",
         unit="min / flight", basis="arrivals", digits=2, perday=False,
         entity="Airport",
         desc="Minutes of ATFM delay at destination airports (airport_arrival_atfm_delays) "
              "divided by all arrivals (airport_traffic) at the country's monitored airports."),
    dict(id="arr_atfm_dly", short="Arrival ATFM delay / delayed flight",
         label="Arrival ATFM delay per delayed flight",
         unit="min / delayed flight", basis="delayed flights", digits=1, perday=False,
         entity="Airport",
         desc="Arrival ATFM delay minutes divided by the number of flights that actually received "
              "an ATFM delay (FLT_ARR_1_DLY). Independent of traffic size."),
    dict(id="pre_atc", short="ATC pre-departure delay / departure",
         label="ATC pre-departure delay per IFR departure",
         unit="min / departure", basis="IFR departures", digits=2, perday=False,
         entity="Airport",
         desc="DLY_ATC_PRE_2 / FLT_DEP_IFR_2 from atc_pre_departure_delays "
              "(ATC-attributed pre-departure delay, airports with data only)."),
    dict(id="pre_all", short="All-cause pre-departure delay / departure",
         label="All-cause pre-departure delay per IFR departure",
         unit="min / departure", basis="IFR departures", digits=2, perday=False,
         entity="Airport",
         desc="DLY_ALL_PRE_2 / FLT_DEP_IFR_2 from all_pre_departure_delays "
              "(all delay causes; available from 2020)."),
    dict(id="ert", short="En-route ATFM delay / flight",
         label="En-route ATFM delay per flight (by ANSP)",
         unit="min / flight", basis="en-route flights", digits=2, perday=False,
         entity="ANSP",
         desc="DLY_ERT_1 / FLT_ERT_1 from daily_en-route_delays, ANSPs assigned to their home "
              "country (multinational MUAC is in the Europe total only)."),
    dict(id="traffic", short="Traffic (avg. flights / day)",
         label="Traffic: average flights per day (all airports)",
         unit="flights / day", basis="flights", digits=0, perday=True,
         entity="Airport",
         desc="FLT_TOT_1 (arrivals + departures) from airport_traffic, averaged over the "
              "days in the selected period."),
]
SPEC_BY_ID = {s["id"]: s for s in METRIC_SPECS}


# Gaps that are in EUROCONTROL's own files (confirmed by downloading again), as
# {(dataset folder, year): last date present}. No warning is printed while a file ends exactly there;
# a file that ends anywhere else is still reported. Mention these gaps in the README.
KNOWN_GAPS = {
    ("daily_en-route_delays", 2025): "2025-11-30",     # December 2025 missing in the source
}


def check_coverage(df: pd.DataFrame, name: str, sparse: bool = False) -> None:
    """Warn when a completed year looks cut off (truncated download).

    sparse=True for files that only list days with an event (airport_arrival_atfm_delays):
    there, days may legitimately be missing, so only the first/last date is checked."""
    d = pd.to_datetime(df["FLT_DATE"].astype(str).str[:10], errors="coerce")
    t = pd.DataFrame({"y": d.dt.year, "d": d.dt.normalize()}).dropna()
    if t.empty:
        return
    last_year = int(t["y"].max())
    for y, g in t.groupby("y"):
        y = int(y)
        full = 366 if calendar.isleap(y) else 365
        n = g["d"].nunique()
        if sparse:
            cut = g["d"].max() < pd.Timestamp(y, 12, 15) or g["d"].min() > pd.Timestamp(y, 1, 20)
        else:
            cut = n < 0.97 * full
        known = KNOWN_GAPS.get((name, y))
        if known and g["d"].max() == pd.Timestamp(known):
            continue                                        # the documented source gap, nothing new
        if y < last_year and cut:
            print(f"  [WARN] {name} {y}: only {n} of {full} days present "
                  f"({g['d'].min():%Y-%m-%d} to {g['d'].max():%Y-%m-%d}). Delete the file and download "
                  f"it again; if the result is the same, the gap is in the source data "
                  f"(mention it in your README).")


def _clean_apt(apt: pd.DataFrame) -> pd.DataFrame:
    """Arrival-delay file: drop duplicate airport-days (keep the latest ATFM_VERSION)."""
    apt = apt.dropna(subset=["YEAR", "MONTH_NUM", "APT_ICAO"])
    n0 = len(apt)
    apt = (apt.sort_values("ATFM_VERSION", kind="stable", na_position="first")
           .drop_duplicates(["FLT_DATE", "APT_ICAO"], keep="last"))
    if len(apt) < n0:
        print(f"  airport_arrival_atfm_delays: removed {n0 - len(apt)} duplicate rows "
              "(kept the latest ATFM_VERSION)")
    return apt


def _clean_ert(ert: pd.DataFrame):
    """En-route file: keep ANSP rows, drop duplicates, drop ANSP-years without any delay value,
    treat a blank delay on a covered ANSP as 0 minutes."""
    types = ert["ENTITY_TYPE"].astype(str).value_counts()
    ert = ert[ert["ENTITY_TYPE"].astype(str).str.upper().str.startswith("ANSP")]
    found = sorted(ert["ENTITY_TYPE"].astype(str).unique())
    print(f"  en-route entity types in file: { {k: int(v) for k, v in types.items()} }; using: {found}")
    if len(found) > 1:
        print("  [warn] more than one ANSP entity type is used - check for double counting!")
    ert = ert.drop_duplicates(["FLT_DATE", "ENTITY_NAME"], keep="last")
    cov = ert.groupby(["ENTITY_NAME", "YEAR"])["DLY_ERT_1"].transform("count")
    ert = ert[cov > 0].copy()
    ert["DLY_ERT_1"] = ert["DLY_ERT_1"].fillna(0)
    return ert, list(types.index)


def _monthly(df, key, num, den):
    g = df.groupby([key, "YEAR", "MONTH_NUM"], as_index=False)[[num, den]].sum()
    g.columns = ["ent", "year", "month", "num", "den"]
    return g


def load_all(data_dir=DATA_DIR, denominator="monitored"):
    """Return {metric_id: DataFrame[ent, name, iso, year, month, num, den]} plus info dict.

    denominator: 'monitored' -> arrivals only at airports that appear in the ATFM arrival
                 delay files at least once (default; closest to how EUROCONTROL reports it)
                 'all'       -> arrivals at every airport in airport_traffic
    """
    print(f"Reading data from {Path(data_dir).resolve()}")
    out, info = {}, {}
    types_list = []

    # ---- traffic (master list of airports) ---------------------------------
    traffic = load_dataset(
        data_dir, "airport_traffic",
        ["YEAR", "MONTH_NUM", "FLT_DATE", "APT_ICAO", "APT_NAME", "STATE_NAME",
         "FLT_ARR_1", "FLT_TOT_1"])
    if traffic is None:
        raise SystemExit(f"No CSV files in {Path(data_dir) / 'airport_traffic'} - "
                         "run the download script first.")
    check_coverage(traffic, "airport_traffic")
    _to_num(traffic, ["YEAR", "MONTH_NUM", "FLT_ARR_1", "FLT_TOT_1"])
    traffic = traffic.dropna(subset=["YEAR", "MONTH_NUM", "APT_ICAO"])
    n0 = len(traffic)
    traffic = traffic.drop_duplicates(["FLT_DATE", "APT_ICAO"], keep="last")
    if len(traffic) < n0:
        print(f"  airport_traffic: removed {n0 - len(traffic)} duplicate airport-days")
    info["data_until"] = str(traffic["FLT_DATE"].max())[:10]

    master = (traffic.sort_values(["YEAR", "MONTH_NUM"], kind="stable")
              .drop_duplicates("APT_ICAO", keep="last")
              [["APT_ICAO", "APT_NAME", "STATE_NAME"]])

    tm = traffic.groupby(["APT_ICAO", "YEAR", "MONTH_NUM"], as_index=False).agg(
        arr=("FLT_ARR_1", "sum"), tot=("FLT_TOT_1", "sum"))
    days = (traffic.groupby(["YEAR", "MONTH_NUM"])["FLT_DATE"].nunique()
            .rename("days").reset_index())

    # ---- other datasets ------------------------------------------------------
    apt = load_dataset(
        data_dir, "airport_arrival_atfm_delays",
        ["YEAR", "MONTH_NUM", "FLT_DATE", "APT_ICAO", "DLY_APT_ARR_1", "FLT_ARR_1_DLY"],
        optional=["APT_NAME", "STATE_NAME", "ATFM_VERSION"])
    pre_all = load_dataset(
        data_dir, "all_pre_departure_delays",
        ["YEAR", "MONTH_NUM", "FLT_DATE", "APT_ICAO", "FLT_DEP_IFR_2", "DLY_ALL_PRE_2"],
        optional=["APT_NAME", "STATE_NAME"])
    pre_atc = load_dataset(
        data_dir, "atc_pre_departure_delays",
        ["YEAR", "MONTH_NUM", "FLT_DATE", "APT_ICAO", "FLT_DEP_IFR_2", "DLY_ATC_PRE_2"],
        optional=["APT_NAME", "STATE_NAME"])
    ert = load_dataset(
        data_dir, "daily_en-route_delays",
        ["YEAR", "MONTH_NUM", "FLT_DATE", "ENTITY_NAME", "ENTITY_TYPE",
         "FLT_ERT_1", "DLY_ERT_1"])

    for _df, _nm, _sp in ((apt, "airport_arrival_atfm_delays", True),
                          (pre_all, "all_pre_departure_delays", False),
                          (pre_atc, "atc_pre_departure_delays", False),
                          (ert, "daily_en-route_delays", False)):
        if _df is not None:
            check_coverage(_df, _nm, sparse=_sp)

    # airports that are missing from the traffic file (rare): add them to the master list
    extra = [master]
    for df in (apt, pre_all, pre_atc):
        if df is not None:
            extra.append(df[["APT_ICAO", "APT_NAME", "STATE_NAME"]].drop_duplicates("APT_ICAO"))
    master = pd.concat(extra, ignore_index=True).drop_duplicates("APT_ICAO", keep="first")
    master = master.set_index("APT_ICAO")
    master["iso"] = master["STATE_NAME"].map(state_iso3)
    ap_name = master["APT_NAME"].fillna("").to_dict()
    ap_iso = master["iso"].to_dict()

    def finish_airports(g):
        g = g.copy()
        g["name"] = g["ent"].map(ap_name).fillna(g["ent"])
        g["iso"] = g["ent"].map(ap_iso).fillna("")
        return g[["ent", "name", "iso", "year", "month", "num", "den"]]

    # ---- traffic metric --------------------------------------------------------
    t = tm.merge(days, on=["YEAR", "MONTH_NUM"], how="left")
    g = t.rename(columns={"APT_ICAO": "ent", "YEAR": "year", "MONTH_NUM": "month",
                          "tot": "num", "days": "den"})[["ent", "year", "month", "num", "den"]]
    out["traffic"] = finish_airports(g)

    # ---- arrival ATFM delay ------------------------------------------------------
    if apt is not None:
        _to_num(apt, ["YEAR", "MONTH_NUM", "DLY_APT_ARR_1", "FLT_ARR_1_DLY"])
        apt = _clean_apt(apt)
        dm = _monthly(apt, "APT_ICAO", "DLY_APT_ARR_1", "FLT_ARR_1_DLY")
        dm_key = dm.rename(columns={"ent": "APT_ICAO", "year": "YEAR", "month": "MONTH_NUM"})

        # per delayed flight (no traffic file needed)
        out["arr_atfm_dly"] = finish_airports(dm)

        # per arriving flight
        monitored = set(apt["APT_ICAO"].unique())
        m = tm.merge(dm_key[["APT_ICAO", "YEAR", "MONTH_NUM", "num"]],
                     on=["APT_ICAO", "YEAR", "MONTH_NUM"], how="left")
        m["num"] = m["num"].fillna(0)
        lost = dm_key["num"].sum() - m["num"].sum()
        if lost > 0.005 * max(dm_key["num"].sum(), 1):
            print(f"  [warn] {lost:,.0f} min of arrival ATFM delay ({lost / dm_key['num'].sum():.1%}) "
                  "are at airport-months missing from airport_traffic and are ignored "
                  "for the per-arrival metric (often a truncated or missing traffic file - see the "
                  "[WARN] lines above). Largest losses:")
            chk = dm_key.merge(tm[["APT_ICAO", "YEAR", "MONTH_NUM"]],
                               on=["APT_ICAO", "YEAR", "MONTH_NUM"], how="left", indicator=True)
            miss = chk[chk["_merge"] == "left_only"]
            per = miss.groupby("APT_ICAO").agg(minutes=("num", "sum"),
                                               years=("YEAR", lambda y: sorted({int(v) for v in y})))
            in_traffic = set(tm["APT_ICAO"])
            for icao, r in per.sort_values("minutes", ascending=False).head(12).iterrows():
                why = "ICAO code not in airport_traffic at all" if icao not in in_traffic \
                      else "airport_traffic lacks some of its months"
                yrs = r["years"]
                yrs_txt = f"{yrs[0]}-{yrs[-1]}" if len(yrs) > 3 else ",".join(map(str, yrs))
                print(f"      {icao:<6} {str(ap_name.get(icao, '?')):<28} {r['minutes']:>11,.0f} min  "
                      f"years {yrs_txt}  ({why})")
        if denominator == "monitored":
            m = m[m["APT_ICAO"].isin(monitored)]
        g = m.rename(columns={"APT_ICAO": "ent", "YEAR": "year", "MONTH_NUM": "month",
                              "arr": "den"})[["ent", "year", "month", "num", "den"]]
        out["arr_atfm_flt"] = finish_airports(g)
    else:
        print("  [skip] airport_arrival_atfm_delays not found")

    # ---- pre-departure delays ---------------------------------------------------
    for mid, df, dcol in (("pre_all", pre_all, "DLY_ALL_PRE_2"),
                          ("pre_atc", pre_atc, "DLY_ATC_PRE_2")):
        if df is None:
            print(f"  [skip] dataset for '{mid}' not found")
            continue
        _to_num(df, ["YEAR", "MONTH_NUM", "FLT_DEP_IFR_2", dcol])
        df = df.dropna(subset=["YEAR", "MONTH_NUM", "APT_ICAO"])
        df = df.drop_duplicates(["FLT_DATE", "APT_ICAO"], keep="last")
        df = df.dropna(subset=["FLT_DEP_IFR_2", dcol])        # airport not covered that day
        out[mid] = finish_airports(_monthly(df, "APT_ICAO", dcol, "FLT_DEP_IFR_2"))

    # ---- en-route delay (ANSP level) -----------------------------------------------
    if ert is not None:
        _to_num(ert, ["YEAR", "MONTH_NUM", "FLT_ERT_1", "DLY_ERT_1"])
        ert, types_list = _clean_ert(ert)
        g = _monthly(ert, "ENTITY_NAME", "DLY_ERT_1", "FLT_ERT_1")
        g["name"] = g["ent"]
        g["iso"] = g["ent"].map(ansp_iso3)
        out["ert"] = g[["ent", "name", "iso", "year", "month", "num", "den"]]
    else:
        print("  [skip] daily_en-route_delays not found")

    # ---- report unmapped names ---------------------------------------------------
    for kind, label, hint in (("state", "state names", "STATES list (_STATE_LIST)"),
                              ("ansp", "ANSP names", "ANSP list (_ANSP_LIST)")):
        if UNMAPPED[kind]:
            print(f"\n[!] {label} that could not be mapped to a country "
                  f"(add them to the {hint} in common.py):")
            for nm, cnt in UNMAPPED[kind].most_common():
                print(f"      {nm!r}  ({cnt} rows)")

    info["denominator"] = denominator
    info["ert_types"] = types_list if ert is not None else []
    return out, info


# --------------------------------------------------------------------------
# ATFM delay causes
# --------------------------------------------------------------------------
# Standard ATFM delay reason codes (arrival-airport and en-route files have one column each):
#   A accident/incident, C ATC capacity, D de-icing, E equipment (non-ATC), G aerodrome capacity,
#   I industrial action (ATC), M airspace management, N industrial action (non-ATC), O other,
#   P special event, R ATC routeing, S ATC staffing, T equipment (ATC), V environmental issues,
#   W weather, NA not specified.
# ASSUMPTION - EUROCONTROL's dashboards show five groups; the exact code->group table is not in the
# CSV files. This mapping follows the code definitions; check it against the definitions on
# ansperformance.eu and edit here if needed (everything else updates automatically).
CAUSE_CODES = ["A", "C", "D", "E", "G", "I", "M", "N", "O", "P", "R", "S", "T", "V", "W", "NA"]
CAUSE_GROUP = {
    "C": "Capacity/Staffing (ATC)", "S": "Capacity/Staffing (ATC)",
    "G": "Aerodrome capacity",
    "W": "Weather", "D": "Weather",
    "I": "Disruptions (ATC)", "T": "Disruptions (ATC)",
}
OTHER_GROUP = "Other"                       # every code not listed above
GROUP_ORDER = ["Capacity/Staffing (ATC)", "Aerodrome capacity", "Weather", "Disruptions (ATC)", OTHER_GROUP]
GROUP_COLORS = {                            # same colours as the EUROCONTROL daily dashboard
    "Capacity/Staffing (ATC)": "#2b8de8", "Aerodrome capacity": "#93278f", "Weather": "#8fd175",
    "Disruptions (ATC)": "#f05a5a", OTHER_GROUP: "#0a3566",
}


def cause_group_note() -> str:
    parts = []
    for g in GROUP_ORDER:
        codes = [c for c in CAUSE_CODES if CAUSE_GROUP.get(c, OTHER_GROUP) == g]
        parts.append(f"{g}: {','.join(codes)}")
    return "Cause groups (assumed code mapping) - " + "; ".join(parts)


def _group_minutes(df, key, total_col, prefix):
    """Long table [ent, year, month, group, minutes]; codes -> groups; residual -> 'Other'."""
    cols = {c: f"{prefix}_{c}_1" for c in CAUSE_CODES}
    present = {c: col for c, col in cols.items() if col in df.columns}
    _to_num(df, list(present.values()))
    out = pd.DataFrame({key: df[key], "YEAR": df["YEAR"], "MONTH_NUM": df["MONTH_NUM"]})
    for g in GROUP_ORDER:
        use = [col for c, col in present.items() if CAUSE_GROUP.get(c, OTHER_GROUP) == g]
        out[g] = df[use].fillna(0).sum(axis=1) if use else 0.0
    resid = df[total_col].fillna(0) - out[GROUP_ORDER].sum(axis=1)
    if resid.abs().sum() > 0.01 * max(df[total_col].fillna(0).sum(), 1):
        print(f"  [note] {prefix}: cause columns differ from the total by {resid.abs().sum():,.0f} min "
              f"({resid.abs().sum() / df[total_col].sum():.1%}); the difference is added to '{OTHER_GROUP}'")
    out[OTHER_GROUP] = out[OTHER_GROUP] + resid
    g = out.groupby([key, "YEAR", "MONTH_NUM"], as_index=False)[GROUP_ORDER].sum()
    long = g.melt(id_vars=[key, "YEAR", "MONTH_NUM"], var_name="group", value_name="minutes")
    long.columns = ["ent", "year", "month", "group", "minutes"]
    return long


def load_delay_causes(data_dir=DATA_DIR):
    """{'apt': ..., 'ert': ...} long tables [ent, year, month, group, minutes]
    using the same cleaning rules as load_all()."""
    out = {}
    apt_cols = [f"DLY_APT_ARR_{c}_1" for c in CAUSE_CODES]
    apt = load_dataset(data_dir, "airport_arrival_atfm_delays",
                       ["YEAR", "MONTH_NUM", "FLT_DATE", "APT_ICAO", "DLY_APT_ARR_1"],
                       optional=apt_cols + ["ATFM_VERSION"])
    if apt is not None:
        _to_num(apt, ["YEAR", "MONTH_NUM", "DLY_APT_ARR_1"])
        out["apt"] = _group_minutes(_clean_apt(apt), "APT_ICAO", "DLY_APT_ARR_1", "DLY_APT_ARR")
    ert_cols = [f"DLY_ERT_{c}_1" for c in CAUSE_CODES]
    ert = load_dataset(data_dir, "daily_en-route_delays",
                       ["YEAR", "MONTH_NUM", "FLT_DATE", "ENTITY_NAME", "ENTITY_TYPE",
                        "FLT_ERT_1", "DLY_ERT_1"], optional=ert_cols)
    if ert is not None:
        _to_num(ert, ["YEAR", "MONTH_NUM", "FLT_ERT_1", "DLY_ERT_1"])
        ert, _ = _clean_ert(ert)
        out["ert"] = _group_minutes(ert, "ENTITY_NAME", "DLY_ERT_1", "DLY_ERT")
    return out

