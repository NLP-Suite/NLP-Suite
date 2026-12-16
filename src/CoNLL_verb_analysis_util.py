"""
Python 3 script
author: Jian Chen, January 2019, based on original vba code by Roberto Franzosi
modified by Jack Hester and Roberto Franzosi, February, June 2019, November 2021
modified by Siyan Pu November 2021
"""

import sys

import pandas as pd

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "Verb Analysis", ["csv", "os", "collections", "tkinter"]
    )
    == False
):
    sys.exit(0)

from collections import Counter
import tkinter.messagebox as mb

import charts_util
import CoNLL_util
import IO_csv_util
import IO_files_util
import IO_user_interface_util
import reminders_util
import Stanford_CoreNLP_tags_util

dict_POSTAG, dict_DEPREL = Stanford_CoreNLP_tags_util.dict_POSTAG, Stanford_CoreNLP_tags_util.dict_DEPREL

# global recordID_position, documentID_position #, data, data_divided_sents
recordID_position = 9  # NEW CoNLL_U
sentenceID_position = 10  # NEW CoNLL_U
documentID_position = 11  # NEW CoNLL_U

# Following are used if running all analyses to prevent redundancy
# filesToOpen = []  # Store all files that are to be opened once finished
inputFilename = ""
outputDir = ""
cla_open_csv = False  # if run from command line, will check if they want to open the CSV

"""
    SUPPORTING COMMANDS FOR MAIN FUNCTIONS
"""


# to avoid key value error

# Take in file name, output is a list of rows each with columns 1->11 in the conll table
# Used to divide sentences etc.


def compute_stats(data):
    global form_list, postag_list, postag_counter, deprel_list, deprel_counter

    # IMPERATIVES ARE MORE DIFFICULT TO COMPUTE AND ARE CURRENTLY NOT COMPUTED IN THIS SCRIPT;
    # SEE THE FOLLOWING LINKS, ESPECIALLY THE FIRST ONE FOR SUGGESTIONS

    # https://aclanthology.org/2020.lrec-1.805.pdf EXCELLENT
    # https://stackoverflow.com/questions/29473169/approach-for-identifying-whether-a-sentence-includes-an-imperative-within-it
    # https://nlp.stanford.edu/software/lex-parser.shtml
    # https://iconix.github.io/portfolio%20building/2017/09/25/nlp-for-tasks
    # https://web.stanford.edu/~jurafsky/slp3/old_oct19/ed3book.pdf

    # VBG gerund, VBD past, VBN Past Principle/Passive,
    # VBP present (non-3rd person singular), VBZ present (3rd person singular)
    # VB future, VB infinitive, depending on MD modal

    # verb_postags = ['VB', 'VBN', 'VBD', 'VBG', 'VBP', 'VBZ', 'MD'] # all verb types
    verb_postags = ["VB", "VBN", "VBD", "VBG", "VBP", "VBZ"]  # exclude modals, 'MD'] # all verb types
    data = [tok for tok in data if (tok[3] in verb_postags)]
    form_list = [i[1] for i in data]
    lemma_list = [i[2] for i in data]
    postag_list = [i[3] for i in data]
    deprel_list = [i[6] for i in data]

    form_counter = Counter(form_list)
    lemma_counter = Counter(lemma_list)
    postag_counter = Counter(postag_list)
    deprel_counter = Counter(deprel_list)
    return form_list, form_counter, lemma_list, lemma_counter, postag_list, postag_counter, deprel_list, deprel_counter


# VERB VOICE ----------------------------------------------------------------------------------------------


# for voice analysis
# the labels of an auxiliary: aux:pass is the UD label the parsers write, auxpass the old Stanford one (#1823)
ACTIVE_AUX_DEPRELS = ("aux",)
PASSIVE_AUX_DEPRELS = ("aux:pass", "auxpass")


def _token_key(value):
    """A token's ID or Head as an int when it is one ('3', '3.0', 3), else as written (Stanza's '1-2' rows)."""
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return str(value)


