#!/usr/bin/env python3
"""The sea's salinity at every spot, for the phones (docs/formatos.md, "La salinidad del mar").

The phones ask nothing of Copernicus or of GloFAS: this reads them once for every spot and leaves one file per zone,
so a phone makes one request a zone a day, and one more, once, for the sessions of before.

- The salinity is Copernicus Marine's GLO12 (GLOBAL_ANALYSISFORECAST_PHY_001_024: hourly, 1/12 degree, the surface,
  from 1/6/2022 to some ten days ahead, a new day every day at ~03:40 UTC) at the spot's sea cell, read from the ARCO
  stores (zarr, no account; numcodecs for the blosc) in blocks of 16 x 16 cells and 134 days: some 400 blocks for all the
  spots, ~2 minutes. GLORYS (GLOBAL_MULTIYEAR_PHY_001_030, the reanalysis, from 1993) for before. The days round
  today go by the hour, which moves with the tide at the mouths.
- What is normal is GLORYS' monthly means of 30 years (the last 30 it has whole, 1996-2025 in 2026) in the same cell,
  moved onto GLO12 by what GLO12 gives more or less than GLORYS over the months both have (the two models differ most
  in estuaries): the mean and the 10th, 25th, 75th and 90th percentiles.
- The fresh water: salinidad/bocas.json (tools/agua_dulce.py) says which spots have a river mouth near and where to
  ask GloFAS (Open-Meteo Flood, river_discharge) for its flow, which goes as so many times its normal (the mean of
  that month in 2016-2025, from the same API).
- The versions of Copernicus' datasets (`_202406`) are in their names; the newest of each is found in their STAC
  catalog every run, so a new one needs nothing by hand. A new GLO12 redoes the history and the shift.

Nothing is committed (no queue of data-commit): everything is in two releases.

- "salinidad", every day (--dia): <ZONA>.json, each spot by the hour from ten days before today to ten after, by the
  day the thirty before that, what is normal each month, its mouth and the mouth's flow.
- "salinidad-historia", every month (--historia): <ZONA>.json, each spot by the day from 2010 to the end of last month;
  estado.json, what the others are made from (each spot's cell, the shift, what is normal, the mouths' normal flow,
  the versions); caudal.json, each mouth's flow by the day from 2016.

--normal (every day: it reads only Copernicus' catalog when nothing changed) adds to estado.json the spots it lacks
and redoes it when GLORYS has a new whole year or a version changed. --caudal N fills the mouths' flow of before with what is left of N calls of
Open-Meteo's free API (10,000 a day) in the run, the day's flow counted, as era5.yml does: some 285 a mouth, 259
mouths, about eleven days the first time. The Action is viento.yml's second job, every day at 05:07 UTC.

    python3 tools/salinidad.py [--normal] [--dia] [--historia] [--caudal N] [--upload] [--zonas Z ...] [--hoy AAAA-MM-DD]

Needs numpy and numcodecs (pip install numpy numcodecs).
"""
import argparse
import concurrent.futures as cf
import datetime
import glob
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import warnings

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import openmeteo  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache", "salinidad")
UA = {"User-Agent": "surf-dawn-data (github.com/scgm11/surf-dawn-data)"}
STAC = "https://stac.marine.copernicus.eu/metadata/%s/%s"
GLO12 = "GLOBAL_ANALYSISFORECAST_PHY_001_024"
GLORYS = "GLOBAL_MULTIYEAR_PHY_001_030"
DATASETS = {                                     # key: product, the dataset's name with its version as (\d{6})
    "hora": (GLO12, r"cmems_mod_glo_phy_anfc_0\.083deg_PT1H-m_(\d{6})"),
    "dia": (GLO12, r"cmems_mod_glo_phy-so_anfc_0\.083deg_P1D-m_(\d{6})"),
    "mes": (GLO12, r"cmems_mod_glo_phy-so_anfc_0\.083deg_P1M-m_(\d{6})"),
    "glorys_dia": (GLORYS, r"cmems_mod_glo_phy_my_0\.083deg_P1D-m_(\d{6})"),
    "glorys_mes": (GLORYS, r"cmems_mod_glo_phy_my_0\.083deg_P1M-m_(\d{6})"),
}
RELEASE = "salinidad"
REPO = os.environ.get("GITHUB_REPOSITORY", "scgm11/surf-dawn-data")
PUBLIC = "https://github.com/%s/releases/download/%s/%s"
HISTORY = "salinidad-historia"
SR = 35.16504 / 35                               # g/kg a unit of practical salinity (Copernicus gives PSU)
YEARS = 30                                       # what is normal: the last 30 whole years of GLORYS
LEAST_YEARS = 20                                 # a month with fewer has no normal
LEAST_COMMON = 24                                # months of GLO12 and GLORYS together for the shift
STEPS_KM = (0, 5, 10, 15, 20, 30)                # from the spot seawards, until a cell is sea
AROUND = ((30, 60, 90), (120, 150, 180))         # then at each of those the other ways: aside, then behind
HOURS_BEFORE, HOURS_AFTER = 240, 240             # the day file by the hour: ten days before today's 00 UTC, ten after
DAYS_BEFORE = 30                                 # and by the day the thirty before that
HISTORY_FROM = datetime.date(2010, 1, 1)
GLO12_FROM = datetime.date(2022, 6, 1)           # GLO12's first day: the history before is GLORYS, shifted
FLOW = "https://flood-api.open-meteo.com/v1/flood"
FLOW_FROM = datetime.date(2016, 1, 1)            # the mouths' flow of before, and their normal (2016-2025)
FLOW_NORMAL = (2016, 2025)
FLOW_BATCH = 50                                  # places a request of the day's flow
MAX_REQUEST = 500                                # calls a request at most (the free API: 600 a minute)
PACE = 0.8                                       # s a call: under 4,500 an hour (the free API's 5,000), as era5.yml
DAILY_FLOW_CALLS = 1500                          # what --dia keeps of the day's calls for the day's flow
CALLS = {"n": 0.0}                               # Open-Meteo calls of this run (--caudal is the run's)
EXTEND_CALLS = 1000                              # the history's month of flow: some 570 (259 mouths, 31 days)
THREADS = 8


