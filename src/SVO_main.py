# Written by Gabriel Wang 2018
# Modified by Cynthia Dong (Fall 2019-Spring 2020)
# Modified by Matthew Chau (Spring 2021)
# Modified by Roberto Franzosi (Spring-Fall 2021, Fall 2022)
# Modified by Cynthia Dong (Fall 2021)

# https://stackoverflow.com/questions/61121239/how-to-extract-subject-verb-object-using-nlp-java-for-every-sentence

import sys

import GUI_util
import IO_libraries_util

if IO_libraries_util.install_all_Python_packages(GUI_util.window, "SVO main", ["subprocess", "os", "tkinter"]) == False:
    sys.exit(0)

import os
import tkinter as tk
import tkinter.filedialog
import tkinter.messagebox as mb

# to install stanfordnlp, first install
#   pip3 install torch===1.4.0 torchvision===0.5.0 -f https://download.pytorch.org/whl/torch_stable.html
#   pip3 install stanfordnlp
# import stanfordnlp
import config_util
import csv_words_util
import GUI_IO_util
import GUI_theme_util as theme

# import wordclouds_util
import IO_csv_util
import IO_files_util
import reminders_util
import run_script_util
import spacy_model_util
import SVO_compare_util


def main_SVO_csv(svo_dir):
    """The SVO csv a parser wrote under svo_dir, or ''.

    The csv is in a subfolder (e.g., SVO_CoNLL), not in svo_dir itself; the lemma, filter, WordNet and GIS
    subfolders hold csv files derived from it, which also have SVO in their names.
    """
    derived = ("SVO_lemma", "SVO_filter", "WordNet", "GIS")
    for root, dirs, files in os.walk(svo_dir):
        dirs[:] = sorted(d for d in dirs if d not in derived)
        for f in sorted(files):
            if f.endswith(".csv") and "SVO" in f and "comparison" not in f:
                return os.path.join(root, f)
    return ""


# RUN section ______________________________________________________________________________________________________________________________________________________


