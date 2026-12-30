### NLP Suite  ![GitHub release (latest by date)](https://img.shields.io/github/v/release/NLP-Suite/NLP-Suite?color=Green&label=Latest%20Version)  

The NLP Suite comes as a zip for Windows or a Mac with everything it needs inside: there is nothing else to install first, no Python, Anaconda or Java.

## Install

### 1. Download

1. Go to [Releases](https://github.com/NLP-Suite/NLP-Suite/releases)
2. Download the latest zip for your platform:
   - `NLP-Suite-windows-x64` (Windows 10/11)
   - `NLP-Suite-mac-arm64` (macOS on Apple Silicon: M1/M2/M3/M4/M5)

No GitHub account needed.

### What your computer needs

| Resource | Minimum |
|----------|---------|
| Free disk space | **5 GB minimum**; **8 GB** with BERT features; **~10 GB** with all optional software (see breakdown below) |
| Internet | Required for first run (model downloads) and for optional features (geocoding, web scraping) |
| RAM | 4 GB (8 GB recommended for large corpora) |

#### Where the space goes

| Component | Size | When downloaded |
|-----------|------|-----------------|
| Release zip | About 650 MB (Mac) to 680 MB (Windows) | Initial download |
| Extracted application | About 2 GB | On extraction |
| Stanza English model | Several hundred MB to 1 GB | First time you run a Stanza analysis |
| spaCy English model | ~50 MB | First time you run a spaCy analysis |
| NLTK data (WordNet, VerbNet, FrameNet, punkt) | Tens of MB | Downloaded automatically the first time a tool needs it |
| BERT models (NER, similarity, topic modeling, WSI) | Up to ~3 GB | Only if you use BERT features, downloaded on first use of each |
| Stanford CoreNLP | ~550 MB | Only if you use CoreNLP instead of Stanza; the Java runtime it needs is included |
| Google Earth Pro | ~50 MB | Only if you use KML/Google Earth visualizations; Folium (included) is an alternative |

### 2. Extract

There is no installer: just extract the zip.

- **Windows:** Right-click the downloaded zip → **Extract All** → choose a folder you can write to (Desktop or `C:\NLP_Suite`; not Program Files and not inside OneDrive, or the NLP Suite cannot update itself)
- **macOS:** Double-click the zip in Finder

### 3. Run

#### Windows

Double-click **NLP_Suite.exe** in the extracted folder.

If Windows shows **"Windows protected your PC"**:
1. Click **More info**
2. Click **Run anyway**

This only happens the first time.

#### macOS

1. Open the extracted folder and double-click **Launch NLP Suite (Mac).command**. It clears the macOS download quarantine and starts the NLP Suite.
2. The first time, macOS may block the launcher ("cannot be opened because it is from an unidentified developer"). Right-click (or Control-click) **Launch NLP Suite (Mac).command** → **Open** → **Open**. After that, a normal double-click works.

Do **not** double-click the `NLP_Suite` file itself: without the launcher it fails with a "code signature not valid" error.

> **Why is this needed?** macOS blocks unsigned applications downloaded from the internet (Gatekeeper). The launcher removes this quarantine flag so the NLP Suite can run.

### 4. First run

On the very first launch, the NLP Suite automatically creates two default configuration files so you can start testing right away:

| Setting | Default value |
|---------|--------------|
| Input folder | `lib/sampleData/newspaperArticles` (bundled sample texts) |
| Output folder | `~/Documents/NLP_output` (your Documents folder) |
| NLP package | Stanza |
| Language | English |

Change them in the NLP Suite menu with **Set up** beside **Input & output** and **Parser & language** (see [Setting up INPUT and OUTPUT](https://github.com/NLP-Suite/NLP-Suite/blob/current-stable/TIPS/TIPS_NLP_Setup%20INPUT-OUTPUT%20options.pdf)).

### 5. Updates

When you close the NLP Suite it checks for a new release. If there is one, it asks whether to download and install it (a progress window shows the download and you can cancel). Your settings (the `config` folder) and any files of your own inside the NLP Suite folder are kept. If you edited a file that came with the NLP Suite, the previous version is kept next to the new one as `NLP_Suite_previous`; otherwise it is deleted when the new version starts.

The NLP Suite can only update a folder it can write to: not Program Files, and preferably not inside OneDrive.

**Release 1.6.40 or older:** these cannot update themselves. Download the latest zip from [Releases](https://github.com/NLP-Suite/NLP-Suite/releases), unzip it in place of your current folder and copy your `config` folder across. You only need to do this once.

## What comes with it

Python and every library the tools use (Stanza, spaCy, NLTK, the BERT libraries, Plotly), a Java runtime, MALLET for topic modeling, the word lists and lexicons (NRC emotions, concreteness and iconicity ratings, first names and genders, sentiment dictionaries), sample texts in `lib/sampleData`, and the help pages. Language models and NLTK's data (WordNet among them) download themselves the first time a tool needs them.

A few programs are optional and not included: Stanford CoreNLP, Google Earth Pro, a Google Maps API key and Gephi. See [Installing external software](Install-External-Software) for what each is for and what the NLP Suite uses without it.

## Your settings: the config folder

The `config` folder, made on the first run, holds your settings; updates keep it.

- `NLP_default_IO_config.csv`: your INPUT and OUTPUT
- `NLP_default_package_language_config.csv`: your parser and language
- one file per INPUT you analyze (named after it, e.g. `newspaperArticles.csv`), so a tool opens with the same settings next time
- `Google-geocode-API_config.csv`, `Google-Maps-API_config.csv`: your Google API keys, if you use them
- `NLP_setup_external_software_config.csv`: where the optional programs are

## If it does not start

See [Troubleshooting](Troubleshooting): Windows and Mac warnings, antivirus, downloads that stall, updates.

## Running from the source code

To change the code or contribute, get the code with [Git](https://git-scm.com/downloads) and run it on your own Python:

```bash
git clone https://github.com/NLP-Suite/NLP-Suite.git
```

The branch `roberto` is where new work goes: open pull requests against it. `current-stable` is what users get.

For the Python setup, see [Running from source](https://github.com/NLP-Suite/NLP-Suite/blob/current-stable/TIPS/TIPS_NLP_Running%20from%20source.pdf); for how the code is organized, [How the NLP Suite is built](NLP-Suite-Architecture).
