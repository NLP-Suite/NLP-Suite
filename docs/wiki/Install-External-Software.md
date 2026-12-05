### NLP Suite  ![GitHub release (latest by date)](https://img.shields.io/github/v/release/NLP-Suite/NLP-Suite?color=Green&label=Latest%20Version)  

The standalone NLP Suite build bundles most of what you need. The tools listed below are **optional**: install them only if you need the specific functionality they provide.

## Optional External Software

| Tool | When needed | Alternative already included | Download |
|------|------------|------------------------------|----------|
| **Stanford CoreNLP** | Only if you select CoreNLP as your NLP package for parsing, NER, or sentiment analysis | **Stanza** is bundled and covers parsing, NER and sentiment. A few annotators (gender, quote, normalized dates, OpenIE) need CoreNLP | [Stanford CoreNLP](https://stanfordnlp.github.io/CoreNLP/) |
| **Google Earth Pro** | For KML map visualizations | **Folium** (bundled) creates interactive HTML maps automatically when Google Earth is not installed | [Google Earth Pro](https://www.google.com/earth/about/versions/#earth-pro) |
| **Google Maps API key** | For Google Maps visualizations | **Folium** (bundled) is used automatically as a fallback | [Google Maps API key](https://developers.google.com/maps/documentation/javascript/get-api-key) |
| **Gephi** | For interactive network graph exploration | **vis.js** (bundled) produces interactive HTML network graphs | [gephi.org](https://gephi.org/users/download/) |
| **MALLET** | For LDA topic modeling via MALLET | **Gensim LDA** (bundled) provides topic modeling without external software | [MALLET 2.0.8](http://mallet.cs.umass.edu/download.php) (not 2.1, which needs a full JDK) |

Everything else (Python, Java for CoreNLP, WordNet) comes with the NLP Suite or downloads itself when first needed. On Windows, if a tool fails with a DLL error, install the Microsoft C++ Redistributable (see [Troubleshooting](Troubleshooting)).

## When the NLP Suite Prompts You

If you select a feature that requires external software (e.g., Stanford CoreNLP), the NLP Suite will detect that the software is not installed and either:

1. **Automatically fall back** to the bundled alternative (e.g., Folium instead of Google Earth), or
2. **Show a message** explaining what to install and where to download it

You do not need to install external software in advance.