def run(package=None):
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    # package: set only by the '*' option below, which runs each parser in turn
    import GIS_pipeline_util
    import semantic_aggregation_WordNet_util
    import spaCy_util
    import Stanford_CoreNLP_util
    import Stanza_util
    import statistics_csv_util
    import SVO_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    coref_var = globals()["coref_var"].get()
    manual_coref_var = globals()["manual_coref_var"].get()
    package_var = package or globals()["package_var"].get()
    if package_var == SVO_ALL:
        package_var = "*"  # the code below tests for "*"
    gender_var = globals()["gender_var"].get()
    quote_var = globals()["quote_var"].get()
    filter_subjects = filter_subjects_var.get()
    filter_verbs = filter_verbs_var.get()
    filter_objects = filter_objects_var.get()
    lemmatize_subjects = lemmatize_subjects_var.get()
    lemmatize_verbs = lemmatize_verbs_var.get()
    lemmatize_objects = lemmatize_objects_var.get()
    gephi_var = globals()["gephi_var"].get()
    # conflated: the single 'Visualize SVO relations' checkbox drives BOTH the network graphs and the wordcloud
    wordcloud_var = gephi_var
    google_earth_var = globals()["google_earth_var"].get()
    # the '*' option compares all its parsers itself, so each single-parser pass skips the compare
    compare_svo_var = False if package else globals()["compare_svo_var"].get()
    map_characters_var = globals()["map_characters_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    # get the NLP package and language options
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()
    language_var = language
    language_list = [language]

    # get the date options from filename
    filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = (
        config_util.get_date_options(config_filename, config_input_output_numeric_options)
    )
    extract_date_from_text_var = 0

    # pull the widget names from the GUI since the scripts change the IO values
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()

    # Semantic Role Labeling runs in a separate isolated Python 3.8 env (see SRL_util) and is
    # independent of the SVO/parser pipeline. If SRL is checked, run it on its own and return.
    if SRL_var.get() == 1:
        run_script_util.run_script("SRL_main.py")
        # SRL now has its own GUI; opening it must not fall through into the SVO pipeline below.
        return

        # import SRL_util
        # if inputFilename and inputFilename[-4:].lower() == '.csv':
        #     mb.showwarning(title='SRL input error',
        #                    message='Semantic Role Labeling needs txt input (a txt file or a folder '
        #                            'of txt files), not a csv file.\n\nPlease select txt input and try again.')
        #     return
        # srl_files = SRL_util.run_SRL(GUI_util.window, inputFilename, inputDir, outputDir,
        #                              chartPackage, dataTransformation)
        # if srl_files:
        #     IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, srl_files, outputDir, scriptName)
        # return

    outputCorefedDir = ""
    outputSVODir = ""
    outputLocations = []

    filesToOpen = []
    statistics_csv_util.report_chart_shape_switches(reset_only=True)  # clear any leftover chart-switch tally

    # # get the NLP package and language options
    # error, package, parsers, package_basics, language, package_display_area_value, encoding_var, export_json_var, memory_var, document_length_var, limit_sentence_length_var = config_util.read_NLP_package_language_config()
    # language_var = language
    # language_list = [language]
    #
    # # get the date options from filename
    # filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = config_util.get_date_options(
    #     config_filename, config_input_output_numeric_options)
    # extract_date_from_text_var = 0

    if package_display_area_value == "":
        mb.showwarning(
            title="No setup for NLP package and language",
            message="The default NLP package and language has not been setup.\n\nPlease, use the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' and try again.",
        )
        return

    if package_var == "*":
        svo_files = {}
        for pkg in ["spaCy", "Stanford CoreNLP", "Stanza"]:
            run(package=pkg)
            pkg_label = "CoreNLP" if pkg == "Stanford CoreNLP" else pkg
            if inputFilename != "":
                base = os.path.basename(inputFilename)[0:-4]
            else:
                base = os.path.basename(inputDir)
            svo_file = main_SVO_csv(os.path.join(outputDir, "SVO_" + pkg_label + "_" + base))
            if svo_file:
                svo_files[pkg_label] = svo_file
        labels = list(svo_files.keys())
        for i in range(len(labels)):
            for j in range(i + 1, len(labels)):
                SVO_compare_util.compare(
                    svo_files[labels[i]], svo_files[labels[j]], outputDir, pair=labels[i] + "_vs_" + labels[j]
                )
        mb.showinfo(
            title="SVO comparison complete",
            message="All three parsers have been run and their SVO results compared.\n\nComparison files are in the output directory.",
        )
        return

    # the merge option refers to merging the txt files into one
    merge_txt_file_option = False

    if coref_var == False and package_display_area_value == "":
        mb.showwarning(
            title="No option selected",
            message="No option has been selected.\n\nPlease, select an option and try again.",
        )
        return

    if inputFilename[-4:] == ".csv":
        if "SVO_" not in inputFilename:
            mb.showerror(
                title="Input file error",
                message="The selected input is a csv file, but... not an _svo.csv file.\n\nPlease, select an _svo.csv file (or txt file(s)) and try again.",
            )
            return
        if coref_var == True or manual_coref_var == True:
            mb.showerror(
                title="Input file/option error",
                message="The data analysis option(s) you have selected require in input a txt file, rather than a csv file.\n\nPlease, check your input file and/or algorithm selections and try again.",
            )
            return

    # Coref_Option = Coref_Option.lower()

    annotator = ["SVO"]
    isFile = True
    inputFileBase = ""
    inputDirBase = ""
    inputBaseList = []
    svo_result_list = []
    document_index = 1
    svo_CoreNLP_merged_file = ""
    svo_CoreNLP_single_file = ""
    location_filename = ""
    outputDirSV = outputDir

    if len(inputFilename) > 0:
        isFile = True
        save_intermediate_file = False
    else:  # directory input
        save_intermediate_file = False
        isFile = False

    if package_var == "Stanford CoreNLP":
        # simplify the name since it is then used in output files/folders
        package_var = "CoreNLP"
    if "OpenIE" in package_var:
        package_var = "OpenIE"

    # the actual directory is created in the CoreNLP_annotator_util
    #   all we need here is the name of the directory
    if inputFilename != "":
        inputBaseName = os.path.basename(inputFilename)[0:-4]  # without .txt
    else:
        inputBaseName = os.path.basename(inputDir)
    if coref_var:
        outputSVODir = os.path.join(outputDir, "SVO_coref_" + package_var + "_" + inputBaseName)
    else:
        outputSVODir = os.path.join(outputDir, "SVO_" + package_var + "_" + inputBaseName)

    # create an SVO subdirectory of the output directory
    outputSVODir = IO_files_util.make_output_subdirectory("", "", outputSVODir, label="", silent=True)
    if outputSVODir == "":
        return

    outputDir = (
        outputSVODir  # outputDir is the main subdir inside the main output directory inside which will go gender,
    )
    # the outputDir folder inside the main output folder will contain subdir SVO, gender, GIS, quote, etc.

    if package_var == "OpenIE":
        outputSVOSVODir = outputSVODir + os.sep + package_var
    else:
        outputSVOSVODir = outputSVODir + os.sep + "SVO"

    # CoRef _____________________________________________________

    # field_names = ['Document ID', 'Sentence ID', 'Document', 'S', 'V', 'O', 'LOCATION', 'PERSON', 'TIME', 'TIME_STAMP', 'Sentence']

    if coref_var:
        # the package the Coreference GUI preselects for the corpus language: BERT (fastcoref) for English, CoreNLP
        # for Chinese, else Stanza (1.6.57); it was always Stanford CoreNLP, which needs Java and is slower
        import coreference_util

        coref_package = config_util.default_coref_package(language_var)
        problem = coreference_util.language_problem(coref_package, language_var)
        if problem:
            mb.showwarning(title="Language", message=problem)
            return
        # inputFilename and inputDir are the original txt files to be coreferenced
        outputFiles, error_indicator, coref_txt_dir = coreference_util.run_package(
            coref_package,
            config_filename,
            inputFilename,
            inputDir,
            outputDirSV,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            language_var,
            memory_var,
            export_json_var,
            manual_coref_var,
        )
        if error_indicator:
            return
        for file in outputFiles:
            # visualize the data produced under coref table
            if "chart" in file or ".csv" in file:
                filesToOpen.append(file)
        # point SVO at the directory that ACTUALLY holds the coreferenced txt files (derived from the files produced,
        #   not guessed from the folder name, which carries the corpus descriptor)
        inputDir = coref_txt_dir
        # only the inputDir will be used when coreferencing, whether it will contain a set of files or just one file
        inputFilename = ""

    # create an SVO_filtered subdirectory of the main output directory
    outputSVOFilterDir = ""
    if (
        (filter_subjects and not lemmatize_subjects)
        or (filter_verbs and not lemmatize_verbs)
        or (filter_objects and not lemmatize_objects)
    ):
        mb.showwarning(
            title="Warning",
            message="Filtering for either S or V or O requires lemmatizing the respective object, S or V or O. "
            "\n\nFiltering is based on WordNet and all WWordNet entries are lemmatized.",
        )
        return

    if filter_subjects or filter_verbs or filter_objects:
        outputSVOFilterDir = outputSVODir + os.sep + "SVO_filtered"

    if google_earth_var:
        # create a GIS subdirectory of the output directory
        outputGISDir = IO_files_util.make_output_subdirectory("", "", outputSVODir, label="GIS", silent=True)
        location_filename = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputGISDir, ".csv", "SVO_" + package_var + "_LOCATIONS"
        )
        outputLocations.append(location_filename)

    # Stanford CoreNLP Dependencies ++ _____________________________________________________

    if package_var == "CoreNLP" and inputFilename[-4:] != ".csv":
        if language_var == "Arabic" or language_var == "Hungarian":
            mb.showwarning(
                title="Language",
                message="The Stanford CoreNLP dependency parsing is is not available for Arabic and Hungarian.",
            )
            return

        if IO_libraries_util.check_inputPythonJavaProgramFile("Stanford_CoreNLP_util.py") == False:
            return

        annotator = ["SVO"]
        if gender_var:
            # In Stanford_CoreNLP_util def create_output_directory subdir are created in the form annotator + "_CoreNLP"
            #   must respect this format to avoid error warning
            # create the subdirectory here so the gender file has a directory to be written into
            #   (create_output_directory makes gender_CoreNLP_<descriptor> at the top level, not nested in the SVO folder)
            gender_dir = IO_files_util.make_output_subdirectory(
                "", "", outputSVODir, label="gender_CoreNLP", silent=True
            )
            gender_filename = IO_files_util.generate_output_file_name(
                inputFilename, inputDir, gender_dir, ".csv", ""
            )  # SVO_CoreNLP_gender

            gender_filename_html = IO_files_util.generate_output_file_name(
                inputFilename, inputDir, gender_dir, ".html", ""
            )  # dict_annotated_gender

            annotator.append("gender")
        else:
            gender_filename = ""
            gender_filename_html = ""
        if quote_var:
            # In Stanford_CoreNLP_util def create_output_directory subdir are created in the form annotator + "_CoreNLP"
            #   must respect this format to avoid error warning
            # create the subdirectory here so the quote file has a directory to be written into
            quote_dir = IO_files_util.make_output_subdirectory("", "", outputSVODir, label="quote_CoreNLP", silent=True)
            quote_filename = IO_files_util.generate_output_file_name(
                inputFilename, inputDir, quote_dir, ".csv", ""
            )  # SVO_CoreNLP_quote
            annotator.append("quote")
        else:
            quote_filename = ""

        # annotator_params are different from gender_var and quote_var
        # annotator_params will run the annotator for SVO and run the gender and quote placing results inside the SVO output folder
        # gender_var and quote_var are used in CoreNLP_annotate to add gender and quote columns to the SVO csv output file
        # they can be passed independently, but it is useful to have both arguments
        outputFiles = Stanford_CoreNLP_util.CoreNLP_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputSVODir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            annotator,
            False,
            language_var,
            export_json_var,
            memory_var,
            document_length_var,
            limit_sentence_length_var,
            filter_subjects=filter_subjects,
            extract_date_from_text_var=extract_date_from_text_var,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
            google_earth_var=google_earth_var,
            location_filename=location_filename,
            gender_var=gender_var,
            gender_filename=gender_filename,
            gender_filename_html=gender_filename_html,
            quote_var=quote_var,
            quote_filename=quote_filename,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
                SVO_filename = outputFiles
                svo_result_list.append(outputFiles)
            else:
                if len(outputFiles) == 0:
                    return
                filesToOpen.extend(outputFiles)
                SVO_filename = outputFiles[0]
                svo_result_list.append(outputFiles[0])

            # TODO MINO: create normalize_date subdir and outputs
            nDateOutput = SVO_util.normalize_date_svo(SVO_filename, outputSVODir, chartPackage, dataTransformation)
            if nDateOutput != None:
                if len(nDateOutput) > 0:
                    # nDateSVOFilename=nDateOutput[0] #see below; filename commented out
                    filesToOpen.extend(nDateOutput)

    # Stanford CoreNLP OpenIE _____________________________________________________
    if "OpenIE" in package_var and inputFilename[-4:] != ".csv":
        if language_var != "English":
            mb.showwarning(
                title="Language", message="The Stanford CoreNLP OpenIE annotator is only available for English."
            )
            return

        outputFiles = Stanford_CoreNLP_util.CoreNLP_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputSVODir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            "OpenIE",
            False,
            language_var,
            memory_var,
            export_json_var,
            document_length_var,
            limit_sentence_length_var,
            extract_date_from_text_var=extract_date_from_text_var,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
            google_earth_var=google_earth_var,
            location_filename=location_filename,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
                SVO_filename = outputFiles
                svo_result_list.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)
                SVO_filename = outputFiles[0]
                svo_result_list.append(outputFiles[0])

    # spaCY _____________________________________________________

    if spacy_model_util.is_spacy(package_var) and inputFilename[-4:] != ".csv":
        document_length_var = 1
        limit_sentence_length_var = 1000
        annotator = "SVO"
        outputFiles = spaCy_util.spaCy_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputSVODir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            annotator,
            False,
            language,
            memory_var,
            document_length_var,
            limit_sentence_length_var,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
            google_earth_var=google_earth_var,
            location_filename=location_filename,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
                SVO_filename = outputFiles
                svo_result_list.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)
                # the SVO output file is in outputFiles[1] outputFiles[0] contains the CoNLL parser output
                SVO_filename = outputFiles[1]
                svo_result_list.append(outputFiles[1])

    # Stanza _____________________________________________________

    if package_var == "Stanza" and inputFilename[-4:] != ".csv":
        document_length_var = 1
        limit_sentence_length_var = 1000
        annotator = ["SVO"]
        outputFiles = Stanza_util.Stanza_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputSVODir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            annotator,
            False,
            language_list,
            memory_var,
            document_length_var,
            limit_sentence_length_var,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
            google_earth_var=google_earth_var,
            location_filename=location_filename,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
                SVO_filename = outputFiles
                svo_result_list.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)
                # the SVO output file is in outputFiles[1] outputFiles[0] contains the CoNLL parser output
                if len(outputFiles) > 1:
                    SVO_filename = outputFiles[1]
                    svo_result_list.append(outputFiles[1])
                elif len(outputFiles) > 0:
                    # Fallback: use the only file returned
                    SVO_filename = outputFiles[0]
                    svo_result_list.append(outputFiles[0])
                else:
                    # No files returned — SVO extraction failed
                    mb.showwarning(
                        title="SVO Extraction Error",
                        message="SVO extraction failed to produce output files.\n\nPlease check your input data and try again.",
                    )
                    return

    # -------------------------------------------------------------------------------------------------------------------------------------
    # Lemmatizing and Filtering SVO for all packages

    SVO_lemmatized_filename = ""
    SVO_filtered_filename = ""
    if len(svo_result_list) > 0:
        if (
            lemmatize_subjects
            or lemmatize_verbs
            or lemmatize_objects
            or filter_subjects
            or filter_verbs
            or filter_objects
        ):
            output = SVO_util.lemmatize_filter_svo(
                window,
                SVO_filename,
                filter_subjects,
                filter_verbs,
                filter_objects,
                subject_filePath,
                verb_filePath,
                object_filePath,
                lemmatize_subjects,
                lemmatize_verbs,
                lemmatize_objects,
                outputSVOSVODir,
                chartPackage,
                dataTransformation,
            )
            if output != None:
                if "English" in language:  # SVO filtered by WordNet are available for English only
                    if lemmatize_subjects or lemmatize_verbs or lemmatize_objects:
                        SVO_lemmatized_filename = output[0]
                    if filter_subjects or filter_verbs or filter_objects:
                        SVO_filtered_filename = output[1]
                else:
                    SVO_lemmatized_filename = output[0]
                # filesToOpen.extend(output)
                if SVO_lemmatized_filename != "":
                    svo_result_list.append(SVO_lemmatized_filename)
                if SVO_filtered_filename != "":
                    svo_result_list.append(SVO_filtered_filename)

        # WordNet is only available for English
        if language_var == "English" and (lemmatize_subjects or lemmatize_verbs or lemmatize_objects):
            # outputFiles[0] is the filename with lemmatized SVO values
            # we want to aggregate with WordNet the verbs in column 'V'
            # check that SVO output file contains records
            nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(
                SVO_lemmatized_filename, encodingValue="utf-8"
            )
            if nRecords > 1:
                # outputWNDir is created in SVO_util
                # # create a subdirectory of the output SVO directory for filtered SVOs
                # # filtered SVOs are stored in the WordNet directory
                outputWNDir = IO_files_util.make_output_subdirectory("", "", outputSVODir, label="WordNet", silent=True)
                # outputWNDir = outputSVODir + os.sep + 'WordNet'
                outputFilename = IO_csv_util.extract_from_csv(
                    SVO_lemmatized_filename, outputSVODir, "", ["Subject (S)", "Object (O)"]
                )
                # the WordNet installation directory, WordNetDir,  is now checked in aggregate_GoingUP
                WordNetDir = ""
                output = semantic_aggregation_WordNet_util.aggregate_GoingUP(
                    WordNetDir,
                    outputFilename,
                    outputWNDir,
                    config_filename,
                    "NOUN",
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    language_var,
                )
                os.remove(outputFilename)
                if output != None and output != "":
                    filesToOpen.extend(output)
                if lemmatize_verbs:
                    outputFilename = IO_csv_util.extract_from_csv(
                        SVO_lemmatized_filename, outputWNDir, "", ["Verb (V)"]
                    )
                    output = semantic_aggregation_WordNet_util.aggregate_GoingUP(
                        WordNetDir,
                        outputFilename,
                        outputWNDir,
                        config_filename,
                        "VERB",
                        openOutputFiles,
                        chartPackage,
                        dataTransformation,
                        language_var,
                    )
                    os.remove(outputFilename)
                    if output != None and output != "":
                        filesToOpen.extend(output)

        else:
            reminders_util.checkReminder(
                scriptName, reminders_util.title_options_no_SVO_records, reminders_util.message_no_SVO_records, True
            )

    reminders_util.checkReminder(
        scriptName,
        reminders_util.title_options_SVO_Inferred_Subject_Passive,
        reminders_util.message_SVO_Inferred_Subject_Passive,
        True,
    )
    # the SVO script can take in input a csv SVO file previously computed (in which case the filename will contain SVO_): inputFilename
    # results currently produced are in svo_result_list

    if inputFilename[-4:] == ".csv":
        svo_result_list.append(inputFilename)
        SVO_filename = inputFilename

    # '@#' is an internal social-actor flag prepended to Subjects upstream (Stanford_CoreNLP_util) and
    # consumed by the lemmatize/filter logic; it must NEVER reach a chart. lemmatize_filter_svo strips it
    # from its own outputs, but the raw/merged SVO files that feed the network, Sankey, sunburst and
    # treemap visualizations can still carry it. This is the single chokepoint through which every charted
    # file passes, so strip '@#' from all of them here (filtering has already used it by now).
    import pandas as pd

    for _svo_file in svo_result_list:
        try:
            if _svo_file and str(_svo_file).lower().endswith(".csv") and os.path.isfile(_svo_file):
                _df = csv_words_util.read_csv(_svo_file, encoding="utf-8", on_bad_lines="skip")
                _changed = False
                for _col in ("Subject (S)", "Object (O)"):
                    if _col in _df.columns and _df[_col].astype(str).str.contains("@#", regex=False).any():
                        _df[_col] = _df[_col].astype(str).str.replace("@#", "", regex=False)
                        _changed = True
                if _changed:
                    _df.to_csv(_svo_file, encoding="utf-8", index=False)
        except Exception as e:
            print("Warning: could not strip the internal @# marker from", _svo_file, "-", str(e))

    if ("SVO_" in inputFilename) or (len(svo_result_list) > 0):
        i = 0
        for f in svo_result_list:
            head, tail = os.path.split(svo_result_list[i])
            tempOutputDir = head
            # an SVO csv given as input: its network, Sankey and wordclouds go in this run's output folder,
            # not beside the input (which left the new output folder empty)
            if inputFilename and os.path.normcase(os.path.abspath(svo_result_list[i])) == os.path.normcase(
                os.path.abspath(inputFilename)
            ):
                tempOutputDir = outputSVODir
            # Gephi network graphs _________________________________________________
            if gephi_var:
                import charts_util
                import Gephi_util

                # i = 0
                # previous svo csv files can be entered in input to display networks, wordclouds or GIS maps
                if inputFilename[-4:] == ".csv":
                    fileBase = os.path.basename(inputFilename)[0:-4]
                    nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(
                        inputFilename, encodingValue="utf-8"
                    )
                    if nRecords > 1:  # including headers; file is empty
                        gexf_file = Gephi_util.create_gexf(
                            window,
                            fileBase,
                            tempOutputDir,
                            inputFilename,
                            "Subject (S)",
                            "Verb (V)",
                            "Object (O)",
                            "Sentence ID",
                        )
                        if gexf_file != None and gexf_file != "":
                            filesToOpen.append(gexf_file)
                        # the same network in the browser, no Gephi needed (#566)
                        filesToOpen.extend(
                            charts_util.network_graph_visjs(
                                inputFilename, tempOutputDir, "Subject (S)", "Verb (V)", "Object (O)", gexf=False
                            )
                        )
                    else:
                        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(svo_result_list[0])
                        if nRecords > 1:  # including headers; file is empty
                            gexf_file = Gephi_util.create_gexf(
                                window,
                                fileBase,
                                inputFilename,
                                svo_result_list[0],
                                "Subject (S)",
                                "Verb (V)",
                                "Object (O)",
                                "Sentence ID",
                            )
                            if gexf_file != None and gexf_file != "":
                                filesToOpen.append(gexf_file)
                            # the same network in the browser, no Gephi needed (#566)
                            filesToOpen.extend(
                                charts_util.network_graph_visjs(
                                    svo_result_list[0],
                                    tempOutputDir,
                                    "Subject (S)",
                                    "Verb (V)",
                                    "Object (O)",
                                    gexf=False,
                                )
                            )

                    Sankey_limit1_var = 5
                    Sankey_limit2_var = 10
                    Sankey_limit3_var = 20
                    three_way_Sankey = True

                    output_label = "sankey"
                    outputFilename_sankey = IO_files_util.generate_output_file_name(
                        inputFilename, inputDir, tempOutputDir, ".html", output_label
                    )
                    outputFiles = charts_util.Sankey(
                        inputFilename,
                        outputFilename_sankey,
                        "Subject (S)",
                        Sankey_limit1_var,
                        "Verb (V)",
                        Sankey_limit2_var,
                        three_way_Sankey,
                        "Object (O)",
                        Sankey_limit3_var,
                    )

                    if outputFiles != None:
                        if isinstance(outputFiles, str):
                            filesToOpen.append(outputFiles)
                        else:
                            filesToOpen.extend(outputFiles)

                else:  # txt input file
                    # for f in svo_result_list:
                    nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(f)
                    if nRecords > 1:  # including headers; file is empty
                        # keep separate in case you want to export the 3 Gephi files
                        #   (normal, lemma, filtered) to different folders
                        #   now exported to the main SVO subdir
                        # if 'SVO_lemma' in svo_result_list[i]:
                        #     # tempOutputDir = outputSVOSVODir
                        # elif 'SVO_filter' in svo_result_list[i]:
                        #     # tempOutputDir = outputSVOSVODir
                        # else:
                        #     tempOutputDir = outputSVOSVODir
                        # using Sentence ID as a proxy of a date variable to create a dynamic network graph
                        gexf_file = Gephi_util.create_gexf(
                            window,
                            os.path.basename(f)[:-4],
                            tempOutputDir,
                            f,
                            "Subject (S)",
                            "Verb (V)",
                            "Object (O)",
                            "Sentence ID",
                        )
                        if "CoreNLP" in f or "spaCy" in f or "Stanza" in f:
                            if gexf_file != None and gexf_file != "":
                                filesToOpen.append(gexf_file)
                            # the same network in the browser, no Gephi needed (#566)
                            filesToOpen.extend(
                                charts_util.network_graph_visjs(
                                    f, tempOutputDir, "Subject (S)", "Verb (V)", "Object (O)", gexf=False
                                )
                            )

                        if not save_intermediate_file:
                            inputDocs = IO_files_util.getFileList(
                                inputFilename, inputDir, fileType=".txt", silent=False, configFileName=config_filename
                            )

                            # gexf_files = [os.path.join(outputDir, f) for f in os.listdir(tempOutputDir) if
                            gexf_files = [os.path.join(outputDir, f) for f in inputDocs if f.endswith(".gexf")]
                            for f in gexf_files:
                                if (
                                    "CoreNLP" not in f and "spaCy" not in f and "Stanza" not in f
                                ):  # CoreNLP accounts for both ++ and OpenIE
                                    os.remove(f)

                        output_label = "sankey"
                        Sankey_limit1_var = 5
                        Sankey_limit2_var = 10
                        Sankey_limit3_var = 20
                        three_way_Sankey = True

                        outputFilename_sankey = IO_files_util.generate_output_file_name(
                            f, inputDir, tempOutputDir, ".html", output_label
                        )
                        outputFiles = charts_util.Sankey(
                            f,
                            outputFilename_sankey,
                            "Subject (S)",
                            Sankey_limit1_var,
                            "Verb (V)",
                            Sankey_limit2_var,
                            three_way_Sankey,
                            "Object (O)",
                            Sankey_limit3_var,
                        )

                        if outputFiles != None:
                            if isinstance(outputFiles, str):
                                filesToOpen.append(outputFiles)
                            else:
                                filesToOpen.extend(outputFiles)

            # wordcloud  _________________________________________________

            if wordcloud_var:
                import wordclouds_util

                # i = 0
                wordcloud_title = "Wordcloud of Subject (red), Verb (blue), Object (green)"
                if inputFilename[-4:] == ".csv":
                    nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(inputFilename)
                    if nRecords > 1:  # including headers; file is empty
                        myfile = IO_files_util.openCSVFile(inputFilename, "r")
                        outputFiles = wordclouds_util.SVOWordCloud(
                            myfile,
                            inputFilename,
                            tempOutputDir,
                            transformed_image_mask="",
                            wordcloud_title=wordcloud_title,
                            prefer_horizontal=0.9,
                        )
                        myfile.close()
                        filesToOpen.append(outputFiles)
                else:
                    # for f in svo_result_list:
                    nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(f)
                    if nRecords > 1:  # including headers; file is empty
                        myfile = IO_files_util.openCSVFile(f, "r")
                        # keep separate in case you want to export the 3 Gephi files
                        #   (normal, lemma, filtered) to different folders
                        #   now exported to the main SVO subdir
                        # if 'SVO_lemma' in svo_result_list[i]:
                        #     # tempOutputDir = outputWNDir
                        #     tempOutputDir = outputSVOSVODir
                        # elif 'SVO_filter' in svo_result_list[i]:
                        #     # tempOutputDir = outputSVOFilterDir
                        #     tempOutputDir = outputSVOSVODir
                        # else:
                        #     tempOutputDir = outputSVOSVODir
                        # wordcloud_title = 'Wordcloud of Subject (red), Verb (blue), Object (green)'

                        outputFiles = wordclouds_util.SVOWordCloud(
                            myfile,
                            f,
                            tempOutputDir,
                            transformed_image_mask="",
                            wordcloud_title=wordcloud_title,
                            prefer_horizontal=0.9,
                        )
                        myfile.close()
                        if "CoreNLP" in f or "OpenIE" in f or "spaCy" in f or "Stanza" in f:
                            filesToOpen.append(outputFiles)
                    # i +=1

            i += 1

        # GIS maps _____________________________________________________

        if google_earth_var:
            # auto-pick the geocoder silently: Google only if a key is already configured,
            # otherwise Nominatim (no "enter API key" nag for users without a Google key)
            if GIS_pipeline_util.has_google_api_key("Google-geocode-API_config.csv"):
                geocoder = "Google"
            else:
                geocoder = "Nominatim"
            if os.path.isfile(location_filename):
                reminders_util.checkReminder(
                    scriptName, reminders_util.title_options_geocoder, reminders_util.message_geocoder, True
                )
                # locationColumnNumber where locations are stored in the csv file; any changes to the columns will result in error
                date_present = (extract_date_from_text_var == True) or (filename_embeds_date_var == True)
                country_bias = ""
                area_var = ""
                restrict = False
                for location_filename in outputLocations:
                    outputFiles = GIS_pipeline_util.GIS_pipeline(
                        GUI_util.window,
                        config_filename,
                        location_filename,
                        inputDir,
                        outputGISDir,
                        # 'Nominatim', 'Google Earth Pro & Google Maps', chartPackage, dataTransformation,
                        geocoder,
                        "Google Earth Pro & Google Maps & Python folium pin map & heatmap",
                        chartPackage,
                        dataTransformation,
                        date_present,
                        country_bias,
                        area_var,
                        restrict,
                        "Location",
                        "utf-8",
                        0,
                        1,
                        [""],
                        [""],  # group_var, group_number_var, group_values_entry_var_list, group_label_entry_var_list,
                        ["Pushpins"],
                        ["red"],  # icon_var_list, specific_icon_var_list,
                        [0],
                        ["1"],
                        [0],
                        [""],  # name_var_list, scale_var_list, color_var_list, color_style_var_list,
                        [1],
                        [1],
                    )  # bold_var_list, italic_var_list

                    if outputFiles != None:
                        if isinstance(outputFiles, str):
                            filesToOpen.append(outputFiles)
                        else:
                            filesToOpen.extend(outputFiles)

    if map_characters_var and len(svo_result_list) > 0:
        import pandas as pd

        import charts_util as charts_util_mc

        # Prefer the FILTERED SVO (social actors only) when a subject filter was applied, so the moving
        # characters are genuine social actors rather than EVERY subject (verbs, abstract nouns, pronouns,
        # passive-inferred placeholders). The filtered file keeps the Location column. Fall back to the raw
        # SVO when no filter was applied.
        if filter_subjects and SVO_filtered_filename and os.path.isfile(SVO_filtered_filename):
            svo_file = SVO_filtered_filename
        else:
            svo_file = svo_result_list[0]
        try:
            svo_df = csv_words_util.read_csv(svo_file, encoding="utf-8", on_bad_lines="skip")
        except Exception:
            svo_df = pd.DataFrame()
        if "Subject (S)" in svo_df.columns and "Location" in svo_df.columns:
            pairs = []
            for _, row in svo_df.iterrows():
                subj = str(row.get("Subject (S)", "")).strip()
                locs = str(row.get("Location", "")).strip()
                if subj and subj != "nan" and subj != "?" and locs and locs != "nan":
                    doc = row.get("Document", "")
                    sent_id = row.get("Sentence ID", "")
                    for loc in locs.split(";"):
                        loc = loc.strip()
                        if loc:
                            pairs.append({"Entity": subj, "Location": loc, "Document": doc, "Sentence ID": sent_id})
            if pairs:
                pair_df = pd.DataFrame(pairs)
                mc_output = IO_files_util.generate_output_file_name(
                    inputFilename, inputDir, outputSVODir, ".csv", "SVO_character-movement"
                )
                pair_df.to_csv(mc_output, index=False, encoding="utf-8")
                filesToOpen.append(mc_output)
                mapFiles = charts_util_mc.animated_migration_map(mc_output, outputSVODir, "Entity", "Location")
                if mapFiles:
                    filesToOpen.extend(mapFiles if isinstance(mapFiles, list) else [mapFiles])
            else:
                mb.showwarning(
                    "No character movement",
                    "No SVO rows have both a Subject and a Location.\n\nThe animated character movement map requires sentences where a social actor appears with a location.",
                )

    if compare_svo_var:
        compare_initialdir = GUI_util.output_dir_path.get()
        file_a = tk.filedialog.askopenfilename(
            title="Select FIRST SVO csv file (e.g., CoreNLP)",
            initialdir=compare_initialdir,
            filetypes=[("csv files", "*.csv")],
        )
        if file_a:
            if "SVO" not in os.path.basename(file_a):
                mb.showwarning(
                    title="Wrong file",
                    message='The selected file does not appear to be an SVO csv file. SVO output filenames contain "SVO" (e.g., SVO_spaCy, SVO_Stanza, SVO_CoreNLP).\n\nPlease, select an SVO csv file and try again.',
                )
            else:
                file_b = tk.filedialog.askopenfilename(
                    title="Select SECOND SVO csv file (e.g., Stanza)",
                    initialdir=os.path.dirname(file_a),
                    filetypes=[("csv files", "*.csv")],
                )
                if file_b:
                    if "SVO" not in os.path.basename(file_b):
                        mb.showwarning(
                            title="Wrong file",
                            message='The selected file does not appear to be an SVO csv file. SVO output filenames contain "SVO" (e.g., SVO_spaCy, SVO_Stanza, SVO_CoreNLP).\n\nPlease, select an SVO csv file and try again.',
                        )
                    else:
                        compareFiles = SVO_compare_util.compare(file_a, file_b, GUI_util.output_dir_path.get())
                        if compareFiles:
                            filesToOpen.extend(compareFiles)

    # generate subset of files to be opened

    if openOutputFiles == True and len(filesToOpen) > 0:
        filesToOpenSubset = []
        filtering_enabled = filter_subjects_var.get() or filter_verbs_var.get() or filter_objects_var.get()

        # If filtering is enabled, focus on filtered results; otherwise show main SVO results
        if filtering_enabled:
            filesToOpenSubset.append(SVO_filtered_filename)
        else:
            filesToOpenSubset.append(SVO_filename)

        # Prioritize main visualizations: GIS maps, networks, wordclouds (lemmatized only), Sankey charts, HTML files
        main_viz_files = []
        kml_files = []
        for file in filesToOpen:
            # Skip raw SVO wordcloud (keep only lemmatized version)
            if "SVO_Stanza" in file and file.endswith(".png"):
                continue
            # Prioritize: .kml (GIS), .gexf (network), .png (lemmatized wordcloud), .html (Sankey/charts)
            if file.endswith(".kml"):
                kml_files.append(file)
            elif file.endswith(".gexf") or file.endswith(".png") or file.endswith(".html"):
                main_viz_files.append(file)
        # Add KML files first (GIS maps are important for SVO context)
        main_viz_files = kml_files + main_viz_files

        # Add main visualizations first (limit to max 10 total with SVO file)
        max_additional = max(0, 10 - len(filesToOpenSubset))
        filesToOpenSubset.extend(main_viz_files[:max_additional])

        filesToOpenSubset_string = ", \n   ".join(filesToOpenSubset)
        print(
            "Subset of the "
            + str(len(filesToOpenSubset))
            + " SVO files from the different subfolders to be opened:\n   "
            + str(filesToOpenSubset_string)
        )
        # SVO can produce a very large number of files. When the subset is still > 10, trim it
        # but KEEP the key visualizations: the main SVO file, the Google Earth KML, and the Folium
        # maps - prioritizing the dynamic Folium-time map so a dated corpus auto-opens it.
        if len(filesToOpenSubset) > 10:
            trimmed = [SVO_filename]
            folium_time = [f for f in filesToOpen if str(f).endswith(".html") and "Folium-time" in str(f)]
            kml_files = [f for f in filesToOpen if str(f).endswith(".kml")]
            folium_other = [
                f
                for f in filesToOpen
                if str(f).endswith(".html") and "Folium" in str(f) and "Folium-time" not in str(f)
            ]
            for grp in (folium_time, kml_files, folium_other):
                for f in grp:
                    if f not in trimmed:
                        trimmed.append(f)
            filesToOpenSubset = trimmed[:10]
        IO_files_util.OpenOutputFiles(
            GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName, filesToOpenSubset
        )

    # one line instead of a console message per chart: how many charts were auto-switched to heatmaps
    statistics_csv_util.report_chart_shape_switches()


