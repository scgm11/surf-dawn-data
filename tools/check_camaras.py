"""camaras/camaras.json: las cámaras en vivo de los picos que muestran los teléfonos (docs/formatos.md, «Cámaras»), y
videos/videos.json, los videos de los picos, que tienen el mismo formato («Videos de los picos»).

Revisa que se lea como la leen las apps: una lista de {"spot", "name", "url"}, cada pico con su id de las semillas
(REGIÓN/nombre, como en seeds/spots/<REGIÓN>.csv), la página en https y, en un mismo pico, un nombre distinto por
cámara (es lo que dice el menú). "youtube", el id del video en vivo, va solo en las que su dueño deja incrustar. Una cámara mal escrita la saltean las apps; una lista que no se lee, también: muestran
la que traen.

    python3 tools/check_camaras.py                        # las cámaras
    python3 tools/check_camaras.py videos/videos.json     # los videos
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join("camaras", "camaras.json")


def spot_ids(root):
    ids = set()
    for path in glob.glob(os.path.join(root, "seeds", "spots", "*.csv")):
        region = os.path.basename(path)[:-4]
        with open(path, encoding="utf-8") as f:
            ids.update(region + "/" + r["name"] for r in csv.DictReader(f))
    return ids


def problems(cams, ids):
    if not isinstance(cams, list):
        return ["no es una lista"]
    out, seen = [], set()
    for i, c in enumerate(cams, 1):
        if not isinstance(c, dict) or not all(isinstance(c.get(k), str) and c.get(k) for k in ("spot", "name", "url")):
            out.append("%d: le falta spot, name o url" % i)
            continue
        if c["spot"] not in ids:
            out.append("%d: no hay pico %s en seeds/spots" % (i, c["spot"]))
        if not c["url"].startswith("https://"):
            out.append("%d: la página no es https: %s" % (i, c["url"]))
        if "youtube" in c and not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(c["youtube"])):
            out.append("%d: youtube no es el id de un video: %s" % (i, c["youtube"]))
        if (c["spot"], c["name"]) in seen:
            out.append("%d: %s ya tiene una cámara llamada %s" % (i, c["spot"], c["name"]))
        seen.add((c["spot"], c["name"]))
    return out


def main(root=ROOT, file=FILE):
    try:
        with open(os.path.join(root, file), encoding="utf-8") as f:
            cams = json.load(f)
    except (OSError, ValueError) as e:
        print("::error::%s no se lee: %s" % (file, e))
        return 1
    bad = problems(cams, spot_ids(root))
    for p in bad:
        print("::error::%s %s" % (file, p))
    if not bad:
        print("%s: %d %s en %d picos" % (file, len(cams), "cámaras" if file == FILE else "videos",
                                         len({c["spot"] for c in cams})))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(file=sys.argv[1] if len(sys.argv) > 1 else FILE))
