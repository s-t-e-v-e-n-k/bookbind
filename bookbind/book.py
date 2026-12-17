"""Typed Book dataclass and Goodreads CSV row constructor."""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from .parsing import (
    extract_series_info,
    normalize_series_name,
    parse_date,
    to_float,
    to_int,
)

_TRAILING_PARENS_RE = re.compile(r"\s*\([^()]+\)$")


@dataclass(slots=True)
class Book:
    """Typed book row from a Goodreads library export CSV."""

    title: str
    author: str = ""
    book_id: str = ""
    isbn13: str = ""
    pages: int | None = None
    read_dt: datetime | None = None
    added_dt: datetime | None = None
    bookshelves: set[str] = field(default_factory=set)
    exclusive_shelf: str = ""
    rating: float = 0.0
    review: str = ""
    year_published: int | None = None
    orig_pub_year: int | None = None

    series_name: str | None = field(init=False)
    series_num: float | None = field(init=False)
    series_key: str | None = field(init=False)

    def __post_init__(self) -> None:
        self.author = " ".join(self.author.split())
        self.series_name, self.series_num = extract_series_info(self.title)
        self.series_key = normalize_series_name(self.series_name)

    @classmethod
    def from_csv_row(cls, row: Mapping[str | None, Any]) -> Book:
        clean = defaultdict(
            str, {k: v.strip() for k, v in row.items() if k and v}
        )
        bookshelves = {
            s.strip().lower()
            for s in clean["Bookshelves"].split(",")
            if s.strip()
        }

        return cls(
            title=clean["Title"],
            author=clean["Author"],
            book_id=clean["Book Id"],
            isbn13=clean["ISBN13"].strip('="'),
            pages=to_int(clean["Number of Pages"]),
            read_dt=parse_date(clean["Date Read"]),
            added_dt=parse_date(clean["Date Added"]),
            bookshelves=bookshelves,
            exclusive_shelf=clean["Exclusive Shelf"].lower(),
            rating=to_float(clean["My Rating"], default=0.0),
            review=clean["My Review"],
            year_published=to_int(clean["Year Published"]),
            orig_pub_year=to_int(clean["Original Publication Year"]),
        )

    @property
    def link(self) -> str:
        if not self.book_id:
            return ""
        return f"https://www.goodreads.com/book/show/{self.book_id}"

    @property
    def pub_year(self) -> int | None:
        if self.year_published is not None:
            return self.year_published
        return self.orig_pub_year

    @property
    def first_pub_year(self) -> int | None:
        if self.orig_pub_year is not None:
            return self.orig_pub_year
        return self.year_published

    @property
    def title_no_series(self) -> str:
        cleaned = self.title.strip()
        if not self.series_name:
            return cleaned
        return _TRAILING_PARENS_RE.sub("", cleaned).strip()

    def is_published(self, as_of_year: int) -> bool:
        return self.pub_year is not None and self.pub_year <= as_of_year
