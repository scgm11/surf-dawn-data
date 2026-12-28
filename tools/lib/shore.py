"""The land around a spot, for the chart the phones draw it on (surf-dawn, Draw.chart): the OpenStreetMap coastline
within REACH_M of the spot as closed rings of land, in whole metres east and north of it.

land() cuts the coastline with a circle round the spot and closes each piece along the circle (OSM draws a coastline
with the land on its left, so from where a piece leaves the circle the land goes on counterclockwise until the next one
comes in). The circle is outside of what the phones show, so the edges that are not coast are never seen. The rings are
filled even-odd: one inside another is water (a lagoon, or a bay whose mouth is out of the circle).

The coastline crosses the mouths of rivers and harbours from shore to shore: the inland water (water.py) is taken out of
the land, with shapely.
"""
import math

from tools.lib import geo

REACH_M = 860                # the circle the coastline is cut with: the phones show up to some 740 m from the spot
STEP_M = 5                   # a point this close to the line of its neighbours goes (at the largest size, half a point)
LEAST_M2 = 300               # a rock smaller than this is not drawn
ARC_DEG = 15                 # a point every this much along the circle
STREAM_M = 10                # inland water narrower than this is not drawn
POND_M2 = 10000              # nor smaller than this
SEAM_M = 1.5                 # the inland water a little wider, so no thread of land is left where it meets the sea


def _cut(line, r=REACH_M):
    """The pieces [(x, y), ...] of a line inside the circle of radius r, and whether each is a closed ring."""
    out, piece = [], []
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        a = dx * dx + dy * dy
        if a == 0:
            continue
        b, c = ax * dx + ay * dy, ax * ax + ay * ay - r * r
        disc = b * b - a * c
        if disc <= 0:
            t0, t1 = 1.0, 0.0                    # never in
        else:
            s = math.sqrt(disc)
            t0, t1 = max(0.0, (-b - s) / a), min(1.0, (-b + s) / a)
        if t0 >= t1:
            if len(piece) > 1:
                out.append(piece)
            piece = []
            continue
        if t0 > 0 or not piece:
            if len(piece) > 1:
                out.append(piece)
            piece = [(ax + dx * t0, ay + dy * t0) if t0 > 0 else (ax, ay)]
        if t1 < 1:
            out.append(piece + [(ax + dx * t1, ay + dy * t1)])
            piece = []
        else:
            piece.append((bx, by))               # as it is: a ring's two ends are the same point
    if len(piece) > 1:
        out.append(piece)
    if len(out) > 1 and line[0] == line[-1] and out[0][0] == line[0] and out[-1][-1] == line[-1]:
        out[0] = out.pop() + out[0][1:]          # a ring begun inside the circle: its two ends are one piece
    return out


def _thin(p, tol=STEP_M):
    """Douglas-Peucker."""
    keep = [False] * len(p)
    keep[0] = keep[-1] = True
    todo = [(0, len(p) - 1)]
    while todo:
        i, j = todo.pop()
        (ax, ay), (bx, by) = p[i], p[j]
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy)
        far, k = tol, None
        for m in range(i + 1, j):
            x, y = p[m][0] - ax, p[m][1] - ay
            d = abs(x * dy - y * dx) / n if n else math.hypot(x, y)
            if d > far:
                far, k = d, m
        if k is not None:
            keep[k] = True
            todo += [(i, k), (k, j)]
    return [q for q, ok in zip(p, keep) if ok]


def _ring(p):
    """A closed ring thinned (its first point not said again), None when it is too small to draw."""
    k = max(range(len(p)), key=lambda i: math.hypot(p[i][0] - p[0][0], p[i][1] - p[0][1]))
    q = _thin(p[:k + 1]) + _thin(p[k:])[1:-1]
    return q if len(q) > 2 and abs(area(q)) >= LEAST_M2 else None


def area(p):
    """Its area, m2: positive counterclockwise (land, as OSM draws it)."""
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def _inland(water):
    """The inland water worth drawing out of water.around's polygons (shapely), or None."""
    if not water:
        return None
    from shapely import Polygon, make_valid, union_all
    circle = Polygon([(REACH_M * math.cos(math.radians(a)), REACH_M * math.sin(math.radians(a))) for a in range(0, 360, 5)])
    w = union_all([make_valid(Polygon(p[0], [r for r in p[1:] if len(r) > 2])) for p in water if len(p[0]) > 2])
    w = w.intersection(circle).buffer(-STREAM_M / 2).buffer(STREAM_M / 2 + SEAM_M)
    parts = [g for g in getattr(w, "geoms", [w]) if g.area >= POND_M2]
    return union_all(parts) if parts else None


def _dry(rings, water):
    """The rings, filled even-odd, without the water: rings again."""
    from shapely import Polygon, make_valid
    ground = Polygon()
    for r in rings:
        ground = ground.symmetric_difference(make_valid(Polygon(r)))
    ground = ground.difference(water)
    out = []
    for g in getattr(ground, "geoms", [ground]):
        if g.geom_type == "Polygon" and not g.is_empty:
            out += [list(r.coords) for r in (g.exterior, *g.interiors)]
    return out


def land(ways, lat, lon, water=()):
    """[[x, y, x, y, ...], ...] the rings of land round the spot, m east and north of it; [] when it is all water (a reef
    far from the coast); None when the coastline does not close (a line that ends inside the circle). water: the inland
    water round it (water.around), which is not land."""
    xy = geo.local_xy(lat, lon)
    inland = _inland(water)
    rings, open_ = [], []
    for w in ways:
        g = w["g"]
        for p in _cut([xy(a, b) for a, b in g]):
            if math.hypot(p[0][0] - p[-1][0], p[0][1] - p[-1][1]) < 0.01:
                rings.append(p)
            elif abs(math.hypot(*p[0]) - REACH_M) > 1 or abs(math.hypot(*p[-1]) - REACH_M) > 1:
                return None
            else:
                open_.append(p if inland else _thin(p))
    turn = lambda q: math.degrees(math.atan2(q[1], q[0])) % 360                   # noqa: E731
    left = sorted(open_, key=lambda p: turn(p[0]))
    closed = []
    while left:
        ring = list(left.pop(0))
        first = turn(ring[0])
        while True:
            at = turn(ring[-1])
            home = (first - at) % 360
            nxt = min(left, key=lambda p: (turn(p[0]) - at) % 360, default=None)
            go = home if nxt is None else min(home, (turn(nxt[0]) - at) % 360)
            for k in range(1, int(math.ceil(go / ARC_DEG))):                       # along the circle
                a = math.radians(at + k * ARC_DEG)
                ring.append((REACH_M * math.cos(a), REACH_M * math.sin(a)))
            if nxt is None or go == home:
                break
            left.remove(nxt)
            ring += nxt
        closed.append(ring)
    small = rings if inland else [r for r in (_ring(p) for p in rings) if r]
    if not closed and small and area(max(small, key=lambda r: abs(area(r)))) < 0:
        # water inside land with no coast to the circle: all of it is land but that
        closed.append([(REACH_M * math.cos(math.radians(a)), REACH_M * math.sin(math.radians(a))) for a in range(0, 360, ARC_DEG)])
    if inland:
        closed, small = [r for r in (_ring(p) for p in _dry(closed + small, inland)) if r], []
    out = []
    for r in closed + small:
        flat = []
        for x, y in r:
            q = [int(round(x)), int(round(y))]
            if flat[-2:] != q:
                flat += q
        if len(flat) >= 6:
            out.append(flat)
    return out
