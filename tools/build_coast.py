#!/usr/bin/env python3
"""spots/costa/<REGION>.json (docs/formatos.md): the land round each spot of a region, for the chart the phones draw it on.

From the regions as they are published (spots/r/), so after tools/build_zones.py, whose coastline tiles it reads
(tools/lib/osm.py; the rings, tools/lib/shore.py). A file changes only when a coast of the region does, a spot is new or
one moved: novedades.json says when («costas»), and the phones ask again for the ones they keep.

Usage: python3 tools/build_coast.py [--regions CODE ...] [--offline]
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.lib import osm, seeds, shore  # noqa: E402

SPOTS = os.path.join(seeds.ROOT, "spots")
OUT = os.path.join(SPOTS, "costa")
NEAR = 0.01                  # degrees of latitude: more than shore.REACH_M


def region(z, offline=False):
    """(the file of region z, the spots whose coastline does not close); None without its coastline."""
    ways = osm.coastline(z["id"], [(r[1], r[2]) for r in z["s"]], offline=offline)
    if ways is None:
        return None
    lats = [(min(p[0] for p in w["g"]), max(p[0] for p in w["g"]), w) for w in ways]
    out, bad = {}, []
    for r in z["s"]:
        rings = shore.land([w for lo, hi, w in lats if lo - NEAR < r[1] < hi + NEAR], r[1], r[2])
        if rings is None:
            bad.append(r[0])
        else:
            out[r[0]] = [r[1], r[2]] + rings
    return {"id": z["id"], "s": out}, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--regions", nargs="*")
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    codes = [os.path.basename(p)[:-5] for p in sorted(glob.glob(os.path.join(SPOTS, "r", "*.json")))]
    spots = size = 0
    for code in a.regions or codes:
        with open(os.path.join(SPOTS, "r", code + ".json"), encoding="utf-8") as f:
            z = json.load(f)
        try:
            got = region(z, a.offline)
        except RuntimeError as e:                    # no coastline to be had: the file of before stays
            got = None
            print("warning: %s: %s" % (code, e))
        if got is None:
            print("warning: %s: no coastline, kept as it was" % code)
            continue
        body, bad = got
        for name in bad:
            print("warning: %s/%s: its coastline does not close, no chart" % (code, name))
        text = json.dumps(body, ensure_ascii=False, separators=(",", ":"))
        with open(os.path.join(OUT, code + ".json"), "w", encoding="utf-8") as f:
            f.write(text)
        spots += len(body["s"])
        size += len(text.encode())
    if not a.regions:
        for p in glob.glob(os.path.join(OUT, "*.json")):
            if os.path.basename(p)[:-5] not in codes:
                os.remove(p)                         # a region that is gone
    print("%d spots, %d bytes" % (spots, size))


if __name__ == "__main__":
    main()
