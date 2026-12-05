---
title: "Installing Python (Anaconda)"
---

**You need this page only to run the NLP Suite from source code.** The downloaded NLP Suite (the zip) includes its own Python and every library it uses.

# Install Anaconda

The NLP Suite is built and tested on Python 3.11. The easiest way to get it is Anaconda, from [anaconda.com/download](https://www.anaconda.com/download): it installs Python together with conda, which keeps each project's packages in its own *environment*.

On Windows, run Python from the **Anaconda Prompt** (in the Start menu), not the regular command prompt. On a Mac, use the Terminal; the Anaconda installer sets it up.

# Create the NLP environment

```bash
conda create -n NLP python=3.11
conda activate NLP
```

Give the `python=3.11` flag: without it, the new environment has no pip. `conda deactivate` leaves the environment.

Then, from the main NLP Suite folder, install all the libraries at once, not one by one (installing them one at a time can lead to version conflicts):

```bash
pip install -r requirements.txt
pip install -r requirements-windows.txt    # on a Mac: requirements-mac.txt
```

Python scripts are sensitive to library versions, and the requirements files pin the versions the NLP Suite is tested with. You do not need to download NLTK data yourself: the NLP Suite downloads what it needs the first time a tool uses it.

# Run the NLP Suite

```bash
conda activate NLP
cd <your NLP Suite folder>
python src/NLP_menu_main.py
```

or `python src/<tool>_main.py` to open one tool directly. The first command opens the NLP Suite menu:

![](media/TIPS_NLP_Python_download_install_run/0007-00.png)

If `python` is not recognized in the environment, try `py` instead.

# Share an environment

To let someone reproduce your environment with all its packages and versions, export it to a file, `environment.yml`, in the current folder (an existing file of that name is overwritten):

```bash
conda activate NLP
conda env export > environment.yml
```

The other person creates the environment from it; its first line, `name:`, sets the environment's name:

```bash
conda env create -f environment.yml
conda activate NLP
```

# More commands

See the TIPS *Useful conda and pip commands* (TIPS_NLP_Anaconda & pip useful commands.pdf), and the conda guide to environments: [conda.io/…/manage-environments.html](https://conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html).
