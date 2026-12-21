"""Check a column of a CSV file."""

from __future__ import annotations

import csv
import io
from pathlib import Path

from ._check import Kind, check
from ._errors import Lang

ADDED = ("qujat_ok", "qujat_problem", "qujat_hint")


def decode(raw: bytes) -> str:
    """Decode UTF-8 or the Kazakh Windows code page, which old Excel files use (a superset of Russian letters)."""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("kz1048")


def check_csv(source: Path, column: str, kind: Kind | None = None, lang: Lang = "ru") -> tuple[str, int, int]:
    """Return the table with three columns added, the number of checked rows and the number of bad ones.

    Rows where the column is empty stay unmarked.
    """
    text = decode(source.read_bytes())
    header_line = text.split("\n", 1)[0]
    delimiter = max(";,\t", key=header_line.count)
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter=delimiter))
    if not rows:
        raise ValueError("the file is empty")
    header = rows[0]
    names = [name.strip().casefold() for name in header]
    if column.strip().casefold() not in names:
        raise ValueError(f"no column {column!r}, the file has: {', '.join(header)}")
    index = names.index(column.strip().casefold())

    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter=delimiter)
    writer.writerow([*header, *ADDED])
    checked = bad = 0
    for row in rows[1:]:
        if not row:
            continue
        row += [""] * (len(header) - len(row))
        marks = ["", "", ""]
        if row[index].strip():
            result = check(row[index], kind)
            checked += 1
            if result.error:
                bad += 1
                marks = ["no", result.error.message(lang), result.error.hint or ""]
            else:
                marks = ["yes", "", ""]
        writer.writerow([*row, *marks])
    return out.getvalue(), checked, bad
