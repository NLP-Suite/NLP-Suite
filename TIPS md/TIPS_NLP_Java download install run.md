---
title: "Installing Java"
---

# Java JDK

**From the zip (the NLP Suite downloaded for Windows or Mac), skip this TIPS: Java comes with it** (a Java 17 runtime in the `jre` folder of the NLP Suite), and CoreNLP and MALLET use that one (Gephi ships its own Java). What follows is for running the NLP Suite from source code.

Stanford CoreNLP and many other NLP routines are written in Java. You will need to download and install Java 17 (the version the downloaded NLP Suite ships with) from Eclipse Temurin: [adoptium.net/temurin/releases/](https://adoptium.net/temurin/releases/?version=17). Choose the installer for your machine (Windows, Mac, Linux). No account is needed.

# Windows OS: Download Java JDK

You can download Java 17 at

[adoptium.net/temurin/releases/](https://adoptium.net/temurin/releases/?version=17)

(choose Windows, x64, the .msi installer).

# Windows OS: Install Java JDK

The Java downloaded file is a Windows installer (.msi extension). Double-click the file name (the screenshot shows an older Oracle .exe installer; the Temurin .msi works the same way):

![](media/TIPS_NLP_Java_download_install_run/0003-00.png)

The executable file will do everything else, installing the software.

# Mac OS: Download Java JDK

![](media/TIPS_NLP_Java_download_install_run/0003-03.png)

On the Temurin page choose macOS and your processor (aarch64 for Apple silicon, x64 for Intel) and download the .pkg installer. (The screenshots above and below show an older Oracle JDK 14; the steps are the same.)

![](media/TIPS_NLP_Java_download_install_run/0003-05.png)

# Mac OS: Install Java JDK

Once you’ve downloaded the file, it should be in your Downloads.

![](media/TIPS_NLP_Java_download_install_run/0004-00.png)

Double-click the .pkg file to start the installer. (The older Oracle download shown here was a .dmg: double-clicking it first opened the window below, where you then double-clicked the pkg.)

![](media/TIPS_NLP_Java_download_install_run/0004-02.png)

![](media/TIPS_NLP_Java_download_install_run/0004-04.png)

You should get this installer and please follow the instructions. If the installation is successful, you should get the following prompt:

![](media/TIPS_NLP_Java_download_install_run/0005-00.png)
