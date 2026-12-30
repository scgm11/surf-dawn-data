"""Offline tests of the wave points, the wave scale and the Imbituba parser:
python3 -m unittest discover -s tools -p "test_*.py" """
import contextlib
import datetime
import glob
import io
import json
import math
import os
import sys
import tempfile
import unittest

import numpy as np
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import agua_dulce  # noqa: E402
import armada  # noqa: E402
import marea_meteo  # noqa: E402
import nivel  # noqa: E402
import salinidad  # noqa: E402
import build_coast  # noqa: E402
import build_scale  # noqa: E402
import build_zones  # noqa: E402
import check_seeds  # noqa: E402
import check_spots  # noqa: E402
import era5_normals as era5  # noqa: E402
import wind  # noqa: E402
import ciram_parse_core as ciram  # noqa: E402
from tools.lib import geo, shore, water  # noqa: E402
from tools.lib import openmeteo as om  # noqa: E402


def year(hs, tp, hours=4380):
    """A year's answer: `hours` daylight hours with these waves."""
    return {"hourly": {"time": ["2025-01-01T12:00"] * hours, "wave_height": [hs] * hours, "wave_period": [tp] * hours}}


class Scale(unittest.TestCase):
    def test_a_land_cell_is_not_a_scale(self):
        self.assertIsNone(build_scale.scale(year(0.0, 0.0)))        # what GFS answers on land since 5/2025
        self.assertIsNone(build_scale.scale(year(0.2, 8.0)))
        self.assertIsNone(build_scale.scale(year(2.0, 3.0)))
        self.assertIsNone(build_scale.scale(year(2.0, 10.0, hours=2160)))

    def test_rocha_keeps_the_scale_of_the_world(self):
        top, per, hs, tp, n = build_scale.scale(year(2.04, 11.3))
        self.assertEqual((top, per, hs, tp, n), (1.8, 13.0, 2.04, 11.3, 4380))

    def test_ecmwf_is_measured_in_ecmwf_with_its_peak_period(self):
        z = {"m": ["ecmwf_wam", "gfs_seamless"], "s": [["A", 1.0, 2.0, 90, "B"], ["B", 3.0, 4.0, 90, "B", 3.5, 4.5], ["C", 5.0, 6.0, 90, "B"]]}
        self.assertEqual(build_scale.point(z), (3.5, 4.5, "ecmwf_wam"))          # the middle spot's wave point
        self.assertEqual(build_scale.asked("ecmwf_wam"), ("wave_peak_period", "2025-11-18", "2026-11-17"))
        self.assertEqual(build_scale.asked("ncep_gfswave016"), ("wave_period", "2024-11-01", "2025-10-31"))
        d = year(2.04, 11.3)
        d["hourly"]["wave_peak_period"] = d["hourly"].pop("wave_period")
        self.assertEqual(build_scale.scale(d)[:2], (1.8, 13.0))

    def test_a_region_measured_at_a_named_spot(self):
        z = {"m": ["ncep_gfswave016"], "s": [["A", 1.0, 2.0, 90, "B"], ["B", 3.0, 4.0, 90, "B"], ["C", 5.0, 6.0, 90, "B"]]}
        with mock.patch.dict(build_scale.SPOT, {"XX": "C"}):
            self.assertEqual(build_scale.point(z, "XX"), (5.0, 6.0, "ncep_gfswave016"))
            self.assertEqual(build_scale.point(z, "YY"), (3.0, 4.0, "ncep_gfswave016"))

    def test_the_named_spots_are_in_their_regions(self):
        for code, name in build_scale.SPOT.items():
            with open(os.path.join(build_scale.REGIONS, "%s.json" % code), encoding="utf-8") as f:
                self.assertIn(name, [s[0] for s in json.load(f)["s"]], code)

    def test_the_published_scales_were_measured_at_sea(self):
        errors = []
        check_seeds.check_scale(errors)
        self.assertEqual(errors, [])


class WavePoints(unittest.TestCase):
    """A beach at (0, 0), its own cell land. There is sea to the north (lat > 0.1) and past lon 0.3:
    the nearest sea cell is (0.25, 0), straight north, 28 km away."""
    def setUp(self):
        self.answers = {(0.0, 0.0): (None, (0.0, 0.0))}      # (lat, lon) -> (height, cell): what the API does
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for p in (mock.patch.object(om, "CACHE", tmp.name),
                  mock.patch.object(om, "_get", self.get),
                  mock.patch.object(om, "_is_sea", lambda lat, lon: lat > 0.1 or lon > 0.3),
                  mock.patch.object(om.time, "sleep", lambda s: None)):
            p.start()
            self.addCleanup(p.stop)

    def get(self, model, points):
        out = []
        for p in points:
            h, cell = self.answers.get(p, (1.0, p))
            out.append({"latitude": cell[0], "longitude": cell[1], "current": {"wave_height": h}})
        return out

    def test_the_nearest_in_front_not_the_nearest(self):
        self.assertEqual(om.wave_points("ncep_gfswave025", [(0.0, 0.0)], [90]), [(0.25, 0.25)])

    def test_without_a_facing_the_nearest(self):
        self.assertEqual(om.wave_points("ncep_gfswave025", [(0.0, 0.0)]), [(0.25, 0.0)])

    def test_the_swell_window_decides(self):
        self.assertEqual(om.wave_points("ncep_gfswave025", [(0.0, 0.0)], [0]), [(0.25, 0.0)])

    def test_a_cell_the_api_moves_is_left_out(self):
        self.answers[(0.25, 0.25)] = (1.0, (0.5, 0.25))                  # Florianópolis: 28 km away
        self.assertEqual(om.wave_points("ncep_gfswave025", [(0.0, 0.0)], [90]), [(0.0, 0.5)])

    def test_a_cell_without_waves_is_left_out(self):
        self.answers[(0.25, 0.25)] = (0.0, (0.25, 0.25))
        self.assertEqual(om.wave_points("ncep_gfswave025", [(0.0, 0.0)], [90]), [(0.0, 0.5)])

    def test_nothing_in_front_takes_the_nearest(self):
        with mock.patch.object(om, "_is_sea", lambda lat, lon: lat > 0.1):
            self.assertEqual(om.wave_points("ncep_gfswave025", [(0.0, 0.0)], [180]), [(0.25, 0.0)])

    def test_own_cell_with_waves_needs_no_point(self):
        self.answers[(0.0, 0.0)] = (1.0, (0.0, 0.0))
        self.assertEqual(om.wave_points("ncep_gfswave025", [(0.0, 0.0)], [90]), [None])

    def test_cells_are_kept(self):
        self.answers[(1.0, 1.0)] = (1.0, (0.75, 1.0))
        self.assertEqual(om.cells("ncep_gfswave025", [(1.0, 1.0)]), [(0.75, 1.0)])
        self.assertTrue(om.moved("ncep_gfswave025", (1.0, 1.0), (0.75, 1.0)))
        self.assertFalse(om.moved("ncep_gfswave025", (1.1, 1.0), (1.0, 1.0)))    # the cell it is in
        self.assertFalse(om.moved("ncep_gfswave025", (0.0, 179.95), (0.0, -180.0)))   # across ±180°


