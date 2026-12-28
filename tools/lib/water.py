"""Inland water of OpenStreetMap (rivers, lagoons, lakes, docks) round a spot, for the chart the phones draw it on.

The coastline (osm.py) closes the mouth of a river or a harbour with a line from shore to shore, so what is behind it
would be land. It comes from OpenFreeMap's vector tiles (the map of the apps; OpenMapTiles' layer `water`, whose polygons
at zoom 14 are OSM's to some 0.6 m), one at a time and cached in tools/.osm_cache/agua/ (CI keeps the folder), as
[[ring, ...], ...]: a polygon's outline and its islands, each x, y, x, y... in 1/4096 of a tile. Not the sea (the
coastline has it), the swimming pools nor the lakes that are dry part of the year (a river that is, yes: its mouth has
water more often than not).
"""
import gzip
import json
import math
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from . import geo, osm

TILES = os.path.join(osm.CACHE, "agua")
INDEX = "https://tiles.openfreemap.org/planet"
Z = 14
EXTENT = 4096
SKIP = ("ocean", "swimming_pool")
_URL = []


def _get(url):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=osm.UA), timeout=60) as r:
                d = r.read()
            return gzip.decompress(d) if d[:2] == b"\x1f\x8b" else d
        except urllib.error.HTTPError as e:
            if e.code in (204, 404):                 # a tile with nothing in it
                return b""
            err = e
        except OSError as e:
            err = e
        time.sleep(2 + 4 * attempt)
    raise RuntimeError("no inland water (%s)" % str(err)[:80])


def _varint(b, i):
    x = s = 0
    while True:
        c = b[i]
        i += 1
        x |= (c & 127) << s
        s += 7
        if c < 128:
            return x, i


def _fields(b):
    """(number, value) of a protobuf message's fields: an int or its bytes."""
    i = 0
    while i < len(b):
        k, i = _varint(b, i)
        if k & 7 == 0:
            v, i = _varint(b, i)
        else:
            n, i = _varint(b, i) if k & 7 == 2 else (4 if k & 7 == 5 else 8, i)
            v = b[i:i + n]
            i += n
        yield k >> 3, v


def _packed(b):
    out, i = [], 0
    while i < len(b):
        v, i = _varint(b, i)
        out.append(v)
    return out


def _polygons(tile):
    """The inland water of a vector tile (bytes), as it is cached."""
    out = []
    for f, layer in _fields(tile):
        if f != 3:
            continue
        lf = list(_fields(layer))
        if dict(lf)[1] != b"water":
            continue
        keys = [v.decode() for k, v in lf if k == 3]
        vals = [next(iter(_fields(v)))[1] for k, v in lf if k == 4]
        scale = EXTENT / next((v for k, v in lf if k == 5), EXTENT)
        for k, feature in lf:
            if k != 2:
                continue
            ff = dict(_fields(feature))
            tags = _packed(ff.get(2, b""))
            p = {keys[a]: vals[b] for a, b in zip(tags[0::2], tags[1::2])}
            kind = p.get("class", b"").decode()
            if ff.get(3) != 3 or kind in SKIP or (p.get("intermittent") and kind != "river"):
                continue
            rings, g, i, x, y = [], _packed(ff[4]), 0, 0, 0
            while i < len(g):
                cmd, n = g[i] & 7, g[i] >> 3
                i += 1
                if cmd == 7:
                    continue
                for _ in range(n):
                    x += (g[i] >> 1) ^ -(g[i] & 1)
                    y += (g[i + 1] >> 1) ^ -(g[i + 1] & 1)
                    i += 2
                    if cmd == 1:
                        rings.append([])
                    rings[-1] += [round(x * scale), round(y * scale)]
            for r in rings:                          # an outline goes clockwise on the screen (y down); an island, against
                q = list(zip(r[0::2], r[1::2]))
                if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 or not out:
                    out.append([r])
                else:
                    out[-1].append(r)
    return out


def _tile(t, offline=False):
    path = os.path.join(TILES, "%d_%d.json" % t)
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        pass
    if offline:
        raise RuntimeError("tile %d/%d of the inland water not cached" % t)
    if not _URL:
        _URL.append(json.loads(_get(INDEX))["tiles"][0])
    got = _polygons(_get(_URL[0].replace("{z}", str(Z)).replace("{x}", str(t[0])).replace("{y}", str(t[1]))))
    os.makedirs(TILES, exist_ok=True)
    with open(path + ".tmp%d" % os.getpid(), "w") as f:
        json.dump(got, f, separators=(",", ":"))
    os.replace(f.name, path)
    return got


def _xy(lat, lon):
    n = 1 << Z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def tiles_for(lat, lon, reach):
    """The tiles (x, y) within reach metres of a spot."""
    d, e = reach / 110540.0, reach / (110540.0 * math.cos(math.radians(lat)))
    (x0, y0), (x1, y1) = _xy(lat + d, lon - e), _xy(lat - d, lon + e)
    return [(x % (1 << Z), y, x) for x in range(math.floor(x0), math.floor(x1) + 1) for y in range(math.floor(y0), math.floor(y1) + 1)]


def fetch(points, reach, offline=False):
    """The tiles round the points in the cache, the ones missing downloaded; RuntimeError when one is not to be had."""
    want = sorted({t[:2] for lat, lon in points for t in tiles_for(lat, lon, reach)})
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda t: _tile(t, offline), want))


def around(lat, lon, reach):
    """The inland water round a spot, [[ring, ...], ...]: the points [(x, y), ...] in metres east and north of it."""
    xy, n, out = geo.local_xy(lat, lon), 1 << Z, []
    for tx, ty, x in tiles_for(lat, lon, reach):
        for poly in _tile((tx, ty)):
            out.append([[xy(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (ty + b / EXTENT) / n)))),
                            (x + a / EXTENT) / n * 360 - 180) for a, b in zip(r[0::2], r[1::2])] for r in poly])
    return out
