import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(GUI_util.window, "CoNLL table_analyzer", ["os", "tkinter", "pandas"])
    == False
):
    sys.exit(0)

import os
import tkinter as tk
from tkinter import ttk
import tkinter.messagebox as mb

import CoNLL_util
import csv_words_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_csv_util
import IO_files_util
import IO_user_interface_util
import run_script_util
import Stanford_CoreNLP_tags_util

# from data_manager_main import extract_from_csv

# more imports (e.g., import CoNLL_clause_analysis_util) are called below under separate if statements

# RUN section ______________________________________________________________________________________________________________________________________________________


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
CHARACTER_NETWORK = "Character network (characters named in the same sentence)"
QUOTE_ATTRIBUTION = "Quote attribution (who says what)"


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import CoNLL_k_sentences_util
    import CoNLL_table_search_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    searchedCoNLLField = searchedCoNLLField_var.get()
    searchField_kw = searchField_kw_var.get()
    postag = postag_var.get()
    deprel = deprel_var.get()
    co_postag = co_postag_var.get()
    co_deprel = co_deprel_var.get()
    # the menus show "All analyses" and "Any" (1.6.58) where they showed *, which run() still reads
    basic = "*" if all_analyses.get() == ALL_ANALYSES else all_analyses.get()
    postag, deprel, co_postag, co_deprel = (
        "*" if tag in (ANY_TAG, "") else tag for tag in (postag, deprel, co_postag, co_deprel)
    )
    # IntVar.get() raises if the entry was cleared or holds a non-integer; fall back to the 2/2 default
    try:
        Begin_K_sent_var = globals()["Begin_K_sent_var"].get()
    except Exception:
        Begin_K_sent_var = 2
    try:
        End_K_sent_var = globals()["End_K_sent_var"].get()
    except Exception:
        End_K_sent_var = 2

    # 'Run the default parser' option: this analyzer needs a CoNLL table; if the user has none, open the
    # Parsers/Annotators GUI, which parses the corpus and reopens the analyzer with the fresh CoNLL. We do NOT
    # close this window: if the parse stalls/fails the user still has the analyzer (a fresh one opens on success;
    # the empty one can simply be closed). Checked first so it works even when no valid CoNLL is loaded.
    if run_parser_var.get():
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            5000,
            "Running the parser",
            "The Parsers/Annotators GUI is opening in a separate window. Run it there; when it finishes a NEW "
            "CoNLL Table Analyzer will open with the parsed CoNLL table. You can then close THIS (empty) window.",
            True,
            "",
            True,
        )
        run_script_util.run_script_detached("parsers_annotators_main.py", "open_analyzer")
        return

    global recordID_position, documentId_position, data, all_CoNLL_records
    recordID_position = 9  # NEW CoNLL_U
    documentId_position = 11  # NEW CoNLL_U

    noResults = "No results found matching your search criteria for your input CoNLL file. Please, try different search criteria.\n\nTypical reasons for this warning are:\n   1.  You are searching for a token/word not found in the FORM or LEMMA fields (e.g., 'child' in FORM when in fact FORM contains 'children', or 'children' in LEMMA when in fact LEMMA contains 'child'; the same would be true for the verbs 'running' in LEMMA instead of 'run');\n   2. you are searching for a token that is a noun (e.g., 'children'), but you select the POS value 'VB', i.e., verb, for the POSTAG of searched token."
    config_filename = GUI_util.config_filename_selected_config.get()
    filesToOpen = []  # Store all files that are to be opened once finished
    outputFiles = []

    if (
        extra_GUIs_var.get() == False
        and all_analyses_var.get() == False
        and advanced_analyses_var.get() == False
        and search_token_var.get() == False
        and WordNet_var.get() == False
        and compute_sentence_var.get() == False
        and k_sentences_var.get() == False
    ):
        mb.showwarning(
            title="No option selected",
            message="No option has been selected.\n\nPlease, select an option by ticking a checkbox and try again.",
        )
        return

    # if extra_GUIs_var.get():
    #     if 'Data manipulation' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("data_manipulation_main.py")
    #     elif 'Style' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("style_analysis_main.py")
    #     if 'Ngrams searches' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("NGrams_CoOccurrences_main.py")
    #     if 'Word searches' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("file_search_byWord_main.py")
    #     if 'Wordnet' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("semantic_aggregation_main.py")

    # Ngrams searches & VIEWER','Word searches

    if search_token_var.get() and "e.g.: father" in searchField_kw:
        mb.showwarning(
            title="Search error",
            message="The 'Searched token' field must be different from 'e.g.: father'. Please, enter a CoNLL table token/word and try again.",
        )
        return

    if not CoNLL_util.check_CoNLL(inputFilename):
        return

    withHeader = True
    # TODO Chen we are reading inputFilename twice, once here then again as a dataframe
    data, header = IO_csv_util.get_csv_data(inputFilename, withHeader)
    if len(data) == 0:
        return
    # Detect source package and normalize columns to canonical (CoreNLP) order
    # so all downstream positional indexing works regardless of package
    source_package = CoNLL_util.detect_CoNLL_package(header)
    # the table as read, before normalization drops the columns that are not canonical (Multi-Word Expression)
    raw_header, raw_data = list(header), data
    # normalize_to_canonical also maps Universal POS (Stanza/spaCy) -> Penn tags, so every parser's
    # table works with the Penn-based analyses below.
    header, data = CoNLL_util.normalize_to_canonical(header, data)

    all_CoNLL_records = CoNLL_util.CoNLL_record_division(data)
    if all_CoNLL_records == None:
        return
    if len(all_CoNLL_records) == 0:
        return

    # ANALYSES -----------------------------------------------------------------------------------

    # capture the ORIGINAL output dir before the Basic branch reassigns outputDir to its subdirs.
    # Defined unconditionally so Advanced-analyses-alone (which bases its dir on outputDirSV) does not
    # hit UnboundLocalError when the Basic branch is skipped.
    outputDirSV = outputDir

    if all_analyses_var.get():
        # # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
        # outputDir_temp = IO_files_util.make_output_subdirectory(inputFilename, '', outputDir, label='CoNLL_analyses',
        #                                                    silent=True)
        # if outputDir_temp == '':
        #     return
        #
        # outputDir=outputDir_temp
        #
        if basic == "*":
            label = "All CoNLL table analyses"
        else:
            label = basic
        startTime = IO_user_interface_util.timed_alert(
            GUI_util.window,
            2000,
            "Analysis start",
            "Started running CoNLL table " + label + " analyses at",
            True,
            "",
            True,
            "",
            False,
        )

        outputDirSV = outputDir

        if basic == "*" or basic == "Clause analysis":
            # Check if Clause Tag column has actual data (not all empty)
            clause_tag_idx = header.index("Clause Tag") if "Clause Tag" in header else -1
            has_clause_tags = False
            if clause_tag_idx >= 0:
                has_clause_tags = any(row[clause_tag_idx].strip() != "" for row in data if clause_tag_idx < len(row))
            if not has_clause_tags:
                if basic == "Clause analysis":
                    mb.showwarning(
                        title="Input file error",
                        message="The clause analysis algorithm requires a CoNLL table with clause tags (generated by the Stanford CoreNLP PCFG parser or Stanza constituency parser).\n\nNo clause tags found in this CoNLL table.\n\nSkipping clause analysis.",
                    )
                    print("Clause analysis skipped: no clause tags in CoNLL table (source: " + source_package + ").")
                else:
                    print("Clause analysis skipped: no clause tags in CoNLL table (source: " + source_package + ").")
            else:
                # create a subdirectory of the output directory
                outputDir_temp = IO_files_util.make_output_subdirectory(
                    inputFilename, "", outputDir, label="CoNLL_clause", silent=True
                )
                if outputDir_temp == "":
                    return
                outputDir = outputDir_temp

                if "CoNLL" in inputFilename and "_nn_" in inputFilename:
                    if basic == "Clause analysis":
                        mb.showwarning(
                            title="Input file error",
                            message="The clause analysis algorithm expects in input a CoNLL table generated by the Stanford CoreNLP PCFG parser, rather than the nn, neural network parser.\n\nOnly the PCFG parser exports clause tags.\n\nPlease check your input file and try again.",
                        )
                        print(
                            "The CLAUSE analysis algorithm expects in input a CoNLL table generated by the Stanford CoreNLP PCFG parser, rather than the nn, neural network parser. Only the PCFG parser exports clause tags. Please check your input file and try again."
                        )
                if "CoNLL" in inputFilename and "_nn_" not in inputFilename:
                    import CoNLL_clause_analysis_util

                    outputFiles = CoNLL_clause_analysis_util.clause_stats(
                        inputFilename,
                        "",
                        outputDir,
                        data,
                        all_CoNLL_records,
                        openOutputFiles,
                        chartPackage,
                        dataTransformation,
                    )
                    if outputFiles != None:
                        filesToOpen.extend(outputFiles)

        if basic == "*" or basic == "Noun analysis":
            # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
            outputDir_temp = IO_files_util.make_output_subdirectory(
                inputFilename, "", outputDirSV, label="CoNLL_noun", silent=True
            )
            if outputDir_temp == "":
                return
            outputDir = outputDir_temp
            import CoNLL_noun_analysis_util

            outputFiles = CoNLL_noun_analysis_util.noun_stats(
                inputFilename, outputDir, data, all_CoNLL_records, openOutputFiles, chartPackage, dataTransformation
            )
            if outputFiles != None:
                filesToOpen.extend(outputFiles)

        if basic == "*" or basic == "Adjective analysis":
            # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
            outputDir_temp = IO_files_util.make_output_subdirectory(
                inputFilename, "", outputDirSV, label="CoNLL_adjective", silent=True
            )
            if outputDir_temp == "":
                return
            outputDir = outputDir_temp
            import CoNLL_adjective_analysis_util

            outputFiles = CoNLL_adjective_analysis_util.adjective_stats(
                inputFilename, outputDir, data, all_CoNLL_records, openOutputFiles, chartPackage, dataTransformation
            )
            if outputFiles != None:
                filesToOpen.extend(outputFiles)

        if basic == "*" or basic == "Content/Function ratio analysis":
            # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
            outputDir_temp = IO_files_util.make_output_subdirectory(
                inputFilename, "", outputDirSV, label="CoNLL_ratio", silent=True
            )
            if outputDir_temp == "":
                return
            outputDir = outputDir_temp
            import CoNLL_ratio_analysis_util

            outputFiles = CoNLL_ratio_analysis_util.compute_word_class_frequencies(
                inputFilename, outputDir, data, all_CoNLL_records, openOutputFiles, chartPackage, dataTransformation
            )
            if outputFiles != None:
                filesToOpen.extend(outputFiles)

        if basic == "*" or basic == "NER and DepRel analysis":
            # named entities (whole: New York) and dependency relations from the table, any parser (#1479, #816)
            outputDir_temp = IO_files_util.make_output_subdirectory(
                inputFilename, "", outputDirSV, label="CoNLL_NER_DepRel", silent=True
            )
            if outputDir_temp == "":
                return
            outputDir = outputDir_temp
            import CoNLL_NER_DepRel_analysis_util

            outputFiles = CoNLL_NER_DepRel_analysis_util.NER_DepRel_stats(
                inputFilename, outputDir, raw_header, raw_data, openOutputFiles, chartPackage, dataTransformation
            )
            filesToOpen.extend(outputFiles)

        if basic == "*" or basic == "Adverb analysis":
            # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
            outputDir_temp = IO_files_util.make_output_subdirectory(
                inputFilename, "", outputDirSV, label="CoNLL_adverb", silent=True
            )
            if outputDir_temp == "":
                return
            outputDir = outputDir_temp
            import CoNLL_adverb_analysis_util

            outputFiles = CoNLL_adverb_analysis_util.adverb_stats(
                inputFilename, outputDir, data, all_CoNLL_records, openOutputFiles, chartPackage, dataTransformation
            )
            if outputFiles != None:
                filesToOpen.extend(outputFiles)
        if basic == "*" or basic == "Verb analysis":
            # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
            outputDir_temp = IO_files_util.make_output_subdirectory(
                inputFilename, "", outputDirSV, label="CoNLL_verb", silent=True
            )
            if outputDir_temp == "":
                return
            outputDir = outputDir_temp
            import CoNLL_verb_analysis_util

            outputFiles = CoNLL_verb_analysis_util.verb_stats(
                config_filename,
                inputFilename,
                outputDir,
                data,
                all_CoNLL_records,
                openOutputFiles,
                chartPackage,
                dataTransformation,
            )

            if outputFiles != None:
                filesToOpen.extend(outputFiles)

        if basic == "*" or basic == "Function (junk/stop) words analysis":
            # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
            outputDir_temp = IO_files_util.make_output_subdirectory(
                inputFilename, "", outputDirSV, label="CoNLL_stop", silent=True
            )
            if outputDir_temp == "":
                return
            outputDir = outputDir_temp
            import CoNLL_function_words_analysis_util

            outputFiles = CoNLL_function_words_analysis_util.function_words_stats(
                inputFilename, outputDir, data, all_CoNLL_records, openOutputFiles, chartPackage, dataTransformation
            )
            if outputFiles != None:
                filesToOpen.extend(outputFiles)

        IO_user_interface_util.timed_alert(
            GUI_util.window,
            2000,
            "Analysis end",
            "Finished running CoNLL table " + label + " analyses at",
            True,
            "",
            True,
            startTime,
            False,
        )

    if advanced_analyses_var.get():
        # Advanced CoNLL analyses ported from the semantic_aggregation GUI; they all consume the CoNLL table
        # (inputFilename) and the companion selectors (NOUN/VERB, Knowledge base, dictionary csv, K-begin/end).
        sel = "*" if advanced_analyses.get() == ALL_ANALYSES else advanced_analyses.get()
        nv_sel = noun_verb_menu_var.get()
        # default (anything other than a specific 'NOUN'/'VERB') processes BOTH word classes
        noun_verb_list = [nv_sel] if nv_sel in ("NOUN", "VERB") else ["NOUN", "VERB"]
        adv_startTime = IO_user_interface_util.timed_alert(
            GUI_util.window,
            2000,
            "Analysis start",
            "Started running CoNLL Advanced analyses at",
            True,
            "",
            True,
            "",
            False,
        )
        # all Advanced analyses write into a dedicated subdirectory (keeps them out of the cluttered main output dir)
        # base on outputDirSV (the original parent that the Basic sub-analyses also use), NOT the shared
        # 'outputDir' -- the Basic Function-words branch reassigns outputDir to its CoNLL_stop subdir, so
        # basing on it would nest CoNLL_Advanced_analyses INSIDE CoNLL_stop and blow past the 255-char path
        # limit when both Basic and Advanced run together.
        adv_outputDir = (
            IO_files_util.make_output_subdirectory(
                inputFilename, "", outputDirSV, label="CoNLL_Advanced_analyses", silent=True
            )
            or outputDirSV
        )
        if sel == "*" or sel == "Classification of nouns & verbs (FrameNet, VerbNet, WordNet)":
            import config_util
            import semantic_aggregation_util

            cfg = config_util.read_NLP_package_language_config()
            cfg_language = cfg[4] if len(cfg) > 4 else ""
            noun_form_csv, noun_lemma_csv, verb_form_csv, verb_lemma_csv = CoNLL_util.get_nouns_verbs_CoNLL(
                inputFilename, adv_outputDir
            )
            for noun_verb in noun_verb_list:
                lemma_csv = noun_lemma_csv if noun_verb == "NOUN" else verb_lemma_csv
                outFiles = semantic_aggregation_util.aggregate(
                    knowledge_base_menu_var.get(),
                    "",
                    lemma_csv,
                    adv_outputDir,
                    config_filename,
                    noun_verb,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    cfg_language,
                    [],
                )
                if outFiles:
                    filesToOpen.extend(outFiles)
        if sel == "*" or sel == "Word sense disambiguation (WSD)":
            import semantic_aggregation_util

            for noun_verb in noun_verb_list:
                outFiles = semantic_aggregation_util.wsd_aggregate_WordNet(
                    inputFilename, adv_outputDir, noun_verb, chartPackage, dataTransformation
                )
                if outFiles:
                    filesToOpen.extend(outFiles)
        if sel == "*" or sel == "Zoom out by sentence index":
            import config_util
            import semantic_aggregation_util
            import semantic_aggregation_WordNet_util

            # No dictionary file-picking: the resource comes from the Knowledge base selector, and the aggregation
            # dictionary is GENERATED on the fly (Zoom OUT/UP) from the corpus, then plotted by sentence. This keeps
            # the same two selectors (Knowledge base + NOUN/VERB) driving every Advanced option. A browse fallback
            # remains for an externally-made dictionary (used only if generation yields nothing).
            resource = knowledge_base_menu_var.get()
            if resource in ("", "*"):
                resource = "WordNet"  # by-sentence default when no specific resource is selected
            cfg = config_util.read_NLP_package_language_config()
            cfg_language = cfg[4] if len(cfg) > 4 else ""
            nf_csv, noun_lemma_csv, vf_csv, verb_lemma_csv = CoNLL_util.get_nouns_verbs_CoNLL(
                inputFilename, adv_outputDir
            )
            for noun_verb in noun_verb_list:
                lemma_csv = noun_lemma_csv if noun_verb == "NOUN" else verb_lemma_csv
                # generate the aggregation dictionary (Zoom OUT/UP) for this resource + class
                agg_files = semantic_aggregation_util.aggregate(
                    resource,
                    "",
                    lemma_csv,
                    adv_outputDir,
                    config_filename,
                    noun_verb,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    cfg_language,
                    [],
                )
                dict_path = next(
                    (
                        f
                        for f in (agg_files or [])
                        if "_up_" in os.path.basename(f).lower() and "frequency" not in os.path.basename(f).lower()
                    ),
                    "",
                )
                if not dict_path:  # fallback: let the user browse for an external dictionary
                    dict_path = tk.filedialog.askopenfilename(
                        title="Select an aggregation dictionary csv for %s %s" % (resource, noun_verb),
                        filetypes=[("csv files", "*.csv")],
                    )
                    if not dict_path:
                        continue
                outputFilename = IO_files_util.generate_output_file_name(
                    inputFilename, "", adv_outputDir, ".csv", resource + "_" + noun_verb, "conll"
                )
                outFiles = semantic_aggregation_WordNet_util.Wordnet_bySentenceID(
                    inputFilename,
                    dict_path,
                    outputFilename,
                    adv_outputDir,
                    noun_verb,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                )
                if outFiles:
                    if isinstance(outFiles, str):
                        filesToOpen.append(outFiles)
                    else:
                        filesToOpen.extend(outFiles)
        if sel == "*" or sel == CHARACTER_NETWORK:
            # characters named in the same sentence, with the network in the browser (#1496); also the pairs
            # within five words of each other, the window of Hutchinson, Datla and Louwerse (2012)
            import character_network_util
            import charts_util

            try:
                pairs, characters, edges = character_network_util.run(
                    inputFilename, adv_outputDir, character_network_util.SENTENCE
                )
                pairs5, _, _ = character_network_util.run(
                    inputFilename, adv_outputDir, character_network_util.WORDS, 5, base="NLP_character_network_5_words"
                )
            except ValueError as e:
                mb.showwarning(
                    "Character network", "The CoNLL table cannot be used for a character network:\n\n" + str(e)
                )
            else:
                filesToOpen.extend([pairs, characters, pairs5])
                filesToOpen.extend(
                    charts_util.network_graph_visjs(
                        edges, adv_outputDir, "Character 1", "Co-occurs with", "Character 2", top_n_per_role=30
                    )
                )
        if sel == "*" or sel == QUOTE_ATTRIBUTION:
            # quotations and their speakers from the table's quotation marks, speech verbs and their subjects (#736)
            import quote_attribution_util

            try:
                filesToOpen.extend(quote_attribution_util.run(inputFilename, adv_outputDir))
            except ValueError as e:
                mb.showwarning(
                    "Quote attribution", "The CoNLL table cannot be used for quote attribution:\n\n" + str(e)
                )
        if sel == "*" or sel == "Beginning-End K sentences analyzer (repetition finder)":
            # Begin K / End K come from the GUI entry fields (shown when the repetition finder is
            # selected; default 2/2). Guard against an empty/0 field by falling back to 2.
            begin_k, end_k = Begin_K_sent_var, End_K_sent_var
            if not begin_k:
                begin_k = 2
            if not end_k:
                end_k = 2
            temp_outputDir, outFiles = CoNLL_k_sentences_util.k_sent(
                inputFilename, adv_outputDir, chartPackage, dataTransformation, begin_k, end_k
            )
            if outFiles:
                filesToOpen.extend(outFiles)
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            2000,
            "Analysis end",
            "Finished running CoNLL Advanced analyses at",
            True,
            "",
            True,
            adv_startTime,
            False,
        )

    # SEARCH -----------------------------------------------------------------------------------

    if search_token_var.get() and searchField_kw != "e.g.: father":
        # # create a subdirectory of the output directory
        # outputDir = IO_files_util.make_output_subdirectory(inputFilename, '', outputDir, label='CoNLL_search',
        #                                                    silent=True)

        if " " in searchField_kw:
            mb.showwarning(
                title="Search error",
                message="The CoNLL table search can only contain one token/word since the table has one record for each token/word.\n\nPlease, enter a different word and try again.\n\nIf you need to search your corpus for collocations, i.e., multi-word expressions, you need to use the 'N-grams/Co-occurrence searches' or the 'Words/collocations searches' in the all searches GUI.",
            )
            return
        if searchedCoNLLField.lower() not in ["lemma", "form"]:
            searchedCoNLLField_var.set("FORM")
        if postag != "*":
            postag = str(postag_var.get()).split(" - ")[0]
            postag = postag.strip()
        else:
            postag = "*"
        if deprel != "*":
            deprel = CoNLL_table_search_util.ud_deprel(str(deprel).split(" - ")[0].strip())
        else:
            deprel = "*"
        if co_postag != "*":
            co_postag = str(co_postag).split(" - ")[0]
            co_postag = co_postag.strip()
        else:
            co_postag = "*"
        if co_deprel != "*":
            co_deprel = CoNLL_table_search_util.ud_deprel(str(co_deprel).split(" - ")[0].strip())
        else:
            co_deprel = "*"

        if "e.g.: father" in searchField_kw:
            if (
                (not os.path.isfile(inputFilename.strip()))
                and ("CoNLL" not in inputFilename)
                and (not inputFilename.strip()[-4:] == ".csv")
            ):
                mb.showwarning(
                    title="Input File Path Error",
                    message="Please, check input file path and try again. The file must be a CoNLL table (extension .conll or .csv).",
                )
                return
            msg = "Please, check the 'Searched token' field and try again.\n\nThe value entered must be different from the default value (e.g.: father)."
            mb.showwarning(title="Searched Token Input Error", message=msg)
            return  # breaks loop
        if len(searchField_kw) == 0:
            msg = "Please, check the 'Searched token' field and try again.\n\nThe value entered must be different from blank."
            mb.showwarning(title="Searched Token Input Error", message=msg)
            return  # breaks loop

        startTime = IO_user_interface_util.timed_alert(
            GUI_util.window, 2000, "Analysis start", "Started running CoNLL search at", True, "", True, "", True
        )

        # data is the table read and normalized at the top of run(); reading it again here added ~2.5 s on a
        # 436,000-token table, and its sorted copy is only a well-formedness check (the search reads all_CoNLL_records)
        if len(data) <= 1000000:
            try:
                data = sorted(data, key=lambda x: int(x[recordID_position]))
            except Exception:
                mb.showwarning(
                    title="CoNLLL table ill formed",
                    message="The CoNLL table is ill formed. You may have tinkered with it. Please, rerun the parser (Stanford CoreNLP, Stanza, or spaCy) since many scripts rely on the CoNLL table.",
                )
                return

        # outputDirSV: when Basic analyses ran too, outputDir is now their last subfolder (CoNLL_stop), which
        # the search folder ended up inside; and extend filesToOpen rather than replace the analyses' files
        temp_outputDir, searchFiles = CoNLL_table_search_util.search_CoNLL_table(
            inputFilename,
            outputDirSV,
            config_filename,
            chartPackage,
            dataTransformation,
            all_CoNLL_records,
            searchField_kw,
            searchedCoNLLField,
            related_token_POSTAG=co_postag,
            related_token_DEPREL=co_deprel,
            _tok_postag_=postag,
            _tok_deprel_=deprel,
        )

        if len(searchFiles) > 0:
            filesToOpen.extend(searchFiles)
            outputDir = temp_outputDir

    # WordNet ------------------------------------------------------------------------------

    if WordNet_var.get():
        # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
        outputDir_SV = outputDir
        outputDir = IO_files_util.make_output_subdirectory(
            inputFilename, "", outputDir, label="CoNLL_WordNet", silent=False
        )
        if outputDir == "":
            return

        df = csv_words_util.read_csv(inputFilename)
        df_nouns = df[df["POS"].isin(["NN", "NNPS", "NNP", "NNS"])][["Lemma", "POS"]]
        inputFilename_nouns = outputDir + os.sep + "CoNLL_nouns_forWordNet.csv"
        df_nouns.to_csv(inputFilename_nouns, index=False)  # , header=None
        df_verbs = df[df["POS"].isin(["VB", "VBN", "VBD", "VBG", "VBP", "VBZ"])][["Lemma", "POS"]]
        inputFilename_verbs = outputDir + os.sep + "CoNLL_verbs_forWordNet.csv"
        df_verbs.to_csv(inputFilename_verbs, index=False)  # , header=None

        filesToOpen.append(inputFilename_nouns)
        filesToOpen.append(inputFilename_verbs)

        # the WordNet installation directory is now checked in aggregate_GoingUP
        WordNetDir = ""
        import semantic_aggregation_util

        output = semantic_aggregation_util.aggregate(
            "*",
            WordNetDir,
            inputFilename_nouns,
            outputDir,
            config_filename,
            "NOUN",
            openOutputFiles,
            chartPackage,
            dataTransformation,
            language_var="English",
        )
        if output != None:
            if isinstance(output, str):
                filesToOpen.append(output)
            else:
                filesToOpen.extend(output)

        output = semantic_aggregation_util.aggregate(
            "*",
            WordNetDir,
            inputFilename_verbs,
            outputDir,
            config_filename,
            "VERB",
            openOutputFiles,
            chartPackage,
            dataTransformation,
            language_var="English",
        )
        if output != None:
            if isinstance(output, str):
                filesToOpen.append(output)
            else:
                filesToOpen.extend(output)

        outputDir = outputDir_SV

    # -----------------------------------------------------------------------------------------------------------------------------
    if compute_sentence_var.get():
        tempOutputFile = CoNLL_util.compute_sentence_table(inputFilename, outputDir)
        filesToOpen.append(tempOutputFile)

    # -----------------------------------------------------------------------------------------------------------------------------
    if k_sentences_var.get():
        if Begin_K_sent_var == 0 or End_K_sent_var == 0:
            mb.showwarning(
                title="Warning",
                message="The Repetion finder algorithm needs beginning and end K sentences.\n\nPlease, enter valid K number(s) of sentences and try again.",
            )
            return
        startTime = IO_user_interface_util.timed_alert(
            GUI_util.window,
            2000,
            "Analysis start",
            "Started running the CoNLL table K-sentences analyzer at",
            True,
            "",
            True,
            "",
            False,
        )
        temp_outputDir, outputFiles = CoNLL_k_sentences_util.k_sent(
            inputFilename, outputDir, chartPackage, dataTransformation, Begin_K_sent_var, End_K_sent_var
        )
        if outputFiles != None:
            outputDir = temp_outputDir
            filesToOpen.extend(outputFiles)
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            2000,
            "Analysis end",
            "Finished running the CoNLL table K-sentences analyzer at",
            True,
            "",
            True,
            startTime,
            False,
        )

    if openOutputFiles:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=640,  # height at brief display
    GUI_height_full=680,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for CoNLL Table Analyzer"
