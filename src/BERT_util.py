# import statements
# BERT is available as a multilingual model in 102 languages
import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window,
        "BERT_util",
        [
            "os",
            "transformers",
            "csv",
            "argparse",
            "tkinter",
            "time",
            "stanza",
            "sklearn",
            "sacremoses",
            "sentencepiece",
            "sentence_transformers",
        ],
    )
    == False
):
    sys.exit(0)


from collections import Counter
import csv
import os
import re
import time
import tkinter.messagebox as mb

import pandas as pd

# Visualization
from sentence_transformers import SentenceTransformer

##from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from transformers import (
    AutoModelForTokenClassification,
    AutoTokenizer,
    pipeline,
)

import charts_util
import IO_csv_util
import IO_files_util
import IO_internet_util
import IO_user_interface_util
import statistics_txt_util
import word2vec_distances_util
import word2vec_tsne_plot_util


def _bert_first_download_alert(model_id):
    cache_dir = os.path.join(
        os.path.expanduser("~"), ".cache", "huggingface", "hub", "models--" + model_id.replace("/", "--")
    )
    if not os.path.isdir(cache_dir):
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            6000,
            "BERT model download",
            'Downloading the BERT model "'
            + model_id
            + '" for the first time.\n\nThis is a one-time download. Please be patient, it may take several minutes depending on your internet connection.',
            False,
        )