class GaussianGrid(unittest.TestCase):
    """ECMWF WAM is the reduced Gaussian grid O1280: the cells the API answered from in 2026-11."""
    M = "ecmwf_wam"

    def near(self, p, lat, lon):
        return any(abs(a - lat) < 2e-4 and abs(b - lon) < 2e-4 for a, b in om.grid(self.M, p[0], p[1], 1))

    def test_rows_and_columns(self):
        self.assertTrue(self.near((27.0, -94.0), 27.029877, -94.0))
        self.assertTrue(self.near((27.1, -94.0), 27.100174, -94.004456))
        self.assertTrue(self.near((40.5, -68.97), 40.45694, -68.92807))
        self.assertTrue(self.near((52.0, -11.47), 51.98594, -11.394501))
        self.assertTrue(self.near((0.5, -30.0), 0.52724075, -30.023499))

    def test_step_by_row(self):
        self.assertAlmostEqual(om.step(self.M, 27.03)[1], 0.1, 3)
        self.assertAlmostEqual(om.step(self.M, 52.0)[1], 0.1651, 3)
        self.assertAlmostEqual(om.step(self.M, 52.0)[0], 0.0703, 3)
        self.assertEqual(om.step(self.M, -52.0), om.step(self.M, 52.0))         # the south, like the north

    def test_a_row_away_is_moved(self):
        # with the 0.1° it was taken for, a cell 0.07° away (the next row, 8 km) was its own
        self.assertTrue(om.moved(self.M, (27.1, -94.0), (27.170473, -94.00891)))
        self.assertFalse(om.moved(self.M, (27.12, -94.0), (27.100174, -94.004456)))
        self.assertFalse(om.moved(self.M, (52.0, -11.47), (51.98594, -11.394501)))   # 0.075° of a 0.165° column


class CellControl(unittest.TestCase):
    M = "ncep_gfswave025"

    def test_wave_point(self):
        spot, wave = (-27.63, -48.45), (-27.75, -48.5)
        self.assertIn("corre", check_spots.cell_problem(self.M, spot, wave, (-28.0, -48.5), 152))
        self.assertIsNone(check_spots.cell_problem(self.M, spot, (-27.75, -48.25), (-27.75, -48.25), 152))
        self.assertIn("detrás", check_spots.cell_problem(self.M, (-27.4, -48.41), (-27.25, -48.5), (-27.25, -48.5), 84))

    def test_own_position(self):
        spot = (-34.04, -53.54)
        self.assertIsNone(check_spots.cell_problem(self.M, spot, None, (-34.0, -53.5), 94))     # the cell it is in
        self.assertIn("detrás", check_spots.cell_problem(self.M, spot, None, (-34.25, -53.5), 56))
        self.assertIn("km", check_spots.cell_problem(self.M, (-34.0, -53.5), None, (-34.5, -53.5), 180))
        self.assertIsNone(check_spots.cell_problem(self.M, spot, None, (-34.25, -53.5), 170))
        self.assertIn("sin respuesta", check_spots.cell_problem(self.M, spot, None, None, 94))

    def test_own_cell_behind(self):
        # BOB HALL PIER (Texas) before its wave=: ECMWF WAM answered from its own cell, 4.6 km behind
        # the beach in the Laguna Madre
        m, spot, lagoon = "ecmwf_wam", (27.5807, -97.2203), (27.5923, -97.2646)
        self.assertTrue(check_spots.own_behind(m, spot, None, lagoon, 115))
        self.assertIsNone(check_spots.cell_problem(m, spot, None, lagoon, 115))              # its waves unknown
        self.assertIn("su celda", check_spots.cell_problem(m, spot, None, lagoon, 115, (0.24, 0.94)))
        self.assertIsNone(check_spots.cell_problem(m, spot, None, lagoon, 115, (0.85, 0.94)))   # the same sea
        self.assertIsNone(check_spots.cell_problem(m, spot, None, lagoon, 115, (0.24, None)))
        self.assertFalse(check_spots.own_behind(m, spot, None, lagoon, 250))                # a swell window that way
        self.assertFalse(check_spots.own_behind(m, spot, None, (27.5810, -97.2290), 115))   # under a km: says nothing
        self.assertFalse(check_spots.own_behind(m, spot, (27.522, -97.1556), lagoon, 115))  # it has a wave point


class SalinityCandidates(unittest.TestCase):
    """salinidad.candidates: the wave point, the line seawards, then the other ways round at each distance, aside
    before behind (on 2026-12-14 the line of Noosa's points, of Seger, Kids Corner and El Paraíso ran along the coast
    and never got to the sea; behind, Kids Corner's nearest sea cell was in another bay)."""

    def test_other_ways_after_the_line(self):
        c = salinidad.candidates(("XX", "A", 0.0, 0.0, 0, None))
        km = lambda p: round(math.hypot(p[0], p[1]) * 111.0)
        way = lambda p: round(math.degrees(math.atan2(p[1], p[0]))) % 360
        n = len(salinidad.STEPS_KM)
        self.assertEqual([(km(p), way(p)) for p in c[1:n]], [(k, 0) for k in salinidad.STEPS_KM[1:]])
        rest = c[n:]
        side = [p for p in rest if min(way(p), 360 - way(p)) <= 90]
        self.assertEqual(rest, side + [p for p in rest if p not in side])               # aside first, then behind
        behind = rest[len(side):]                                                       # (Kids Corner: not Ekas)
        for ps in (side, behind):
            self.assertEqual([km(p) for p in ps], sorted(km(p) for p in ps))            # nearest first
        self.assertEqual({way(p) for p in rest[:2]}, {30, 330})                         # nearest seawards first
        self.assertEqual({way(p) for p in side if km(p) == 5}, {30, 60, 90, 270, 300, 330})
        self.assertEqual({way(p) for p in behind if km(p) == 5}, {120, 150, 180, 210, 240})
        self.assertEqual(salinidad.candidates(("XX", "A", 0.0, 0.0, 0, (1.0, 2.0)))[0], (1.0, 2.0))