config_filename = "NLP_default_IO_config.csv"
head, scriptName = os.path.split(os.path.basename(__file__))

# The 4 values of config_option refer to:
#   input file
# 1 for CoNLL file
# 2 for TXT file
# 3 for csv file
# 4 for any type of file
# 5 for txt or html
# 6 for txt or csv
#   input dir
#   input secondary dir
#   output dir
config_input_output_numeric_options = [1, 0, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
# config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

csv_file_var = tk.StringVar()
extra_GUIs_var = tk.IntVar()
run_parser_var = tk.IntVar()
# Advanced CoNLL analyses companion selectors (ported from semantic_aggregation_main; user places the widgets)
noun_verb_menu_var = tk.StringVar()
noun_verb_menu_var.set(
    "NOUN & VERB"
)  # default: process both; pick 'NOUN' or 'VERB' in the (user-placed) dropdown to restrict
knowledge_base_menu_var = tk.StringVar()
knowledge_base_menu_var.set("*")
dict_WordNet_filename_var = tk.StringVar()

extra_GUIs_menu_var = tk.StringVar()
all_analyses = tk.StringVar()
advanced_analyses = tk.StringVar()
searchField_kw_var = tk.StringVar()
searchField_POS_var = tk.StringVar()

searchedCoNLLField_var = tk.StringVar()
k_words_var = tk.IntVar()
before_K_words_var = tk.IntVar()
after_K_words_var = tk.IntVar()
postag_var = tk.StringVar()
deprel_var = tk.StringVar()
co_postag_var = tk.StringVar()
co_postag_var = tk.StringVar()
co_deprel_var = tk.StringVar()
k_sentences_var = tk.IntVar()
Begin_K_sent_var = tk.IntVar()
End_K_sent_var = tk.IntVar()
# default the repetition-finder K fields to a 2/2 'bookend' comparison; the user can change them
Begin_K_sent_var.set(2)
End_K_sent_var.set(2)
csv_file_field_list = []

clausal_analysis_var = tk.IntVar()

compute_sentence_var = tk.IntVar()

all_analyses_var = tk.IntVar()
advanced_analyses_var = tk.IntVar()
WordNet_var = (
    tk.IntVar()
)  # dormant: old WordNet checkbox removed (Advanced menu replaces it); kept defined so run()/clear() don't NameError

buildString = ""
menu_values = []
error = False

ALL_ANALYSES = "All analyses"  # run() reads it as *, as the menus showed it until 1.6.58
ANY_TAG = "Any"  # the same for POSTAG and DEPREL: any tag
postag_menu = (
    ANY_TAG,
    "JJ* - Any adjective",
    "NN* - Any noun",
    "VB* - Any verb",
    *sorted([k + " - " + v for k, v in Stanford_CoreNLP_tags_util.dict_POSTAG.items()]),
)
deprel_menu = ANY_TAG, *sorted([k + " - " + v for k, v in Stanford_CoreNLP_tags_util.dict_DEPREL.items()])


def clear(e):
    extra_GUIs_var.set(0)
    all_analyses_var.set(0)
    advanced_analyses_var.set(0)
    all_analyses.set(ALL_ANALYSES)
    advanced_analyses.set(ALL_ANALYSES)
    search_token_var.set(0)
    searchField_kw_var.set("e.g.: father or * for all tokens in the CoNLL table")
    postag_var.set(ANY_TAG)
    deprel_var.set(ANY_TAG)
    co_postag_var.set(ANY_TAG)
    co_postag_var.set(ANY_TAG)
    co_deprel_var.set(ANY_TAG)
    WordNet_var.set(0)
    k_sentences_var.set(0)
    compute_sentence_var.set(0)
    activate_all_options()
    GUI_util.clear("Escape")


def clear_on_escape(e):
    # Escape resets the options (clear) AND additionally clears the input CoNLL textbox + the run-parser checkbox.
    # (clear() itself must NOT clear the csv, because changed_filename calls clear() right after loading a CoNLL.)
    global error
    error = True
    clear(e)
    csv_file_var.set("")
    GUI_util.run_button.configure(state="disabled")


window.bind("<Escape>", clear_on_escape)


csv_file_row = theme.row_frame(GUI_IO_util.tool_parent(window))
csv_file_button = theme.button(
    csv_file_row,
    "Select CoNLL table",
    command=lambda: IO_files_util.get_corpus_CoNLL_csv(
        window, csv_file_var, "Select input csv CoNLL table file", [("csv files", "*.csv")], True
    ),
)
csv_file_button.pack(side="left", padx=(0, 10))
csv_file = theme.file_field(csv_file_row, csv_file_var)
csv_file.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    csv_file_row,
    row_help=GUI_IO_util.help_text("CoNLL_table_analyzer", "csv_file_row"),
)