def verb_voice_compute_frequencies(list_all_tok):
    """Active or passive, verb by verb (#1561).

    An auxiliary belongs to the verb its Head column points to, in the same sentence of the same document.
    A verb is passive when one of its own auxiliaries is a passive auxiliary (aux:pass, or auxpass as spaCy
    and older tables write it): "was eaten", "has been eaten". The parser's label decides, not the verb's
    POS tag: spaCy's tables have no feats column, so their participles are tagged VB, not VBN.
    A past participle (VBN) with only active auxiliaries is active with its auxiliary ("has eaten"). A
    participle with no auxiliary of its own, conjoined (conj) to a participle, takes that participle's voice:
    in "was caught and eaten" both are passive. A participle with no auxiliary at all ("the man called
    Ishmael", "Born in Paris") is active: no word in the table marks it passive.
    Every other verb is active. The auxiliaries themselves are not counted. The Form of a participle with an
    auxiliary is written with its nearest auxiliary before it ("was eaten", "been eaten", "has eaten").
    Until 1.6.60 one passive auxiliary made every later participle passive, across sentences, until the next
    verb that was not one.
    """
    voice_auxiliaries = ACTIVE_AUX_DEPRELS + PASSIVE_AUX_DEPRELS

    def sentence_of(tok):
        return (str(tok[documentID_position]), str(tok[sentenceID_position]))

    # the auxiliaries of each verb, by (document, sentence, verb's ID), in the table's order
    auxiliaries = {}
    rows_by_id = {}
    for tok in list_all_tok:
        rows_by_id[sentence_of(tok) + (_token_key(tok[0]),)] = tok
        if tok[6] in voice_auxiliaries:
            auxiliaries.setdefault(sentence_of(tok) + (_token_key(tok[5]),), []).append(tok)

    def voice_of(tok, seen=()):
        """('Passive' | 'Active' | None, the auxiliary written before it): None when it has no auxiliary."""
        key = sentence_of(tok) + (_token_key(tok[0]),)
        own = [aux for aux in auxiliaries.get(key, []) if _token_key(aux[0]) != _token_key(tok[0])]
        if own:
            verb_id = _token_key(tok[0])
            before = [aux for aux in own if isinstance(verb_id, int) and _token_key(aux[0]) in range(verb_id)]
            nearest = (before or own)[-1]
            if any(aux[6] in PASSIVE_AUX_DEPRELS for aux in own):
                return "Passive", nearest
            return "Active", nearest
        if tok[6] == "conj" and key not in seen:
            head = rows_by_id.get(sentence_of(tok) + (_token_key(tok[5]),))
            if head is not None and tok[3] == "VBN" and head[3] == "VBN":
                return voice_of(head, seen + (key,))
        return None, None

    _aux_VBN = []
    _auxp_VBN = []
    _active_ = []
    for tok in list_all_tok:
        if tok[6] in voice_auxiliaries:
            continue
        voiceType, aux_helper = voice_of(tok)
        if voiceType == "Passive":
            _auxp_VBN.append([aux_helper, tok])
        elif voiceType == "Active" and tok[3] == "VBN":
            _aux_VBN.append([aux_helper, tok])
        else:
            _active_.append(tok)

    auxp_VBN_organize = []
    aux_VBN_organize = []
    for pair in _auxp_VBN:
        # copy the row before writing 'was eaten' into its Form: it is the CoNLL table's own row, which the
        # tense analysis and every later analysis read after this one
        pair[1] = list(pair[1])
        auxp_form = pair[0][1]
        vbn_form = pair[1][1]
        pair[1][1] = auxp_form + " " + vbn_form
        pair[1] = pair[1] + ["Passive"]
        auxp_VBN_organize.append(pair[1])
    for pair in _aux_VBN:
        pair[1] = list(pair[1])
        pair[1][1] = pair[0][1] + " " + pair[1][1]
        pair[1] = pair[1] + ["Active"]
        aux_VBN_organize.append(pair[1])
    _active_ = [i + ["Active"] for i in _active_]

    verb_voice_stats = [
        ["Verb Voice", "Frequencies"],
        ["Passive", len(auxp_VBN_organize)],
        ["Active", len(aux_VBN_organize) + len(_active_)],
    ]
    return auxp_VBN_organize, aux_VBN_organize, _active_, verb_voice_stats