# Provides NER tags per sentence for every doc and stores in a csv file
def NER_tags_BERT(
    window, inputFilename, inputDir, outputDir, configFileName, mode, chartPackage, dataTransformation, NERs=""
):
    _bert_first_download_alert("djagatiya/ner-roberta-base-ontonotesv5-englishv4")
    tokenizer = AutoTokenizer.from_pretrained("djagatiya/ner-roberta-base-ontonotesv5-englishv4")
    model = AutoModelForTokenClassification.from_pretrained("djagatiya/ner-roberta-base-ontonotesv5-englishv4")

    inputDocs = IO_files_util.getFileList(
        inputFilename, inputDir, fileType=".txt", silent=False, configFileName=configFileName
    )

    Ndocs = str(len(inputDocs))

    result = []
    filesToOpen = []

    if not IO_internet_util.check_internet_availability_warning("BERT_util.py (Function BERT NER)"):
        return

    startTime = IO_user_interface_util.timed_alert(
        window, 2000, "Analysis start", "Started running BERT for NER annotators at", True, "", True
    )

    # create output subdirectory
    outputDir = IO_files_util.make_output_subdirectory(
        inputFilename, inputDir, outputDir, label="NER_BERT", silent=True
    )

    # Create the NER pipeline ONCE (not per sentence — was a major performance bug)
    # aggregation_strategy="simple" pre-joins multi-word entities (e.g., "New York" → single LOC)
    nlp = pipeline("ner", model=model, tokenizer=tokenizer, aggregation_strategy="simple")

    from Stanza_functions_util import sentence_split_stanza_text, stanzaPipeLine

    documentID = 0
    for doc in inputDocs:
        head, tail = os.path.split(doc)
        documentID = documentID + 1
        # NER
        print("Processing file " + str(documentID) + "/" + str(Ndocs) + " " + tail)

        header = ["Word", "NER", "Sentence ID", "Sentence", "Document ID", "Document"]
        with open(doc, encoding="utf-8", errors="ignore") as f:
            fullText = f.read()
            fullText = fullText.replace("\n", " ")

        sentences = sentence_split_stanza_text(stanzaPipeLine(fullText))
        sentenceID = 0

        for s in sentences:
            sentenceID = sentenceID + 1
            ner_result = nlp(s)

            for el in ner_result:
                result.append(
                    [
                        el["word"],
                        el["entity_group"],
                        sentenceID,
                        s,
                        documentID,
                        IO_csv_util.dressFilenameForCSVHyperlink(doc),
                    ]
                )

    # filter to the user-selected tags (when a subset is selected); column 1 is the NER tag
    selected = {t.strip() for t in str(NERs).replace(",", " ").split() if t.strip() and "---" not in t}
    full_set = set(NER_dict["NERs"])
    if selected and not (selected >= full_set):  # a proper subset was selected
        result = [row for row in result if row[1] in selected]

    result.insert(0, header)

    outputFilename = IO_files_util.generate_output_file_name(inputFilename, inputDir, outputDir, ".csv", "NER_BERT")
    IO_error = IO_csv_util.list_to_csv(window, result, outputFilename)

    if not IO_error:
        filesToOpen.append(outputFilename)
        import parsers_annotators_visualization_util

        kwargs = NER_dict
        outputFiles = parsers_annotators_visualization_util.parsers_annotators_visualization(
            configFileName,
            inputFilename,
            inputDir,
            outputDir,
            outputFilename,
            ["NER"],
            kwargs,
            chartPackage,
            dataTransformation,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        IO_user_interface_util.timed_alert(
            window, 2000, "Analysis end", "Finished running BERT NER annotator at", True, "", True, startTime, True
        )

        return filesToOpen


def stanza_words(stanza_doc, lemmatize):
    """Every word of a Stanza doc, across ALL its sentences, as lemmas when lemmatize is on.

    (Stanza_functions_util.tokenize_stanza_text returns only the LAST sentence's words, and a regex
    "sentence" can hold several Stanza ones.)
    """
    return [key for _, key in stanza_word_pairs(stanza_doc, lemmatize)]


def stanza_word_pairs(stanza_doc, lemmatize):
    """(word as written, word as counted) for every word of a Stanza doc: the model reads the first, in its
    sentence; the embedding is filed under the second (the lemma when lemmatizing)."""
    return [
        (word.text, (word.lemma or word.text) if lemmatize else word.text)
        for sentence in stanza_doc.sentences
        for word in sentence.words
    ]


def accumulate_word_vectors(word_ids, token_vectors, keys, sums, counts, keep):  # noqa: PLR0913, PLR0917
    """Adds one sentence's word vectors to the running sums (#1671).

    word_ids: for each model token, the index of the word it is a piece of (None for <s>, </s>, padding), as the
    fast tokenizer's word_ids() gives it; token_vectors: the model's last layer, one row per token; keys: the
    word (or lemma) each word index is filed under. A word's vector in the sentence is the mean of its pieces.
    """
    pieces = {}
    for position, word in enumerate(word_ids):
        if word is not None:
            pieces.setdefault(word, []).append(position)
    for word, positions in pieces.items():
        key = keys[word]
        if key not in keep:
            continue
        vector = token_vectors[positions].mean(axis=0)
        sums[key] = sums[key] + vector if key in sums else vector
        counts[key] = counts.get(key, 0) + 1


def contextual_word_embeddings(encode, sentences, keep, batch_size=32):
    """{word: its vector averaged over every occurrence in the corpus}, for the words in keep (#1671).

    sentences: [(words as written, words as counted)]; encode(batch of written word lists) returns, per
    sentence, (word_ids, token_vectors). Each word used to be encoded alone, so its vector did not depend on
    the corpus at all.
    """
    sentences = [s for s in sentences if s[0]]
    sums, counts = {}, {}
    for start in range(0, len(sentences), batch_size):
        batch = sentences[start : start + batch_size]
        for (_, keys), (word_ids, vectors) in zip(batch, encode([s for s, _ in batch]), strict=True):
            accumulate_word_vectors(word_ids, vectors, keys, sums, counts, keep)
    return {key: sums[key] / counts[key] for key in sums}


def transformer_encoder(model):
    """encode() for contextual_word_embeddings, from a SentenceTransformer: its tokenizer and transformer, the
    last hidden layer per token. RoBERTa tokenizers need add_prefix_space for words given already split."""
    import torch
    from transformers import AutoTokenizer

    module = model[0]
    tokenizer = AutoTokenizer.from_pretrained(module.tokenizer.name_or_path, add_prefix_space=True)
    network = module.auto_model
    network.eval()
    max_length = min(int(getattr(module, "max_seq_length", 512) or 512), 512)

    def encode(batch):
        encoded = tokenizer(
            batch, is_split_into_words=True, truncation=True, max_length=max_length, padding=True, return_tensors="pt"
        )
        with torch.no_grad():
            hidden = network(**{k: v.to(network.device) for k, v in encoded.items()}).last_hidden_state
        hidden = hidden.cpu().numpy()
        return [(encoded.word_ids(i), hidden[i]) for i in range(len(batch))]

    return encode


def csv_word_rows(doc_sentences, kept_words):
    """(Document ID, document, Sentence ID, sentence, word) for each kept word, document by document.

    doc_sentences is [(document, [(sentence, words), ...]), ...]; IDs are 1-based.
    """
    for documentID, (doc, sentence_words) in enumerate(doc_sentences, start=1):
        for sentenceID, (s, words) in enumerate(sentence_words, start=1):
            for w in words:
                if w in kept_words:
                    yield documentID, doc, sentenceID, s, w


# Creates a list of vectors/word embeddings for input files and subsequently plots them on a 2d graph
def word_embeddings_BERT(
    window,
    inputFilename,
    inputDir,
    outputDir,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    vis_menu_var,
    dim_menu_var,
    compute_distances_var,
    top_words_var,
    keywords_var,
    lemmatize_var,
    remove_stopwords_var,
    configFileName,
):
    _bert_first_download_alert("sentence-transformers/all-distilroberta-v1")
    model = SentenceTransformer("sentence-transformers/all-distilroberta-v1")
    inputDocs = IO_files_util.getFileList(
        inputFilename, inputDir, fileType=".txt", silent=False, configFileName=configFileName
    )
    filesToOpen = []
    Ndocs = str(len(inputDocs))
    header = ["Word", "Vector", "Sentence ID", "Sentence", "Document ID", "Document"]
    csv_result = []
    result = []
    documentID = 0
    all_words = []
    words_to_embed = []
    word_embeddings = {}
    tsne_df = None

    bad_chars = [";", ":", "", "*", '"', "'", "“", "”", "—", "’s", "n’t"]
    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running BERT word embeddings at", True
    )

    if inputFilename.endswith("csv"):
        word_vectors = None
        result_df = None
        outputFiles = word2vec_distances_util.compute_word2vec_distances(
            inputFilename,
            inputDir,
            outputDir,
            chartPackage,
            dataTransformation,
            word_vectors,
            result_df,
            keywords_var,
            compute_distances_var,
            top_words_var,
        )
        filesToOpen.extend(outputFiles)
        return filesToOpen

    # TODO Naman notice how Word2Vec_Gensim_util has the option of using a .csv file of already computed vectors
    #   so that you can simply use this file to visualize different cosine similarities or
    #   compute distances if you had not previously done so
    # compute only distances if inputFile is csv
    # if inputFilename.endswith('csv'):
    # DONE

    # TODO Naman notice how Word2Vec_main has the option of lemmatzing
    #   this needs to be implemented similarly to Word2Vec_Gensim_util
    # DONE
    if lemmatize_var:
        stanzaPipeLine = IO_internet_util.stanza_pipeline(lang="en", processors="tokenize, lemma")
        print("Tokenizing and Lemmatizing...")
    else:
        stanzaPipeLine = IO_internet_util.stanza_pipeline(lang="en", processors="tokenize")
        print("Tokenizing...")

    # per document: (document path, [(sentence, words), ...]). Kept so the csv below is built from EACH
    # document's own sentences; it used to re-read every document but loop over the leftover `sentences`
    # variable, i.e. the LAST document's sentences, once per document.
    doc_sentences = []
    model_sentences = []  # (words as written, words as counted) per sentence, for the model (#1671)
    for doc in inputDocs:
        head, tail = os.path.split(doc)
        documentID = documentID + 1
        # word embeddings
        print("Processing file " + str(documentID) + "/" + str(Ndocs) + " " + tail)

        with open(doc, encoding="utf-8", errors="ignore") as f:
            fullText = f.read()
            fullText = fullText.replace("\n", " ")

        # Splitting into sentences here so we can print out the sentence that the word is used in, in order to see the context

        sentences = split_into_sentences(fullText)
        sentence_words = []
        for s in sentences:
            # add all the words from the docs into a list
            # the local pipeline above (NOT Stanza_functions_util's, whose import here used to shadow it and
            # made the Lemmatize option a no-op)
            pairs = stanza_word_pairs(stanzaPipeLine(s), lemmatize_var)
            words = [key for _, key in pairs]
            sentence_words.append((s, words))
            model_sentences.append(([written for written, _ in pairs], words))
            all_words.extend(words)
        doc_sentences.append((doc, sentence_words))

    # remove stop words from all_words list if that option has been selected in the GUI
    if remove_stopwords_var:
        words_to_embed = statistics_txt_util.excludeStopWords_list(all_words)
    else:
        words_to_embed = all_words

    # Encode UNIQUE words only. words_to_embed keeps every occurrence, so encoding it re-embeds the same
    # token thousands of times (Harry Potter: 25,628 tokens) -- pure waste, since the dict below collapses
    # duplicates anyway. Keep the frequency counts for the top-N plot selection further down.

    _word_freq = Counter(words_to_embed)
    _unique_words = list(_word_freq.keys())
    print(
        f"\nStarted running BERT Word2Vec model on {len(_unique_words)} distinct words "
        f"({len(words_to_embed)} tokens) at {time.asctime(time.localtime(time.time()))}"
    )
    # in context (#1671): every sentence through the model once, each word averaged over its occurrences; each
    #   word used to be encoded alone, so the vectors described the model's English, not this corpus
    contextual = contextual_word_embeddings(transformer_encoder(model), model_sentences, set(_unique_words))
    # a word only past the model's 512 tokens of a very long sentence has no context vector: encoded alone
    alone = [w for w in _unique_words if w not in contextual]
    if alone:
        print(f"   {len(alone)} words only in sentences longer than the model reads: encoded on their own")  # noqa: T201
        contextual.update(zip(alone, model.encode(alone), strict=True))
    word_embeddings = {w: contextual[w] for w in _unique_words}

    # progress note (NOT the finish -- the real "Finished running BERT word embeddings at HH:MM
    # taking ..." timed_alert fires at the end of this function). Reworded off the old raw-asctime
    # "Finished running BERT Word2Vec model ..." line so there aren't two differently-formatted
    # "Finished" messages.
    print(f"\nBERT Word2Vec: computed embeddings for {len(word_embeddings)} distinct words; building output...")

    # Plotting the word embeddings
    ## visualization
    # fewer than two words: no t-SNE map (word2vec_tsne_plot_util.tsne_perplexity, #1534)
    if "Do not plot" not in vis_menu_var and len(word_embeddings) >= 2:
        # t-SNE is ~O(n^2): run it on the TOP-N most frequent words only, NOT every word. On a large
        # corpus (Harry Potter: 25k+ distinct words) t-SNE over all of them is effectively unbounded --
        # and a 25k-point map is an unreadable hairball anyway. top_words_var is the intended cap (the
        # profiler asks for the top 200). Falsy/0 -> all words (small corpora / the standalone "all" case).
        import numpy as _np

        _topn = int(top_words_var) if top_words_var else 0
        _plot_words = [w for w, _ in _word_freq.most_common(_topn)] if _topn > 0 else list(word_embeddings.keys())
        _plot_vectors = _np.array([word_embeddings[w] for w in _plot_words])
        _perplexity = word2vec_tsne_plot_util.tsne_perplexity(max(2, len(_plot_words)))
        print(
            f"\nStarted preparing charts via t-SNE for the top {len(_plot_words)} of "
            f"{len(word_embeddings)} distinct words at {time.asctime(time.localtime(time.time()))}"
        )
        if dim_menu_var == "2D":
            tsne = TSNE(n_components=2, perplexity=_perplexity, random_state=0)
            xys = tsne.fit_transform(_plot_vectors)
            xs = xys[:, 0]
            ys = xys[:, 1]
            tsne_df = pd.DataFrame({"Word": _plot_words, "x": xs, "y": ys})

            fig = word2vec_tsne_plot_util.plot_interactive_graph(tsne_df)
            fig_words = word2vec_tsne_plot_util.plot_interactive_graph_words(tsne_df)

        else:
            tsne = TSNE(n_components=3, perplexity=_perplexity, random_state=0)
            xyzs = tsne.fit_transform(_plot_vectors)
            xs = xyzs[:, 0]
            ys = xyzs[:, 1]
            zs = xyzs[:, 2]
            tsne_df = pd.DataFrame({"Word": _plot_words, "x": xs, "y": ys, "z": zs})

            fig = word2vec_tsne_plot_util.plot_interactive_3D_graph(tsne_df)
            fig_words = word2vec_tsne_plot_util.plot_interactive_3D_graph_words(tsne_df)

        print(
            f"\nSaving csv vector file and html graph output for top {top_words_var} of {len(word_embeddings)} non-distinct words at {time.asctime(time.localtime(time.time()))}"
        )

        ### write output html graph
        outputFilename = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".html", "Word2Vec_vector_ALL_words"
        )
        if not fig_words == "none":
            outputFilename = IO_files_util.generate_output_file_name(
                inputFilename, inputDir, outputDir, "_words.html", "Word2Vec_vector_ALL_words"
            )
            fig_words.write_html(outputFilename)
            filesToOpen.append(outputFilename)
        outputFilename = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".html", "Word2Vec_vector_ALL_words"
        )
        dist_outputFilename = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".csv", "Word2Vec_top_" + str(top_words_var) + "_Euclidean_dist"
        )
        fig.write_html(outputFilename)
        filesToOpen.append(outputFilename)

    print(f"\nStarted preparing the csv vector file at {time.asctime(time.localtime(time.time()))}")

    # Will add every relevant sentence s to our csv output file, so we have to loop through them here
    for documentID, doc, sentenceID, s, w in csv_word_rows(doc_sentences, set(words_to_embed)):
        # Adding rows to our output for the csv file with words, their vectors, and the sentences they are found in
        csv_result.append(
            [w, word_embeddings[w], sentenceID, s, documentID, IO_csv_util.dressFilenameForCSVHyperlink(doc)]
        )

    print(
        f"\nSaving csv vector file for {len(csv_result)} non-distinct words at {time.asctime(time.localtime(time.time()))}"
    )

    result_df = pd.DataFrame(csv_result, columns=header)

    # write csv file
    outputFilename = IO_files_util.generate_output_file_name(
        inputFilename, inputDir, outputDir, ".csv", "Word2Vec_vector_ALL_words"
    )
    result_df.to_csv(outputFilename, encoding="utf-8", index=False)

    filesToOpen.append(outputFilename)

    # compute distances
    if compute_distances_var:
        outputFiles = word2vec_distances_util.compute_word2vec_distances(
            inputFilename,
            inputDir,
            outputDir,
            chartPackage,
            dataTransformation,
            None,  # with BERT=True the vectors are read from result_df
            result_df,
            keywords_var,
            compute_distances_var,
            top_words_var,
            BERT=True,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        # print(f'\nStarted computing word distances between top {top_words_var} words at {time.asctime( time.localtime(time.time()))}')
        # # find user-selected top most-frequent words
        # # word vectors
        # tmp_result = result_df['Word'].value_counts().index.tolist()[:top_words_var]
        # tmp_result_df = result_df.loc[result_df['Word'].isin(tmp_result)]
        # tmp_result_df.drop_duplicates(subset=['Word'], keep='first', inplace=True)
        # tmp_result_df = tmp_result_df.reset_index(drop=True)
        #
        # if not 'Do not' in vis_menu_var:
        #     # TSNE x,y (z) coordinates
        #     tmp_tsne = tsne_df['Word'].value_counts().index.tolist()[:top_words_var]
        #     tmp_tsne_df = tsne_df.loc[tsne_df['Word'].isin(tmp_tsne)]
        #     tmp_tsne_df.drop_duplicates(subset=['Word'], keep='first', inplace=True)
        #     tmp_tsne_df = tmp_tsne_df.reset_index(drop=True)
        #
        #     # calculate 2-dimensional euclidean distance
        #     # TSNE x,y (z) coordinates
        #     tsne_dist_df = pd.DataFrame()
        #     dist_idx = 0
        #     print(f'\nStarted computing t-SNE 2-dimensional Euclidean distance between top {top_words_var} words at {time.asctime( time.localtime(time.time()))}')
        #     for i, row in tmp_tsne_df.iterrows():
        #         j = len(tmp_tsne_df)-1
        #         while i < j:
        #             tsne_dist_df.at[dist_idx, 'Word_1'] = row['Word']
        #             tsne_dist_df.at[dist_idx, 'Word_2'] = tmp_tsne_df.at[j, 'Word']
        #             if 'z' not in tmp_tsne_df.columns:
        #                 tsne_dist_df.at[dist_idx, '2-dimensional Euclidean distance'] = word2vec_util.euclidean_dist( [row['x'],row['y']], [tmp_tsne_df.at[j, 'x'],tmp_tsne_df.at[j, 'y']] )
        #             else:
        #                 tsne_dist_df.at[dist_idx, '2-dimensional Euclidean distance'] = word2vec_util.euclidean_dist( [row['x'],row['y'],row['z']], [tmp_tsne_df.at[j, 'x'],tmp_tsne_df.at[j, 'y'],tmp_tsne_df.at[j, 'z']] )
        #             dist_idx+=1
        #             j-=1
        #     tsne_dist_outputFilename = IO_files_util.generate_output_file_name(inputFilename, inputDir, outputDir, '.csv', 'Word2Vec_top_' + str(top_words_var)+'_TSNE_dist')
        #     tsne_dist_df.to_csv(tsne_dist_outputFilename, encoding='utf-8', index=False)
        #     tsne_dist_df.to_csv(tsne_dist_outputFilename, encoding='utf-8', index=False)
        #     filesToOpen.append(tsne_dist_outputFilename)
        #
        # # calculate cos similarity
        # cos_sim_df = pd.DataFrame()
        # cos_idx = 0
        # print(
        #     f'\nStarted computing cosine similarity between top {top_words_var} words at {time.asctime(time.localtime(time.time()))}')
        # for i, row in tmp_result_df.iterrows():
        #     j = len(tmp_result_df) - 1
        #     while i < j:
        #         try:
        #             tfidf_vectorizer = TfidfVectorizer(analyzer="char")
        #             sparse_matrix = tfidf_vectorizer.fit_transform(
        #                 [str(row['Word'])] + [str(tmp_result_df.at[j, 'Word'])])
        #             sim_score = cosine_similarity(sparse_matrix[0], sparse_matrix[1])
        #             cos_sim_df.at[cos_idx, 'Word_1'] = row['Word']
        #             cos_sim_df.at[cos_idx, 'Word_2'] = tmp_result_df.at[j, 'Word']
        #             cos_sim_df.at[cos_idx, 'Cosine similarity'] = sim_score
        #         except KeyError:
        #             cos_idx += 1
        #             j -= 1
        #             continue
        #         cos_idx += 1
        #         j -= 1
        #
        # # vectors of top 10 freq words n-dimensional distance
        # dist_df = pd.DataFrame()
        # dist_idx = 0
        # print(f'\nStarted computing n-dimensional Euclidean distance between top {top_words_var} words at {time.asctime( time.localtime(time.time()))}')
        # for i, row in tmp_result_df.iterrows():
        #     j = len(tmp_result_df)-1
        #     while i < j:
        #         dist_df.at[dist_idx, 'Word_1'] = row['Word']
        #         dist_df.at[dist_idx, 'Word_2'] = tmp_result_df.at[j, 'Word']
        #         dist_df.at[dist_idx, 'n-dimensional Euclidean distance'] = word2vec_util.euclidean_dist(row['Embeddings'], tmp_result_df.at[j, 'Embeddings'])
        #         dist_idx+=1
        #         j-=1
        #
        # # create outputFilenames and save them
        # cos_sim_outputFilename = IO_files_util.generate_output_file_name(inputFilename, inputDir, outputDir, '.csv', 'Word2Vec_top_' + str(top_words_var)+'_Cos_Similarity')
        # dist_outputFilename = IO_files_util.generate_output_file_name(inputFilename, inputDir, outputDir, '.csv', 'Word2Vec_top_' + str(top_words_var)+'_Euclidean_dist')
        #
        # dist_df.to_csv(dist_outputFilename, encoding='utf-8', index=False)
        # cos_sim_df.to_csv(cos_sim_outputFilename, encoding='utf-8', index=False)
        #
        # dist_df.to_csv(dist_outputFilename, encoding='utf-8', index=False)
        # cos_sim_df.to_csv(cos_sim_outputFilename, encoding='utf-8', index=False)
        #
        # filesToOpen.append(dist_outputFilename)
        # filesToOpen.append(cos_sim_outputFilename)
        #
        # outputFiles = charts_util.visualize_chart(chartPackage, dataTransformation, dist_outputFilename,
        #                                                    outputDir,
        #                                                    columns_to_be_plotted_xAxis=[], columns_to_be_plotted_yAxis=['n-dimensional Euclidean distance'],
        #                                                    chart_title='Frequency Distribution of n-dimensional Euclidean distances',
        #                                                    # count_var = 1 for columns of alphabetic values
        #                                                    count_var=0, hover_label=[],
        #                                                    outputFileNameType='nDim_dist', #'POS_bar',
        #                                                    column_xAxis_label='Euclidean distance',
        #                                                    groupByList=[],
        #                                                    plotList=[],
        #                                                    chart_title_label='')
        #
        # if outputFiles!=None:
        #     if len(chart_outputFilename) > 0:
        #         filesToOpen.extend(chart_outputFilename)
        #
        # outputFiles = charts_util.visualize_chart(chartPackage, dataTransformation, cos_sim_outputFilename,
        #                                                    outputDir,
        #                                                    columns_to_be_plotted_xAxis=[], columns_to_be_plotted_yAxis=['Cosine similarity'],
        #                                                    chart_title='Frequency Distribution of cosine similarities',
        #                                                    # count_var = 1 for columns of alphabetic values
        #                                                    count_var=0, hover_label=[],
        #                                                    outputFileNameType='coos_simil', #'POS_bar',
        #                                                    column_xAxis_label='Cosine similarity',
        #                                                    groupByList=[],
        #                                                    plotList=[],
        #                                                    chart_title_label='')
        #
        # if outputFiles!=None:
        #     if len(chart_outputFilename) > 0:
        #         filesToOpen.extend(chart_outputFilename)

        # keyword_sim_outputFilename = IO_files_util.generate_output_file_name(inputFilename, inputDir, outputDir, '.csv', 'Word2Vec_' + str(
        # len(keywords_list)) + '_Keywords_Cos_Similarity')
        # keyword_df.to_csv(keyword_sim_outputFilename, encoding='utf-8', index=False)
    # filesToOpen.append(keyword_sim_outputFilename)

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running BERT word embeddings at", True, "", True, startTime
    )

    return filesToOpen


