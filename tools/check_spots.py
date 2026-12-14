#!/usr/bin/env python3
"""Checks every spot of spots/ the way issue #7 §5 asks, and writes validation/spots.md and
validation/spots.json (docs/formatos.md):

- §5.2 Facing: the waves of the spot's own wave point over the last DAYS days (its zone's model,
  Open-Meteo Marine). A spot whose waves almost never come from within FACING_DEG of the way its
  beach faces (under NEVER of the hours) while its zone's spots do (at least NEIGHBOURS) is looked at
  again over LONG_DAYS (a season can hide a swell window); still so, it is flagged: that is usually a
  facing computed on the wrong side of a headland or a lagoon, or a point the swell wraps into. In a
  zone whose spots mostly do not get them either (its median under NEIGHBOURS) the neighbours say
  nothing: there a spot with sea (waves of MIN_H or more in SEA of the hours or more) that almost
  never gets them head-on is looked at again the same way, and a zone with ZONE_MIN of them or more
  still flagged goes in the report as a whole: a coast whose facing came out on the wrong side, or
  reefs and points the swell wraps into (the Bukit, G-Land, Jeffreys Bay: there the coast's facing
  is right for the wind, and what is missing is the swell window). A spot with a swell window (the
  zone's "sw", seed swell=) is measured against it, as the apps judge its swell.
- §5.4 Neighbours: a spot whose waves are 0 m (or missing) all along, or more than twice its
  zone's median, is flagged.
- Cells: the grid cell the API answers from when asked as the apps ask (no cell_selection), which is
  not always the one asked for (tools/lib/openmeteo.py). A wave point the API moves, a wave point
  behind the beach, a spot the API moves to a cell behind it or more than CELL_KM away, and a spot
  whose own cell is behind its beach with under LOW of the waves of the cell in front of it (a lagoon,
  a bay behind a barrier island) are listed, each with that cell in front: the `wave=` for its seed.
  A spot whose seed says `bay` (inside a bay or an estuary, or behind an island: its own cell's waves,
  on purpose) is not. `--cells OUT.json` does only this.
- §5.8 Flagship spots (`top` in the seeds): their position against public sources: the nearest item
  within WD_KM whose name matches the spot's (tools/lib/names.py) in Wikidata or GeoNames; without
  one, in OpenStreetMap (Nominatim in the spot's country, then Overpass around it). Farther than WD_FAR_KM is flagged; with neither
  it is "sin fuente" (to check by hand).

Open-Meteo is asked once per wave grid cell (spots of a cell share their waves), several cells per
request, paced well under the free limits. Usage: python3 tools/check_spots.py [--regions CODE ...]
[--no-wikidata]
"""
import argparse
import glob
import json
import math
import os
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.lib import geo, geonames, openmeteo, osm, seeds  # noqa: E402
from tools.lib.names import matches, regex, variants  # noqa: E402

ROOT = seeds.ROOT
OUT = os.path.join(ROOT, "validation")
DAYS = 14                       # past days of waves (plus FORECAST days ahead)
LONG_DAYS = 92                  # the spots flagged for their facing, looked at again over this many
FORECAST = 2
FACING_DEG = 55                 # waves within this of the beach's facing reach it: where Score.hit is 0.75
                                # (issue #7 §5.2 said 75: over a year it caught 107 of the 189 reefs and points
                                # that almost never got their waves within 55, this 157 of them)
NEVER = 0.05                    # "almost never": under this share of the hours with waves
NEIGHBOURS = 0.25               # ... while the zone's median spot gets them at least this often
SEA = 0.25                      # a spot of a zone under NEIGHBOURS: flagged only with waves this share of the hours
ZONE_MIN = 3                    # ... and the zone, as a whole, with this many of them still flagged after LONG_DAYS
MIN_H = 0.3                     # m: hours with less are not counted for the direction
DOUBLE = 2.0                    # more than this times the zone's median mean height (§5.4)
BATCH = 40                      # locations per Open-Meteo request
NEAR_KM = 30                    # neighbours whose facing a spot's is compared with
CELL_KM = 35                    # a spot the API answers from a cell it moved it to, farther than this
BEHIND_KM = 1.0                 # its own cell's centre, behind its beach this far or more: its waves are compared
LOW = 0.7                       # ... with the cell in front's, and under this share of them it is flagged
FLIPPED = 135                   # a facing this far from its neighbours' and the waves', and close to them
                                # turned around, was most likely computed on the wrong side of the coast
WD = "https://query.wikidata.org/sparql"
WD_KM = 6                       # Wikidata items looked at around a flagship spot
WD_FAR_KM = 1.5                 # farther than this from the matching item: flagged
OVERPASS_MIN = 25                # minutes of Overpass name searches per run (it is often busy)
OVERPASS_UNTIL = [time.time() + OVERPASS_MIN * 60]
UA = {"User-Agent": "surf-dawn-data/1.0 (https://github.com/scgm11/surf-dawn-data)",
      "Accept": "application/sparql-results+json"}


