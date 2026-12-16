# The Python 3 routine was written by Jian Chen, 12.12.2018
# modified by Jian Chen (January 2019)
# modified by Jack Hester (February 2019) and Roberto Franzosi (June and December 2019)
# modified by Chen gong (December 2021)
# ALL SEARCHES OCCUR WITHIN SENTENCES.
import os
import sys

import Gephi_util
import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "CoNLL table_search_util", ["os", "tkinter", "enum", "typing"]
    )
    == False
):
    sys.exit(0)

import builtins
from enum import Enum
import tkinter.messagebox as mb

import pandas as pd

import charts_util
import CoNLL_util
import IO_csv_util
import IO_files_util
import Stanford_CoreNLP_tags_util

dict_POSTAG, dict_DEPREL = Stanford_CoreNLP_tags_util.dict_POSTAG, Stanford_CoreNLP_tags_util.dict_DEPREL

noResults = "No results found matching your search criteria for your input CoNLL file. Please, try different search criteria.\n\nTypical reasons for this warning are:\n   1.  You are searching for a Token_Word not found in the FORM or LEMMA fields (e.g., 'child' in FORM when in fact FORM contains 'children', or 'children' in LEMMA when in fact LEMMA contains 'child'; the same would be true for the verbs 'running' in LEMMA instead of 'run');\n   2. you are searching for a token that is a noun (e.g., 'children'), but you select the POS value 'VB', i.e., verb, for the POSTAG of searched token."

filesToOpen = []  # Store all files that are to be opened once finished


# Chen
def deps_index(deps):
    """
    break the deps string and return indexes

    Parameters
    ----------
    deps: a string contains all dependencies "7:conj:and|11:conj:and"

    Returns
    -------
    deps_list: all the index in the deps
    """
    if not deps or not str(deps).strip():
        return []
    deps_str = str(deps).split("|")
    deps_list = []
    for dep in deps_str:
        parts = dep.split(":")
        if parts[0].strip().isdigit():
            deps_list.append(int(parts[0]))
    return deps_list


def dependency_heads(token):
    """The indexes of a token's heads: from Deps (enhanced dependencies, e.g. "7:conj:and|11:conj:and"), which only
    Stanford CoreNLP tables have, else from Head. Stanza and spaCy tables have no Deps, so a search through Deps
    alone found no related words in them (issue #1765)."""
    heads = deps_index(token[SearchField.DEPS.value])
    if not heads:
        head = str(token[SearchField.HEAD.value]).strip()
        try:  # Stanza tables write Head as a float ("14.0")
            index = float(head)
        except ValueError:
            index = None
        if index is not None and index == int(index) and index > 0:
            heads = [int(index)]
    return heads


def id_of(token):
    """A token's ID as a number, or None for a row with no ID of its own: Stanza writes a contraction ("Let's") as a
    row, ID "(1, 2)", before its words."""
    try:
        value = float(str(token[SearchField.ID.value]).strip())
    except ValueError:
        return None
    return int(value) if value == int(value) else None


def token_with_id(sentence_CoNLL_records, index):
    """The row of the sentence whose ID is index. Rows are not looked up by position: in Stanza's tables a
    contraction's row shifts the words after it, and the search reported a word next to the one it meant (#1561)."""
    for token in sentence_CoNLL_records:
        if id_of(token) == int(index):
            return token
    return None