class DryMouths(unittest.TestCase):
    """agua_dulce: a mouth in DRY is no fresh water (Chilca's quebrada, 3.3 m3/s by HydroSHEDS, dry most of the year;
    the user on 2026-12-14: «sacala»)."""

    def grid(self, *outs):
        g = {}
        for o in outs:
            g.setdefault((int(math.floor(o[0] * 5)), int(math.floor(o[1] * 5))), []).append(o)
        return g

    def test_chilca_left_out(self):
        chilca = (-12.52708, -76.76458, 3.325)
        self.assertIsNone(agua_dulce.classify(-12.5306, -76.7616, self.grid(chilca)))
        other = (-12.52708, -76.76458 + 1e-3, 3.325)                                    # the same flow elsewhere counts
        self.assertEqual(agua_dulce.classify(-12.5306, -76.7616, self.grid(other))[0], "boca")


class CellsWithFront(unittest.TestCase):
    """check_cells: the own cell behind is judged by its waves against the cell in front, which is proposed."""
    M = "ecmwf_wam"
    ZONE = {"id": "US-X", "m": ["ecmwf_wam"], "s": [["LAGOON", 27.5807, -97.2203, 115, 1],
                                                     ["OPEN", 27.4238, -97.2976, 112, 1]]}

    def test_flagged_with_its_front(self):
        cells = {(27.5807, -97.2203): (27.5923, -97.2646), (27.4238, -97.2976): (27.4517, -97.2483)}
        front = (27.5221, -97.1556)
        means = {check_spots.cell(self.M, 27.5807, -97.2203): 0.24, check_spots.cell(self.M, *front): 0.94}
        used = {"calls": 0, "requests": 0}
        with mock.patch.object(om, "cells", lambda m, pts: [cells[p] for p in pts]), \
                mock.patch.object(om, "front_points", lambda m, items, max_km=om.FIX_KM: [front] * len(items)), \
                mock.patch.object(check_spots, "fetch_points",
                                  lambda want, used, days=14: {k: ([means.get(k, 1.0)] * 48, []) for k in want}):
            out = check_spots.check_cells([self.ZONE], used)
        self.assertEqual([c["spot"] for c in out], ["LAGOON"])
        self.assertEqual(out[0]["front"], list(front))
        self.assertEqual((out[0]["h"], out[0]["hf"]), (0.24, 0.94))

        # its seed says bay (Fort Point, inside the Golden Gate): its own cell, on purpose
        with mock.patch.object(om, "cells", lambda m, pts: [cells[p] for p in pts]), \
                mock.patch.object(om, "front_points", lambda m, items, max_km=om.FIX_KM: [front] * len(items)), \
                mock.patch.object(check_spots, "fetch_points",
                                  lambda want, used, days=14: {k: ([means.get(k, 1.0)] * 48, []) for k in want}):
            self.assertEqual(check_spots.check_cells([self.ZONE], used, bay={("US-X", "LAGOON")}), [])

        # with no cell in front within FIX_KM, the nearest one farther judges it, and none is proposed
        with mock.patch.object(om, "cells", lambda m, pts: [cells[p] for p in pts]), \
                mock.patch.object(om, "front_points", lambda m, items, max_km=om.FIX_KM:
                                  [front if max_km > om.FIX_KM else None] * len(items)), \
                mock.patch.object(check_spots, "fetch_points",
                                  lambda want, used, days=14: {k: ([means.get(k, 1.0)] * 48, []) for k in want}):
            out = check_spots.check_cells([self.ZONE], used)
        self.assertEqual([c["spot"] for c in out], ["LAGOON"])
        self.assertIsNone(out[0]["front"])
        self.assertIn("ninguna a menos de 25 km", out[0]["why"])

        # Open-Meteo stops answering (the hourly limit): the rest of the report is kept
        def refused(*a, **k):
            raise RuntimeError("Open-Meteo unavailable")
        with mock.patch.object(om, "cells", lambda m, pts: [cells[p] for p in pts]), \
                mock.patch.object(om, "front_points", refused), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(check_spots.check_cells([self.ZONE], used), [])


class FrontPoints(unittest.TestCase):
    """front_points asks for every spot's candidates in one go (one by one, in Actions on 2026-11-19,
    they took three hours of SSL timeouts)."""

    def test_one_request_a_look(self):
        asked = []

        def fetch(model, points):                  # every cell answers from itself; south of -34.1, land
            asked.append(len(points))
            return [(1.0 if p[0] > -34.1 else None, p) for p in points]
        spots = [((-34.0, -54.0), 180), ((-33.0, -53.0), 90), ((-30.1, -50.1), 45)]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(om, "CACHE", d), \
                mock.patch.object(om, "_fetch", fetch), mock.patch.object(om, "_is_sea", lambda a, b: True), \
                mock.patch.object(om, "time", mock.Mock()):
            got = om.front_points("ncep_gfswave025", spots, max_km=om.FRONT_KM)
        self.assertEqual(asked, [12, 4])           # the 4 nearest of each, then a wider look for the first only
        self.assertEqual(got, [None, (-33.0, -52.75), (-30.0, -50.0)])


class FlagshipCutOff(unittest.TestCase):
    """A run cut off while it looks for the flagship spots keeps the rest, with the last run's."""
    ZONE = {"id": "UY-X", "m": ["ncep_gfswave025"], "c": "UY", "s": [["A", -34.0, -53.5, 94, "beach"]]}
    CELLS = [{"region": "UY-X", "spot": "A", "cell": [-34.25, -53.5], "wave": None, "km": 28.0, "why": "detrás"}]
    OLD = {"region": "UY-X", "spot": "A", "lat": -34.0, "lon": -53.5, "status": "ok", "km": 0.1}

    def run_main(self, out, argv, flagship):
        with open(os.path.join(out, "spots.json"), "w", encoding="utf-8") as f:
            json.dump({"flagship": [self.OLD]}, f)
        with mock.patch.object(check_spots, "OUT", out), \
                mock.patch.object(check_spots, "zones", return_value=[self.ZONE]), \
                mock.patch.object(check_spots.seeds, "spots", return_value=[{"name": "A", "f": {"top": 1}}]), \
                mock.patch.object(check_spots, "fetch_waves", return_value={}), \
                mock.patch.object(check_spots, "check_cells", return_value=self.CELLS), \
                mock.patch.object(check_spots, "check_flagship", side_effect=flagship) as called, \
                mock.patch.object(sys, "argv", ["check_spots.py"] + argv), \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                check_spots.main()
            except KeyboardInterrupt:
                pass
        return called

    def read(self, out):
        with open(os.path.join(out, "spots.json"), encoding="utf-8") as f:
            data = json.load(f)
        with open(os.path.join(out, "spots.md"), encoding="utf-8") as f:
            return data, f.read()

    def test_cut_off_keeps_the_rest(self):
        with tempfile.TemporaryDirectory() as out:
            self.run_main(out, [], KeyboardInterrupt)
            data, md = self.read(out)
        self.assertEqual(data["cells"], self.CELLS)
        self.assertEqual(data["flagship"], [self.OLD])
        self.assertTrue(data["flagship_old"])
        self.assertIn("Celdas de olas para mirar (1)", md)
        self.assertIn("de la corrida anterior", md)

    def test_whole_run_replaces_them(self):
        with tempfile.TemporaryDirectory() as out:
            self.run_main(out, [], [{"status": "ok", "km": 0.2}])
            data, md = self.read(out)
        self.assertEqual(data["flagship"][0]["km"], 0.2)
        self.assertNotIn("flagship_old", data)
        self.assertNotIn("de la corrida anterior", md)

    def test_no_wikidata_says_so(self):
        with tempfile.TemporaryDirectory() as out:
            called = self.run_main(out, ["--no-wikidata"], [])
            data, md = self.read(out)
        called.assert_not_called()
        self.assertEqual(data["flagship"], [self.OLD])
        self.assertIn("de la corrida anterior", md)