# the values of the GUI widgets MUST be entered in the command as widget.get() otherwise they will not be updated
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
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display


# the long title set the window's width (1,330 px); the subtitle says the rest (as Coreference, batch 3)
GUI_label = "Graphical User Interface (GUI) for Subject-Verb-Object (SVO) Extraction"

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
config_input_output_numeric_options = [6, 1, 0, 1]

head, scriptName = os.path.split(os.path.basename(__file__))
config_filename = "NLP_default_IO_config.csv"
GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

# location of this src python file
scriptPath = GUI_IO_util.scriptPath
NLPPath = GUI_IO_util.NLPPath

window = GUI_util.window

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path


subject_filePath = GUI_IO_util.wordLists_libPath + os.sep + "social-actor-list.csv"
verb_filePath = GUI_IO_util.wordLists_libPath + os.sep + "social-action-list.csv"
object_filePath = GUI_IO_util.wordLists_libPath + os.sep + "social-actor-list.csv"


def clear(e):
    coref_var.set(0)
    manual_coref_var.set(0)
    for role, (f_var, _path, l_var) in filter_dicts.items():
        l_var.set(1)
        f_var.set(0 if role == "Object" else 1)
        set_dict_path(role, os.path.join(GUI_IO_util.wordLists_libPath, DEFAULT_DICT[role]))
    filter_fit()
    gephi_var.set(1)
    wordcloud_var.set(1)
    check_NER()
    compare_svo_var.set(0)
    map_characters_var.set(0)
    gender_var.set(0)
    quote_var.set(0)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

