import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "NLP_setup_external_software_main", ["os", "tkinter", "webbrowser", "time"]
    )
    == False
):
    sys.exit(0)

# software is downloaded and installed in IO_libraries_util
#   def external_software_download(calling_script, software_name, existing_software_config)
#   def external_software_install(calling_script, software_name, existing_software_config):

import os
import tkinter as tk
import tkinter.messagebox as mb
import webbrowser

import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util

# RUN section ______________________________________________________________________________________________________________________________________________________

# There are no commands in the NLP_setup_package_language_main GUI

# GUI section ______________________________________________________________________________________________________________________________________________________

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(1),
    GUI_height_brief=280,  # height at brief display
    GUI_height_full=300,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for External Software Setup"
config_filename = "NLP_setup_external_software_config.csv"
head, scriptName = os.path.split(os.path.basename(__file__))

config_input_output_numeric_options = [0, 0, 0, 0]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)
GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)
window = GUI_util.window
# the rows go in the options card (1.6.58): built in it, so their light surfaces sit on the card's white
parent = GUI_IO_util.grid_container if GUI_IO_util.grid_container is not None else window


def clear(e):
    software_download_var.set("")
    software_website_url_var.set("")
    software_website_display_area = ""
    software_install_dir_var.set("")
    software_install_var.set("")
    software_install_area = ""
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

software_download_var = tk.StringVar()
software_install_var = tk.StringVar()
y_multiplier_integer = 0

missing_software_lb = theme.label(parent, "Missing external software")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    missing_software_lb,
    True,
    row_help=GUI_IO_util.help_text("NLP_setup_external_software", "missing_software_lb"),
)

y_multiplier_integer_SV = y_multiplier_integer

missing_software_var = tk.StringVar()

missing_software_display_area = theme.value_field(parent, missing_software_var)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.website_url_placement,
    y_multiplier_integer,
    missing_software_display_area,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "The widget, always disabled, displays all the external software yet to be installed on your machine.",
)


def openConfigFile():
    IO_files_util.openFile(window, GUI_IO_util.configPath + os.sep + config_filename)


openInputConfigFile_button = theme.open_button(parent, command=openConfigFile)
# place widget with hover-over info
x_coordinate_hover_over = 1150
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    x_coordinate_hover_over,
    y_multiplier_integer,
    openInputConfigFile_button,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.open_reminders_x_coordinate,
    "Open csv config file 'NLP_setup_external_software_config.csv'\nYou can manually enter any external software installation path (in case of errors with the setup algorithm)",
)

software_download_lb = theme.label(parent, "Download from the web")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    software_download_lb,
    True,
    row_help=GUI_IO_util.help_text("NLP_setup_external_software", "software_download_lb"),
)
software_download_var.set("")
# temporarily excluded '*'
software_download_menu = theme.menu_button(
    parent, list(IO_libraries_util.external_software_choices()), software_download_var, placeholder="Choose software"
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_TIPS_x_coordinate,
    y_multiplier_integer,
    software_download_menu,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Select the FREEWARE external software to be downloaded; the software website url will be displayed after selection. YOU CAN MAKE MULTIPLE SELECTIONS AND SAVE UPON CLOSING."
    "\nYOU MUST BE CONNECTED TO THE INTERNET FOR DOWNLOADING SOFTWARE.\nThe software installation directory will be automatically displayed after selection so that it can be saved in the config file NLP_setup_external_software_config.csv when you CLOSE.",
)

software_website = theme.label(parent, "Website url", muted=True)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.website_url_placement, y_multiplier_integer, software_website, True
)

software_website_url_var = tk.StringVar()
software_website_display_area = theme.value_field(parent, software_website_url_var)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.website_url_placement,
    y_multiplier_integer,
    software_website_display_area,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.watch_videos_x_coordinate,
    "The widget, always disabled, displays the download website of the external software selected in the 'Software download from web' dropdown menu.",
)

error = False


