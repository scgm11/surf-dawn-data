"""Logos y portadas de fotógrafos, escuelas y coaches (apps de los teléfonos).

Cada uno pone dos imágenes arriba de su carpeta de Google Drive, una llamada logo y otra portada (o cover, capa;
jpg, png o webp), y las cambia cuando quiere. Esto las copia, chicas, a marcas/ y las lista en marcas/marcas.json
(docs/formatos.md, «Logos y portadas»): lo que ven todos los teléfonos sale de acá, nunca de Drive. Las carpetas
salen de las listas de este repo: la de fotógrafos que nombra fotos/estado.json (`list`, con sus `folders` y sin
los de `out`) y clases/escuelas.json (`folder` de cada una, la del código).

Cada archivo lleva en su nombre el md5 que Drive da del original: si no cambió, no se baja de nuevo; si cambió, va con
otro nombre, y los teléfonos no se quedan con el de antes. Si Drive no contesta por una carpeta, o una imagen nueva no
se puede leer, queda lo que había. Drive cambia una imagen, no la saca: si la carpeta ya no tiene logo o portada, queda
la de antes (así queda lo que alguien tenía antes de ponerlo en su carpeta); se van al salir de la lista.

Lo que llega de Drive no es de confianza: una carpeta en la que cualquiera puede agregar archivos no se toma (cualquiera
pondría un logo), Pillow abre solo JPEG, PNG y WebP y nada más grande que MOST_PX, y la clave va en un encabezado, nunca
en una dirección. marcas.yml corre esto sin permiso de escribir; el trabajo que publica revisa marcas/ con --check
(solo marcas.json y JPEG chicos con nombre de marcas) antes de subirlo.

    DRIVE_KEY=... python3 tools/marcas.py
"""
import hashlib
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
API = "https://www.googleapis.com/drive/v3/files"
TYPES = ("image/jpeg", "image/png", "image/webp")          # lo que Pillow lee sin nada más (Brands.types en las apps)
MOST = 25 << 20                                            # un original más grande no se baja
MOST_PX = 40_000_000                                       # ni se abre uno de más píxeles (una bomba de descompresión)
FORMATS = ("JPEG", "PNG", "WEBP")                          # los únicos que Pillow abre acá
SHIP = 2 << 20                                             # lo más que pesa un archivo de marcas/ (BrandStore.most)
FILE = re.compile(r"[a-z0-9-]{1,120}\.jpg")                # un archivo de marcas/ (Brands.isFile)
LOGO = 256                                                 # px de lado
COVER = 1200                                               # px del lado más largo


def role(name):
    """Qué es una imagen por su nombre, sin mayúsculas, espacios ni la extensión: "logo" o "cover" (Brands.role)."""
    stem = name.strip().lower()
    dot = stem.rfind(".")
    if dot > 0:
        stem = stem[:dot].strip()
    return {"logo": "logo", "portada": "cover", "cover": "cover", "capa": "cover"}.get(stem)


def pick(files):
    """El logo y la portada de la respuesta de Drive (la más nueva primero): la primera de cada una (Brands.found)."""
    out = {}
    for f in files:
        r = role(f.get("name") or "")
        if r and r not in out and f.get("id") and f.get("mimeType") in TYPES:
            out[r] = f
    return out


def slug(s):
    return re.sub(r"[^a-z0-9-]+", "-", s.lower()).strip("-")[:60] or "x"


def name(kind, who, r, md5):
    """El archivo en marcas/: «fotos-vistaleste-logo-3fa9c2e1.jpg»."""
    hexa = re.sub(r"[^0-9a-f]", "", (md5 or "").lower())[:8] or "0"
    return "%s-%s-%s-%s.jpg" % (kind, slug(who), "logo" if r == "logo" else "portada", hexa)


