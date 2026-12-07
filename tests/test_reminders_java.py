"""#1839: the CoreNLP, CoreNLP sentiment and SVO reminders sent users to java.com for Java.

The downloaded NLP Suite carries its own Java, and a source install needs Java 17 or later, which the rest of the
Suite (IO_libraries_util, the Java TIPS) takes from Eclipse Temurin. The reminders now say the same.
"""

import os

_ROOT = os.path.join(os.path.dirname(__file__), "..")
_FILES = [os.path.join(_ROOT, "src", "reminders_util.py"), os.path.join(_ROOT, "reminders", "reminders.csv")]


def test_no_reminder_points_to_java_com():
    for path in _FILES:
        assert "java.com" not in open(path, encoding="utf-8").read(), path


def test_the_java_reminders_point_to_temurin_17():
    for path in _FILES:
        text = open(path, encoding="utf-8").read()
        assert text.count("adoptium.net/temurin/releases/?version=17") >= 2, path
