"""Year, month and day from a date in a Date column or a filename, in one of the Suite's date formats (#1173).

The Time mapper's dates come from a csv column: a Date column, any column the user picks, or the Document
column, whose filenames end with a date (Title_Author_Reviewer_01-30-2015.txt). parts() finds a date written
in the chosen format anywhere in the value, taking the last one (a filename's date comes last, after titles
that may hold numbers of their own), and returns it as ("yyyy", "yyyy-mm", "yyyy-mm-dd"), with None for the
parts the format does not have. A value with no such date (blank, another format, month 13) gives None, so
the caller can leave the row out and say how many were left out, instead of failing on the whole file.
Separators may be -, /, . or _. Tested in tests/test_date_parts_util.py.
"""

import math
import re

FORMATS = ("mm-dd-yyyy", "dd-mm-yyyy", "yyyy-mm-dd", "yyyy-dd-mm", "yyyy-mm", "yyyy")
_SEP = r"[-/._]"
_FIELD = {"yyyy": r"(?P<y>\d{4})", "mm": r"(?P<m>\d{1,2})", "dd": r"(?P<d>\d{1,2})"}
_PATTERNS = {f: re.compile(r"(?<!\d)" + _SEP.join(_FIELD[p] for p in f.split("-")) + r"(?!\d)") for f in FORMATS}


def _text(value):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))  # 2015.0: a column of years read as numbers with a blank among them
    return str(value)


def parts(value, date_format):
    """(year, month, day) strings for the last date in value written in date_format; None when there is none."""
    if date_format not in _PATTERNS:
        raise ValueError("unknown date format: " + str(date_format))
    for match in reversed(list(_PATTERNS[date_format].finditer(_text(value)))):
        found = match.groupdict()
        year, month, day = found["y"], found.get("m"), found.get("d")
        if month is not None and not 1 <= int(month) <= 12:
            continue
        if day is not None and not 1 <= int(day) <= 31:
            continue
        month = year + "-" + month.zfill(2) if month is not None else None
        day = month + "-" + day.zfill(2) if day is not None else None
        return year, month, day
    return None


def finest(date_format):
    """The finest time unit the format has: "day", "month" or "year"."""
    return "day" if "dd" in date_format else "month" if "mm" in date_format else "year"