# Chen
def search_deps(token_id_in_sentence, sentence_CoNLL_records, searchedCoNLLField):
    """
    search into enhanced dependency column

    Parameters
    ----------
    token_id_in_sentence
    sentence
    searchedCoNLLField

    Returns
    -------
    res: a list of ((head_form, head_postag, head_deprel), index)
    """
    token = token_with_id(sentence_CoNLL_records, token_id_in_sentence)
    if token is None:
        mb.showwarning(
            title="CoNLL table error",
            message="The records in the CoNLL table appear to be out of sequence, leading to computing errors. Please, make sure that you haven't tinkered with the file sorting the data by any columns other than RecordID.\n\nSort the data by RecordID (col. 9) and try again.",
        )
        # sys.exit(0)
        return []
    res = []
    deps_list = dependency_heads(token)
    for index in deps_list:
        head = token_with_id(sentence_CoNLL_records, index) if index != 0 else None
        if head is not None and head is not token:
            if searchedCoNLLField == "FORM":
                head_form = head[SearchField.FORM.value]  # form
            else:
                head_form = head[SearchField.LEMMA.value]  # lemma
            head_postag = head[SearchField.POSTAG.value]  # postag
            head_deprel = head[SearchField.DEPREL.value]  # deprel
            res.append(((head_form, head_postag, head_deprel), index))

    return res


# Chen
def search_governors(sentence_CoNLL_records, searchedCoNLLField, target, target_index_list):
    """
    find all words whose head is the target word

    Parameters
    ----------
    sentence
    searchedCoNLLField
    target
    target_index_list: a list of index, containing all target word

    Returns
    -------

    res [(('ate', 'VBD', 'conj:and'), 17))]
    """

    res = []
    for token in sentence_CoNLL_records:
        if token[SearchField.FORM.value] == target or token[SearchField.LEMMA.value] == target:  # skip the target word
            continue

        deps_list = dependency_heads(token)
        for index in deps_list:
            if index in target_index_list:
                target_index = index
                governor_index = token[SearchField.ID.value]
                governor_word = token[SearchField.FORM.value]
                res.append((governor_index, governor_word, target_index))
    return res


# return all indices of the input word

"""

1. return the list of tokens related to the keyword

2. filter out all the co-occuring words with undesired postag, deprel

"""

"""
The 11 indexed items are created in the function search_CoNLL_table:
    item[0] form/lemma, item[1] postag, item[2] deprel, item[3] is_head, item[4] Document_ID, 
    item[5] Sentence_ID, item[6] Document, item[7] whole_sent, 
    item[8] keyword[1]/SEARCHED TOKEN, 
    item[9] keyword[3]/SEARCHED TOKEN POSTAG, 
    item[10] keyword[6]/'SEARCHED TOKEN DEPREL'))
"""


# Chen
def filter_list_by_POStag(keyword_list, kw_desired_postag="*"):
    if kw_desired_postag == "*":
        keyword_list = keyword_list
    elif kw_desired_postag == "NN*":
        keyword_list = [
            keyword for keyword in keyword_list if keyword[SearchField.POSTAG.value] in ["NN", "NNS", "NNP", "NNPS"]
        ]
    elif kw_desired_postag == "JJ*":
        keyword_list = [
            keyword for keyword in keyword_list if keyword[SearchField.POSTAG.value] in ["JJ", "JJR", "JJS"]
        ]
    elif kw_desired_postag == "RB*":
        keyword_list = [
            keyword
            for keyword in keyword_list
            if keyword[SearchField.POSTAG.value]
            in [
                "RB",
                "RBR",
                "RBS",
            ]
        ]
    elif kw_desired_postag == "VB*":
        keyword_list = [
            keyword
            for keyword in keyword_list
            if keyword[SearchField.POSTAG.value] in ["VB", "VBN", "VBG", "VBZ", "VBP", "VBD"]
        ]
    else:
        keyword_list = [keyword for keyword in keyword_list if keyword[SearchField.POSTAG.value] == kw_desired_postag]

    return keyword_list


# Chen
# the old Stanford dependency labels the DEPREL menus listed, and the Universal Dependencies labels CoreNLP, Stanza
#   and spaCy write in the CoNLL table (#1561)
_UD_DEPREL = {"auxpass": "aux:pass", "nsubjpass": "nsubj:pass", "csubjpass": "csubj:pass", "dobj": "obj"}


def ud_deprel(label):
    """The label as the CoNLL table has it: 'auxpass' is 'aux:pass' there, and a search for it found nothing."""
    return _UD_DEPREL.get(label) or label


