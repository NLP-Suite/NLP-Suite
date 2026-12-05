# written by Roberto Franzosi October 2019

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window,
        "Statistics_csv_util",
        ["csv", "tkinter", "os", "collections", "pandas", "numpy", "scipy", "itertools"],
    )
    == False
):
    sys.exit(0)

from collections import Counter
import csv
import math
import os
import tkinter as tk
import tkinter.messagebox as mb

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype
from scipy import stats
from scipy.stats import zscore

import charts_util
import GUI_IO_util
import IO_csv_util
import IO_files_util
import IO_user_interface_util


def get_file_size(file_path, file_size_dict):
    if file_path in file_size_dict:
        return file_size_dict[file_path]
    try:
        file_size_dict[file_path] = os.stat(file_path).st_size
    except FileNotFoundError:
        file_size_dict[file_path] = 0
    return file_size_dict[file_path]


def normalize_data(row, col, file_size):
    return row[col] / file_size if file_size > 0 else 0


def apply_transformation(column, transformation):
    if transformation == "Ln":
        return np.log(column + 1)
    elif transformation == "Log":
        return np.log10(column + 1)
    elif "Square" in transformation:
        return np.sqrt(column)
    elif transformation == "Z score":
        return zscore(column)
    elif transformation == "Min-Max":
        min_val = column.min()
        max_val = column.max()
        return (column - min_val) / (max_val - min_val)
    return column


def data_transformation(infile, arg):
    df = pd.read_csv(infile)
    # file has to be a dataframe using pandas, it is tested using pd.read_csv(some filename)
    if "Document" in df.columns:
        # print("Effective Document was detected in your dataframe's columns")
        file_size_dict = {}
        if arg != "No transformation":
            # print("Data normalized by FILESIZE ...")
            for col in df.columns:
                if "Document" not in col and is_numeric_dtype(df[col]):
                    if "Frequencies" in col or "Frequency" in col:
                        # print(col)
                        df[col] = df.apply(
                            lambda row: normalize_data(
                                row,
                                col,
                                get_file_size(
                                    row["Document"].replace('=hyperlink("', "").replace('")', "").rstrip('"'),
                                    file_size_dict,
                                ),
                            ),
                            axis=1,
                        )
                # else:
                #     print(col)
                #     print("failed...")
    for col in df.columns:
        if "Document" not in col and is_numeric_dtype(df[col]):
            if "Frequencies" in col or "Frequency" in col:
                # print(col)
                # print("Appropriate transformation on TRANSFORMATION METHOD is applied")
                df[col] = apply_transformation(df[col], arg)
                # print(file.columns.tolist())
                # print("old .........")
                df = df.rename(columns={col: col + "_" + arg})
                # print(file.columns.tolist())
                # print("new .........")
    return df


# column_to_be_counted is the column number (starting 0 in data_list for which a count is required)
# column_name is the name that will appear as the chart name
# value is the value in a column that needs to be added up; for either POSTAG (e.g., NN) or DEPREL tags, the tag value is displayed with its description to make reading easier
# most_common([n])
# Return a list of n elements and their counts.
# When n is omitted or None, most_common() returns all elements in the counter.
def compute_statistics_CoreNLP_CoNLL_tag(data_list, column_to_be_counted, column_name, CoreNLP_tag):
    import Stanford_CoreNLP_tags_util

    column_list = []
    column_stats = []
    if len(data_list) != 0:
        # get all the values in the selected column
        column_list = [i[column_to_be_counted] for i in data_list]
        column_stats = Counter(column_list)
        counts = column_stats.most_common()
        column_stats = [[column_name, "Frequencies"]]
        for value, count in counts:
            if CoreNLP_tag == "POSTAG":
                if value in Stanford_CoreNLP_tags_util.dict_POSTAG:
                    description = Stanford_CoreNLP_tags_util.dict_POSTAG[value]
                    column_stats.append([value + " - " + description, count])
            elif CoreNLP_tag == "DEPREL":
                if value in Stanford_CoreNLP_tags_util.dict_DEPREL:
                    description = Stanford_CoreNLP_tags_util.dict_DEPREL[value]
                    column_stats.append([value + " - " + description, count])
            elif CoreNLP_tag == "CLAUSALTAG":
                # print("in stats_visuals value ",value)
                if value in Stanford_CoreNLP_tags_util.dict_CLAUSALTAG:
                    description = Stanford_CoreNLP_tags_util.dict_CLAUSALTAG[value]
                    column_stats.append([value + " - " + description, count])
    # print("in compute_statistics_CoreNLP_CoNLL_tag column_stats ",column_stats)
    return column_stats


# https://datatofish.com/use-pandas-to-calculate-stats-from-an-imported-csv-file/
# https://www.shanelynn.ie/summarising-aggregation-and-grouping-data-in-python-pandas/
# PANDAS - Given a csv file as input, the function will compute basic stats on a specific column
#   Mean, Median, Mode, Total sum, Maximum, Minimum, Count, Standard deviation, Variance
# The function can also perform grouping calculations (e.g., computing the Sum of salaries, grouped by the Country column or Count of salaries, grouped by the Country column)
# https://www.geeksforgeeks.org/python-math-operations-for-data-analysis/
# inputFilename must be a csv file
# inputFilename includes the file path

# fullText.sum()                     Returns sum of all values in the series
# fullText.mean()                    Returns mean of all values in series. Equals to s.sum()/s.count()
# fullText.std()                     Returns standard deviation of all values
# fullText.min() or s.max()          Return min and max values from series
# fullText.idxmin() or s.idxmax()    ns index of min or max value in series
# fullText.median()                  Returns median of all value
# fullText.mode()                    Returns mode of the series
# fullText.value_counts()            Returns series with frequency of each value
# stats=[fullText[fieldName].describe()]
# groupByField
# You can  group by more than one variable, allowing more complex queries.
#   For instance, how many calls, sms, and data entries are in each month?
#   data.groupby(['month', 'item'])['date'].count()
# .sum(), .mean(), .mode(), .median() and other such mathematical operations
#    are not applicable on string or any other data type than numeric value.
# .sum() on a string series would give an unexpected output and return a string
#   by concatenating every string.

# Using the pandas 'describe' function returns a series
#   with information like mean, mode etc depending on
#       every NUMERIC field in the input file
#       or on a specific field passed


def _plain(value):
    """A statistic as a plain Python number, or "" when it could not be computed (NaN)."""
    if hasattr(value, "item"):  # numpy scalars: np.int64(5) -> 5
        value = value.item()
    if isinstance(value, float) and math.isnan(value):
        return ""
    return value