package_display_area_value = tk.StringVar()
language_var = tk.StringVar()
language_list = []
coref_var = tk.IntVar()

manual_coref_var = tk.IntVar()
package_var = tk.StringVar()
normalized_NER_date_extractor_var = tk.IntVar()
gender_var = tk.IntVar()
quote_var = tk.IntVar()
SRL_var = tk.IntVar()
filter_subjects_var = tk.IntVar()
filter_objects_var = tk.IntVar()
filter_verbs_var = tk.IntVar()
subjects_dict_path_var = tk.StringVar()
verbs_dict_path_var = tk.StringVar()
objects_dict_path_var = tk.StringVar()
lemmatize_subjects_var = tk.IntVar()
lemmatize_objects_var = tk.IntVar()
lemmatize_verbs_var = tk.IntVar()
gephi_var = tk.IntVar()
wordcloud_var = tk.IntVar()
google_earth_var = tk.IntVar()

language = ""


# the file checker was a full-width button, and SRL a tick that only opened its window on Run (it ran no SVO): both in
# "Open another tool", with Coreference and GIS (1.6.58, as in Parsers & annotators and NER)
OTHER_TOOLS = GUI_IO_util.other_tools(
    "file_checker_converter_cleaner_main.py",
    "coreference_main.py",
    "GIS_main.py",
)
# the downloaded NLP Suite cannot set up SRL (it needs its own conda Python 3.8 environment)
if not IO_libraries_util.downloaded_build():
    OTHER_TOOLS.update(GUI_IO_util.other_tools("SRL_main.py"))
