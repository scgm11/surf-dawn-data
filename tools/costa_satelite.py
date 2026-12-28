#!/usr/bin/env python3
"""seeds/costa.json: the land round the few spots whose OpenStreetMap coastline is old or coarse (a bar that moved, a wide
dry beach left as sea, a lagoon nobody drew), out of a Sentinel-2 picture instead. tools/build_coast.py draws those with it.

The picture is the clearest of the last years over the spot (Sentinel-2 L2A, AWS open data, 10 m a pixel; contains modified
Copernicus Sentinel data): water is where the green is brighter than the near infrared (NDWI). Look at the result on the
satellite before pushing it. Needs numpy and shapely.

Usage: python3 tools/costa_satelite.py REGION/SPOT [REGION/SPOT ...] [--scene ID] [--no-islands]
"""
import argparse
import json
import math
import os
import struct
import sys
import urllib.request
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.lib import geo, seeds, shore  # noqa: E402

STAC = "https://earth-search.aws.element84.com/v1/search"
OUT = os.path.join(seeds.ROOT, "seeds", "costa.json")
PX = 10                      # metres a pixel
LEAST_M2 = 10000             # a patch of land or water smaller than this is noise (a boat, foam)


def _open(url, data=None, headers=None):
    with urllib.request.urlopen(urllib.request.Request(url, data, dict({"User-Agent": "surf-dawn-data/1.0"}, **(headers or {}))), timeout=60) as r:
        return r.read()


def _part(url, at, n):
    return _open(url, headers={"Range": "bytes=%d-%d" % (at, at + n - 1)})