def same_deprel(table_label, wanted):
    """True when a table's DepRel is the label searched for, whichever parser wrote it: spaCy writes the old Stanford
    labels ('auxpass', 'ROOT'), CoreNLP and Stanza Universal Dependencies ('aux:pass', 'root'), so a search for
    passive auxiliaries found nothing in spaCy's tables (#1561)."""
    return ud_deprel(str(table_label)).lower() == ud_deprel(str(wanted)).lower()


def filter_list_by_deprel(keyword_list, kw_desired_deprel="*"):
    if kw_desired_deprel == "*":
        keyword_list = keyword_list
    else:
        keyword_list = [
            keyword for keyword in keyword_list if same_deprel(keyword[SearchField.DEPREL.value], kw_desired_deprel)
        ]
    return keyword_list


# Chen
def filter_output_list(list_queried, header, related_token_DEPREL="*", Sentence_ID="*", related_token_POSTAG="*"):
    """
    filter the output list by related_token_DEPREL, Sentence_ID, and related_token_POSTAG
    Parameters
    ----------
    list_queried : [('the', 'DT', 'det', 2, '1', '1', file_path, whole_sentence, 'pig', 'NN', 'obj')]
    related_token_DEPREL
    Sentence_ID
    related_token_POSTAG

    Returns
    -------
    deprel_list_queried: a list of filtered output [('the', 'DT', 'det', 2, '1', '1', file_path, whole_sentence, 'pig', 'NN', 'obj')]
    """
    # filter the output list
    # print ("related_token_POSTAG " + related_token_POSTAG)
    if related_token_POSTAG == "*" and related_token_DEPREL == "*" and Sentence_ID == "*":
        return list_queried
    if "*" not in related_token_POSTAG:
        # postag_list_queried = list(filter(lambda tok: tok[1] == related_token_POSTAG, list_queried))
        postag_list_queried = list(filter(lambda tok: tok[6] == related_token_POSTAG, list_queried))
    elif related_token_POSTAG == "NN*":
        postag_list_queried = [token for token in list_queried if token[6] in ["NN", "NNS", "NNP", "NNPS"]]
    elif related_token_POSTAG == "JJ*":
        postag_list_queried = [token for token in list_queried if token[6] in ["JJ", "JJR", "JJS"]]
    elif related_token_POSTAG == "RB*":
        postag_list_queried = [token for token in list_queried if token[6] in ["RB", "RBR", "RBS"]]
    # postag_list_queried = list(filter(lambda tok:tok[1] in ['RB','RBR','RBS'],list_queried))
    elif related_token_POSTAG == "VB*":
        postag_list_queried = [token for token in list_queried if token[6] in ["VB", "VBN", "VBG", "VBZ", "VBP", "VBD"]]
    # postag_list_queried = list(filter(lambda tok:tok[1] in ['VB','VBN','VBG','VBZ','VBP','VBD'],list_queried))
    else:
        postag_list_queried = list_queried
    if "*" not in related_token_DEPREL:
        deprel_list_queried = list(filter(lambda tok: same_deprel(tok[7], related_token_DEPREL), postag_list_queried))
    else:
        deprel_list_queried = postag_list_queried
    # re-insert the header filtered out
    deprel_list_queried.insert(0, header)
    return deprel_list_queried


