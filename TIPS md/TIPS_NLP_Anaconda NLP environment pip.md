---
title: "Anaconda NLP environment pip"
---

# Anaconda, NLP Environment, pip

## STEP1 Install Anaconda & Python

Nearly all NLP routines are written in Python. You will need Anaconda and Python installed in your machine for the NLP Suite to run.

STEP1 will do that for you, downloading and installing the latest Anaconda and Python. **No hard done if you already have Anaconda and Python installed on your machine and you run STEP1. The script will simply exit.**

## STEP2: Install all Python (and Java) packages

The NLP Suite scripts rely on a wide range of specialized Python packages. These packages need to be installed in the NLP environment.

STEP2 will do that automatically for you installing all Python packages required by the NLP Suite to run.

## _requirements.txt_

The script basically runs the following pip command.

_pip install – r requirements.txt_

requirements.txt, housed in the main NLP Suite directory, contains a complete list of all Python packages required by the NLP Suite to run.

## _The pip command: What is pip?_

**pip** is a package-management system written in Python used to install and manage software packages. Thus, if you open a command line/prompt and type

_pip install pandas_

![](media/TIPS_NLP_Anaconda_NLP_environment_pip/0002-02.png)

The command will install the pandas package.

## _Install new Python packages via pip_

STEP2 will install all Python packages required to run the NLP Suite. But new algorithms are constantly added to the NLP Suite. These new algorithms may require Python packages not originally listed in requirements.txt when you ran STEP2.

When that happens, the NLP Suite detects a missing package and will warn you that you need to use the pip install command in command line/terminal to install that specific package. For instance,

_pip install pandas_

Anaconda sets up different projects in specific environments. The NLP Suite is automatically setup in an environment called NLP.

_Permission error_

The installation of some packages (e.g., pdfminer.six) may give you a permission error. In that case, add --user to the pip command, for instance,

_pip install pdfminer.six --user_

## _pip command does not work_

You have installed the pandas package using the pip install command. But when you run the NLP Suite gives you the error that pandas was not installed. Yet, you have done that a number of times following the instructions given by the NLP Suite. **What is going on?**

**All packages in Python are installed in specific Anaconda environments** . The NLP Suite is setup in the NLP environment. If you open a command line/terminal most likely it will open the _base_ environment.

![](media/TIPS_NLP_Anaconda_NLP_environment_pip/0002-15.png)

If you installed pandas in the base environment, it will not be recognized by the NLP Suite. You need to uninstall it from the base environment and install it in the NLP environment.

**If base appears in command line/terminal, you are in the wrong environment. But how do you get to the right NLP environment?**

## STEP3: Setup the NLP Anaconda environment for pip

The easiest way to open a command line/terminal in the right NLP environment is by running STEP3. **You need to do that only once (but no harm if you accidentally do that repeatedly).** After running STEP3, whenever you open a command line/terminal and type NLP (caps) you will be placed automatically in the right NLP environment.

![](media/TIPS_NLP_Anaconda_NLP_environment_pip/0003-04.png)

At that point you can successfully pip install any Python package to be used by the NLP Suite.

**You can also switch to the right NLP environment by typing**

_conda activate NLP_

But then you will also need to change directory (CD) to the src directory under the main NLP Suite directory.

STEP3 will run automatically both commands for you. Much easier!

**_pip command STILL does not work: Mac users (bash and zsh)_**

You are in the right NLP environment, you run the pip install pandas command and the NLP Suite continues to warn you that pandas is not installed. **What is going on?**

Since macOS 10.15 (Catalina) the default macOS shell has been switched from bash to zsh. The NLP-Suite setup script has been optimized for zsh not bash. If you encounter errors with the installation of some Python packages (e.g., Stacy), most likely you are running bash. To ensure that you are running zhs open a command line/terminal and type

_chsh -s /bin/zsh_

If you are running bash, type

_conda init bash_

Then run STEP2 again.

## TIPS_NLP_Anaconda & pip useful commands.pdf

Read the TIPS file TIPS_NLP_Anaconda & pip useful commands.pdf for useful conda & pip commands.