def scenes(lat, lon):
    """[(id, EPSG of its grid, {band: URL}), ...] the clearest first."""
    q = {"collections": ["sentinel-2-l2a"], "intersects": {"type": "Point", "coordinates": [lon, lat]}, "limit": 10,
         "query": {"eo:cloud_cover": {"lt": 15}}, "datetime": "2024-01-01T00:00:00Z/..",
         "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}]}
    out = []
    for f in json.loads(_open(STAC, json.dumps(q).encode(), {"Content-Type": "application/json"}))["features"]:
        p, a = f["properties"], f["assets"]
        epsg = p.get("proj:epsg") or int(p["proj:code"].split(":")[1])
        if a["green"]["href"].startswith("https"):
            out.append((f["id"], epsg, {b: a[b]["href"] for b in ("green", "nir")}))
    return out


def _utm(lat, lon, epsg):
    """Metres of the points (arrays of degrees) in the UTM grid of an EPSG code (326zz north, 327zz south)."""
    a, e2 = 6378137.0, 0.00669437999014
    ep = e2 / (1 - e2)
    f = np.radians(lat)
    d = np.radians((lon - (epsg % 100 * 6 - 183) + 180) % 360 - 180)
    n = a / np.sqrt(1 - e2 * np.sin(f) ** 2)
    t, c, b = np.tan(f) ** 2, ep * np.cos(f) ** 2, np.cos(f) * d
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64) * f - (3 * e2 / 8 + 3 * e2 ** 2 / 32) * np.sin(2 * f) + 15 * e2 ** 2 / 256 * np.sin(4 * f))
    x = 0.9996 * n * (b + (1 - t + c) * b ** 3 / 6) + 500000
    y = 0.9996 * (m + n * np.tan(f) * (b ** 2 / 2 + (5 - t + 9 * c) * b ** 4 / 24))
    return x, y + (1e7 if epsg // 100 == 327 else 0)


def band(url, x, y):
    """The values of a band (a tiled 16-bit GeoTIFF) at the UTM points."""
    head = _part(url, 0, 65536)
    off, = struct.unpack("<I", head[4:8])
    tag = {}
    for i in range(struct.unpack("<H", head[off:off + 2])[0]):
        k, kind, n, v = struct.unpack("<HHII", head[off + 2 + 12 * i:off + 14 + 12 * i])
        code = {3: "H", 4: "I", 12: "d"}.get(kind)
        if code:
            size = struct.calcsize("<" + code) * n
            raw = head[off + 10 + 12 * i:off + 10 + 12 * i + size] if size <= 4 else (
                head[v:v + size] if v + size <= len(head) else _part(url, v, size))
            tag[k] = struct.unpack("<%d%s" % (n, code), raw)
    side, across = tag[322][0], -(-tag[256][0] // tag[322][0])
    col = ((x - tag[33922][3]) / tag[33550][0]).astype(int)
    row = ((tag[33922][4] - y) / tag[33550][1]).astype(int)
    out = np.zeros(x.shape, int)
    inside = (col >= 0) & (row >= 0) & (col < tag[256][0]) & (row < tag[257][0])
    for j, i in {(j, i) for j, i in zip(row[inside] // side, col[inside] // side)}:
        k = j * across + i
        if tag[325][k]:
            b = np.frombuffer(zlib.decompress(_part(url, tag[324][k], tag[325][k])), "<u2").reshape(side, side)
            if tag.get(317, (1,))[0] == 2:
                b = np.cumsum(b, axis=1, dtype="<u2")
            here = inside & (row // side == j) & (col // side == i)
            out[here] = b[row[here] % side, col[here] % side]
    return out


def land(lat, lon, scene, islands=True):
    """The rings of land round the spot, as shore.land gives them, or None where the scene has no data. islands: False
    leaves only the largest piece (a kelp forest looks like land)."""
    from shapely import Polygon, box, union_all
    m = np.arange(-shore.REACH_M - PX, shore.REACH_M + PX, PX) + PX / 2
    unxy = np.vectorize(lambda a, b: geo.unxy(lat, lon, a, b))
    ex, ny = np.meshgrid(m, m[::-1])
    la, lo = unxy(ex, ny)
    x, y = _utm(la, lo, scene[1])
    green, nir = (band(scene[2][b], x, y) for b in ("green", "nir"))
    if (green == 0).mean() > 0.01:
        return None
    dry = nir >= green
    h = PX / 2
    cells = [box(ex[0, i] - h, ny[j, 0] - h, ex[0, k] + h, ny[j, 0] + h)      # a row's run of land
             for j in range(len(m)) for i, k in _runs(dry[j])]
    circle = Polygon([(shore.REACH_M * math.cos(math.radians(a)), shore.REACH_M * math.sin(math.radians(a))) for a in range(0, 360, shore.ARC_DEG)])
    g = union_all(cells).buffer(PX, join_style="mitre").buffer(-2 * PX).buffer(PX).intersection(circle)
    out = []
    parts = sorted(getattr(g, "geoms", [g]), key=lambda p: -p.area)
    for p in parts if islands else parts[:1]:
        if p.geom_type == "Polygon" and p.area >= LEAST_M2:
            out += [list(r.coords) for r in (p.exterior, *(q for q in p.interiors if Polygon(q).area >= LEAST_M2))]
    return [[int(round(v)) for q in r for v in q] for r in (shore._ring(r) for r in out) if r]


def _runs(row):
    """(first, last) of each run of True."""
    edge = np.flatnonzero(np.diff(np.concatenate(([0], row.astype(int), [0]))))
    return [(a, b - 1) for a, b in zip(edge[0::2], edge[1::2])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spots", nargs="+")
    ap.add_argument("--scene")
    ap.add_argument("--no-islands", action="store_true")
    a = ap.parse_args()
    kept = {}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            kept = json.load(f)
    for spot in a.spots:
        region, name = spot.split("/", 1)
        with open(os.path.join(seeds.ROOT, "spots", "r", region + ".json"), encoding="utf-8") as f:
            r = next(r for r in json.load(f)["s"] if r[0] == name)
        for s in scenes(r[1], r[2]):
            rings = land(r[1], r[2], s, not a.no_islands) if a.scene in (None, s[0]) else None
            if rings is not None:
                kept[spot] = {"escena": s[0], "s": [r[1], r[2]] + rings}
                print(spot, s[0], len(rings), "anillos")
                break
        else:
            print("sin escena para", spot, file=sys.stderr)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join("%s:%s" % (json.dumps(k, ensure_ascii=False), json.dumps(kept[k], separators=(",", ":")))
                                   for k in sorted(kept)) + "\n}\n")


if __name__ == "__main__":
    main()
