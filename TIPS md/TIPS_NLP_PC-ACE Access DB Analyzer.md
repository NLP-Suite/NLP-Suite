---
title: "PC-ACE Access DB Analyzer"
---

# Analyzing PC-ACE ACCESS Data in the NLP Suite

# QNA (Quantitative Narrative Analysis)

In a book chapter published in 2012 (Franzosi, 2012a: 83-84), Franzosi succinctly summarizes the steps involved in carrying out Quantitative Narrative Analysis (QNA).

> In the early 1980s, in search of the actor in the study of social protest and violence, I started working on a new methodological approach focused on social actors rather than variables. Key to this approach was the idea of taking stories of conflict, coming mostly from newspaper articles, and turning their words into numbers. Indeed, for a time, several of my publications bore the title “From Words to Numbers” for the technique (Franzosi, 1989, 1994, 2004). Then, I settled on Quantitative Narrative Analysis for its easy acronym, QNA (Franzosi, 2010). QNA involves four steps:

> 1. Identify and assemble a set of narrative documents for analysis (e.g., newspaper articles of conflict and violence; but could also be police reports, personal narratives as told in in-depth interviews, web narratives, or fictional narratives).

> 2. Design a “story grammar” (i.e., a basic linguistic structure that would capture in a set of categories the information contained in narrative documents namely, information on actors, their actions, and the attributes of actors and actions).

> 3. Design a computer program to store both the grammar and the coded information so as to make possible large-scale socio-historical projects (PC-ACE, Program for Computer-Assisted Coding of Events);

> 4. Analyze the data with statistical tools most appropriate for the narrative nature of the data (i.e., actors acting in time and space, rather than variables; for example, network models or GIS [Geographic Information System] tools, instead of regression models).

Franzosi’s book _Quantitative Narrative Analysis_ (2010: 3, 4) expands on the linguistics properties of the new technique.

> The tradition this book draws on is very different from the quantitative approach to texts that has been dominant in the social sciences: content analysis (Franzosi, 2004a, 2008; Krippendorf, 1980; Weber, 1990). The fundamental difference between quantitative narrative analysis (QNA) and content analysis, in its multiple variants, is that the categories of QNA are based on linguistic properties of texts—narrative texts in particular—as drawn from a literary and linguistic tradition that has worked long and hard at teasing out those properties. Content analysis, on the other hand, bases its categories on the investigator’s theoretical and/or substantive interests. In content analysis, categories vary from investigator to investigator, from subfield to subfield, although some sedimentation of categories is inevitable _within_ subfields as new investigators address previous scholarly work. … What content analysis and quantitative narrative analysis have in common, however, is the drive to quantify, to use words for the purpose of extracting numbers out of them, something foreign to the linguistic tradition of narrative analysis. The invariant linguistic properties of narrative on which QNA is based, however, help deliver more hypothesis-free data than content analysis, with its coding schemes based on investigators’ theoretical interests.

# PC-ACE (Program for Computer-Assisted Coding of Events)

Franzosi continues (2010: 59, 61, 76, 102):

> [W]ithout software, quantitative narrative analysis is not feasible, at least not on a large scale (consider the 18,000 documents of my project on Italian fascism analyzed in this book). The sheer complexity of the grammar in terms of the number of categories and their relational properties would confine the use of QNA to trivial examples. If “no software, no QNA,” what are the options? … PC-ACE probably offers the most comprehensive approach to quantitative narrative analysis, but CAQDAS packages as well do allow a minimal implementation of QNA. … PC-ACE (Program for Computer-Assisted Coding of Events, available for free download at http://www.pc-ace.com) is a software program that I designed to carry out quantitative narrative analysis for large-scale socio-historical research (for a more in-depth, technical treatment, see Franzosi & Cunial, 2009). It is a Microsoft ACCESS application designed to deal with complex data structures in very flexible ways. … PC-ACE (Program for Computer-Assisted Coding of Events, available for free download at http://www.pc-ace.com) is a relational database management system (RDBMS) application of Microsoft Access that I designed to carry out quantitative narrative analysis. PC-ACE has several features designed for optimal quantitative narrative analysis (e.g., setup of a specific story grammar, maximization of data-entry speed and data reliability, data query and data update).[^1]

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0004-00.png)

Figure 1 – The opening window of PC-ACE (Program for Computer-Assisted Coding of Events)

The combination of QNA and PC-ACE allowed users to collect far richer, more reliable, and nearly hypothesis-free event data, where someone does something in time and space pro/against someone else. PC-ACE displayed data in narrative form (see below, where the setup categories of the data collection grammar are the labels in brackets and the data taken from source documents (typically, newspapers) follow each colon).

