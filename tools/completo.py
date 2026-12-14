#!/usr/bin/env python3
"""What every spot of spots/r/ should have, and the zones and spots that lack it (validation/completo.md and
validation/completo.json). Most of it comes by itself after a spot is added (seeds/README.md, «Al agregar picos»):
this says what has not come yet, or never will without a hand.

- escala: the region's row in seeds/scale.csv (tools/build_scale.py), measured at the spot build_scale.py measures it
  at today (the middle of the list moves when spots are added): the row's spot, or in the rows of before it was kept,
  its point within SCALE_KM of that spot (the sea cell in front of it may be a few km off).
- mareas: the region in tide/regions.json (tides.yml), and the zone built with those ports (zones.yml, which tides.yml
  asks for when they change).
- nivel: every port of the region (but nivel.SIN) with nivel/<port>.json, its reference (armada.yml, every day) and
  its lines of much and little water (nivel.yml, every night).
- celda: the spots validation/spots.json flags for a wave cell behind the beach (checks.yml): wave= in the seed, the
  cell in front when there is one.
- bocas: salinidad/bocas.json as tools/agua_dulce.py would write it today from the mouths (--outlets FILE, else the
  release «bocas»; without them this is not checked).
- salinidad: the spot in salinidad-historia's estado.json and in its zone's file of «salinidad» (viento.yml, every
  day) and of «salinidad-historia» (the 5th of every month, or viento.yml by hand with salinidad = mes).
- era5: the region's ERA5 asked at its reference spot of today (era5.yml, every night; tools/era5_normals.py).
- normal: the region in normals/normals.json, done after its ERA5 was asked (watchos/tools/normals.sh in surf-dawn,
  on the Mac).

--offline leaves out what is in the releases (bocas without --outlets, salinidad, era5, the date of normal).
    python3 tools/completo.py [--outlets FILE] [--offline] [--out DIR]
"""
import argparse
import csv
import datetime
import glob
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import agua_dulce  # noqa: E402
import build_scale  # noqa: E402
import era5_normals  # noqa: E402
import nivel  # noqa: E402

SCALE_KM = 35.0                  # a row without its spot: as far as the sea cell in front of a spot can be
CHECKS = [                       # the report's order, and what to do
    ("escala", "Escala", "`tools/build_scale.py REGIÓN` y subir `seeds/scale.csv`"),
    ("mareas", "Mareas", "tides.yml (corre sola con los picos nuevos y vuelve a pedir las zonas)"),
    ("nivel", "Nivel del mar", "armada.yml (cada día) y nivel.yml (cada noche, o a mano)"),
    ("celda", "Celda de olas", "`wave=` en la semilla: la celda de enfrente (`tools/check_spots.py --cells`)"),
    ("bocas", "Bocas de ríos", "zones.yml (con `outlets.json` del release «bocas»: `docs/formatos.md`)"),
    ("salinidad", "Salinidad", "viento.yml (cada día; la historia el 5, o a mano con salinidad = mes)"),
    ("era5", "ERA5", "era5.yml (cada noche)"),
    ("normal", "Lo normal", "`watchos/tools/normals.sh ~/surf-dawn-data` en la Mac y subir `normals/normals.json`"),
]


def zones():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "spots", "r", "*.json"))):
        with open(f, encoding="utf-8") as fh:
            z = json.load(fh)
        out[z["id"]] = z
    return out


def km(a, b, c, d):
    return agua_dulce.km(a, b, c, d)


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("gh %s: %s" % (" ".join(args[:3]), r.stderr.strip()))
    return r.stdout


def download(release, names, into):
    """The release's assets with these names (or all, names None) into a folder; {name: path}."""
    args = ["release", "download", release, "-D", into, "--clobber"]
    for n in names or []:
        args += ["-p", n]
    gh(*args)
    return {n: os.path.join(into, n) for n in os.listdir(into)}


def assets(release):
    return {a["name"]: a for a in json.loads(gh("release", "view", release, "--json", "assets"))["assets"]}


def add(found, check, zone, what):
    found.setdefault(check, {}).setdefault(zone, []).append(what)


