import sys
from tkinter import messagebox as mb

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window,
        "BERT_util2",
        [
            "os",
            "re",
            "collections",
            "transformers",
            "argparse",
            "tkinter",
            "spacy",
            "numpy",
            "random",
            "pickle",
            "tqdm",
        ],
    )
    == False
):
    sys.exit(0)


# import statements
from collections import Counter
import csv
import os
import pickle
import random
import re
import shutil

import numpy as np
import spacy
from tqdm import tqdm
from transformers import BertModel, BertTokenizer

import IO_files_util
from WSI_classes import Clusterer, Matcher, TooFewOccurrences
import WSI_senses_util

SEED = 0
batch_size = 32
dropout_rate = 0.25
bert_dim = 768

alphabets = "([A-Za-z])"
prefixes = "(Mr|St|Mrs|Ms|Dr)[.]"
suffixes = "(Inc|Ltd|Jr|Sr|Co)"
starters = r"(Mr|Mrs|Ms|Dr|He\s|She\s|It\s|They\s|Their\s|Our\s|We\s|But\s|However\s|That\s|This\s|Wherever)"
acronyms = "([A-Z][.][A-Z][.](?:[A-Z][.])?)"
websites = "[.](com|net|org|io|gov)"
digits = "([0-9])"


def parse_keywords(u_vocab):
    """The WSI keywords, lowercased, from a comma-separated string or a csv dictionary file.

    The GUI's "Select dictionary file" button puts the csv PATH into the keywords widget, so a value
    that names an existing file is read (first column, one word per row) instead of being split on
    commas. Keywords are lowercased because get_sent lowercases the corpus: "Bank" would otherwise
    never match anything.
    """
    if os.path.isfile(u_vocab):
        with open(u_vocab, encoding="utf-8", errors="ignore", newline="") as f:
            words = [row[0] for row in csv.reader(f) if row]
    else:
        words = u_vocab.split(",")
    keywords = []
    for w in words:
        w = w.strip().lower()
        if w and w not in keywords:
            keywords.append(w)
    return keywords


def get_vocab(sentences, u_vocab="", top_n=0.01, min_count=50, add_stopwords=["said"]):

    if u_vocab == "":
        text = " ".join([tpl[1] for tpl in sentences]).split()
        en = spacy.load("en_core_web_sm")
        stopwords = list(en.Defaults.stop_words) + add_stopwords
        text = [w.strip() for w in text if w.strip() not in stopwords]
        u_vocab = Counter(text)
        u_vocab = [w for w, i in u_vocab.most_common(round(top_n * len(u_vocab))) if u_vocab[w] >= min_count]
    else:
        u_vocab = parse_keywords(u_vocab)

    return u_vocab


def split_into_sentences(text, docID):

    text = text.replace("--", "")
    text = " " + text + "  "
    text = text.replace("\n", " ")
    text = text.replace(",", "")
    text = text.replace(";", "")
    text = text.replace(":", "")
    text = text.replace('"', "")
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
    text = text.replace(".", "<stop>")
    text = text.replace("?", "<stop>")
    text = text.replace("!", "<stop>")
    text = text.replace("<prd>", " ")
    sentences = text.split("<stop>")
    sentences = sentences[:-1]
    sentences = [(i, re.sub("[^A-Za-z ]+", "", s.strip()), docID) for i, s in enumerate(sentences)]

    return sentences


def get_sent(doc, o_path):

    with open(doc, encoding="utf-8", errors="ignore") as f:
        fullText = f.read().lower()
    docID = os.path.basename(doc)
    sentences = split_into_sentences(fullText, docID)
    with open(f"{o_path}/sentences.pickle", "wb") as f_name:
        pickle.dump(sentences, f_name)

    return sentences, fullText


def get_data(inputFilename, inputDir, Word2Vec_Dir, u_vocab=[], fileType=".txt", configFileName=""):

    docs = {}
    vocabs = {}
    o_paths = {}
    inputDocs = IO_files_util.getFileList(
        inputFilename, inputDir, fileType=fileType, silent=False, configFileName=configFileName
    )
    all_sent = []
    all_vocab = []
    for doc in inputDocs:
        head, tail = os.path.split(doc)
        o_path = f"{Word2Vec_Dir}{os.sep}output{os.sep}{tail[:-4]}"
        if not os.path.exists(o_path):
            os.makedirs(o_path)
        sentences, fullText = get_sent(doc, o_path)
        vocab = get_vocab(sentences, u_vocab=u_vocab)
        all_sent += sentences
        all_vocab += vocab
        docs[doc] = sentences
        o_paths[doc] = o_path
    all_vocab = sorted(set(all_vocab))  # set order changes with each run's hash seed

    return all_sent, all_vocab, Word2Vec_Dir, docs, o_paths