> Semantic triplet: [Subject: [Actor... (Name of individual actor: negro)]] [Action: (Verb phrase: attacks from behind) [Time... (Definite date: October 14, 1896)] [Space..City: (City name: near Griffin) (Locality: woods)]]] [Object: [Actor... (Name of individual actor: woman)] [Name of individual: Blanche Gray] [Marital status: single]]

> Semantic triplet: [Subject: [Actor... (Name of individual actor: negro)]] [Action: (Verb phrase: chokes) [Time... (Definite date: October 14, 1896)] [Space..City: (City name: near Griffin) (Locality: woods)]]] [Object: [Actor... (Name of individual actor: woman)] [Name of individual: Blanche Gray] [Marital status: single]]

> Semantic triplet: [Subject: [Actor... (Name of individual actor: negro)]] [Action: (Verb phrase: rapes) [Time... (Definite date: October 14, 1896)] [Space..City: (City name: near Griffin) (Locality: woods)]]] [Object: [Actor... (Name of individual actor: woman)] [Name of individual: Blanche Gray] [Marital status: single]]

Franzosi used PC-ACE on two different large-scale socio-historical projects: the rise of Italian fascism (1919-1922) (5 newspapers and over 50,000 semantic triplets) and lynchings in Georgia (1875-1930) (over 5,000 newspapers and 7,000 semantic triplets). In this chapter, as a way of illustration, we focus on the Georgia lynchings project.

Unfortunately, PC-ACE is no longer supported and the domain name (www.pc-ace.com) has been lost. In recent years, Franzosi has shifted his focus on developing automatic, rather than computer-assisted, approaches to textual analysis based on Natural Language Processing (NLP) tools: the NLP Suite, an open-source, freeware Python package publicly available on GitHub (https://github.com/NLP-Suite/NLP-Suite/wiki) (see Fig. 2).

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0005-03.png)

Figure 2 – The welcome screen of earlier versions of the NLP Suite (the current version opens directly on the main menu)

The NLP Suite contains not just NLP tools (annotators, parsers, coreference resolution, sentiment analysis in BERT, spaCy, Stanford CoreNLP, Stanza), but a variety of data handling and data visualization tools (e.g., standard charts such as bar, line and pie charts, but also wordclouds, sunburst, treemap, colormap, and Sankey charts, network graphs, geographic maps in Google Earth Pro and Google Maps and Python folium maps).

In the NLP Suite main menu, the Data & files category lists ‘PC-ACE database (via Pandas)’ (Fig. 3), a set of functions to analyze and visualize the database data collected with PC-ACE (via Pandas).

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0006-01.png)

Figure 3 – The main menu GUI (Graphical User Interface) of the NLP Suite

## The PC-ACE Tables Analyzer GUI

In input, the PC-ACE Tables Analyzer expects a directory of Excel (xlsx) files exported from the PC-ACE ACCESS tables. The TIPS file _TIPS_NLP_PC-ACE - Export ACCESS tables to Excel.pdf_ explains how to export them.

Being built on a Microsoft ACCESS relational database, “you can use PC-ACE for a bibliography, a telephone directory, a company’s parts or customer inventory,” but, of course, the best application is narrative analysis (Franzosi, 2010: 76). The PC-ACE Tables Analyzer GUI was designed to allow NLP Suite users to analyze narrative data previously collected using PC-ACE (Program for Computer-Assisted Coding of Events). And since QNA is fundamentally about social actors doing social actions in time and space, the 5 Ws of journalism, Who, What, When, Where, and Why, the NLP Suite PC-ACE GUI should allow users to analyze any of these items and, especially, the relationship between the Who and the What.

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0007-01.png)

Figure 4 – The PC-ACE Tables Analyzer GUI (Graphical User Interface) of the NLP Suite

The widgets in the GUI allow the user to explore different aspects of the data collected. Users can explore the setup structure of the grammar, finding parents and children of any object. The GUI now has four tabs (Fig. 4 shows an earlier, single-page version): Grammar (view and update the grammar and the table relations), Cross-complex query (export complex objects and their parents, children, sources and comments; export simplex values with charts, a time chart or a GIS map), Data look up, and Data validation (spell-check and lemmatization of simplex values). Users can obtain frequency distributions and bar charts of any complex and simplex object, such as the social actors involved in the events (individuals, collective actors, organizations), time and space.

## Actors

Fig. 5 and Fig. 6 provide the frequency distributions of the most frequent social actors (individual and collective) found in the Georgia lynching PC-ACE database (1875-1935). Among the individuals, negros, in the newspaper language of the times, are the most frequent actors at 3 times the frequency of white men. White women, women, and girls also appear as the most frequent individual actors. Some 50% of all lynchings occur over violence of gender norms where even looking at a white woman may be a violation of such norms. And mobs and posse are among the most frequent collective actors (Fig. 6) along with men (white men) and crowds.

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0008-01.png)

Figure 5 – Bar chart of the most frequent individuals mentioned in the Georgia lynching (1875-1935) PC-ACE database

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0008-03.png)

