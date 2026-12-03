"""N-grams VIEWER (N-Grams and Co-Occurrences GUI): how often each search word or phrase occurs in each period of the
dates embedded in the filenames (e.g. The New York Times_12-18-1899.txt), as in Google's Ngram Viewer (#1489, #482).

The VIEWER had been switched off ("temporarily disconnected") since 2024: its counting was interleaved with the
co-occurrence viewer's and commented out. This module is the viewer on its own. viewer_table is pure (tested in
tests/test_NGrams_viewer_util.py); ngrams_viewer reads the files, writes the csv files and the chart.
"""

import os
import re

PER_WORDS = 10000  # rates per 10,000 words, so periods with more text are not favoured


def search_terms(search_words):
    """The comma-separated search words or phrases typed in the GUI, each once."""
    return list(dict.fromkeys(t.strip() for t in str(search_words).split(",") if t.strip()))


def period_label(date, aggregation, number_of_years=0, first_year=None):
    """The period a date falls in: "1899" (year), "1899-Q4" (quarter), "1899-12" (month), or "1891-1900" (group of
    number_of_years years counted from first_year)."""
    if aggregation == "quarter":
        return f"{date.year}-Q{(date.month - 1) // 3 + 1}"
    if aggregation == "month":
        return f"{date.year}-{date.month:02d}"
    if "group" in aggregation and number_of_years > 1:
        start = first_year + (date.year - first_year) // number_of_years * number_of_years
        return f"{start}-{start + number_of_years - 1}"
    return str(date.year)


def count_term(text, term, case_sensitive=True, exact=True):
    """Occurrences of a word or phrase. exact: whole words only ("mob" not in "mobs"); the words of a phrase may be
    separated by any white space."""
    words = [re.escape(w) for w in term.split()]
    pattern = r"\s+".join(words)
    if exact:
        pattern = r"(?<!\w)" + pattern + r"(?!\w)"
    return len(re.findall(pattern, text, flags=0 if case_sensitive else re.IGNORECASE))


def viewer_table(dated_texts, terms, aggregation, *, number_of_years=0, case_sensitive=True, exact=True):
    """dated_texts: [(date, text)]. One row per period (in date order) and term (in the order given): Period,
    Search word(s), Frequency, Words in period, Frequency per 10,000 words; a term absent from a period has 0."""
    first_year = min((d.year for d, _ in dated_texts), default=0)
    counts = {}
    words = {}
    order = []
    for date, text in sorted(dated_texts, key=lambda dt: dt[0]):
        period = period_label(date, aggregation, number_of_years, first_year)
        if period not in words:
            order.append(period)
            words[period] = 0
            counts[period] = dict.fromkeys(terms, 0)
        words[period] += len(re.findall(r"\w+", text))
        for term in terms:
            counts[period][term] += count_term(text, term, case_sensitive, exact)
    rows = []
    for period in order:
        for term in terms:
            n = counts[period][term]
            rows.append(
                {
                    "Period": period,
                    "Search word(s)": term,
                    "Frequency": n,
                    "Words in period": words[period],
                    "Frequency per 10,000 words": round(n / words[period] * PER_WORDS, 2) if words[period] else 0.0,
                }
            )
    return rows


def ngrams_viewer(
    *,
    inputDir,
    outputDir,
    search_words,
    aggregation,
    number_of_years,
    date_format,
    items_separator,
    date_position,
    case_sensitive,
    exact,
    lemmatize,
    chartPackage,
    dataTransformation,
):
    """Runs the VIEWER on the txt files of inputDir; returns the files to open. Files whose name has no valid date in
    the configured position are left out (the GUI lists them before it gets here)."""
    import tkinter.messagebox as mb

    import pandas as pd

    import charts_util
    import IO_files_util

    terms = search_terms(search_words)
    dated_texts = []
    for name in sorted(os.listdir(inputDir)):
        if not name.endswith(".txt"):
            continue
        date = IO_files_util.getDateFromFileName(name, date_format, items_separator, date_position, errMsg=False)[0]
        if not date:
            continue
        with open(os.path.join(inputDir, name), encoding="utf-8", errors="ignore") as f:
            text = f.read()
        if lemmatize:
            from NGrams_CoOccurrences_util import prepare_text_with_options

            text = prepare_text_with_options(text, case_sensitive, exact, True)
        dated_texts.append((date, text))
    if lemmatize:
        # Stanza returns lemmas in lower case (except proper names): match the search words the same way
        terms = [t.lower() for t in terms]
        case_sensitive = False
    if not dated_texts:
        mb.showwarning(
            title="No dated files",
            message="No txt file in the input directory has a date in the filename in the configured format and "
            "position, so there is nothing for the N-grams VIEWER to plot.",
        )
        return []

    rows = viewer_table(
        dated_texts, terms, aggregation, number_of_years=number_of_years, case_sensitive=case_sensitive, exact=exact
    )
    label = "N-grams_VIEWER_" + aggregation.replace(" ", "_")
    longFilename = IO_files_util.generate_output_file_name("", inputDir, outputDir, ".csv", label)
    pd.DataFrame(rows).to_csv(longFilename, encoding="utf-8", index=False)

    # one column per search term, for the line chart
    rate = "Frequency per 10,000 words"
    wide = pd.DataFrame(rows).pivot(index="Period", columns="Search word(s)", values=rate)
    wide = wide.loc[list(dict.fromkeys(r["Period"] for r in rows)), terms].reset_index()
    wideFilename = IO_files_util.generate_output_file_name("", inputDir, outputDir, ".csv", label + "_chart")
    wide.to_csv(wideFilename, encoding="utf-8", index=False)

    filesToOpen = [longFilename, wideFilename]
    outputFiles = charts_util.run_all(
        [[0, i] for i in range(1, len(terms) + 1)],  # x = Period (column 0), one line per term (by index)
        wideFilename,
        outputDir,
        outputFileLabel=label,
        chartPackage=chartPackage,
        dataTransformation=dataTransformation,
        chart_type_list=["line"],
        chart_title="N-grams VIEWER - "
        + ", ".join(terms)
        + " per 10,000 words, by "
        + aggregation,  # no ":" (file name)
        column_xAxis_label_var=aggregation.capitalize(),
        column_yAxis_label_var=rate,
        count_var=0,
    )
    if outputFiles:
        filesToOpen.extend([outputFiles] if isinstance(outputFiles, str) else outputFiles)
    return filesToOpen