def check_scale(zs, rows, found):
    for code, z in zs.items():
        r = rows.get(code)
        i = build_scale.spot(z, code)
        s = z["s"][i]
        if r is None:
            add(found, "escala", code, "sin escala")
        elif r.get("spot"):
            if r["spot"] != s[0]:
                add(found, "escala", code, "medida en %s, hoy toca %s" % (r["spot"], s[0]))
        else:
            lat, lon, _ = build_scale.point(z, code)
            d = km(float(r["lat"]), float(r["lon"]), lat, lon)
            if d > SCALE_KM:
                add(found, "escala", code, "medida a %.0f km de %s, el pico que toca" % (d, s[0]))


def check_tides(zs, regions, found):
    for code, z in zs.items():
        if code not in regions:
            add(found, "mareas", code, "la región no está en tide/regions.json")
        elif z.get("p") != regions[code]:
            add(found, "mareas", code, "zona armada con otros puertos")


def check_levels(zs, regions, found):
    for code in zs:
        for p in regions.get(code, []):
            if p[0] in nivel.SIN:
                continue
            rec = nivel.load(p[0])
            if not rec or rec.get("ref") is None:
                add(found, "nivel", code, "%s sin referencia" % p[0])
            elif rec.get("hi") is None or rec.get("lo") is None:
                add(found, "nivel", code, "%s sin rayas" % p[0])


def check_cells(zs, cells, found):
    for c in cells:
        if c["region"] in zs:
            front = c.get("front")
            add(found, "celda", c["region"], "%s: celda detrás%s" % (
                c["spot"], " (enfrente %s;%s)" % (front[0], front[1]) if front else ", sin otra enfrente"))


def check_mouths(zs, published, expected, found):
    for code, z in zs.items():
        have, want = published.get(code, {}), expected.get(code, {})
        for s in z["s"]:
            if have.get(s[0]) != want.get(s[0]):
                add(found, "bocas", code, s[0])


def check_salinity(zs, state, daily, history, found):
    """state: estado.json's spots ("ZONE/SPOT"); daily, history: {zone: set of spots in its file}."""
    for code, z in zs.items():
        for s in z["s"]:
            key = "%s/%s" % (code, s[0])
            if key not in state:
                add(found, "salinidad", code, "%s: sin celda (estado.json)" % s[0])
            elif s[0] not in daily.get(code, ()):
                add(found, "salinidad", code, "%s: sin el día" % s[0])
            elif s[0] not in history.get(code, ()):
                add(found, "salinidad", code, "%s: sin la historia" % s[0])


def check_era5(zs, index, found):
    today = datetime.date.today()
    for code, z in zs.items():
        e = index.get(code)
        pl = era5_normals.plan(z, today)
        if e is None:
            add(found, "era5", code, "sin bajar")
        elif not era5_normals.current(e, pl):
            add(found, "era5", code, "bajada en %s, %s" % (e.get("spot"), "que se movió" if e.get("spot") == pl["spot"]
                                                           else "hoy la referencia es %s" % pl["spot"]))


def check_normals(zs, normals, index, normals_date, found):
    for code in zs:
        if code not in normals:
            add(found, "normal", code, "sin lo normal")
            continue
        fetched = (index.get(code) or {}).get("fetched")
        if normals_date and fetched and fetched > normals_date:
            add(found, "normal", code, "ERA5 bajado el %s, lo normal es del %s" % (fetched, normals_date))


def spot_count(found, check):
    return sum(len(v) for v in found.get(check, {}).values())