Figure 6 – Bar chart of the most frequent collective actors mentioned in the Georgia lynching (1875-1935) PC-ACE database

## Time of day

Figure 7 displays a bar chart of the most frequent times of day (with more than 100 mentions) in the Georgia lynching (1875-1935) PC-ACE database. Most actions occur at night. Certainly, lynchings as the SVO results of Who does What would confirm.

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0009-01.png)

Figure 7 – Bar chart of the most frequent times of day mentioned in the Georgia lynching (1875-1935) PC-ACE database

## Space

The GIS map option of the Simplex row (Cross-complex query tab), applied to a location simplex such as City name, extracts and visualizes all locations mentioned in a PC-ACE database. In the Georgia lynchings PC-ACE database, there are over 300 locations. Most locations have very low frequencies (in fact, a frequency of 1 for some 50 locations), but some, like Macon, Athens, East Point have very high frequencies (see Fig. 8).

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0009-06.png)

Figure 8 – Bar chart of locations mentioned in the Georgia lynching (1875-1935) PC-ACE database (with frequencies greater than 20)

There are also several mentions of countries in the database (see, Fig. 9) with 6,000 references to the United States and Canada trailing at a distant 176 frequency.

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0010-02.png)

Figure 9 – Most frequent countries mentioned in the Georgia lynching (1875-1935) PC-ACE database (with frequencies greater than 5)

The distinct advantage of working with the NLP Suite is that the Space algorithms can take advantage of several functions available in the Suite: geocoding of location names via Nominatim (i.e., getting the latitude and longitude waypoints indispensable for mapping) and mapping in Google Earth Pro (pin map, Fig. 10) and Google Maps (heat map, Fig. 11).

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0011-00.png)

Figure 10 – Google Earth Pro pin map of locations mentioned in the Georgia lynching (1875-1935) PC-ACE database

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0011-02.png)

Figure 11 – Google Maps heat map of locations mentioned in the Georgia lynching (1875-1935) PC-ACE database

Both pin and heat maps show how far-reaching the news of lynching events was.

# Semantic Triplet: SVO

The semantic triplet (or SVO, Subject, Verb, Object) is at the heart of QNA (see Franzosi, 2010: 25-27). Earlier versions of the GUI extracted all the triplets in a PC-ACE database and visualized them in Sankey flowcharts, Gephi network graphs, and wordclouds, as in the figures below; the current GUI shows each triplet’s Subject, Verb and Object in the story form exported from the Complex row. Sankey and Gephi charts are interactive: by hovering over any actor, the chart will highlight the action (Verb) and Object of the action for the selected actor. Unfortunately, in print, these interactive effects are lost. The Sankey flowchart of Fig. 12 visualizes the top 5 most frequent Subjects (sheriff, crowd, mob, posse, negro, in the newspaper language of the time). The Gephi network graphs of Fig. 13 and Fig. 14 (with the actor mob highlighted) display the wide set of relations coded as semantic triplets.

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0012-04.png)

Figure 12 – Sankey flowchart of semantic triplets (SVOs – Subject-Verb-Object) relationships mentioned in the Georgia lynching (1875-1935) PC-ACE database

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0013-00.png)

Figure 13 – Gephi network graph of semantic triplets (SVOs – Subject-Verb-Object) relationships mentioned in the Georgia lynching (1875-1935) PC-ACE database

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0014-00.png)

Figure 14 – Gephi network graph of semantic triplets (SVOs – Subject-Verb-Object) relationships mentioned in the Georgia lynching (1875-1935) PC-ACE database (hovering over mob)

The wordcloud of Fig. 15 provides a succinct summary of all semantic triplets, with Subjects in red, Verbs in blue, and Objects in green.

![](media/TIPS_NLP_PC_ACE_Access_DB_Analyzer/0015-00.png)

Figure 15 – Wordcloud of semantic triplets (SVOs – Subject-Verb-Object) relationships mentioned in the Georgia lynching (1875-1935) PC-ACE database: Subject (red), Verb (blue), Object (green)

# Conclusions

