"""Offline tests of tools/completo.py: python3 -m unittest discover -s tools -p "test_*.py" """
import datetime
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import completo  # noqa: E402
import era5_normals  # noqa: E402

ZONE = {"id": "XX-A", "m": ["ncep_gfswave025", "gfs_seamless"], "p": [["port-a", 1.0, 2.0, 50, 0]],
        "s": [["A", -10.0, -77.0, 250, 1], ["B", -10.5, -77.2, 250, 1], ["C", -11.0, -77.4, 250, 1]]}


class Scale(unittest.TestCase):
    def test_a_region_without_a_row(self):
        found = {}
        completo.check_scale({"XX-A": ZONE}, {}, found)
        self.assertEqual(found, {"escala": {"XX-A": ["sin escala"]}})

    def test_the_row_names_another_spot(self):
        found = {}
        completo.check_scale({"XX-A": ZONE}, {"XX-A": {"lat": "-10.5", "lon": "-77.2", "spot": "A"}}, found)
        self.assertEqual(found, {"escala": {"XX-A": ["medida en A, hoy toca B"]}})

    def test_the_row_names_the_middle_spot(self):
        found = {}
        completo.check_scale({"XX-A": ZONE}, {"XX-A": {"lat": "-10.75", "lon": "-77.25", "spot": "B"}}, found)
        self.assertEqual(found, {})

    def test_a_row_of_before_at_the_sea_cell_in_front(self):
        found = {}
        completo.check_scale({"XX-A": ZONE}, {"XX-A": {"lat": "-10.5", "lon": "-77.5", "spot": ""}}, found)
        self.assertEqual(found, {})                                     # 33 km: the cell in front

    def test_a_row_of_before_far_from_the_middle_spot(self):
        found = {}
        completo.check_scale({"XX-A": ZONE}, {"XX-A": {"lat": "-10.0", "lon": "-77.0", "spot": ""}}, found)
        self.assertEqual(list(found["escala"]), ["XX-A"])


class Tides(unittest.TestCase):
    def test_a_region_without_ports_and_a_zone_built_before_them(self):
        found = {}
        zs = {"XX-A": ZONE, "XX-B": dict(ZONE, id="XX-B")}
        completo.check_tides(zs, {"XX-B": [["port-b", 1.0, 2.0, 50, 0]]}, found)
        self.assertEqual(found, {"mareas": {"XX-A": ["la región no está en tide/regions.json"],
                                            "XX-B": ["zona armada con otros puertos"]}})


class Salinity(unittest.TestCase):
    def test_the_first_thing_missing(self):
        found = {}
        state = {"XX-A/A": {}, "XX-A/B": {}, "XX-A/C": {}}
        completo.check_salinity({"XX-A": ZONE}, state, {"XX-A": {"A", "B"}}, {"XX-A": {"A"}}, found)
        self.assertEqual(found, {"salinidad": {"XX-A": ["B: sin la historia", "C: sin el día"]}})
        found = {}
        completo.check_salinity({"XX-A": ZONE}, {}, {}, {}, found)
        self.assertEqual(len(found["salinidad"]["XX-A"]), 3)


class Mouths(unittest.TestCase):
    def test_a_spot_whose_mouth_is_not_todays(self):
        found = {}
        published = {"XX-A": {"A": ["boca", 0.5, 10.0, -10.0, -77.0, None]}}
        expected = {"XX-A": {"A": ["boca", 0.5, 10.0, -10.0, -77.0, None], "C": ["cerca", 2.0, 40.0, -11.0, -77.4, None]}}
        completo.check_mouths({"XX-A": ZONE}, published, expected, found)
        self.assertEqual(found, {"bocas": {"XX-A": ["C"]}})


class Era5(unittest.TestCase):
    def test_asked_at_a_reference_spot_that_moved(self):
        pl = era5_normals.plan(ZONE, datetime.date.today())
        entry = {"v": era5_normals.VERSION, "spot": pl["spot"], "at": [0.0, 0.0], "wave": pl["wave"]}
        found = {}
        completo.check_era5({"XX-A": ZONE}, {"XX-A": entry}, found)
        self.assertEqual(found, {"era5": {"XX-A": ["bajada en A, que se movió"]}})
        found = {}
        completo.check_era5({"XX-A": ZONE}, {"XX-A": dict(entry, at=pl["at"])}, found)
        self.assertEqual(found, {})

    def test_normal_done_before_its_era5(self):
        found = {}
        completo.check_normals({"XX-A": ZONE, "XX-B": ZONE}, {"XX-A": {}}, {"XX-A": {"fetched": "2026-12-15"}},
                               "2026-12-14", found)
        self.assertEqual(found, {"normal": {"XX-A": ["ERA5 bajado el 2026-12-15, lo normal es del 2026-12-14"],
                                            "XX-B": ["sin lo normal"]}})


if __name__ == "__main__":
    unittest.main()