# The cardiffnlp roBERTa tokenizers set no length limit of their own, so truncation=True alone let a sentence
# over 512 tokens reach the model whole: "The expanded size of the tensor (586) must match the existing size
# (514)" (#1722). Shape of Stories' default method and the sentiment GUI's BERT option both stopped there.
SENTIMENT_PIPELINE_KWARGS = {"truncation": True, "max_length": 512}


# Performs sentiment analysis using roBERTa model
def sentiment_analysis_BERT(inputFilename, outputDir, outputFilename, mode, Document_ID, Document, model_path):
    # model_path = "cardiffnlp/twitter-xlm-roberta-base-sentiment" # multilingual model
    # model_path = "cardiffnlp/twitter-roberta-base-sentiment-latest" # English language model
    # sentiment_task = pipeline("sentiment-analysis",
    #  model=model_path, tokenizer=model_path, max_length=512, truncation=True)

    sentiment_task = pipeline("sentiment-analysis", model=model_path, tokenizer=model_path, **SENTIMENT_PIPELINE_KWARGS)

    with open(inputFilename, encoding="utf-8", errors="ignore") as myfile:
        fulltext = myfile.read()
    # end method if file is empty
    if len(fulltext) < 1:
        mb.showerror(
            title="File empty",
            message="The file " + inputFilename + " is empty.\n\nPlease, use another file and try again.",
        )
        print("Empty file ", inputFilename)
        return

    from Stanza_functions_util import (
        sentence_split_stanza_text,
        stanzaPipeLine,
    )

    sentences = sentence_split_stanza_text(stanzaPipeLine(fulltext))

    i = 1

    for s in sentences:
        sentiment = sentiment_task(s)

        writer.writerow(
            {
                Sentiment_measure: sentiment[0].get("score"),
                Sentiment_label: sentiment[0].get("label"),
                "Sentence ID": i,
                "Sentence": s,
                "Document ID": Document_ID,
                "Document": IO_csv_util.dressFilenameForCSVHyperlink(Document),
            }
        )

        i += 1

    return outputFilename