def report(zs, found, skipped):
    n = sum(len(z["s"]) for z in zs.values())
    lines = ["# Qué le falta a cada pico", "",
             "%s, %d picos en %d zonas (`tools/completo.py`, todos los días en completo.yml). Lo que se agrega llega "
             "solo en uno o dos días; lo que sigue acá después de eso necesita una mano." % (
                 datetime.date.today().isoformat(), n, len(zs)), "",
             "| | Zonas | Faltas | Qué lo arregla |", "|---|---|---|---|"]
    for key, name, fix in CHECKS:
        if key in skipped:
            lines.append("| %s | – | sin revisar | %s |" % (name, fix))
        else:
            lines.append("| %s | %d | %d | %s |" % (name, len(found.get(key, {})), spot_count(found, key), fix))
    for key, name, _ in CHECKS:
        if not found.get(key):
            continue
        lines += ["", "## %s" % name, ""]
        for code in sorted(found[key]):
            items = found[key][code]
            lines.append("- **%s** (%d): %s" % (code, len(items), "; ".join(items)))
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outlets", help="the mouths kept by tools/agua_dulce.py --outlets (else the release «bocas»)")
    ap.add_argument("--offline", action="store_true", help="without the releases")
    ap.add_argument("--out", default=os.path.join(ROOT, "validation"))
    a = ap.parse_args()
    zs = zones()
    found, skipped = {}, set()
    with open(os.path.join(ROOT, "seeds", "scale.csv"), newline="", encoding="utf-8") as f:
        check_scale(zs, {r["region"]: r for r in csv.DictReader(f)}, found)
    regions = nivel.regions()
    check_tides(zs, regions, found)
    check_levels(zs, regions, found)
    with open(os.path.join(ROOT, "validation", "spots.json"), encoding="utf-8") as f:
        check_cells(zs, json.load(f).get("cells") or [], found)
    with open(agua_dulce.OUT, encoding="utf-8") as f:
        published = json.load(f)["z"]
    with open(os.path.join(ROOT, "normals", "normals.json"), encoding="utf-8") as f:
        normals = json.load(f)
    with tempfile.TemporaryDirectory() as tmp:
        outlets = a.outlets
        if not outlets and not a.offline:
            try:
                outlets = download("bocas", ["outlets.json"], os.path.join(tmp, "bocas"))["outlets.json"]
            except (RuntimeError, KeyError) as e:
                print("bocas: %s" % e, file=sys.stderr)
        if outlets:
            with open(outlets) as f:
                check_mouths(zs, published, agua_dulce.bocas(json.load(f)), found)
        else:
            skipped.add("bocas")
        if a.offline:
            skipped |= {"salinidad", "era5"}
            check_normals(zs, normals, {}, None, found)
        else:
            sal = download("salinidad-historia", None, os.path.join(tmp, "historia"))
            with open(sal.pop("estado.json"), encoding="utf-8") as f:
                state = json.load(f)["s"]
            history = {}
            for name, path in sal.items():
                if name.endswith(".json") and name[:-5] in zs:
                    with open(path, encoding="utf-8") as f:
                        history[name[:-5]] = set(json.load(f).get("s", {}))
            daily = {}
            for name, path in download("salinidad", None, os.path.join(tmp, "dia")).items():
                if name.endswith(".json") and name[:-5] in zs:
                    with open(path, encoding="utf-8") as f:
                        daily[name[:-5]] = set(json.load(f).get("s", {}))
            check_salinity(zs, state, daily, history, found)
            index = json.loads(open(download("era5", ["index.json"], os.path.join(tmp, "era5"))["index.json"]).read())
            index = index.get("regions", {})
            check_era5(zs, index, found)
            commits = json.loads(gh("api", "repos/{owner}/{repo}/commits?path=normals/normals.json&per_page=1"))
            date = commits[0]["commit"]["committer"]["date"][:10] if commits else None
            check_normals(zs, normals, index, date, found)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "completo.md"), "w", encoding="utf-8") as f:
        f.write(report(zs, found, skipped))
    with open(os.path.join(a.out, "completo.json"), "w", encoding="utf-8") as f:
        json.dump({"date": datetime.date.today().isoformat(), "skipped": sorted(skipped), "faltan": found}, f,
                  ensure_ascii=False, indent=1, sort_keys=True)
    for key, name, _ in CHECKS:
        print("%-14s %s" % (name, "sin revisar" if key in skipped else "%d zonas, %d faltas" % (
            len(found.get(key, {})), spot_count(found, key))))


if __name__ == "__main__":
    main()