def _bert_first_download_alert_wsi():
    cache_dir = os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub", "models--bert-base-uncased")
    if not os.path.isdir(cache_dir):
        import GUI_util
        import IO_user_interface_util

        IO_user_interface_util.timed_alert(
            GUI_util.window,
            6000,
            "BERT model download",
            'Downloading the BERT model "bert-base-uncased" for the first time (~440 MB).\n\nThis is a one-time download. Please be patient.',
            False,
        )


def split_found_missing(all_sent, vocab):
    """(keywords that occur in some sentence, keywords that occur in none), each in input order."""
    present = set()
    for tpl in all_sent:
        present.update(tpl[1].split())
    return [w for w in vocab if w in present], [w for w in vocab if w not in present]


def get_centroids(all_sent, all_vocab, Word2Vec_Dir, k_range, sample=None):

    # one missing keyword used to abort the whole run; skip it instead, and stop only if none is left (before the model download)
    found, missing = split_found_missing(all_sent, all_vocab)
    if missing:
        mb.showwarning(
            title="Keywords not found",
            message="There are no occurrences of "
            + ", ".join(f'"{w}"' for w in missing)
            + " in the dataset, so "
            + ("it is" if len(missing) == 1 else "they are")
            + " skipped. Check for misspellings and/or input other forms of the word, e.g. plural/singular forms, different tenses etc.",
        )
    if not found:
        return []
    all_vocab = found

    # load model
    print("\nStarted word sense induction...\n")
    _bert_first_download_alert_wsi()
    tokenizer = BertTokenizer.from_pretrained("bert-base-uncased", do_lower_case=True)
    model_name = BertModel.from_pretrained("bert-base-uncased", output_hidden_states=True)
    model = Clusterer(tokenizer, model_name)
    c_path = f"{Word2Vec_Dir}/output/centroids"
    if not os.path.exists(c_path):
        os.makedirs(c_path)
    # get centroids; a keyword too rare to cluster is skipped (it used to stop the whole run)
    too_few = []
    for w in tqdm(all_vocab, total=len(all_vocab), desc="Generating sense centroids..."):
        if sample is None:
            seq = [tpl for tpl in all_sent if w in tpl[1].split()]
        else:
            seq = random.Random(SEED).sample([tpl for tpl in all_sent if w in tpl[1].split()], sample)
        batched_data, batched_words, batched_masks, batched_users = model.get_batches(seq, batch_size)
        embeddings, do_wordpiece = model.get_embeddings(batched_data, batched_words, batched_masks, batched_users, w)
        data = model.group_wordpiece(embeddings, w, do_wordpiece)
        try:
            centroids = model.cluster_embeddings(data, k_range, w, lamb=10000)
        except TooFewOccurrences as e:
            too_few.append(e)
            continue
        np.save(f"{c_path}/{w}.npy", centroids)
    if too_few:
        mb.showwarning(
            title="Keywords too rare",
            message="Word sense induction needs a keyword to occur at least as often as the smallest number of "
            "sense clusters, so these keywords are skipped:\n\n"
            + "\n".join(f'"{e.word}": {e.occurrences} occurrence(s), {e.needed} needed' for e in too_few)
            + "\n\nLower the range of sense clusters, choose more frequent words, or use a larger corpus.",
        )
    skipped = {e.word for e in too_few}
    return [w for w in all_vocab if w not in skipped]


def match_embeddings(all_sent, all_vocab, Word2Vec_Dir):

    # load model
    _bert_first_download_alert_wsi()
    tokenizer = BertTokenizer.from_pretrained("bert-base-uncased", do_lower_case=True)
    model_name = BertModel.from_pretrained("bert-base-uncased", output_hidden_states=True)
    model = Matcher(tokenizer, model_name)
    c_path = f"{Word2Vec_Dir}/output/centroids"
    # load centroids
    centroids_d = model.load_centroids(all_vocab, f"{Word2Vec_Dir}/output")
    seq = [tpl for tpl in all_sent if any(w in tpl[1].split() for w in all_vocab)]
    o_path = f"{Word2Vec_Dir}/output"
    if not os.path.exists(o_path):
        os.makedirs(o_path)
    batched_data, batched_words, batched_masks, batched_users = model.get_batches(seq, batch_size)
    model.get_embeddings_and_match(batched_data, batched_words, batched_masks, batched_users, centroids_d, o_path)
    print("\nWord sense induction finished. Producing output files...\n")


