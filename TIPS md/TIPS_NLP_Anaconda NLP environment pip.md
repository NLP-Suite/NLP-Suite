---
title: "Running from source: the NLP environment"
---

**If you downloaded the NLP Suite zip (Windows or Mac), skip this page.** Python and every package the NLP Suite needs come with it, in its `python-env` folder. This page is for running the NLP Suite from source code.

# Step 1: install Anaconda and create the NLP environment

Nearly all NLP routines are written in Python. Download and install Anaconda from [anaconda.com/download](https://www.anaconda.com/download). Then, in a terminal (Mac) or the Anaconda Prompt (Windows), create an environment called NLP with Python 3.11 and switch to it:

```bash
conda create -n NLP python=3.11 -y
conda activate NLP
```

# Step 2: install the Python packages

From the main NLP Suite folder, still in the NLP environment, install everything the NLP Suite needs:

```bash
pip install -r requirements.txt
pip install -r requirements-windows.txt    # on a Mac: requirements-mac.txt
python -m spacy download en_core_web_sm
```

`requirements.txt`, in the main NLP Suite folder, lists every Python package the NLP Suite uses, with the versions it is tested with.

# What pip is

**pip** installs Python packages. For instance,

```bash
pip install pandas
```

installs the pandas package in the environment you are in.

# When the NLP Suite asks for a new package

New tools sometimes need a package that was not in `requirements.txt` when you ran step 2. The NLP Suite then tells you which package is missing; install it in the NLP environment with `pip install` and the package name.

If the installation of a package (e.g., pdfminer.six) gives a permission error, add `--user`:

```bash
pip install pdfminer.six --user
```

# pip says the package is installed, but the NLP Suite says it is not

Packages are installed in one Anaconda environment at a time, and the NLP Suite runs in the NLP environment. A new terminal usually opens in the *base* environment, and the start of the prompt says which one you are in:

```
(base) C:\NLP-Suite>
```

A package installed there is invisible to the NLP Suite. Switch to the NLP environment first, then install:

```bash
conda activate NLP
pip install pandas
```

The prompt now starts with `(NLP)`.

## Mac: still not found

Since macOS 10.15 (Catalina) the default shell is zsh. If packages (e.g., spaCy) still fail to install, you may be running the older bash shell. Switch to zsh:

```bash
chsh -s /bin/zsh
```

or, to stay with bash, let conda set it up, then run step 2 again:

```bash
conda init bash
```

# More commands

See the TIPS *Useful conda and pip commands* (TIPS_NLP_Anaconda & pip useful commands.pdf).
