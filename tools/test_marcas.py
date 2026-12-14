"""Offline tests of tools/marcas.py (the logos and the covers): python3 -m unittest tools.test_marcas
Without Pillow (zones.yml's discover) they are skipped: marcas.yml runs them."""
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import marcas  # noqa: E402

try:
    from PIL import Image
except ImportError:
    Image = None

FOLDER = "1AbCdEfGhIjKlMnOpQrStUvWxYz012345"
SCHOOL = "1QxYzAbCdEfGhIjKlMnOpQrStUvW98765"


def png(w, h, color=(10, 80, 120, 255)):
    buf = io.BytesIO()
    Image.new("RGBA", (w, h), color).save(buf, "PNG")
    return buf.getvalue()


class FakeDrive:
    def __init__(self, folders, files):
        self.folders = folders                       # folder -> [files] (None: Drive does not answer)
        self.files = files                           # id -> bytes
        self.got = []

    def images(self, folder):
        return self.folders.get(folder)

    def file(self, fid):
        self.got.append(fid)
        return self.files[fid]


@unittest.skipIf(Image is None, "sin Pillow")
class TestMarcas(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "fotos"))
        os.makedirs(os.path.join(self.root, "clases"))
        self.write("fotos/estado.json", {"state": "on", "out": ["fuera"], "folders": {"vistaleste": FOLDER},
                                         "list": "fotos/fotografos.json"})
        self.write("fotos/fotografos.json", [{"id": "demo", "folder": "1DemoDemoDemoDemoDemo"},
                                             {"id": "fuera", "folder": "1FueraFueraFueraFuera"}])
        self.write("clases/escuelas.json", [{"id": "ejemplo", "owner": "x", "folder": SCHOOL},
                                            {"id": "sin", "owner": "y"}])

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, path, v):
        with open(os.path.join(self.root, path), "w") as f:
            json.dump(v, f)

    def test_role_pick(self):
        self.assertEqual(marcas.role("logo.png"), "logo")
        self.assertEqual(marcas.role(" Portada.JPEG "), "cover")
        self.assertEqual(marcas.role("capa.webp"), "cover")
        self.assertIsNone(marcas.role("mi-logo.png"))
        self.assertIsNone(marcas.role(".logo"))
        got = marcas.pick([{"id": "h", "name": "logo.heic", "mimeType": "image/heic"},
                           {"id": "a", "name": "Logo.png", "mimeType": "image/png"},
                           {"id": "b", "name": "logo.jpg", "mimeType": "image/jpeg"},
                           {"id": "d", "name": "portada.webp", "mimeType": "image/webp"}])
        self.assertEqual({k: v["id"] for k, v in got.items()}, {"logo": "a", "cover": "d"})

    def test_folders(self):
        self.assertEqual(marcas.folders(self.root), [("fotos", "demo", "1DemoDemoDemoDemoDemo"),
                                                     ("fotos", "vistaleste", FOLDER), ("clases", "ejemplo", SCHOOL)])

    def test_small(self):
        logo = Image.open(io.BytesIO(marcas.small(png(800, 600, (0, 0, 0, 0)), "logo")))
        self.assertEqual((logo.format, logo.size), ("JPEG", (256, 256)))
        self.assertEqual(logo.getpixel((128, 128)), (255, 255, 255))       # transparent: white
        cover = Image.open(io.BytesIO(marcas.small(png(3000, 1000), "cover")))
        self.assertEqual(cover.size, (1200, 400))
        tiny = Image.open(io.BytesIO(marcas.small(png(100, 80), "logo")))
        self.assertEqual(tiny.size, (80, 80))
        with self.assertRaises(ValueError):
            marcas.small(b"no", "logo")

    def test_run(self):
        files = [{"id": "L1", "name": "logo.png", "mimeType": "image/png", "md5Checksum": "3fa9c2e1aaaa", "size": "900"},
                 {"id": "C1", "name": "portada.png", "mimeType": "image/png", "md5Checksum": "0b1c2d3ebbbb"}]
        drive = FakeDrive({SCHOOL: files, FOLDER: [], "1DemoDemoDemoDemoDemo": None},
                          {"L1": png(400, 400), "C1": png(2000, 1000)})
        index = marcas.run(drive, self.root)
        self.assertEqual(index, {"fotos": {}, "clases": {"ejemplo": {"logo": "clases-ejemplo-logo-3fa9c2e1.jpg",
                                                                     "cover": "clases-ejemplo-portada-0b1c2d3e.jpg"}}})
        out = os.path.join(self.root, "marcas")
        self.assertEqual(sorted(os.listdir(out)), ["clases-ejemplo-logo-3fa9c2e1.jpg",
                                                   "clases-ejemplo-portada-0b1c2d3e.jpg", "marcas.json"])
        # the same again: nothing downloaded; Drive silent for a folder: what it had stays
        drive.got = []
        drive.folders[SCHOOL] = None
        self.assertEqual(marcas.run(drive, self.root), index)
        self.assertEqual(drive.got, [])
        # a new logo that is not an image: the one before stays; the cover taken away
        drive.folders[SCHOOL] = [dict(files[0], id="L2", md5Checksum="77aa01bccccc")]
        drive.files["L2"] = b"no es una imagen"
        self.assertEqual(marcas.run(drive, self.root)["clases"], {"ejemplo": {"logo": "clases-ejemplo-logo-3fa9c2e1.jpg"}})
        # then one that is: a new name, the old one gone
        drive.files["L2"] = png(300, 300)
        self.assertEqual(marcas.run(drive, self.root)["clases"], {"ejemplo": {"logo": "clases-ejemplo-logo-77aa01bc.jpg"}})
        self.assertEqual(sorted(os.listdir(out)), ["clases-ejemplo-logo-77aa01bc.jpg", "marcas.json"])


if __name__ == "__main__":
    unittest.main()
