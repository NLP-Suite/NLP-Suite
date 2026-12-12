# Combined visualization GUI with tabbed interface
# Merges data_visualization_1_main.py (relational, categorical, temporal)
# and data_visualization_2_main.py (numeric/statistical)

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(GUI_util.window, "data_visualization_main.py", ["os", "tkinter"])
    == False
):
    sys.exit(0)

import os
import tkinter as tk
from tkinter import ttk
import tkinter.messagebox as mb

import GUI_IO_util
import GUI_theme_util as theme
import IO_csv_util
import IO_files_util
import run_script_util

# ── Run functions ──────────────────────────────────────────────────────────────


def runGephi(inputFilename, outputDir, csv_file_relational_field_list, dynamic_network_field_var):
    import Gephi_util

    fileBase = os.path.basename(inputFilename)[0:-4]
    return Gephi_util.create_gexf(
        GUI_util.window,
        fileBase,
        outputDir,
        inputFilename,
        csv_file_relational_field_list[0],
        csv_file_relational_field_list[1],
        csv_file_relational_field_list[2],
        dynamic_network_field_var,
        "abnormal",
    )


def run_relational(
    inputFilename,
    outputDir,
    openOutputFiles,
    relations_menu_var,
    csv_field_relational_var,
    csv_file_relational_field_list,
    dynamic_network_field_var,
    Sankey_limit1_var,
    Sankey_limit2_var,
    Sankey_limit3_var,
):
    import charts_util

    filesToOpen = []
    if inputFilename == "" or os.path.basename(inputFilename)[-4:] != ".csv":
        mb.showwarning(
            "Warning",
            "The visualization options require a csv file in input.\n\nPlease, select a csv file and try again.",
        )
        return
    if relations_menu_var == "":
        mb.showwarning(
            "Warning",
            "Please, use the dropdown menu to select one of the options for visualizing relations: Gephi, Network graph (vis.js), Sankey and try again.",
        )
        return

    outputFilename = ""

    # Gephi
    if relations_menu_var == "*" or relations_menu_var == "Gephi":
        if len(csv_file_relational_field_list) != 3:
            if relations_menu_var == "Gephi":
                mb.showwarning(
                    "Warning",
                    "You must select three csv fields to be used in the computation of the network graph, in the order of node, edge, node (e.g., Subject, Verb, Object).\n\nIf you wish to create a dynamic network graph you can select a fourth field to be used as the dynamic index (e.g., Sentence ID or Date).",
                )
                return
        else:
            try:
                outputFiles = runGephi(
                    inputFilename, outputDir, csv_file_relational_field_list, dynamic_network_field_var
                )
                if outputFiles != None:
                    if isinstance(outputFiles, str):
                        filesToOpen.append(outputFiles)
                    else:
                        filesToOpen.extend(outputFiles)
            except Exception as e:
                if relations_menu_var == "*":
                    print(f"  Gephi skipped (not installed or error): {e}")
                else:
                    mb.showwarning("Warning", f"Gephi error: {e}")
                    return

    # Network graph (vis.js)
    if relations_menu_var == "*" or relations_menu_var == "Network graph (vis.js)":
        if len(csv_file_relational_field_list) != 3:
            if relations_menu_var == "Network graph (vis.js)":
                mb.showwarning(
                    "Warning",
                    "You must select three csv fields to be used in the computation of the network graph, in the order of node, edge, node (e.g., Subject, Verb, Object).\n\nIf you wish to create a dynamic temporal network you can select a fourth field to be used as the dynamic index (e.g., Date).",
                )
                return
        else:
            date_field = dynamic_network_field_var if dynamic_network_field_var else None
            outputFiles = charts_util.network_graph_visjs(
                inputFilename,
                outputDir,
                csv_file_relational_field_list[0],
                csv_file_relational_field_list[1],
                csv_file_relational_field_list[2],
                date_col=date_field,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

    # Sankey
    if relations_menu_var == "*" or relations_menu_var == "Sankey":
        if len(csv_file_relational_field_list) != 2 and len(csv_file_relational_field_list) != 3:
            if relations_menu_var == "Sankey":
                mb.showwarning(
                    "Warning",
                    "You must select 2 or 3 csv fields to be used in the computation of a Sankey chart (e.g., Subject, Verb, Object or Subject, Object).\n\nMake sure to click on the + button after the last selection. Click on the show button to see the current selection.",
                )
                return
        else:
            if len(csv_file_relational_field_list) == 3:
                three_way_Sankey = True
                var3 = csv_file_relational_field_list[2]
            else:
                three_way_Sankey = False
                var3 = None
                Sankey_limit3_var = None
            outputFilename = IO_files_util.generate_output_file_name(
                inputFilename, "", outputDir, ".html", "Sankey", *csv_file_relational_field_list
            )
            outputFiles = charts_util.Sankey(
                inputFilename,
                outputFilename,
                csv_file_relational_field_list[0],
                Sankey_limit1_var,
                csv_file_relational_field_list[1],
                Sankey_limit2_var,
                three_way_Sankey,
                var3,
                Sankey_limit3_var,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

    if openOutputFiles and len(filesToOpen) > 0:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


def run_categorical(
    inputFilename,
    outputDir,
    openOutputFiles,
    categorical_menu_var,
    csv_field_categorical_var,
    case_sensitive_var,
    csv_file_categorical_field_list,
    filter_options_var,
    fixed_param_var,
    rate_param_var,
    base_param_var,
    max_rows_var,
    color_1_style_var,
    color_2_style_var,
    data_transformation_var,
    csv_files_list,
    csv_field_visualization_var,
):
    import charts_util

    filesToOpen = []
    if inputFilename == "" or os.path.basename(inputFilename)[-4:] != ".csv":
        mb.showwarning(
            "Warning",
            "The visualization options require a csv file in input.\n\nPlease, select a csv file and try again.",
        )
        return

    if categorical_menu_var == "":
        mb.showwarning(
            "Warning", "Please, use the dropdown menu to select one of the options for categorical data and try again."
        )
        return

    # Comparative bar charts have their own validation
    if "Comparative" in categorical_menu_var:
        if len(csv_files_list) < 2:
            mb.showwarning(
                "Warning",
                "The 'Comparative bar charts' option requires at least two csv files in input.\n\nPlease, select at least 2 csv files and try again.",
            )
            return
        if csv_field_visualization_var == "":
            mb.showwarning(
                "Warning", "No Y-axis variable has been selected.\n\nPlease, select a Y-axis variable and try again."
            )
            return
        outputFiles = charts_util.comparative_bar_charts(csv_files_list, outputDir, csv_field_visualization_var)
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)
        if openOutputFiles and len(filesToOpen) > 0:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)
        return

    if len(csv_file_categorical_field_list) < 2:
        mb.showwarning(
            "Warning",
            "You must have at least 2 sets of csv file search field and search values to produce meaningful "
            + categorical_menu_var
            + " charts.\n\nPlease, select another combination of csv file field and search values and try again.",
        )
        return
    if csv_field_categorical_var == "":
        mb.showwarning(
            "Warning",
            "The categorical data visualization functions require a set of comma-separated entries to be used in the search (could be parts of a filenames, if the Document field is selected).\n\nPlease, enter value(s) and try again.",
        )
        return

    label = csv_field_categorical_var
    outputFilename = ""

    # Colormap
    if "*" in categorical_menu_var or "Colormap" in categorical_menu_var:
        all_fields = []
        intermediate_fields = []
        for i in range(len(csv_file_categorical_field_list)):
            if i > 0 and i < len(csv_file_categorical_field_list) - 1:
                intermediate_fields.append(csv_file_categorical_field_list[i][0].split("|")[0])
            all_fields.append(csv_file_categorical_field_list[i][0].split("|")[0])
        all_fields_str = ", ".join(all_fields)
        intermediate_fields_str = ", ".join(intermediate_fields)
        mb.showwarning(
            title="Search values",
            message="You have entered "
            + str(len(csv_file_categorical_field_list))
            + ' different search fields: "'
            + all_fields_str
            + '".'
            + '\n\nThe first selected field "'
            + csv_file_categorical_field_list[0][0].split("|")[0]
            + '" will be used as the GroupBy field.'
            + '\n\nThe last field "'
            + csv_file_categorical_field_list[len(csv_file_categorical_field_list) - 1][0].split("|")[0]
            + '" will be used as the field whose values will be displayed.'
            + '\n\nAll other intermediate fields "'
            + intermediate_fields_str
            + '" will be used as the conditional WHERE clause.',
        )
        params = [max_rows_var, color_1_style_var, color_2_style_var, data_transformation_var]
        outputFiles = charts_util.colormap(inputFilename, outputDir, csv_file_categorical_field_list, params)
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    if filter_options_var == "No filtering":
        fixed_param_var_val = None
        rate_param_var_val = None
        base_param_var_val = None
    elif filter_options_var == "Fixed parameter":
        fixed_param_var_val = fixed_param_var
        rate_param_var_val = None
        base_param_var_val = None
    else:
        fixed_param_var_val = None
        rate_param_var_val = rate_param_var
        base_param_var_val = base_param_var

    # Sunburst
    if "*" in categorical_menu_var:
        chart_type = 3
    if "*" in categorical_menu_var or "Sunburst" in categorical_menu_var:
        chart_type = 1
        outputFiles = charts_util.Sunburst_Treemap(
            inputFilename,
            outputFilename,
            outputDir,
            csv_file_categorical_field_list,
            chart_type,
            fixed_param_var_val,
            rate_param_var_val,
            base_param_var_val,
            filter_options_var,
            case_sensitive_var,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # Stacked bar / Grouped bar
    if "*" in categorical_menu_var or "Stacked bar" in categorical_menu_var or "Grouped bar" in categorical_menu_var:
        if len(csv_file_categorical_field_list) < 2:
            mb.showwarning(
                "Warning",
                "The bar chart requires at least 2 csv file fields: one for the groups (rows) and one for the segments (colors).\n\nPlease, select at least 2 fields and try again.",
            )
        else:
            group_field = csv_file_categorical_field_list[0][0].split("|")[0]
            segment_field = csv_file_categorical_field_list[1][0].split("|")[0]
            is_grouped = "Grouped" in categorical_menu_var
            outputFile = charts_util.stacked_bar_from_csv(
                inputFilename, outputDir, group_field, segment_field, grouped=is_grouped
            )
            if outputFile:
                filesToOpen.append(outputFile)
            if "*" in categorical_menu_var:
                outputFile2 = charts_util.stacked_bar_from_csv(
                    inputFilename, outputDir, group_field, segment_field, grouped=not is_grouped
                )
                if outputFile2:
                    filesToOpen.append(outputFile2)

    # Waffle chart
    if "*" in categorical_menu_var or "Waffle" in categorical_menu_var:
        if len(csv_file_categorical_field_list) < 1:
            mb.showwarning(
                "Warning",
                "The waffle chart requires at least 1 csv file field.\n\nPlease, select a categorical field and try again.",
            )
        else:
            category_field = csv_file_categorical_field_list[0][0].split("|")[0]
            outputFile = charts_util.waffle_chart(inputFilename, outputDir, category_field)
            if outputFile:
                filesToOpen.append(outputFile)

    # Treemap
    if "Treemap" in categorical_menu_var:
        chart_type = 0
        outputFiles = charts_util.Sunburst_Treemap(
            inputFilename,
            outputFilename,
            outputDir,
            csv_file_categorical_field_list,
            chart_type,
            fixed_param_var_val,
            rate_param_var_val,
            base_param_var_val,
            filter_options_var,
            case_sensitive_var,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    if openOutputFiles and len(filesToOpen) > 0:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


def run_temporal(
    inputFilename,
    outputDir,
    openOutputFiles,
    temporal_menu_var,
    csv_field_relational_var,
    time_mapper_field_var,
    date_format_var,
    time_var,
    cumulative_var,
    timeline_Y_axis_var,
    timeline_date_var,
    calendar_date_var,
    calendar_value_var,
):
    import charts_util

    filesToOpen = []
    if inputFilename == "" or os.path.basename(inputFilename)[-4:] != ".csv":
        mb.showwarning(
            "Warning",
            "The visualization options require a csv file in input.\n\nPlease, select a csv file and try again.",
        )
        return

    if "Time mapper" in temporal_menu_var:
        outputFilename = IO_files_util.generate_output_file_name(inputFilename, "", outputDir, ".html", "timeMapper")
        monthly = False
        yearly = False
        if time_var == "Monthly":
            monthly = True
        elif time_var == "Yearly":
            yearly = True

        date_col = time_mapper_field_var if time_mapper_field_var else None
        outputFiles = charts_util.TimeMapper(
            inputFilename,
            outputFilename,
            csv_field_relational_var,
            date_format_var,
            cumulative_var,
            monthly,
            yearly,
            date_col=date_col,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    elif "Calendar" in temporal_menu_var:
        if calendar_date_var == "":
            mb.showwarning("Warning", "No date field has been selected.\n\nPlease, select a date field and try again.")
            return
        value_col = calendar_value_var if calendar_value_var else None
        outputFile = charts_util.heatmap_calendar(
            inputFilename, outputDir, calendar_date_var, value_col=value_col, date_format=date_format_var
        )
        if outputFile:
            filesToOpen.append(outputFile)

    elif "Timeline" in temporal_menu_var:
        if timeline_Y_axis_var == "":
            mb.showwarning(
                "Warning", "No Y-axis variable has been selected.\n\nPlease, select a Y-axis variable and try again."
            )
            return
        if timeline_date_var == "":
            mb.showwarning(
                "Warning",
                "No date field has been selected for the X-axis.\n\nPlease, select a date field and try again.",
            )
            return

        headers = IO_csv_util.get_csvfile_headers(inputFilename)
        col_num = IO_csv_util.get_columnNumber_from_headerValue(headers, timeline_Y_axis_var, inputFilename)
        columns_to_be_plotted_yAxis = [[col_num, col_num]]

        outputFiles = charts_util.run_all(
            columns_to_be_plotted_yAxis,
            inputFilename,
            outputDir,
            outputFileLabel="",
            chartPackage=GUI_util.charts_package_options_widget.get(),
            dataTransformation=GUI_util.data_transformation_options_widget.get(),
            chart_type_list=["Line"],
            chart_title=timeline_Y_axis_var + " over Time",
            column_xAxis_label_var=timeline_date_var,
            hover_info_column_list=[],
            count_var=1,
            complete_sid=False,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    if openOutputFiles and len(filesToOpen) > 0:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


def run_numeric(
    inputFilename,
    outputDir,
    openOutputFiles,
    visualizations_menu_var,
    csv_field_visualization_var,
    X_axis_var,
    csv_file_field_Y_axis_list,
    points_var,
    split_data_byCategory_var,
    csv_field_boxplot_var,
    csv_field_boxplot_color_var,
    X_axis_bubble_var,
    color_1_style_var,
    histogram_nbins_var,
    histogram_category_var,
    histogram_marginal_var,
    violin_points_var,
    violin_category_var,
):
    import charts_util

    filesToOpen = []
    if inputFilename == "" or os.path.basename(inputFilename)[-4:] != ".csv":
        mb.showwarning(
            "Warning",
            "The visualization options require a csv file in input.\n\nPlease, select a csv file and try again.",
        )
        return

    config_filename = GUI_util.config_filename_selected_config.get()

    if "Boxplot" in visualizations_menu_var:
        if csv_field_visualization_var == "":
            mb.showwarning(
                "Warning", "No Y-axis variable has been selected.\n\nPlease, select a Y-axis variable and try again."
            )
            return
        if split_data_byCategory_var and csv_field_boxplot_var == "":
            mb.showwarning(
                "Warning",
                'You ticked "Split data by category" but selected no category csv file field.\n\nPlease, select the categorical csv file field to split the data by (or untick "Split data by category") and try again.',
            )
            return
        outputFilename = IO_files_util.generate_output_file_name(
            inputFilename, "", outputDir, ".html", "boxplot", csv_field_visualization_var
        )
        outputFiles = charts_util.boxplot(
            inputFilename,
            outputFilename,
            csv_field_visualization_var,
            points=points_var,
            bycategory=split_data_byCategory_var,
            category=csv_field_boxplot_var or None,
            color=csv_field_boxplot_color_var or None,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    elif "Bubble" in visualizations_menu_var:
        if csv_field_visualization_var == "":
            mb.showwarning(
                "Warning", "No Y-axis variable has been selected.\n\nPlease, select a Y-axis variable and try again."
            )
            return
        outputFiles = charts_util.bubble_chart(
            inputFilename,
            outputDir,
            csv_field_visualization_var,
            X_axis_var=X_axis_bubble_var,
            color_column=color_1_style_var,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    elif "Excel" in visualizations_menu_var or "Plotly" in visualizations_menu_var:
        if X_axis_var == "":
            mb.showwarning("Warning", "No X-axis variable has been selected.\n\nPlease, select one and try again.")
            return
        if len(csv_file_field_Y_axis_list) < 1:
            mb.showwarning(
                "Warning",
                "No Y-axis variable has been selected.\n\nPlease, select at least one Y-axis variable and try again.",
            )
            return
        # each Y-axis's values against the X-axis, in the chart package and type of the window's bottom menus; this
        # called visualize_chart with run_all's keywords, a TypeError on RUN since 2023
        columns = charts_util.x_y_column_pairs(
            IO_csv_util.get_csvfile_headers_pandas(inputFilename), X_axis_var, csv_file_field_Y_axis_list
        )
        outputFiles = charts_util.run_all(
            columns,
            inputFilename,
            outputDir,
            outputFileLabel="chart",
            chartPackage=GUI_util.charts_package_options_widget.get(),
            dataTransformation=GUI_util.data_transformation_options_widget.get(),
            chart_type_list=["bar"],
            chart_title=", ".join(csv_file_field_Y_axis_list) + " by " + X_axis_var,
            column_xAxis_label_var=X_axis_var,
            count_var=0,
            column_yAxis_label_var=", ".join(csv_file_field_Y_axis_list),
            csv_field_Y_axis_list=csv_file_field_Y_axis_list,
            X_axis_var=X_axis_var,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    elif "Correlation" in visualizations_menu_var:
        outputFile = charts_util.correlation_heatmap(inputFilename, outputDir)
        if outputFile:
            filesToOpen.append(outputFile)

    elif "Histogram" in visualizations_menu_var:
        if csv_field_visualization_var == "":
            mb.showwarning(
                "Warning",
                "No Y-axis variable has been selected.\n\nPlease, select a numeric csv file field and try again.",
            )
            return
        outputFilename = IO_files_util.generate_output_file_name(
            inputFilename, "", outputDir, ".html", "histogram", csv_field_visualization_var
        )
        nbins = int(histogram_nbins_var) if histogram_nbins_var.isdigit() and int(histogram_nbins_var) > 0 else 0
        marginal = histogram_marginal_var if histogram_marginal_var else None
        category = histogram_category_var if histogram_category_var else None
        outputFile = charts_util.histogram(
            inputFilename,
            outputFilename,
            csv_field_visualization_var,
            nbins=nbins,
            category=category,
            marginal=marginal,
        )
        if outputFile:
            filesToOpen.append(outputFile)

    elif "Violin" in visualizations_menu_var:
        if csv_field_visualization_var == "":
            mb.showwarning(
                "Warning",
                "No Y-axis variable has been selected.\n\nPlease, select a numeric csv file field and try again.",
            )
            return
        outputFilename = IO_files_util.generate_output_file_name(
            inputFilename, "", outputDir, ".html", "violin", csv_field_visualization_var
        )
        category = violin_category_var if violin_category_var else None
        outputFile = charts_util.violin_plot(
            inputFilename, outputFilename, csv_field_visualization_var, points=violin_points_var, category=category
        )
        if outputFile:
            filesToOpen.append(outputFile)

    if openOutputFiles and len(filesToOpen) > 0:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# ── GUI setup ──────────────────────────────────────────────────────────────────

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=600,
    GUI_height_full=680,
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,
    increment=2,
)

GUI_label = "Graphical User Interface (GUI) for Data Visualization"
config_filename = "NLP_default_IO_config.csv"
head, scriptName = os.path.split(os.path.basename(__file__))

config_input_output_numeric_options = [3, 0, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)
window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

# ── Shared variables ──────────────────────────────────────────────────────────

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
input_csv_file_var = tk.StringVar()

# Relational tab variables
relations_menu_var = tk.StringVar()
Gephi_var = tk.IntVar()
Sankey_var = tk.IntVar()
selected_csv_file_fields_var = tk.StringVar()
csv_field_relational_var = tk.StringVar()
dynamic_network_field_var = tk.StringVar()
selected_csv_file_fields = tk.StringVar()

# Categorical tab variables
categorical_menu_var = tk.StringVar()
csv_field_categorical_var = tk.StringVar()
search_values_categorical_var = tk.StringVar()
case_sensitive_var = tk.IntVar()
filter_options_var = tk.StringVar()
fixed_param_var = tk.StringVar()
rate_param_var = tk.StringVar()
base_param_var = tk.StringVar()
max_rows_var = tk.IntVar()
color_1_var = tk.IntVar()
color_2_var = tk.IntVar()
color_1_style_var = tk.StringVar()
color_2_style_var = tk.StringVar()
data_transformation_var = tk.StringVar()

# Temporal tab variables
temporal_menu_var = tk.StringVar()
temporal_menu_var.set("Time mapper")
timeline_Y_axis_var = tk.StringVar()
time_mapper_field_var = tk.StringVar()
calendar_date_var = tk.StringVar()
calendar_value_var = tk.StringVar()
date_format_var = tk.StringVar()
date_format_var.set("mm-dd-yyyy")
time_var = tk.StringVar()
time_var.set("Daily")
cumulative_var = tk.IntVar()

# Numeric tab variables
visualizations_menu_var = tk.StringVar()
csv_field_visualization_var = tk.StringVar()
Y_axis_var = tk.StringVar()
X_axis_var = tk.StringVar()
split_data_byCategory_var = tk.IntVar()
csv_field_boxplot_var = tk.StringVar()
csv_field_boxplot_color_var = tk.StringVar()
X_axis_bubble_var = tk.StringVar()
points_var = tk.StringVar()
histogram_nbins_var = tk.StringVar()
histogram_category_var = tk.StringVar()
histogram_marginal_var = tk.StringVar()
violin_points_var = tk.StringVar()
violin_category_var = tk.StringVar()
csv_file_var = tk.StringVar()

# Shared lists
csv_file_categorical_field_string = ""
csv_file_relational_field_list = []
csv_file_categorical_field_list = []
csv_file_field_Y_axis_list = []
csv_files_list = []
file_menu_values = []
menu_values = []
color_1_style_var_list = []
color_2_style_var_list = []
color_1_var_list = []
color_2_var_list = []
error = False
csv_field_visualization_var_SV = ""

# ── Shared widgets on window (GUIs available + csv file display) ──────────────


OTHER_TOOLS = GUI_IO_util.other_tools(
    "data_manipulation_main.py",
    "GIS_main.py",
    "GIS_Google_Earth_main.py",
    ("Proportional-symbol maps (GIS)", "GIS_main.py"),
    "GIS_symbolic_main.py",
    "html_annotator_main.py",
    "wordclouds_main.py",
)


def open_GUI(*args):
    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)

extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("data_visualization", "other_tools"),
)


def get_input_csv_file(window_ref, title, fileType):
    if input_csv_file_var.get() != "":
        initialFolder = os.path.dirname(os.path.abspath(input_csv_file_var.get()))
    else:
        initialFolder = os.path.dirname(os.path.abspath(__file__))
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)
    if len(filePath) > 0:
        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(filePath, "utf-8")
        if nRecords == 0:
            mb.showwarning(
                title="Warning",
                message="The selected input csv file is empty.\n\nPlease, select a different file and try again.",
            )
            filePath = ""
        else:
            input_csv_file_var.set(filePath)
            changed_filename(filePath)
    return filePath


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_indented_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("data_visualization", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


def labelled(row, text, widget, gap=24):
    pack(theme.label(row, text), 10)
    return pack(widget, gap)


column_menus = []  # every menu of the csv file's columns, refilled when another file is chosen


def column_menu(row, variable, optional=False):
    """A menu of the csv file's columns; an optional one starts with None, which leaves the variable empty."""

    def pick(value):
        if value == "None":
            variable.set("")

    menu = theme.menu_button(row, [], variable, command=pick, placeholder="None" if optional else "Choose")
    setattr(menu, "optional", optional)  # noqa: B010
    column_menus.append(menu)
    return menu


def note(row):
    return pack(theme.label(row, "", muted=True), 0)


input_row = theme.row_frame(P)
input_csv_file_button = pack(
    theme.button(
        input_row,
        "Select INPUT csv file",
        lambda: get_input_csv_file(window, "Select INPUT csv file", [("csv files", "*.csv")]),
    ),
    10,
)
input_csv_file_entry = pack(theme.file_field(input_row, input_csv_file_var), 0)
input_csv_file_entry.config(state="disabled")
place_row(input_row, "input_csv", GUI_IO_util.labels_x_coordinate)


def get_csv_file_menu_values():
    global menu_values
    if GUI_util.inputFilename.get() != "" and GUI_util.inputFilename.get()[-4:] == ".csv":
        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(GUI_util.inputFilename.get())
        if IO_csv_util.csvFile_has_header(GUI_util.inputFilename.get()) == False:
            menu_values = range(1, nColumns + 1)
        else:
            data, headers = IO_csv_util.get_csv_data(GUI_util.inputFilename.get(), True)
            menu_values = headers
    else:
        menu_values = " "
    return menu_values


get_csv_file_menu_values()

# the kind of chart, in place of seven tabs whose rows were placed by pixel (batch 5 review, question 1): only the
# chosen kind's rows show, and within it only the chosen chart's. The Wordclouds tab only opened the Wordclouds
# GUI and the Geographic tab's three buttons opened the map GUIs: they are in "Open another tool".
KINDS = ("Numeric", "Categorical", "Relational", "Temporal", "Geographic", "Hierarchical tree")
TAB_KINDS = ("Relational", "Categorical", "Temporal", "Numeric", "Geographic", None, "Hierarchical tree")  # old tabs
kind_var = tk.StringVar(value="Numeric")
kind_row = theme.row_frame(P)
labelled(kind_row, "Kind of chart", theme.menu_button(kind_row, list(KINDS), kind_var), 0)
place_row(kind_row, "kind", GUI_IO_util.labels_x_coordinate)


def kind_is(kind, chart_var=None, *charts):
    """A row's condition: this kind chosen and, when charts are given, one of them (or All) in chart_var."""

    def shown():
        if kind_var.get() != kind:
            return False
        return not charts or (chart_var is not None and chart_var.get() in ("All", "*", *charts))

    return shown


def show(condition, chart_var, *rows):
    GUI_IO_util.show_when(condition, [kind_var] + ([chart_var] if chart_var is not None else []), *rows)


# ---- Numeric
visualizations_menu_var.set("Excel/Plotly charts")
num_row = theme.row_frame(P)
visualizations_menu = labelled(
    num_row,
    "Chart",
    theme.menu_button(
        num_row,
        ["Boxplots", "Bubble chart", "Correlation heatmap", "Excel/Plotly charts", "Histogram", "Violin plot"],
        visualizations_menu_var,
    ),
    0,
)
place_row(num_row, "num_chart")

num_y_row = theme.row_frame(P)
csv_field_visualization_menu = labelled(num_y_row, "Y-axis", column_menu(num_y_row, csv_field_visualization_var), 0)
place_row(num_y_row, "num_y")

extra_Y_axes = []  # Excel/Plotly's other Y-axes; run() puts the Y-axis first (csv_file_field_Y_axis_list)
excel_row = theme.row_frame(P)
X_axis_menu = labelled(excel_row, "X-axis", column_menu(excel_row, X_axis_var))
extra_Y_axis_menu = labelled(
    excel_row, "More Y-axes", theme.tick_menu(excel_row, [], extra_Y_axes, defaults=[], empty="None"), 0
)
place_row(excel_row, "num_excel")

box_row = theme.row_frame(P)
points_var.set("outliers")  # what an empty value meant (charts_util.boxplot)
points_menu = labelled(box_row, "Data points", theme.menu_button(box_row, ["all", "None", "outliers"], points_var))
split_data_byCategory_checkbox = pack(theme.checkbox(box_row, "Split by category", split_data_byCategory_var), 10)
csv_field_boxplot_menu = pack(column_menu(box_row, csv_field_boxplot_var), 24)
csv_field_boxplot_color_menu = labelled(
    box_row, "Color field", column_menu(box_row, csv_field_boxplot_color_var, True), 0
)
place_row(box_row, "num_box")


def activate_split_options(*args):
    state = "normal" if split_data_byCategory_var.get() else "disabled"
    if not split_data_byCategory_var.get():
        csv_field_boxplot_var.set("")
        csv_field_boxplot_color_var.set("")
    csv_field_boxplot_menu.configure(state=state)
    csv_field_boxplot_color_menu.configure(state=state)


split_data_byCategory_var.trace_add("write", activate_split_options)
activate_split_options()


def pick_color(style_var, start):
    """The RGB palette, for one of the colors kept as "r, g, b" text (run() reads them as they were)."""
    try:
        from tkcolorpicker import askcolor
    except ImportError as e:
        mb.showwarning("Warning", f"The color palette is not available: {e}")
        return
    style = ttk.Style(window)
    style.theme_use("clam")
    rgb = askcolor(start, window)[0]
    if rgb is not None:
        style_var.set(", ".join(str(c) for c in rgb))


def color_button(row, text, style_var, start):
    pack(theme.button(row, text, lambda: pick_color(style_var, start)), 8)
    swatch = pack(theme.label(row, "", muted=True), 24)
    swatch.configure(textvariable=style_var)
    return swatch


color_1_style_var.set("135, 207, 236")
color_2_style_var.set("0, 0, 255")
bubble_row = theme.row_frame(P)
X_axis_bubble_menu = labelled(bubble_row, "X-axis", column_menu(bubble_row, X_axis_bubble_var))
color_button(bubble_row, "Color…", color_1_style_var, (135, 207, 236))
place_row(bubble_row, "num_bubble")

histogram_nbins_var.set("0")
hist_row = theme.row_frame(P)
histogram_nbins_entry = labelled(hist_row, "Bins", theme.stepper(hist_row, histogram_nbins_var, low=0))
histogram_category_menu = labelled(hist_row, "Group by", column_menu(hist_row, histogram_category_var, True))
histogram_marginal_var.set("")
histogram_marginal_menu = labelled(
    hist_row,
    "Marginal",
    theme.menu_button(
        hist_row,
        ["None", "rug", "box", "violin"],
        histogram_marginal_var,
        command=lambda v: histogram_marginal_var.set("") if v == "None" else None,
        placeholder="None",
    ),
    0,
)
place_row(hist_row, "num_histogram")

violin_points_var.set("all")
violin_row = theme.row_frame(P)
violin_points_menu = labelled(
    violin_row, "Data points", theme.menu_button(violin_row, ["all", "None", "outliers"], violin_points_var)
)
violin_category_menu = labelled(violin_row, "Group by", column_menu(violin_row, violin_category_var, True), 0)
place_row(violin_row, "num_violin")

show(kind_is("Numeric"), None, num_row)
show(
    lambda: kind_var.get() == "Numeric" and visualizations_menu_var.get() != "Correlation heatmap",
    visualizations_menu_var,
    num_y_row,
)
show(kind_is("Numeric", visualizations_menu_var, "Excel/Plotly charts"), visualizations_menu_var, excel_row)
show(kind_is("Numeric", visualizations_menu_var, "Boxplots"), visualizations_menu_var, box_row)
show(kind_is("Numeric", visualizations_menu_var, "Bubble chart"), visualizations_menu_var, bubble_row)
show(kind_is("Numeric", visualizations_menu_var, "Histogram"), visualizations_menu_var, hist_row)
show(kind_is("Numeric", visualizations_menu_var, "Violin plot"), visualizations_menu_var, violin_row)

# ---- Categorical
categorical_menu_var.set("Sunburst")
cat_row = theme.row_frame(P)
categorical_menu = labelled(
    cat_row,
    "Chart",
    theme.menu_button(
        cat_row,
        [
            "All",
            "Colormap/heatmap",
            "Comparative bar charts",
            "Grouped bar",
            "Stacked bar",
            "Sunburst",
            "Treemap",
            "Waffle chart",
        ],
        categorical_menu_var,
    ),
    0,
)
place_row(cat_row, "cat_chart")


def categorical_levels():
    """The levels added, for the line beside the buttons: "Document (1,2,3) → Sentiment label"."""
    shown = []
    for (entry,) in csv_file_categorical_field_list:
        field, _, values = entry.partition("|")
        shown.append(f"{field} ({values})" if values else field)
    return " → ".join(shown)


categorical_levels_var = tk.StringVar()


def add_combination_csvField_searchValues():
    global csv_file_categorical_field_string
    if csv_field_categorical_var.get() == "":
        return
    csv_file_categorical_field_string = csv_field_categorical_var.get() + "|" + search_values_categorical_var.get()
    csv_file_categorical_field_list.append([csv_file_categorical_field_string])
    search_values_categorical_var.set("")
    categorical_levels_var.set(categorical_levels())


def reset_categorical():
    csv_file_categorical_field_list.clear()
    search_values_categorical_var.set("")
    categorical_levels_var.set("")


case_sensitive_var.set(1)
search_row = theme.row_frame(P)
csv_field_categorical_menu = labelled(search_row, "Field", column_menu(search_row, csv_field_categorical_var), 10)
search_values_categorical = labelled(
    search_row, "values", theme.text_field(search_row, search_values_categorical_var, 18), 10
)
case_sensitive_checkbox = pack(theme.checkbox(search_row, "Case sensitive", case_sensitive_var), 16)
add_button_categorical = pack(theme.button(search_row, "Add", add_combination_csvField_searchValues), 8)
reset_button_categorical = pack(theme.button(search_row, "Reset", reset_categorical), 16)
pack(theme.label(search_row, "", muted=True), 0).configure(textvariable=categorical_levels_var)
place_row(search_row, "cat_levels")

filter_options_var.set("No filtering")
fixed_param_var.set(15)
rate_param_var.set(3)
base_param_var.set(15)
filter_row = theme.row_frame(P)
filter_options_menu = labelled(
    filter_row,
    "Filtering",
    theme.menu_button(filter_row, ["No filtering", "Fixed parameter", "Propagating parameter"], filter_options_var),
)
fixed_param = labelled(filter_row, "Fixed", theme.text_field(filter_row, fixed_param_var, 4), 16)
rate_param = labelled(filter_row, "Rate", theme.text_field(filter_row, rate_param_var, 4), 16)
base_param = labelled(filter_row, "Base", theme.text_field(filter_row, base_param_var, 4), 0)
place_row(filter_row, "cat_filter")


def activate_filtering_options(*args):
    fixed_param.configure(state="normal" if "Fixed" in filter_options_var.get() else "disabled")
    for entry in (rate_param, base_param):
        entry.configure(state="normal" if "Propagating" in filter_options_var.get() else "disabled")


filter_options_var.trace_add("write", activate_filtering_options)
activate_filtering_options()

max_rows_var.set(20)
data_transformation_var.set("No transform")
colormap_row = theme.row_frame(P)
max_rows = labelled(colormap_row, "Max rows", theme.stepper(colormap_row, max_rows_var, low=1))
color_button(colormap_row, "Start color…", color_1_style_var, (135, 207, 236))
color_button(colormap_row, "End color…", color_2_style_var, (0, 0, 255))
data_transformation_menu = labelled(
    colormap_row,
    "Normalize",
    theme.menu_button(
        colormap_row, ["No transform", "Min-Max", "Z-score", "Square root", "Log", "Ln"], data_transformation_var
    ),
    0,
)
place_row(colormap_row, "cat_colormap")


def comparative_files():
    names = [os.path.basename(f) for f in csv_files_list]
    return f"{len(names)} files: " + ", ".join(names) if names else "No files"


comparative_files_var = tk.StringVar(value="No files")


def add_csvFile_comparative(window_ref, title, fileType):
    initialFolder = GUI_util.output_dir_path.get()
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)
    if len(filePath) > 0 and filePath not in csv_files_list:
        csv_files_list.append(filePath)
    comparative_files_var.set(comparative_files())


def process_csv_file_menu_comparative(InputFile):
    comparative_files_var.set(comparative_files())


def reset_files():
    csv_files_list.clear()
    csv_file_var.set("")
    if GUI_util.inputFilename.get().endswith(".csv"):
        csv_files_list.append(GUI_util.inputFilename.get())
    comparative_files_var.set(comparative_files())


comparative_row = theme.row_frame(P)
labelled(comparative_row, "Y-axis", column_menu(comparative_row, csv_field_visualization_var))
add_file = pack(
    theme.button(
        comparative_row,
        "Add csv file…",
        lambda: add_csvFile_comparative(window, "Select csv file", [("csv files", "*.csv")]),
    ),
    8,
)
reset_file_button = pack(theme.button(comparative_row, "Reset", reset_files), 16)
pack(theme.label(comparative_row, "", muted=True), 0).configure(textvariable=comparative_files_var)
place_row(comparative_row, "cat_comparative")

show(kind_is("Categorical"), None, cat_row)
show(
    lambda: kind_var.get() == "Categorical" and "Comparative" not in categorical_menu_var.get(),
    categorical_menu_var,
    search_row,
)
show(kind_is("Categorical", categorical_menu_var, "Sunburst", "Treemap"), categorical_menu_var, filter_row)
show(kind_is("Categorical", categorical_menu_var, "Colormap/heatmap"), categorical_menu_var, colormap_row)
show(kind_is("Categorical", categorical_menu_var, "Comparative bar charts"), categorical_menu_var, comparative_row)

# ---- Relational: the fields in order (node, edge, node), each its own menu, in place of a menu and a + that added
# the picks to a list
relations_menu_var.set("Gephi")
rel_field_vars = (tk.StringVar(), tk.StringVar(), tk.StringVar())
rel_row = theme.row_frame(P)
relations_menu = labelled(
    rel_row,
    "Chart",
    theme.menu_button(rel_row, ["All", "Gephi", "Network graph (vis.js)", "Sankey"], relations_menu_var),
)
gephi_note = note(rel_row)
place_row(rel_row, "rel_chart")

rel_fields_row = theme.row_frame(P)
for _i, _var in enumerate(rel_field_vars):
    labelled(
        rel_fields_row, f"Field {_i + 1}", column_menu(rel_fields_row, _var, optional=_i == 2), 0 if _i == 2 else 24
    )
place_row(rel_fields_row, "rel_fields")

dynamic_row = theme.row_frame(P)
dynamic_network_field_menu = labelled(
    dynamic_row, "Date field for a dynamic graph", column_menu(dynamic_row, dynamic_network_field_var, True), 0
)
place_row(dynamic_row, "rel_dynamic")

Sankey_limit1_var = tk.IntVar(value=5)
Sankey_limit2_var = tk.IntVar(value=10)
Sankey_limit3_var = tk.IntVar(value=20)
sankey_row = theme.row_frame(P)
pack(theme.label(sankey_row, "Most items shown:"), 16)
Sankey_limit1_menu = labelled(sankey_row, "field 1", theme.menu_button(sankey_row, ["5", "10"], Sankey_limit1_var))
Sankey_limit2_menu = labelled(
    sankey_row, "field 2", theme.menu_button(sankey_row, ["5", "10", "20"], Sankey_limit2_var)
)
Sankey_limit3_menu = labelled(
    sankey_row, "field 3", theme.menu_button(sankey_row, ["5", "10", "20", "30"], Sankey_limit3_var), 0
)
place_row(sankey_row, "rel_sankey")

show(kind_is("Relational"), None, rel_row, rel_fields_row)
show(kind_is("Relational", relations_menu_var, "Gephi", "Network graph (vis.js)"), relations_menu_var, dynamic_row)
show(kind_is("Relational", relations_menu_var, "Sankey"), relations_menu_var, sankey_row)


def relational_fields():
    """The fields chosen, in order; a recipe that sets csv_file_relational_field_list itself keeps it."""
    chosen = [var.get() for var in rel_field_vars if var.get()]
    return chosen or list(csv_file_relational_field_list)


def gephi_missing():
    try:
        GephiDir, _, _ = IO_libraries_util.external_software_install(
            "Gephi_util", "Gephi", "", silent=True, errorFound=False
        )
    except Exception:  # noqa: BLE001 (any failure means it cannot be used)
        return True
    return not GephiDir


def activate_gephi_note(*args):
    # a note on the row in place of a popup each time anything changed while All was chosen
    missing = relations_menu_var.get() in ("All", "*") and gephi_missing()
    gephi_note.configure(text="Gephi is not installed: All skips it" if missing else "")


relations_menu_var.trace_add("write", activate_gephi_note)

# ---- Temporal
temporal_menu_var.set("Time mapper")
tmp_row = theme.row_frame(P)
temporal_menu = labelled(
    tmp_row,
    "Chart",
    theme.menu_button(tmp_row, ["Calendar heatmap", "Time mapper", "Timeline plot"], temporal_menu_var),
    0,
)
place_row(tmp_row, "tmp_chart")

mapper_row = theme.row_frame(P)
csv_field_temporal_menu = labelled(mapper_row, "Y-axis", column_menu(mapper_row, csv_field_relational_var))
time_mapper_field_menu = labelled(mapper_row, "Date field", column_menu(mapper_row, time_mapper_field_var, True))
select_time_menu = labelled(
    mapper_row, "Timeline", theme.menu_button(mapper_row, ["Daily", "Monthly", "Yearly"], time_var)
)
cumulative_checkbox = pack(theme.checkbox(mapper_row, "Cumulative", cumulative_var), 0)
place_row(mapper_row, "tmp_mapper")

timeline_date_var = tk.StringVar()
plot_row = theme.row_frame(P)
timeline_Y_axis_menu = labelled(plot_row, "Y-axis", column_menu(plot_row, timeline_Y_axis_var))
timeline_date_menu = labelled(plot_row, "Date field (X-axis)", column_menu(plot_row, timeline_date_var), 0)
place_row(plot_row, "tmp_plot")

calendar_row = theme.row_frame(P)
calendar_date_menu = labelled(calendar_row, "Date field", column_menu(calendar_row, calendar_date_var))
calendar_value_menu = labelled(calendar_row, "Value field", column_menu(calendar_row, calendar_value_var, True), 0)
place_row(calendar_row, "tmp_calendar")

format_row = theme.row_frame(P)
date_format_menu = labelled(
    format_row,
    "Date format",
    theme.menu_button(
        format_row, ["mm-dd-yyyy", "dd-mm-yyyy", "yyyy-mm-dd", "yyyy-dd-mm", "yyyy-mm", "yyyy"], date_format_var
    ),
    0,
)
place_row(format_row, "tmp_format")

show(kind_is("Temporal"), None, tmp_row)
show(kind_is("Temporal", temporal_menu_var, "Time mapper"), temporal_menu_var, mapper_row)
show(kind_is("Temporal", temporal_menu_var, "Timeline plot"), temporal_menu_var, plot_row)
show(kind_is("Temporal", temporal_menu_var, "Calendar heatmap"), temporal_menu_var, calendar_row)
show(kind_is("Temporal", temporal_menu_var, "Time mapper", "Calendar heatmap"), temporal_menu_var, format_row)


# ---- Geographic: the animated movement map (the map GUIs are in "Open another tool")
def run_entity_location_tracking():
    inputFile = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    import NER_location_tracking_util

    filesToOpen = NER_location_tracking_util.main(inputFile, inputDir, outputDir)
    if filesToOpen:
        csv_files = [f for f in filesToOpen if f.endswith(".csv")]
        if csv_files:
            csv_path = csv_files[0]
            GUI_util.inputFilename.set(csv_path)
            input_csv_file_var.set(csv_path)
            mig_entity_var.set("Entity")
            mig_location_var.set("Location")
        if openOutputFiles:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)


extract_row = theme.row_frame(P)
geo_gen_button = pack(
    theme.button(
        extract_row, "Extract an entity-location csv from the texts (Stanza NER)", run_entity_location_tracking
    ),
    0,
)
place_row(extract_row, "geo_extract")

mig_entity_var = tk.StringVar()
mig_location_var = tk.StringVar()
mig_date_var = tk.StringVar()
mig_lat_var = tk.StringVar()
mig_lon_var = tk.StringVar()
geo_row = theme.row_frame(P)
mig_entity_menu = labelled(geo_row, "Entity column", column_menu(geo_row, mig_entity_var))
mig_location_menu = labelled(geo_row, "Location column", column_menu(geo_row, mig_location_var), 0)
place_row(geo_row, "geo_columns")

geo_optional_row = theme.row_frame(P)
mig_date_menu = labelled(geo_optional_row, "Date/sequence", column_menu(geo_optional_row, mig_date_var, True))
mig_lat_menu = labelled(geo_optional_row, "Latitude", column_menu(geo_optional_row, mig_lat_var, True))
mig_lon_menu = labelled(geo_optional_row, "Longitude", column_menu(geo_optional_row, mig_lon_var, True), 0)
place_row(geo_optional_row, "geo_optional")

show(kind_is("Geographic"), None, extract_row, geo_row, geo_optional_row)

# ---- Hierarchical tree
tree_parent_var = tk.StringVar()
tree_child_var = tk.StringVar()
tree_label_var = tk.StringVar()
tree_info_var = tk.StringVar()
tree_color_var = tk.StringVar()
tree_row = theme.row_frame(P)
tree_parent_menu = labelled(tree_row, "Parent column", column_menu(tree_row, tree_parent_var))
tree_child_menu = labelled(tree_row, "Child column", column_menu(tree_row, tree_child_var), 0)
place_row(tree_row, "tree_columns")

tree_optional_row = theme.row_frame(P)
tree_label_menu = labelled(tree_optional_row, "Label", column_menu(tree_optional_row, tree_label_var, True))
tree_info_menu = labelled(tree_optional_row, "Hover info", column_menu(tree_optional_row, tree_info_var, True))
tree_color_menu = labelled(tree_optional_row, "Color group", column_menu(tree_optional_row, tree_color_var, True), 0)
place_row(tree_optional_row, "tree_optional")

show(kind_is("Hierarchical tree"), None, tree_row, tree_optional_row)


def changed_filename(tracedInputFile):
    global error
    error = not tracedInputFile.endswith(".csv")
    menu_values_local = []
    if tracedInputFile != "" and os.path.basename(tracedInputFile)[-4:] == ".csv":
        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(tracedInputFile)
        if nColumns == 0 or nColumns == None:
            return False
        if IO_csv_util.csvFile_has_header(tracedInputFile) == False:
            menu_values_local = [str(i) for i in range(1, nColumns + 1)]
        else:
            data, headers = IO_csv_util.get_csv_data(tracedInputFile, True)
            menu_values_local = list(headers)
    # Escape clears the choices; the file chosen with this window's own button is kept (as in Statistics csv)
    chosen_file = input_csv_file_var.get()
    clear("<Escape>")
    input_csv_file_var.set(chosen_file)
    if menu_values_local:  # the first of the comparative bar charts' files (after clear, which emptied the list)
        csv_files_list.append(tracedInputFile)
    if "Document" in menu_values_local:  # the categorical charts' usual first level (reset_categorical did this)
        csv_field_categorical_var.set("Document")
    for menu in column_menus:
        menu.set_values((["None", None] if getattr(menu, "optional", False) else []) + menu_values_local)
    extra_Y_axis_menu.set_options(menu_values_local)
    comparative_files_var.set(comparative_files())


def on_inputFilename_change(*args):
    f = GUI_util.inputFilename.get()
    if f.endswith(".csv"):
        input_csv_file_var.set(f)
    changed_filename(f)


GUI_util.inputFilename.trace_add("write", lambda x, y, z: on_inputFilename_change())


def activate_all_options(*args):
    # which rows show is up to show_when; what is left is the Gephi note and the filter's fields
    activate_gephi_note()
    activate_filtering_options()
    activate_split_options()


def run_reason():
    """What Run waits for, in place of the warnings run_relational and the others give after RUN."""
    inputFile = input_csv_file_var.get() or GUI_util.inputFilename.get()
    if not inputFile.endswith(".csv"):
        return "Choose a csv file"
    kind = kind_var.get()
    if kind == "Numeric":
        chart = visualizations_menu_var.get()
        if chart != "Correlation heatmap" and not csv_field_visualization_var.get():
            return "Choose the Y-axis"
        if chart == "Bubble chart" and not X_axis_bubble_var.get():
            return "Choose the X-axis"
        if chart == "Excel/Plotly charts" and not X_axis_var.get():
            return "Choose the X-axis"
        if chart == "Boxplots" and split_data_byCategory_var.get() and not csv_field_boxplot_var.get():
            return "Choose a category"
    elif kind == "Categorical":
        if "Comparative" in categorical_menu_var.get():
            if not csv_field_visualization_var.get():
                return "Choose the Y-axis"
            if len(csv_files_list) < 2:
                return "Add a second csv file"
        elif len(csv_file_categorical_field_list) < 2:
            return "Add two fields"
    elif kind == "Relational":
        fields = relational_fields()
        chart = relations_menu_var.get()
        if chart == "Sankey" and len(fields) < 2:
            return "Choose two fields"
        if chart != "Sankey" and len(fields) < 3:
            return "Choose three fields"
    elif kind == "Temporal":
        chart = temporal_menu_var.get()
        if chart == "Time mapper" and not csv_field_relational_var.get():
            return "Choose the Y-axis"
        if chart == "Timeline plot" and not (timeline_Y_axis_var.get() and timeline_date_var.get()):
            return "Choose the columns"
        if chart == "Calendar heatmap" and not calendar_date_var.get():
            return "Choose the date field"
    elif kind == "Geographic":
        if not (mig_entity_var.get() and mig_location_var.get()):
            return "Choose the columns"
    elif kind == "Hierarchical tree":
        if not (tree_parent_var.get() and tree_child_var.get()):
            return "Choose the columns"
    return ""


GUI_util.run_requirement = run_reason


def all_as_star(chart):
    """The menus say All (1.6.58); run_relational and run_categorical test for "*"."""
    return "*" if chart == "All" else chart


def run_command():
    import charts_util

    kind = kind_var.get()
    inputFile = input_csv_file_var.get() if input_csv_file_var.get() else GUI_util.inputFilename.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()

    if kind == "Relational":
        run_relational(
            inputFile,
            outputDir,
            openOutputFiles,
            all_as_star(relations_menu_var.get()),
            csv_field_relational_var.get(),
            relational_fields(),
            dynamic_network_field_var.get(),
            Sankey_limit1_var.get(),
            Sankey_limit2_var.get(),
            Sankey_limit3_var.get(),
        )
    elif kind == "Categorical":
        run_categorical(
            inputFile,
            outputDir,
            openOutputFiles,
            all_as_star(categorical_menu_var.get()),
            csv_field_categorical_var.get(),
            case_sensitive_var.get(),
            csv_file_categorical_field_list,
            filter_options_var.get(),
            fixed_param_var.get(),
            rate_param_var.get(),
            base_param_var.get(),
            max_rows_var.get(),
            color_1_style_var.get(),
            color_2_style_var.get(),
            data_transformation_var.get(),
            csv_files_list,
            csv_field_visualization_var.get(),
        )
    elif kind == "Temporal":
        run_temporal(
            inputFile,
            outputDir,
            openOutputFiles,
            temporal_menu_var.get(),
            csv_field_relational_var.get(),
            time_mapper_field_var.get(),
            date_format_var.get(),
            time_var.get(),
            cumulative_var.get(),
            timeline_Y_axis_var.get(),
            timeline_date_var.get(),
            calendar_date_var.get(),
            calendar_value_var.get(),
        )
    elif kind == "Numeric":
        # the Y-axis first, then the other Y-axes ticked (what the Y-axis menu's trace and + built)
        main_Y_axis = csv_field_visualization_var.get()
        csv_file_field_Y_axis_list[:] = ([main_Y_axis] if main_Y_axis else []) + [
            field for field in extra_Y_axes if field != main_Y_axis
        ]
        run_numeric(
            inputFile,
            outputDir,
            openOutputFiles,
            visualizations_menu_var.get(),
            main_Y_axis,
            X_axis_var.get(),
            csv_file_field_Y_axis_list,
            points_var.get(),
            split_data_byCategory_var.get(),
            csv_field_boxplot_var.get(),
            csv_field_boxplot_color_var.get(),
            X_axis_bubble_var.get(),
            color_1_style_var.get(),
            histogram_nbins_var.get(),
            histogram_category_var.get(),
            histogram_marginal_var.get(),
            violin_points_var.get(),
            violin_category_var.get(),
        )
    elif kind == "Geographic":
        outputFiles = charts_util.animated_migration_map(
            inputFile,
            outputDir,
            mig_entity_var.get(),
            mig_location_var.get(),
            date_col=mig_date_var.get() or None,
            lat_col=mig_lat_var.get() or None,
            lon_col=mig_lon_var.get() or None,
        )
        if outputFiles:
            filesToOpen = outputFiles if isinstance(outputFiles, list) else [outputFiles]
            if openOutputFiles:
                IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)
    elif kind == "Hierarchical tree":
        outputFiles = charts_util.hierarchical_tree(
            inputFile,
            outputDir,
            tree_parent_var.get(),
            tree_child_var.get(),
            label_col=tree_label_var.get() or None,
            info_col=tree_info_var.get() or None,
            color_col=tree_color_var.get() or None,
        )
        if outputFiles:
            filesToOpen = outputFiles if isinstance(outputFiles, list) else [outputFiles]
            if openOutputFiles:
                IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)


