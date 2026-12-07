---
title: "Useful conda and pip commands"
---

**These commands are for running the NLP Suite from source code.** The downloaded NLP Suite (the zip) brings its own Python (`python-env`) and needs no conda or pip.

Run them in a terminal (Mac) or the Anaconda Prompt (Windows). Every pip command acts on the environment you are in: the prompt starts with its name, `(NLP)` or `(base)`.

# conda: environments

| Command | What it does |
|---|---|
| `conda activate NLP` | Switch to the NLP environment |
| `conda deactivate` | Leave it |
| `conda env list` | List your environments (at least *base* and *NLP*) |
| `conda list` | List the packages in the environment you are in |
| `conda create -n NLP python=3.13 -y` | Create the NLP environment again (e.g., after deleting it by mistake) |
| `conda env remove --name NLP` | Delete an environment (leave it first with `conda deactivate`) |

**`conda list` run in *base* lists base's packages, not the NLP Suite's.** Run `conda activate NLP` first.

After re-creating the NLP environment, reinstall its packages from the main NLP Suite folder:

```bash
conda activate NLP
pip install -r requirements.txt
pip install -r requirements-windows.txt    # on a Mac: requirements-mac.txt
```

# pip: packages

| Command | What it does |
|---|---|
| `pip install pandas` | Install a package |
| `pip install pandas==2.2.3` | Install a specific version |
| `pip uninstall pandas` | Uninstall a package |
| `pip show pandas` | Show the installed version |
| `pip install -r requirements.txt` | Install everything listed in a requirements file |
| `pip install pdfminer.six --user` | Install for your user only, if pip gives a permission error |

# pip says the package is installed, but the NLP Suite says it is not

You most likely installed it in the *base* environment. Switch to NLP and install it again:

```bash
conda activate NLP
pip install pandas
```