def word(x, y, text):
    return (float(x), float(y), float(x) + 20.0, text)


class Imbituba(unittest.TestCase):
    def test_a_column_with_two_extremes(self):
        """January 2026: the fifth column holds only the end of the 31st."""
        page = [word(24, 100, "24/1")]
        for i in range(12):
            page += [word(24, 110 + 10 * i, "%02d:00" % (i * 2)), word(50, 110 + 10 * i, "▲0,5")]
        page += [word(77, 100, "31/1"), word(77, 110, "02:40"), word(103, 110, "▲0,9"), word(77, 120, "08:19"), word(103, 120, "▼0,4")]
        page += [word(131, 100, "13:31"), word(156, 100, "▲0,5"), word(131, 110, "19:59"), word(156, 110, "▼"), word(170, 110, "-0,1")]
        page += [word(10, 20, "2026")]
        with mock.patch.object(ciram, "words", lambda pdf: [page]):
            year, data = ciram.parse("x.pdf")
        self.assertEqual(year, 2026)
        self.assertEqual(sorted(data[(1, 31)]), [(2, 40, 0.9, True), (8, 19, 0.4, False), (13, 31, 0.5, True), (19, 59, -0.1, False)])
        self.assertEqual(len(data[(1, 24)]), 12)
        self.assertFalse([p for p in ciram.problems(year, data) if "fuera de orden" in p])

    def test_heights_with_a_point(self):
        """The table of 2027 writes 0.7 where the ones before wrote 0,7."""
        page = [word(10, 20, "2027"), word(32, 100, "1/1"), word(32, 110, "0:19"), word(60, 110, "▼"), word(70, 110, "0.4"),
                word(32, 120, "6:51"), word(60, 120, "▲"), word(70, 120, "0.7"), word(32, 130, "20:59"), word(60, 130, "▼"), word(70, 130, "-0.1")]
        with mock.patch.object(ciram, "words", lambda pdf: [page]):
            year, data = ciram.parse("x.pdf")
        self.assertEqual(year, 2027)
        self.assertEqual(data[(1, 1)], [(0, 19, 0.4, False), (6, 51, 0.7, True), (20, 59, -0.1, False)])

    def test_a_title_printed_a_line_early(self):
        """September 2027: «9/9» comes before the last extreme of the 8th."""
        data = {(9, 8): [(8, 29, 0.4, True), (13, 31, 0.6, True)], (9, 9): [(21, 59, 0.3, False), (0, 1, 0.3, False), (3, 4, 0.2, False)]}
        self.assertEqual(len(ciram.early_titles(2027, data)), 1)
        self.assertEqual(data[(9, 8)][-1], (21, 59, 0.3, False))
        self.assertEqual(data[(9, 9)], [(0, 1, 0.3, False), (3, 4, 0.2, False)])
        self.assertEqual(ciram.problems(2027, data), [])

    def test_only_a_title_printed_early_is_mended(self):
        late = {(9, 8): [(13, 31, 0.6, True), (22, 30, 0.3, False)], (9, 9): [(21, 59, 0.3, False), (0, 1, 0.3, False)]}      # not after the day before
        middle = {(1, 23): [(9, 0, 0.5, True)], (1, 24): [(4, 59, 0.6, True), (13, 31, 0.5, True), (12, 16, 0.4, False)]}
        for data in (late, middle):
            self.assertEqual(ciram.early_titles(2027, data), [])
            self.assertIn("fuera de orden", ciram.problems(2027, data)[0])

    def test_problems(self):
        ok = {(1, 1): [(2, 0, 0.5, True), (8, 0, 0.1, False)], (1, 2): [(0, 0, 0.5, True)]}
        self.assertEqual(ciram.problems(2026, ok), [])
        gap = {(1, 31): [(8, 19, 0.4, False)], (2, 1): [(3, 1, 0.8, True)]}
        self.assertIn("18.7 h", ciram.problems(2026, gap)[0])
        diurnal = {(5, 8): [(23, 31, 0.7, True)], (5, 9): [(14, 10, 0.3, False)]}     # 14.6 h, real
        self.assertEqual(ciram.problems(2026, diurnal), [])
        order = {(1, 24): [(4, 59, 0.6, True), (13, 31, 0.5, True), (12, 16, 0.4, False)]}
        self.assertIn("fuera de orden", ciram.problems(2026, order)[0])