GUI_util.run_button.configure(command=run_command)


def clear(e):
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    input_csv_file_var.set("")
    for var in (
        csv_field_relational_var,
        dynamic_network_field_var,
        selected_csv_file_fields,
        selected_csv_file_fields_var,
        csv_field_categorical_var,
        search_values_categorical_var,
        categorical_levels_var,
        time_mapper_field_var,
        timeline_Y_axis_var,
        timeline_date_var,
        calendar_date_var,
        calendar_value_var,
        X_axis_var,
        Y_axis_var,
        csv_field_visualization_var,
        csv_field_boxplot_var,
        csv_field_boxplot_color_var,
        X_axis_bubble_var,
        histogram_category_var,
        violin_category_var,
        mig_entity_var,
        mig_location_var,
        mig_date_var,
        mig_lat_var,
        mig_lon_var,
        tree_parent_var,
        tree_child_var,
        tree_label_var,
        tree_info_var,
        tree_color_var,
        *rel_field_vars,
    ):
        var.set("")
    csv_file_relational_field_list.clear()
    csv_file_categorical_field_list.clear()
    csv_files_list.clear()
    csv_file_field_Y_axis_list.clear()
    extra_Y_axes.clear()
    extra_Y_axis_menu.refresh()
    comparative_files_var.set(comparative_files())
    case_sensitive_var.set(1)
    fixed_param_var.set(15)
    rate_param_var.set(3)
    base_param_var.set(15)
    date_format_var.set("mm-dd-yyyy")
    time_var.set("Daily")
    cumulative_var.set(0)
    points_var.set("outliers")
    split_data_byCategory_var.set(0)
    activate_all_options()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


# ── TIPS, Videos, Help ────────────────────────────────────────────────────────

videos_lookup = {"Data visualization": "https://youtu.be/EDKdurWa56g"}
videos_options = "Data visualization"

TIPS_lookup = {
    "Network Graphs (Gephi)": "TIPS_NLP_Gephi network graphs.pdf",
    "Charts (box plots, bubbles, bars, heat maps, Sankey, sunburst, time mapper, treemaps)": "TIPS_NLP_Charts.pdf",
    "Word clouds": "TIPS_NLP_Wordclouds Visualizing word clouds.pdf",
    "Excel charts": "TIPS_NLP_Excel Charts.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
}

TIPS_options = (
    "Network Graphs (Gephi)",
    "Charts (box plots, bubbles, bars, heat maps, Sankey, sunburst, time mapper, treemaps)",
    "Word clouds",
    "Excel charts",
    "csv files - Problems & solutions",
    "Statistical measures",
)


readMe_message = GUI_IO_util.help_text("read_me", "data_visualization")
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
# the file fields have their own ↗ (1.6.58)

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
)

activate_all_options()

GUI_util.window.mainloop()
