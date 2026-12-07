#!/usr/bin/env python3
"""The fresh water near every spot: the river mouth that weighs most on it, for the sea's salinity on the phones
(tools/salinidad.py, docs/formatos.md, "La salinidad del mar").

The mouths are HydroRIVERS v10's (HydroSHEDS, www.hydrosheds.org): every reach that ends at the sea (NEXT_DOWN 0, not
endorheic), where it ends and its mean flow (DIS_AV_CMS, m3/s). For each spot of spots/r/ the one with the most flow
over its distance squared within 15 km (a plume spreads in two dimensions), and its class:

- boca: 1.5 km or nearer, 3 m3/s or more;
- cerca: 5 km or nearer, 10 m3/s or more (or a lagoon's bar: below);
- grande: 300 m3/s or more, 15 km or nearer;
- the rest are left out (far from any).

HydroSHEDS takes some coastal lagoons for the sea and puts the mouth where a stream enters the lagoon. Uruguay's are
set by hand in FIXED (the lagoons of OpenStreetMap, water=lagoon,
and the canal Andreoni, which HydroRIVERS lacks), with the names of the streams; elsewhere a mouth has no name.

Writes salinidad/bocas.json: {"v": 1, "z": {zone: {spot: [class, km, mean m3/s, lat, lon, name]}}}; lat and lon are
where tools/salinidad.py asks GloFAS for the day's flow (null where there is no stream to ask), the name null when
unknown. Runs on a computer with HydroRIVERS unzipped (the continents' shapefiles, some 1.5 GB) and pyshp, when spots
are added; the outlets can be kept with --outlets FILE (written if missing) to run again in seconds:

    python3 tools/agua_dulce.py HYDRORIVERS_DIR [--outlets outlets.json]
"""
import argparse
import glob
import json
import math
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "salinidad", "bocas.json")
REACH = 15.0                     # km: mouths farther than this are not looked at
BOCA = (1.5, 3.0)                # km at most, m3/s at least
CERCA = (5.0, 10.0)
GRANDE = 300.0                   # m3/s at least, within REACH

# Uruguay, spot by spot: class, km, mean m3/s, where to ask GloFAS, the name. The
# lagoons' bars open and close; closed, no fresh water comes out, and nothing says when.
PANDO = (15.1, -34.79375, -55.87292, "Arroyo Pando")
SOLIS_CHICO = (12.5, -34.75625, -55.69792, "Arroyo Solís Chico")
SOLIS_GRANDE = (30.6, -34.78958, -55.39792, "Arroyo Solís Grande")
POTRERO = (16.6, -34.87708, -55.07708, "Arroyo del Potrero")
MALDONADO = (29.1, -34.91042, -54.86875, "Arroyo Maldonado")
FIXED = {
    "UY-CAN": {
        "ARROYO PANDO": ("boca", 0.8) + PANDO,
        "EL PINAR": ("cerca", 3.8) + PANDO,
        "SALINAS": ("cerca", 3.5) + PANDO,
        "LA FLORESTA": ("boca", 0.9) + SOLIS_CHICO,
        "LAS TOSCAS": ("cerca", 4.0) + SOLIS_CHICO,
        "PARQUE DEL PLATA": ("cerca", 1.6) + SOLIS_CHICO,
        "JAUREGUIBERRY": ("boca", 0.6) + SOLIS_GRANDE,
        "B. ARGENTINO": ("cerca", 4.3) + SOLIS_GRANDE,
    },
    "UY-MAL": {
        "TÍO TOM": ("boca", 0.2) + POTRERO,
        "OCEAN PARK": ("cerca", 3.1) + POTRERO,
        "LA BOCA": ("boca", 1.0) + MALDONADO,
        "LA MARTINEZ": ("boca", 0.9) + MALDONADO,
        "LA POSTA": ("boca", 1.2) + MALDONADO,
        "PARADA 20": ("cerca", 4.0) + MALDONADO,
        "PARADA 30": ("cerca", 1.9) + MALDONADO,
        "LA BOYA": ("cerca", 1.7) + MALDONADO,
        "MONTOYA": ("cerca", 2.1) + MALDONADO,
        "MANANTIALES": ("cerca", 4.1) + MALDONADO,
        "TERRAZAS": ("cerca", 4.3) + MALDONADO,
        "BIKINI": ("cerca", 3.9) + MALDONADO,
        "EL PEPE": ("cerca", 2.2, 10.4, -34.80625, -54.69792, "Laguna José Ignacio"),
        "JOSÉ IGNACIO": ("cerca", 2.9, None, None, None, "Laguna Garzón"),
    },
    "UY-ROC": {
        "LAGUNA DE ROCHA": ("boca", 0.2, 18.0, -34.57708, -54.28542, "Laguna de Rocha"),
        "VALIZAS": ("boca", 0.0, 19.2, -34.33542, -53.78958, "Arroyo Valizas"),
        "CERRO VERDE": ("cerca", 4.7, None, None, None, "Canal Andreoni"),
        "BARRA DEL CHUY": ("boca", 0.2, 10.1, -33.75208, -53.38125, "Arroyo Chuy"),
    },
}