def ang(a, b):
    d = abs(a - b) % 360
    return 360 - d if d > 180 else d


def toward(z, i):
    """What spot i's swell is judged against: its swell window (the zone's "sw"), else its facing."""
    sw = z.get("sw")
    return sw[i] if sw and len(sw) == len(z["s"]) and isinstance(sw[i], int) else z["s"][i][3]


def zones(only):
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "spots", "r", "*.json"))):
        with open(path, encoding="utf-8") as f:
            z = json.load(f)
        if not only or z["id"] in only:
            out.append(z)
    return out


def cell(model, lat, lon):
    return (model,) + openmeteo.index(model, lat, lon)


def fetch_waves(zs, used, days=DAYS, only=None):
    """{(model, i, j): (heights, directions)} for the wave cell of every spot (only: those (zone, name))."""
    want = {}
    for z in zs:
        model = z["m"][0]
        for s in z["s"]:
            if only is not None and (z["id"], s[0]) not in only:
                continue
            lat, lon = (s[5], s[6]) if len(s) == 7 else (s[1], s[2])
            want.setdefault(cell(model, lat, lon), (lat, lon))
    return fetch_points(want, used, days)


def fetch_points(want, used, days=DAYS):
    """{(model, i, j): (heights, directions)} for want = {(model, i, j): (lat, lon)}."""
    out = {}
    by_model = {}
    for k, p in want.items():
        by_model.setdefault(k[0], []).append((k, p))
    for model, items in by_model.items():
        for i in range(0, len(items), BATCH):
            part = items[i:i + BATCH]
            params = {"latitude": ",".join("%.4f" % p[0] for _, p in part),
                      "longitude": ",".join("%.4f" % p[1] for _, p in part),
                      "hourly": "wave_height,wave_direction", "models": model, "past_days": days,
                      "forecast_days": FORECAST, "timeformat": "unixtime", "timezone": "GMT"}
            res = openmeteo.get_json(params)
            used["calls"] += openmeteo.call_weight(len(part), 2, days + FORECAST)
            used["requests"] += 1
            if isinstance(res, dict):
                print("  open-meteo refused %s x%d: %s" % (model, len(part), res.get("reason")), file=sys.stderr)
                continue
            for (k, _), b in zip(part, res):
                h = (b.get("hourly") or {}) if isinstance(b, dict) else {}
                out[k] = (h.get("wave_height") or [], h.get("wave_direction") or [])
            time.sleep(1.5)
    return out


def own_behind(model, spot, wave, cell, looks):
    """Whether the API answers a spot without a wave point from its own cell, and that cell's centre
    is behind its beach (more than FRONT_DEG from its swell window or facing, BEHIND_KM or more away)."""
    return (wave is None and cell is not None and not openmeteo.moved(model, spot, cell)
            and geo.km(spot, cell) >= BEHIND_KM and openmeteo.off_front(spot, cell, looks) > openmeteo.FRONT_DEG)


def cell_problem(model, spot, wave, cell, looks, hs=None):
    """Why the cell the API answers from is not a good one for this spot, None if it is. spot: (lat, lon);
    wave: its wave point or None; cell: the answer; looks: its swell window or facing; hs: the mean
    wave height (m) there and in the cell in front of the spot (openmeteo.front_point), if known."""
    if cell is None:
        return "sin respuesta de la API"
    km, off = geo.km(spot, cell), openmeteo.off_front(spot, cell, looks)
    if wave is not None:
        if openmeteo.moved(model, wave, cell):
            return "la API corre el punto de olas a %.2f, %.2f (%.0f km del pico)" % (cell[0], cell[1], km)
        if off > openmeteo.FRONT_DEG:
            return "punto de olas detrás de la playa (a %d° de hacia donde mira, %.0f km)" % (round(off), km)
        return None
    if not openmeteo.moved(model, spot, cell):
        # Its own cell. Half a cell away at most, its centre is behind a straight beach about half
        # the time, and that says nothing: the model's coast is coarser than the beach. It is wrong
        # when the water there is not the sea in front of it but a lagoon or a bay behind a barrier
        # island or a headland (Texas, the Gulf coast: 0.24 m against 0.94 m), and that shows in its waves.
        if own_behind(model, spot, wave, cell, looks) and hs and None not in hs and hs[0] < LOW * hs[1]:
            return "la API lo contesta desde su celda, que queda detrás de la playa (a %d° de hacia donde mira, %.0f km): " \
                   "%.1f m de media contra %.1f m en la de enfrente" % (round(off), km, hs[0], hs[1])
        return None
    if off > openmeteo.FRONT_DEG:
        return "la API lo contesta desde una celda detrás de la playa (a %d° de hacia donde mira, %.0f km)" % (round(off), km)
    if km > CELL_KM:
        return "la API lo contesta desde una celda a %.0f km" % km
    return None