def get_cluster_sentences(Word2Vec_Dir, doc_paths=()):
    """The per-keyword cluster text files and NLP_WSI_senses.csv (WSI_senses_util, #1575): every occurrence with
    its sense, sentence and document (a hyperlink). doc_paths: the input documents in reading order."""
    s_paths = []
    with open(f"{Word2Vec_Dir}/output/senses", encoding="utf-8") as f:
        sense_lines = f.read().split("\n")[:-1]
    tokens = sense_lines
    vocab = sorted(set([tok.split("\t")[1] for tok in tokens]))
    tokens = [tok.split("\t") for tok in tokens]
    d = {}
    for w in vocab:
        w_path = f"{Word2Vec_Dir}/results/{w}"
        if not os.path.exists(w_path):
            os.makedirs(w_path)
        occs = [tok for tok in tokens if tok[1] == w]
        senses = sorted(list(set([occ[-1] for occ in occs])))
        results = open(f"{w_path}/{w}_clusters.txt", "w")
        s_paths.append(f"{w_path}/{w}_clusters.txt")
        d[w] = {s: [] for s in senses}
        for s in senses:
            results.write(f"\n\nSENSE {s}:\n")
            s_occs = [tok for tok in occs if tok[-1] == s]
            sents = []
            for i, tok in enumerate(s_occs):
                idx = int(tok[0].split("<sep>")[0])
                f_name = tok[0].split("<sep>")[1]
                head, tail = os.path.split(f_name)
                tail = tail.replace(".txt", "")
                fileN = f"{Word2Vec_Dir}/output/{tail}/sentences.pickle"
                # with open(f'{Word2Vec_Dir}/output/{f_name.split(".txt")[0]}/sentences.pickle', 'rb') as f:
                # should use the dressFilenameForCSVHyperlink in the filename IO_csv_util.dressFilenameForCSVHyperlink(tail)
                # fileN = f'{Word2Vec_Dir}/output/{tail.split(".txt")[0]}/sentences.pickle'
                if not os.path.isfile(fileN):
                    print("   Skipping input txt file which seems to have filename problems:", f_name)
                    continue  # to avoid that the code will break with the open statement in the next line
                # with open(f'{Word2Vec_Dir}/output/{tail.split(".txt")[0]}/sentences.pickle', 'rb') as f:
                with open(fileN, "rb") as f:
                    sentences = pickle.load(f)
                sents.append(sentences[idx])
            d[w][s] = [sent[1] for sent in sents]
            for sent in sents:
                results.write("\n")
                results.write(f"FILE: {sent[-1]} SEQUENCE: {sent[1]}")
    with open(f"{Word2Vec_Dir}/output/d.pickle", "wb") as f:
        pickle.dump(d, f)

    sentences_by_document = {}
    for path in doc_paths:
        name = os.path.basename(path)
        pickled = os.path.join(Word2Vec_Dir, "output", os.path.splitext(name)[0], "sentences.pickle")
        if os.path.isfile(pickled):
            with open(pickled, "rb") as f:
                sentences_by_document[name] = pickle.load(f)
    rows = WSI_senses_util.sense_rows(sense_lines, sentences_by_document, list(doc_paths))
    s_paths.insert(0, WSI_senses_util.write(os.path.join(Word2Vec_Dir, WSI_senses_util.FILE_NAME), rows))

    return s_paths


def remove_working_files(Word2Vec_Dir):
    """Delete WSI's working folder (output/: sentence pickles, NumPy centroids, the raw senses file) once every
    result is written; the results are in NLP_WSI_senses.csv and results/ (#1575)."""
    working = os.path.join(Word2Vec_Dir, "output")
    if os.path.isdir(working):
        shutil.rmtree(working)


def main():

    with open("/home/gog/work/NLP-Suite/lib/sampleData/Bunin - Gentle breath.txt") as f:
        text = f.read().lower()
    vocab = get_vocab(text, vocab=["olia"])
    print(vocab)


if __name__ == "__main__":
    main()
