---
title: "Anaconda & pip useful commands"
---

# Anaconda, NLP Environment, pip

## _Useful conda commands_

_Change/activate environment_

_conda activate NLP_

will place you in a specific environment (e.g., NLP)

_Create a new environment_

_conda create -n NLP -y_

will re-create the NLP environment that you may have accidentally deleted. You will then need to run _conda activate NLP_ and _CD_ to the NLP folder then _python -m pip install -r requirements.txt_ or _python3 -m pip install -r requirements.txt_ to reinstall all packages and be back to where you were before deleting the NLP environment.

_Delete an environment_

_conda env remove --name NLP Suite_

will delete an environment (i.e., NLP Suite) wrongly created or no longer necessary.

_List all environments_

_conda info --envs conda env list_

either command will give you a list of the environments on your machine; you will see at least two environments, base and NLP.

_List all Python packages_

_conda list_

will give you a list of all Python packages installed in a specific environment; make sure to be in the right environment by using conda activate.

**If you run the command conda list from the anaconda prompt, rather than from a specific environment, you will list all installed packages in all environments.**

Pip

_pip install – r requirements.txt_

_Permission error_

The installation of some packages (e.g., pdfminer.six) may give you a permission error. In that case, add --user to the pip command, for instance,

_pip install pdfminer.six --user_

## _pip command does not work_

You have installed the pandas package using the pip install command. But when you run the NLP Suite gives you the error that pandas was not installed. Yet, you have done that a number of times following the instructions given by the NLP Suite. **What is going on?**

**All packages in Python are installed in specific Anaconda environments** . The NLP Suite is setup in the NLP environment. If you open a command line/terminal most likely it will open the _base_ environment.

![](media/TIPS_NLP_Anaconda_pip_useful_commands/0002-15.png)

_conda activate NLP_

## _Useful pip commands_

_Install a Python package_

_pip install pandas_

will install a package (e.g., pandas) in the selected environment

_pip install a Python package version_

To install a specific version of a package run the command

_pip install pandas~=1.2.1_

will install a specific version of a package (e.g., pandas 1.2.1) in the selected environment _pip uninstall pandas_

will uninstall a package (e.g., pandas) in the selected environment

_Show the version of Python package_

_pip show pandas_

will give you the version of any package (e.g., pandas) installed in the selected environment