def mean_height(series):
    hs = [h for h in series[0] if h is not None]
    return sum(hs) / len(hs) if len(hs) >= 24 else None


def check_cells(zs, used, waves=None, bay=()):
    """[{region, spot, cell, km, wave, why, front, h, hf}] of the spots whose cell is not a good one:
    front is the cell in front of it (openmeteo.front_point: the `wave=` to give it in its seed, None
    if there is none within FIX_KM), h and hf the mean wave height (m) in its cell and there over the
    last DAYS days. waves: what fetch_waves() brought for the run, if it did. bay: the (zone, spot) whose
    seed says `bay`, left out."""
    waves = dict(waves or {})
    seen = []
    asked = {z["id"]: [(s[5], s[6]) if len(s) >= 7 else (s[1], s[2]) for s in z["s"]] for z in zs}
    every = {}
    for z in zs:
        every.setdefault(z["m"][0], []).extend(asked[z["id"]])
    for model, pts in every.items():
        openmeteo.cells(model, pts)              # all the zones at once (BATCH points a request), into the cache
    for z in zs:
        model = z["m"][0]
        new = len({(round(p[0], 4), round(p[1], 4)) for p in asked[z["id"]]})
        where = openmeteo.cells(model, asked[z["id"]])
        used["calls"] += new
        for i, (s, c) in enumerate(zip(z["s"], where)):
            if (z["id"], s[0]) in bay:
                continue
            spot, wave, looks = (s[1], s[2]), ((s[5], s[6]) if len(s) >= 7 else None), toward(z, i)
            why = cell_problem(model, spot, wave, c, looks)
            if why or own_behind(model, spot, wave, c, looks):
                seen.append((z["id"], s[0], model, spot, wave, c, looks, why))
    fronts, want = [None] * len(seen), {}
    try:
        by_model = {}
        for k, item in enumerate(seen):
            by_model.setdefault(item[2], []).append(k)
        for model, ks in by_model.items():         # all of a model's spots together: a few requests
            fs = openmeteo.front_points(model, [(seen[k][3], seen[k][6]) for k in ks])
            # none that near (a coarse grid, islands in front): its own cell's waves are compared with the
            # nearest one within FRONT_KM, but that is too far to propose
            far = [k for k, f in zip(ks, fs) if f is None and seen[k][7] is None]
            gs = dict(zip(far, openmeteo.front_points(model, [(seen[k][3], seen[k][6]) for k in far],
                                                      max_km=openmeteo.FRONT_KM)))
            for k, f in zip(ks, fs):
                fronts[k] = (f, f or gs.get(k))
        for (_, _, model, spot, wave, c, looks, why), (f, g) in zip(seen, fronts):
            for p in ([wave or spot] if c else []) + ([g] if g else []):
                if cell(model, *p) not in waves:
                    want.setdefault(cell(model, *p), p)
        waves.update(fetch_points(want, used))
    except RuntimeError as e:
        # the free API's hourly limit, after the rest of the run: the cells the rules flag go
        # without the cell in front, and an own cell behind the beach cannot be judged
        print("  open-meteo: %s: the cells without the one in front of them" % e, file=sys.stderr)
        fronts = [(None, None)] * len(seen)
    out = []
    for (region, name, model, spot, wave, c, looks, why), (f, g) in zip(seen, fronts):
        h = mean_height(waves.get(cell(model, *(wave or spot)), ([], []))) if c else None
        hf = mean_height(waves.get(cell(model, *g), ([], []))) if g else None
        if why is None:
            why = cell_problem(model, spot, wave, c, looks, (h, hf))
            if why and f is None:
                why += ", a %.0f km (ninguna a menos de %d km)" % (geo.km(spot, g), openmeteo.FIX_KM)
        if why:
            out.append({"region": region, "spot": name, "cell": c, "wave": wave, "why": why,
                        "km": None if c is None else round(geo.km(spot, c), 1), "front": f and list(f),
                        "h": None if h is None else round(h, 2), "hf": None if f is None or hf is None else round(hf, 2)})
    return out


def spot_stats(series, facing):
    hs, ds = series
    vals = [h for h in hs if isinstance(h, (int, float))]
    mean = sum(vals) / len(vals) if vals else None
    hours = [(h, d) for h, d in zip(hs, ds) if isinstance(h, (int, float)) and isinstance(d, (int, float)) and h >= MIN_H]
    sea = len(hours) / len(vals) if vals else None
    share = sum(1 for _, d in hours if ang(d, facing) < FACING_DEG) / len(hours) if hours else None
    x = sum(h * math.sin(math.radians(d)) for h, d in hours)
    y = sum(h * math.cos(math.radians(d)) for h, d in hours)
    swell = round(math.degrees(math.atan2(x, y)) % 360) if hours else None   # where the waves come from, mostly
    return {"mean": mean, "max": max(vals) if vals else None, "share": share, "hours": len(hours), "sea": sea,
            "swell": swell}