def ungrouped_stats_row(series, nDocs):
    """The statistics of one numeric column, in the order of the *_ungroup_stats.csv headers after "Column header":
    documents, count (the column's sum), mean, mode, median, standard deviation, minimum, maximum, skewness,
    kurtosis, 25%, 50% and 75% quantiles. Values are plain numbers; several modes share one cell ("1.5; 4.0").
    Skewness and kurtosis are empty when there are too few values (3 and 4 needed). (#1837)"""
    modes = [_plain(m) for m in series.mode()]
    mode = modes[0] if len(modes) == 1 else "; ".join(str(m) for m in modes)
    return [
        _plain(nDocs),
        _plain(series.sum()),
        _plain(series.mean()),
        mode,
        _plain(series.median()),
        _plain(series.std()),
        _plain(series.min()),
        _plain(series.max()),
        _plain(series.skew()),
        _plain(series.kurt()),
        _plain(series.quantile(0.25)),
        _plain(series.quantile(0.50)),
        _plain(series.quantile(0.75)),
    ]


def compute_csv_column_statistics_NoGroupBy(
    window, inputFilename, outputDir, openOutputFiles, chartPackage, dataTransformation, columnNumber=[]
):
    filesToOpen = []
    if inputFilename[-4:] != ".csv":
        mb.showwarning(
            title="File type error",
            message="The input file\n\n"
            + inputFilename
            + "\n\nis not a csv file. The statistical function only works with input csv files.\n\nPlease, select a csv file in input and try again!",
        )
        return None

    outputFilename = IO_files_util.generate_output_file_name(inputFilename, "", outputDir, ".csv", "", "ungroup_stats")

    stats = []
    if columnNumber != []:
        loopValue = columnNumber
    else:
        # the INPUT csv, not outputFilename: the output file has not been written yet, so its column
        # count was wrong and the loop below ran zero times, producing an empty statistics csv
        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(inputFilename)
        loopValue = range(nColumns - 1)
    # insert headers
    headers = [
        "Column header",
        "Number of documents",
        "Count",
        "Mean",
        "Mode",
        "Median",
        "Standard deviation",
        "Minimum",
        "Maximum",
        "Skewness",
        "Kurtosis",
        "25% quantile",
        "50% quantile",
        "75% quantile",
    ]
    stats.append(headers)
    for currentColumn in loopValue:
        # reading csv file
        try:
            # squeeze 1 dimensional axis objects into scalars
            # This method is most useful when you don’t know if your object is a Series or DataFrame,
            #   but you do know it has just a single column.
            #   In that case you can safely call squeeze to ensure you have a Series.
            df = pd.read_csv(inputFilename, encoding="utf-8", index_col=False, on_bad_lines="skip").squeeze("columns")
        except:
            mb.showwarning(
                title="Data encoding error",
                message="The input file\n\n"
                + inputFilename
                + "\n\nhas character encoding that breaks the code. The statistical function only works with utf-8 compliant files.\n\nPlease, check your input file encoding and try again!",
            )
            return None
        if df.iloc[:, currentColumn].dtypes != "object":  # alphabetic field; do NOT process
            currentName = df.iloc[:, currentColumn].name
            # currentStats=df.iloc[:, currentColumn].describe()
            inputFile_headers = IO_csv_util.get_csvfile_headers(inputFilename)
            # get maximum number of documents in Document ID iff there is a Document ID field
            if "Document ID" in inputFile_headers:
                docIDColumn = IO_csv_util.get_columnNumber_from_headerValue(
                    inputFile_headers, "Document ID", inputFilename
                )
                nDocs = df.iloc[:, docIDColumn].max()
            else:
                nDocs = 1
            currentLine = [currentName] + ungrouped_stats_row(df.iloc[:, currentColumn], nDocs)
            stats.append(currentLine)
        # stats.to_csv(outputFilename, encoding='utf-8')
    if len(stats) > 0:
        df = pd.DataFrame(stats)
        IO_csv_util.df_to_csv(GUI_util.window, df, outputFilename, headers=None, index=False, language_encoding="utf-8")
        filesToOpen.append(outputFilename)

    # NoGroupBy
    headers_stats = [
        "Count",
        "Mean",
        "Mode",
        "Median",
        "Standard deviation",
        "Minimum",
        "Maximum",
        "Skewness",
        "Kurtosis",
        "25% quantile",
        "50% quantile",
        "75% quantile",
    ]

    if chartPackage != "No charts":
        column_name_to_be_plotted = headers_stats[1]  # Mean
        # the mode is returned as a series; exclude for now
        # column_name_to_be_plotted=column_name_to_be_plotted + ', ' + headers_stats[2] # Mode
        column_name_to_be_plotted = column_name_to_be_plotted + ", " + headers_stats[7]  # Skewness
        column_name_to_be_plotted = column_name_to_be_plotted + ", " + headers_stats[8]  # Kurtosis
        # Plot Mean, Mode, Skewness, Kurtosis
        columns_to_be_plotted_xAxis = []
        # @@@
        # see note above about the order of items in columns_to_be_plotted list
        #   the group_cols item must always be the last item in the columns_to_be_plotted list
        headers = IO_csv_util.get_csvfile_headers(outputFilename)
        # the mode is returned as a series; exclude for now
        columns_list = [["Column header", "Mean"], ["Column header", "Skewness"], ["Column header", "Kurtosis"]]
        columns_to_be_plotted = get_columns_to_be_plotted(outputFilename, columns_list)
        columns_to_be_plotted_yAxis = get_columns_to_be_plotted(outputFilename, columns_list)
        hover_label = []
        # @@@
        outputFiles = charts_util.run_all(
            columns_to_be_plotted_yAxis,
            outputFilename,
            outputDir,
            outputFileLabel="",
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            chart_type_list=["bar"],
            chart_title=column_name_to_be_plotted + " Values\nby Document Statistic",
            column_xAxis_label_var="",  # Document
            column_yAxis_label_var=column_name_to_be_plotted,
            hover_info_column_list=hover_label,
            remove_hyperlinks=True,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    return filesToOpen


def percentile(n):
    def percentile_(x):
        return np.percentile(x, n)

    percentile_.__name__ = "percentile_%s" % n
    return percentile_


# written by Yi Wang March 2020, edited Landau/Franzosi February 2021, November 2022

# the function computes different statistics (mean, mode, skewness, kurtosis etc.) for a csv column values


# lists are the columns to be used for grouping (e.g., Document ID, Document) as ['Document ID', 'Document']
# plotField are the columns to be used for plotting (e.g., Mean, Mode)) as ['Mean', 'Mode'] or ['Mean']
#   plotField columns MUST contain NUMERIC values
# chart_title_label is used as part of the chart_title
def compute_csv_column_statistics_groupBy(
    window,
    inputFilename,
    outputDir,
    outputFileNameLabel,
    groupByField: list,
    plotField: list,
    chart_title_label,
    chartPackage,
    dataTransformation,
):
    filesToOpen = []
    # Reject non-CSV inputs FIRST and SILENTLY (no dialog, no console line). A charting step can hand this
    # function a PNG (e.g. the auto-generated heatmap) that slipped into the output-file list; reading a
    # PNG's "headers" then popped a confusing, BLOCKING "Groupby field error" dialog that froze the
    # unattended Corpus Profiler. A non-csv simply isn't groupable -- skip it and move on. (Was printing
    # 'skipping non-csv input ...' once per PNG -- pages of noise on a large corpus; the skip is expected,
    # not worth announcing.)
    if not str(inputFilename).lower().endswith(".csv"):
        return None
    outputFilename = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "", outputFileNameLabel + "_group_stats"
    )

    if not set(groupByField).issubset(set(IO_csv_util.get_csvfile_headers(inputFilename))):
        mb.showwarning(
            title="Groupby field error",
            message="The selected groupby fields ("
            + ", ".join(groupByField)
            + ") are not in the headers ("
            + ", ".join(IO_csv_util.get_csvfile_headers(inputFilename))
            + ") of the file "
            + inputFilename,
        )
    # reading csv file
    try:
        df = pd.read_csv(inputFilename, encoding="utf-8", on_bad_lines="skip").squeeze("columns")
    except:
        mb.showwarning(
            title="Data encoding error",
            message="The input file\n\n"
            + inputFilename
            + "\n\nhas character encoding that breaks the code. The statistical function only works with utf-8 compliant files.\n\nPlease, check your input file encoding and try again!",
        )
        return None

    # group the data frame by group columns
    if len(groupByField) > 0:
        try:
            # the function computes mean, mode... skewness, kurtosis, ...

            # Only NUMERIC columns can be summed/averaged etc.; a TEXT column (e.g. the N-gram text, or
            # a document label) is a GROUP/LABEL, not data. Aggregating every non-group column applied
            # np.mean & co. to the text N-gram column and crashed the Ngram chart/statistics step
            # (Evan's v1.6.9 report). Restrict the aggregation to the numeric columns; the grouping
            # field stays the label.
            _group_cols = list(groupByField) if isinstance(groupByField, (list, tuple)) else [groupByField]
            _numeric_cols = [c for c in df.select_dtypes(include=[np.number]).columns if c not in _group_cols]
            if not _numeric_cols:
                IO_user_interface_util.timed_alert(
                    GUI_util.window,
                    5000,
                    "Input file error",
                    "No numeric column to compute statistics on in\n\n"
                    + str(inputFilename)
                    + "\n\nThe statistical functions (sum, mean, median, ...) need a numeric column "
                    "(e.g. a frequency); the grouping field (e.g. the N-gram text) is used only as "
                    "the label.",
                    False,
                    "",
                    True,
                    silent=False,
                )
                return None

            # mode always returns a series and it must be processed lambda x: stats.mode(x, keepdims=False)[0]
            df_group = df.groupby(groupByField)[_numeric_cols].agg(
                [
                    np.sum,
                    np.mean,
                    lambda x: stats.mode(x, keepdims=False)[0],
                    np.median,
                    np.std,
                    np.min,
                    np.max,
                    stats.skew,
                    stats.kurtosis,
                    percentile(25),
                    percentile(50),
                    percentile(75),
                ]
            )
        except ValueError as e:
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                5000,
                "Input file error",
                "There was an error reading the input file\n\n"
                + str(inputFilename)
                + "\n\nto group by "
                + str(groupByField)
                + "\n\nERROR RAISED: "
                + str(e)
                + "\n\nPlease, check that the selected fields contain valid values. If the problem persists, report it to the NLP Suite developers.",
                False,
                "",
                True,
                silent=False,
            )
            return None
    if len(plotField) > 0:
        column_name = plotField[0]
        try:
            df_group = df_group[[column_name]]
        except:
            return None
        df_list = [pd.concat([df_group[column_name]], keys=[column_name], names=["Column header"])]
    else:
        df_list = [
            pd.concat([df_group[index]], keys=[index], names=["Column header"]) for index in df_group.columns.levels[0]
        ]
    df_group = pd.concat(df_list, axis=0)
    # putting data into the original headers
    headers_stats = [
        "Count",
        "Mean",
        "Mode",
        "Median",
        "Standard deviation",
        "Minimum",
        "Maximum",
        "Skewness",
        "Kurtosis",
        "25% quantile",
        "50% quantile",
        "75% quantile",
    ]
    df_group.columns = headers_stats
    df_group.to_csv(outputFilename, encoding="utf-8")
    filesToOpen.append(outputFilename)

    if chartPackage != "No charts":
        column_name_to_be_plotted = headers_stats[1]  # Mean
        column_name_to_be_plotted = column_name_to_be_plotted + ", " + headers_stats[2]  # Mode
        column_name_to_be_plotted = column_name_to_be_plotted + ", " + headers_stats[7]  # Skewness
        column_name_to_be_plotted = column_name_to_be_plotted + ", " + headers_stats[8]  # Kurtosis
        # Plot Mean, Mode, Skewness, Kurtosis
        # headers_stats = ['Count', 'Mean', 'Mode', 'Median', 'Standard deviation', 'Minimum', 'Maximum',
        #                  'Skewness', 'Kurtosis', '25% quantile', '50% quantile', '75% quantile']

        columns_to_be_plotted_xAxis = []
        # @@@
        # see note above about the order of items in columns_to_be_plotted list
        #   the group_cols item must always be the last item in the columns_to_be_plotted list
        headers = IO_csv_util.get_csvfile_headers(outputFilename)
        columns_list = [
            [groupByField[0], "Mean"],
            [groupByField[0], "Mode"],
            [groupByField[0], "Skewness"],
            [groupByField[0], "Kurtosis"],
        ]
        # columns_to_be_plotted_yAxis=[[2,4], [2,5], [2,10], [2,11]] # document field comes first [2
        columns_to_be_plotted = get_columns_to_be_plotted(outputFilename, columns_list)
        columns_to_be_plotted_yAxis = get_columns_to_be_plotted(outputFilename, columns_list)
        # columns_to_be_plotted_xAxis=[], columns_to_be_plotted_yAxis=['Mean', 'Mode', 'Skewness', 'Kurtosis'] # document field comes first [2
        # hover_label=['Document']
        hover_label = []
        # @@@
        # when plotting kurtosis, skweness, etc. ALWAYS use Excel bar charts
        outputFiles = charts_util.run_all(
            columns_to_be_plotted_yAxis,
            outputFilename,
            outputDir,
            outputFileLabel="",
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            chart_type_list=["bar"],
            # chart_title=column_name_to_be_plotted + '\n' + chart_title_label + ' by Document',
            chart_title=column_name_to_be_plotted + "\n" + chart_title_label + " by " + str(groupByField[0]),
            column_xAxis_label_var="",  # Document
            column_yAxis_label_var=column_name_to_be_plotted,
            hover_info_column_list=hover_label,
            remove_hyperlinks=True,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    return filesToOpen


# The function will provide several statistical measure for a csv field values: 'Count', 'Mean', 'Mode', 'Median', 'Standard deviation', 'Minimum', 'Maximum',
#   csv field values MUST be NUMERIC!
#   'Skewness', 'Kurtosis', '25% quantile', '50% quantile', '75% quantile'
#   it will provide statistics both ungrouped and grouped by Document ID
def compute_csv_column_statistics(
    window,
    inputFilename,
    outputDir,
    outputFileNameLabel,
    groupByList,
    plotList,
    chart_title_label="",
    chartPackage="Excel",
    dataTransformation="No transformation",
):
    filesToOpen = []
    if len(groupByList) == 0:
        command = tk.messagebox.askyesno(
            "Groupby fields",
            "Do you want to compute statistics grouping results by the values of one or more fields (e.g., the DocumentID of a CoNLL table)?",
        )
        if command == True:
            groupByList = GUI_IO_util.slider_widget(
                GUI_util.window, "Enter comma-separated csv headers for GroupBy option", 1, 10, ""
            )
    # TODO TONY temporarily disconnected while waiting to fix problems in the compute_csv_column_statistics_NoGroupBy function
    # temp_outputfile = compute_csv_column_statistics_NoGroupBy(window,inputFilename,outputDir,chartPackage, dataTransformation)
    # if temp_outputfile!='':
    #     filesToOpen.append(temp_outputfile)
    if len(groupByList) > 0:
        outputFiles = compute_csv_column_statistics_groupBy(
            window,
            inputFilename,
            outputDir,
            outputFileNameLabel,
            groupByList,
            plotList,
            chart_title_label,
            chartPackage,
            dataTransformation,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)
    return filesToOpen


# written by Roberto June 2022
# columns_list is a double list [[]]
def get_columns_to_be_plotted(inputFilename, columns_list):
    # the group_cols are plotted on the x axis as columns for aggregating variables (e.g., lemma values by NER tags, POS tags by Document)
    columns_to_be_plotted = []
    headers = IO_csv_util.get_csvfile_headers(inputFilename)
    for i in range(0, len(columns_list)):
        temp_columns_to_be_plotted = []
        col_num = IO_csv_util.get_columnNumber_from_headerValue(headers, columns_list[i][0], inputFilename)
        temp_columns_to_be_plotted.append(col_num)
        col_num = IO_csv_util.get_columnNumber_from_headerValue(headers, columns_list[i][1], inputFilename)
        temp_columns_to_be_plotted.append(col_num)
        columns_to_be_plotted.append(temp_columns_to_be_plotted)
    return columns_to_be_plotted


# TODO Tony, can you pass more than one value? Yngve and Frazier
# index is the string value for the column, e.g., 'Sentence ID'
def csv_data_pivot(inputFilename, index, values, no_hyperlinks=True):
    if no_hyperlinks:
        temp, no_hyperlinks_filename = IO_csv_util.remove_hyperlinks(inputFilename)
    else:
        no_hyperlinks_filename = inputFilename
    data = pd.read_csv(no_hyperlinks_filename, encoding="utf-8", on_bad_lines="skip")
    # data = data.pivot(index = 'Sentence ID', columns = 'Document', values = "Yngve score")
    data = data.pivot(index=index, columns="Document", values=values)
    data.to_csv(no_hyperlinks_filename, encoding="utf-8")
    # end of function and pass the document forward
    return no_hyperlinks_filename


# written by Yi Wang
# edited by Roberto June 2022

# compute frequencies of a field for a specific field value and with hover-over effects (e.g., NER field, value Location)
# the function also aggregates the values by another field (e.g., NER field by Document ID)
# in INPUT the function can use either a csv file or a data frame
# in OUTPUT the function returns a csv file with frequencies for the selected field

# Charts auto-switched from a grouped bar chart to a heatmap this run (keyed by output file, so a
# field charted more than once counts once). Instead of a console line per chart -- SVO charts many
# fields and used to spew the same notice over and over -- the caller prints ONE summary at the end
# via report_chart_shape_switches().
_chart_shape_switches = set()


def report_chart_shape_switches(reset_only=False):
    """Summarize (once) the charts auto-switched to heatmaps, then reset the tally. Call reset_only=True
    at the start of a run to clear any leftovers, and again (default) at the end to print the summary."""
    if not reset_only and _chart_shape_switches:
        n = len(_chart_shape_switches)
        print(
            "Charts: %d field%s had too many documents/values for a legible grouped bar chart and %s "
            "switched to heatmaps (the full per-document breakdown is in the data sheets)."
            % (n, "" if n == 1 else "s", "was" if n == 1 else "were")
        )
    _chart_shape_switches.clear()


# plot_cols, hover_col, group_cols are single lists with the column headers (alphabetic, rather than column number)
#   plot_cols=['POS'], hover_col=[], group_cols=[Sentence ID', 'Sentence', 'Document ID', 'Document']
def compute_csv_column_frequencies(
    window,
    inputFilename,
    inputDataFrame,
    outputDir,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    plot_cols,
    hover_col,
    group_cols,
    complete_sid,
    chart_title,
    fileNameType="CSV",
    chartType="line",
    pivot=True,
):
    name = outputDir + os.sep + os.path.splitext(os.path.basename(inputFilename))[0] + "_frequencies.csv"

    filesToOpen = []
    container = []
    hover_over_header = []
    removed_hyperlinks = False
    # set by the by-group branch when it auto-selects the chart shape (grouped vs single-series totals);
    # overrides the x-axis field for the run_all call further below
    auto_column_xAxis = None

    if inputDataFrame is not None:
        if len(inputDataFrame) != 0:
            data = inputDataFrame
        headers = list(inputDataFrame.columns)  # else 'headers' is undefined when a DataFrame is passed
    else:
        with open(inputFilename, encoding="utf-8", errors="ignore") as infile:
            reader = csv.reader(x.replace("\0", "") for x in infile)
            headers = next(reader)
        header_indices = [i for i, item in enumerate(headers) if item]
        data = pd.read_csv(inputFilename, usecols=header_indices, encoding="utf-8", on_bad_lines="skip")

    # remove hyperlink before processing
    data.to_csv(inputFilename, encoding="utf-8", index=False)

    if "Document" in headers:
        try:
            removed_hyperlinks, inputFilename = IO_csv_util.remove_hyperlinks(inputFilename)
        except:
            pass
    data = pd.read_csv(inputFilename, encoding="utf-8", on_bad_lines="skip")
    if data.empty:
        print("empty df")
    # TODO check if data is empty exit
    # fileNameType=fileNameType.replace('/','-')
    # outputFilename = IO_files_util.generate_output_file_name(inputFilename, '', outputDir,
    #                 '.csv', 'col-freq_'+fileNameType)
    file_label = ""
    for col in plot_cols:
        file_label = file_label + col + "_"
    tracked = True
    if len(group_cols) > 0:
        if "Document" in group_cols:
            # file_label = file_label + 'byDoc'
            file_label = "byDoc"
            try:
                if data["Document"].nunique() <= 1:
                    tracked = False  # if we find a non byDoc , exit immediately
            except:
                pass
        else:
            # file_label = file_label + 'by'+group_cols[0] # add only the first element
            file_label = "by" + group_cols[0]  # add only the first element

    outputFilename = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", file_label + "_freq"
    )  # + '_col-freq'
    # the outputFilename may get too long and lead to code breakdown when saving the file
    # Bound BEFORE the branch chain. It used to be initialised only inside the grouped branch, so an
    # UNGROUPED run never defined it and the read further down raised UnboundLocalError. Reported by
    # Evan on both Mac and Windows: grouped frequencies worked, ungrouped field frequencies did not.
    chart_data = None
    if len(plot_cols) == 0:
        mb.showwarning(
            "Missing field",
            "You have not selected the csv field for which to compute frequencies.\n\nPlease, select the field and try again.",
        )
        return filesToOpen

    # no aggregation by group_cols --------------------------------------------------------

    elif len(plot_cols) != 0 and len(group_cols) == 0:
        # plot_cols=['Victim Race','Victim Gender']
        for col in plot_cols:
            data = data[col].value_counts().to_frame().reset_index()
            hdr = [col, col + " Frequency"]
            hover_over_header = []
            if len(hover_col) != 0:
                hover_header = ", ".join(hover_col)
                hover_over_header = ["Hover_over: " + hover_header]
                hdr.append(hover_over_header)
                data.columns = hdr
                temp_str = "%s" + "\n%s" * (len(hover_col) - 1)
                data["Hover_over: " + hover_header] = data.apply(
                    lambda x: temp_str % tuple(x[h] for h in hover_col), axis=1
                )
                data.drop(hover_col, axis=1, inplace=True)
            else:
                data.columns = hdr
            if complete_sid:
                # TODO Samir
                print("Completing sentence index...")
                charts_util.add_missing_IDs(outputFilename, outputFilename)
        data.to_csv(outputFilename, encoding="utf-8", index=False)
        filesToOpen.append(outputFilename)
        columns_list = [[plot_cols[0], plot_cols[0] + " Frequency"]]
        header = "Frequency"
        chart_title = "Frequency Distribution of " + str(plot_cols[0])

    # aggregation by group_cols NO hover over ----------------------------------------

    elif len(plot_cols) != 0 and len(group_cols) != 0 and len(hover_col) == 0:
        # for col in plot_cols:
        #     # plot_cols, hover_col, group_cols are single lists with the column headers
        #     #   plot_cols=['POStag'], hover_col=[], group_cols=[Sentence ID', 'Sentence', 'Document ID', 'Document']
        #     # the aggregation can deal with column items passed as integer (from visualization_chart) or
        #     #   alphabetic values (from statistics_NLP_main)
        group_cols_SV = group_cols.copy()
        group_colsumn_names = []
        # create a single list
        temp_group_colsumn_names = group_cols + plot_cols
        # test for list of lists [[],[]]
        if any(isinstance(el, list) for el in temp_group_colsumn_names):
            # flatten the list of lists to a single list
            temp_group_colsumn_names = [x for xs in temp_group_colsumn_names for x in xs]
        i = 0
        while i < len(temp_group_colsumn_names):
            t = temp_group_colsumn_names[i]
            header = t
            # check that t is not already in the list group_colsumn_names
            if isinstance(t, (int, float)):
                header = IO_csv_util.get_headerValue_from_columnNumber(headers, t)
                if group_colsumn_names.count(header) == 0:
                    group_colsumn_names.append(header)
            elif group_colsumn_names.count(header) == 0:
                group_colsumn_names.append(header)
            i = i + 1
        if len(group_colsumn_names) == 0:
            group_colsumn_names = temp_group_colsumn_names
        # #     data = data.groupby(group_colsumn_names).size().reset_index(name='Frequency')

        group_colsumn_names_SV = group_colsumn_names.copy()
        group_cols_SV = group_cols.copy()

        # initialize dataframe
        group_list = group_cols.copy()
        data_final = pd.DataFrame()

        # you can pass Document ID and Document (e.g., in NLTK unusual words), Document (e.g., annotator POS)
        # aggregating by document
        if group_cols[0] == "Document ID" or group_cols[0] == "Document":
            if "by Document" not in chart_title:
                chart_title = chart_title + " by Document"
            # the data_final ALWAYS has the following column layout:
            #   Document ID, Document, Frequency Document ID,
            #   then all other fields each with its respective frequency
            # [0, 2] will display the document ID in the Data sheet of the xlsx file;
            #   but then the user will not know which document the ID refers to
            # [1, 2] will display the document name in the Data sheet of the xlsx file

            # 0 is the Document ID
            # 1 is the Document
            # 2 is Frequency of Document
            # 3 is the column plotted (e.g., Form, NER)
            # 4 is the frequency of the column plotted (e.g., Form, NER)
            # order of items in the list matters
            # For example, [[3, 4], [1, 2]], for NER, will plot the document and the NER frequency, with document on X axis
            # For example, [[1, 2], [3, 4]], for NER, will plot the document and the NER frequency, with NER on X axis
            # 0 is the groupBy field with no-hyperlinks (e.g., NER)
            # sel_column_name = IO_csv_util. = IO_csv_util.get_columnNumber_from_headerValue(headers, 'Document', inputFilename)(headers, 1)
            columns_list = [[plot_cols[0], "Frequency_" + plot_cols[0]], [group_cols[0], "Frequency_" + group_cols[0]]]
        else:  # NO document, but another aggregate, e.g., by POS and form
            if group_cols[0] != "":
                chart_title = chart_title + " by " + str(group_cols[0])
            # if there is no document ID and/or document 0 refers to the field name to be plotted and 1 to its frequency
            # see note above about the order of items in columns_to_be_plotted list
            #   the group_cols item must always be the last item in the columns_to_be_plotted list
            columns_list = [[plot_cols[0], "Frequency_" + plot_cols[0]], [group_cols[0], "Frequency_" + group_cols[0]]]

        def multi_level_grouping_and_frequency(data, plot_colss, group_cols):
            # Calculate the first selected column (Lemma) frequency within each group
            grouped = data.groupby(group_cols + plot_colss).size().reset_index(name="Frequency_Document ID")

            if "Document" == group_cols[0]:
                # Create a dictionary to map each document to its index
                document_id_map = {document: i + 1 for i, document in enumerate(grouped["Document"].unique())}

                # Add the 'Document ID' column to the dataframe
                grouped["Document ID"] = grouped["Document"].map(document_id_map)

            # Step 2: Separate into two dataframes for frequencies.
            freq_0 = (
                grouped.groupby(group_cols + [plot_colss[0]])["Frequency_Document ID"]
                .sum()
                .reset_index(name=f"Frequency_{plot_colss[0]}")
            )
            freq_1 = (
                grouped.groupby(group_cols + [plot_colss[1]])["Frequency_Document ID"]
                .sum()
                .reset_index(name=f"Frequency_{plot_colss[1]}")
            )

            # Step 3: Merge these dataframes back together.
            data_final = pd.merge(grouped, freq_0, on=group_cols + [plot_colss[0]], how="left")
            data_final = pd.merge(data_final, freq_1, on=group_cols + [plot_colss[1]], how="left")

            # Rearrange columns to desired order
            if "Document" in group_cols:
                data_final = data_final[
                    group_cols
                    + [
                        "Frequency_Document ID",
                        plot_colss[0],
                        f"Frequency_{plot_colss[0]}",
                        plot_colss[1],
                        f"Frequency_{plot_colss[1]}",
                    ]
                ]
            else:
                data_final = data_final[
                    group_cols
                    + [plot_colss[0], f"Frequency_{plot_colss[0]}", plot_colss[1], f"Frequency_{plot_colss[1]}"]
                ]
            counts = data_final.groupby(group_cols[0]).size()
            # Map the counts back to the original dataframe
            data_final["Frequency_" + str(group_cols[0])] = data_final[group_cols[0]].map(counts)

            # The Frequency_'+group_cols[0] is set to 0 as a way to display the document/group label on the X axis
            #   but... you do not want to display the frequency of document/group computed above otherwise you get charts with the same meaningless bar
            data_final["Frequency_" + group_cols[0]] = 0
            # this creates a duplicate header
            # data_final.rename(columns={'Frequency_'+group_cols[0]:group_cols[0]})

            return data_final

        def double_level_grouping_and_frequency(data, plot_cols, group_cols):
            # Calculate the counts for each column
            group_cols_count = data[group_cols[0]].value_counts().reset_index()
            group_cols_count.columns = [group_cols[0], f"Frequency_{group_cols[0]}"]

            plot_cols_count = (
                data.groupby(group_cols)[plot_cols[0]].value_counts().reset_index(name=f"Frequency_{plot_cols[0]}")
            )

            # you can pass Document ID and Document (e.g., in NLTK unusual words), Document (e.g., annotator POS)
            if "Document" in group_cols[0]:
                # Create a dictionary to map each document to its index starting from 1
                document_id_map = {
                    document: i + 1 for i, document in enumerate(group_cols_count[group_cols[0]].unique())
                }

                # Add the 'Document ID' column to the dataframe
                # Document ID should always be the first item, before Document
                group_cols_count["Document ID"] = group_cols_count[group_cols[0]].map(document_id_map)

            # Merge the counts back into the original dataframe
            data_final = pd.merge(group_cols_count, plot_cols_count, how="inner", on=group_cols[0])
            # Remove potential duplicate rows
            data_final = data_final.drop_duplicates()

            # Rearrange columns to desired order
            if group_cols[0] == "Document ID" and group_cols[1] == "Document":
                data_final = data_final[
                    [
                        group_cols[0],
                        group_cols[1],
                        f"Frequency_{group_cols[0]}",
                        plot_cols[0],
                        f"Frequency_{plot_cols[0]}",
                    ]
                ]
                # the data_final has the column layout: Document ID, Document, Frequency Document ID, then all other fields each with its respective frequency
                # [0, 2] will display the document ID in the Data sheet of the xlsx file; but then the user will not know which document the ID refers to
                # [1, 2] will display the document name in the Data sheet of the xlsx file
                # see note above about the order of items in columns_to_be_plotted list
                #   the group_cols item must always be the last item in the columns_to_be_plotted list
            # The Frequency_'+group_cols[0] is set to 0 as a way to display the document/group label on the X axis
            #   but... you do not want to display the frequency of document/group computed above otherwise you get charts with the same meaningless bar
            data_final["Frequency_" + group_cols[0]] = 0
            # this creates a duplicate header
            # data_final.rename(columns={'Frequency_'+group_cols[0]:group_cols[0]})
            return data_final

        # print(plot_cols,group_cols)
        if len(plot_cols) >= 2:
            data_final = multi_level_grouping_and_frequency(data, plot_cols, group_cols)
        else:
            data_final = double_level_grouping_and_frequency(data, plot_cols, group_cols)
            # Calculate the counts for each column

        if "Document ID" in data_final.columns and "Document" in data_final.columns:
            # Create a list of all other columns except 'Document ID' and 'Document'
            other_cols = [col for col in data_final.columns if col not in ["Document ID", "Document"]]

            # Reorder the dataframe
            data_final = data_final[["Document ID", "Document"] + other_cols]
        # This ensures you have enforced the order. Easily you can generalize it to enforce the order of other columns simply by tweaking the

        # print(inputFilename,columns_to_be_plotted)
        # Pivot the dataframe if you want to change the layout
        # If you want to keep it as it is, you can comment these lines out.
        # data_final = data_final.pivot(index=group_cols, columns=plot_cols, values="Frequency")
        data_final.fillna(0, inplace=True)
        data = data_final

        # ---- Auto-select the chart shape from the data's dimensions (single plotted field only) --------
        # The old code ALWAYS emitted two series: the real one plus a zeroed 'Frequency_<group>' series
        # (an openpyxl grouped-x-axis trick that never worked; it showed as an empty legend entry, and the
        # per-group values were only visible in the data sheet). Instead, measure D = distinct groups
        # (documents) and V = distinct field values, then choose automatically:
        #   * D == 1, or too many categories to chart legibly -> single-series totals (no empty series);
        #   * otherwise -> a genuine GROUPED chart (wide pivot): smaller dimension = colored series,
        #     larger dimension = x-axis (tie -> x = field, series = document).
        # IMPORTANT: outputFilename (the byDoc frequency FILE) is written from data_final AND read again
        # downstream (visualize_chart -> compute_csv_column_statistics groups it by Document), so it MUST
        # keep its original long layout. We therefore leave `data`/outputFilename untouched and build the
        # auto-selected chart from a SEPARATE frame (chart_data) charted from its own file (see below).
        # Each series column is named 'Frequency_<value>' so the shared data_transformation / column-lookup
        # machinery handles it exactly as it does the single-series case.
        chart_data = None
        _columns_list_orig = [list(p) for p in columns_list]  # restore point if auto-selection fails
        if len(plot_cols) == 1:
            try:
                _grp = group_cols[0]
                _fld = plot_cols[0]
                _freq_fld = "Frequency_" + _fld
                if _grp in data_final.columns and _fld in data_final.columns and _freq_fld in data_final.columns:
                    _D = int(data_final[_grp].nunique())
                    _V = int(data_final[_fld].nunique())
                    # WHY this block exists: a grouped bar chart of D documents x V values draws D*V bars
                    # and needs V distinct legend colors. On a big corpus that is an unreadable wall --
                    # e.g. the Harry Potter corpus's 199 documents x 56 values = ~11,000 bars needing 56
                    # colors. So below we either pick a legible orientation (small dimension = series,
                    # large = x-axis) or, when even that is too big, switch to a heatmap.
                    # The readability bottleneck is the number of COLORED SERIES (the legend), not the
                    # x-axis: a bar chart handles ~20-40 x categories fine, but not that many colors. So we
                    # make the SMALLER dimension the series (its size must be small) and the LARGER the
                    # x-axis (allowed to be bigger).
                    _SERIES_MAX = 12  # max colored series / legend entries for a legible grouped chart
                    _X_MAX = 40  # max x-axis categories before the bars get too cramped
                    _smaller = min(_D, _V)
                    _larger = max(_D, _V)
                    if _D > 1 and _smaller <= _SERIES_MAX and _larger <= _X_MAX:
                        if _V >= _D:
                            _x_field, _series_field = _fld, _grp  # x = field, one colored series per document
                        else:
                            _x_field, _series_field = _grp, _fld  # x = document, one colored series per field value
                        _wide = data_final.pivot_table(
                            index=_x_field, columns=_series_field, values=_freq_fld, aggfunc="sum", fill_value=0
                        ).reset_index()
                        _series_values = [c for c in _wide.columns if c != _x_field]
                        # The series-column name IS the legend label. Name them CLEANLY (document series ->
                        # basename without path/extension; field-value series -> the value) and DO NOT use a
                        # 'Frequency' prefix, so the shared data_transformation leaves them untouched (no
                        # 'Frequency_<full path>_No transformation' clutter reaches the legend). De-duplicate
                        # in case two documents share a basename.
                        _rename = {}
                        _seen = {}
                        for v in _series_values:
                            lbl = os.path.splitext(os.path.basename(str(v)))[0] if _series_field == _grp else str(v)
                            if lbl in _seen:
                                _seen[lbl] += 1
                                lbl = lbl + " (" + str(_seen[lbl]) + ")"
                            else:
                                _seen[lbl] = 1
                            _rename[v] = lbl
                        _wide = _wide.rename(columns=_rename)
                        _clean_labels = [_rename[v] for v in _series_values]
                        chart_data = _wide
                        columns_list = [[_x_field, lbl] for lbl in _clean_labels]
                        auto_column_xAxis = _x_field
                    else:
                        _totals = data_final.groupby(_fld, as_index=False)[_freq_fld].sum()
                        # rename the count column to a clean, non-'Frequency' legend label
                        _totals = _totals.rename(columns={_freq_fld: "Count"})
                        chart_data = _totals[[_fld, "Count"]]
                        columns_list = [[_fld, "Count"]]
                        auto_column_xAxis = _fld
                        if _D > 1 and (_smaller > _SERIES_MAX or _larger > _X_MAX):
                            # A grouped BAR chart of D x V would be an unreadable wall of bars, so switch to
                            # the visualization built for a big matrix: a HEATMAP (documents on x, field
                            # values on y, colour = frequency). The legible field-totals bar is kept too,
                            # and every number stays in the data sheet. _switched is only set (and only then
                            # claimed in the message) if the heatmap actually rendered -- no false promises.
                            _switched = ""
                            try:
                                import matplotlib

                                matplotlib.use("Agg")
                                import matplotlib.pyplot as _plt
                                import seaborn as _sns

                                _piv = data_final.pivot_table(
                                    index=_fld, columns=_grp, values=_freq_fld, aggfunc="sum", fill_value=0
                                )
                                _piv.columns = [os.path.splitext(os.path.basename(str(c)))[0] for c in _piv.columns]
                                _plt.figure(figsize=(min(6 + 0.18 * _D, 40), min(4 + 0.28 * _V, 30)))
                                # labels only when few enough to read; otherwise the colour field tells the story
                                _sns.heatmap(
                                    _piv,
                                    cmap="YlOrBr",
                                    cbar_kws={"label": "Frequency"},
                                    xticklabels=(_D <= 40),
                                    yticklabels=(_V <= 60),
                                )
                                _plt.xlabel("Document")
                                _plt.ylabel(str(_fld))
                                _plt.title(
                                    "Heatmap: "
                                    + str(_fld)
                                    + " frequency by document ("
                                    + str(_V)
                                    + " × "
                                    + str(_D)
                                    + ")"
                                )
                                _plt.tight_layout()
                                _hm = os.path.splitext(outputFilename)[0] + "_heatmap.png"
                                _plt.savefig(_hm, dpi=150, bbox_inches="tight")
                                _plt.close()
                                filesToOpen.append(_hm)
                                _switched = " Switched automatically to a heatmap (the full per-document matrix)."
                            except Exception as _hm_e:
                                print("Chart: heatmap fallback failed, charting field totals only:", str(_hm_e))
                            # Popup suppressed (fired often and wasn't informative): log to console instead.
                            # IO_user_interface_util.timed_alert(window, 4000, 'Chart',
                            #     'Too many documents/values (' + str(_D) + ' x ' + str(_V) + ') for a legible '
                            #     'grouped bar chart.' + _switched + '\n\nField totals are also charted; the full '
                            #     'per-document breakdown is in the data sheet.')
                            # Record the switch (no per-chart print); the caller prints one summary at
                            # the end of the run via report_chart_shape_switches(). Count only charts
                            # whose heatmap actually rendered (_switched); a failed fallback already
                            # logged its own error above.
                            if _switched:
                                _chart_shape_switches.add(os.path.splitext(os.path.basename(outputFilename))[0])
            except Exception as _auto_e:
                print("Auto chart-shape selection failed; keeping default layout:", str(_auto_e))
                chart_data = None
                columns_list = _columns_list_orig  # revert any partial reassignment
        # ---------------------------------------------------------------------------------------------
        if complete_sid:
            # TODO Samir
            print("Completing sentence index...")
            charts_util.add_missing_IDs(outputFilename, outputFilename)
        if tracked:
            data.to_csv(outputFilename, encoding="utf-8", index=False)
            filesToOpen.append(outputFilename)
        hover_over_header = []
        chartType = "bar"

    # aggregation by group_cols & hover over -----------------------------------------------

    else:
        for col_hover in hover_col:
            col = str(plot_cols[0])
            temp = group_cols.copy()
            temp.append(col_hover)
            c = data.groupby(group_cols)[col_hover].apply(list).to_dict()

            container.append(c)

        temp = group_cols.copy()
        temp.extend(plot_cols)  # plotting variable
        data = data.groupby(temp).size().reset_index(name="Frequency")
        for index, row in data.iterrows():
            if row[plot_cols[0]] == "":
                data.at[index, "Frequency"] = 0

        hover_header = ", ".join(hover_col)
        hover_over_header = ["Hover_over: " + hover_header]
        for index, hover in enumerate(hover_col):
            df = pd.Series(container[index]).reset_index()
            temp = group_cols.copy()
            temp.append(hover)
            df.columns = temp
            data = data.merge(df, how="left", left_on=group_cols, right_on=group_cols)
        temp_str = "%s" + "\n%s" * (len(hover_col) - 1)
        data["Hover_over: " + hover_header + "_y"] = data.apply(
            lambda x: temp_str % tuple(x[h] for h in hover_col), axis=1
        )
        data.drop(hover_col, axis=1, inplace=True)
        data.to_csv(outputFilename, encoding="utf-8", index=False)
        filesToOpen.extend(outputFilename)
        # @@@
        columns_to_be_plotted = [[1, 2]]
        hover_over_header = [hover_over_header + "_y"]

    # plot the data from compute_csv_column_frequencies
    def do_special_lemma_form_by_Doc(data, outputDir):
        return

    df = data
    import statistics_csv_util

    if tracked:  # if the byDoc holds, we proceed, otherwise we skip by using this bool
        statistics_csv_util.data_transformation(outputFilename, dataTransformation).to_csv(
            outputFilename, encoding="utf-8", index=False
        )

        # print("OK DONE TRANSFORMATION")
        # print('===-=====-====')

    # By default the chart is drawn from the (long) frequency file. When the by-group auto-selection
    # produced a reshaped chart frame (grouped wide pivot or single-series totals), draw the chart from a
    # SEPARATE file so the long frequency file -- read again downstream by compute_csv_column_statistics
    # (groupby Document) -- is left completely untouched.
    chart_source_file = outputFilename
    if chart_data is not None and tracked:
        chart_source_file = (
            (outputFilename[:-4] + "_chart.csv")
            if outputFilename.lower().endswith(".csv")
            else (outputFilename + "_chart.csv")
        )
        chart_data.to_csv(chart_source_file, encoding="utf-8", index=False)
        if chartPackage != "No charts":
            statistics_csv_util.data_transformation(chart_source_file, dataTransformation).to_csv(
                chart_source_file, encoding="utf-8", index=False
            )

    if chartPackage != "No charts" and tracked:

        def add_suffix_to_selected_elements(list_of_lists, suffix, keyword, curse):
            return [
                [
                    element + "_" + suffix if keyword in element and curse not in element else element
                    for element in sublist
                ]
                for sublist in list_of_lists
            ]

        columns_list_copy = columns_list.copy()

        columns_list = add_suffix_to_selected_elements(columns_list, dataTransformation, "Frequency", "Document")
        columns_to_be_plotted = get_columns_to_be_plotted(chart_source_file, columns_list)
        bool = False
        for ele in columns_to_be_plotted:
            if None in ele:
                bool = True
        if bool:
            columns_list = columns_list_copy
            columns_to_be_plotted = get_columns_to_be_plotted(chart_source_file, columns_list_copy)
        # The form/lemma + doc have a special treatment
        if plot_cols == ["Form", "Lemma"] and "Document" in group_cols:
            # @@@
            # the headers layout of the outputFilename is the following:
            #   Document, Frequency_Document ID, Form, Frequency_Form, Lemma, Frequency_Lemma, Frequency_Document
            # columns_to_be_plotted = get_columns_to_be_plotted(outputFilename, group_cols[0], plot_cols[0])
            # [1, 2] frequency of docs, then form and lemma,
            #   where 1, 3, and 5 are the document name, the form values, and the lemma values
            #   and 2, 4, 6 are their respective frequencies
            # columns_to_be_plotted = [[1, 2], [3, 4], [5, 6]]
            #   will display form and lemma in the X axes (in which case column_xAxis_label_var must be changed)
            # columns_to_be_plotted = [[2, 3], [4, 5], [0, 1]]
            #   will display document in the X axes
            column_xAxis_label_var = group_cols[0]
            outputFiles = charts_util.run_all(
                columns_to_be_plotted,
                outputFilename,
                outputDir,
                outputFileLabel=fileNameType,
                chartPackage=chartPackage,
                dataTransformation=dataTransformation,
                chart_type_list=[chartType],
                chart_title=chart_title,
                column_xAxis_label_var=column_xAxis_label_var,
                hover_info_column_list=hover_over_header,
            )
        else:
            if auto_column_xAxis is not None:
                # the by-group auto-selection above chose the x-axis field (grouped: larger dimension;
                # single-series totals: the field) and rebuilt columns_list to match
                column_xAxis_label_var = auto_column_xAxis
            elif len(group_cols) > 0:
                column_xAxis_label_var = group_cols[0]
            else:
                column_xAxis_label_var = plot_cols[0]
            # see note above about the order of items in columns_to_be_plotted list
            #   the group_cols item must always be the last item in the columns_to_be_plotted list
            headers = IO_csv_util.get_csvfile_headers(chart_source_file)

            # the y-axis of a frequency chart is a count, not the field name; label it 'Frequencies'
            # for the auto-selected by-group charts (grouped and totals alike)
            _yAxis_label = "Frequencies" if auto_column_xAxis is not None else header
            outputFiles = charts_util.run_all(
                columns_to_be_plotted,
                chart_source_file,
                outputDir,
                outputFileLabel=fileNameType,
                chartPackage=chartPackage,
                dataTransformation=dataTransformation,
                chart_type_list=[chartType],
                chart_title=chart_title,
                column_xAxis_label_var=column_xAxis_label_var,
                column_yAxis_label_var=_yAxis_label,
                hover_info_column_list=hover_over_header,
            )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)
    # we can now remove the no_hyperlinks file (i.e., inputFilename), since the frequency file has been computed
    if removed_hyperlinks:
        os.remove(inputFilename)

    return filesToOpen  # several files with the charts
