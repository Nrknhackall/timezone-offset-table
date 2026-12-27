import unittest
from datetime import date

from timezone_offset_table import build_table, render_csv


class TimezoneTableTests(unittest.TestCase):
    def test_tokyo_fixed_offset(self):
        rows = build_table("Asia/Tokyo", date(2024, 1, 1), date(2024, 1, 2))
        self.assertEqual([row[1] for row in rows], ["+09:00", "+09:00"])

    def test_daylight_saving_transition(self):
        rows = build_table("America/New_York", date(2024, 3, 9), date(2024, 3, 11))
        self.assertEqual([row[1] for row in rows], ["-05:00", "-04:00", "-04:00"])
        self.assertEqual([row[3] for row in rows], ["no", "yes", "yes"])

    def test_invalid_range(self):
        with self.assertRaises(ValueError):
            build_table("UTC", date(2024, 1, 2), date(2024, 1, 1))

    def test_historical_offset_seconds_are_preserved(self):
        rows = build_table("America/New_York", date(1883, 11, 17), date(1883, 11, 17))
        self.assertEqual(rows[0][1], "-04:56:02")

    def test_maximum_date_can_be_the_end_of_the_range(self):
        rows = build_table("UTC", date.max, date.max)
        self.assertEqual(rows, [("9999-12-31", "+00:00", "UTC", "no")])

    def test_unknown_timezone(self):
        with self.assertRaises(KeyError):
            build_table("Invalid/Nowhere", date(2024, 1, 1), date(2024, 1, 1))

    def test_csv_output(self):
        rows = build_table("UTC", date(2024, 1, 1), date(2024, 1, 1))
        self.assertEqual(render_csv(rows), "date,utc_offset,abbreviation,dst\n2024-01-01,+00:00,UTC,no\n")


if __name__ == "__main__":
    unittest.main()
