"""CSV loader and Library container for Goodreads library exports."""

from __future__ import annotations

import csv
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from .book import Book

REQUIRED_HEADERS: tuple[str, ...] = ("Title", "Author", "Exclusive Shelf")


@dataclass(slots=True)
class Library:
    """Parsed Goodreads library export with shelf lookup."""

    books: tuple[Book, ...]
    path: Path

    def shelf(self, name: str) -> list[Book]:
        """Return books on the given exclusive or tag shelf."""
        target = name.strip().lower()
        return [
            book
            for book in self.books
            if target in (book.bookshelves | {book.exclusive_shelf})
        ]


def _validate_headers(fieldnames: Sequence[str] | None, path: Path) -> None:
    if not fieldnames:
        raise ValueError(
            f"CSV file '{path}' is empty or missing a header row."
        )
    missing = [h for h in REQUIRED_HEADERS if h not in fieldnames]
    if missing:
        cols = ", ".join(missing)
        raise ValueError(
            f"CSV file '{path}' is missing required header(s): {cols}"
        )


def load_library(csv_path: str | Path) -> Library:
    """Load and parse a Goodreads library export CSV into a Library."""
    path = Path(csv_path)
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        try:
            _validate_headers(reader.fieldnames, path)
            books = tuple(Book.from_csv_row(row) for row in reader)
        except csv.Error as exc:
            raise ValueError(f"Malformed CSV file '{path}': {exc}") from exc
    return Library(books=books, path=path)