# Chen
# sentence_CoNLL_records is a list of all the CoNLL table records for a given sentence
def search_in_sentence(
    searched_token, sentence_CoNLL_records, __field__="FORM", kw_desired_postag="*", kw_desired_deprel="*"
):
    """
    Search related words in the input sentence_CoNLL_records

    Parameters
    ----------
    searched_token: "wolf"
    sentence_CoNLL_records: a list of all CoNLL table records for a given sentence
    __field__: SearchField , "FORM" "LEMMA"
    kw_desired_postag: postag for searched word
    kw_desired_deprel: postage for related word

    Returns
    -------
    list_indices_related_word: a list of (related word's index, is_head, target word token)
    """
    keyword_list = []
    list_indices_related_word = []
    # compare term: form or lemma
    if __field__ == "FORM":
        compare_term = 1  # field position of FORM in CoNLL
    else:
        compare_term = 2  # field position of LEMMA in CoNLL

    if searched_token == "*":
        keyword_list = sentence_CoNLL_records
        # in each sentence, obtain the keyword tokens
        keyword_list = filter_list_by_POStag(keyword_list, kw_desired_postag)
    else:
        # if desired form is not *, need to search governor word
        keyword_list = [keyword for keyword in sentence_CoNLL_records if keyword[compare_term] == searched_token]

    if len(keyword_list) == 0:
        return list_indices_related_word

    keyword_list = filter_list_by_POStag(keyword_list, kw_desired_postag)
    # the GUI's 'DEPREL of searched token' arrives here; it was never applied, so every DepRel was returned
    keyword_list = filter_list_by_deprel(keyword_list, kw_desired_deprel)
    keyword_index_list = [id_of(word) for word in keyword_list]
    targets_governors = search_governors(sentence_CoNLL_records, __field__, searched_token, keyword_index_list)

    for governor in targets_governors:
        # Return form of search governors: [(governor_index, governor_word, target_index)]
        list_indices_related_word.append((governor[0], 2, token_with_id(sentence_CoNLL_records, governor[2])))

    for keyword in keyword_list:
        token_id = keyword[0]
        # search head
        # head, head_num = search_head(token_id, sentence, __field__)
        # search deps
        head_list = search_deps(token_id, sentence_CoNLL_records, __field__)
        if len(head_list) != 0:
            for head in head_list:
                list_indices_related_word.append((head[1], 1, keyword))

    return list_indices_related_word


class SearchType(Enum):
    match = 1
    starts_with = 2
    ends_with = 3
    contains = 4

    # Returns a list of types
    @staticmethod
    def list():
        return list(map(lambda c: c.name, SearchType))

    def satisfies(self, word: builtins.list[str], index, searched_term):
        return (
            (self.value == 1 and word[index] == searched_term)
            or (self.value == 2 and word[index].startswith(searched_term))
            or (self.value == 3 and word[index].endswith(searched_term))
            or (self.value == 4 and searched_term in word[index])
        )


class SearchField(Enum):
    ID = 0
    FORM = 1
    LEMMA = 2
    POSTAG = 3
    NER = 4
    HEAD = 5
    DEPREL = 6
    DEPS = 7
    CLAUSAL_TAG = 8
    RECORD_ID = 9
    Sentence_ID = 10
    Document_ID = 11
    DOCUMENT = 12

    def get_index(self) -> int:
        return self.value

    # Returns a list of Fields
    @staticmethod
    def list():
        return list(map(lambda c: c.name, SearchField))


class CoNLLFilter:
    searched_term: str
    search_type: SearchType
    search_field: SearchField
    should_be_false: bool = False
    is_and: bool


# Chen


def query_sentence(
    form_of_token, sentence_record, _field_="FORM", _tok_postag_="*", _tok_deprel_="*", *, whole_sent=""
):
    """The output rows of one sentence: each searched token with each word related to it (its heads and the words
    that depend on it), as (searched word, its ID, POS, DepRel, related word, its ID, POS, DepRel, 1 for a head and
    2 for a dependent, Sentence ID, sentence, Document ID, Document)."""
    compare_term = 1 if _field_ == "FORM" else 2
    rows = []
    list_word_indices = search_in_sentence(form_of_token, sentence_record, _field_, _tok_postag_, _tok_deprel_)
    for node in list_word_indices:
        co_token_ID = node[0]
        is_head = node[1]
        keyword = node[2]
        searched_token_ID = keyword[0]
        row = token_with_id(sentence_record, co_token_ID)
        if row is None:
            continue
        tok_form = row[compare_term]
        tok_postag = row[3]
        tok_deprel = row[6]
        tok_Sentence_ID = row[10]
        tok_Document_ID = row[11]
        if "hyperlink" not in row[12]:
            tok_Document = IO_csv_util.dressFilenameForCSVHyperlink(row[12])
        else:
            tok_Document = row[12]
        searched_keyword = keyword[compare_term]
        rows.append(
            (
                searched_keyword,
                searched_token_ID,
                keyword[3],
                keyword[6],
                tok_form,
                co_token_ID,
                tok_postag,
                tok_deprel,
                is_head,
                tok_Sentence_ID,
                whole_sent,
                tok_Document_ID,
                tok_Document,
            )
        )
    return rows