def openWebsite(software_website_url):
    if software_website_url != "":
        webbrowser.open_new_tab(software_website_url)
    else:
        mb.showwarning(
            title="Warning",
            message='There is no external software website url.\n\nPlease, using the dropdown menu "Software download" select the software website and try again.',
        )


openWebsite_button = theme.open_button(parent, command=lambda: openWebsite(software_website_url_var.get()))
# place widget with hover-over info
x_coordinate_hover_over = 1150
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    x_coordinate_hover_over,
    y_multiplier_integer,
    openWebsite_button,
    False,
    False,
    True,
    False,
    90,
    x_coordinate_hover_over - 120,
    "Open software website",
)


def openSoftwareDir(software_dir):
    if software_dir != "":
        IO_files_util.open_directory_removing_date_from_directory(window, software_dir, True)
    else:
        mb.showwarning(
            title="Warning",
            message='There is no external software directory to open.\n\nPlease, using the dropdown menu "Software install" select the software and try again.',
        )


software_install_lb = theme.label(parent, "Install on this computer")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    software_install_lb,
    True,
    row_help=GUI_IO_util.help_text("NLP_setup_external_software", "software_install_lb"),
)
software_install_var.set("")
# temporarily excluded '*'
software_install_menu = theme.menu_button(
    parent, list(IO_libraries_util.external_software_choices()), software_install_var, placeholder="Choose software"
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_TIPS_x_coordinate,
    y_multiplier_integer,
    software_install_menu,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Select the external software to be installed after having downloaded it; the software installation directory will be displayed after selection."
    "\nYOU CAN MAKE MULTIPLE SELECTIONS AND SAVE UPON CLOSING.\nThe software installation directory will be automatically saved in the config file NLP_setup_external_software_config.csv when you CLOSE.",
)


software_install_dir_var = tk.StringVar()
software_install_area = theme.value_field(parent, software_install_dir_var)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.website_url_placement,
    y_multiplier_integer,
    software_install_area,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.watch_videos_x_coordinate,
    "The widget, always disabled, displays the installation directory of the external software selected in the 'Software installation on your machine' dropdown menu.",
)

opensoftware_dir_button = theme.open_button(parent, command=lambda: openSoftwareDir(software_install_dir_var.get()))
# place widget with hover-over info
x_coordinate_hover_over = 1150
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    x_coordinate_hover_over,
    y_multiplier_integer,
    opensoftware_dir_button,
    False,
    False,
    True,
    False,
    90,
    x_coordinate_hover_over - 200,
    "Open external software directory",
)


def activate_software_download(*args):
    # global software_dir
    if software_download_var.get() == "" and software_install_var.get() == "":
        software_website_url_var.set("")
        software_website_display_area = ""
        software_install_dir_var.set("")
        software_install_area = ""
        return

    ###
    # existing_software_config = IO_libraries_util.get_existing_software_config()

    # software_download_var contains the external software names
    if software_download_var.get() != "":
        software_website_display_area = ""
        software_install_var.set("")
        software_name = software_download_var.get()
        # software_install_var contains the list of external software
        # this command will trigger install via .trace: software_install_var.set('')
        # get the installation directory and web download url
        software_dir, software_url, missing_software, error_found = IO_libraries_util.get_external_software_dir(
            scriptName, software_name, silent=True, only_check_missing=True, install_download="download"
        )
        software_website_url_var.set(software_url)
        software_website_display_area = software_url
        download_message = "###"
        software_dir, software_url, download_message = IO_libraries_util.external_software_download(
            scriptName, software_name, existing_software_config, False
        )
        if software_dir == None or software_dir == "":
            # software_install_var.set(software_download_var.get())  # set installation dropdown menu
            software_install_dir_var.set("Not installed")
            software_install_area = "Not installed"  # software_install_dir_var.get()
        else:
            software_install_dir_var.set(software_dir)
            software_install_area = software_install_dir_var.get()
        # download_message=='' when the user opts NOT to install the software
        if software_dir != None:
            if "Java" in "Java" in software_dir:
                return
        if download_message != "":
            silent = False
        else:
            silent = True

        activate_software_install("download", software_dir, software_url, missing_software, silent)


