---
title: "Python download install run"
---

# Python: Download, Install, and Run

_You need this TIPS only to run the NLP Suite from source code. The downloaded NLP Suite (the zip) includes its own Python and every library it uses._

## Installing Python via Anaconda

Many NLP routines are written in Python. You will need Python 3.11, the version the NLP Suite is built and tested on.

The easiest way to download and install Python is through Anaconda at <https://www.anaconda.com/download>.

**Anaconda is a great way of installing python, especially for data science. Anaconda for python comes with most (if not all) of the python libraries you are likely to need for data science. Anaconda makes it easy to install python on to a windows system and gives consistency if you work on different platforms.**

**Watch the installation video** <https://www.youtube.com/watch?reload=9&v=RzMYjN6fa9c>

**You don’t need to install Python if you installed Anaconda. You may need to set your path for python and conda if you are on a windows. If you are in a Mac, you may need to configure your .bash_profile (but it was probably done for you when you installed anaconda).**

**If you need a different version of Python or module than the one you started with use a conda environment to separate that from your main install (I use different environments for all my projects)**

## _Running Python_

Once Anaconda is installed, you will need to run Python through Anaconda by running Anaconda Prompt (it will take a while to load). Do not run Python at regular cmd prompt.

![](media/TIPS_NLP_Python_download_install_run/0002-03.png)

## Environments

<https://conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html#using-pipin-an-environment>

**_Creating an environment_**

**myenv** below can be any name you want, e.g., NLP

conda create -n NLP python=3.11

Use the flag python=3.11; otherwise, with the plain command conda create -n NLP, the pip command is not recognized.

After creating an environment you will need to activate the environment.

conda activate NLP

to exit: conda deactivate

**Install all the libraries that you need in this environment at the same time. Installing one library at a time can lead to dependency conflicts.**

**You can install all libraries via the requirements.txt**

```
pip install -r requirements.txt
pip install -r requirements-windows.txt   # on a Mac: requirements-mac.txt
```

## _Sharing an environment_

You may want to share your environment with someone else, so they can re-create a test that you have done. To allow them to quickly reproduce your environment, with all of its packages and versions, give them a copy of your environment.yml file.

### Exporting an environment via the environment file environment.yml

activate myenv

conda env export > environment.yml

The environment.yml will be placed in the current directory. Email or copy the exported environment.yml file to the other person.

```
name: NLP
channels:
  - defaults
dependencies:
  - python=3.11
  - pip
prefix: C:\Users\<you>\anaconda3\envs\NLP
```

change

name: and prefix: to the new environment’s name and path

_Note_

If you already have an environment.yml file in your current directory, it will be overwritten during this task.

### Creating a new environment via the environment file environment.yml

Use the terminal or an Anaconda Prompt for the following steps

conda env create -f environment.yml

The first line of the yml file sets the new environment's name.

Activate the new environment: conda activate myenv

## _Listing all environments_

To see a **list of all of your environments**, in your terminal window or an Anaconda Prompt, run:

conda env list

## _Removing an environment_

To **remove an environment**, in your terminal window or an Anaconda Prompt, run:

conda env remove --name myenv

You cannot be in the environment you are trying to remove. Must deactivate first then remove.

## _Activate/deactivate an environment_

Activating environments is essential to making the software in the environments work well. Activation entails two primary functions: adding entries to PATH for the environment, and running any activation scripts that the environment may contain. These activation scripts are how packages can set arbitrary environment variables that may be necessary for their operation.

To **activate** an environment: conda activate myenv

To **deactivate** an environment: conda deactivate

If conda gives an error in the activate or deactivate commands, simply type **activate myenv** or **deactivate myenv**

## _Installing Python libraries_

The libraries the NLP Suite needs are listed, with their versions, in requirements.txt (and requirements-windows.txt or requirements-mac.txt). Install them all at once with the command below, not one by one.

Most of these libraries are automatically available in Anaconda. Individual libraries can be installed via the command pip install at the anaconda prompt, for instance

pip install unidecode

You do not need to download the NLTK stopwords or other NLTK data yourself: the NLP Suite downloads what it needs the first time a tool uses it.

### Installing libraries via requirements.txt

Python scripts are VERY sensitive to the library version used to create the script. To ensure that the library will work on your computer, use the following command to install the required library version.

pip install -r requirements.txt

### Checking a library version

You can check the version of any library (e.g., unidecode) via the pip command

_pip show unidecode_

You can install a single library from the command line:

**pip install numpy** (or any of the required libraries)

### Listing libraries

Listing all libraries installed in an environment

The following command will list all libraries installed in the active environment:

conda list

**The command conda list run from the anaconda prompt, rather than from a specific environment, will list all installed libraries.**

## Running a Python script

THREE STEPS:

1. At the Anaconda prompt first enter the command

activate myenv

2. then change directory CD to where you store your python script to run

`cd <your NLP Suite folder>`

3. Then enter the command

python src/NLP_menu_main.py

(or `python src/<tool>_main.py` to open one tool directly)

This command will open the following GUI

![](media/TIPS_NLP_Python_download_install_run/0007-00.png)

**When you run Python in an active environment the command Python may not be recognized. Use py instead of python.**