# verb voice; compute frequencies
def verb_voice_data_preparation(data):
    try:
        verb_postags = ["VB", "VBN", "VBD", "VBG", "VBP", "VBZ"]  # all verb types excluding modals
        verb_deprel = list(ACTIVE_AUX_DEPRELS + PASSIVE_AUX_DEPRELS)
        data_2 = [tok for tok in data if (tok[3] in verb_postags or tok[6] in verb_deprel)]
        return data_2
    except Exception:
        print("ERROR: INPUT MUST BE THE CoNLL TABLE CONTAINING THE SENTENCE ID. Program will exit.")
        mb.showinfo(
            "Error",
            "INPUT must be A CoNLL table containing the sentence ID, as produced by the NLP Suite parsers (Stanza, spaCy or Stanford CoreNLP) in the 'Parsers & annotators' GUI.",
        )
        return


def voice_output(voice_word_list, data_divided_sents):
    voice_pass, voice_act_aux, voice_act, voice_stats = verb_voice_compute_frequencies(
        voice_word_list
    )  # passive active analysis
    voice = voice_pass + voice_act_aux + voice_act  # join
    # voice = [i + [IO_CoNLL_util.Sentence_searcher(data_divided_sents, i[documentID_position], i[sentenceID_position])] for i in
    # 		 voice]  # get full sentence
    voice_sorted = sorted(voice, key=lambda x: int(x[recordID_position]))  # sort in ascending record id order
    voice_pass = sorted(voice_pass, key=lambda x: int(x[recordID_position]))  # sort in ascending record id order
    voice_act_aux = sorted(voice_act_aux, key=lambda x: int(x[recordID_position]))  # sort in ascending record id order
    voice_act = sorted(voice_act, key=lambda x: int(x[recordID_position]))  # sort in ascending record id order
    return voice_sorted, voice_stats, voice_pass, voice_act_aux, voice_act