def outlets(src):
    """Every reach that ends at the sea: (lat, lon, mean m3/s), its last point being the mouth."""
    import shapefile                                     # pyshp
    out = []
    for shp in sorted(glob.glob(os.path.join(src, "**", "*.shp"), recursive=True)):
        r = shapefile.Reader(shp)
        names = [f[0] for f in r.fields[1:]]
        nxt, endo, dis = names.index("NEXT_DOWN"), names.index("ENDORHEIC"), names.index("DIS_AV_CMS")
        for k, rec in enumerate(r.iterRecords()):
            if rec[nxt] == 0 and rec[endo] == 0:
                lon, lat = r.shape(k).points[-1]
                out.append((round(lat, 5), round(lon, 5), rec[dis]))
        print(os.path.basename(shp), len(out), flush=True)
    return out


def km(a, b, c, d):
    x = math.radians(d - b) * math.cos(math.radians((a + c) / 2))
    return 6371 * math.hypot(x, math.radians(c - a))


def classify(lat, lon, grid):
    """The mouth that weighs most at (lat, lon) and its class, or None."""
    near = []
    gi, gj = int(math.floor(lat * 5)), int(math.floor(lon * 5))
    for i in range(gi - 1, gi + 2):
        for j in range(gj - 1, gj + 2):
            for o in grid.get((i, j), ()):
                d = km(lat, lon, o[0], o[1])
                if d <= REACH and o[2] > 0:
                    near.append((d, o[2], o[0], o[1]))
    if not near:
        return None
    d, q, a, b = max(near, key=lambda n: n[1] / max(n[0], 0.3) ** 2)
    big = max(near, key=lambda n: n[1])
    if d <= BOCA[0] and q >= BOCA[1]:
        cls = "boca"
    elif d <= CERCA[0] and q >= CERCA[1]:
        cls = "cerca"
    elif big[1] >= GRANDE:
        cls, d, q, a, b = "grande", big[0], big[1], big[2], big[3]
    else:
        return None
    return [cls, round(d, 1), round(q, 1), a, b, None]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("hydrorivers", nargs="?", help="HydroRIVERS v10 unzipped (the continents' shapefiles)")
    ap.add_argument("--outlets", help="the outlets kept as JSON (written if missing)")
    a = ap.parse_args()
    if a.outlets and os.path.exists(a.outlets):
        outs = json.load(open(a.outlets))
    else:
        outs = outlets(a.hydrorivers)
        if a.outlets:
            json.dump(outs, open(a.outlets, "w"))
    grid = {}
    for o in outs:
        grid.setdefault((int(math.floor(o[0] * 5)), int(math.floor(o[1] * 5))), []).append(o)
    z = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "spots", "r", "*.json"))):
        d = json.load(open(f))
        zone = d["id"]
        for s in d["s"]:
            if zone.startswith("UY-"):
                m = FIXED.get(zone, {}).get(s[0])          # Uruguay is all in FIXED
                m = list(m) if m else None
            else:
                m = classify(s[1], s[2], grid)
            if m:
                z.setdefault(zone, {})[s[0]] = m
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write('{"v":1,"z":{\n')
        f.write(",\n".join(json.dumps(k, ensure_ascii=False) + ":" + json.dumps(v, ensure_ascii=False, separators=(",", ":"))
                           for k, v in sorted(z.items())))
        f.write("\n}}\n")
    n = [m[0] for v in z.values() for m in v.values()]
    print("bocas %d, cerca %d, grande %d, en %d zonas" % (n.count("boca"), n.count("cerca"), n.count("grande"), len(z)))


if __name__ == "__main__":
    main()
