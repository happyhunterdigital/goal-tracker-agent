"""Upgrade the HHD 90-day daily planner CSV (revision 2, 29 December 2026).

Changes:
* Adds two lead-quality columns next to Contacts (12) and Conversations:
  ``Channel`` and ``Next_Step_Due`` (every open proposal gets a follow-up within 2 days).
* Marks the public-holiday weeks explicitly: Week 11 (Tue 23 - Thu 25 Mar) is
  36 contacts on 3 working days; Week 12 (Tue 30 Mar - Fri 2 Apr) is 48 contacts
  on 4 working days.
* Adds three Saturday buffer days - Sat 20 Mar, Sat 27 Mar, Sat 3 Apr - at 12
  catch-up contacts each, so the 780-contact goal stays intact
  (62 working days x 12 = 744 + 36 buffer = 780).

Idempotent: running it again on an already-upgraded file changes nothing.

Usage:
    .\\.venv\\Scripts\\python.exe scripts\\revise_daily_planner.py
    .\\.venv\\Scripts\\python.exe scripts\\revise_daily_planner.py path\\to\\planner.csv
"""

from __future__ import annotations

import csv
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CSV = ROOT / "plans" / "hhd-90-day-planner-daily.csv"
NEW_COLUMNS = ["Channel", "Next_Step_Due"]

BUFFER_DAYS = [
    (
        "Sat 20 Mar",
        "Buffer 1",
        "Buffer day 1 of 3: 12 catch-up contacts (covers the Week 11-12 holiday gap)",
    ),
    (
        "Sat 27 Mar",
        "Buffer 2",
        "Buffer day 2 of 3: 12 catch-up contacts (covers the Week 11-12 holiday gap)",
    ),
    (
        "Sat 3 Apr",
        "Buffer 3",
        "Buffer day 3 of 3: 12 catch-up contacts (covers the Week 11-12 holiday gap)",
    ),
]

WEEK_MARKS = {
    ("Tue 23 Mar", "11"): (
        "Send proposals",
        "Send proposals; Week 11 target: 36 contacts (3 working days - Mon 22 Mar public holiday)",
    ),
    ("Tue 30 Mar", "12"): (
        "Send client reports",
        "Send client reports; Week 12 target: 48 contacts (4 working days - Good Friday 26 Mar, Family Day 29 Mar)",
    ),
}


def upgrade(rows: list[list[str]]) -> tuple[list[list[str]], bool]:
    header = rows[0]
    if NEW_COLUMNS[0] in header:
        return rows, False
    done_index = header.index("Done")
    new_header = header[:done_index] + NEW_COLUMNS + header[done_index:]

    body: list[list[str]] = []
    buffers = iter(BUFFER_DAYS)
    next_buffer = next(buffers, None)
    for row in rows[1:]:
        record = dict(zip(header, row))
        key = (record.get("Date", ""), record.get("Week", ""))
        if key in WEEK_MARKS:
            old, new = WEEK_MARKS[key]
            if record.get("Also today", "").strip() == old:
                record["Also today"] = new
        new_row = [record.get(col, "") for col in header[:done_index]] + ["", ""] + [
            record.get("Done", "FALSE")
        ]
        while next_buffer and _sort_key(next_buffer[0]) < _sort_key(record.get("Date", "")):
            body.append(_buffer_row(next_buffer, new_header))
            next_buffer = next(buffers, None)
        body.append(new_row)
    while next_buffer:
        body.append(_buffer_row(next_buffer, new_header))
        next_buffer = next(buffers, None)
    # Insert buffer rows that come after the final working day (none in practice).
    return [new_header] + body, True


def _buffer_row(spec: tuple[str, str, str], header: list[str]) -> list[str]:
    date, week, note = spec
    record = {
        "Date": date,
        "Week": week,
        "Marketing today": "No post (buffer day)",
        "Also today": note,
        "Contacts (12)": "",
        "Conversations": "",
        "Channel": "",
        "Next_Step_Due": "",
        "Done": "FALSE",
    }
    return [record.get(col, "") for col in header]


def _sort_key(date_text: str) -> "datetime":
    """Parse 'Mon 11 Jan' style labels as 2027 dates for ordering."""
    from datetime import datetime

    try:
        return datetime.strptime(f"{date_text} 2027", "%a %d %b %Y")
    except ValueError:
        return datetime(2099, 12, 31)


def upgrade_file(path: Path) -> bool:
    raw = path.read_bytes()
    encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    text = raw.decode(encoding)
    rows = list(csv.reader(io.StringIO(text, newline="")))
    new_rows, changed = upgrade(rows)
    if not changed:
        print(f"Already up to date: {path}")
        return False
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerows(new_rows)
    path.write_bytes((b"\xef\xbb\xbf" if encoding == "utf-8-sig" else b"") + buffer.getvalue().encode("utf-8"))
    print(f"Upgraded {path}: {len(new_rows) - 1} rows, {len(new_rows[0])} columns")
    return True


def main() -> int:
    paths = [Path(arg) for arg in sys.argv[1:]] or [DEFAULT_CSV]
    for path in paths:
        upgrade_file(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
