import sys

import GUI_util
import IO_libraries_util

if not IO_libraries_util.install_all_Python_packages(
    GUI_util.window, "html_annotator_gender_dictionary_util", ["tkinter", "pandas", "stanza"]
):
    sys.exit(0)

import csv
import os
from tkinter import messagebox as mb

import pandas as pd

import GUI_IO_util
import IO_csv_util
import IO_files_util
import Stanford_CoreNLP_util

# put the script of generate two big csvs into this file


def text_generate(inputFilename, inputDir):
    from Stanza_functions_util import sentence_split_stanza_text, stanzaPipeLine

    articles = []
    if inputFilename == "":
        for folder, subs, files in os.walk(inputDir):
            print("\nProcessing folder: ", os.path.basename(os.path.normpath(folder)))
            for filename in files:
                if not filename.endswith(".txt"):
                    continue
                print("  Processing file:", filename)
                with open(os.path.join(folder, filename), encoding="utf-8", errors="ignore") as src:
                    text = src.read().replace("\n", " ")
                # sentences = tokenize.sent_tokenize(text)
                sentences = sentence_split_stanza_text(stanzaPipeLine(text))
                # articles.append([sentences, filename])
                articles.append([sentences, IO_csv_util.dressFilenameForCSVHyperlink(filename)])
                # name, sentence, sentenceID, documentID, documentName

    else:
        inputDir = inputFilename
        if not inputFilename.endswith(".txt"):
            mb.showwarning("Input File Error", "The file selected is not a txt file. Please check again.")
        else:
            with open(inputFilename, encoding="utf-8", errors="ignore") as src:
                text = src.read().replace("\n", " ")
            # sentences = tokenize.sent_tokenize(text)
            sentences = sentence_split_stanza_text(stanzaPipeLine(text))
            articles.append([sentences, inputFilename])
    return articles, inputDir


def dictionary_annotate(
    config_filename,
    inputFilename,
    inputDir,
    outputDir,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    memory_var,
    dictionary_file,
    personal_pronouns_var,
):
    document_length_var = 90000
    limit_sentence_length_var = 100
    extract_date_from_text_var = False
    filename_embeds_date_var = False
    date_format = ""
    items_separator_var = ""
    date_position_var = ""

    from Stanza_functions_util import stanzaPipeLine, tokenize_stanza_text

    tempOutputFiles = Stanford_CoreNLP_util.CoreNLP_annotate(
        config_filename,
        inputFilename,
        inputDir,
        outputDir,
        openOutputFiles,
        chartPackage,
        dataTransformation,
        "NER",
        NERs=["PERSON"],
        DoCleanXML=False,
        memory_var=memory_var,
        document_length=document_length_var,
        sentence_length=limit_sentence_length_var,
        dateExtractedFromFileContent=extract_date_from_text_var,
        filename_embeds_date_var=filename_embeds_date_var,
        date_format=date_format,
        items_separator_var=items_separator_var,
        date_position_var=date_position_var,
    )

    if len(tempOutputFiles) == 0:
        return tempOutputFiles
    else:
        NER_fileName = tempOutputFiles[0]
        with open(NER_fileName, encoding="utf-8", errors="ignore") as infile:
            reader = csv.reader(x.replace("\0", "") for x in infile)
            headers = next(reader)
        header_indices = [i for i, item in enumerate(headers) if item]
        ners = pd.read_csv(NER_fileName, usecols=[0, 1], encoding="utf-8", on_bad_lines="skip")

    articles, inputDir = text_generate(inputFilename, inputDir)

    people = []
    for article_num, article in enumerate(articles):
        for sentence_num, sentence in enumerate(article[0]):
            for ner in ners:
                if ner[1] == "PERSON":
                    people.append([ner[0], sentence, sentence_num + 1, article_num + 1, article[1]])
            if personal_pronouns_var:
                # tokens = word_tokenize(sentence)
                tokens = tokenize_stanza_text(stanzaPipeLine(sentence))
                for token in tokens:
                    if token in ["his", "His", "He", "he", "Him", "him"]:
                        people.append([token, "Male", sentence, sentence_num + 1, article_num + 1, article[1]])
                    if token in ["She", "she", "Her", "her"]:
                        people.append([token, "Female", sentence, sentence_num + 1, article_num + 1, article[1]])

    dict_df = pd.read_csv(dictionary_file, encoding="utf-8", on_bad_lines="skip")
    for person in people:
        if len(person) == 5:
            temp = dict_df[dict_df["Name"] == person[0]]["Gender"]
            if temp.empty:
                gender = "Not Found"
            else:
                gender = temp.values[0]
            person.insert(1, gender)
            print(person)
    annotated = pd.DataFrame(people, columns=["Name", "Gender", "Sentence", "SentenceID", "DocumentID", "Document"])
    output_dir = IO_files_util.generate_output_file_name("", inputDir, outputDir, ".csv", "gender", "annotated")
    annotated.to_csv(output_dir, encoding="utf-8")
    return tempOutputFiles