software_download_var.trace_add("write", activate_software_download)


def activate_software_install(download_install, software_dir, software_url, missing_software, silent=False):
    global existing_software_config, missing_software_list
    missing_software_list = []
    if software_download_var.get() == "" and software_install_var.get() == "":
        software_website_url_var.set("")
        software_website_display_area = ""
        software_install_dir_var.set("")
        software_install_area = ""
        return

    # software_install_var contains the external software menu options
    if software_install_var.get() != "" or "download" in download_install:
        # avoid triggering the messages in external_software_install when you have downloaded the external software
        if software_install_var.get() != "":
            software_name = software_install_var.get()
        else:
            software_name = software_download_var.get()
        # get software_dir, software_url of software_name; must be silent to avoid message
        software_dir, software_url, missing_software, error_found = IO_libraries_util.get_external_software_dir(
            scriptName, software_name, silent=False, only_check_missing=True, install_download="install"
        )
        # software_install_dir_var.set(software_dir)
        software_website_url_var.set(software_url)
        software_website_display_area = software_url
        if software_dir == None or software_dir == "":
            ###
            # if download_install=='install':
            #    software_install_var.set(software_download_var.get()) # set installation dropdown menu
            software_install_dir_var.set("Not installed")
            software_install_area = "Not installed"  # software_install_dir_var.get()
        else:
            software_install_dir_var.set(software_dir)
            software_install_area = software_install_dir_var.get()

        if software_install_var.get() != "":
            software_download_var.set("")

        # @@@
        # 9/1
        software_dir, existing_software_config, errorFound = IO_libraries_util.external_software_install(
            scriptName, software_name, existing_software_config, silent=False, errorFound=error_found
        )
        if software_dir == None or software_dir == "":
            software_install_dir_var.set("Not installed")
            software_install_area = "Not installed"  # software_install_dir_var.get()
            return
        software_install_dir_var.set(software_dir)
        software_install_area = software_install_dir_var.get()
        missing_software_string = missing_software_var.get()
        # convert comma-separated string to list [] to remove the installed softwarer from the list displayed in missing_software_display_area
        missing_software_list = missing_software_var.get().split(",")
        for index, x in enumerate(missing_software_list):
            if x.lstrip() == software_install_var.get().upper() or x.lstrip() == software_download_var.get().upper():
                missing_software_list.remove(x)
                break
        # software_download_var contains the list of external software
        # software_download_var.set('')
        new_missing_software_string = ", ".join(missing_software_list)
        missing_software_var.set(new_missing_software_string.lstrip())
        if missing_software_var.get() == "":
            missing_software_var.set("All external software has been installed")
            mb.showwarning(title="Warning", message="All external software has been installed.")
        missing_software_display_area = new_missing_software_string.lstrip()
        # software_download_var contains the list of external software
        # if software_install_var.get()!='':
        #     software_download_var.set('')
    # software_download_var contains the external software download options
    elif software_download_var.get() != "":
        # software_install_var.set(software_download_var.get())
        software_install_dir_var.set(software_dir)
        software_install_area = software_install_dir_var.get()


software_install_var.trace_add(
    "write",
    lambda x, y, z: activate_software_install(
        "", software_install_dir_var.get(), software_website_url_var.get(), "", silent=True
    ),
)


def save_external_software_config():
    # existing_software_config is a global variable
    IO_libraries_util.save_software_config(existing_software_config, missing_software_var.get())


def software_config_changed():
    current_software_config = [row[1] for row in existing_software_config[1:]]  # skip header line
    return existing_software_config_upon_entry != current_software_config


def save_and_mark_saved():
    global existing_software_config_upon_entry
    save_external_software_config()
    existing_software_config_upon_entry = [row[1] for row in existing_software_config[1:]]