def search_CoNLL_table(
    inputFilename,
    outputDir,
    config_filename,
    chartPackage,
    dataTransformation,
    CoNLL_records,
    form_of_token,
    _field_="FORM",
    related_token_POSTAG="*",
    related_token_DEPREL="*",
    Sentence_ID="*",
    _tok_postag_="*",
    _tok_deprel_="*",
):

    filesToOpen = []  # Store all files that are to be opened once finished

    # create a subdirectory of the output directory
    outputDir = IO_files_util.make_output_subdirectory(inputFilename, "", outputDir, label="CoNLL_search", silent=True)
    if outputDir == "":
        return outputDir, filesToOpen

    if _field_ == "FORM":
        compare_term = 1  # field position of FORM in CoNLL
    else:
        compare_term = 2  # field position of LEMMA in CoNLL

    header = [
        "Searched Token_Word",
        "ID of Searched Token_Word",
        "POS Tag of Searched Token_Word",
        "DepRel of Searched Token_Word",
        "Co-occurring Token_Word",
        " ID of Co-occurring Token_Word",
        "POS Tag of Co-occurring Token_Word",
        "DepRel of Co-occurring Token_Word",
        "Head ID",
        "Sentence ID",
        "Sentence",
        "Document ID",
        "Document",
    ]
    list_queried = []
    deprel_list_queried = []
    # record is a list of all the CoNLL table records for a given sentence
    for sentence_record in CoNLL_records:
        if len(sentence_record) == 0:
            continue
        # obtain the full sentence
        # left strip punctuation (remove blank BEFORE) !,.:;?@`/)
        remove_blank_left = ",.:;!?@`/)}]"
        # right strip punctuation (remove blank AFTER) "#$%'(/<=>[\\]^_`{|}~"
        # string.punctuation "!"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
        remove_blank_right = "\"#$%&'*+-/<=@[\\^_`({["
        # left out |
        whole_sent = ""
        # record is a double list, one list for each sentence
        # token is a list for each sentence
        for token in sentence_record:
            # the sentence should always consist of FORM values, i.e., compare_term=1
            if token[compare_term] in remove_blank_left:
                whole_sent = whole_sent.rstrip() + token[1] + " "
            elif token[compare_term] in remove_blank_right:
                whole_sent = whole_sent.lstrip() + token[1]
            else:
                # the sentence should always consist of FORM values, i.e., compare_term=1
                whole_sent += token[1] + " "
        whole_sent = whole_sent.strip()
        list_queried += query_sentence(
            form_of_token, sentence_record, _field_, _tok_postag_, _tok_deprel_, whole_sent=whole_sent
        )
    list_queried.insert(0, header)

    # filter the output list
    deprel_list_queried = filter_output_list(
        list_queried, header, related_token_DEPREL, Sentence_ID, related_token_POSTAG
    )

    if len(deprel_list_queried) == 0:
        mb.showwarning(title="Empty query results", message=noResults)
        return outputDir, filesToOpen

    if form_of_token == "*":
        srcField_kw = "astrsk"
    else:
        srcField_kw = form_of_token

    if len(deprel_list_queried) == 1:  # only headers, list empty
        mb.showwarning(title="Empty query results", message=noResults)
        return outputDir, filesToOpen

    # outputFilename = IO_files_util.generate_output_file_name(inputFilename, '', outputDir, '.csv',
    #                                                            '', srcField_kw, _field_)
    outputFilename = IO_files_util.generate_output_file_name(inputFilename, "", outputDir, ".csv", "search")

    # convert list to dataframe and save
    df = pd.DataFrame(deprel_list_queried)
    # headers=['list_queried, related_token_DEPREL, Sentence_ID, related_token_POSTAG']
    # header = ["Searched Token_Word", "ID of Searched Token_Word", "POS Tag of Searched Token_Word", "DepRel of Searched Token_Word" , "Co-occurring Token_Word", " ID of Co-occurring Token_Word", "POS Tag of Co-occurring Token_Word", "DepRel of Co-occurring Token_Word", "Head ID", "Sentence ID", "Sentence", "Document ID", "Document"]
    IO_csv_util.df_to_csv(GUI_util.window, df, outputFilename, headers=None, index=False, language_encoding="utf-8")

    filesToOpen.append(outputFilename)

    """
    The 15 indexed items are created in the function query_the_table:
        item[0] form/lemma, item[1] postag, item[2] deprel, item[3] is_head, item[4] Document_ID, 
        item[5] Sentence_ID, item[6] Document, item[7] whole_sent, 
        item[8] keyword[1]/SEARCHED TOKEN, 
        item[9] keyword[3]/SEARCHED TOKEN POSTAG, 
        item[10] keyword[6]/'SEARCHED TOKEN DEPREL'))
    """
    if chartPackage != "No charts":
        count_var = 1

        columns_to_be_plotted_xAxis = ["Searched Token_Word"]
        columns_to_be_plotted_yAxis = ["Searched Token_Word"]
        outputFiles = charts_util.plot(
            outputFilename,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Searched " + related_token_POSTAG + " words/tokens",
            x_label="" + ' Searched words for the word "' + form_of_token + '"',
            count=count_var,
            file_label="srchd_word",
        )  # 'Concreteness Statistics')
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        columns_to_be_plotted_xAxis = ["POS Tag of Searched Token_Word"]
        columns_to_be_plotted_yAxis = ["POS Tag of Searched Token_Word"]
        outputFiles = charts_util.plot(
            outputFilename,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of ' + _tok_postag_ + ' POS Tag of Searched Token_Word",
            x_label=_tok_postag_ + ' POS Tag for the word "' + form_of_token + '"',
            count=count_var,
            group_by=None,
        )  # 'Concreteness Statistics')
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

            columns_to_be_plotted_xAxis = ["DepRel of Searched Token_Word"]
            columns_to_be_plotted_yAxis = ["DepRel of Searched Token_Word"]
            # @@@
            outputFiles = charts_util.plot(
                outputFilename,
                outputDir,
                columns=columns_to_be_plotted_yAxis,
                title="Frequency Distribution of " + _tok_deprel_ + " DepRel of Searched Token_Word",
                x_label=_tok_deprel_ + ' DepRel Tag for the word "' + form_of_token + '"',
                count=count_var,
                group_by=None,
            )  # 'Concreteness Statistics')
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        columns_to_be_plotted_xAxis = ["Co-occurring Token_Word"]
        columns_to_be_plotted_yAxis = ["Co-occurring Token_Word"]
        outputFiles = charts_util.plot(
            outputFilename,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Co-occurring " + related_token_POSTAG + " words/tokens",
            x_label=related_token_POSTAG + ' Co-occurring words for the word "' + form_of_token + '"',
            count=count_var,
            file_label="coOcc_word",
            group_by=None,
        )  # 'Concreteness Statistics')
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        columns_to_be_plotted_xAxis = ["POS Tag of Co-occurring Token_Word"]
        columns_to_be_plotted_yAxis = ["POS Tag of Co-occurring Token_Word"]
        outputFiles = charts_util.plot(
            outputFilename,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Co-occurring " + related_token_POSTAG + " POS Tags",
            x_label=related_token_POSTAG + ' POS Tag co-occurring with the word "' + form_of_token + '"',
            count=count_var,
            file_label="search_CoOc_POS",
            group_by=None,
        )  # 'Concreteness Statistics')
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        columns_to_be_plotted_xAxis = ["DepRel of Co-occurring Token_Word"]
        columns_to_be_plotted_yAxis = ["DepRel of Co-occurring Token_Word"]

        outputFiles = charts_util.plot(
            outputFilename,
            outputDir,
            columns=columns_to_be_plotted_yAxis,
            title="Frequency Distribution of Co-occurring " + related_token_DEPREL + " DepRel Tags",
            x_label=related_token_DEPREL + ' DepRel Tag co-occurring with the word "' + form_of_token + '"',
            count=count_var,
            file_label="search_CoOc_DepRel",
            group_by=None,
        )  # 'Concreteness Statistics')
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        # Gephi network graphs _________________________________________________

        fileBase = os.path.basename(outputFilename)[0:-4]
        outputFiles = Gephi_util.create_gexf(
            GUI_util.window,
            fileBase,
            outputDir,
            outputFilename,
            "Searched Token_Word",
            "POS Tag of Searched Token_Word",
            "Co-occurring Token_Word",
            "Sentence ID",
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)
        # the same network in the browser, no Gephi needed (#566)
        filesToOpen.extend(
            charts_util.network_graph_visjs(
                outputFilename,
                outputDir,
                "Searched Token_Word",
                "POS Tag of Searched Token_Word",
                "Co-occurring Token_Word",
                gexf=False,
            )
        )

        # wordclouds graphs _________________________________________________

        # display only the searched Token_Word'
        import wordclouds_util

        # run with all default values;
        prefer_horizontal = 0.9
        lowercase = False
        use_contour_only = False
        collocation = False
        transformed_image_mask = []
        max_words = 200
        doNotListIndividualFiles = False
        stopwords = ""
        column_name = "Searched Token_Word"
        textToProcess = IO_csv_util.get_csv_field_values(
            outputFilename, column_name, uniqueValues=False, returnList=False
        )
        # print("\n",textToProcess)
        wordcloud_title = "Wordcloud for CoNLL table searched words"
        outputFiles = wordclouds_util.display_wordCloud(
            outputFilename,
            "",
            outputDir,
            textToProcess,
            doNotListIndividualFiles,
            transformed_image_mask,
            stopwords,
            collocation,
            wordcloud_title,
            prefer_horizontal,
            bg_image=None,
            bg_image_flag=True,
            font=None,
            max_words=100,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):  # always for wordclouds
                newName = outputFiles.replace(".png", "_serchd_Words.png")
                os.rename(outputFiles, newName)
                filesToOpen.append(newName)
            else:
                filesToOpen.extend(outputFiles)

        # display only the Co-occurring Token_Word'
        # run with all default values;
        prefer_horizontal = 0.9
        lowercase = False
        use_contour_only = False
        collocation = False
        transformed_image_mask = []
        max_words = 200
        doNotListIndividualFiles = False
        stopwords = ""
        column_name = "Co-occurring Token_Word"
        textToProcess = IO_csv_util.get_csv_field_values(
            outputFilename, column_name, uniqueValues=False, returnList=False
        )
        # print("\n",textToProcess)
        wordcloud_title = "Wordcloud for CoNLL table co-occurring words"
        outputFiles = wordclouds_util.display_wordCloud(
            outputFilename,
            "",
            outputDir,
            textToProcess,
            doNotListIndividualFiles,
            transformed_image_mask,
            stopwords,
            collocation,
            wordcloud_title,
            prefer_horizontal,
            bg_image=None,
            bg_image_flag=True,
            font=None,
            max_words=100,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):  # always for wordclouds
                newName = outputFiles.replace(".png", "_coOcc_Words.png")
                os.rename(outputFiles, newName)
                filesToOpen.append(newName)
            else:
                filesToOpen.extend(outputFiles)

        # display BOTH Searched Token_Word in RED and Co-occurring Token_Word in BLUE

        csvField_color_list = ["Searched Token_Word", "(255, 0, 0)", "|", "Co-occurring Token_Word", "(0, 0, 255)", "|"]
        openOutputFiles = False
        img = None
        wordcloud_title = "Wordcloud for CoNLL table searched and co-occurring words"  # red & blue
        outputFiles = wordclouds_util.processCsvColumns(
            outputFilename,
            "",
            outputDir,
            openOutputFiles,
            csvField_color_list,
            doNotListIndividualFiles,
            max_words,
            lowercase,
            collocation,
            wordcloud_title,
            prefer_horizontal=prefer_horizontal,
            bg_image=img,
            bg_image_flag=use_contour_only,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):  # always an str for wordclouds
                newName = outputFiles.replace(".png", "_Search_coOcc_Words.png")
                os.rename(outputFiles, newName)
                filesToOpen.append(newName)
            else:
                filesToOpen.extend(outputFiles)

    return outputDir, filesToOpen