PARSE_FIRST = "Parse your texts first (Parsers & annotators)"
OTHER_TOOLS = GUI_IO_util.other_tools(
    (PARSE_FIRST, "parsers_annotators_main.py"),
    "NGrams_CoOccurrences_main.py",
    "file_search_byWord_main.py",
    "semantic_aggregation_main.py",
    "data_manipulation_main.py",
    "statistics_txt_main.py",
    "style_analysis_main.py",
)
extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info="Open another tool of the NLP Suite for searches and style analysis. 'Parse your texts first' opens "
    "the Parsers & annotators GUI with the parser and 'Open the CoNLL table analyzer after parsing' chosen: Run it "
    "there to parse your corpus with the configured parser, and a new analyzer opens loaded with the fresh CoNLL "
    "table. It opens at once, without Run.",
)


def open_GUI(*args):
    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if not script:
        return
    if extra_GUIs_menu_var.get() == PARSE_FIRST:
        run_script_util.run_script_detached(script, "open_analyzer")
    else:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)

run_parser_var.set(0)  # run() still opens the parser with it; Open another tool does it at once now

BASIC_ANALYSES = [
    ALL_ANALYSES,
    "Clause analysis",
    "Noun analysis",
    "Verb analysis",
    "Adjective analysis",
    "Adverb analysis",
    "Function (junk/stop) words analysis",
    "Content/Function ratio analysis",
    "NER and DepRel analysis",
]
basic_row = theme.row_frame(GUI_IO_util.tool_parent(window))
all_analyses_var = tk.IntVar()
all_analyses_checkbox = theme.checkbox(basic_row, "Basic CoNLL analyses", all_analyses_var)
all_analyses_checkbox.pack(side="left", padx=(0, 16))
all_analyses.set(ALL_ANALYSES)
all_analyses_menu = theme.menu_button(basic_row, BASIC_ANALYSES, all_analyses)
all_analyses_menu.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    basic_row,
    row_help=GUI_IO_util.help_text("CoNLL_table_analyzer", "basic_row"),
)

