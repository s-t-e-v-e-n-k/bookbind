"""Unit tests for Library loading and shelf lookup."""

from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from bookbind import load_library

FULL_HEADERS = (
    "Book Id,Title,Author,ISBN13,My Rating,Number of Pages,"
    "Year Published,Original Publication Year,Date Read,Date Added,"
    "Bookshelves,Exclusive Shelf,My Review"
)


class TestLoadLibrary(unittest.TestCase):
    def test_loads_trailing_commas_and_shelves(self) -> None:
        csv_content = "\n".join(
            [
                FULL_HEADERS,
                (
                    '1,"Book One (Alpha, #1)",Alice  Smith,="9780000000001",'
                    "4,300,2020,2019,2023/01/15,2022/12/01,"
                    '"fiction, alpha-shelf",read,Nice,EXTRA_COL'
                ),
                (
                    '2,"Book Two (Alpha, #2)",Alice Smith,="9780000000002",'
                    "0,320,2022,2022,,2023/02/01,"
                    '"to-read, alpha-shelf",to-read,'
                ),
                (
                    '3,"In Progress",Bob Jones,="",'
                    "0,200,2021,2021,,2024/01/01,"
                    '"currently-reading, favorites",currently-reading,'
                ),
                "",
            ]
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "export.csv"
            csv_path.write_text(csv_content, encoding="utf-8")

            lib = load_library(csv_path)

        self.assertEqual(lib.path, csv_path)
        self.assertEqual(len(lib.books), 3)
        self.assertEqual([b.book_id for b in lib.shelf("read")], ["1"])
        self.assertEqual([b.book_id for b in lib.shelf("to-read")], ["2"])
        self.assertEqual(
            [b.book_id for b in lib.shelf("currently-reading")], ["3"]
        )
        self.assertEqual(
            [b.book_id for b in lib.shelf("alpha-shelf")], ["1", "2"]
        )
        self.assertEqual([b.book_id for b in lib.shelf("favorites")], ["3"])
        self.assertEqual(lib.books[0].author, "Alice Smith")
        self.assertEqual(lib.books[0].isbn13, "9780000000001")

    def test_accepts_str_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "export.csv"
            csv_path.write_text(
                "Title,Author,Exclusive Shelf\nBook A,Jane Doe,read\n",
                encoding="utf-8",
            )
            lib = load_library(str(csv_path))

        self.assertEqual(lib.path, csv_path)
        self.assertEqual(len(lib.books), 1)

    def test_missing_path_raises_file_not_found(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(FileNotFoundError):
                load_library(Path(tmpdir) / "nonexistent.csv")

    def test_directory_path_raises_is_a_directory_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(IsADirectoryError):
                load_library(tmpdir)

    def test_missing_required_headers_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_csv = Path(tmpdir) / "bad.csv"
            bad_csv.write_text(
                "Title,Author\nDune,Frank Herbert\n", encoding="utf-8"
            )

            with self.assertRaises(ValueError) as ctx:
                load_library(bad_csv)
            self.assertIn("Exclusive Shelf", str(ctx.exception))

            empty_csv = Path(tmpdir) / "empty.csv"
            empty_csv.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_library(empty_csv)

    def test_malformed_csv_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_csv = Path(tmpdir) / "oversized.csv"
            bad_csv.write_text(
                'Title,Author,Exclusive Shelf\n"Very Long Title",A,read\n',
                encoding="utf-8",
            )
            prev_limit = csv.field_size_limit(10)
            try:
                with self.assertRaises(ValueError) as ctx:
                    load_library(bad_csv)
            finally:
                csv.field_size_limit(prev_limit)
            self.assertIn("Malformed CSV", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
