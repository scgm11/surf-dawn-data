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
        # a new logo that is not an image: the one before stays; the cover no longer in the folder stays too (Drive
        # replaces, it does not take away: that is leaving the list)
        drive.folders[SCHOOL] = [dict(files[0], id="L2", md5Checksum="77aa01bccccc")]
        drive.files["L2"] = b"no es una imagen"
        self.assertEqual(marcas.run(drive, self.root)["clases"], {"ejemplo": {"logo": "clases-ejemplo-logo-3fa9c2e1.jpg",
                                                                              "cover": "clases-ejemplo-portada-0b1c2d3e.jpg"}})
        # then one that is: a new name, the old one gone
        drive.files["L2"] = png(300, 300)
        self.assertEqual(marcas.run(drive, self.root)["clases"], {"ejemplo": {"logo": "clases-ejemplo-logo-77aa01bc.jpg",
                                                                              "cover": "clases-ejemplo-portada-0b1c2d3e.jpg"}})
        self.assertEqual(sorted(os.listdir(out)), ["clases-ejemplo-logo-77aa01bc.jpg",
                                                   "clases-ejemplo-portada-0b1c2d3e.jpg", "marcas.json"])
        # out of the list: gone
        self.write("clases/escuelas.json", [])
        self.assertEqual(marcas.run(drive, self.root), {"fotos": {}, "clases": {}})
        self.assertEqual(os.listdir(out), ["marcas.json"])

    def test_kept_while_listed(self):
        """What a photographer has before their folder has any (put by hand: @vistaleste's from the app) stays."""
        out = os.path.join(self.root, "marcas")
        os.makedirs(out)
        with open(os.path.join(out, "fotos-vistaleste-logo-1234abcd.jpg"), "wb") as f:
            f.write(marcas.small(png(300, 300), "logo"))
        self.write("marcas/marcas.json", {"fotos": {"vistaleste": {"logo": "fotos-vistaleste-logo-1234abcd.jpg"}},
                                          "clases": {}})
        index = marcas.run(FakeDrive({FOLDER: [], SCHOOL: []}, {}), self.root)
        self.assertEqual(index["fotos"], {"vistaleste": {"logo": "fotos-vistaleste-logo-1234abcd.jpg"}})
        self.assertTrue(os.path.exists(os.path.join(out, "fotos-vistaleste-logo-1234abcd.jpg")))

    def test_name_hex(self):
        self.assertEqual(marcas.name("fotos", "Vista Leste", "logo", "3FA9C2E1ff"), "fotos-vista-leste-logo-3fa9c2e1.jpg")
        self.assertEqual(marcas.name("clases", "../x", "cover", "../zz12"), "clases-x-portada-12.jpg")
        self.assertEqual(marcas.name("clases", "x", "cover", "zz"), "clases-x-portada-0.jpg")

    def test_small_only_three_formats(self):
        for fmt in ("GIF", "TIFF", "BMP"):
            buf = io.BytesIO()
            Image.new("RGB", (50, 50)).save(buf, fmt)
            with self.assertRaises(ValueError, msg=fmt):
                marcas.small(buf.getvalue(), "logo")
        buf = io.BytesIO()                              # small to send, huge to open
        Image.new("1", (9000, 9000)).save(buf, "PNG")
        with self.assertRaises(ValueError):
            marcas.small(buf.getvalue(), "cover")

    def test_check(self):
        out = os.path.join(self.root, "marcas")
        os.makedirs(out)
        good = marcas.small(png(300, 300), "logo")
        with open(os.path.join(out, "fotos-a-logo-1.jpg"), "wb") as f:
            f.write(good)
        self.write("marcas/marcas.json", {"fotos": {"a": {"logo": "fotos-a-logo-1.jpg"}}, "clases": {}})
        self.assertEqual(marcas.check(out), [])
        for bad, data in (("x.png", good), ("Fotos-b.jpg", good), ("fotos-c.jpg", png(10, 10)),
                          ("fotos-d.jpg", b"\xff\xd8\xff" + b"0" * (2 << 20))):
            with open(os.path.join(out, bad), "wb") as f:
                f.write(data)
            self.assertEqual(marcas.check(out), [bad])
            os.remove(os.path.join(out, bad))
        os.makedirs(os.path.join(out, "sub"))
        self.assertEqual(marcas.check(out), ["sub"])
        os.rmdir(os.path.join(out, "sub"))
        self.write("marcas/marcas.json", {"fotos": {"a": {"logo": "fotos-a-logo-1.jpg", "cover": "otro.jpg"}}})
        self.assertEqual(marcas.check(out), ["a/cover"])
        self.write("marcas/marcas.json", {"fotos": {}, "otras": {}})
        self.assertEqual(marcas.check(out), ["marcas.json"])


class TestDrive(unittest.TestCase):
    """The real Drive, with its answers canned: the key goes in a header, never in an address, and a folder anyone can
    add to is not taken (anyone could put a logo there)."""

    class Canned(marcas.Drive):
        def __init__(self, answers):
            super().__init__("CLAVE")
            self.answers = answers
            self.urls = []

        def get(self, url):
            self.urls.append(url)
            for k, v in self.answers.items():
                if k in url:
                    return json.dumps(v).encode()
            raise OSError("404")

    def test_key_in_header(self):
        req = marcas.Drive("CLAVE").request(marcas.API + "/x?alt=media")
        self.assertEqual(req.get_header("X-goog-api-key"), "CLAVE")
        self.assertNotIn("CLAVE", req.full_url)
        d = self.Canned({"fields=capabilities": {"capabilities": {"canAddChildren": False}},
                         "q=": {"files": [{"id": "L"}]}})
        self.assertEqual(d.images(FOLDER), [{"id": "L"}])
        self.assertTrue(d.urls and not any("CLAVE" in u for u in d.urls))

    def test_editable_folder(self):
        d = self.Canned({"fields=capabilities": {"capabilities": {"canAddChildren": True}}, "q=": {"files": [{"id": "L"}]}})
        self.assertIsNone(d.images(FOLDER))
        self.assertIsNone(self.Canned({"q=": {"files": []}}).images(FOLDER))       # Drive silent about the folder


if __name__ == "__main__":
    unittest.main()