def close_GUI():
    import NLP_setup_update_util

    NLP_setup_update_util.exit_window()


# Save and Close are the footer's (1.6.58): Save, red while there are changes, saves and closes; Close asks only then
GUI_util.setup_save = (save_and_mark_saved, software_config_changed)
GUI_util.setup_close_command = close_GUI


videos_lookup = {"Setup external software": "https://www.youtube.com/watch?v=K8jUe_pKPPQ"}
videos_options = "Setup external software"

TIPS_lookup = {
    "Stanford CoreNLP download install run": "TIPS_NLP_Setup external software.pdf",
    "Running from source (Python, Java)": "TIPS_NLP_Running from source.pdf",
    "Google API Key": "TIPS_NLP_GIS_Google API Key.pdf",
    "Gephi": "TIPS_NLP_Gephi network graphs.pdf",
}
TIPS_options = (
    "Stanford CoreNLP download install run",
    "Running from source (Python, Java)",
    "Google API Key",
    "Gephi",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "NLP_setup_external_software")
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
    True,
    scriptName,
    False,
)

# when looping through all the software rows in the NLP_setup_external_software_config.csv config
#   the algorithm should be silent and just give a summary at the end
software_dir, software_url, missing_external_software, error_found = IO_libraries_util.get_external_software_dir(
    scriptName, software_download_var.get(), silent=True, only_check_missing=True
)
if missing_external_software == "":
    missing_software_var.set("All external software has been installed")
    error = False
else:
    # must be displayed at the end after the whole GUI has been laid
    error = True
    temp_missing_external_software = missing_external_software.replace("\n\n", ", ")[:-2]
    missing_software_var.set(temp_missing_external_software)
    if not os.path.isfile(os.path.join(GUI_IO_util.configPath, config_filename)):
        mb.showwarning(
            title="External software installation",
            message="The following external software is not set up. All of it is optional: the default parser (Stanza) and the default maps (Python folium) need none of it. Only the algorithms that use the software listed below will not run.\n\n"
            + str(missing_external_software)
            + "\nDownload means to open the sotware website to get a copy of the software on your machine (you must be connected to the internet);"
            "\nInstall means to select the folder where you downloaded the software so that the NLP Suite knows where to find it."
            '\n\nPlease, using the dropdown menu "Software download", or "Software install" if you have already downloaded the listed software, and download or install the listed software.'
            "\n\nYou can download and/or install all external software separately, downloading all listed software first, "
            "and later install all downloaded software (advised if internet connection time is a premium)."
            "\n\nYou can also download and/or install a specific external software required to run a specific algorithm (not all external software is required at all times).",
        )
    else:
        mb.showwarning(
            title="External software installation error",
            message="The following external software have not been found or have been found with errors (e.g., you may have moved or renamed the Stanford CoreNLP directory) in the config file NLP_setup_external_software_config.csv:\n\n"
            + str(missing_external_software)
            + '\n\nSome of the algorithms that require the software listed above will not run.\n\nPlease, using the dropdown menu "Software download" and "Software install", select the software to download and/or install.',
        )
    answer = tk.messagebox.askyesno("Warning", "Do you want to watch the video on how to setup external software?")
    if answer:
        GUI_util.videos_dropdown_field.set("Setup external software")
        # GUI_util.watch_video(videos_lookup, scriptName)

missing_external_software_upon_entry = missing_software_var.get()

existing_software_config = IO_libraries_util.get_existing_software_config()
existing_software_config_upon_entry = []
for row in existing_software_config[1:]:  # skip header line
    existing_software_config_upon_entry.append(row[1])

# to make sure the release version is updated even when users do not click on the CLOSE button
#   but on the Mac top-left red button or Windows top-right X button
GUI_util.window.protocol("WM_DELETE_WINDOW", close_GUI)
GUI_util.window.mainloop()