# %%

"""

Print all the output.

"""


# %%

"""

put all the output in a csv file.

"""

"""
The 11 indexed items are created in the function search_CoNLL_table:

            #item[8] keyword[1]/SEARCHED TOKEN 
            #item[9] keyword[3]/SEARCHED TOKEN POSTAG, 
            #item[10] keyword[6]/'SEARCHED TOKEN DEPREL')
            list_queried.append((tok_form,tok_postag,tok_deprel,is_head,str(tok_Document_ID)[:-2],
                tok_Sentence_ID,tok_Document,
                whole_sent,keyword[1],keyword[3],keyword[6]))

    item[0] form/lemma
    item[1] postag
    item[2] deprel
    item[3] is_head
    item[4] Document_ID 
    item[5] Sentence_ID
    item[6] Document
    item[7] whole_sent 
    item[8] keyword[1]/SEARCHED TOKEN 
    item[9] keyword[3]/SEARCHED TOKEN POSTAG 
    item[10] keyword[6]/'SEARCHED TOKEN DEPREL'
"""


def output_list(list_queried, searchedCoNLLField, documentId_position):
    if len(list_queried) != 0:
        # to the 11 fields 4 postag and deprel descriptions are headed
        output_list = [
            [
                "SEARCHED TOKEN (" + searchedCoNLLField + ")",
                "SEARCHED TOKEN POSTAG",
                "SEARCHED TOKEN POSTAG-DESCRIPTION",
                "SEARCHED TOKEN DEPREL",
                "SEARCHED TOKEN DEPREL-DESCRIPTION",
                "Co-occurring token (" + searchedCoNLLField + ")",
                "Co-occurring token POSTAG",
                "Co-occurring token POSTAG-DESCRIPTION",
                "Co-occurring token DEPREL",
                "Co-occurring token DEPREL-DESCRIPTION",
                "is_HEAD",
                "Sentence ID",
                "Sentence",
                "Document ID",
                "Document",
            ]
        ]
        for item in list_queried:
            output_list.append(
                [
                    item[8],
                    item[9],
                    CoNLL_util.find_full_postag(item[8], item[9]),
                    item[10],
                    CoNLL_util.find_full_deprel(item[8], item[10]),
                    item[0],
                    item[1],
                    CoNLL_util.find_full_postag(item[0], item[1]),
                    item[2],
                    CoNLL_util.find_full_deprel(item[0], item[2]),
                    item[3],
                    item[5],
                    item[7],
                    item[4],
                    item[6],
                ]
            )
    return output_list


# %%

"""
def check_searchField(*args):
    select_output_file_button.configure(state='active')
    if searchField_kw.get()!='':
        outputfile=IO_util.generate_output_file_name(inputFilename.get(),'.csv',"QC",searchField_kw.get() + "_" + searchedCoNLLField.get())
        outputFilename.set(outputfile)
        setup_IO_configArray(window,input_output_options)
searchField_kw.trace_add("write", check_searchField)

def check_searchedCoNLLField(*args):
    outputfile=IO_util.generate_output_file_name(inputFilename.get(),'.csv',"QC",searchField_kw.get() + "_" + searchedCoNLLField.get())
    outputFilename.set(outputfile)
    setup_IO_configArray(window,input_output_options)
searchedCoNLLField.trace_add("write",check_searchedCoNLLField)
"""