def verb_voice_stats(
    inputFilename, outputDir, data, data_divided_sents, openOutputFiles, chartPackage, dataTransformation
):
    filesToOpen = []  # Store all files that are to be opened once finished
    # print ("\nRun verb voice analysis")
    data_prep = verb_voice_data_preparation(data)

    verb_voice_list, voice_stats, voice_pass, voice_aux, voice_act = voice_output(data_prep, data_divided_sents)
    # output file names
    # NVA Noun Verb Analysis
    verb_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb Voice", "list"
    )
    verb_voice_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb Voice"
    )

    # convert list to dataframe and save
    df = pd.DataFrame(verb_voice_list)
    df, headers = CoNLL_util.process_df_headers(df, "Verb Voice")

    IO_csv_util.df_to_csv(
        GUI_util.window, df, verb_voice_file_name, headers=headers, index=False, language_encoding="utf-8"
    )

    if chartPackage != "No charts":
        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = ["Verb Voice"]
        count_var = 1

        outputFiles = charts_util.plot(
            verb_voice_file_name,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Verb Voice",
            x_label="Verb voice",
            count=count_var,
            file_label="verb_voice",
            group_by=None,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    return filesToOpen


# VERB MODALITY ----------------------------------------------------------------------------------------------
# written by Tony Chen Gu Mar 2022
# add an extra column describing verb modality
def verb_modality_data_preparation(data):
    modals_row = []
    obl_row = []
    will_row = []
    can_row = []
    # the modal value is taken from Halliday, An Introduction to Functional Grammar, Second Edition, London: Arnold. p. 362.
    high_value_row = []
    median_value_row = []
    low_value_row = []
    verb_postags = ["MD"]  # verb modals
    # Forms are matched lowercased, with a curly apostrophe read as a straight one (#1830): sentence-initial
    # "Must" and the contractions 'll and 'd were missed. "ought" is one token (its "to" is the next one).
    # The semi-modals "have to" and "be to" are not tagged MD: have_be_to() matches them (high value).
    high_value_keywords = ["must", "ought", "need"]
    median_value_keywords = ["will", "would", "shall", "should", "'ll", "'d"]
    low_value_keywords = ["may", "might", "can", "could"]
    obligation_keywords = ["must", "need", "should", "ought", "shall"]
    will_would_keywords = ["will", "would", "'ll", "'d"]
    can_may_keywords = ["can", "could", "may", "might"]

    def form_of(tok):
        return str(tok[1]).lower().replace("\u2019", "'")

    def have_be_to(index):
        # have/be + to + a verb, in the same sentence: "have to go", "is to leave"
        if index + 2 >= len(data):
            return False
        tok, to, verb = data[index], data[index + 1], data[index + 2]
        same_sentence = tok[sentenceID_position] == to[sentenceID_position] == verb[sentenceID_position]
        return (
            same_sentence
            and str(tok[2]).lower() in ("have", "be")
            and form_of(to) == "to"
            and str(verb[3]).startswith("VB")
        )

    # i includes all the CoNLL table data, much useless for modality but easier to export; so be it, for now
    for index, i in enumerate(data):
        form = form_of(i)
        is_modal = i[3] in verb_postags
        # modal verbs MD
        if is_modal:
            modals_row.append(i + ["Modals"])

        # Halliday's modality value
        if (form in high_value_keywords and is_modal) or have_be_to(index):
            high_value_row.append(i + ["High-value modals"])
        if form in median_value_keywords and is_modal:
            median_value_row.append(i + ["Median-value modals"])
        if form in low_value_keywords and is_modal:
            low_value_row.append(i + ["Low-value modals"])

        # modality type
        if form in obligation_keywords and is_modal:
            obl_row.append(i + ["Obligation"])
        elif form in will_would_keywords and is_modal:
            will_row.append(i + ["Will/Would"])
        elif form in can_may_keywords and is_modal:
            can_row.append(i + ["Can/May"])

    verb_modals_list = modals_row
    verb_modals_stats = [["Verb Modals (POS tag MD)", "Frequencies"], ["MD", len(modals_row)]]
    verb_modality_value_list = high_value_row + median_value_row + low_value_row
    verb_modality_list = obl_row + will_row + can_row
    verb_modality_stats = [
        ["Verb Modality", "Frequencies"],
        ["Obligation", len(obl_row)],
        ["Will/Would", len(will_row)],
        ["Can/May", len(can_row)],
    ]
    verb_modality_value_stats = [
        ["Verb Modality Value", "Frequencies"],
        ["High-value Modals", len(high_value_row)],
        ["Median-value Modals", len(median_value_row)],
        ["Low-value Modals", len(low_value_row)],
    ]

    verb_modals_list = sorted(verb_modals_list, key=lambda x: int(x[recordID_position]))
    verb_modality_list = sorted(verb_modality_list, key=lambda x: int(x[recordID_position]))
    verb_modality_value_list = sorted(verb_modality_value_list, key=lambda x: int(x[recordID_position]))
    return (
        verb_modals_list,
        verb_modals_stats,
        verb_modality_list,
        verb_modality_stats,
        verb_modality_value_list,
        verb_modality_value_stats,
    )


# modality compute frequencies of modality categories
# def verb_modality_compute_categories(data, data_divided_sents):
# 	num_obligation_mod = 0
# 	num_will_would_mod = 0
# 	num_can_may_mod = 0
# 	num_unclassified = 0
# 	verb_modality_list = []
# 	obligation_keywords = ['must', 'need', 'form', 'should', 'ought', 'shall']
# 	will_would_keywords = ['will', 'would', 'll', '\'d']
# 	can_may_keywords = ['can', 'could', 'may', 'might']

# 	try:
# 		verb_postags = ['MD']
# 		verb_modality_list = [tok[1] for tok in data if (tok[3] in verb_postags and tok[1] in obligation_keywords)]
# 		will_would_list = [tok[1] for tok in data if (tok[3] in verb_postags and tok[1] in will_would_keywords)]
# 		can_may_list = [tok[1] for tok in data if (tok[3] in verb_postags and tok[1] in can_may_keywords)]

# 		verb_modality_list = [['Verb Modality', 'Frequencies'],
# 					  ['Obligation', len(verb_modality_list)],
# 					  ['Will/would', len(will_would_list)],
# 					  ['Can/may', len(can_may_list)]]

# 		obligation_counter = len(verb_modality_list)
# 		will_would_counter = len(will_would_list)
# 		can_may_counter = len(can_may_list)

# 		return obligation_counter, will_would_counter, can_may_counter, verb_modality_list, will_would_list
# 	except:
# 		print("ERROR: INPUT MUST BE THE CoNLL TABLE CONTAINING THE SENTENCE ID. Program will exit.")
# 		mb.showinfo("ERROR",
# 					"INPUT MUST BE THE MERGED CoNLL TABLE CONTAINING THE SENTENCE ID. Please use the merge option when generating your CoNLL table in the StanfordCoreNLP.py routine. Program will exit.")
# 		return


def verb_modality_stats(
    config_filename,
    inputFilename,
    outputDir,
    data,
    data_divided_sents,
    openOutputFiles,
    chartPackage,
    dataTransformation,
):
    import os

    head, scriptName = os.path.split(os.path.basename(__file__))
    reminders_util.checkReminder(
        scriptName,
        reminders_util.title_options_CoNLL_table_verb_modality,
        reminders_util.message_CoNLL_table_verb_modality,
        True,
    )

    filesToOpen = []  # Store all files that are to be opened once finished

    (
        verb_modals_list,
        verb_modals_stats,
        verb_modality_list,
        verb_modality_stats,
        verb_modality_value_list,
        verb_modality_value_stats,
    ) = verb_modality_data_preparation(data)
    # output file names
    # NVA Noun Verb Analysis
    verb_modals_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb Modals"
    )
    verb_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb Modality list"
    )
    verb_modality_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb Modality"
    )
    verb_modality_value_stats_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb Modality Value"
    )

    # convert list to dataframe and save
    df = pd.DataFrame(verb_modals_list)
    df, headers = CoNLL_util.process_df_headers(df, "Verb Modals (POS tag MD)")

    IO_csv_util.df_to_csv(
        GUI_util.window, df, verb_modals_file_name, headers=headers, index=False, language_encoding="utf-8"
    )

    if chartPackage != "No charts":
        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = ["Verb Modals (POS tag MD)"]
        count_var = 1

        outputFiles = charts_util.plot(
            verb_modals_file_name,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Verb Modals (POS tag MD)",
            x_label="Verb Modals (POS tag MD)",
            count=count_var,
            file_label="verb_modls",
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # convert list to dataframe and save
    df = pd.DataFrame(verb_modality_list)
    df, headers = CoNLL_util.process_df_headers(df, "Verb Modality")

    IO_csv_util.df_to_csv(
        GUI_util.window, df, verb_modality_file_name, headers=headers, index=False, language_encoding="utf-8"
    )

    if chartPackage != "No charts":
        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = ["Verb Modality"]
        count_var = 1

        outputFiles = charts_util.plot(
            verb_modality_file_name,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Verb Modality",
            x_label="Verb Modality",
            count=count_var,
            file_label="verb_mod",
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        # convert list to dataframe and save
        df = pd.DataFrame(verb_modality_value_list)
        df, headers = CoNLL_util.process_df_headers(df, "Modality Value")

        IO_csv_util.df_to_csv(
            GUI_util.window,
            df,
            verb_modality_value_stats_file_name,
            headers=headers,
            index=False,
            language_encoding="utf-8",
        )

        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = ["Modality Value"]
        count_var = 1

        outputFiles = charts_util.plot(
            verb_modality_value_stats_file_name,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Modality Value",
            x_label="Modality value",
            count=count_var,
            file_label="verb_mod_value",
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    return filesToOpen


# VERB TENSE ----------------------------------------------------------------------------------------------
# written by Tony Chen Gu Mar 2022
# add an extra column describing verb tense
def verb_tense_data_preparation(data):
    dat = []
    vbg_counter = 0  # gerund
    vbd_counter = 0  # past
    vbn_counter = 0  # Past Principle/Passive
    vbp_counter = 0  # present (non-3rd person singular)
    vbz_counter = 0  # present (3rd person singular)
    vb_counter_future = 0  # future
    vb_counter_infinitive = 0  # infintive
    # MD must be read, although modals get no tense row: 'will'/'shall' mark the next VB as Future
    verb_tense_list = ["VBG", "VBD", "VB", "VBN", "VBP", "VBZ", "MD"]  # MD modal verb

    aux = False
    # data is the CoNLL table
    for i in data:
        if i[3] in verb_tense_list:
            tense = i[3]
            if tense == "VBG":
                tense_col = "Gerund"
                vbg_counter += 1
            elif tense == "VBD":
                tense_col = "Past"
                vbd_counter += 1
            elif tense == "MD":
                # 'wo' is the 'wo' of "won't"; any other modal (can, should...) cancels a pending will
                aux = i[1].lower() in ("will", "shall", "'ll", "wo")
                continue
            elif tense == "VB":
                if aux:
                    vb_counter_future += 1
                    tense_col = "Future"
                    aux = False
                else:
                    vb_counter_infinitive += 1
                    tense_col = "Infinitive"
            elif tense == "VBN":
                tense_col = "Past Principle/Passive"
                vbn_counter += 1
            elif tense == "VBP":
                tense_col = "Present (non-3rd person singular)"
                vbp_counter += 1
            elif tense == "VBZ":
                tense_col = "Present (3rd person singular)"
                vbz_counter += 1
            # a will/shall that no VB followed ("I will.") must not make a later verb Future
            aux = False
            dat.append(i + [tense_col])
    verb_tense_stats = [
        ["Verb Tense", "Frequencies"],
        ["Gerund", vbg_counter],
        ["Infinitive", vb_counter_infinitive],
        ["Past", vbd_counter],
        ["Past Principle/Passive", vbn_counter],
        ["Present (non-3rd person singular)", vbp_counter],
        ["Present (3rd person singular)", vbz_counter],
        ["Future", vb_counter_future],
    ]
    dat = sorted(dat, key=lambda x: int(x[recordID_position]))
    return dat, verb_tense_stats


def verb_compute_frequencies(
    inputFilename, outputDir, data, data_divided_sents, openOutputFiles, chartPackage, dataTransformation
):
    global postag_counter
    filesToOpen = []
    # must be sorted in descending order
    form_list, form_counter, lemma_list, lemma_counter, postag_list, postag_counter, deprel_list, deprel_counter = (
        compute_stats(data)
    )
    verb_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb_ALL", "list"
    )
    filesToOpen.append(verb_file_name)

    verb_POS_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb_POS", "list"
    )
    df = pd.DataFrame({"Verb POS tag": postag_list})
    IO_csv_util.df_to_csv(
        GUI_util.window, df, verb_POS_file_name, headers=["Verb POS tag"], index=False, language_encoding="utf-8"
    )

    filesToOpen.append(verb_POS_file_name)

    columns_to_be_plotted_xAxis = []
    columns_to_be_plotted_yAxis = ["Verb POS tag"]
    count_var = 1

    outputFiles = charts_util.plot(
        verb_POS_file_name,
        outputDir,
        columns=columns_to_be_plotted_yAxis,
        title="Frequency Distribution of Verb POS Tags",
        x_label="Verb POS tag",
        count=count_var,
        file_label="verb_POS",
        group_by=None,
    )

    if outputFiles != None:
        if isinstance(outputFiles, str):
            filesToOpen.append(outputFiles)
        else:
            filesToOpen.extend(outputFiles)

    verb_stats_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb_ALL", "stats"
    )

    df = pd.DataFrame({"Form": form_list, "Lemma": lemma_list})
    IO_csv_util.df_to_csv(
        GUI_util.window, df, verb_file_name, headers=["Form", "Lemma"], index=False, language_encoding="utf-8"
    )

    form_df = pd.DataFrame(form_counter.items(), columns=["Form", "Form Frequency"])
    lemma_df = pd.DataFrame(lemma_counter.items(), columns=["Lemma", "Lemma Frequency"])

    merged_df = pd.concat([form_df, lemma_df], axis=1)
    IO_csv_util.df_to_csv(
        GUI_util.window,
        merged_df,
        verb_stats_file_name,
        headers=["Form", "Form Frequency", "Lemma", "Lemma Frequency"],
        index=False,
        language_encoding="utf-8",
    )

    if chartPackage != "No charts":
        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = [[0, 0]]
        count_var = 1
        outputFiles = charts_util.run_all(
            columns_to_be_plotted_yAxis,
            verb_file_name,
            outputDir,
            outputFileLabel="Verbs_Form",
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            chart_type_list=["bar"],
            chart_title="Frequency Distribution of Verbs (Form)",
            column_xAxis_label_var="Verb",
            hover_info_column_list=[],
            count_var=count_var,
            complete_sid=False,
        )  # TODO to be changed

        # run_all returns a string; must use append
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = [[0, 1]]
        count_var = 1
        outputFiles = charts_util.run_all(
            columns_to_be_plotted_yAxis,
            verb_file_name,
            outputDir,
            outputFileLabel="Verbs_Lemma",
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            chart_type_list=["bar"],
            chart_title="Frequency Distribution of Verbs (Lemma)",
            column_xAxis_label_var="Verb",
            hover_info_column_list=[],
            count_var=count_var,
            complete_sid=False,
        )  # TODO to be changed

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    return filesToOpen


