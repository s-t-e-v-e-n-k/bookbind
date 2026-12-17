"""bookbind: Stdlib-only parser for Goodreads library export CSVs."""

from __future__ import annotations

from .book import Book
from .library import Library, load_library

__version__ = "0.1.2"

__all__ = [
    "Book",
    "Library",
    "load_library",
]