def neighbours_facing(z, i, km=NEAR_KM):
    """The circular median-ish (mean of unit vectors) facing of the zone's other spots within km of spot i."""
    s = z["s"][i]
    fs = [r[3] for k, r in enumerate(z["s"]) if k != i and geo.km((s[1], s[2]), (r[1], r[2])) <= km]
    if len(fs) < 2:
        return None
    x = sum(math.sin(math.radians(f)) for f in fs)
    y = sum(math.cos(math.radians(f)) for f in fs)
    if math.hypot(x, y) < 0.5 * len(fs):
        return None                                  # they face every way (an island, a cape): no reference
    return round(math.degrees(math.atan2(x, y)) % 360)


def circ_mean(ds):
    x = sum(math.sin(math.radians(d)) for d in ds)
    y = sum(math.cos(math.radians(d)) for d in ds)
    return round(math.degrees(math.atan2(x, y))) % 360


def whole_zones(flags, zs):
    """The zones with ZONE_MIN or more spots still flagged for a facing their whole zone does not get
    either: [{region, flagged, spots, points (of them, points and reefs), facing, swell}]."""
    size = {z["id"]: len(z["s"]) for z in zs}
    by = {}
    for f in flags:
        if f.get("whole"):
            by.setdefault(f["region"], []).append(f)
    out = []
    for code, fs in sorted(by.items()):
        if len(fs) < ZONE_MIN:
            continue
        out.append({"region": code, "flagged": len(fs), "spots": size[code],
                    "points": sum(1 for f in fs if f["type"] in (2, 3)),
                    "facing": circ_mean([f["facing"] for f in fs]),
                    "swell": circ_mean([f["swell"] for f in fs if f["swell"] is not None]) if any(
                        f["swell"] is not None for f in fs) else None,
                    "names": [f["spot"] for f in fs]})
    return out