# ---------------------------------------------------------------------------------------------
# Gender of the first names that the configured parser's NER tags PERSON (#1683)
#
# The name lists hold everyday words ('In', 'My', 'May' and 'Will' are first names in one list or
# another, 'The' in the Social Security list), so matching them against every word of the text
# colours prepositions and modals. Here only the tokens that NER tags PERSON are looked up, at the
# place where they occur: 'Will' is coloured in "Will came home" and not in "it will rain".
# ---------------------------------------------------------------------------------------------

# NER tags some pronouns PERSON (CoreNLP does); they are not first names, though 'She' is in the SS list
personal_pronouns = {"he", "him", "his", "himself", "she", "her", "hers", "herself", "i", "me", "you"}

# how far past the previous token a token may start; a parser that rewrites a token ('(' as '-LRB-')
#   is not found, and must not be matched against a later occurrence of the same characters
_MAX_TOKEN_GAP = 50


def token_offsets(text, tokens):
    """(start, end, word, tag) for each (word, tag) token found in text, in order.
    Tokens the parser rewrote, and so cannot be found where they should be, are left out."""
    out = []
    cursor = 0
    for word, tag in tokens:
        word = str(word)
        if not word:
            continue
        pos = text.find(word, cursor)
        if pos < 0 or pos - cursor > _MAX_TOKEN_GAP:
            continue
        out.append((pos, pos + len(word), word, tag))
        cursor = pos + len(word)
    return out


def _normalize_gender(value):
    v = str(value).strip()
    return {"F": "Female", "M": "Male"}.get(v.upper(), v.capitalize())


def _frequency(row, frequency_column):
    if not frequency_column:
        return 1.0
    try:
        return float(row.get(frequency_column) or 0)
    except ValueError:
        return 0.0