class Armada(unittest.TestCase):
    """tools/armada.py: las series de la página (horas de Uruguay a UTC, sin los vacíos) y el CSV que
    suma solo lo nuevo."""

    PAGE = ('g = new Dygraph(document.getElementById("graphM"), [[new Date("2026/11/10 08:40:02"), 0.951],'
            ' [new Date("2026/11/10 08:45:02"), null], [new Date("2026/11/10 08:50:02"), 0.934]], {labels: []});'
            ' h = new Dygraph(document.getElementById("graphT"), [[new Date("2026/11/10 08:40:02"), 18.4]], {});')

    def test_parse(self):
        s = armada.parse(self.PAGE)
        self.assertEqual(sorted(s), ["graphM", "graphT"])
        self.assertEqual(len(s["graphM"]), 2)                       # sin el null
        t = min(s["graphM"])
        self.assertEqual(t, 1794310802)                             # 08:40:02 en Uruguay = 11:40:02 UTC
        self.assertEqual(s["graphT"][t], 18.4)

    def test_merge(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.csv")
            s = armada.parse(self.PAGE)
            self.assertEqual(armada.merge(p, s), 2)
            self.assertEqual(armada.merge(p, s), 0)                 # las 48 h se solapan: nada repetido
            rows = open(p).read().splitlines()
            self.assertEqual(rows[0], "utc,nivel_m,agua_c")
            self.assertEqual(rows[1], "2026-11-10T11:40:02Z,0.951,18.4")
            self.assertEqual(rows[2], "2026-11-10T11:50:02Z,0.934,")

    def test_merge_forecast(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "openmeteo", "la-paloma.csv")
            s = {1794268800: 0.12, 1794272400: -0.034}              # 10/11 00:00 y 01:00 UTC
            self.assertEqual(armada.merge_forecast(p, "2026-11-10", s), 2)
            self.assertEqual(armada.merge_forecast(p, "2026-11-10", {1794276000: 0.2}), 0)    # una vez por día
            self.assertEqual(armada.merge_forecast(p, "2026-11-11", s), 2)
            rows = open(p).read().splitlines()
            self.assertEqual(rows[0], "emitido,utc,nivel_m")
            self.assertEqual(rows[1], "2026-11-10,2026-11-10T00:00Z,0.120")
            self.assertEqual(rows[2], "2026-11-10,2026-11-10T01:00Z,-0.034")
            self.assertEqual(len(rows), 5)


class MareaMeteo(unittest.TestCase):
    """tools/marea_meteo.py: las horas del mareógrafo y el promedio de 25 h que saca la marea."""

    T0 = datetime.datetime(2026, 11, 10, 12, tzinfo=datetime.timezone.utc)

    def test_hourly(self):
        m = datetime.timedelta(minutes=1)
        raw = [(self.T0 - 5 * m, 1.0), (self.T0, 1.2), (self.T0 + 5 * m, 1.1),   # la mediana de las tres
               (self.T0 + 30 * m, 9.0),                                          # lejos de toda hora
               (self.T0 + 60 * m, 2.0)]                                          # una sola: no vale
        self.assertEqual(marea_meteo.hourly(raw), {self.T0: 1.1})

    def test_lowpass(self):
        h = datetime.timedelta(hours=1)
        # una marea de 12,42 h sobre un nivel de 0,3 m: el promedio de 25 h queda cerca de 0,3
        s = {self.T0 + k * h: 0.3 + 0.5 * __import__("math").sin(2 * 3.14159 * k / 12.42) for k in range(30)}
        low = marea_meteo.lowpass(s)
        self.assertEqual(sorted(low), [self.T0 + k * h for k in range(12, 18)])  # solo con las 25 horas
        for v in low.values():
            self.assertAlmostEqual(v, 0.3, delta=0.03)


class Nivel(unittest.TestCase):
    """tools/nivel.py --rayas: el agua de más de cada día como la calculan las apps, y sus percentiles."""

    T0 = 1672531200                                             # 1/1/2023 00:00 UTC

    def series(self, days, step_day):
        """0,1 m cada hora y 0,5 m desde el día step_day."""
        times = [self.T0 + h * 3600 for h in range(days * 24)]
        return times, [0.5 if h >= step_day * 24 else 0.1 for h in range(days * 24)]

    def test_surpluses(self):
        t, lv = self.series(100, 96)
        d = nivel.surpluses(t, lv, 0)
        # del día 92 (el primero con 92 días antes) al 98: el 99 tiene solo 7 horas con las 12 de después
        self.assertEqual(len(d), 7)
        for x in d[:3]:
            self.assertAlmostEqual(x, 0, places=9)              # 92 a 94: todo a 0,1
        self.assertAlmostEqual(d[5], 0.40, places=9)            # el 97: 0,5 menos la referencia, 0,1043 al cm
        self.assertAlmostEqual(d[6], 0.39, places=9)            # el 98: 0,5 menos 0,1087, al cm 0,11

    def test_a_hole_takes_its_hours_out(self):
        t, lv = self.series(100, 96)
        lv[92 * 24 + 12] = None                                 # el mediodía del 92: sus 25 horas no tienen todo
        d = nivel.surpluses(t, lv, 0)
        self.assertEqual(len(d), 6)                             # al 92 le quedan 15 - 25 < 12 horas

    def test_the_ports_hours(self):
        t, lv = self.series(100, 96)
        # a +8 h el día 99 del puerto va de las 21 UTC del 98 a las 11 UTC del 99: tiene sus 15 horas
        self.assertEqual(len(nivel.surpluses(t, lv, nivel.solar(120))), 8)
        self.assertEqual(nivel.solar(-54.95), -4 * 3600)
        self.assertEqual(nivel.solar(-1.48), 0)
        self.assertEqual(nivel.surpluses([], [], 0), [])

    def test_lines(self):
        self.assertIsNone(nivel.lines([0.1] * (nivel.LINES_LEAST - 1)))
        self.assertEqual(nivel.lines([i / 1000 for i in range(-500, 500)]), (0.4, -0.4))

    def test_due_after_a_year(self):
        today = datetime.date(2026, 11, 30)
        self.assertTrue(nivel.due({"ref": 0.05}, today))
        self.assertFalse(nivel.due({"hl_at": "2026-11-30", "hi": 0.3, "lo": -0.3}, today))
        self.assertFalse(nivel.due({"hl_at": "2025-12-01", "hi": 0.3, "lo": -0.3}, today))
        self.assertTrue(nivel.due({"hl_at": "2025-11-30", "hi": 0.3, "lo": -0.3}, today))

    def test_without_lines_due_after_a_month(self):
        today = datetime.date(2026, 11, 30)
        self.assertFalse(nivel.due({"hl_at": "2026-11-01", "hl_days": 318}, today))
        self.assertTrue(nivel.due({"hl_at": "2026-10-31", "hl_days": 318}, today))

    def test_the_series_asked(self):
        self.assertEqual(nivel.span(datetime.date(2026, 11, 30)), (datetime.date(2023, 1, 1), datetime.date(2026, 11, 29)))
        self.assertEqual(nivel.span(datetime.date(2030, 1, 2))[0], datetime.date(2025, 1, 2))
        self.assertAlmostEqual(nivel.weight(datetime.date(2026, 11, 30)), 1429 / 14)

    def test_write_in_order(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(nivel, "OUT", d):
            nivel.write("x", {"hl_days": 9, "hi": 0.3, "port": "x", "ref": 0.05, "otra": 1})
            with open(os.path.join(d, "x.json"), encoding="utf-8") as f:
                self.assertEqual(f.read(), '{"port":"x","ref":0.05,"hi":0.3,"hl_days":9}\n')


class Era5Normals(unittest.TestCase):
    """The requests of tools/era5_normals.py are the ones `swift run normals` asks (surf-dawn: Normals)."""
    TODAY = __import__("datetime").date(2026, 11, 13)

    def zone(self):
        with open(os.path.join(os.path.dirname(HERE), "spots", "r", "UY-MAL.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_the_reference_spot_is_the_one_whose_wave_point_most_share(self):
        z = {"s": [["A", 1, 2, 90, 1], ["B", 1, 3, 90, 1, 5, 6], ["C", 1, 4, 90, 1, 5, 6], ["D", 1, 2, 90, 1]]}
        self.assertEqual(era5.reference(z), 0)      # A and D share (1, 2), B and C (5, 6): a tie, the first
        z["s"].append(["E", 1, 5, 90, 1, 5, 6])
        self.assertEqual(era5.reference(z), 1)      # now (5, 6) has three
        self.assertEqual(era5.reference({"s": [["A", 1, 2, 90, 1]]}), 0)

    def test_maldonado_asks_at_the_bravas_point(self):
        pl = era5.plan(self.zone(), self.TODAY)
        self.assertEqual(pl["spot"], "SHIT POINT")   # the first of the Brava's eleven, not PUNTA DEL CHILENO in the bay
        wind, marine = dict(pl["wind"][1]), dict(pl["marine"][1])
        self.assertEqual((wind["latitude"], wind["longitude"]), ("-34.9727", "-54.9504"))
        self.assertEqual((marine["latitude"], marine["longitude"]), ("-35.0000", "-54.7500"))
        self.assertEqual(wind["models"], "era5")
        self.assertEqual(marine["models"], "era5_ocean")
        self.assertEqual(marine["hourly"], "wave_height,wave_peak_period,wave_direction")
        self.assertEqual((marine["start_date"], marine["end_date"]), ("2016-01-01", "2024-11-17"))
        self.assertEqual(dict(pl["factor_era5"][1])["start_date"], "2026-08-13")
        self.assertEqual(dict(pl["factor_model"][1])["models"], "ncep_gfswave025")

    def test_the_americas_first_from_uruguays_neighbours(self):
        rank = era5.priority()
        order = sorted(rank, key=rank.get)
        self.assertEqual([c.split("-")[0] for c in order[:6]], ["UY"] * 3 + ["AR"] * 3)   # the index's: Uruguay, Argentina
        self.assertLess(rank["BR-SC-FLN"], rank["US-HI-OAN"])
        self.assertLess(rank["US-HI-OAN"], rank["PT-PEN"])                       # the Americas, then Europe
        self.assertLess(rank["PT-PEN"], rank["AU-NSW-SYD"])                      # then Oceania

    def test_a_region_weighs_some_570_calls(self):
        # the waves and the wind with the air's max and min (no more calls: 6 variables), the factor, the water's 3 years
        # (78) and the air's offset (13)
        self.assertAlmostEqual(era5.cost(self.zone(), self.TODAY), 568.0, delta=2)

    def test_the_waves_come_in_the_winds_time_zone(self):
        asked = []

        def get(url, params):
            asked.append(dict(params))
            return {"timezone": "America/Montevideo", "hourly": {"wave_peak_period": [8.0, None]}}

        with mock.patch.object(era5, "get", get):
            b = era5.fetch(self.zone(), self.TODAY)
        self.assertEqual(asked[1]["timezone"], "America/Montevideo")
        self.assertEqual([a["timezone"] for a in asked[4:]], ["America/Montevideo"] * 3)   # the water and the air too
        self.assertEqual([a["timezone"] for a in asked[2:4]], ["GMT", "GMT"])              # the factor's, as they were
        self.assertEqual(asked[0]["daily"], "sunrise,sunset,temperature_2m_max,temperature_2m_min")
        self.assertEqual((asked[4]["latitude"], asked[4]["longitude"]), ("-34.9727", "-54.9504"))   # the water at the spot
        self.assertEqual(asked[5]["models"], "gfs_seamless")                                        # the zone's wind model
        self.assertEqual(sorted(b["asked"]), ["air_era5", "air_model", "factor_era5", "factor_model", "marine", "water", "wind"])
        self.assertEqual(era5.entry(b)["hours"], 1)
        self.assertTrue(era5.current(era5.entry(b), era5.plan(self.zone(), self.TODAY)))
        old = dict(era5.entry(b), v=1)              # asked before the water and the air: again
        self.assertFalse(era5.current(old, era5.plan(self.zone(), self.TODAY)))
        moved = self.zone()
        moved["s"] = moved["s"][[s[0] for s in moved["s"]].index("LA BOCA"):]   # LA BOCA first, its own wave point
        self.assertFalse(era5.current(era5.entry(b), era5.plan(moved, self.TODAY)))


class WindTest(unittest.TestCase):
    """tools/wind.py: the tiles of the weather map, as the phone finds them."""

    LEVELS = [{"deg": 10, "rows": 18, "cols": 36, "offset": 0}, {"deg": 40, "rows": 5, "cols": 9, "offset": 648 * 137842}]

    def test_offsets(self):
        size = len(wind.HOURS) * 2 * wind.N * wind.N
        self.assertEqual(wind.tile_offset(self.LEVELS, -90, -180), (0, size))
        # La Boca: row 5 (-40 to -30), column 12 (-60 to -50)
        self.assertEqual(wind.tile_offset(self.LEVELS, -34.92, -54.87)[0], (5 * 36 + 12) * size)
        self.assertEqual(wind.tile_offset(self.LEVELS, 90, 180)[0], (17 * 36 + 35) * size)
        self.assertEqual(wind.tile_offset(self.LEVELS, -34.92, -54.87, 1)[0], 648 * 137842 + (1 * 9 + 3) * size)

    def test_tiles(self):
        hours = len(wind.HOURS)
        lat = np.arange(721, dtype=np.int32)[None, :, None]
        lon = np.arange(1441, dtype=np.int32)[None, None, :]
        # u holds the latitude's index mod 127, v the longitude's: each point says where it came from
        u = np.broadcast_to((lat % 127).astype(np.int8), (hours, 721, 1441))
        v = np.broadcast_to((lon % 127).astype(np.int8), (hours, 721, 1441))
        parts = wind.tiles(u, v)
        self.assertEqual(len(parts), 18 * 36 + 5 * 9)
        t = np.frombuffer(parts[5 * 36 + 12], np.int8).reshape(hours, 2, wind.N, wind.N)
        self.assertEqual(t[0, 0, 0, 0], (5 * 40) % 127)          # south-west corner: lat -40 is index 200
        self.assertEqual(t[0, 1, 0, 0], (12 * 40) % 127)         # lon -60 is index 480
        self.assertEqual(t[3, 0, 40, 0], (6 * 40) % 127)         # the north edge is the next tile's south
        c = np.frombuffer(parts[648 + 4 * 9 + 8], np.int8).reshape(hours, 2, wind.N, wind.N)
        self.assertEqual(c[0, 0, 40, 0], 720 % 127)              # over the pole, the pole
        self.assertEqual(c[0, 1, 0, 40], 1440 % 127)             # the east edge is 180

    def test_later(self):
        # the second file goes on from the first's last hour, every 6, as far as the waves (ten days)
        self.assertEqual(wind.LATER[0], wind.HOURS[-1])
        self.assertGreaterEqual(wind.LATER[-1], 240)
        self.assertEqual({b - a for a, b in zip(wind.LATER, wind.LATER[1:])}, {6})
        size = len(wind.LATER) * 2 * wind.N * wind.N
        self.assertEqual(wind.tile_offset(self.LEVELS, -34.92, -54.87, hours=wind.LATER), ((5 * 36 + 12) * size, size))

    def test_noon(self):
        self.assertEqual(wind.noon(-55), 15)                     # Uruguay: 15 UTC is 12:00 there
        self.assertEqual(wind.noon(0), 12)
        self.assertEqual(wind.noon(150), 3)                      # Sydney: 03 UTC, 13:00 there
        self.assertEqual(wind.noon(-175), 24)                    # 00 UTC of the next day
        self.assertEqual(wind.noon(175), 0)

    def test_day(self):
        layout = wind.day_layout([(5, 12), (6, 33)])
        self.assertEqual(len(layout), 2 + 5 * 9)
        self.assertEqual(layout[0], (0, 5, 12, 15))
        self.assertEqual(layout[2], (1, 0, 0, 24))               # the coarse ones after, from the south-west
        head = wind.header(layout)
        self.assertEqual(head[:4], b"SDV1")
        self.assertEqual(int.from_bytes(head[7:9], "little"), len(layout))
        self.assertEqual(len(head), 9 + 4 * len(layout))
        self.assertEqual(tuple(head[9:13]), (0, 5, 12, 15))
        lat = np.arange(721, dtype=np.int32)[:, None]
        lon = np.arange(1441, dtype=np.int32)[None, :]
        u = np.broadcast_to((lat % 127).astype(np.int8), (721, 1441))
        v = np.broadcast_to((lon % 127).astype(np.int8), (721, 1441))
        t = np.frombuffer(wind.one_tile(u, v, 0, 5, 12), np.int8).reshape(2, wind.N, wind.N)
        self.assertEqual(t[0, 0, 0], 200 % 127)
        self.assertEqual(t[1, 0, 40], 520 % 127)
        self.assertEqual(wind.gfs_time(datetime.datetime(2026, 11, 12, 15)), ("2026111212", 3))
        self.assertEqual(wind.gfs_time(datetime.datetime(2026, 11, 13, 0)), ("2026111300", 0))


class LeastEnergy(unittest.TestCase):
    """The spots that only work with a big sea (seed min=, "mn" in the region): in reason on its scale."""

    def test_flag(self):
        self.assertEqual(build_zones.seeds.flags("nosnap facing=105 min=350 wave=-35.0;-54.75"),
                         {"nosnap": True, "facing": 105, "min": 350, "wave": (-35.0, -54.75)})

    def test_published(self):
        with open(os.path.join(build_zones.OUT, "r", "UY-MAL.json"), encoding="utf-8") as f:
            z = json.load(f)
        self.assertEqual(z["mn"], {"MAILHOS": 500, "SOYP": 500, "PATORA": 300, "SHIT POINT": 630, "LA VIRGEN": 200,
                                   "EL MARTILLO": 100, "LA BOYA": 150})
        self.assertIn("SHIT POINT", [s[0] for s in z["s"]])


class TimeZone(unittest.TestCase):
    """tools/build_zones.py: a region's time zone ("tz"), the one most of its spots are in."""

    def test_by_the_spots(self):
        for spots, tz in (([(-34.8341, -55.3126)], "America/Montevideo"),     # UY-MAL, Playa Verde
                          ([(-8.8157, 115.0883)], "Asia/Makassar"),           # ID-BAL-BUK, Uluwatu
                          ([(39.4343, -9.2294)], "Europe/Lisbon"),            # PT-PEN, Foz do Arelho
                          ([(37.8883, -25.8242)], "Atlantic/Azores"),         # PT-AZO, Mosteiros: an hour less
                          ([(-37.8208, 174.8121)], "Pacific/Auckland"),       # NZ-RAG, Manu Bay
                          ([(13.0726, 74.7756)], "Asia/Kolkata")):            # IN-W, Mulki: half hours
            self.assertEqual(build_zones.region_tz(spots), (tz, {tz: 1}))

    def test_most_spots_decide(self):
        # AU-QLD-GC: Duranbah is across the border, in New South Wales (summer time there)
        gc = [(-28.1627, 153.5491), (-28.1673, 153.553), (-28.1654, 153.5355)]
        self.assertEqual(build_zones.region_tz(gc), ("Australia/Brisbane", {"Australia/Brisbane": 2, "Australia/Sydney": 1}))
        # BR-NE-PE, one in each: the first one's (Praia do Francês, Alagoas, then Calhetas, Pernambuco)
        self.assertEqual(build_zones.region_tz([(-9.7748, -35.8439), (-8.3448, -34.9441)])[0], "America/Maceio")

    def test_at_sea_the_seas(self):
        self.assertEqual(build_zones.region_tz([(-35.5, -54.0)]), ("Etc/GMT+4", {"Etc/GMT+4": 1}))

    def test_every_published_region_has_one(self):
        import zoneinfo
        known = zoneinfo.available_timezones()
        for path in sorted(glob.glob(os.path.join(build_zones.OUT, "r", "*.json"))):
            with open(path, encoding="utf-8") as f:
                z = json.load(f)
            self.assertIn(z.get("tz"), known, z["id"])


class Shore(unittest.TestCase):
    """tools/lib/shore.py: the land round a spot, closed, for the phones' chart (spots/costa/)."""

    LAT, LON = -34.9629, -54.94

    def line(self, *xy):
        return {"g": [geo.unxy(self.LAT, self.LON, x, y) for x, y in xy]}

    def land(self, *ways):
        return shore.land(list(ways), self.LAT, self.LON)

    @staticmethod
    def dry(rings, x, y):
        """Whether (x, y) is land: the rings filled even-odd, as the phones do."""
        c = False
        for r in rings:
            p = list(zip(r[0::2], r[1::2]))
            for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]):
                if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                    c = not c
        return c

    def test_the_land_is_on_the_left(self):
        east = self.land(self.line((0, -2000), (0, 2000)))           # going north: the land to the west
        self.assertTrue(self.dry(east, -300, 0) and self.dry(east, -10, 700))
        self.assertFalse(self.dry(east, 300, 0) or self.dry(east, 10, -700))
        west = self.land(self.line((0, 2000), (0, -2000)))
        self.assertTrue(self.dry(west, 300, 0))
        self.assertFalse(self.dry(west, -300, 0))

    def test_a_channel_has_two_shores(self):
        r = self.land(self.line((-100, -2000), (-100, 2000)), self.line((100, 2000), (100, -2000)))
        self.assertEqual(len(r), 2)
        self.assertEqual([self.dry(r, x, 0) for x in (-300, 0, 300)], [True, False, True])

    def test_an_island_and_a_lagoon(self):
        ring = [(200, 200), (400, 200), (400, 400), (200, 400), (200, 200)]
        island = self.land(self.line(*ring))
        self.assertTrue(self.dry(island, 300, 300))
        self.assertFalse(self.dry(island, 0, 0))
        lagoon = self.land(self.line(*ring[::-1]))
        self.assertFalse(self.dry(lagoon, 300, 300))
        self.assertTrue(self.dry(lagoon, 0, 0))

    def test_an_island_half_out_that_begins_inside(self):
        # its line begins and ends at a point inside the circle: the two ends are one piece
        r = self.land(self.line((100, 0), (100.3, -1500.7), (1500.1, -1500), (1500, 1500.9), (100.2, 1500), (100, 0)))
        self.assertEqual(len(r), 1)
        self.assertTrue(self.dry(r, 300, 0))
        self.assertFalse(self.dry(r, -300, 0))

    def test_all_water_and_a_line_that_ends(self):
        self.assertEqual(self.land(self.line((5000, -2000), (5000, 2000))), [])
        self.assertEqual(self.land(self.line((100, 100), (103, 100), (103, 103), (100, 100))), [])      # a rock
        self.assertIsNone(self.land(self.line((0, 0), (0, 2000))))

    def test_a_river_is_not_land(self):
        coast = self.line((0, -2000), (0, 2000))                     # the land to the west, a river out to the sea
        river = [[(-2000, -40), (0, -40), (0, 40), (-2000, 40)]]
        r = shore.land([coast], self.LAT, self.LON, [river])
        self.assertEqual([self.dry(r, *p) for p in ((-300, 0), (-2, 0), (-300, 100), (-300, -100), (300, 0))],
                         [False, False, True, True, False])
        self.assertEqual(len(r), 2)                                  # no thread of land across its mouth

    def test_a_lake_with_an_island(self):
        coast = self.line((0, -2000), (0, 2000))
        lake = [[(-600, -200), (-200, -200), (-200, 200), (-600, 200)], [(-450, -50), (-350, -50), (-350, 50), (-450, 50)],
                [(-250, 150), (-248, 150), (-248, 152)], [(-250, 100), (-249, 100)]]          # and two specks
        r = shore.land([coast], self.LAT, self.LON, [lake])
        self.assertEqual([self.dry(r, *p) for p in ((-300, 0), (-400, 0), (-100, 0), (100, 0))], [False, True, True, False])

    def test_a_stream_and_a_pond_leave_the_land_as_it_was(self):
        coast = self.line((0, -2000), (3, -100), (0, 2000))
        stream, pond = [[(-2000, 0), (0, 0), (0, 4), (-2000, 4)]], [[(-300, 300), (-270, 300), (-270, 330), (-300, 330)]]
        self.assertEqual(shore.land([coast], self.LAT, self.LON, [stream, pond]), self.land(coast))

    def test_a_vector_tile(self):
        def field(n, v):
            if isinstance(v, int):
                return bytes([n << 3, v])
            return bytes([n << 3 | 2, len(v)]) + v

        def feature(value, *d):                                      # a square, its steps in zigzag
            geom = bytes([9, d[0], d[0], 26, d[1], 0, 0, d[1], d[1] - 1, 0, 15])
            return field(2, field(2, bytes([0, value])) + field(3, 3) + field(4, geom))
        layer = field(1, b"water") + feature(0, 20, 40) + feature(1, 20, 40) + feature(2, 60, 40)
        layer += field(3, b"class") + b"".join(field(4, field(1, v)) for v in (b"river", b"ocean", b"swimming_pool"))
        self.assertEqual(water._polygons(field(3, layer + field(5, 64))),
                         [[[640, 640, 1920, 640, 1920, 1920, 640, 1920]]])

    def test_a_coast_from_the_satellite(self):
        with open(build_coast.BY_HAND, encoding="utf-8") as f:
            by_hand = json.load(f)
        self.assertTrue(by_hand)
        for name, c in by_hand.items():
            with self.subTest(name):
                self.assertRegex(c["escena"], r"^S2[A-D]_\w+_L2A$")
                self.assertTrue(all(len(r) >= 6 and len(r) % 2 == 0 for r in c["s"][2:]))
        name, c = next(iter(by_hand.items()))
        code, spot = name.split("/", 1)
        way = {"g": [geo.unxy(c["s"][0], c["s"][1], x, 0) for x in (-5000, 5000)]}
        with mock.patch.object(build_coast.osm, "coastline", return_value=[way]), mock.patch.object(build_coast.water, "fetch"), \
                mock.patch.object(build_coast.water, "around", return_value=[]):
            here = build_coast.region({"id": code, "s": [[spot, *c["s"][:2], 90, 1]]})[0]["s"]
            with contextlib.redirect_stdout(io.StringIO()) as said:
                moved = build_coast.region({"id": code, "s": [[spot, c["s"][0], c["s"][1] + 0.001, 90, 1]]})[0]["s"]
        self.assertIn("take it again", said.getvalue())
        self.assertEqual(here[spot], c["s"])
        self.assertNotEqual(moved[spot][2:], c["s"][2:])             # it moved: OpenStreetMap's again

    def test_published(self):
        # nearly every spot with its land from where it is (a run without a region's coastline leaves the one of before),
        # and the sea in front of the beach
        front = n = spots = 0
        for path in sorted(glob.glob(os.path.join(build_zones.OUT, "r", "*.json"))):
            with open(path, encoding="utf-8") as f:
                z = json.load(f)
            path = os.path.join(build_zones.OUT, "costa", os.path.basename(path))
            c = {"id": z["id"], "s": {}}
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    c = json.load(f)
            self.assertEqual(c["id"], z["id"])
            spots += len(z["s"])
            for r in z["s"]:
                s = c["s"].get(r[0])
                if s is None or s[:2] != r[1:3]:
                    continue
                for ring in s[2:]:
                    self.assertEqual(len(ring) % 2, 0)
                    self.assertTrue(all(isinstance(v, int) and abs(v) <= shore.REACH_M for v in ring))
                a = math.radians(r[3])
                n += 1
                front += not self.dry(s[2:], 250 * math.sin(a), 250 * math.cos(a))
        self.assertGreater(n, 0.99 * spots)
        self.assertGreater(front, 0.99 * n)


if __name__ == "__main__":
    unittest.main()
