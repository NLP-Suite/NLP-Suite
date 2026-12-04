# Tony Mar 24 2022
# edited Roberto April 2022

import os
import re
import shutil
import tkinter.messagebox as mb

# sample the corpus by document ID, should have a csv file output already, containing a column called 'Document ID'
# table: path to the NLP Suite output csv file
# corpus_location: the location of the corpus
# folder_name: the name of the folder to save the sub corpus
import csv_words_util
import IO_files_util


# Samir Kaddoura, 2/3/2023
def sample_corpus_by_search_words_inFileName(window, inputDir, configFileName, keywords_inFilename):
    # keywords_inFilename_list = [word.lstrip().rstrip() for word in keywords_inFilename.split(",")]
    for i in range(0, len(keywords_inFilename)):
        keywords_inFilename[i] = re.sub(r"\s*", "", keywords_inFilename[i])
    keywords_inFilename_list = keywords_inFilename.split(",")
    SubSampleDir = IO_files_util.make_directory(inputDir + os.sep + "subcorpus_sample")
    inputDocs = IO_files_util.getFileList("", inputDir, fileType=".txt", silent=False, configFileName=configFileName)
    Ndocs = len(inputDocs)
    if Ndocs == 0:
        mb.showwarning(
            title="Warning",
            message="The selected input directory\n" + inputDir + "\ncontains no file of txt type. Routine aborted.",
        )
        return
    else:
        docID = 0
        Ncopies = 0
        for docName in inputDocs:
            docID = docID + 1
            head, tail = os.path.split(docName)
            print("Processing file " + str(docID) + "/" + str(Ndocs) + " " + tail)
            if any(substring in docName for substring in keywords_inFilename_list):
                Ncopies = Ncopies + 1
                shutil.copy(docName, SubSampleDir)
        mb.showwarning(
            title="Warning",
            message=str(Ncopies)
            + " files out of "
            + str(Ndocs)
            + ' containing any of the keywords "'
            + keywords_inFilename
            + '" in the filename were copied from the input directory\n\n'
            + inputDir
            + " \n\nto a subdirectory of the same directory labeled corpus_subsample.",
        )
        # always open outputDir
        IO_files_util.openExplorer(window, inputDir)


_COMPARE = {
    "=": lambda a, b: a == b,
    "<>": lambda a, b: a != b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
}
_DAYS = {"day": 1, "month": 30, "year": 365}  # as file_classifier_date_util.create_timedelta


def date_matches(file_date, part, comparator, value, *, distance=None, distance_type="day"):
    """Whether a filename's date passes the WHERE clause (#1175): its year, month, day (value an int) or entire date
    (value a date) compared with the comparator. With a distance and "=" or "<>", an entire date matches when it is
    within (or, for "<>", outside) that many days, months (30 days) or years (365 days) of the value."""
    if part in ("year", "month", "day"):
        return _COMPARE[comparator](getattr(file_date, part), int(value))
    if distance and comparator in ("=", "<>"):
        within = abs((file_date - value).days) <= int(distance) * _DAYS[distance_type]
        return within if comparator == "=" else not within
    return _COMPARE[comparator](file_date, value)


def document_paths(documents, inputDir):
    """The input files named in a csv's Document field (plain names, paths or =hyperlink("...") paths), each once,
    in order, looked up by file name in inputDir; and the names not found there."""
    found, not_found = [], []
    for doc in dict.fromkeys(documents):
        name = os.path.basename(str(doc).replace('=hyperlink("', "").replace('")', "").strip())
        path = os.path.join(inputDir, name)
        if os.path.isfile(path):
            found.append(path)
        else:
            not_found.append(name)
    return found, not_found


def _copy_to_subcorpus(window, inputDir, paths, folder, what):
    target_dir = IO_files_util.make_directory(os.path.join(inputDir, folder))
    for path in paths:
        shutil.copy2(path, target_dir)
    mb.showinfo(title="Subcorpus", message=str(len(paths)) + " files " + what + " were copied to\n\n" + target_dir)
    IO_files_util.openExplorer(window, target_dir)
    return target_dir


def sample_corpus_by_document_id(window, table, inputDir):
    """Copy the input files listed in the Document field of an NLP Suite csv file to inputDir/subcorpus_documents."""
    data = csv_words_util.read_csv(table, encoding="utf-8", on_bad_lines="skip")
    if "Document" not in data.columns:
        mb.showwarning(
            title="Warning",
            message="The selected csv INPUT file\n\n"
            + table
            + "\n\ndoes not contain the expected field header 'Document.'\n\nPlease, select the appropriate csv file and try again.",
        )
        return None
    found, not_found = document_paths(data["Document"].dropna().tolist(), inputDir)
    if not_found:
        mb.showwarning(
            title="Files not found",
            message=str(len(not_found))
            + " document(s) of the csv file are not in the input directory and were not copied, e.g.\n\n"
            + "\n".join(not_found[:5]),
        )
    if not found:
        return None
    return _copy_to_subcorpus(window, inputDir, found, "subcorpus_documents", "listed in the csv file")


def sample_corpus_by_date(  # noqa: PLR0917 (the GUI's widgets)
    window, inputDir, configFileName, config_numeric_options, part, comparator, value, distance="", distance_type="day"
):
    """Copy the txt files whose filename date passes the WHERE clause to inputDir/subcorpus_dates (#1175, #987).
    The date format, separator and position are the I/O configuration's."""
    from datetime import datetime

    import config_util

    has_dates, date_format, separator, position, _ = config_util.get_date_options(
        configFileName, config_numeric_options
    )
    if not has_dates:
        mb.showwarning(
            title="No date options",
            message="Sampling by date reads the date embedded in the filenames. Set the date format, separator and "
            "position in Setup INPUT/OUTPUT configuration and try again.",
        )
        return None
    try:
        if part == "Entire date":
            fmt = date_format.replace("/", "-").replace("yyyy", "%Y").replace("mm", "%m").replace("dd", "%d")
            value = datetime.strptime(str(value).replace("/", "-").strip(), fmt).date()
        else:
            value = int(value)
        distance = int(distance) if str(distance).strip() else None
    except ValueError:
        mb.showwarning(
            title="Date value",
            message="The value "
            + str(value)
            + " is not a "
            + ("date in the format " + date_format if part == "Entire date" else part + " number")
            + ", or the date distance is not a whole number.",
        )
        return None
    paths = []
    for name in sorted(os.listdir(inputDir)):
        if name.endswith(".txt"):
            file_date = IO_files_util.getDateFromFileName(name, date_format, separator, position, errMsg=False)[0]
            if file_date and date_matches(
                file_date, part, comparator, value, distance=distance, distance_type=distance_type
            ):
                paths.append(os.path.join(inputDir, name))
    if not paths:
        mb.showwarning(title="No files", message="No txt file has a date in its filename that passes the WHERE clause.")
        return None
    return _copy_to_subcorpus(
        window, inputDir, paths, "subcorpus_dates", "dated " + part + " " + comparator + " " + str(value)
    )


# ===============================================DEBUG USE=====================================================
# def main():
#     split_corpus_by_document_id("C:/Users/Tony Chen/Desktop/NLP_working/Test Input/conll_chn1.csv",'1,3',
#     "C:/Users/Tony Chen/Desktop/NLP_working/Test Input/Chinese_Martens_stories_sections", "sub_corpus")

# if __name__ == "__main__":
#     main()
