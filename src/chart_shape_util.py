"""The shape of a "by Document" frequency chart, chosen from the size of the data.

A grouped bar chart of D documents x V values draws D*V bars and needs a legend colour per series. On a big
corpus that is an unreadable wall (the Harry Potter corpus's 199 documents x 56 values: about 11,000 bars and
56 colours). The readability bottleneck is the number of coloured series (the legend), not the x-axis: a bar
chart handles 20-40 x categories, not that many colours. So the smaller dimension becomes the series and the
larger the x-axis; when even that is too big, the chart falls back to field totals, and the caller adds a heatmap.

Pure: it takes a pandas DataFrame and imports nothing, so it is tested with real pandas (1.6.4's "By Document"
fix had no test).
"""

import os

SERIES_MAX = 12  # max coloured series / legend entries for a legible grouped chart
X_MAX = 40  # max x-axis categories before the bars get too cramped


def document_ids(data, doc_col):
    """Document -> Document ID in reading order: the input's own IDs when it has them, else the order in which the
    documents first appear (#1281: they were numbered by how many values each had)."""
    if doc_col != "Document ID" and "Document ID" in data.columns:
        pairs = data[[doc_col, "Document ID"]].drop_duplicates(doc_col)
        return dict(zip(pairs[doc_col], pairs["Document ID"], strict=True))
    return {d: i + 1 for i, d in enumerate(data[doc_col].unique())}


def group_order(data_final, grp):
    """The groups (documents) in reading order, i.e. by Document ID, when the table has one; else None (#1281)."""
    if grp == "Document ID" or "Document ID" not in data_final.columns:
        return None
    ids = data_final[[grp, "Document ID"]].drop_duplicates(grp)
    return list(ids.sort_values("Document ID", kind="stable")[grp])


def choose_grouped_chart(data_final, grp, fld, freq_fld, *, series_max=SERIES_MAX, x_max=X_MAX):
    """The chart for a long table of (grp, fld, freq_fld) rows, e.g. (Document, NER date type, Frequency_...).

    Returns a dict:
      D, V          the number of distinct groups (documents) and field values;
      chart_data    the frame to chart: wide (one column per series) for a grouped chart, else fld + Count;
      columns_list  [[x column, series column], ...] for the chart functions;
      x_field       the x-axis column;
      grouped       True for a grouped chart;
      too_big       True when D > 1 but a grouped chart would be illegible (the caller adds a heatmap).
    """
    D = int(data_final[grp].nunique())
    V = int(data_final[fld].nunique())
    smaller, larger = min(D, V), max(D, V)
    if D > 1 and smaller <= series_max and larger <= x_max:
        if V >= D:
            x_field, series_field = fld, grp  # x = field, one coloured series per document
        else:
            x_field, series_field = grp, fld  # x = document, one coloured series per field value
        wide = data_final.pivot_table(index=x_field, columns=series_field, values=freq_fld, aggfunc="sum", fill_value=0)
        # pivot_table sorts the groups alphabetically: put the documents back in the order the corpus was read
        order = group_order(data_final, grp)
        if order is not None:
            if series_field == grp:
                wide = wide[order]
            else:
                wide = wide.reindex(order)
        wide = wide.reset_index()
        series_values = [c for c in wide.columns if c != x_field]
        # The series-column name IS the legend label. Name them cleanly (document series: basename without
        # path or extension; field-value series: the value) and without a 'Frequency' prefix, so the shared
        # data_transformation leaves them alone. De-duplicate in case two documents share a basename.
        rename = {}
        seen = {}
        for v in series_values:
            lbl = os.path.splitext(os.path.basename(str(v)))[0] if series_field == grp else str(v)
            if lbl in seen:
                seen[lbl] += 1
                lbl = lbl + " (" + str(seen[lbl]) + ")"
            else:
                seen[lbl] = 1
            rename[v] = lbl
        wide = wide.rename(columns=rename)
        labels = [rename[v] for v in series_values]
        return {
            "D": D,
            "V": V,
            "chart_data": wide,
            "columns_list": [[x_field, lbl] for lbl in labels],
            "x_field": x_field,
            "grouped": True,
            "too_big": False,
        }
    totals = data_final.groupby(fld, as_index=False)[freq_fld].sum()
    totals = totals.rename(columns={freq_fld: "Count"})  # a clean, non-'Frequency' legend label
    return {
        "D": D,
        "V": V,
        "chart_data": totals[[fld, "Count"]],
        "columns_list": [[fld, "Count"]],
        "x_field": fld,
        "grouped": False,
        "too_big": D > 1 and (smaller > series_max or larger > x_max),
    }


def sort_by_document_id(data, value_column):
    """A by-document table in reading order for the Excel chart (#1566).

    A long table (Document ID first) is sorted by Document ID, then by the charted value. A chart table whose first
    column is the document's name is already in reading order (choose_grouped_chart) and is returned unchanged:
    sorting it by name put the documents in alphabetical order."""
    if len(data.columns) == 0 or data.columns[0] != "Document ID":
        return data
    keys = ["Document ID"] + ([value_column] if value_column in data.columns and value_column != "Document ID" else [])
    return data.sort_values(keys, kind="mergesort")