def wikidata(lat, lon, names):
    """Items with coordinates within WD_KM whose label matches one of the names (accents and case
    aside): [(label, lat, lon, qid)]."""
    rx = "|".join(regex(v) for v in names).replace("\\", "\\\\").replace('"', '\\"')
    q = """SELECT ?item ?label ?coord WHERE {
      SERVICE wikibase:around { ?item wdt:P625 ?coord . bd:serviceParam wikibase:center "Point(%f %f)"^^geo:wktLiteral .
                                bd:serviceParam wikibase:radius "%d" . }
      ?item rdfs:label ?label . FILTER(REGEX(STR(?label), "%s", "i"))
    } LIMIT 500""" % (lon, lat, WD_KM, rx)
    url = WD + "?" + urllib.parse.urlencode({"query": q, "format": "json"})
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            data = json.loads(urllib.request.urlopen(req, timeout=90).read())
            out = []
            for b in data["results"]["bindings"]:
                wkt = b["coord"]["value"]                    # Point(lon lat)
                try:
                    x, y = wkt[wkt.index("(") + 1:wkt.index(")")].split()
                except ValueError:
                    continue
                out.append((b["label"]["value"], float(y), float(x), b["item"]["value"].rsplit("/", 1)[-1]))
            time.sleep(1.0)
            return out
        except Exception as e:  # noqa: BLE001 - busy endpoint: retry
            print("  wikidata failed (%s), retrying" % str(e)[:80], file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    return None


SEED_SRC = re.compile(r"^(osm:\w+/\d+|wd:Q\d+|geonames:\d+)$")


def check_flagship(code, s, cc, seed=None):
    """The nearest public item named like the spot: Wikidata and GeoNames, else OpenStreetMap
    (Nominatim, then Overpass around it); else the item the seed's position was taken from by hand
    (its `src`, when it names one: the item has another name, "LACANAU CENTRALE" is "Plage Centrale")."""
    names = variants(s[0])
    items = wikidata(s[1], s[2], names)
    if items is None:
        return {"status": "error"}
    found = [i for i in items if matches(i[0], names)]
    found += [(c["name"], c["lat"], c["lon"], c["src"]) for c in geonames.named_near(s[1], s[2], names, cc, WD_KM)]
    if not found:                                             # OpenStreetMap: Nominatim in the country
        found = [(c["name"], c["lat"], c["lon"], c["src"]) for c in osm.nominatim(names, cc)
                 if geo.km((s[1], s[2]), (c["lat"], c["lon"])) <= WD_KM and matches(c["name"], names)]
    if not found and time.time() < OVERPASS_UNTIL[0]:
        # nor Nominatim: OSM features around it (Overpass, when it answers: a time budget for the run)
        found = [(c["name"], c["lat"], c["lon"], c["src"]) for c in osm.named_near(s[1], s[2], names, WD_KM, tries=2)
                 if matches(c["name"], names)]
    best = None
    for label, lat, lon, ref in found:
        d = geo.km((s[1], s[2]), (lat, lon))
        if best is None or d < best["km"]:
            best = {"km": round(d, 2), "qid": ref, "label": label, "wd_lat": round(lat, 5), "wd_lon": round(lon, 5)}
    if best is None and seed and SEED_SRC.match(seed.get("src", "")):
        d = geo.km((s[1], s[2]), (seed["lat"], seed["lon"]))
        best = {"km": round(d, 2), "qid": seed["src"].replace("wd:", ""), "label": "fuente de la semilla",
                "wd_lat": seed["lat"], "wd_lon": seed["lon"]}
    if best is None:
        return {"status": "sin fuente"}
    best["status"] = "ok" if best["km"] <= WD_FAR_KM else "lejos"
    return best


def last_flagship(checked):
    """The last run's flagship spots, as they were (what is checked by hand, from the seeds of today)."""
    try:
        with open(os.path.join(OUT, "spots.json"), encoding="utf-8") as f:
            flagship = json.load(f).get("flagship", [])
    except (OSError, ValueError):
        return []
    for c in flagship:
        if c.get("status") in ("lejos", "revisado"):
            c["status"] = "revisado" if (c["region"], c["spot"]) in checked else "lejos"
    return flagship


def save(result, zs, used):
    """Writes validation/spots.json and validation/spots.md."""
    result["open_meteo"] = {"requests": used["requests"], "calls": round(used["calls"])}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "spots.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "spots.md"), "w", encoding="utf-8") as f:
        f.write(report(result, zs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--regions", nargs="*")
    ap.add_argument("--no-wikidata", action="store_true")
    ap.add_argument("--unsourced", action="store_true",
                    help="look again only for the flagship spots the last run found no source for")
    ap.add_argument("--cells", metavar="OUT.json",
                    help="only the wave cells, with the cell in front proposed for each (wave= in its seed): "
                         "printed and written to OUT.json, validation/ untouched")
    a = ap.parse_args()
    zs = zones(set(a.regions or []))
    bay = {(z["id"], r["name"]) for z in zs for r in seeds.spots(z["id"]) if r["f"].get("bay")}
    if a.cells:
        used = {"calls": 0.0, "requests": 0}
        cl = check_cells(zs, used, bay=bay)
        for c in cl:
            print("%-10s %-24s %s%s" % (c["region"], c["spot"], c["why"], "" if c["front"] is None else
                                        "  -> wave=%s;%s" % tuple(c["front"])))
        with open(a.cells, "w", encoding="utf-8") as f:
            json.dump(cl, f, ensure_ascii=False, indent=1)
        print("%d spots whose cell is not a good one, %d with a cell in front; Open-Meteo %d requests, ~%d calls"
              " (and the cells and fronts not cached)" % (len(cl), sum(1 for c in cl if c["front"]), used["requests"], used["calls"]))
        return
    tops, checked, seed_rows = {}, set(), {}
    for z in zs:
        for r in seeds.spots(z["id"]):
            seed_rows[(z["id"], r["name"])] = r
            tops[(z["id"], r["name"])] = bool(r["f"].get("top"))
            if r["f"].get("checked"):
                checked.add((z["id"], r["name"]))
    used = {"calls": 0.0, "requests": 0}
    waves = fetch_waves(zs, used)
    result = {"days": DAYS + FORECAST, "facing_deg": FACING_DEG, "regions": {}, "flags": [], "flagship": []}
    for z in zs:
        model = z["m"][0]
        rows = []
        for i, s in enumerate(z["s"]):
            lat, lon = (s[5], s[6]) if len(s) == 7 else (s[1], s[2])
            st = spot_stats(waves.get(cell(model, lat, lon), ([], [])), toward(z, i))
            st["name"] = s[0]
            st["facing"] = toward(z, i)
            st["type"] = s[4]
            st["near"] = neighbours_facing(z, i)
            rows.append(st)
        means = [r["mean"] for r in rows if r["mean"]]
        shares = [r["share"] for r in rows if r["share"] is not None]
        med = statistics.median(means) if means else None
        med_share = statistics.median(shares) if shares else None
        result["regions"][z["id"]] = {"model": model, "median_m": med and round(med, 2),
                                      "median_share": med_share and round(med_share, 2)}
        for r in rows:
            why = []
            if r["max"] is None or r["max"] < 0.05:
                why.append("sin olas en %d días" % (DAYS + FORECAST))
            elif med and r["mean"] > DOUBLE * med:
                why.append("%.1f m de media, más del doble de la zona (%.1f m)" % (r["mean"], med))
            flipped = whole = False
            if r["share"] is not None and r["share"] < NEVER and med_share is not None and med_share >= NEIGHBOURS:
                why.append("las olas casi nunca le entran de frente (%d %% de las horas; la zona %d %%)"
                           % (round(100 * r["share"]), round(100 * med_share)))
                f, n, w = r["facing"], r["near"], r["swell"]
                flipped = (n is not None and w is not None and ang(f, n) >= FLIPPED and ang(f, w) >= FLIPPED
                           and ang((f + 180) % 360, n) <= 180 - FLIPPED)
            elif r["share"] is not None and r["share"] < NEVER and r["sea"] >= SEA:
                why.append("las olas casi nunca le entran de frente (%d %% de las horas) y a su zona tampoco (%d %%)"
                           % (round(100 * r["share"]), round(100 * med_share)))
                whole = True
            if why:
                result["flags"].append({"region": z["id"], "spot": r["name"], "why": why, "facing": r["facing"],
                                        "swell": r["swell"], "near": r["near"], "flipped": flipped, "whole": whole,
                                        "type": r["type"], "top": tops.get((z["id"], r["name"]), False)})
        print("%-11s %2d spots  media %s m  de frente %s" % (z["id"], len(rows), med and "%.1f" % med,
                                                              med_share is not None and "%d %%" % round(100 * med_share)))
    # the facing flags, again over a season
    facing_flags = {(f["region"], f["spot"]): f for f in result["flags"] if any("de frente" in w for w in f["why"])}
    if facing_flags:
        long = fetch_waves(zs, used, LONG_DAYS, set(facing_flags))
        for z in zs:
            for i, s in enumerate(z["s"]):
                f = facing_flags.get((z["id"], s[0]))
                if f is None:
                    continue
                lat, lon = (s[5], s[6]) if len(s) == 7 else (s[1], s[2])
                st = spot_stats(long.get(cell(z["m"][0], lat, lon), ([], [])), toward(z, i))
                f["share_long"] = st["share"]
                if st["share"] is not None and st["share"] >= NEVER:
                    f["why"] = [w for w in f["why"] if "de frente" not in w]
                    f["flipped"] = f["whole"] = False
                else:
                    f["why"] = [w + (" y en %d días %d %%" % (LONG_DAYS, round(100 * st["share"])) if "de frente" in w
                                     and st["share"] is not None else "") for w in f["why"]]
        cleared = sum(1 for f in facing_flags.values() if not f["why"])
        result["flags"] = [f for f in result["flags"] if f["why"]]
        result["season_cleared"] = cleared
        print("%d facing flags cleared over %d days" % (cleared, LONG_DAYS))
    result["zones"] = whole_zones(result["flags"], zs)
    print("%d zones that almost never get their waves head-on" % len(result["zones"]))
    result["cells"] = check_cells(zs, used, waves, bay)
    print("%d spots whose cell is not a good one" % len(result["cells"]))
    # The flagship search can take an hour. All of the above is saved first, with the last run's flagship
    # spots, so that a run cut off on the way does not lose it (the workflow publishes what there is).
    result["flagship"], result["flagship_old"] = last_flagship(checked), True
    save(result, zs, used)
    if a.unsourced:
        OVERPASS_UNTIL[0] = time.time() + 2 * OVERPASS_MIN * 60
        rows = {(z["id"], s[0]): (z, s) for z in zs for s in z["s"]}
        for i, c in enumerate(result["flagship"]):
            if c.get("status") in ("sin fuente", "error") and (c["region"], c["spot"]) in rows:
                z, s = rows[(c["region"], c["spot"])]
                n = check_flagship(z["id"], s, z["c"], seed_rows.get((z["id"], s[0])))
                if n["status"] == "lejos" and (z["id"], s[0]) in checked:
                    n["status"] = "revisado"
                n.update({"region": z["id"], "spot": s[0], "lat": s[1], "lon": s[2]})
                result["flagship"][i] = n
                print("  %s/%s: %s %s" % (z["id"], s[0], n["status"], n.get("km", "")))
        del result["flagship_old"]
    elif not a.no_wikidata:
        OVERPASS_UNTIL[0] = time.time() + OVERPASS_MIN * 60
        found = []
        for z in zs:
            for s in z["s"]:
                if tops.get((z["id"], s[0])):
                    c = check_flagship(z["id"], s, z["c"], seed_rows.get((z["id"], s[0])))
                    if c["status"] == "lejos" and (z["id"], s[0]) in checked:
                        c["status"] = "revisado"            # the item is a town, a hotel, another wave... (seed flag)
                    c.update({"region": z["id"], "spot": s[0], "lat": s[1], "lon": s[2]})
                    found.append(c)
                    print("  %s/%s: %s %s" % (z["id"], s[0], c["status"], c.get("km", "")))
        result["flagship"] = found
        del result["flagship_old"]
    save(result, zs, used)
    print("%d spots flagged; flagship: %s; Open-Meteo %d requests, ~%d calls" % (
        len(result["flags"]), {k: sum(1 for c in result["flagship"] if c["status"] == k)
                                for k in ("ok", "lejos", "sin fuente", "error")},
        used["requests"], used["calls"]))


def report(r, zs):
    n = sum(len(z["s"]) for z in zs)
    fl = r["flagship"]
    count = {k: sum(1 for c in fl if c["status"] == k) for k in ("ok", "lejos", "revisado", "sin fuente", "error")}
    L = ["# Picos: controles por pico", "",
         "Generado %s UTC por `tools/check_spots.py` (issue #7, §5.2, §5.4 y §5.8). %d regiones, %d picos." % (
             time.strftime("%Y-%m-%d %H:%M", time.gmtime()), len(zs), n), "",
         "- **Orientación (§5.2):** olas de los últimos %d días y los próximos %d en el punto de olas de cada pico "
         "(el modelo de su zona). Se marca un pico al que las olas de al menos %.1f m casi nunca le llegan a menos "
         "de %d° de hacia donde mira, o de su ventana de swell si la tiene (menos del %d %% de las horas) mientras a su zona sí (al menos %d %%)." % (
             DAYS, FORECAST, MIN_H, FACING_DEG, round(100 * NEVER), round(100 * NEIGHBOURS)),
         "- **Zona entera:** en una zona donde la mayoría tampoco las recibe de frente (menos del %d %%) los vecinos "
         "no dicen nada: ahí se marca el pico con mar (olas de al menos %.1f m en el %d %% de las horas o más) que casi "
         "nunca las recibe de frente." % (round(100 * NEIGHBOURS), MIN_H, round(100 * SEA)),
         "- **Temporada:** los marcados por la orientación se miran de nuevo con %d días de olas; %d dejaron de "
         "estarlo (en dos semanas no les tocaba su ventana de swell)." % (LONG_DAYS, r.get("season_cleared", 0)),
         "- **Vecinos (§5.4):** se marca un pico sin olas todo ese tiempo, o con más del doble de la altura media "
         "de su zona.",
         "- **Celdas:** la celda de la que contesta la API a cada pico, abajo las que no son buenas.",
         "- **Emblemáticos (§5.8%s):** la posición contra fuentes públicas (el ítem más cercano con su nombre en Wikidata o GeoNames, hasta %d km; "
         "si no, OpenStreetMap; si no, el ítem de otro nombre del que se tomó a mano la posición, en el `src` de la "
         "semilla): %d bien (a menos de %.1f km; %d de ellos por la fuente de su semilla), %d lejos, %d lejos pero "
         "revisados a mano (el ítem es el pueblo, un hotel u otra ola: `checked` en la semilla), %d sin fuente "
         "(revisar a mano; `validation/lookup.md` tiene lo que hay con su nombre alrededor), %d sin respuesta." % (
             ", de la corrida anterior" if r.get("flagship_old") else "",
             WD_KM, count["ok"], WD_FAR_KM, sum(1 for c in fl if c.get("label") == "fuente de la semilla"),
             count["lejos"], count["revisado"], count["sin fuente"], count["error"]),
         "- Open-Meteo: %d pedidos, ~%d llamadas de las 10.000 diarias gratuitas." % (
             r["open_meteo"]["requests"], r["open_meteo"]["calls"]), ""]
    flipped = [f for f in r["flags"] if f.get("flipped")]
    L += ["## Orientación probablemente del lado equivocado (%d)" % len(flipped), "",
          "Mira a más de %d° de sus vecinos (a %d km) y de las olas, y dada vuelta coincide con ellos: casi seguro "
          "se calculó del otro lado de una punta, una isla o una laguna. Se corrige con `facing=` en la semilla." % (
              FLIPPED, NEAR_KM), ""]
    if flipped:
        L += ["| Región | Pico | Mira a | Vecinos | Olas desde |", "|---|---|---|---|---|"]
        for f in flipped:
            L.append("| %s | %s | %d° | %d° | %d° |" % (f["region"], f["spot"], f["facing"], f["near"], f["swell"]))
    else:
        L.append("Ninguno.")
    zones = r.get("zones", [])
    L += ["", "## Zonas enteras que casi nunca reciben las olas de frente (%d)" % len(zones), "",
          "Zonas con %d picos o más que, en %d días, casi nunca recibieron las olas de frente aunque había mar, y a las "
          "que la comparación con los vecinos no ve porque están todos igual. O la orientación de toda la costa se "
          "calculó del lado equivocado, o son reefs y puntas a los que el swell entra dando la vuelta: ahí la "
          "orientación de la costa está bien para el viento y lo que falta es la ventana de swell del pico." % (
              ZONE_MIN, LONG_DAYS), ""]
    if zones:
        L += ["| Región | Marcados | Puntas y reefs | Miran a | Olas desde | Picos |", "|---|---|---|---|---|---|"]
        for z in zones:
            L.append("| %s | %d de %d | %d | %d° | %s | %s |" % (
                z["region"], z["flagged"], z["spots"], z["points"], z["facing"],
                "—" if z["swell"] is None else "%d°" % z["swell"], ", ".join(z["names"])))
    else:
        L.append("Ninguna.")
    cl = r.get("cells", [])
    L += ["", "## Celdas de olas para mirar (%d)" % len(cl), "",
          "La celda desde la que contesta la API cuando se le pregunta como las apps (sin `cell_selection`). Se marca "
          "el punto de olas que la API corre o que queda detrás de la playa (a más de %d° de hacia donde mira, o de su "
          "ventana de swell), el pico que la API corre a una celda detrás de la playa o a más de %d km, y el que "
          "contesta desde su propia celda cuando esa queda detrás de la playa y tiene menos del %d %% de las olas "
          "de la de enfrente (una laguna, una bahía detrás de una isla de barrera o de una punta). A veces es con "
          "razón: su celda es tierra y la siguiente queda de costado. Se corrige con `wave=` en la semilla, después "
          "de mirar la celda; «Enfrente» es la celda que se propone (a menos de %d° y de %d km, con olas, y desde la "
          "que contesta la API), con la altura media de las dos." % (
              openmeteo.FRONT_DEG, CELL_KM, round(100 * LOW), openmeteo.FRONT_DEG, openmeteo.FIX_KM), ""]
    if cl:
        L += ["| Región | Pico | Punto de olas | Celda | Por qué | Enfrente |", "|---|---|---|---|---|---|"]
        for c in cl:
            h = "" if c.get("h") is None else " (%.1f m)" % c["h"]
            hf = "" if c.get("hf") is None else " (%.1f m)" % c["hf"]
            L.append("| %s | %s | %s | %s | %s | %s |" % (
                c["region"], c["spot"], "—" if c["wave"] is None else "%.2f, %.2f" % tuple(c["wave"]),
                "—" if c["cell"] is None else "%.2f, %.2f%s" % (c["cell"][0], c["cell"][1], h), c["why"],
                "—" if not c.get("front") else "%.4f;%.4f%s" % (c["front"][0], c["front"][1], hf)))
    else:
        L.append("Ninguna.")
    L += ["", "## Picos marcados (%d)" % len(r["flags"]), "",
          "Muchos son puntas y arrecifes donde la ola entra dando la vuelta (la orientación de la playa está bien y "
          "el semáforo del swell es conservador ahí); se revisan a mano.", ""]
    if r["flags"]:
        L += ["| Región | Pico | Emblemático | Mira a | Olas desde | Vecinos | Por qué |", "|---|---|---|---|---|---|---|"]
        for f in r["flags"]:
            L.append("| %s | %s | %s | %s° | %s | %s | %s |" % (
                f["region"], f["spot"], "sí" if f["top"] else "", f["facing"],
                "—" if f["swell"] is None else "%d°" % f["swell"], "—" if f["near"] is None else "%d°" % f["near"],
                "; ".join(f["why"])))
    else:
        L.append("Ninguno.")
    L += ["", "## Emblemáticos lejos de su ítem en Wikidata, GeoNames u OpenStreetMap", ""]
    far = [c for c in fl if c["status"] == "lejos"]
    if far:
        L += ["| Región | Pico | Distancia | Ítem |", "|---|---|---|---|"]
        for c in sorted(far, key=lambda c: -c["km"]):
            ref = c["qid"]
            link = ("https://www.wikidata.org/wiki/%s" % ref if ref.startswith("Q")
                    else "https://www.geonames.org/%s" % ref.split(":", 1)[-1] if ref.startswith("geonames:")
                    else "https://www.openstreetmap.org/%s" % ref.split(":", 1)[-1])
            L.append("| %s | %s | %.1f km | [%s](%s) %s (%s, %s) |" % (
                c["region"], c["spot"], c["km"], ref, link, c["label"], c.get("wd_lat"), c.get("wd_lon")))
    else:
        L.append("Ninguno.")
    L += ["", "## Emblemáticos sin fuente en Wikidata, GeoNames ni OpenStreetMap (revisar a mano)", ""]
    nos = ["%s/%s" % (c["region"], c["spot"]) for c in fl if c["status"] == "sin fuente"]
    L.append(", ".join(nos) if nos else "Ninguno.")
    L += ["", "## Zonas", "", "| Región | Modelo | Altura media (mediana) | Olas de frente (mediana) |", "|---|---|---|---|"]
    for code, z in r["regions"].items():
        L.append("| %s | %s | %s | %s |" % (code, z["model"], "—" if z["median_m"] is None else "%.1f m" % z["median_m"],
                                           "—" if z["median_share"] is None else "%d %%" % round(100 * z["median_share"])))
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