advanced_row = theme.row_frame(GUI_IO_util.tool_parent(window))
advanced_analyses_var = tk.IntVar()
advanced_analyses_checkbox = theme.checkbox(advanced_row, "Advanced CoNLL analyses", advanced_analyses_var)
advanced_analyses_checkbox.pack(side="left", padx=(0, 16))
advanced_analyses.set(ALL_ANALYSES)
advanced_analyses_menu = theme.menu_button(
    advanced_row,
    [
        ALL_ANALYSES,
        "Classification of nouns & verbs (FrameNet, VerbNet, WordNet)",
        "Beginning-End K sentences analyzer (repetition finder)",
        "Word sense disambiguation (WSD)",
        "Zoom out by sentence index",
        CHARACTER_NETWORK,
        QUOTE_ATTRIBUTION,
    ],
    advanced_analyses,
)
advanced_analyses_menu.pack(side="left", padx=(0, 16))
# the repetition finder's Begin K and End K, beside the menu while it (or *) is chosen
K_sentences_frame = theme.row_frame(advanced_row)
theme.label(K_sentences_frame, "Begin K").pack(side="left", padx=(0, 6))
Begin_K_sent_entry = theme.stepper(K_sentences_frame, Begin_K_sent_var, low=1)
Begin_K_sent_entry.pack(side="left", padx=(0, 16))
theme.label(K_sentences_frame, "End K").pack(side="left", padx=(0, 6))
End_K_sent_entry = theme.stepper(K_sentences_frame, End_K_sent_var, low=1)
End_K_sent_entry.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    advanced_row,
    row_help=GUI_IO_util.help_text("CoNLL_table_analyzer", "advanced_row"),
)

