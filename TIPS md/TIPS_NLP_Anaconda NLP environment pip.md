---
title: "Anaconda NLP environment pip"
---

# Anaconda, NLP Environment, pip

**From the zip (the NLP Suite downloaded for Windows or Mac), skip this TIPS: Python and every package the NLP Suite needs come with it** (in its `python-env` folder). What follows is for running the NLP Suite from source code.

## STEP1 Install Anaconda & Python

Nearly all NLP routines are written in Python. You will need Anaconda and Python installed in your machine for the NLP Suite to run.

Download and install Anaconda from <https://www.anaconda.com/download>, then create the NLP environment in a command line/terminal: `conda create -n NLP python=3.11 -y` and `conda activate NLP`.

## STEP2: Install all Python packages

The NLP Suite scripts rely on a wide range of specialized Python packages. These packages need to be installed in the NLP environment.

From the main NLP Suite directory, in the NLP environment, run `pip install -r requirements.txt`, then `pip install -r requirements-windows.txt` (on a Mac, `requirements-mac.txt`), then `python -m spacy download en_core_web_sm`.

## _requirements.txt_

The main pip command is

`pip install -r requirements.txt`

requirements.txt, housed in the main NLP Suite directory, contains a complete list of all Python packages required by the NLP Suite to run.

## _The pip command: What is pip?_

**pip** is a package-management system written in Python used to install and manage software packages. Thus, if you open a command line/prompt and type

_pip install pandas_

![](media/TIPS_NLP_Anaconda_NLP_environment_pip/0002-02.png)

The command will install the pandas package.

## _Install new Python packages via pip_

STEP2 installs all Python packages required to run the NLP Suite. But new algorithms are constantly added to the NLP Suite. These new algorithms may require Python packages not originally listed in requirements.txt when you ran STEP2.

When that happens, the NLP Suite detects a missing package and will warn you that you need to use the pip install command in command line/terminal to install that specific package. For instance,

_pip install pandas_

Anaconda keeps different projects in separate environments. The NLP Suite runs in the environment called NLP that you created in STEP1.

### Permission error

The installation of some packages (e.g., pdfminer.six) may give you a permission error. In that case, add `--user` to the pip command, for instance,

`pip install pdfminer.six --user`

## _pip command does not work_

You have installed the pandas package using the pip install command. But when you run the NLP Suite gives you the error that pandas was not installed. Yet, you have done that a number of times following the instructions given by the NLP Suite. **What is going on?**

**All packages in Python are installed in specific Anaconda environments**. The NLP Suite is setup in the NLP environment. If you open a command line/terminal most likely it will open the _base_ environment.

![](media/TIPS_NLP_Anaconda_NLP_environment_pip/0002-15.png)

If you installed pandas in the base environment, it will not be recognized by the NLP Suite. You need to uninstall it from the base environment and install it in the NLP environment.

**If base appears in command line/terminal, you are in the wrong environment. But how do you get to the right NLP environment?**

## STEP3: Setup the NLP Anaconda environment for pip

Whenever you open a command line/terminal, switch to the right NLP environment before you pip install anything, by typing

`conda activate NLP`

and then change directory (CD) to the src directory under the main NLP Suite directory.

![](media/TIPS_NLP_Anaconda_NLP_environment_pip/0003-04.png)

At that point you can successfully pip install any Python package to be used by the NLP Suite.

**_pip command STILL does not work: Mac users (bash and zsh)_**

You are in the right NLP environment, you run the pip install pandas command and the NLP Suite continues to warn you that pandas is not installed. **What is going on?**

Since macOS 10.15 (Catalina) the default macOS shell has been switched from bash to zsh. If you encounter errors with the installation of some Python packages (e.g., spaCy), most likely you are running bash. To ensure that you are running zsh, open a command line/terminal and type

### chsh -s /bin/zsh

If you are running bash, type

_conda init bash_

Then run STEP2 again.

## TIPS_NLP_Anaconda & pip useful commands.pdf

Read the TIPS file TIPS_NLP_Anaconda & pip useful commands.pdf for useful conda & pip commands.
