"""tools/tide/build_tides.py when a source does not answer (24/12/2026: erddap.marine.ie down stopped the
whole build, and the new regions of Malaysia and Thailand came out without tides). Needs pyTMD, as
tides.yml installs; skipped where it is not (zones.yml)."""
import json
import os
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
from tools.lib import tide as tidelib  # noqa: E402
from tools.tide import sources as S  # noqa: E402

try:
    from tools.tide import build_tides as B
except ImportError:
    B = None

YEARS = [2026, 2027]


class Response:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return b"ok"


class Get(unittest.TestCase):
    def setUp(self):
        S._failed.clear()
        self.addCleanup(S._failed.clear)
        p = mock.patch.object(S.time, "sleep")
        p.start()
        self.addCleanup(p.stop)

    def test_gives_up_on_a_server_that_is_down(self):
        with mock.patch.object(S.urllib.request, "urlopen", side_effect=TimeoutError("timed out")) as u:
            for _ in range(5):
                with self.assertRaises(S.SourceDown):
                    S.get("https://a.example/x")
            self.assertEqual(u.call_count, 3 * S.GIVE_UP)       # only the first two were asked for
        with mock.patch.object(S.urllib.request, "urlopen", return_value=Response()):
            self.assertEqual(S.get("https://b.example/x"), b"ok")

    def test_a_no_is_not_down(self):
        for code, down in ((400, False), (404, False), (429, True), (503, True)):
            S._failed.clear()
            e = urllib.error.HTTPError("u", code, "m", {}, None)
            self.addCleanup(e.close)
            with mock.patch.object(S.urllib.request, "urlopen", side_effect=e):
                with self.assertRaises(S.SourceError) as c:
                    S.get("https://a.example/x", quiet404=True)
            self.assertEqual(isinstance(c.exception, S.SourceDown), down, code)


@unittest.skipIf(B is None, "sin pyTMD")
class SourceDown(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p = mock.patch.object(B, "OUT", d.name)
        p.start()
        self.addCleanup(p.stop)
        self.out = d.name
        self.port = {"key": "imi-fenit", "name": "Fenit", "lat": 52.2713, "lon": -9.8644, "utc_offset": 0,
                     "src": "imi:Fenit", "datum": "LAT", "license": "CC BY 4.0", "credit": "Marine Institute (Ireland)"}
        with open(os.path.join(d.name, "ports.json"), "w", encoding="utf-8") as f:
            json.dump([self.port], f)

    def months(self, years):
        """The port's files of those years: M2 and S2, on 250 cm."""
        self.h = {}
        for y in years:
            t = S.year_hours(y)
            v = np.round(250 + 150 * np.cos(2 * np.pi * t / 3600 / 12.4206012) + 50 * np.cos(2 * np.pi * t / 3600 / 12))
            self.h[y] = v
            k = 0
            for m in range(1, 13):
                n = tidelib.days_in(y, m) * 24
                tidelib.write_json(os.path.join(self.out, "imi-fenit", "%d-%02d.json" % (y, m)),
                                   B.month_json("imi-fenit", y, m, v[k:k + n], "imi:Fenit", "LAT"))
                k += n
        tidelib.write_json(os.path.join(self.out, "imi-fenit", "harmonics.json"), {})

    def catalogs(self, imi_stations):
        """load_catalogs with only the Marine Institute's stations as given, the others with one each."""
        rep = {"warnings": []}
        down = mock.Mock(side_effect=S.SourceDown("timed out"))
        with mock.patch.multiple(
                S, noaa_stations=lambda: [{"id": "1", "name": "A", "lat": 1.0, "lon": 1.0}],
                jma_stations=lambda y: [{"code": "D8", "name": "B", "lat": 35.0, "lon": 139.0}],
                linz_ports=lambda y: {"C": {y}}, linz_position=lambda n, y: (-40.0, 170.0),
                imi_info=down if imi_stations is None else lambda: {}, imi_stations=lambda: imi_stations):
            st, _ = B.load_catalogs(YEARS[0], None, rep)
        return st, rep

    def test_its_published_stations_stay(self):
        for answer in (None, []):               # no answer, an empty list
            st, rep = self.catalogs(answer)
            self.assertEqual([s["key"] for s in st], ["noaa-1", "jma-d8", "imi-fenit", "linz-c"])
            imi = st[2]
            self.assertEqual((imi["official"], imi["ref"], imi["datum"]), (True, "Fenit", "LAT"))
            self.assertEqual(len(rep["warnings"]), 1)
            self.assertIn("Marine Institute", rep["warnings"][0])

    def test_answers_as_always(self):
        st, rep = self.catalogs([{"id": "Fenit", "name": "Fenit", "lat": 52.27, "lon": -9.86, "modelled": False}])
        self.assertNotIn("published", st[2])
        self.assertEqual(rep["warnings"], [])

    def heights(self):
        s = B.published_stations("imi")[0]
        heights, stale, rep = B.Heights(YEARS, "FES"), set(), {"warnings": []}
        with self.assertRaises(S.SourceDown) as c:
            heights.series(s)
        return s, heights, stale, B.fall_back(s, c.exception, heights, stale, rep)

    def test_files_of_both_years_are_left_alone(self):
        self.months(YEARS)
        s, heights, stale, ok = self.heights()
        self.assertTrue(ok)
        self.assertEqual(stale, {"imi-fenit"})
        self.assertEqual(heights.cache, {})

    def test_next_year_from_this_one(self):
        self.months(YEARS[:1])                  # January: the source is down and the new year is not there yet
        this = self.h[2026]
        s, heights, stale, ok = self.heights()
        self.assertTrue(ok)
        self.assertEqual(stale, set())
        ser = heights.cache["imi-fenit"]
        np.testing.assert_array_equal(ser["y"][2026], this)
        self.assertEqual(ser["filled"], {2026: 0, 2027: 8760})
        self.months(YEARS)
        self.assertLess(float(np.sqrt(np.mean((ser["y"][2027] - self.h[2027]) ** 2))), 12.0)

    def test_without_files_it_is_out(self):
        s, heights, stale, ok = self.heights()
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
