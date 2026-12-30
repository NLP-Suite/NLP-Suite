"""
Author: Jack Hester, Spring 2019
Edited: Cynthia Dong, Roberto Franzosi, Spring 2020

"""

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "File splitter by TOC", ["os", "io", "re", "ntpath", "tkinter", "shutil", "stanza"]
    )
    == False
):
    sys.exit(0)

import hashlib
import os
import shutil
import tkinter.messagebox as mb

import GUI_util

# from Stanza_functions_util import stanzaPipeLine, tokenize_stanza_text, tokenize_stanza_text, lemmatize_stanza_word
import IO_user_interface_util
import reminders_util

SENTENCE_ENDS = ".!?"
OTHER_SENTENCE_ENDS = "。！？｡؟۔।"  # Chinese and Japanese, Arabic, Urdu, Hindi


class PathTooLongError(OSError):
    """No name short enough for Windows fits in the folder the split files go to."""


def split_names(parent, prefix, title, windows=os.name == "nt", longest="_99999.txt"):
    """(folder, title) for a document's split files: <parent>/<prefix><title>/<title>_1.txt. The title is there twice,
    so on Windows, which refuses a folder over 247 characters and a file over 259 (long paths are off by default), a
    long one is cut and given a few characters computed from the whole title, which keep two documents apart.
    longest: what the longest file written adds to the title (with any folder of its own)."""

    def fits(name):
        folder = os.path.abspath(os.path.join(parent, prefix + name))
        return len(folder) <= 247 and len(os.path.join(folder, name + longest)) <= 259

    if not windows or fits(title):
        return os.path.join(parent, prefix + title), title
    stamp = "_" + hashlib.sha256(title.encode("utf-8", "replace")).hexdigest()[:6]
    for length in range(len(title) - 1, 0, -1):
        short = title[:length].rstrip(" .") + stamp
        if fits(short):
            return os.path.join(parent, prefix + short), short
    raise PathTooLongError(
        "The split files cannot be written: Windows allows 260 characters in a file's path, and this folder's path "
        "is too long:\n\n" + str(parent) + "\n\nMove the documents to a folder with a shorter path and run again."
    )


def name_safe(text):
    """text without the characters Windows refuses in the name of a file or folder."""
    return "".join(c for c in text if c not in '<>:"/\\|?*')


def keyword_names(inputDir, file, keyword, windows=os.name == "nt"):
    """(folder, title) for a document split by keyword: in the input folder or, when a single file is the input, beside
    the file (with no input folder the path began at the root of the disk)."""
    word = name_safe(keyword)
    # the files written: subfile_1/<title>_1.txt (first occurrence only), <title>_<number>.txt, <title>_<keyword>.csv
    longest = max("_99999.txt", "/subfile_1_1.txt", "_" + word + ".csv", key=len)
    return split_names(
        inputDir or os.path.dirname(file),
        "split_files_" + word + "_",
        os.path.basename(file).partition(".")[0],
        windows=windows,
        longest=longest,
    )


def cut_position(text, start, last):
    """Where to end the part of text that begins at start and may go up to last: the last sentence end between them,
    or else the last space, or else last itself. It looks no further back than start: a sentence end before it was
    used already, and going back to it made the same cut for ever."""
    for marks in (SENTENCE_ENDS, OTHER_SENTENCE_ENDS, " \n\t"):
        found = max(text.rfind(mark, start, last + 1) for mark in marks)
        if found >= 0:
            return found
    return last


# Jack Hester
# edited by Cynthia Dong and Roberto Franzosi
# the function is used to check the lenght of a document
#   and split the document
#   since Stanford CoreNLP can only deal with text files of 100K characters max.
#   90000 in number of characters
# input_path is a path where files are store
# files is a list  ['C:/Users/rfranzo/Desktop/CORPUS DATA/Three little pigs/The Three Little Pigs.txt']
# filesToReturn is also a list ['C:/Users/rfranzo/Desktop/CORPUS DATA/Three little pigs\\split_files\\The Three Little Pigs_1.txt', 'C:/Users/rfranzo/Desktop/CORPUS DATA/Three little pigs\\split_files\\The Three Little Pigs_2.txt']