# helper main method for sentiment analysis
def sentiment_main(
    inputFilename,
    inputDir,
    outputDir,
    configFileName,
    mode,
    chartPackage="Excel",
    dataTransformation="No Transformation",
    model_path="cardiffnlp/twitter-xlm-roberta-base-sentiment",
):
    # model_path = "cardiffnlp/twitter-xlm-roberta-base-sentiment" # multilingual model
    # model_path = "cardiffnlp/twitter-roberta-base-sentiment-latest" # English language model

    """
    Runs analyzefile on the appropriate files, provided that the input paths are valid.
    :param inputFilename:
    :param inputDir:
    :param outputDir:
    :return:

    """

    if not IO_internet_util.check_internet_availability_warning("BERT_util.py (Function sentiment_analysis_BERT)"):
        return

    filesToOpen = []

    if len(outputDir) < 0 or not os.path.exists(outputDir):
        print("No output directory specified, or path does not exist.")
        sys.exit(1)
    elif len(inputFilename) == 0 and len(inputDir) == 0:
        print(
            "No input specified. Please, provide either a single file -- file or a directory of files to be analyzed --dir."
        )
        sys.exit(1)

    # create a subdirectory of the output directory
    outputDir = IO_files_util.make_output_subdirectory(
        inputFilename, inputDir, outputDir, label="sentiment_BERT", silent=True
    )
    if outputDir == "":
        return

    outputFilename = IO_files_util.generate_output_file_name(
        inputFilename, inputDir, outputDir, ".csv", "roBERTa", "", "", "", "", False, True
    )

    # check each word in sentence for sentiment and write to output_file
    with open(outputFilename, "w", encoding="utf-8", errors="ignore", newline="") as csvfile:
        global Sentiment_measure, Sentiment_label
        Sentiment_measure = "Sentiment score"
        Sentiment_label = "Sentiment label"
        fieldnames = [Sentiment_measure, Sentiment_label, "Sentence ID", "Sentence", "Document ID", "Document"]
        global writer
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        if len(inputFilename) > 0:  # handle single file
            if os.path.exists(inputFilename):
                filesToOpen.append(
                    sentiment_analysis_BERT(
                        inputFilename, outputDir, outputFilename, mode, 1, inputFilename, model_path
                    )
                )
                output_file = sentiment_analysis_BERT(
                    inputFilename, outputDir, outputFilename, mode, 1, inputFilename, model_path
                )
            else:
                print('Input file "' + inputFilename + '" is invalid.')
                sys.exit(1)
        elif len(inputDir) > 0:  # handle directory
            documentID = 0
            if os.path.isdir(inputDir):
                directory = os.fsencode(inputDir)
                inputDocs = IO_files_util.getFileList(
                    inputFilename, inputDir, fileType=".txt", silent=False, configFileName=configFileName
                )
                nDocs = len(inputDocs)
                for file in inputDocs:
                    head, tail = os.path.split(file)
                    # sentiment analysis
                    documentID = documentID + 1
                    print("Processing file " + str(documentID) + "/" + str(nDocs) + " " + tail)
                    filename = os.path.join(inputDir, os.fsdecode(file))
                    if filename.endswith(".txt"):
                        # start_time = time.asctime( time.localtime(time.time()))()
                        start_time = time.time()
                        filesToOpen.append(
                            sentiment_analysis_BERT(
                                filename, outputDir, outputFilename, mode, documentID, filename, model_path
                            )
                        )
                        # print("Finished SentiWordNet sentiment analysis of " + filename + " in " + str((time.asctime( time.localtime(time.time()))() - start_time)) + " seconds")
                        # print("Finished SentiWordNet sentiment analysis of " + filename + " in " + str((time.asctime( time.localtime(time.time()))() - start_time)) + " seconds")
            else:
                print('Input directory "' + inputDir + '" is invalid.')
                # sys.exit(1)
    csvfile.close()

    if chartPackage != "No charts":
        outputFiles = charts_util.plot(
            outputFilename,
            outputDir,
            columns=["Sentiment score"],
            title="Frequency of roBERTa Sentiment Scores",
            x_label="Sentiment score",
            count=0,
            file_label="roBERTa_scores",
            plot_list=["Sentiment Score"],
            title_label="roBERTa Sentiment Scores",
            y_label="Scores",
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        outputFiles = charts_util.plot(
            outputFilename,
            outputDir,
            columns=["Sentiment label"],
            title="Frequency of roBERTa Sentiment Labels",
            x_label="Sentiment label",
            file_label="roBERTa_labels",
            plot_list=["Sentiment label"],
            title_label="roBERTa Sentiment Labels",
            y_label="Frequency",
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    return filesToOpen


# very fast method to split a text file into a list whose elements are each sentence in that file. Found on: https://stackoverflow.com/a/31505798
# -*- coding: utf-8 -*-

alphabets = "([A-Za-z])"
prefixes = "(Mr|St|Mrs|Ms|Dr)[.]"
suffixes = "(Inc|Ltd|Jr|Sr|Co)"
starters = r"(Mr|Mrs|Ms|Dr|He\s|She\s|It\s|They\s|Their\s|Our\s|We\s|But\s|However\s|That\s|This\s|Wherever)"
acronyms = "([A-Z][.][A-Z][.](?:[A-Z][.])?)"
websites = "[.](com|net|org|io|gov)"
digits = "([0-9])"


def split_into_sentences(text):
    text = " " + text + "  "
    text = text.replace("\n", " ")
    text = re.sub(prefixes, "\\1<prd>", text)
    text = re.sub(websites, "<prd>\\1", text)
    text = re.sub(digits + "[.]" + digits, "\\1<prd>\\2", text)
    if "..." in text:
        text = text.replace("...", "<prd><prd><prd>")
    if "Ph.D" in text:
        text = text.replace("Ph.D.", "Ph<prd>D<prd>")
    text = re.sub(r"\s" + alphabets + "[.] ", " \\1<prd> ", text)
    text = re.sub(acronyms + " " + starters, "\\1<stop> \\2", text)
    text = re.sub(alphabets + "[.]" + alphabets + "[.]" + alphabets + "[.]", "\\1<prd>\\2<prd>\\3<prd>", text)
    text = re.sub(alphabets + "[.]" + alphabets + "[.]", "\\1<prd>\\2<prd>", text)
    text = re.sub(" " + suffixes + "[.] " + starters, " \\1<stop> \\2", text)
    text = re.sub(" " + suffixes + "[.]", " \\1<prd>", text)
    text = re.sub(" " + alphabets + "[.]", " \\1<prd>", text)
    if "”" in text:
        text = text.replace(".”", "”.")
    if '"' in text:
        text = text.replace('."', '".')
    if "!" in text:
        text = text.replace('!"', '"!')
    if "?" in text:
        text = text.replace('?"', '"?')
    text = text.replace(".", ".<stop>")
    text = text.replace("?", "?<stop>")
    text = text.replace("!", "!<stop>")
    text = text.replace("<prd>", ".")
    sentences = text.split("<stop>")
    sentences = sentences[:-1]
    sentences = [s.strip() for s in sentences]
    return sentences


# the loaded model is djagatiya/ner-roberta-base-ontonotesv5-englishv4, fine-tuned on OntoNotes 5;
# it emits the full OntoNotes 18-type scheme (via entity_group) - the same tags spaCy & Stanza use,
# grouped below by category the way the NER dropdown groups them
NER_dict = {
    "NERs": [
        # quantitative expressions
        "CARDINAL",
        "ORDINAL",
        "PERCENT",
        "MONEY",
        "QUANTITY",
        # social actors
        "PERSON",
        "NORP",
        "ORG",
        # spatial expressions
        "GPE",
        "LOC",
        "FAC",
        # temporal expressions
        "DATE",
        "TIME",
        # other expressions
        "PRODUCT",
        "EVENT",
        "WORK_OF_ART",
        "LAW",
        "LANGUAGE",
    ]
}
