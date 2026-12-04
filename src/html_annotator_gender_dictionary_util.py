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

import csv_words_util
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
        ners = csv_words_util.read_csv(NER_fileName, usecols=[0, 1], encoding="utf-8", on_bad_lines="skip")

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

    dict_df = csv_words_util.read_csv(dictionary_file, encoding="utf-8", on_bad_lines="skip")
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


# The Social Security option (#995): how many babies were given a first name, by gender, per year of birth (the
#   national data, SS_yearOfBirth.csv, in the NLP Suite) or per state (the state data, downloaded by the user from
#   https://www.ssa.gov/oact/babynames/limits.html and built into SS_state_yearOfBirth.csv)
SS_NATIONAL = "SS_yearOfBirth.csv"
SS_STATE = "SS_state_yearOfBirth.csv"
_GENDERS = {"F": "Female", "M": "Male"}


def parse_SS_national(lines, year):
    """Rows (Name, Gender, Frequency, Year of birth) of a national file, yob1880.txt: 'Mary,F,7065' per line."""
    return [line.strip().split(",") + [year] for line in lines if line.strip()]


def parse_SS_state(lines):
    """Rows (State, Gender, Year of birth, Name, Frequency) of a state file, AK.TXT: 'AK,F,1910,Mary,14'."""
    return [line.strip().split(",") for line in lines if line.strip()]


def SS_folder_kind(folder):
    """'national' for the unzipped national data (yob1880.txt ...), 'state' for the state data (AK.TXT ...)."""
    names = os.listdir(folder)
    if any(n.lower().startswith("yob") and n.lower().endswith(".txt") for n in names):
        return "national"
    if any(len(n) == 6 and n.lower().endswith(".txt") for n in names):
        return "state"
    return None


def gender_wide(rows, by):
    """One row per value of by (year of birth or state), in order, with the Female and Male frequencies summed:
    the table the chart is drawn from. rows: dicts with Gender ('F'/'M'), Frequency and by."""
    totals = {}
    for row in rows:
        counts = totals.setdefault(row[by], {"Female": 0, "Male": 0})
        counts[_GENDERS.get(row["Gender"], row["Gender"])] += int(row["Frequency"])
    return [[by, "Female", "Male"]] + [[key, totals[key]["Female"], totals[key]["Male"]] for key in sorted(totals)]


def build_SS_dictionaries(folders):
    """Build SS_yearOfBirth.csv and/or SS_state_yearOfBirth.csv in lib/namesGender from the folders where the user
    unzipped the SSA's national and state data, whichever order they were selected in. Returns the files built."""
    built = []
    for folder in folders:
        kind = SS_folder_kind(folder)
        if kind == "national":
            header, out = ["Name", "Gender", "Frequency", "Year of birth"], SS_NATIONAL
        elif kind == "state":
            header, out = ["State", "Gender", "Year of birth", "Name", "Frequency"], SS_STATE
        else:
            mb.showwarning(
                title="Not Social Security data",
                message="The folder\n\n"
                + folder
                + "\n\nhas neither the national files (yob1880.txt ...) nor the state files (AK.TXT ...) of the "
                "Social Security names data.",
            )
            continue
        rows = []
        for name in sorted(os.listdir(folder)):
            if not name.lower().endswith(".txt"):
                continue
            with open(os.path.join(folder, name), encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            rows.extend(parse_SS_national(lines, name[3:-4]) if kind == "national" else parse_SS_state(lines))
        path = os.path.join(GUI_IO_util.namesGender_libPath, out)
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
        built.append(path)
    return built


def SSA_annotate(year_state_var, firstName_entry_var, outputDir, chartPackage="Excel", dataTransformation=""):
    """For each first name entered: its Social Security frequencies by year of birth, state, or both (csv), and,
    by year or by state, a chart of the female and male frequencies (#995)."""
    import charts_util

    by_state = "State" in year_state_var
    source = os.path.join(GUI_IO_util.namesGender_libPath, SS_STATE if by_state else SS_NATIONAL)
    if not os.path.isfile(source):
        mb.showwarning(
            title="Social Security state data",
            message="The state data of the Social Security names are not in the NLP Suite. Download 'State-specific "
            "data' from\n\nhttps://www.ssa.gov/oact/babynames/limits.html\n\nunzip it, and select its folder with "
            "the option of updating the Social Security data; then try again.",
        )
        return []
    names = [n.strip() for n in firstName_entry_var.split(",") if n.strip()]
    found = {n: [] for n in names}
    with open(source, encoding="utf-8", errors="ignore", newline="") as f:
        for row in csv.DictReader(f):
            if row["Name"] in found:
                found[row["Name"]].append(row)
    columns = {
        "State": ["Name", "Gender", "Frequency", "State"],
        "Year of birth": ["Name", "Gender", "Frequency", "Year of birth"],
        "State & Year of birth": ["Name", "Gender", "Frequency", "Year of birth", "State"],
    }[year_state_var]
    filesToOpen = []
    for name, rows in found.items():
        if not rows:
            mb.showwarning(title="Name not found", message="No baby named " + name + " in the Social Security data.")
            continue
        by = "State" if year_state_var == "State" else "Year of birth"
        if year_state_var == "State":  # summed over the years
            sums = {}
            for r in rows:
                key = (r["Gender"], r["State"])
                sums[key] = sums.get(key, 0) + int(r["Frequency"])
            table = [{"Name": name, "Gender": g, "Frequency": n, "State": st} for (g, st), n in sums.items()]
        else:
            table = rows
        table = sorted(table, key=lambda r: -int(r["Frequency"]))
        output_path = IO_files_util.generate_output_file_name("", "", outputDir, ".csv", year_state_var, name)
        with open(output_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(table)
        filesToOpen.append(output_path)
        if year_state_var == "State & Year of birth":
            continue  # two dimensions: the table only
        chart_path = IO_files_util.generate_output_file_name("", "", outputDir, ".csv", year_state_var, name, "chart")
        with open(chart_path, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(gender_wide(table, by))
        filesToOpen.append(chart_path)
        outputFiles = charts_util.run_all(
            [[0, 1], [0, 2]],
            chart_path,
            outputDir,
            outputFileLabel="SS_" + name,
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            chart_type_list=["line" if by == "Year of birth" else "bar"],
            chart_title="Babies named " + name + " by " + by.lower() + " (US Social Security)",
            column_xAxis_label_var=by,
            column_yAxis_label_var="Frequency",
            count_var=0,
        )
        if outputFiles:
            filesToOpen.extend([outputFiles] if isinstance(outputFiles, str) else outputFiles)
    return filesToOpen