other_tool_var = tk.StringVar()
other_tool_flag = tk.IntVar()


def open_other_tool(*_):
    script = OTHER_TOOLS.get(other_tool_var.get())
    if script:
        run_script_util.run_script(script)


other_tool_var.trace_add("write", open_other_tool)
_, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    other_tool_var,
    other_tool_flag,
    text_info="Open another tool of the NLP Suite. It opens at once, without Run.\n\nFile checking & cleaning: "
    "utf-8 compliance of your corpus, sentence length, non-ASCII apostrophes & quotes and % to percent; non utf-8 "
    "compliant texts are likely to lead to code breakdown.\n\nSemantic Role Labeling (SRL) identifies, for every "
    "verb (predicate) in a sentence, WHO did WHAT to WHOM (ARG0 the Agent, ARG1 the Patient, ARG2 the Recipient, "
    "plus Where, When, How and Why): the richer successor to SVO. It runs in its own Python 3.8 engine, set up once "
    "per machine by running  python setup_SRL.py; the downloaded NLP Suite cannot set it up, so it is not listed "
    "there.",
)
SRL_var.set(0)  # read by run(); SRL is opened from "Open another tool" now

# NLP packages & languages ------------------------------------------------------------------------------------------

coref_var.set(0)
CoRef_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Coreference resolution first (pronominal, with the Coreference GUI's package)",
    coref_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    CoRef_checkbox,
    row_help=GUI_IO_util.help_text("SVO", "CoRef_checkbox"),
)

