# bookbind

A lightweight package for parsing Goodreads library export CSVs into typed
`Book` and `Library` objects.

## Installation

```bash
pip install -e .
```

Or run directly from the repo root (Python 3.11+):

```bash
python3 -c "import bookbind; print(bookbind.__all__)"
```

## Quick Start

```python
from pathlib import Path

from bookbind import load_library

lib = load_library(Path.home() / "goodreads_library_export.csv")
print(f"Loaded {len(lib.books)} books from {lib.path}")

for book in lib.shelf("to-read"):
    if book.series_name:
        print(f"{book.title} -> {book.series_name} (#{book.series_num})")
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```