In this chapter, we have shown how to convert the tables of a PC-ACE Microsoft ACCESS database into Python Pandas files, extract the information, and analyze it with a variety of statistical and visualization tools available in the Python package NLP Suite, publicly available on GitHub (https://github.com/NLP-Suite/NLP-Suite/wiki). The question is: Why bother? There are two good reasons.

First, PC-ACE is no longer available and supported. But you may have data stored in a PC-ACE database that you need to analyze. PC-ACE, unfortunately, has very limited data analysis and visualization options. To carry out more sophisticated analyses beyond frequency distributions, you need to be able to export your database tables so that you can analyze the data in a different environment.

Second, the NLP Suite provides such analytical environment for PC-ACE data.[^2] The NLP Suite offers a wide range of data analysis options well beyond the ones shown here. You can analyze and visualize data with Sunburst, treemap, colormap, timemapper charts, boxplots. Furthermore, if the source documents available in PC-ACE database are in text format, the package offers a wide range of automatic textual analysis options, from parsers to SVO extractor, automatic ways of going from texts to geographic maps via the NER (Named Entity Recognition) of Stanford CoreNLP, Stanza, spaCy or BERT to extract locations, geocode them via Nominatim, and map them via Google Earth Pro, Google Maps or Python Folium package, coreference resolution, sentiment analysis in BERT, spaCy, Stanford CoreNLP, and Stanza, style analysis with n-grams and co-occurrences, text readability and sentence complexity, knowledge graphs via WordNet, DBpedia, and YAGO.

# References

- Franzosi, Roberto, Sophie Doyle, Laura McClelland, Caddie Putnam Rankin, Stefania Vicari. 2013. “Quantitative Narrative Analysis. Software Options Compared: PC-ACE and CAQDAS (ATLAS.ti, MaxQda, and NVivo).” _Quality and Quantity_, Vol. 47, No. 6, pp. 3219-3247.

- Franzosi, Roberto. 2012a. “On Quantitative Narrative Analysis.” In: pp. 75-98, James A. Holstein and Jaber F. Gubrium (eds.), _Varieties of Narrative Analysis_. Thousand Oaks, CA: Sage.

- Franzosi, Roberto. 2012b. “Ways of Measuring Agency and Action: An Application of Quantitative Narrative Analysis to Lynchings in Georgia (1875-1930).” Joint author with Gianluca De Fazio and Stefania Vicari. In: pp. 1-41, Tim Liao (ed.), _Sociological Methodology_, Vol. 42.

- Franzosi, Roberto. 2010. _Quantitative Narrative Analysis (Quantitative Applications in the Social Sciences)_. Beverly Hills, CA: Sage.

- Franzosi, Roberto. 2004. _From Words to Numbers: Narrative, Data, and Social Science_. Cambridge: Cambridge University Press.

- Franzosi, Roberto. 1999. “The Return of the Actor. Networks of Interactions Among Social Actors During Periods of High Mobilization (Italy, 1919–22).” Special issue of _Mobilization_, Ruud Koopmans and Dieter Rucht (eds.), Vol. 4, No. 2, pp. 131–49.

- Franzosi, Roberto. 1998. “Narrative as Data. Linguistic and Statistical Tools for the Quantitative Study of Historical Events,” special issue of _International Review of Social History_. “New Methods in Historical Sociology/Social History” Marcel van der Linden and Larry Griffin (eds.), Vol. 43, pp. 81–104.

- Franzosi, Roberto. 1998. “Narrative Analysis – Why (And How) Sociologists Should Be Interested in Narrative.” In: pp. 517–54, John Hagan (ed.), _The Annual Review of Sociology_, Palo Alto: Annual Reviews.

- Franzosi, Roberto. 1997. “Mobilization and Counter-Mobilization Processes: From the ‘Red Years’ (1919–20) to the ‘Black Years’ (1921–22) in Italy.  A New Methodological Approach to the Study of Narrative Data.” Special issue of _Theory and Society_ on “New Directions in Formalization and Historical Analysis,” Vol. 26, Nos. 2–3, pp. 275–304, Roberto Franzosi and John Mohr (eds.).

- Franzosi, Roberto. 1995. “Computer Assisted Content Analysis of Newspapers: Can We Make an Expensive Research Tool More Efficient?” _Quality and Quantity_, No. 29, pp. 157–72.

- Franzosi, Roberto. 1994. “From Words to Numbers: A Set Theory Framework for the Collection, Organization and Analysis of Narrative Data.” In: pp. 105–36, Peter Marsden (ed.), _Sociological Methodology_, Vol. 24, Oxford: Basil Blackwell.

- Franzosi, Roberto. 1990. “Computer Assisted Coding of Textual Data Using Semantic Text Grammars.” _Sociological Methods and Research_, Vol. 19, No. 2, pp. 224–56.

- Franzosi, Roberto. 1990. “Strategies for the Prevention, Detection and Correction of Measurement Error in Data Collected from Textual Sources.” _Sociological Methods and Research_, Vol. 18, No. 4, pp. 442–71.

- Franzosi, Roberto. 1989. “From Words to Numbers: A Generalized and Linguistics Based Coding Procedure for Collecting Event Data from Newspapers.” In: pp. 263–98, Clifford Clogg (ed.), _Sociological Methodology_, Vol. 19, Oxford: Basil Blackwell.

[^1]: On a comparison of QNA implementations in PC-ACE and various CAQDAS packages, see Franzosi et al. 2013.

[^2]: R, Stata, SPSS could also be suitable analytic options.
