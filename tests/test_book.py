"""Unit tests for the Book dataclass and CSV row parsing."""

from __future__ import annotations

import unittest
from datetime import UTC, datetime

from bookbind import Book


class TestBookFromCsvRow(unittest.TestCase):
    def test_parses_standard_and_dirty_fields(self) -> None:
        row = {
            "Book Id": " 20518872 ",
            "Title": " The Fifth Season (The Broken Earth, #1) ",
            "Author": "  N. K.   \t Jemisin  ",
            "ISBN13": '="9780743442534"',
            "Number of Pages": " 472 ",
            "Date Read": "2022/10/29",
            "Date Added": "2021-07-01",
            "Bookshelves": "Fiction, sci-fi,  first-contact ",
            "Exclusive Shelf": " READ ",
            "My Rating": "3.5",
            "My Review": "  <p>Dense</p>  ",
            "Year Published": "2014",
            "Original Publication Year": "2006",
            # Ignored columns & trailing-comma None key:
            "Bookshelves with positions": "fiction (#1)",
            "Read Count": "1",
            "Owned Copies": "0",
            "Publisher": "Tor",
            None: ["extra-trailing-column"],
        }

        book = Book.from_csv_row(row)

        self.assertFalse(hasattr(book, "__dict__"))
        self.assertEqual(book.book_id, "20518872")
        self.assertEqual(
            book.title,
            "The Fifth Season (The Broken Earth, #1)",
        )
        self.assertEqual(book.author, "N. K. Jemisin")
        self.assertEqual(book.isbn13, "9780743442534")
        self.assertEqual(book.pages, 472)
        self.assertEqual(book.read_dt, datetime(2022, 10, 29, tzinfo=UTC))
        self.assertEqual(book.added_dt, datetime(2021, 7, 1, tzinfo=UTC))
        self.assertEqual(
            book.bookshelves,
            {"fiction", "sci-fi", "first-contact"},
        )
        self.assertEqual(book.exclusive_shelf, "read")
        self.assertEqual(book.rating, 3.5)
        self.assertEqual(book.review, "<p>Dense</p>")
        self.assertEqual(book.year_published, 2014)
        self.assertEqual(book.orig_pub_year, 2006)
        self.assertEqual(book.series_name, "The Broken Earth")
        self.assertEqual(book.series_num, 1.0)
        self.assertEqual(book.series_key, "broken earth")
        self.assertEqual(
            book.link, "https://www.goodreads.com/book/show/20518872"
        )

    def test_dirty_numbers_empty_isbn_and_rfc_date(self) -> None:
        row = {
            "Title": "Standalone",
            "Author": "Author Name",
            "Exclusive Shelf": "to-read",
            "ISBN13": '=""',
            "Number of Pages": "unknown",
            "My Rating": "not-a-rating",
            "Date Read": "",
            "Date Added": "Mon, 02 Jan 2023 10:00:00 +0000",
            "Year Published": "nan",
            "Original Publication Year": "",
        }
        book = Book.from_csv_row(row)
        self.assertEqual(book.isbn13, "")
        self.assertIsNone(book.pages)
        self.assertEqual(book.rating, 0.0)
        self.assertIsNone(book.read_dt)
        self.assertEqual(
            book.added_dt,
            datetime(2023, 1, 2, 10, 0, tzinfo=UTC),
        )
        self.assertIsNone(book.year_published)
        self.assertIsNone(book.orig_pub_year)
        self.assertEqual(book.link, "")

    def test_rating_non_finite_values_default_to_zero(self) -> None:
        for bad in ("nan", "inf", "-inf", "", "   ", "abc"):
            row = {"Title": "X", "Author": "Y", "My Rating": bad}
            self.assertEqual(Book.from_csv_row(row).rating, 0.0)


class TestBookProperties(unittest.TestCase):
    def test_title_no_series_variants(self) -> None:
        self.assertEqual(
            Book(title="Steelheart (The Reckoners, #1)").title_no_series,
            "Steelheart",
        )
        edgedancer = Book(title="Edgedancer (The Stormlight Archive, #2.5)")
        self.assertEqual(edgedancer.title_no_series, "Edgedancer")
        self.assertEqual(
            Book(title="Side Story (Cosmere)").title_no_series,
            "Side Story",
        )
        self.assertEqual(
            Book(title="Dune (Illustrated Edition)").title_no_series,
            "Dune (Illustrated Edition)",
        )
        self.assertEqual(
            Book(title="Work (Annotated) (My Series, #3)").title_no_series,
            "Work (Annotated)",
        )

    def test_publication_year_and_is_published(self) -> None:
        year_only = Book(title="A", year_published=2020, orig_pub_year=None)
        self.assertEqual(year_only.pub_year, 2020)
        self.assertEqual(year_only.first_pub_year, 2020)
        self.assertTrue(year_only.is_published(2020))
        self.assertFalse(year_only.is_published(2019))

        orig_only = Book(title="B", year_published=None, orig_pub_year=2015)
        self.assertEqual(orig_only.pub_year, 2015)
        self.assertEqual(orig_only.first_pub_year, 2015)
        self.assertTrue(orig_only.is_published(2026))

        reprint = Book(title="C", year_published=2030, orig_pub_year=2018)
        self.assertEqual(reprint.pub_year, 2030)
        self.assertEqual(reprint.first_pub_year, 2018)
        self.assertFalse(reprint.is_published(2026))
        self.assertTrue(reprint.is_published(2030))

        unknown = Book(title="D")
        self.assertIsNone(unknown.pub_year)
        self.assertIsNone(unknown.first_pub_year)
        self.assertFalse(unknown.is_published(2026))

    def test_series_key_normalization(self) -> None:
        b1 = Book(title="Book 1 (The Porter Sisters, #1)")
        b2 = Book(title="Book 2 (Porter Sisters, #2)")
        self.assertEqual(b1.series_name, "The Porter Sisters")
        self.assertEqual(b2.series_name, "Porter Sisters")
        self.assertEqual(b1.series_key, "porter sisters")
        self.assertEqual(b1.series_key, b2.series_key)

        b3 = Book(title="Silent Scream (D.I. Kim Stone, #1)")
        b4 = Book(title="Evil Games (DI Kim Stone, #2)")
        self.assertEqual(b3.series_key, "di kim stone")
        self.assertEqual(b3.series_key, b4.series_key)

        standalone = Book(title="Standalone Novel")
        self.assertIsNone(standalone.series_name)
        self.assertIsNone(standalone.series_key)


if __name__ == "__main__":
    unittest.main()