search_token_var = tk.IntVar()
searchToken_checkbox = theme.checkbox(GUI_IO_util.tool_parent(window), "Search a token/word", search_token_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    searchToken_checkbox,
    row_help=GUI_IO_util.help_text("CoNLL_table_analyzer", "searchToken_checkbox"),
)

search_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(search_row, "Token").pack(side="left", padx=(0, 10))
searchField_kw_var.set("e.g.: father or * for all tokens in the CoNLL table")
entry_searchField_kw = theme.text_field(search_row, searchField_kw_var, GUI_IO_util.widget_width_short)
entry_searchField_kw.pack(side="left", padx=(0, 16))
theme.label(search_row, "in").pack(side="left", padx=(0, 10))
searchedCoNLLField_var.set("FORM")
searchedCoNLLdescription_csv_field_menu_lb = theme.menu_button(search_row, ["FORM", "LEMMA"], searchedCoNLLField_var)
searchedCoNLLdescription_csv_field_menu_lb.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    search_row,
    row_help=GUI_IO_util.help_text("CoNLL_table_analyzer", "search_row"),
)


def tag_row(caption, postag_variable, deprel_variable):
    """A row of a caption and its POSTAG and DEPREL dropdowns, which can also be typed (NN*, nsubj:pass)."""
    row = theme.row_frame(GUI_IO_util.tool_parent(window))
    theme.label(row, caption).pack(side="left", padx=(0, 10))
    theme.label(row, "POSTAG", muted=True).pack(side="left", padx=(0, 6))
    postag = theme.combo(row, list(postag_menu), postag_variable, width=260)
    postag.pack(side="left", padx=(0, 16))
    theme.label(row, "DEPREL", muted=True).pack(side="left", padx=(0, 6))
    deprel = theme.combo(row, list(deprel_menu), deprel_variable, width=260)
    deprel.pack(side="left")
    return row, postag, deprel