manual_coref_var.set(0)
manual_coref_row = theme.row_frame(GUI_IO_util.tool_parent(window))
manual_coref_checkbox = theme.checkbox(manual_coref_row, "Manually edit the coreferenced document", manual_coref_var)
manual_coref_checkbox.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    manual_coref_row,
    row_help=GUI_IO_util.help_text("SVO", "manual_coref_row"),
)


def activateCoRefOptions(*args):
    # manual editing only for a single file: ticked with coreference, as before; hidden for a corpus (1.6.58)
    if coref_var.get() == 1 and input_main_dir_path.get() == "":
        manual_coref_var.set(1)
    else:
        manual_coref_var.set(0)
    if coref_var.get() == 1 and input_main_dir_path.get() != "":
        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_CoreNLP_coref, reminders_util.message_CoreNLP_coref, True
        )


coref_var.trace_add("write", activateCoRefOptions)
GUI_util.input_main_dir_path.trace_add(
    "write", lambda *_: manual_coref_var.set(0) if input_main_dir_path.get() else None
)
# must trace on input_main_dir_path, rather than inputFilename,
#   because inputFilename is set BEFORE input_main_dir_path in GUI_util and it is not up-to-date
GUI_IO_util.show_when(
    lambda: coref_var.get() and not input_main_dir_path.get(), [coref_var, input_main_dir_path], manual_coref_row
)

