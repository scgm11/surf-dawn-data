#!/usr/bin/env python3
"""The fresh water near every spot: the river mouth that weighs most on it, for the sea's salinity on the phones
(tools/salinidad.py, docs/formatos.md, "La salinidad del mar").

The mouths are HydroRIVERS v10's (HydroSHEDS, www.hydrosheds.org): every reach that ends at the sea (NEXT_DOWN 0, not
endorheic), where it ends and its mean flow (DIS_AV_CMS, m3/s). For each spot of spots/r/, of the mouths whose plume
reaches it, the one with the most flow over its distance squared (a plume spreads in two dimensions), and its class:

- a mouth's reach is half a km by the square root of its mean flow (the area of a plume grows with the water it
  brings), from 1 km to 15: the Arroyo Maldonado's 29 m3/s, 2.7 km; the Adour's 372, 9.6 km; a lagoon's bar without a
  flow, 1.5 km;
- boca: within its reach and 1.5 km or nearer, 3 m3/s or more;
- cerca: within its reach, farther than 1.5 km;
- the rest are left out: no river weighs on them (8/12/2026, the user: «que el tema agua salada sea a los picos que
  realmente lo afecten»; until then cerca was any 10 m3/s within 5 km, and grande any 300 m3/s within 15 km).

HydroSHEDS takes some coastal lagoons for the sea and puts the mouth where a stream enters the lagoon. Uruguay's are
set by hand in FIXED (the lagoons of OpenStreetMap, water=lagoon,
and the canal Andreoni, which HydroRIVERS lacks), with the names of the streams; elsewhere a mouth has no name. It also
gives a flow to some quebradas of desert coasts that are dry most of the year: those are left out in DRY.

Writes salinidad/bocas.json: {"v": 1, "z": {zone: {spot: [class, km, mean m3/s, lat, lon, name]}}}; lat and lon are
where tools/salinidad.py asks GloFAS for the day's flow (null where there is no stream to ask), the name null when
unknown. Runs on a computer with HydroRIVERS unzipped (the continents' shapefiles, some 1.5 GB) and pyshp; the outlets
can be kept with --outlets FILE (written if missing) to run again in seconds. That is done once, on a computer (the
site does not serve Actions), with the eight continents, into the release «bocas» (gh release upload bocas
outlets.json); zones.yml runs it with them every time it builds the zones, so a spot added gets its mouth by itself:

    python3 tools/agua_dulce.py HYDRORIVERS_DIR [--outlets outlets.json]

With --clases, without HydroRIVERS: the classes again from bocas.json's own km and flow, after a change of the rule.
"""
import argparse
import glob
import json
import math
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "salinidad", "bocas.json")
REACH = 15.0                     # km: mouths farther than this are not looked at, and no plume reaches farther
BOCA = (1.5, 3.0)                # km at most, m3/s at least
DRY = {                          # HydroRIVERS' mouths that bring no water most of the year: (lat, lon) as in its outlets
    (-12.52708, -76.76458),      # the Quebrada de Chilca (Lima), 3.3 m3/s by HydroSHEDS (14/12/2026)
}

# Uruguay, spot by spot: km, mean m3/s, where to ask GloFAS, the name; the class is kind()'s, and a spot out of its
# mouth's reach is left out. The lagoons' bars open and close; closed, no fresh water comes out, and nothing says when.
PANDO = (15.1, -34.79375, -55.87292, "Arroyo Pando")
SOLIS_CHICO = (12.5, -34.75625, -55.69792, "Arroyo Solís Chico")
SOLIS_GRANDE = (30.6, -34.78958, -55.39792, "Arroyo Solís Grande")
POTRERO = (16.6, -34.87708, -55.07708, "Arroyo del Potrero")
MALDONADO = (29.1, -34.91042, -54.86875, "Arroyo Maldonado")
FIXED = {
    "UY-CAN": {
        "ARROYO PANDO": (0.8,) + PANDO,
        "EL PINAR": (3.8,) + PANDO,
        "SALINAS": (3.5,) + PANDO,
        "LA FLORESTA": (0.9,) + SOLIS_CHICO,
        "LAS TOSCAS": (4.0,) + SOLIS_CHICO,
        "PARQUE DEL PLATA": (1.6,) + SOLIS_CHICO,
        "JAUREGUIBERRY": (0.6,) + SOLIS_GRANDE,
        "B. ARGENTINO": (4.3,) + SOLIS_GRANDE,
    },
    "UY-MAL": {
        "TÍO TOM": (0.2,) + POTRERO,
        "OCEAN PARK": (3.1,) + POTRERO,
        "LA BOCA": (1.0,) + MALDONADO,
        "LA MARTINEZ": (0.9,) + MALDONADO,
        "LA POSTA": (1.2,) + MALDONADO,
        "PARADA 20": (4.0,) + MALDONADO,
        "PARADA 30": (1.9,) + MALDONADO,
        "LA BOYA": (1.7,) + MALDONADO,
        "MONTOYA": (2.1,) + MALDONADO,
        "MANANTIALES": (4.1,) + MALDONADO,
        "TERRAZAS": (4.3,) + MALDONADO,
        "BIKINI": (3.9,) + MALDONADO,
        "EL PEPE": (2.2, 10.4, -34.80625, -54.69792, "Laguna José Ignacio"),
        "JOSÉ IGNACIO": (2.9, None, None, None, "Laguna Garzón"),
    },
    "UY-ROC": {
        "LAGUNA DE ROCHA": (0.2, 18.0, -34.57708, -54.28542, "Laguna de Rocha"),
        "VALIZAS": (0.0, 19.2, -34.33542, -53.78958, "Arroyo Valizas"),
        "CERRO VERDE": (4.7, None, None, None, "Canal Andreoni"),
        "BARRA DEL CHUY": (0.2, 10.1, -33.75208, -53.38125, "Arroyo Chuy"),
    },
}


