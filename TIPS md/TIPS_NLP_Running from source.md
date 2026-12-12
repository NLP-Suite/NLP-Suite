---
title: "Running from source: Python, Java and the NLP environment"
---

**If you downloaded the NLP Suite zip (Windows or Mac), skip this page.** The zip brings its own Python with every package the NLP Suite uses (the `python-env` folder) and its own Java 17 (the `jre` folder). This page is for running the NLP Suite from source code.

## Python and the NLP environment

The NLP Suite is built and tested on Python 3.13.18, in the build the zip ships with (python-build-standalone, which on the Mac carries Tcl/Tk 9 for the windows). The simplest way to get the same kind of Python (the newest 3.13 that uv offers) is **uv**, a small installer for Python and its packages ([docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/)). Install it, then, in a terminal (on Windows, PowerShell), create an environment called NLP in your home folder and install the packages into it from the main NLP Suite folder:

```bash
uv python install 3.13
uv venv --python 3.13 ~/envs/NLP
cd <your NLP Suite folder>
uv pip install --python ~/envs/NLP -r requirements.txt
uv pip install --python ~/envs/NLP -r requirements-mac.txt    # on Windows: requirements-windows.txt
~/envs/NLP/bin/python -m spacy download en_core_web_sm        # on Windows: ~/envs/NLP/Scripts/python
```

Install every package at once from the requirements files, not one by one: they pin the versions the NLP Suite is tested with, and packages installed one at a time can conflict. You do not need to download NLTK data yourself: the NLP Suite downloads what it needs the first time a tool uses it.

Python 3.13 from [python.org](https://www.python.org/downloads/) works too, with `python3.13 -m venv ~/envs/NLP` in place of the first two commands and `~/envs/NLP/bin/pip install -r …` in place of `uv pip install`. Anaconda's Python 3.13 works as well (`conda create -n NLP python=3.13`, then `conda activate NLP` and `pip install -r …` as above); on a Mac its Tk is the older 8.6, so the windows look a little different from the zip's.

## Java

Stanford CoreNLP and MALLET are written in Java, so you need Java 17, the version the zip ships with. Get it free from [Eclipse Temurin](https://adoptium.net/temurin/releases/?version=17):

- **Windows:** choose **Windows**, **x64** and the **.msi** installer, then double-click the downloaded file and follow the installer.
- **Mac:** choose **macOS** and your processor, **aarch64** for Apple silicon (M1 and later) or **x64** for Intel, and the **.pkg** installer; double-click it in your Downloads folder and follow the installer.

To check, open a new terminal and type `java -version`. The first line should name version 17 (for example, `openjdk version "17.0.13"`). If the command is not found, open a new terminal and try again; on Windows, restart the computer if it is still not found.

## Run the NLP Suite

```bash
cd <your NLP Suite folder>
~/envs/NLP/bin/python src/NLP_menu_main.py      # on Windows: ~/envs/NLP/Scripts/python
```

or `src/<tool>_main.py` to open one tool directly. To type `python` alone, activate the environment first: `source ~/envs/NLP/bin/activate` on a Mac, `~/envs/NLP/Scripts/activate` on Windows; the prompt then starts with `(NLP)`.

## Installing a package

When the NLP Suite tells you a package is missing (a new tool may need one that was not in the requirements files when you installed), install it into the NLP environment: `uv pip install --python ~/envs/NLP <package>`. A package installed with another Python's pip is invisible to the NLP Suite, which is the usual reason pip says a package is installed and the NLP Suite says it is not. To see what is installed, `uv pip list --python ~/envs/NLP`; to start over, delete the `~/envs/NLP` folder and create it again as above.