def load_name_genders(dictionary_file, name_column, gender_column="Gender"):
    """{lowercased first name: 'Female'/'Male'} from a gender name list.
    A name listed under both genders takes the one with the larger total frequency (the Census
    percentages, the Social Security counts; for lists with no frequency, the number of rows).
    A tie gives 'Both', which is not coloured."""
    totals = {}
    with open(dictionary_file, encoding="utf-8", errors="ignore", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        frequency_column = next((h for h in headers if h.lower().startswith("frequ")), "")
        for row in reader:
            name = str(row.get(name_column) or "").strip().lower()
            gender = _normalize_gender(row.get(gender_column) or "")
            if not name or gender not in ("Female", "Male"):
                continue
            by_gender = totals.setdefault(name, {"Female": 0.0, "Male": 0.0})
            by_gender[gender] += _frequency(row, frequency_column)
    genders = {}
    for name, t in totals.items():
        if t["Female"] > t["Male"]:
            genders[name] = "Female"
        elif t["Male"] > t["Female"]:
            genders[name] = "Male"
        else:
            genders[name] = "Both"
    return genders


def first_names(offsets, genders):
    """[(start, end, word, gender)] for the first name of each run of consecutive PERSON tokens:
    the first token of the run found in the name list ('Mr. Steve Jones' gives Steve, 'Iain Frame'
    gives Iain). Pronouns tagged PERSON are skipped."""
    found = []
    in_run = False
    named = False
    for start, end, word, tag in offsets:
        if tag != "PERSON" or word.lower() in personal_pronouns:
            in_run = named = False
            continue
        if not in_run:
            in_run, named = True, False
        if named:
            continue
        gender = genders.get(word.lower())
        if gender is not None:
            found.append((start, end, word, gender))
            named = True
    return found


def colour_names(text, names, colors, bold=True):
    """text with each found first name wrapped in a coloured span; colors maps gender to colour.
    Names whose gender has no colour ('Both') are left as they are."""
    weight = "; font-weight: bold" if bold else ""
    pieces = []
    last = 0
    for start, end, _word, gender in names:
        color = colors.get(gender)
        if color is None:
            continue
        pieces.append(text[last:start])
        pieces.append('<span style="color: ' + color + weight + '">' + text[start:end] + "</span>")
        last = end
    pieces.append(text[last:])
    return "".join(pieces)


def NER_gender_annotate(
    inputFilename,
    inputDir,
    outputDir,
    config_filename,
    dictionary_file,
    *,
    name_column,
    colors,
    parser,
    bold=True,
):
    """Colour, in an html file, the first names the parser's NER tags PERSON, by their gender in
    dictionary_file; also write a csv of the names found. Returns [html, csv], or [] if nothing ran."""
    files = IO_files_util.getFileList(inputFilename, inputDir, ".txt", silent=False, configFileName=config_filename)
    if len(files) == 0:
        return []
    genders = load_name_genders(dictionary_file, name_column)
    writeout = []
    rows = []
    for file in files:
        with open(file, encoding="utf-8", errors="ignore") as f:
            text = f.read()
        names = first_names(token_offsets(text, parser.ner(text)), genders)
        for _, _, word, gender in names:
            rows.append([word, gender, IO_csv_util.dressFilenameForCSVHyperlink(file)])
        writeout.append("<@#<b>" + os.path.basename(file) + "</b>#@><br />\n")
        writeout.append(colour_names(text, names, colors, bold))
        writeout.append("<br />\n<br />\n")
    if len(rows) == 0:
        mb.showwarning(
            title="No first names found",
            message="NER found no PERSON in your input whose first name is in\n\n"
            + dictionary_file
            + "\n\nso there is nothing to colour.",
        )
        return []
    base = os.path.basename(os.path.normpath(inputDir)) if inputDir != "" else os.path.basename(files[0])[:-4]
    htmlFilename = os.path.join(outputDir, "NLP_dict_annotated_gender_" + base + ".html")
    with open(htmlFilename, "w", encoding="utf-8", errors="ignore") as f:
        f.write("<html>\n<body>\n<div>\n" + "".join(writeout) + "\n</div>\n</body>\n</html>")
    csvFilename = IO_files_util.generate_output_file_name(
        inputFilename,
        inputDir,
        outputDir,
        ".csv",
        "gender_PERSON",
        os.path.splitext(os.path.basename(dictionary_file))[0],
    )
    with open(csvFilename, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["first_name", "gender", "document"])
        writer.writerows(rows)
    return [htmlFilename, csvFilename]


def SSA_annotate(year_state_var, firstName_entry_var, outputDir):
    filesToOpen = []
    for i in firstName_entry_var.split(","):
        output = SSA_annotate_help(year_state_var, i, outputDir)
        filesToOpen.extend(output)
    return filesToOpen


# return a lst with the filename
def SSA_annotate_help(year_state_var, firstName_entry_var, outputDir):
    df1 = pd.read_csv(
        GUI_IO_util.namesGender_libPath + os.sep + "SS_state_yearOfBirth.csv", encoding="utf-8", on_bad_lines="skip"
    )
    target1 = df1[df1["Name"] == firstName_entry_var]
    df2 = pd.read_csv(
        GUI_IO_util.namesGender_libPath + os.sep + "SS_yearOfBirth.csv", encoding="utf-8", on_bad_lines="skip"
    )
    target2 = df2[df2["Name"] == firstName_entry_var]

    # STATE ---------------------------------------------------------

    if year_state_var == "State":
        output_path = IO_files_util.generate_output_file_name(
            "", "", outputDir, ".csv", year_state_var, firstName_entry_var
        )
        target1 = target1.drop(columns=["Year of birth"])
        group1 = target1.groupby(["Gender", "State"]).sum()
        group1.insert(0, "Name", firstName_entry_var)

        group1.reset_index().to_csv(output_path, encoding="utf-8", index=False)
        ###########
        q2 = pd.read_csv(output_path, encoding="utf-8", on_bad_lines="skip")
        q2 = q2[["Name", "Gender", "Frequency", "State"]]
        q2 = q2.sort_values(by=["Frequency"], ascending=False)
        # print(q2)
        q2.to_csv(output_path, encoding="utf-8", index=False)

    # YEAR OF BIRTH  ---------------------------------------------------------

    elif year_state_var == "Year of birth":
        output_path = IO_files_util.generate_output_file_name(
            "", "", outputDir, ".csv", year_state_var, firstName_entry_var
        )

        target2.to_csv(output_path, encoding="utf-8", index=False)
        ###########
        q2 = pd.read_csv(output_path, encoding="utf-8", on_bad_lines="skip")
        q2 = q2[["Name", "Gender", "Frequency", "Year of birth"]]
        q2 = q2.sort_values(by=["Frequency"], ascending=False)
        q2.to_csv(output_path, encoding="utf-8", index=False)

    # STATE & YEAR OF BIRTH  ---------------------------------------------------------

    elif year_state_var == "State & Year of birth":
        output_path = IO_files_util.generate_output_file_name(
            "", "", outputDir, ".csv", year_state_var, firstName_entry_var
        )

        target1.to_csv(output_path, encoding="utf-8", index=False)
        ###########
        q2 = pd.read_csv(output_path, encoding="utf-8", on_bad_lines="skip")
        q2 = q2[["Name", "Gender", "Frequency", "Year of birth", "State"]]
        q2 = q2.sort_values(by=["Frequency"], ascending=False)
        q2.to_csv(output_path, encoding="utf-8", index=False)

    return [output_path]


def build_dictionary_yob(source_file_path):
    result = []
    for folder, subs, files in os.walk(source_file_path):
        for filename in files:
            if filename.endswith(".txt") == False and filename.endswith(".TXT") == False:
                continue
            with open(os.path.join(folder, filename), encoding="utf-8", errors="ignore") as src:
                text = src.read().replace("\n", " ")
                temp = list(text.split(" "))
                for elmt in temp:
                    if elmt == " ":
                        continue
                    temp_list = list(elmt.split(","))
                    yob = filename.split(".")[0][3:]
                    temp_list.append(yob)
                    result.append(temp_list)
    source_name = source_file_path.split("/")[-1]
    df = pd.DataFrame(result, columns=["Name", "Gender", "Frequency", "Year of birth"])
    if os.path.exists("../lib/namesGender/SS_yearOfBirth.csv"):
        os.remove("../lib/namesGender/SS_yearOfBirth.csv")
    df.to_csv("../lib/namesGender" + os.sep + "SS_yearOfBirth.csv", encoding="utf-8", index=False)


def build_dictionary_state_year(source_file_path):
    result = []
    for folder, subs, files in os.walk(source_file_path):
        for filename in files:
            if filename.endswith(".TXT") == False and filename.endswith(".txt") == False:
                continue
            else:
                with open(os.path.join(folder, filename), encoding="utf-8", errors="ignore") as src:
                    text = src.read().replace("\n", " ")
                    temp = list(text.split(" "))
                    for elmt in temp:
                        if elmt == " ":
                            continue
                        temp_list = list(elmt.split(","))
                        result.append(temp_list)
    source_name = source_file_path.split("/")[-1]
    df = pd.DataFrame(result, columns=["State", "Gender", "Year", "Name", "Frequency"])
    if os.path.exists("../lib/namesGender/SS_state_year.csv"):
        os.remove("../lib/namesGender/SS_state_year.csv")
    df.to_csv("../lib/namesGender" + os.sep + "SS_state_year.csv", encoding="utf-8", index=False)


def get_date():
    df = pd.read_csv("../lib/namesGender/SS_state_year.csv", encoding="utf-8", on_bad_lines="skip")
    lastest_date = df.iloc[-2]["Year"]
    return int(lastest_date)