postag_var.set(ANY_TAG)
deprel_var.set(ANY_TAG)
searched_tags_row, postag_menu_lb, deprel_menu_lb = tag_row("Searched token", postag_var, deprel_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    searched_tags_row,
    row_help=GUI_IO_util.help_text("CoNLL_table_analyzer", "searched_tags_row"),
)
co_postag_var.set(ANY_TAG)
co_deprel_var.set(ANY_TAG)
co_tags_row, co_postag_menu_lb, co_deprel_menu_lb = tag_row("Co-occurring tokens", co_postag_var, co_deprel_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    co_tags_row,
    row_help=GUI_IO_util.help_text("CoNLL_table_analyzer", "co_tags_row"),
)
# the 'Before-After K words' row went (1.6.58): its ⓘ said "THE OPTION IS NOT AVAILABLE YET" and run() never read it


def changed_filename(tracedInputFile):
    global error
    if os.path.isfile(tracedInputFile):
        problem = CoNLL_util.CoNLL_input_problem(tracedInputFile)
        if problem:
            error = True
            GUI_util.run_button.configure(state="disabled")
            # #1607: RUN used to turn grey here without a word, so clicking it "did nothing"
            mb.showwarning(
                title="Input file",
                message=problem
                + "\n\nRun stays disabled until a CoNLL table is selected (Setup input/output configuration), "
                "or until you parse your texts first ('Parse your texts first' in Open another tool).",
            )
            activate_all_options()
            return
        else:
            error = False
    else:
        error = True
    # enable RUN once a valid CoNLL is loaded; else disable
    GUI_util.run_button.configure(state="disabled" if error else "normal")
    activate_all_options()
    clear("<Escape>")


