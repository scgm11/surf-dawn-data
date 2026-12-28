"""Offline tests of tools/novedades.py: python3 -m unittest tools.test_novedades"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import novedades  # noqa: E402


class Novedades(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = self.dir.name
        for path, body in {"fotos/estado.json": "{}", "clases/escuelas.json": "[]", "marcas/marcas.json": "{}",
                           "spots/idx.json": "{}", "spots/idx/AM.json": "{}", "camaras/camaras.json": "[]",
                           "videos/videos.json": "[]"}.items():
            self.put(path, body)

    def tearDown(self):
        self.dir.cleanup()

    def put(self, path, body):
        p = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(body)

    def save(self, now):
        d = novedades.build(self.root, now)
        self.put("novedades.json", json.dumps(d))
        return {k: v["t"] for k, v in d.items() if k != "v"}

    def test_only_what_changed(self):
        self.assertEqual(self.save(100), {"fotos": 100, "clases": 100, "marcas": 100, "picos": 100, "costas": 100, "camaras": 100,
                                           "videos": 100})
        self.assertEqual(self.save(200), {"fotos": 100, "clases": 100, "marcas": 100, "picos": 100, "costas": 100, "camaras": 100,
                                          "videos": 100})
        self.put("clases/escuelas.json", '[{"id": "ejemplo"}]')
        self.assertEqual(self.save(300), {"fotos": 100, "clases": 300, "marcas": 100, "picos": 100, "costas": 100, "camaras": 100,
                                          "videos": 100})
        self.put("spots/idx/EU.json", "{}")                        # un continente nuevo
        self.assertEqual(self.save(400), {"fotos": 100, "clases": 300, "marcas": 100, "picos": 400, "costas": 100, "camaras": 100,
                                          "videos": 100})
        os.remove(os.path.join(self.root, "spots/idx/EU.json"))
        self.put("fotos/fotografos.json", "[]")                    # la lista que nombra el interruptor
        self.assertEqual(self.save(500), {"fotos": 500, "clases": 300, "marcas": 100, "picos": 500, "costas": 100, "camaras": 100,
                                          "videos": 100})
        self.put("camaras/camaras.json", '[{"spot": "UY-MAL/EL EMIR", "name": "Uno", "url": "https://example.com"}]')
        self.assertEqual(self.save(600)["camaras"], 600)
        self.put("videos/videos.json", '[{"spot": "UY-MAL/LA POSTA", "name": "Surf Dawn", "url": "https://www.youtube.com/watch?v=abcdefghijk", '
                 '"youtube": "abcdefghijk"}]')
        self.assertEqual(self.save(700), {"fotos": 500, "clases": 300, "marcas": 100, "picos": 500, "costas": 100, "camaras": 600,
                                          "videos": 700})

    def test_broken(self):
        self.put("novedades.json", "no es JSON")
        self.assertEqual(self.save(100)["picos"], 100)
        self.put("novedades.json", '{"v": 1, "picos": 7}')
        self.assertEqual(self.save(200)["picos"], 200)

    def test_main(self):
        self.assertEqual(novedades.main(["--check"], self.root), 1)
        self.assertEqual(novedades.main([], self.root), 0)
        self.assertEqual(novedades.main(["--check"], self.root), 0)


if __name__ == "__main__":
    unittest.main()
