---
title: "Installing Java"
---

**If you downloaded the NLP Suite zip (Windows or Mac), skip this page.** Java comes with it: a Java 17 runtime in the `jre` folder of the NLP Suite, which Stanford CoreNLP and MALLET use (Gephi ships its own Java). This page is for running the NLP Suite from source code.

Stanford CoreNLP and several other NLP tools are written in Java, so you need Java 17, the version the NLP Suite zip ships with. Get it free from Eclipse Temurin: [adoptium.net/temurin/releases](https://adoptium.net/temurin/releases/?version=17).

# Windows

1. On the Temurin page choose **Windows**, **x64** and the **.msi** installer.
2. Double-click the downloaded .msi file and follow the installer.

# Mac

1. On the Temurin page choose **macOS** and your processor: **aarch64** for Apple silicon (M1 and later), **x64** for Intel. Download the **.pkg** installer.
2. Double-click the .pkg file in your Downloads folder and follow the installer. It ends with "The installation was successful."

# Check that it worked

Open a new terminal (Mac) or Command Prompt (Windows) and type:

```bash
java -version
```

The first line of the answer should name version 17 (for example, `openjdk version "17.0.13"`). If the command is not found, close the terminal, open a new one and try again; on Windows, restart the computer if it is still not found.