def show_K_sentences(*args):
    """Begin K and End K beside the Advanced menu while the repetition finder (or *) is chosen."""
    sel = advanced_analyses.get()
    if advanced_analyses_var.get() and (sel in ("*", ALL_ANALYSES) or "repetition finder" in sel):
        if not K_sentences_frame.winfo_manager():
            K_sentences_frame.pack(side="left")
    else:
        K_sentences_frame.pack_forget()


advanced_analyses.trace_add("write", show_K_sentences)
advanced_analyses_var.trace_add("write", show_K_sentences)


def basic_ticked():
    # no reminder here (#580): ticking the analyses showed one about CoreNLP's neural-network parser whatever parser
    #   made the table; run() skips the clause analysis of a table with no clause tags (and warns when it alone is
    #   chosen), and CoreNLP's own parse still shows the reminder
    activate_all_options()


def activate_all_options():
    """Grey what cannot run: everything without a valid CoNLL table; the search while an analysis is ticked and the
    analyses while the search is (Basic and Advanced can run together); each menu while its tick is off."""
    analyses = "disabled" if error or search_token_var.get() else "normal"
    search = "disabled" if error or all_analyses_var.get() or advanced_analyses_var.get() else "normal"
    all_analyses_checkbox.configure(state=analyses)
    advanced_analyses_checkbox.configure(state=analyses)
    searchToken_checkbox.configure(state=search)
    all_analyses_menu.configure(state=analyses if all_analyses_var.get() else "disabled")
    advanced_analyses_menu.configure(state=analyses if advanced_analyses_var.get() else "disabled")
    show_K_sentences()


