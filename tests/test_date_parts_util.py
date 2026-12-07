"""#1173: dates from a Date column (or a filename) in the Time mapper."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import date_parts_util as dp  # noqa: E402


def test_each_format():
    assert dp.parts("01-30-2015", "mm-dd-yyyy") == ("2015", "2015-01", "2015-01-30")
    assert dp.parts("30-01-2015", "dd-mm-yyyy") == ("2015", "2015-01", "2015-01-30")
    assert dp.parts("2015-01-30", "yyyy-mm-dd") == ("2015", "2015-01", "2015-01-30")
    assert dp.parts("2015-30-01", "yyyy-dd-mm") == ("2015", "2015-01", "2015-01-30")
    assert dp.parts("2015-01", "yyyy-mm") == ("2015", "2015-01", None)
    assert dp.parts("2015", "yyyy") == ("2015", None, None)


def test_filenames_as_before():
    name = "The Girl on the Train_Paula Hawkins_Jean Hanff Korelitz_01-30-2015.txt"
    assert dp.parts(name, "mm-dd-yyyy") == ("2015", "2015-01", "2015-01-30")
    # a number in the title does not get in the way: the last date is the filename's
    assert dp.parts("1984 revisited_10-02-2016.txt", "mm-dd-yyyy") == ("2016", "2016-10", "2016-10-02")


def test_column_values():
    assert dp.parts(2015, "yyyy") == ("2015", None, None)  # a column of years read as numbers
    assert dp.parts(2015.0, "yyyy") == ("2015", None, None)
    assert dp.parts("1/5/2015", "mm-dd-yyyy") == ("2015", "2015-01", "2015-01-05")
    assert dp.parts("2015.01.30", "yyyy-mm-dd") == ("2015", "2015-01", "2015-01-30")


def test_no_date():
    assert dp.parts("", "mm-dd-yyyy") is None
    assert dp.parts(None, "yyyy") is None
    assert dp.parts(float("nan"), "yyyy") is None
    assert dp.parts("2015-01-30", "mm-dd-yyyy") is None  # another format: no garbage month "2015-20"
    assert dp.parts("13-01-2015", "mm-dd-yyyy") is None  # month 13
    with pytest.raises(ValueError):
        dp.parts("2015", "yy")


def test_finest():
    assert [dp.finest(f) for f in dp.FORMATS] == ["day", "day", "day", "day", "month", "year"]
