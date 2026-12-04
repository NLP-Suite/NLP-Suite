---
title: "Anaconda & pip useful commands"
---

# Anaconda, NLP Environment, pip

**These commands are for running the NLP Suite from source code. The downloaded NLP Suite (the zip) brings its own Python (python-env) and needs no conda or pip.**

## _Useful conda commands_

### Change/activate environment

_conda activate NLP_

will place you in a specific environment (e.g., NLP)

### Create a new environment

_conda create -n NLP python=3.11 -y_

will re-create the NLP environment that you may have accidentally deleted. You will then need to run _conda activate NLP_ and _CD_ to the NLP folder then _python -m pip install -r requirements.txt_ followed by _python -m pip install -r requirements-windows.txt_ (on a Mac, _requirements-mac.txt_) to reinstall all packages and be back to where you were before deleting the NLP environment.

### Delete an environment

_conda env remove --name NLP_

will delete an environment (e.g., NLP) wrongly created or no longer necessary.

### List all environments

_conda info --envs_ or _conda env list_

either command will give you a list of the environments on your machine; you will see at least two environments, base and NLP.

### List all Python packages

_conda list_

will give you a list of all Python packages installed in a specific environment; make sure to be in the right environment by using conda activate.

**If you run the command conda list from the Anaconda prompt without activating NLP, you will list the packages of the base environment, not those of the NLP Suite.**

## _Useful pip commands: requirements_

_pip install -r requirements.txt_

### Permission error

The installation of some packages (e.g., pdfminer.six) may give you a permission error. In that case, add --user to the pip command, for instance,

_pip install pdfminer.six --user_

## _pip command does not work_

You have installed the pandas package using the pip install command. But when you run the NLP Suite, it gives you the error that pandas was not installed. Yet, you have done that a number of times following the instructions given by the NLP Suite. **What is going on?**

**All packages in Python are installed in specific Anaconda environments**. The NLP Suite is set up in the NLP environment. If you open a command line/terminal most likely it will open the _base_ environment.

![](media/TIPS_NLP_Anaconda_pip_useful_commands/0002-15.png)

_conda activate NLP_

## _Useful pip commands_

### Install a Python package

_pip install pandas_

will install a package (e.g., pandas) in the selected environment

_pip install a Python package version_

To install a specific version of a package run the command

_pip install pandas==2.2.3_

will install a specific version of a package (e.g., pandas 2.2.3) in the selected environment

### Uninstall a Python package

_pip uninstall pandas_

will uninstall a package (e.g., pandas) in the selected environment

### Show the version of Python package

_pip show pandas_

will give you the version of any package (e.g., pandas) installed in the selected environment