# filename contains file WITH path
# called by Stanford_CoreNL_parser
# called by annotators DBpedia, YAGO utils
#   In DBpedia and YAGO the temporary split files are deleted
# def splitDocument_byLength(window,filename,output_path, maxLength=90000, inWords=False):
def splitDocument_byLength(window, config_filename, filename_path, output_path="", maxLength=90000, inWords=False):
    # a new folder is created in output
    #   as a subfolder of the input folder and/or file
    #   the subfolder will be named split_files_9000_filename (no extension)
    filesToReturn = []

    head, filename = os.path.split(filename_path)
    # Stanford_CoreNLP_parser_util does not pass the output dir
    if output_path == "":
        output_path = head
    with open(filename_path, encoding="utf-8", errors="ignore") as F:
        text = F.read()
        length = len(text)
        if inWords:
            length = len(text.split())
            # print("length",length)
    F.close()
    if length > maxLength:
        # IO_user_interface_util.timed_alert(window, 2000, 'File split warning', 'The file ' + filename_path + ' was too long for ' + software + ' to process, and was split into sub-files and stored in the split_files sub-folder:\n\n' + new_splitFiles_folder)
        try:
            new_splitFiles_folder, title = split_names(
                output_path, "split_files_" + str(maxLength) + "_", filename[:-4]
            )
        except PathTooLongError as e:
            mb.showerror(title="Path too long", message=str(e))
            raise
        if os.path.exists(new_splitFiles_folder):
            shutil.rmtree(new_splitFiles_folder)
        try:
            os.mkdir(new_splitFiles_folder)
        except Exception as e:
            print("error: ", e.__doc__)
        splits = [-1]  # start at -1 not 0 because of +1 later in loop
        step = max(1, maxLength - (5 if inWords else 2))
        i = step
        while i < length:
            i = cut_position(text, splits[-1] + 1, i)
            splits.append(i)
            i = i + step
        if splits[-1] < length - 1:
            splits.append(length - 1)
        for i in range(1, len(splits)):
            # write output file
            SplitFile = os.path.join(new_splitFiles_folder, title + "_" + str(i) + ".txt")
            with open(SplitFile, "w+", newline="", encoding="utf-8", errors="ignore") as sf:
                sf.write(text[splits[i - 1] + 1 : splits[i] + 1])
                filesToReturn.append(SplitFile)
        head, scriptName = os.path.split(os.path.basename(__file__))
        if (
            "SVO" in config_filename
            or "NER" in config_filename
            or "CoreNLP" in config_filename
            or "coref" in config_filename
        ):
            reminders_util.checkReminder(
                scriptName,
                reminders_util.title_options_CoreNLP_split_files,
                reminders_util.message_CoreNLP_split_files,
                True,
            )
        else:
            reminders_util.checkReminder(
                scriptName,
                reminders_util.title_options_Output_directory_of_split_files,
                reminders_util.message_Output_directory_of_split_files,
                True,
            )
    else:
        filesToReturn.append(filename_path)
    # print("filesToReturn",filesToReturn)
    return filesToReturn


# called from file_splitter_main
# a new folder is created in output
#   as a subfolder of the input folder and/or file
#   the subfolder will be named split_files_9000_filename (no extension)
# contrary to the function splitDocument_byLength that carries out
#   making the split_files subdirectory, for this function
#   the creation of the directory is carried out in the calling script
#   title is the name the split files start with, the document's own unless given (split_names shortens a long one)
def split_byLength(window, input_path, filename, output_path, maxLength, inSentence=False, title=None):
    from Stanza_functions_util import (
        sentence_split_stanza_text,
        stanzaPipeLine,
        tokenize_stanza_text,
    )

    # inSentence: no incomplete sentence in subfiles
    docname = os.path.split(filename)[1]
    if title is None:
        title = docname.partition(".")[0]  # get the title of the file(without path and .txt)

    def write_part(index, part):
        path = os.path.join(output_path, title + "_" + str(index) + ".txt")
        with open(path, "w", encoding="utf-8", errors="ignore") as subfile:
            subfile.write(part)
        return index + 1

    with open(filename, encoding="utf-8", errors="ignore") as F:
        text = F.read()
    doc = stanzaPipeLine(text)
    sentences = sentence_split_stanza_text(doc)  # sentence list of the input txt
    if len(tokenize_stanza_text(doc)) <= maxLength:
        IO_user_interface_util.timed_alert(
            window,
            2000,
            "File split warning",
            "The file " + filename + " is not longer than " + str(maxLength) + " words: it is copied whole.",
        )
        write_part(1, text)
        return
    splitText = ""
    subfileIndex = 1
    l = 0
    for sent in sentences:
        words = tokenize_stanza_text(stanzaPipeLine(sent))
        if l + len(words) < maxLength:
            splitText += sent + " "
            l += len(words)
        elif l + len(words) == maxLength:
            splitText += sent
            subfileIndex = write_part(subfileIndex, splitText)
            splitText = ""
            l = 0
        elif inSentence:  # the subfile's word count is less than max limit, but contain no incomplete sentences
            if splitText:  # empty when this sentence alone is over the limit: it gets a file of its own, whole
                subfileIndex = write_part(subfileIndex, splitText)
            splitText = sent + " "
            l = len(words)
        else:
            diff = maxLength - l  # the index of the last word of this subfile in the sentence
            if (
                words.index(words[diff - 1]) == diff - 1
            ):  # no other same word in the setence or that's the first occurrence of the word
                splitText += sent.partition(words[diff - 1])[0] + sent.partition(words[diff - 1])[1]
                subfileIndex = write_part(subfileIndex, splitText)
                splitText = sent.partition(words[diff - 1])[2] + " "
                l = len(words) - diff
            else:
                subsent = ""
                restsent = sent
                while (
                    len(tokenize_stanza_text(stanzaPipeLine(text))) <= diff
                ):  # check each same word until the previous text reached the maxLength
                    subsent += restsent.partition(words[diff - 1])[0] + restsent.partition(words[diff - 1])[1]
                    restsent = restsent.partition(words[diff - 1])[2]
                subfileIndex = write_part(subfileIndex, splitText + subsent)
                splitText = restsent + " "
                l = len(tokenize_stanza_text(stanzaPipeLine(restsent)))

    if len(splitText) > 0:
        subfileIndex = write_part(subfileIndex, splitText)