# "*" read "All three parsers": run() still reads "*" (1.6.58)
SVO_ALL = "All three parsers (and compare them)"
SVO_PACKAGES = [SVO_ALL, "spaCy", "Stanford CoreNLP", "Stanza", "OpenIE (Stanford CoreNLP)"]
package_var.set("Stanford CoreNLP")
package_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(package_row, "SVO package").pack(side="left", padx=(0, 10))
package_menu = theme.menu_button(package_row, SVO_PACKAGES, package_var)
package_menu.pack(side="left", padx=(0, 12))
# what the popups said (all parsers: the slowest; a language other than English), as a line beside the menu
package_note = theme.label(package_row, "", muted=True, size=12)
package_note.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    package_row,
    row_help=GUI_IO_util.help_text("SVO", "package_row"),
)

# Subjects, Verbs, Objects: one row each, with its Lemmatize and Filter ticks and its dictionary, in place of a 3 x 3
# grid of ticks and file fields under three headers (1.6.58)
filter_dicts = {
    "Subject": [filter_subjects_var, subjects_dict_path_var, lemmatize_subjects_var],
    "Verb": [filter_verbs_var, verbs_dict_path_var, lemmatize_verbs_var],
    "Object": [filter_objects_var, objects_dict_path_var, lemmatize_objects_var],
}
DEFAULT_DICT = {"Subject": "social-actor-list.csv", "Verb": "social-action-list.csv", "Object": "social-actor-list.csv"}


def set_dict_path(role, path):
    global subject_filePath, verb_filePath, object_filePath
    if role == "Subject":
        subject_filePath = path
    elif role == "Verb":
        verb_filePath = path
    else:
        object_filePath = path
    filter_dicts[role][1].set(path)


def choose_dict(role):
    """Another dictionary for a role's filter (it took ticking its Filter twice)."""
    path = tk.filedialog.askopenfilename(
        title="Select INPUT csv " + role + " dictionary filter file",
        initialdir=GUI_IO_util.wordLists_libPath,
        filetypes=[("csv files", "*.csv")],
    )
    if path:
        set_dict_path(role, path)
        filter_dicts[role][0].set(1)


role_rows = {}
filter_checkboxes = {}
lemmatize_checkboxes = {}
ROLE_HELP = {role: GUI_IO_util.help_text("SVO", "role_" + role) for role in ("Subject", "Verb", "Object")}
for _role, _lemma_default, _filter_default in (("Subject", 1, 1), ("Verb", 1, 1), ("Object", 1, 0)):
    _filter_var, _path_var, _lemma_var = filter_dicts[_role]
    _lemma_var.set(_lemma_default)
    _filter_var.set(_filter_default)
    set_dict_path(_role, os.path.join(GUI_IO_util.wordLists_libPath, DEFAULT_DICT[_role]))
    _row = theme.row_frame(GUI_IO_util.tool_parent(window))
    _name = theme.label(_row, _role + "s")
    _name.configure(width=70, anchor="w")
    _name.pack(side="left", padx=(0, 6))
    lemmatize_checkboxes[_role] = theme.checkbox(_row, "Lemmatize", _lemma_var)
    lemmatize_checkboxes[_role].pack(side="left", padx=(0, 12))
    filter_checkboxes[_role] = theme.checkbox(_row, "Filter with", _filter_var)
    filter_checkboxes[_role].pack(side="left", padx=(0, 8))
    _field = theme.file_field(_row, _path_var)
    # the name only: every dictionary is in lib/wordLists, and "in ~/…/lib/wordLists" made the window 971 px wide;
    # the whole path shows on pointing at it
    _field.where.pack_forget()
    _field.pack(side="left", padx=(0, 8))
    theme.button(_row, "Other…", command=lambda r=_role: choose_dict(r)).pack(side="left")
    role_rows[_role] = _row
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        _row,
        row_help=ROLE_HELP[_role] + "\n\nThe filter needs lemmatized words: Filter is greyed while Lemmatize is "
        "unticked. The filters are available only for the English language. Words in MWE, except entitymentions, are "
        "_ separated.\n\nThe dictionary's name shows beside Filter; point at it for the whole path, and its ↗ opens "
        "it. Other… chooses another dictionary." + GUI_IO_util.msg_Esc,
    )


def filter_fit(*_):
    """Filter needs Lemmatize and English: greyed and unticked otherwise (it warned in a popup)."""
    english = "English" in str(language_list) or not language_list
    for role, (f_var, _p, l_var) in filter_dicts.items():
        ok = bool(l_var.get()) and english
        try:
            filter_checkboxes[role].configure(state="normal" if ok else "disabled")
        except tk.TclError:
            return
        if not ok and f_var.get():
            f_var.set(0)


for _f_var, _p, _l_var in filter_dicts.values():
    _l_var.trace_add("write", filter_fit)

# gender and quote/speaker: CoreNLP and English only (popups said so; a pick of either switched the package)
annotators_row = theme.row_frame(GUI_IO_util.tool_parent(window))
gender_var.set(0)
gender_checkbox = theme.checkbox(annotators_row, "S & O gender (CoreNLP)", gender_var)
gender_checkbox.pack(side="left", padx=(0, 18))
quote_var.set(0)
quote_checkbox = theme.checkbox(annotators_row, "S & O quote/speaker (CoreNLP)", quote_var)
quote_checkbox.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    annotators_row,
    row_help=GUI_IO_util.help_text("SVO", "annotators_row"),
)


def activate_annotator(*_):
    # gender/quote are byproducts of the Stanford CoreNLP parse: the package follows (it said so in a popup)
    if (gender_var.get() or quote_var.get()) and package_var.get() != "Stanford CoreNLP":
        package_var.set("Stanford CoreNLP")


gender_var.trace_add("write", activate_annotator)
quote_var.trace_add("write", activate_annotator)

# Visualizations -----------------------------------------------------------------------------------------------------

gephi_var.set(1)
gephi_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Visualize SVO relations (networks, charts and a wordcloud)", gephi_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    gephi_checkbox,
    row_help=GUI_IO_util.help_text("SVO", "gephi_checkbox"),
)
# 'Visualize SVO relations in wordcloud' checkbox removed: conflated into the single 'Visualize SVO
# relations' checkbox above, which now drives both the network graphs and the wordcloud (see run()).
wordcloud_var.set(1)

google_earth_var.set(0)
where_row = theme.row_frame(GUI_IO_util.tool_parent(window))
google_earth_checkbox = theme.checkbox(where_row, "Visualize Where (maps of the locations)", google_earth_var)
google_earth_checkbox.pack(side="left", padx=(0, 12))
where_note = theme.label(where_row, "", muted=True, size=12)
where_note.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    where_row,
    row_help=GUI_IO_util.help_text("SVO", "where_row"),
)


