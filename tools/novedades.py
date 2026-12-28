"""novedades.json: cuándo cambió cada lista que miran las apps de los teléfonos (docs/formatos.md, «Qué cambió»).

Un teléfono pide este archivo en lugar de las listas y baja solo la que cambió desde que la leyó. Lo corre lo que publica
una de ellas (zones.yml y marcas.yml); sin cambios no toca nada.

    python3 tools/novedades.py            # lo pone al día
    python3 tools/novedades.py --check    # falla si no lo está
"""
import glob
import hashlib
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "novedades.json"
# De qué archivos sale cada lista (fotos/: el interruptor y la lista que nombra)
PARTS = {
    "fotos": ["fotos/*.json"],
    "clases": ["clases/escuelas.json"],
    "marcas": ["marcas/marcas.json"],
    "picos": ["spots/idx.json", "spots/idx/*.json"],
    "costas": ["spots/costa/*.json"],
    "camaras": ["camaras/camaras.json"],
    "videos": ["videos/videos.json"],
}


def digest(root, patterns):
    """Lo que dicen los archivos de una lista, con su nombre: cambia si cambia, aparece o se va uno."""
    h = hashlib.sha256()
    for path in sorted(p for g in patterns for p in glob.glob(os.path.join(root, g))):
        with open(path, "rb") as f:
            body = f.read()
        h.update(("%s %d\n" % (os.path.relpath(path, root), len(body))).encode())
        h.update(body)
    return h.hexdigest()[:12]


def read(root):
    try:
        with open(os.path.join(root, NAME)) as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def build(root=ROOT, now=None):
    """El archivo al día: la hora de una lista que no cambió queda como estaba."""
    had = read(root)
    now = int(time.time()) if now is None else now
    out = {"v": 1}
    for part, patterns in PARTS.items():
        h = digest(root, patterns)
        was = had.get(part)
        same = isinstance(was, dict) and was.get("h") == h and isinstance(was.get("t"), int)
        out[part] = was if same else {"t": now, "h": h}
    return out


def main(argv, root=ROOT):
    new = build(root)
    if new == read(root):
        print("%s: al día" % NAME)
        return 0
    if argv == ["--check"]:
        print("::error::%s no está al día: python3 tools/novedades.py" % NAME)
        return 1
    with open(os.path.join(root, NAME), "w") as f:
        json.dump(new, f, indent=1)
        f.write("\n")
    print("%s: %s" % (NAME, ", ".join("%s %d" % (k, v["t"]) for k, v in new.items() if k != "v")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