# ---------------------------------------------------------------------------------------------------------- the net

def get(url, tries=5, timeout=120):
    """The bytes at url; None for a 404 (a block of land: ARCO leaves it out)."""
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if k == tries - 1:
                raise
        except Exception:
            if k == tries - 1:
                raise
        time.sleep(1 + 2 * k)


def gh(*args, check=True):
    return subprocess.run(["gh", *args], check=check, capture_output=True, text=True)


WRITES = []                                      # when each write to a release went


def pace_writes(n):
    """Waits until n more writes fit in GitHub's secondary limits (content-creating requests: 80 a minute, 500 an
    hour; a file pisado is two, the old one's delete and the upload: 434 for the day's files, as many for the
    history)."""
    while True:
        now = time.time()
        WRITES[:] = [t for t in WRITES if now - t < 3600]
        if sum(1 for t in WRITES if now - t < 60) + n <= 70 and len(WRITES) + n <= 450:
            WRITES.extend([now] * n)
            return
        time.sleep(5)


# -------------------------------------------------------------------------------------------- Copernicus' ARCO stores

def newest(key):
    """The newest version of a dataset (its name and its ARCO store for series), from the product's STAC catalog."""
    product, pattern = DATASETS[key]
    cat = json.loads(get(STAC % (product, "product.stac.json")))
    found = []
    for link in cat.get("links", []):
        m = re.match(r"^(%s)/dataset\.stac\.json$" % pattern, link.get("href", ""))
        if m and link.get("rel") == "item":
            found.append((m.group(2), m.group(1)))
    if not found:
        raise RuntimeError("Copernicus no tiene %s en %s" % (pattern, product))
    version, name = max(found)
    item = json.loads(get(STAC % (product, "%s/dataset.stac.json" % name)))
    href = item["assets"]["geoChunked"]["href"]                    # long in time, small in space: one cell's series
    return {"name": name, "version": version, "href": href}