all_analyses_var.trace_add("write", lambda *_: basic_ticked())
for _var in (advanced_analyses_var, search_token_var):
    _var.trace_add("write", lambda *_: activate_all_options())

# only what applies shows (1.6.58): the search's rows while it is ticked
GUI_IO_util.show_when(search_token_var.get, [search_token_var], search_row, searched_tags_row, co_tags_row)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start (a missing CoNLL table is said by the I/O)."""
    if error:
        return ""
    if not (all_analyses_var.get() or advanced_analyses_var.get() or search_token_var.get()):
        return "Tick an analysis or the search"
    return ""


GUI_util.run_requirement = run_reason

activate_all_options()

videos_lookup = {
    "CoNLL Table Analyzer 1": "https://www.youtube.com/watch?v=I-knso52gbM",
    "CoNLL Table Analyzer 2": "https://youtu.be/5pkHaCJmsPk",
}
videos_options = "CoNLL Table Analyzer 1", "CoNLL Table Analyzer 2"

TIPS_lookup = {
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
    "POSTAG (Part of Speech Tags)": "TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf",
    "DEPREL (Stanford Dependency Relations)": "TIPS_NLP_DEPREL (Dependency Relations) Stanford CoreNLP.pdf",
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
    "Style Analysis": "TIPS_NLP_Style analysis.pdf",
    "Clause Analysis": "TIPS_NLP_Clause analysis.pdf",
    "Noun Analysis": "TIPS_NLP_Noun analysis.pdf",
    "Verb Analysis": "TIPS_NLP_Verb analysis.pdf",
    "Function Words Analysis": "TIPS_NLP_Function Words Analysis.pdf",
    "Nominalization": "TIPS_NLP_Nominalization.pdf",
    "NLP Searches": "TIPS_NLP_NLP searches.pdf",
    "WordNet": "TIPS_NLP_WordNet.pdf",
    "Excel Charts": "TIPS_NLP_Excel Charts.pdf",
    "Excel Enabling Macros": "TIPS_NLP_Excel Enabling macros.pdf",
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Network Graphs (Gephi)": "TIPS_NLP_Gephi network graphs.pdf",
    "Character network": "TIPS_NLP_Character network.pdf",
    "Quote attribution": "TIPS_NLP_Quote attribution.pdf",
}
TIPS_options = (
    "CoNLL Table",
    "POSTAG (Part of Speech Tags)",
    "DEPREL (Stanford Dependency Relations)",
    "English Language Benchmarks",
    "Style Analysis",
    "Clause Analysis",
    "Noun Analysis",
    "Verb Analysis",
    "Function Words Analysis",
    "Nominalization",
    "WordNet",
    "NLP Searches",
    "Excel Charts",
    "Excel Enabling Macros",
    "Excel smoothing data series",
    "Statistical measures",
    "Network Graphs (Gephi)",
    "Character network",
    "Quote attribution",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "CoNLL_table_analyzer")
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
scriptName = os.path.basename(__file__)


GUI_util.GUI_bottom(
    config_filename,
    config_input_output_numeric_options,
    y_multiplier_integer,
    readMe_command,
    videos_lookup,
    videos_options,
    TIPS_lookup,
    TIPS_options,
    IO_setup_display_brief,
    scriptName,
    True,
)

conll_from_argv = False
if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) and sys.argv[1].endswith(".csv"):
    GUI_util.inputFilename.set(sys.argv[1])
    csv_file_var.set(sys.argv[1])
    conll_from_argv = True

if conll_from_argv:
    GUI_util.run_button.configure(state="normal")
elif GUI_util.input_main_dir_path.get() != "" or (os.path.basename(GUI_util.inputFilename.get())[-4:] != ".csv"):
    GUI_util.run_button.configure(state="disabled")
    # said in the red line beside RUN (GUI_util.show_run_status), not in a popup when the window opens (UI overhaul #9)
    GUI_util.last_input_problem = (
        "the CoNLL table analyzer needs a CoNLL table (csv, from Stanford CoreNLP, Stanza or spaCy) in input"
    )
    error = True
    activate_all_options()
else:
    GUI_util.run_button.configure(state="normal")
    if inputFilename.get() != "":
        if CoNLL_util.check_CoNLL(inputFilename.get()):
            csv_file_var.set(inputFilename.get())
        else:
            error = True
            activate_all_options()


def on_inputFilename_changed(*args):
    tracedInputFile = GUI_util.inputFilename.get()
    if os.path.isfile(tracedInputFile) and CoNLL_util.check_CoNLL(tracedInputFile, True):
        csv_file_var.set(tracedInputFile)
    changed_filename(tracedInputFile)


GUI_util.inputFilename.trace_add("write", lambda x, y, z: on_inputFilename_changed())

activate_all_options()

GUI_util.window.lift()
GUI_util.window.focus_force()

GUI_util.window.mainloop()
