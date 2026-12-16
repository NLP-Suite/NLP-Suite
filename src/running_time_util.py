"""How long a long analysis may take, from the corpus's word count (#883, #547; 1.6.60).

The minutes are those measured on 117,000 words on a Mac (docs/future-work.md, Performance): most on 300 news
articles (12 Dec 2026); BERT and Stanza NER, Stanza sentiment and BERT word embeddings, timed together there at "2.5
to 6 minutes", one by one on 300 pieces of LitBank's novels of 390 words each (16 Dec, 1.6.61), a corpus on which
GLiNER and Stanza's parse came within 15% of their 12 Dec minutes. BERT sentiment has no start message to show its
time in. The tools timed at under 1.5 minutes have none: on a course-sized corpus they are short runs.

The time is taken as growing with the number of words. The range runs from the measured time to SLOWER times it,
for a slower computer than the one they were measured on, and is not shown when its upper end is under SHORT
minutes. It is shown in the analysis's own start message, not in a window of its own.

No third-party imports. Tested in tests/test_running_time_util.py.
"""

import math
import os
import re

MEASURED_WORDS = 117_000

# tool -> (minutes, minutes) on MEASURED_WORDS words
MINUTES = {
    "GLiNER": (6.3, 6.3),
    "Stanza parser": (7.5, 7.5),
    "Stanza SVO": (7.8, 7.8),
    "Stanza coreference": (15, 15),
    "Stanza NER": (3.5, 3.5),
    "Stanza sentiment": (3.7, 3.7),
    "Stanford CoreNLP parser (pcfg)": (15, 15),
    "Stanford CoreNLP SVO": (9.7, 9.7),
    "BERT NER": (2.5, 2.5),
    "BERT word embeddings": (3.7, 3.7),
    "Maverick coreference": (5.4, 5.4),
}

# the Windows figures of 9 Nov were 2 to 3 times the Mac's (docs/future-work.md, Performance, Opening a GUI)
SLOWER = 3
# no estimate for a run that should take less (upper end of the range, in minutes)
SHORT = 2


def stanza_tool(annotator_params):
    """The MINUTES key of a Stanza_annotate run, or None for an annotator that was not timed."""
    text = str(annotator_params)
    if "SVO" in text.upper():
        return "Stanza SVO"
    if "depparse" in text:
        return "Stanza parser"
    if "NER" in text:
        return "Stanza NER"
    if "sentiment" in text:
        return "Stanza sentiment"
    return None


def CoreNLP_tool(annotator_params):
    """The MINUTES key of a CoreNLP_annotate run, or None for an annotator that was not timed."""
    text = str(annotator_params)
    if "SVO" in text.upper():
        return "Stanford CoreNLP SVO"
    if "parser (pcfg)" in text:
        return "Stanford CoreNLP parser (pcfg)"
    return None


def estimate_minutes(tool, words):
    """(fewest, most) minutes for `words` words, or None for a tool that was not timed."""
    if tool not in MINUTES or not words:
        return None
    low, high = MINUTES[tool]
    scale = words / MEASURED_WORDS
    return low * scale, high * scale * SLOWER


def _rounded(minutes, up):
    """Minutes as a person would say them: whole minutes under 10, then 5s, then half hours; the lower end of the
    range rounded down, the upper end up, so the range holds the computed one."""
    step = 1 if minutes < 10 else 5 if minutes < 60 else 30
    steps = minutes / step
    steps = math.ceil(steps - 1e-9) if up else math.floor(steps + 1e-9)
    return max(1, steps * step)


def _say(minutes):
    if minutes >= 60:
        hours = minutes / 60
        return (str(int(hours)) if hours == int(hours) else str(hours)) + (" hour" if hours == 1 else " hours")
    return str(minutes) + (" minute" if minutes == 1 else " minutes")


def estimate_text(tool, words):
    """'For your 50,000 words this may take about 3 to 8 minutes (an estimate: it varies by computer).' or ''
    when the tool was not timed or the run should be short."""
    span = estimate_minutes(tool, words)
    if span is None or span[1] < SHORT:
        return ""
    low, high = _rounded(span[0], up=False), _rounded(span[1], up=True)
    if low == high:
        when = "about " + _say(low)
    elif low >= 60 or high < 60:
        unit = " hours" if low >= 60 else " minutes"
        when = "about " + _say(low).split(" ")[0] + " to " + _say(high).split(" ")[0] + unit
    else:
        when = "about " + _say(low) + " to " + _say(high)
    return f"For your {words:,} words this may take {when} (an estimate: it varies by computer)."


def corpus_words(inputFilename="", inputDir=""):
    """The number of words (runs of non-space characters) in the input txt file, or in the txt files of the input
    folder (not its subfolders). 0 when there are none."""
    if inputFilename:
        paths = [inputFilename] if inputFilename.lower().endswith(".txt") else []
    elif inputDir and os.path.isdir(inputDir):
        paths = [os.path.join(inputDir, f) for f in sorted(os.listdir(inputDir)) if f.lower().endswith(".txt")]
    else:
        paths = []
    words = 0
    for path in paths:
        try:
            with open(path, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    words += len(re.findall(r"\S+", line))
        except OSError:
            continue
    return words


def start_line(tool, inputFilename="", inputDir=""):
    """The line the analysis's start message adds, or '' (an untimed tool, a short run, no txt input)."""
    if tool not in MINUTES:
        return ""
    return estimate_text(tool, corpus_words(inputFilename, inputDir))