def check_NER():
    """Grey the maps when the package has no NER for the language (a popup said so on the tick)."""
    import Stanza_util

    NER_available = True
    if package_var.get() == "Stanza":
        short_lang_list, long_lang_list = Stanza_util.get_language_list([language])
        if short_lang_list:
            NER_available = Stanza_util.check_Stanza_annotator_availability(
                ["NER"], short_lang_list[0], long_lang_list[0], silent=True
            )
        else:
            # a language Stanza does not have, or its language list could not be downloaded (a new install
            # without internet): the window used to crash as it opened. RUN says which (Stanza_annotate).
            NER_available = False
    # in spaCy all annotators are always available
    try:
        google_earth_checkbox.configure(state="normal" if NER_available else "disabled")
        where_note.configure(text="" if NER_available else "no NER for " + package_var.get() + " in " + str(language))
    except tk.TclError:
        return
    if not NER_available:
        google_earth_var.set(0)


map_characters_var = tk.IntVar()
map_characters_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Map S(ubjects) moving in time and space", map_characters_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    map_characters_checkbox,
    row_help=GUI_IO_util.help_text("SVO", "map_characters_checkbox"),
)
compare_svo_var = tk.IntVar()
compare_svo_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Compare the SVO results of two parsers (two csv files)", compare_svo_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    compare_svo_checkbox,
    row_help=GUI_IO_util.help_text("SVO", "compare_svo_checkbox"),
)


def package_fit(*_):
    """The note beside the package menu, the maps' NER, and what CoreNLP-only options keep (1.6.58)."""
    english = language in ("", "English")
    if package_var.get() == SVO_ALL:
        note = "the slowest: runs the three parsers in turn"
    elif not english:
        note = "rule based, for English: use with caution"
    else:
        note = ""
    try:
        package_note.configure(text=note)
    except tk.TclError:
        return
    # leaving CoreNLP turns gender and quote off: they come from its parse
    if package_var.get() != "Stanford CoreNLP":
        gender_var.set(0)
        quote_var.set(0)
    check_NER()


package_var.trace_add("write", package_fit)

videos_lookup = {"SVO": "https://www.youtube.com/watch?v=QsMD6Kqpjas"}
videos_options = "SVO"

TIPS_lookup = {
    "utf-8 encoding": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Coreference resolution": "TIPS_NLP_Coreference resolution.pdf",
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
    "SVO extraction and visualization": "TIPS_NLP_SVO extraction and visualization.pdf",
    "Stanford CoreNLP (parser, languages, speed and accuracy, memory)": "TIPS_NLP_Stanford CoreNLP.pdf",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)": "TIPS_NLP_Stanford CoreNLP annotators.pdf",
    "Improving SVO output: Multi-Word Expressions (MWE) & Linking Verbs and Light Verbs": "TIPS_NLP_Multi-Word Expressions (MWE) & Linking & Light Verbs.pdf",
    "Stanford CoreNLP enhanced dependencies parser (SVO)": "TIPS_NLP_Stanford CoreNLP enhanced dependencies parser (SVO).pdf",
    "CoNLL table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
    "WordNet": "TIPS_NLP_WordNet.pdf",
    "Google Earth Pro": "TIPS_NLP_GIS_Google Earth Pro.pdf",
    "Google API Key": "TIPS_NLP_GIS_Google API Key.pdf",
    "Geocoding": "TIPS_NLP_GIS_Geocoding.pdf",
    "Geocoding: How to Improve Nominatim": "TIPS_NLP_GIS_Geocoding Nominatim.pdf",
    "Gephi network graphs": "TIPS_NLP_Gephi network graphs.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Excel - Enabling Macros": "TIPS_NLP_Excel Enabling macros.pdf",
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
}
# 'Running from source (Python, Java)': 'TIPS_NLP_Running from source.pdf'}

TIPS_options = (
    "Coreference resolution",
    "utf-8 encoding",
    "Excel - Enabling Macros",
    "Excel smoothing data series",
    "csv files - Problems & solutions",
    "Statistical measures",
    "English Language Benchmarks",
    "Things to do with words: Overall view",
    "SVO extraction and visualization",
    "Stanford CoreNLP (parser, languages, speed and accuracy, memory)",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)",
    "Stanford CoreNLP enhanced dependencies parser (SVO)",
    "Improving SVO output: Multi-Word Expressions (MWE) & Linking Verbs and Light Verbs",
    "CoNLL table",
    "WordNet",
    "Google Earth Pro",
    "Google API Key",
    "Geocoding",
    "Geocoding: How to Improve Nominatim",
    "Gephi network graphs",
)  # , 'Running from source (Python, Java)'


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "SVO")
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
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
    False,
    package_display_area_value,
)


def warnUser(*args):
    reminders_util.checkReminder(
        scriptName, reminders_util.title_options_SVO_default, reminders_util.message_SVO_default, True
    )
    if GUI_util.input_main_dir_path.get() != "":
        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_SVO_corpus, reminders_util.message_SVO_corpus, True
        )


GUI_util.input_main_dir_path.trace_add("write", warnUser)

# outside trace since it is not dependent on corpus type
reminders_util.checkReminder(
    scriptName, reminders_util.title_options_SVO_output, reminders_util.message_SVO_output, True
)

warnUser()


def activate_NLP_options(*args):
    global error, package_basics, package, language, language_var, language_list, y_multiplier_integer
    # after update no display
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = GUI_util.setup_parsers_annotators(y_multiplier_integer, scriptName)
    language_list = [language]
    package_var.set(package)
    # a language other than English: a line beside the package menu in place of a popup, the filters and the
    # CoreNLP-English annotators greyed (1.6.58)
    english = language == "English"
    if english and not filter_subjects_var.get() and not filter_verbs_var.get():
        filter_subjects_var.set(1)
        filter_verbs_var.set(1)
    filter_fit()
    for _checkbox, _var in ((gender_checkbox, gender_var), (quote_checkbox, quote_var)):
        _checkbox.configure(state="normal" if english else "disabled")
        if not english:
            _var.set(0)
    package_fit()


GUI_util.setup_menu.trace_add("write", activate_NLP_options)

activate_NLP_options()

if error:
    # the config could not be read (it is copied from lib/config_defaults when missing): open the setup window,
    # no warning dialog first (future-work, UI overhaul #9)
    print("The parser & language config could not be read: opening the Parser & language setup window.")
    run_script_util.run_script("NLP_setup_package_language_main.py")

# this will display the correct hover-over info after the python call, in case options were changed
(
    error,
    package,
    parsers,
    package_basics,
    language,
    package_display_area_value_new,
    encoding_var,
    export_json_var,
    memory_var,
    document_length_var,
    limit_sentence_length_var,
) = config_util.read_NLP_package_language_config()

check_NER()

# # get the NLP package and language options
# error, package, parsers, package_basics, language, package_display_area_value, encoding_var, export_json_var, memory_var, document_length_var, limit_sentence_length_var = config_util.read_NLP_package_language_config()
# language_var = language
# language_list = [language]
#
# # get the date options from filename
# filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = config_util.get_date_options(
#     config_filename, config_input_output_numeric_options)
# extract_date_from_text_var = 0

# GUI_util.window.focus_force()

GUI_util.window.mainloop()
