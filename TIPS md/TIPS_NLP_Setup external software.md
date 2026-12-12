---
title: "Installing external software"
---

The downloaded NLP Suite brings almost everything it needs: Python and its libraries (Stanza, spaCy, NLTK, the BERT libraries), a Java runtime and MALLET. The rest downloads itself the first time a tool needs it, so be online for that first run: the language models of Stanza, spaCy and BERT, and WordNet, VerbNet and FrameNet. Four programs are not included, and each is optional:

| Program | Needed for | Without it |
|---|---|---|
| **Stanford CoreNLP** | choosing CoreNLP as parser; the gender, quote/speaker, normalized date and OpenIE annotators | Stanza and spaCy parse, tag and annotate everything else |
| **Google Earth Pro** | KML maps in Google Earth | maps open as Python folium pin maps and heat maps |
| **Google Maps API key** | Google Maps, and geocoding with Google | Nominatim geocodes, folium maps (see [Google API key](<TIPS_NLP_GIS_Google API Key.pdf>)) |
| **Gephi** | exploring the network files (`.gexf`) that SVO and Data visualization write | the same networks as interactive HTML pages (vis.js) |

You need not install any of them in advance. When you choose an option that needs one, the NLP Suite either falls back to what it has or says what to install and where to get it.

# Telling the NLP Suite where they are

In the NLP Suite menu, click **Set up** beside **External software**. The window lists, under **Missing external software**, what the NLP Suite cannot find. For each program:

1. In **Choose software**, pick it; **Download from the web** opens its download page (its **Website url** is shown beside it).
2. Download and install or unzip it.
3. With **Install on this computer**, point the NLP Suite to its folder. On a Mac, Gephi and Google Earth Pro are installed in Applications.

Click **Save** to keep the locations, in `NLP_setup_external_software_config.csv`, and close the window; **Close** asks first if there are changes you have not saved. If you later move a program's folder, the NLP Suite says so and asks for the new place.

Running from source rather than from the download, the window also offers **Java (JDK)**, which Stanford CoreNLP needs (see [Running from source](<TIPS_NLP_Running from source.pdf>)).

# Stanford CoreNLP

Download the current release from [the CoreNLP download page](https://stanfordnlp.github.io/CoreNLP/download.html): a large zip, several minutes to download. Unzip it anywhere, then choose the `stanford-corenlp-…` folder with **Install on this computer**. Give CoreNLP memory in **Setup › Parser & language**.

On Windows, unzipping can leave a folder inside a folder of the same name (`stanford-corenlp-4.5.6\stanford-corenlp-4.5.6`). Choose the inner one, the folder that holds the `.jar` files.