class Store:
    """One ARCO store of `so` (sea water salinity): its grid, its times and its blocks."""

    def __init__(self, ds):
        self.ds = ds
        self.href = ds["href"]
        self.meta = json.loads(get(self.href + "/.zmetadata"))["metadata"]
        self.za = self.meta["so/.zarray"]
        self.at = self.meta["so/.zattrs"]
        dims = self.at["_ARRAY_DIMENSIONS"]
        assert dims == ["time", "elevation", "latitude", "longitude"], dims
        import numcodecs
        self.codec = numcodecs.get_codec(self.za["compressor"])
        self.lat = self.coord("latitude")
        self.lon = self.coord("longitude")
        elev = self.coord("elevation")
        self.e = int(np.argmin(np.abs(elev)))                      # the surface
        self.times = self.datetimes()
        self.ct, self.ce, self.cy, self.cx = self.za["chunks"]

    def coord(self, name):
        za = self.meta[name + "/.zarray"]
        import numcodecs
        codec = numcodecs.get_codec(za["compressor"]) if za["compressor"] else None
        n = math.ceil(za["shape"][0] / za["chunks"][0])
        parts = []
        for i in range(n):
            raw = get("%s/%s/%d" % (self.href, name, i))
            parts.append(np.frombuffer(codec.decode(raw) if codec else raw, dtype=za["dtype"]))
        return np.concatenate(parts)[:za["shape"][0]].astype("f8")

    def datetimes(self):
        t = self.coord("time")
        unit, since = self.meta["time/.zattrs"]["units"].split(" since ")
        t0 = datetime.datetime.fromisoformat(since.strip().replace(" ", "T").split("+")[0].rstrip("Z"))
        step = {"hours": 3600, "days": 86400, "seconds": 1, "minutes": 60}[unit]
        return [t0 + datetime.timedelta(seconds=float(x) * step) for x in t]

    def index(self, lat, lon):
        """The grid's (row, column) nearest to (lat, lon)."""
        return int(np.argmin(np.abs(self.lat - lat))), int(np.argmin(np.abs(self.lon - lon)))

    def block(self, t, by, bx):
        """Block (t, by, bx) at the surface, PSU as float with NaN for land; None if ARCO has none (all land)."""
        raw = get("%s/so/%d.%d.%d.%d" % (self.href, t, self.e // self.ce, by, bx))
        if raw is None:
            return None
        a = np.frombuffer(self.codec.decode(raw), dtype=self.za["dtype"]).reshape(self.za["chunks"])[:, self.e % self.ce]
        v = a.astype("f8")
        fill = self.za.get("fill_value")
        if "scale_factor" in self.at:
            bad = a == fill if fill is not None else np.zeros(a.shape, bool)
            v = v * self.at["scale_factor"] + self.at.get("add_offset", 0.0)
            v[bad] = np.nan
        v[~np.isfinite(v) | (np.abs(v) > 100)] = np.nan
        return v

    def series(self, cells, t_from=0, t_to=None, label=""):
        """{(row, col): PSU from time index t_from to t_to (excluded)} for every cell, by blocks, 8 at a time."""
        t_to = len(self.times) if t_to is None else t_to
        tiles = {}
        for c in cells:
            tiles.setdefault((c[0] // self.cy, c[1] // self.cx), []).append(c)
        jobs = [(t, by, bx) for (by, bx) in tiles for t in range(t_from // self.ct, (t_to - 1) // self.ct + 1)]
        out = {c: np.full(t_to - t_from, np.nan) for c in cells}
        t0 = time.time()

        def one(job):
            return job, self.block(*job)

        done = 0
        with cf.ThreadPoolExecutor(THREADS) as ex:
            for (t, by, bx), v in ex.map(one, jobs):
                done += 1
                if v is None:
                    continue
                a, b = t * self.ct, t * self.ct + self.ct              # the block's times
                lo, hi = max(a, t_from), min(b, t_to)
                for c in tiles[(by, bx)]:
                    out[c][lo - t_from:hi - t_from] = v[lo - a:hi - a, c[0] % self.cy, c[1] % self.cx]
                if done % 200 == 0:
                    print("  %s %d/%d bloques, %.0f s" % (label, done, len(jobs), time.time() - t0), flush=True)
        print("  %s %d bloques en %.0f s" % (label, len(jobs), time.time() - t0), flush=True)
        return out

    def sea(self, cells):
        """The cells that are sea in the store's last block of time (finite there)."""
        last = len(self.times) - 1
        s = self.series(cells, last, last + 1, "mar")
        return {c for c, v in s.items() if np.isfinite(v[0])}


# ------------------------------------------------------------------------------------------------------- the spots

def spots(zones=None):
    """[(zone, name, lat, lon, facing, wave point or None)] of spots/r/."""
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "spots", "r", "*.json"))):
        d = json.load(open(f))
        if zones and d["id"] not in zones:
            continue
        for s in d["s"]:
            wave = (s[5], s[6]) if len(s) >= 7 and s[5] is not None else None
            out.append((d["id"], s[0], s[1], s[2], s[3], wave))
    return out


def candidates(spot):
    """Where to look for the spot's sea, in order: its wave point, then from the spot seawards every STEPS_KM, then
    at each of those distances the other ways round (AROUND), for a coast that runs the way the spot looks: all
    aside before any behind, which can be another bay."""
    zone, name, lat, lon, facing, wave = spot
    out = [wave] if wave else []

    def at(km, deg):
        a = math.radians(deg)
        return lat + km / 111.0 * math.cos(a), lon + km / (111.0 * math.cos(math.radians(lat))) * math.sin(a)

    f = facing or 0
    out += [at(km, f) for km in STEPS_KM]
    for ways in AROUND:
        out += [at(km, f + d * s) for km in STEPS_KM[1:] for d in ways for s in ((1,) if d == 180 else (1, -1))]
    return out


def mouths():
    return json.load(open(os.path.join(ROOT, "salinidad", "bocas.json")))["z"]


def flow_key(m):
    return "%.5f,%.5f" % (m[3], m[4])


# ------------------------------------------------------------------------------------------------- the releases

def ensure(release, title, notes):
    if gh("release", "view", release, check=False).returncode != 0:
        gh("release", "create", release, "--prerelease", "--title", title, "--notes", notes)


def download(release, name, upload):
    """An asset of a release, decoded, or None; without --upload, the local copy. From its public address, as the
    phones read it: no call to GitHub's API, whose GITHUB_TOKEN has 1,000 an hour (the history's 217 files and the
    uploads would spend them)."""
    if not upload:
        p = os.path.join(CACHE, release, name)
        return json.load(open(p)) if os.path.exists(p) else None
    b = get(PUBLIC % (REPO, release, name))
    return json.loads(b) if b else None


def save(release, files, upload):
    """{name: object} as JSON in the release (pisando), 10 a call, paced (pace_writes); without --upload, only in
    CACHE/release."""
    d = os.path.join(CACHE, release)
    os.makedirs(d, exist_ok=True)
    paths = []
    for name, obj in files.items():
        p = os.path.join(d, name)
        with open(p, "w") as f:
            json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
        paths.append(p)
    if upload:
        for i in range(0, len(paths), 10):
            for wait in (60, 180, 300, None):                     # GitHub fails a batch now and then
                pace_writes(2 * len(paths[i:i + 10]))
                r = gh("release", "upload", release, *paths[i:i + 10], "--clobber", check=False)
                if r.returncode == 0:
                    break
                print("  subir: %s" % (r.stderr.strip() or r.returncode), flush=True)
                if wait is None:
                    raise RuntimeError("no se pudo subir a %s" % release)
                time.sleep(wait)
    print("  %s: %d archivos, %.1f MB" % (release, len(paths), sum(os.path.getsize(p) for p in paths) / 1e6), flush=True)


def epoch(d):
    """A date's 00 UTC as epoch seconds (the files say their days so)."""
    return int(datetime.datetime(d.year, d.month, d.day, tzinfo=datetime.timezone.utc).timestamp())


def tenths(v):
    """g/kg (from PSU) in tenths, as ints; None for NaN."""
    return [None if not np.isfinite(x) else int(round(x * SR * 10)) for x in v]


# ------------------------------------------------------------------------------------------- what is normal: estado

def normal(state, zones, force=False):
    """estado.json's spots: each one's cell, the shift of GLORYS onto GLO12 and what is normal each month; redone
    whole when a version changed or GLORYS has a new whole year, else only for the spots it lacks. Whether it changed."""
    mes, gmes = newest("mes"), newest("glorys_mes")
    old = state.get("src", {})
    gm = Store(gmes)
    months = [(t.year, t.month) for t in gm.times]
    whole = [y for y in sorted({y for y, _ in months}) if all((y, m) in months for m in range(1, 13))]
    window = [whole[-1] - YEARS + 1, whole[-1]]
    src = {"glo12": mes["version"], "glorys": gmes["version"], "ventana": window}
    redo = force or old.get("glo12") != src["glo12"] or old.get("glorys") != src["glorys"] or old.get("ventana") != window
    have = state.get("s", {}) if not redo else {}
    todo = [s for s in spots(zones) if "%s/%s" % (s[0], s[1]) not in have]
    if not todo and not redo:
        print("lo normal: nada que hacer (%s)" % json.dumps(src))
        return False
    print("lo normal: %d picos, %s" % (len(todo), json.dumps(src)), flush=True)
    an = Store(mes)
    if len(an.lat) != len(gm.lat) or len(an.lon) != len(gm.lon) or abs(an.lat[0] - gm.lat[0]) > 1e-3:
        raise RuntimeError("GLO12 y GLORYS ya no tienen la misma grilla")
    cand = {s: [gm.index(*p) for p in candidates(s)] for s in todo}
    allc = sorted({c for cs in cand.values() for c in cs})
    sea = gm.sea(allc) & an.sea(allc)
    cell = {}
    for s, cs in cand.items():
        for c in cs:
            if c in sea:
                cell[s] = c
                break
    cells = sorted(set(cell.values()))
    my = gm.series(cells, label="GLORYS por mes")
    g12 = an.series(cells, label="GLO12 por mes")
    gi = {(t.year, t.month): i for i, t in enumerate(gm.times)}
    out = dict(have)
    for s in todo:
        key = "%s/%s" % (s[0], s[1])
        c = cell.get(s)
        if c is None:
            continue
        a, b = my[c], g12[c]
        both = [(b[i] - a[gi[(t.year, t.month)]]) for i, t in enumerate(an.times)
                if (t.year, t.month) in gi and np.isfinite(b[i]) and np.isfinite(a[gi[(t.year, t.month)]])]
        if len(both) < LEAST_COMMON:
            continue
        off = float(np.mean(both))
        per = []
        for m in range(1, 13):
            v = np.array([a[gi[(y, m)]] for y in range(window[0], window[1] + 1) if (y, m) in gi])
            v = v[np.isfinite(v)] + off
            if len(v) < LEAST_YEARS:
                per = None
                break
            per.append([round(float(x) * SR, 2) for x in [v.mean()] + [np.percentile(v, p) for p in (10, 25, 75, 90)]])
        if per:
            out[key] = {"c": [round(float(gm.lat[c[0]]), 4), round(float(gm.lon[c[1]]), 4)], "o": round(off, 3), "n": per}
    state["s"] = out
    state["src"] = src
    print("lo normal: %d picos con su normal (%d sin mar o sin serie)" % (
        sum(1 for s in todo if "%s/%s" % (s[0], s[1]) in out), sum(1 for s in todo if "%s/%s" % (s[0], s[1]) not in out)))
    return True


# --------------------------------------------------------------------------------------------- the mouths' flow

def flow(places, start, end, calls, order=None):
    """{key: [m3/s by day from start to end]} of GloFAS at places {key: (lat, lon)}, and the calls it cost
    (openmeteo.call_weight): up to FLOW_BATCH places a request and MAX_REQUEST calls, PACE s a call between them."""
    out, spent = {}, 0.0
    keys = order or sorted(places)
    days = (end - start).days + 1
    per = openmeteo.call_weight(1, 1, days)
    i = 0
    ready = 0.0                                                   # when the next request may go
    while i < len(keys):
        n = min(FLOW_BATCH, len(keys) - i, int((calls - spent) // per), max(1, int(MAX_REQUEST // per)))
        if n < 1:
            break
        part = keys[i:i + n]
        i += n
        w = openmeteo.call_weight(len(part), 1, days)
        time.sleep(max(0.0, ready - time.time()))
        ready = time.time() + w * PACE
        params = {"latitude": ",".join("%.5f" % places[k][0] for k in part),
                  "longitude": ",".join("%.5f" % places[k][1] for k in part),
                  "daily": "river_discharge", "start_date": start.isoformat(), "end_date": end.isoformat()}
        try:
            res = openmeteo.get_json(params, url=FLOW)
        except Exception as e:                                    # the day's calls are over: the rest tomorrow
            print("  caudal: %s" % e)
            break
        spent += w
        CALLS["n"] += w
        for k, r in zip(part, res if isinstance(res, list) else []):
            q = (r.get("daily") or {}).get("river_discharge")
            if q and len(q) == days:
                out[k] = [None if x is None else round(float(x), 2) for x in q]
    return out, spent


def flow_normal(series, q0):
    """The mean of each month in FLOW_NORMAL of a series by day from q0; None if a month has too few days."""
    acc = [[] for _ in range(12)]
    for i, q in enumerate(series):
        d = q0 + datetime.timedelta(days=i)
        if FLOW_NORMAL[0] <= d.year <= FLOW_NORMAL[1] and q is not None:
            acc[d.month - 1].append(q)
    if any(len(a) < 100 for a in acc):
        return None
    return [round(float(np.mean(a)), 2) for a in acc]


def backfill_flow(state, kept, budget, zones=None):
    """Fills the mouths' flow from FLOW_FROM to the end of last month (caudal.json) and their normal (estado.json's
    "q"), as many mouths as `budget` calls allow: Uruguay's first (the factory zones), then by zone. Whether it changed."""
    places = {}
    for zone, v in sorted(mouths().items(), key=lambda kv: (not kv[0].startswith("UY-"), kv[0])):
        if zones and zone not in zones:
            continue
        for name, m in v.items():
            if m[3] is not None:
                places.setdefault(flow_key(m), (m[3], m[4]))
    todo = {k: p for k, p in places.items() if k not in kept}
    if not todo or budget <= 0:
        return False
    today = datetime.date.today()
    end = today.replace(day=1) - datetime.timedelta(days=1)
    got, spent = flow(todo, FLOW_FROM, end, budget, order=list(todo))
    for k, series in got.items():
        kept[k] = {"q0": FLOW_FROM.isoformat(), "d": series}
        n = flow_normal(series, FLOW_FROM)
        if n:
            state.setdefault("q", {})[k] = n
    print("caudal de antes: %d de %d bocas (%.0f llamadas); faltan %d" % (len(got), len(todo), spent, len(todo) - len(got)))
    return bool(got)


def ratios(series, q0, start, days, normals):
    """Tenths of times the month's normal, by day from `start` for `days`, of a series by day from q0."""
    out = []
    for i in range(days):
        d = start + datetime.timedelta(days=i)
        k = (d - q0).days
        q = series[k] if 0 <= k < len(series) else None
        n = normals[d.month - 1] if normals else None
        out.append(None if q is None or not n or n <= 0 else int(round(q / n * 10)))
    return out


# --------------------------------------------------------------------------------------------------- the day file

def zone_cells(picked):
    """{zone: the sea cells of its spots, in order ((lat, lon) of estado.json)} and {spot: its cell's index}: spots that
    share a cell share its series."""
    cells, of = {}, {}
    for key, v in sorted(picked.items()):
        cells.setdefault(key.split("/", 1)[0], set()).add(tuple(v["c"]))
    cells = {z: sorted(c) for z, c in cells.items()}
    for key, v in picked.items():
        of[key] = cells[key.split("/", 1)[0]].index(tuple(v["c"]))
    return cells, of


def day_files(state, zones, today):
    """{zone: the day's file} (docs/formatos.md): by cell, by the hour from today's 00 UTC less HOURS_BEFORE to
    HOURS_AFTER after, by the day the DAYS_BEFORE before that, and what is normal; by spot, its cell, its mouth and the
    mouth's flow."""
    hora = newest("hora")
    st = Store(hora)
    t0 = datetime.datetime(today.year, today.month, today.day) - datetime.timedelta(hours=HOURS_BEFORE)
    d0 = t0 - datetime.timedelta(days=DAYS_BEFORE)
    first = int(np.argmin([abs((t - d0).total_seconds()) for t in st.times]))
    if abs((st.times[first] - d0).total_seconds()) > 1800:
        raise RuntimeError("GLO12 por hora no tiene %s" % d0)
    n = DAYS_BEFORE * 24 + HOURS_BEFORE + HOURS_AFTER
    picked = {k: v for k, v in state["s"].items() if not zones or k.split("/")[0] in zones}
    cells, of = zone_cells(picked)
    at = {c: st.index(*c) for cs in cells.values() for c in cs}
    ser = st.series(sorted(set(at.values())), first, min(first + n, len(st.times)), "GLO12 por hora")
    normal_of = {tuple(v["c"]): v["n"] for v in picked.values()}
    # the day's flow at the mouths: from d0 to the last day
    mz = mouths()
    places = {}
    for key in picked:
        z, name = key.split("/", 1)
        m = mz.get(z, {}).get(name)
        if m and m[3] is not None and flow_key(m) in state.get("q", {}):
            places[flow_key(m)] = (m[3], m[4])
    days = DAYS_BEFORE + (HOURS_BEFORE + HOURS_AFTER) // 24
    fl, spent = flow(places, d0.date(), d0.date() + datetime.timedelta(days=days - 1), DAILY_FLOW_CALLS)
    print("  caudal del día: %d bocas (%.0f llamadas)" % (len(fl), spent))
    files = {}
    src = dict(state["src"], glo12=hora["version"])
    for z, cs in sorted(cells.items()):
        out_c = []
        for c in cs:
            x = ser[at[c]]
            x = np.concatenate([x, np.full(max(0, n - len(x)), np.nan)])[:n]
            daily = x[:DAYS_BEFORE * 24].reshape(DAYS_BEFORE, 24)
            cnt = np.sum(np.isfinite(daily), axis=1)
            with warnings.catch_warnings():                       # a day without any hour: NaN, said below
                warnings.simplefilter("ignore", RuntimeWarning)
                dm = np.where(cnt >= 12, np.nanmean(daily, axis=1), np.nan)
            out_c.append({"h": tenths(x[DAYS_BEFORE * 24:]), "d": tenths(dm),
                          "n": [[int(round(y * 10)) for y in m] for m in normal_of[c]]})
        ss = {}
        for key in sorted(k for k in picked if k.split("/", 1)[0] == z):
            name = key.split("/", 1)[1]
            e = {"c": of[key]}
            m = mz.get(z, {}).get(name)
            if m:
                e["b"] = [m[0], m[1], m[5]]
                k = flow_key(m) if m[3] is not None else None
                if k in fl:
                    e["q"] = ratios(fl[k], d0.date(), d0.date(), days, state["q"][k])
            ss[name] = e
        files["%s.json" % z] = {"v": 1, "dia": today.isoformat(), "t0": int(t0.replace(tzinfo=datetime.timezone.utc).timestamp()),
                                "d0": epoch(d0.date()), "src": src, "c": out_c, "s": ss}
    return files


def history_files(state, zones, kept_flow, upload):
    """{zone: the history} (docs/formatos.md): by cell, by the day from HISTORY_FROM to the end of last month, GLORYS
    shifted before GLO12_FROM and GLO12 after; by spot, its cell and its mouth's flow. Added to the history there is when
    the versions and the spots are the same, else made anew."""
    dia, gdia = newest("dia"), newest("glorys_dia")
    src = {"glo12": dia["version"], "glorys": gdia["version"]}
    today = datetime.date.today()
    end = today.replace(day=1) - datetime.timedelta(days=1)
    picked = {k: v for k, v in state["s"].items() if not zones or k.split("/")[0] in zones}
    cells, of = zone_cells(picked)
    kept = {}
    for z in cells:
        h = download(HISTORY, "%s.json" % z, upload)
        names = {k.split("/", 1)[1] for k in picked if k.split("/", 1)[0] == z}
        if h and h.get("src") == src and set(h["s"]) == names and len(h["c"]) == len(cells[z]):
            kept[z] = h
    if len(kept) < len(cells):                                    # a zone or a spot new, or a new version: all anew
        kept = {}
    last = min((HISTORY_FROM + datetime.timedelta(days=len(h["c"][0]) - 1) for h in kept.values()), default=None)
    start = HISTORY_FROM if not kept else last + datetime.timedelta(days=1)
    if start > end:
        print("historia: al día hasta %s" % end)
        return {}
    print("historia: de %s a %s" % (start, end), flush=True)
    days = (end - start).days + 1
    allc = sorted({c for cs in cells.values() for c in cs})
    offset = {tuple(v["c"]): v["o"] for v in picked.values()}
    vals = {c: np.full(days, np.nan) for c in allc}
    if start < GLO12_FROM:
        g = Store(gdia)
        gi = {t.date(): i for i, t in enumerate(g.times)}
        a, b = gi[start], gi[min(end, GLO12_FROM - datetime.timedelta(days=1))]
        at = {c: g.index(*c) for c in allc}
        part = g.series(sorted(set(at.values())), a, b + 1, "GLORYS por día")
        for c in allc:
            vals[c][:b - a + 1] = part[at[c]] + offset[c]               # GLORYS onto GLO12's scale
    if end >= GLO12_FROM:
        st = Store(dia)
        si = {t.date(): i for i, t in enumerate(st.times)}
        lo = max(start, GLO12_FROM)
        a, b = si[lo], si[end]
        at = {c: st.index(*c) for c in allc}
        part = st.series(sorted(set(at.values())), a, b + 1, "GLO12 por día")
        j = (lo - start).days
        for c in allc:
            vals[c][j:j + b - a + 1] = part[at[c]]
    mz = mouths()
    files = {}
    for z, cs in sorted(cells.items()):
        h = kept.get(z) or {"v": 1, "d0": epoch(HISTORY_FROM), "src": src, "c": [[] for _ in cs], "s": {}}
        for i, c in enumerate(cs):
            h["c"][i] = h["c"][i] + tenths(vals[c])
        for key in sorted(k for k in picked if k.split("/", 1)[0] == z):
            name = key.split("/", 1)[1]
            e = {"c": of[key]}
            m = mz.get(z, {}).get(name)
            k = flow_key(m) if m and m[3] is not None else None
            if k in kept_flow and k in state.get("q", {}):
                f = kept_flow[k]
                q0 = datetime.date.fromisoformat(f["q0"])
                e["q0"] = epoch(q0)
                e["q"] = ratios(f["d"], q0, q0, (end - q0).days + 1, state["q"][k])
            h["s"][name] = e
        files["%s.json" % z] = h
    return files


def extend_flow(kept_flow, upload_budget):
    """Adds to caudal.json the days from where each mouth's series ends to the end of last month."""
    today = datetime.date.today()
    end = today.replace(day=1) - datetime.timedelta(days=1)
    groups = {}
    for k, f in kept_flow.items():
        q0 = datetime.date.fromisoformat(f["q0"])
        nxt = q0 + datetime.timedelta(days=len(f["d"]))
        if nxt <= end:
            groups.setdefault(nxt, {})[k] = tuple(float(x) for x in k.split(","))
    spent = 0.0
    for nxt, places in groups.items():
        got, w = flow(places, nxt, end, upload_budget - spent)
        spent += w
        for k, q in got.items():
            kept_flow[k]["d"] += q
    return bool(groups)


# ----------------------------------------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--normal", action="store_true", help="lo normal de cada pico (estado.json), si hace falta")
    ap.add_argument("--rehacer", action="store_true", help="con --normal: rehacerlo entero")
    ap.add_argument("--dia", action="store_true", help="el archivo del día de cada zona")
    ap.add_argument("--historia", action="store_true", help="la historia de cada zona hasta fin del mes pasado")
    ap.add_argument("--caudal", type=float, default=0,
                    help="llamadas de Open-Meteo de la corrida: lo que sobra, para el caudal de antes")
    ap.add_argument("--upload", action="store_true", help="subir a los releases (si no, en tools/.cache/salinidad)")
    ap.add_argument("--zonas", nargs="*", help="solo estas zonas")
    ap.add_argument("--hoy", help="el día del archivo del día (AAAA-MM-DD; por omisión, hoy UTC)")
    a = ap.parse_args()
    zones = set(a.zonas) if a.zonas else None
    if a.upload:
        ensure(RELEASE, "La salinidad del mar, el día",
               "La salinidad del mar de cada pico, por zona, para los teléfonos: por hora de diez días antes a diez "
               "después, lo normal y el caudal de su boca (Copernicus Marine GLO12 y GLORYS, GloFAS por Open-Meteo; "
               "tools/salinidad.py, docs/formatos.md). Se pisa cada día.")
        ensure(HISTORY, "La salinidad del mar, la historia",
               "La salinidad del mar de cada pico por día desde 2010, por zona, para las sesiones de antes; "
               "estado.json y caudal.json, de lo que salen (tools/salinidad.py, docs/formatos.md). Se pone al día cada mes.")
    state = download(HISTORY, "estado.json", a.upload) or {"v": 1}
    kept_flow = download(HISTORY, "caudal.json", a.upload) or {}
    if a.normal and normal(state, zones, a.rehacer):
        save(HISTORY, {"estado.json": state}, a.upload)
    if not state.get("s"):
        print("sin estado.json: correr con --normal primero")
        return 1
    if a.dia:                                                     # first: the phones wait for it
        today = datetime.date.fromisoformat(a.hoy) if a.hoy else datetime.datetime.now(datetime.timezone.utc).date()
        save(RELEASE, day_files(state, zones, today), a.upload)
    # then the flow of before (paced, up to an hour and a half), keeping EXTEND_CALLS for the history's month
    budget = a.caudal - CALLS["n"] - (EXTEND_CALLS if a.historia else 0)
    if a.caudal and backfill_flow(state, kept_flow, budget, zones):
        save(HISTORY, {"estado.json": state, "caudal.json": kept_flow}, a.upload)
    if a.historia:                                                # last: by then the hour of writes to GitHub is free
        if kept_flow and extend_flow(kept_flow, EXTEND_CALLS):
            save(HISTORY, {"caudal.json": kept_flow}, a.upload)
        files = history_files(state, zones, kept_flow, a.upload)
        if files:
            save(HISTORY, files, a.upload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