def verb_tense_stats(
    inputFilename, outputDir, data, data_divided_sents, openOutputFiles, chartPackage, dataTransformation
):
    global postag_counter
    filesToOpen = []  # Store all files that are to be opened once finished

    verb_tense_list, verb_tense_stats = verb_tense_data_preparation(data)

    # output file names
    # NVA Noun Verb Analysis
    # verb_file_name = IO_files_util.generate_output_file_name(inputFilename, '', outputDir, '.csv', 'NVA', 'Verb Tense',
    # 														 'list')
    verb_tense_file_name = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "NVA", "Verb Tense"
    )

    # convert list to dataframe and save
    df = pd.DataFrame(verb_tense_list)
    df, headers = CoNLL_util.process_df_headers(df, "Verb Tense")

    IO_csv_util.df_to_csv(
        GUI_util.window, df, verb_tense_file_name, headers=headers, index=False, language_encoding="utf-8"
    )

    if chartPackage != "No charts":
        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = ["Verb Tense"]
        count_var = 1

        outputFiles = charts_util.plot(
            verb_tense_file_name,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Verb Tense Value",
            x_label="Verb tense",
            count=count_var,
            file_label="verb_tense",
            group_by=None,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # # temporary headers added, not sure why the verb_voice_list doesn't have headers
    # df = pd.read_csv(verb_file_name, header=None, encoding='utf-8', on_bad_lines='skip')
    # df.to_csv(verb_file_name,
    # 		  header=["ID", "FORM", "Lemma", "POS", "NER", "Head", "DepRel", "Deps", "Clause Tag", "Record ID", "Sentence ID", "Document ID", "Document",
    # 			  "Verb Tense"])
    #
    return filesToOpen


# calls functions that compute voice, modality, tense
def verb_stats(
    config_filename,
    inputFilename,
    outputDir,
    data,
    data_divided_sents,
    openOutputFiles,
    chartPackage,
    dataTransformation,
):
    filesToOpen = []  # Store all files that are to be opened once finished

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running VERB ANALYSES at", True, "", True, "", True
    )

    # With no verbs the sub-analyses below build 0-column DataFrames and pandas raises an opaque
    # "Length mismatch" error on process_df_headers/column assignment. Detect the empty case up
    # front (POS is at canonical position 3, tagset-normalized upstream) and skip instead of crashing.
    verb_pos_tags = {"VB", "VBD", "VBG", "VBN", "VBP", "VBZ", "MD"}
    if not any(len(tok) > 3 and tok[3] in verb_pos_tags for tok in data):
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            4000,
            "Verb analysis",
            "No verbs were found in the CoNLL table.\n\nVerb analyses were skipped.",
        )
        return filesToOpen

    outputFiles = verb_compute_frequencies(
        inputFilename, outputDir, data, data_divided_sents, openOutputFiles, chartPackage, dataTransformation
    )

    outputFiles = verb_voice_stats(
        inputFilename, outputDir, data, data_divided_sents, openOutputFiles, chartPackage, dataTransformation
    )

    if outputFiles != None:
        filesToOpen.extend(outputFiles)

    outputFiles = verb_modality_stats(
        config_filename,
        inputFilename,
        outputDir,
        data,
        data_divided_sents,
        openOutputFiles,
        chartPackage,
        dataTransformation,
    )
    if outputFiles != None:
        filesToOpen.extend(outputFiles)

    outputFiles = verb_tense_stats(
        inputFilename, outputDir, data, data_divided_sents, openOutputFiles, chartPackage, dataTransformation
    )
    if outputFiles != None:
        filesToOpen.extend(outputFiles)

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running VERB ANALYSES at", True, "", True, startTime, True
    )

    return filesToOpen


# =======================================================================================================================
# Debug use
# =======================================================================================================================
# def main():
# 	file = "C:/Users/Tony Chen/Desktop/NLP_working/Test Input/conll_chn.csv"
# 	# debug use
# 	data, header = IO_csv_util.get_csv_data(file, True)
# 	# end debug use
# 	a,b = verb_modality_data_preparation(data)

# if __name__ == "__main__":
# 	main()