def reach(q):
    """How far a mouth's plume weighs, km: half a km by the square root of its mean flow (m3/s), from 1 to REACH; a
    lagoon's bar without a flow, a boca's."""
    if q is None:
        return BOCA[0]
    return min(REACH, max(1.0, 0.5 * math.sqrt(q)))


def kind(d, q):
    """A mouth d km from a spot, of q m3/s: "boca" (1.5 km or nearer), "cerca" (farther, within its reach) or None."""
    if (q is not None and q < BOCA[1]) or d > reach(q):
        return None
    return "boca" if d <= BOCA[0] else "cerca"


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
                if d <= REACH and o[2] > 0 and (o[0], o[1]) not in DRY and kind(d, o[2]):
                    near.append((d, o[2], o[0], o[1]))
    if not near:
        return None
    d, q, a, b = max(near, key=lambda n: n[1] / max(n[0], 0.3) ** 2)
    return [kind(d, q), round(d, 1), round(q, 1), a, b, None]


def fixed(zone, spot):
    """A spot of Uruguay's FIXED with its class, or None (none there, or out of its mouth's reach)."""
    m = FIXED.get(zone, {}).get(spot)
    k = m and kind(m[0], m[1])
    return [k] + list(m) if k else None


def reclass():
    """bocas.json's classes again from its own km and flow (--clases), for a new rule without HydroRIVERS."""
    z = json.load(open(OUT))["z"]
    out = {}
    for zone, spots in z.items():
        for spot, m in spots.items():
            m = fixed(zone, spot) if zone.startswith("UY-") else ([kind(m[1], m[2])] + m[1:] if kind(m[1], m[2]) else None)
            if m:
                out.setdefault(zone, {})[spot] = m
    return out


def write(z):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write('{"v":1,"z":{\n')
        f.write(",\n".join(json.dumps(k, ensure_ascii=False) + ":" + json.dumps(v, ensure_ascii=False, separators=(",", ":"))
                           for k, v in sorted(z.items())))
        f.write("\n}}\n")
    n = [m[0] for v in z.values() for m in v.values()]
    print("bocas %d, cerca %d, en %d zonas" % (n.count("boca"), n.count("cerca"), len(z)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("hydrorivers", nargs="?", help="HydroRIVERS v10 unzipped (the continents' shapefiles)")
    ap.add_argument("--outlets", help="the outlets kept as JSON (written if missing)")
    ap.add_argument("--clases", action="store_true", help="the classes again from bocas.json, without HydroRIVERS")
    a = ap.parse_args()
    if a.clases:
        write(reclass())
        return
    if a.outlets and os.path.exists(a.outlets):
        outs = json.load(open(a.outlets))
    else:
        outs = outlets(a.hydrorivers)
        if a.outlets:
            json.dump(outs, open(a.outlets, "w"))
    write(bocas(outs))


def bocas(outs):
    """bocas.json's zones for every spot of spots/r/, from the mouths outs (tools/completo.py asks it too)."""
    grid = {}
    for o in outs:
        grid.setdefault((int(math.floor(o[0] * 5)), int(math.floor(o[1] * 5))), []).append(o)
    z = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "spots", "r", "*.json"))):
        d = json.load(open(f))
        zone = d["id"]
        for s in d["s"]:
            m = fixed(zone, s[0]) if zone.startswith("UY-") else classify(s[1], s[2], grid)  # Uruguay is all in FIXED
            if m:
                z.setdefault(zone, {})[s[0]] = m
    return z


if __name__ == "__main__":
    main()
