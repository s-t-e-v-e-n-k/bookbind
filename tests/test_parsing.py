"""Unit tests for internal parsing helpers."""

from __future__ import annotations

import unittest
from datetime import UTC, datetime

from bookbind.parsing import (
    extract_series_info,
    normalize_series_name,
    parse_date,
    to_int,
)


class TestToInt(unittest.TestCase):
    def test_to_int(self) -> None:
        self.assertEqual(to_int("472"), 472)
        self.assertIsNone(to_int("472.0"))
        self.assertEqual(to_int(" 2024 "), 2024)
        self.assertEqual(to_int(0), 0)
        self.assertEqual(to_int("0"), 0)
        self.assertIsNone(to_int(""))
        self.assertIsNone(to_int("   "))
        self.assertIsNone(to_int(None))
        self.assertIsNone(to_int("N/A"))
        self.assertIsNone(to_int("nan"))
        self.assertIsNone(to_int("inf"))
        self.assertEqual(to_int("bad", default=-1), -1)


class TestParseDate(unittest.TestCase):
    def test_slash_and_iso_dates(self) -> None:
        self.assertEqual(
            parse_date("2022/10/29"),
            datetime(2022, 10, 29, 0, 0, tzinfo=UTC),
        )
        self.assertEqual(
            parse_date("2022-10-29"),
            datetime(2022, 10, 29, 0, 0, tzinfo=UTC),
        )
        self.assertEqual(
            parse_date(" 2022-10-29T14:30:00+02:00 "),
            datetime(2022, 10, 29, 12, 30, tzinfo=UTC),
        )
        self.assertEqual(
            parse_date("2023-05-01T12:00:00Z"),
            datetime(2023, 5, 1, 12, 0, tzinfo=UTC),
        )

    def test_rfc_dates(self) -> None:
        self.assertEqual(
            parse_date("Sat, 29 Oct 2022 14:30:00 -0400"),
            datetime(2022, 10, 29, 18, 30, tzinfo=UTC),
        )
        self.assertEqual(
            parse_date("Sat, 29 Oct 2022 14:30:00"),
            datetime(2022, 10, 29, 14, 30, tzinfo=UTC),
        )

    def test_invalid_or_empty_dates(self) -> None:
        self.assertIsNone(parse_date(""))
        self.assertIsNone(parse_date("   "))
        self.assertIsNone(parse_date(None))
        self.assertIsNone(parse_date("not-a-date"))


class TestSeriesParsing(unittest.TestCase):
    def test_extract_series_info_numbered(self) -> None:
        self.assertEqual(
            extract_series_info("The Third Victim (FBI Profiler, #2)"),
            ("FBI Profiler", 2.0),
        )
        self.assertEqual(
            extract_series_info("Give Murder a Hand (Westport: Lizzie #2)"),
            ("Westport: Lizzie", 2.0),
        )
        self.assertEqual(
            extract_series_info("Edgedancer (The Stormlight Archive, #2.5)"),
            ("The Stormlight Archive", 2.5),
        )
        self.assertEqual(
            extract_series_info("Dune (Dune Book 1)"),
            ("Dune", 1.0),
        )
        self.assertEqual(
            extract_series_info("Test (My Series Bk. 3)"),
            ("My Series", 3.0),
        )

    def test_extract_series_info_unnumbered_and_format_parens(self) -> None:
        self.assertEqual(
            extract_series_info("Side Story (Cosmere)"),
            ("Cosmere", None),
        )
        self.assertEqual(
            extract_series_info("Dune (Illustrated Edition)"),
            (None, None),
        )
        self.assertEqual(
            extract_series_info("The Hobbit (Hardcover)"),
            (None, None),
        )
        self.assertEqual(
            extract_series_info("Watchmen (Graphic Novel)"),
            (None, None),
        )
        self.assertEqual(
            extract_series_info("Plain Title"),
            (None, None),
        )
        self.assertEqual(extract_series_info(""), (None, None))
        self.assertEqual(extract_series_info(None), (None, None))

    def test_normalize_series_name(self) -> None:
        self.assertIsNone(normalize_series_name(None))
        self.assertIsNone(normalize_series_name(""))
        self.assertIsNone(normalize_series_name("   "))
        self.assertIsNone(normalize_series_name("---"))
        self.assertEqual(
            normalize_series_name("The Porter Sisters"),
            normalize_series_name("porter sisters"),
        )
        self.assertEqual(
            normalize_series_name("The Fall of the Gas-Lit Empire"),
            normalize_series_name("Fall of the Gas-Lit Empire"),
        )
        self.assertEqual(
            normalize_series_name("D.I. Kim Stone"), "di kim stone"
        )
        self.assertEqual(
            normalize_series_name("Jack West Jr."), "jack west jr"
        )
        self.assertEqual(
            normalize_series_name("  The   'Earth’s' \"Saga\", - :  "),
            "earths saga",
        )


if __name__ == "__main__":
    unittest.main()