def small(data, r):
    """La imagen chica, en JPEG: el logo cuadrado de LOGO px (lo del medio), la portada con su forma y el lado más
    largo de COVER px como mucho. Lo transparente, blanco. ValueError si no es una imagen."""
    import warnings
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = MOST_PX
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            im = Image.open(io.BytesIO(data), formats=FORMATS)
            im.load()
    except Exception as e:
        raise ValueError("no es una imagen: %s" % e)
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        back = Image.new("RGB", im.size, (255, 255, 255))
        back.paste(im, mask=im.getchannel("A"))
        im = back
    im = im.convert("RGB")
    if r == "logo":
        s = min(im.size)
        x, y = (im.width - s) // 2, (im.height - s) // 2
        im = im.crop((x, y, x + s, y + s))
        if s > LOGO:
            im = im.resize((LOGO, LOGO), Image.LANCZOS)
    else:
        im.thumbnail((COVER, COVER), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
    return buf.getvalue()


def folders(root=ROOT):
    """[(tipo, id, carpeta)]: los fotógrafos de la lista que nombra fotos/estado.json y las escuelas y coaches."""
    out = []
    estado = read(os.path.join(root, "fotos", "estado.json")) or {}
    gone = set(estado.get("out") or [])
    given = dict(estado.get("folders") or {})
    listed = estado.get("list")
    people = []
    if isinstance(listed, str) and re.fullmatch(r"[A-Za-z0-9/_.-]+\.json", listed) and ".." not in listed:
        people = read(os.path.join(root, listed)) or []
    seen = set()
    for p in people if isinstance(people, list) else []:
        if isinstance(p, dict) and p.get("id") and p.get("id") not in gone:
            seen.add(p["id"])
            f = given.get(p["id"]) or p.get("folder")
            if f:
                out.append(("fotos", p["id"], f))
    for pid, f in given.items():
        if pid not in seen and pid not in gone and f:
            out.append(("fotos", pid, f))
    schools = read(os.path.join(root, "clases", "escuelas.json")) or []
    for s in schools if isinstance(schools, list) else []:
        if isinstance(s, dict) and s.get("id") and s.get("folder"):
            out.append(("clases", s["id"], s["folder"]))
    return [(k, i, f) for k, i, f in out if re.fullmatch(r"[A-Za-z0-9_-]{10,100}", f)]


def read(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


class Drive:
    """Drive con la clave de este repo (el secreto DRIVE_KEY: solo la API de Drive)."""

    def __init__(self, key):
        self.key = key

    def request(self, url):
        """El pedido, con la clave en su encabezado: nunca en la dirección (ni en un error que la muestre)."""
        return urllib.request.Request(url, headers={"User-Agent": "surf-dawn-data", "X-Goog-Api-Key": self.key})

    def get(self, url):
        with urllib.request.urlopen(self.request(url), timeout=60) as r:
            return r.read(MOST + 1)

    def images(self, folder):
        """Las imágenes de arriba de la carpeta, la más nueva primero; None si Drive no contesta o si cualquiera puede
        agregar archivos a la carpeta (canAddChildren con la clave sola: compartida como editor)."""
        q = "'%s' in parents and trashed = false and mimeType contains 'image/'" % folder
        about = API + "/" + urllib.parse.quote(folder) + "?" + urllib.parse.urlencode({
            "fields": "capabilities(canAddChildren)", "supportsAllDrives": "true"})
        url = API + "?" + urllib.parse.urlencode({
            "q": q, "fields": "files(id,name,mimeType,md5Checksum,size)", "orderBy": "modifiedTime desc",
            "pageSize": "100", "supportsAllDrives": "true", "includeItemsFromAllDrives": "true"})
        try:
            if (json.loads(self.get(about)).get("capabilities") or {}).get("canAddChildren") is not False:
                print("  %s: cualquiera puede agregar archivos a la carpeta; no se toma" % folder)
                return None
            return json.loads(self.get(url)).get("files") or []
        except Exception as e:
            print("  Drive no contestó por %s: %s" % (folder, e))
            return None

    def file(self, fid):
        return self.get(API + "/" + urllib.parse.quote(fid) + "?alt=media")


def run(drive, root=ROOT):
    """Copia lo que cambió y devuelve el índice nuevo ({"fotos": {...}, "clases": {...}})."""
    out = os.path.join(root, "marcas")
    before = read(os.path.join(out, "marcas.json")) or {}
    index = {"fotos": {}, "clases": {}}
    os.makedirs(out, exist_ok=True)
    for kind, who, folder in folders(root):
        files = drive.images(folder)
        if files is None:
            kept = (before.get(kind) or {}).get(who)
            if kept:
                index[kind][who] = kept
            continue
        had = (before.get(kind) or {}).get(who) or {}
        got = {r: n for r, n in had.items() if r in ("logo", "cover") and isinstance(n, str) and FILE.fullmatch(n)
               and os.path.exists(os.path.join(out, n))}       # Drive cambia, no saca
        for r, f in sorted(pick(files).items()):
            if int(f.get("size") or 0) > MOST:
                print("  %s/%s: %s es muy grande" % (kind, who, f["name"]))
                continue
            fname = name(kind, who, r, f.get("md5Checksum") or hashlib.md5(f["id"].encode()).hexdigest())
            path = os.path.join(out, fname)
            if not os.path.exists(path):
                try:
                    data = small(drive.file(f["id"]), r)
                except Exception as e:
                    print("  %s/%s: %s no se pudo copiar: %s" % (kind, who, f["name"], e))
                    continue                             # queda la de antes
                with open(path, "wb") as fh:
                    fh.write(data)
                print("  %s/%s: %s → %s" % (kind, who, f["name"], fname))
            got[r] = fname
        if got:
            index[kind][who] = got
    used = {n for k in index.values() for m in k.values() for n in m.values()}
    for f in os.listdir(out):
        if f.endswith(".jpg") and f not in used:
            os.remove(os.path.join(out, f))
    with open(os.path.join(out, "marcas.json"), "w") as fh:
        json.dump(index, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    return index


def check(out):
    """Lo que el trabajo que publica revisa de marcas/ antes de subirlo (lo armó otro, sin permiso de escribir): solo
    marcas.json, con fotos y clases, y JPEG de nombre de marcas y de SHIP como mucho, cada uno de los que nombra. []: bien;
    si no, lo que está mal."""
    bad = []
    index = read(os.path.join(out, "marcas.json"))
    if not isinstance(index, dict) or set(index) - {"fotos", "clases"} \
            or not all(isinstance(v, dict) for v in index.values()):
        bad.append("marcas.json")
        index = {}
    files = set()
    for f in sorted(os.listdir(out)):
        p = os.path.join(out, f)
        if f == "marcas.json" and os.path.isfile(p) and not os.path.islink(p):
            continue
        if not FILE.fullmatch(f) or os.path.islink(p) or not os.path.isfile(p) or os.path.getsize(p) > SHIP:
            bad.append(f)
            continue
        with open(p, "rb") as fh:
            if fh.read(3) != b"\xff\xd8\xff":
                bad.append(f)
                continue
        files.add(f)
    for kind in index.values():
        for who, m in kind.items():
            for r, n in (m.items() if isinstance(m, dict) else [("?", None)]):
                if r not in ("logo", "cover") or n not in files:
                    bad.append("%s/%s" % (who, r))
    return bad


def main():
    if sys.argv[1:] == ["--check"]:
        bad = check(os.path.join(ROOT, "marcas"))
        for b in bad:
            print("::error::marcas/ no se publica: %s" % b)
        return 1 if bad else 0
    key = os.environ.get("DRIVE_KEY", "").strip()
    if not key:
        print("::warning::sin la clave de Drive (el secreto DRIVE_KEY): no se copia nada")
        return 0
    index = run(Drive(key))
    print("%d fotógrafos y %d escuelas o coaches con logo o portada" % (len(index["fotos"]), len(index["clases"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
