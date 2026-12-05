"""
Written by Mino Cha February 2022

Examples of Usage:

1. Instantiation
    from Stanza_functions_util import stanzaPipeLine, tokenize_stanza_text, tokenize_stanza_text, lemmatize_stanza_word

2. tokenize_stanza_text
    sentences = tokenize_stanza_text(stanzaPipeLine(text))

3. tokenize_stanza_text
    words = tokenize_stanza_text(stanzaPipeLine(text))

4. lemmatize_stanza_word
    lemma = lemmatize_stanza_word(stanzaPipeLine(word))
"""

import collections
import functools
import sys

import GUI_util
import IO_libraries_util

if not IO_libraries_util.install_all_Python_packages(GUI_util.window, "Stanza_functions_util", ["tkinter", "stanza"]):
    sys.exit(0)


import IO_internet_util


# should make the Stanza pipeline parametrized by lang selected by user
# @@@
# The model is downloaded (only if it is not on disk yet) and the pipeline built the FIRST TIME
# stanzaPipeLine is used, not when this module is imported. Doing both at import made every GUI that
# imports this module wait about 18 seconds (9-11 s for stanza.download to re-check a model that was
# already there, 8.7 s to build the pipeline) before its window appeared, whatever the user then ran.
# A failure of either step is shown in a dialog and raised (see IO_internet_util.LazyModel).
def _build_stanza_pipeline():
    if not IO_internet_util.ensure_stanza_model("Stanza_functions_util.py", lang="en", window=GUI_util.window):
        return None  # the download failure has been shown; LazyModel raises
    return IO_internet_util.stanza_pipeline(lang="en", processors="tokenize, lemma")


class CachedPipeline:
    """A pipeline that keeps the documents it annotated, up to max_words words, and returns the kept document when
    the same text comes again. The corpus profiler ran each document's text through this pipeline 5 times, once per
    section. A kept document costs about 740 bytes a word (measured), so the default budget of 300,000 words is
    about 220 MB; past it the oldest documents are dropped. Single words are not kept: they have their own lemma
    cache. Callers read the documents and do not change them."""

    def __init__(self, build, max_words=300_000):
        self._build = build
        self._pipeline = None
        self._max_words = max_words
        self._docs = collections.OrderedDict()
        self._words = 0

    def _get(self):
        if self._pipeline is None:
            self._pipeline = self._build()
        return self._pipeline

    def __call__(self, text, *args, **kwargs):
        if args or kwargs or not isinstance(text, str) or len(text.split(None, 1)) < 2:
            return self._get()(text, *args, **kwargs)
        doc = self._docs.get(text)
        if doc is not None:
            self._docs.move_to_end(text)
            return doc
        doc = self._get()(text)
        words = getattr(doc, "num_words", 0) or len(text.split())
        if words <= self._max_words:
            self._docs[text] = doc
            self._words += words
            while self._words > self._max_words:
                _, old = self._docs.popitem(last=False)
                self._words -= getattr(old, "num_words", 0) or len(old.text.split())
        return doc

    def __getattr__(self, name):
        # bulk_process and the rest of the real pipeline
        if name.startswith("_"):
            raise AttributeError(name)
        return getattr(self._get(), name)


_stanza_model = IO_internet_util.LazyModel(
    _build_stanza_pipeline, "Stanza_functions_util.py", "the Stanza English language model"
)
stanzaPipeLine = CachedPipeline(lambda: _stanza_model)

# in INPUT the function takes a document or sentence or even word as string
#   e.g., "Robert went to Italy on vacation"
# in OUTPUT the function returns a list [] of word tokens
#   e.g., ['Robert', 'went', 'to', 'Italy', 'on', 'vacation']


# similar to lemmatized_stanza_doc except that in this one the list items are lemmatized words
# same as nltk.tokenize.sent_tokenize()
def tokenize_stanza_text(text_to_process):
    """The words of every sentence of a Stanza document, in order (the list was replaced at each sentence, so a
    paragraph or document came back as its last sentence's words)."""
    return [word.text for sentence in text_to_process.sentences for word in sentence.words]


def tokenize_stanza_sentences(texts):
    """The words of each text, one list per text, from one bulk_process call: the sentiment dictionaries ran the
    whole pipeline once per sentence to tokenize it. bulk_process makes each text its own Document, so the
    tokens are the same as calling the pipeline on each text."""
    texts = list(texts)
    if not texts:
        return []
    return [tokenize_stanza_text(doc) for doc in stanzaPipeLine.bulk_process(texts)]


def sentence_split_stanza_text(text_to_process, return_text=True):
    if return_text is False:
        return [sentence for sentence in text_to_process.sentences]
    else:
        return [sentence.text for sentence in text_to_process.sentences]


# returns a single lemmatized word. input should be a single word.
# https://stanfordnlp.github.io/stanza/lemma.html
# https://github.com/stanfordnlp/stanza/blob/main/stanza/models/lemmatizer.py

# in INPUT text_to_process can be anything, an entire document, a sentence, or a word
#   typically it is a single word
#   e.g., 'Robert went to Italy for vacation'
# in OUTPUT, whatever the input, the function returns a STRING of a lemmatized single word
#   (regardless of input, always the first word of the first sentence of a document)
#   e.g., ['Robert']


# lemmatize_stanza_word(stanzaPipeLine(word)) runs the whole pipeline on one word; the sentiment dictionaries call it on
# every word of every document. The lemma of a word is the same each time, so compute it once per distinct word.
@functools.lru_cache(maxsize=200_000)
def lemmatize_stanza_word_cached(word, return_empty_string=True):
    return lemmatize_stanza_word(stanzaPipeLine(word), return_empty_string)


# must be called as lemmatize_stanza_word(stanzaPipeLine(token))
# https://stanfordnlp.github.io/stanza/lemma.html
def lemmatize_stanza_word(text_to_process, return_empty_string=True):
    try:
        return text_to_process.sentences[0].words[0].lemma
    except Exception:
        if return_empty_string:
            return ""
        else:
            return text_to_process.sentences[0].words[0].text


# in INPUT the function takes a document text or sentence or even word as strings
#   e.g., 'Robert went to Italy for vacation'
#   BUT MANIPULATED BY THE stanzaPipeLine function
# in OUTPUT the function returns a list [] of the lemmatized document, sentence or word
#   e.g., ['Robert', 'go', 'to', 'Italy', 'on', 'vacation']
# similar to tokenized_stanza_doc except that in this one the list items are tokenized (NOT lemmatized) words
# for text_to_process.sentences to work, the calling function must first have
#   from Stanza_functions_util import stanzaPipeLine, lemmatize_stanza_doc
# must be called as lemmatize_stanza_doc(stanzaPipeLine(text))
def lemmatize_stanza_doc(text_to_process, return_string=False, exact_word_match=True):
    if return_string:
        lemmatized_text_to_process = ""
    else:
        lemmatized_text_to_process = []
    punctuation_set = ",;.?!"
    # for text_to_process.sentences to work, the calling function must first have
    #   from Stanza_functions_util import stanzaPipeLine, lemmatize_stanza_doc
    # must be called as lemmatize_stanza_doc(stanzaPipeLine(text))

    for sentence in text_to_process.sentences:
        for word in sentence.words:
            if return_string:
                if word.lemma in punctuation_set:
                    lemmatized_text_to_process = lemmatized_text_to_process.rstrip()
                    lemmatized_text_to_process = lemmatized_text_to_process + word.lemma
                else:
                    lemmatized_text_to_process = lemmatized_text_to_process + " " + word.lemma
            else:
                lemmatized_text_to_process.append(word.lemma)
                # if not exact_word_match:
                #     lemmatized_text_to_process.append(word.lemma)
                # else:
                #     # remove all punctuation and returns a list for exact_word_match
                #     if word.lemma in punctuation_set:
                #         continue
    return lemmatized_text_to_process
    # the function above in a text_to_process such as "Mao Zedong went to Taiwan for vacation." return Mao Zedong as lower case mao zedong
    # in theis other way of lemmatizing
    # en_nlp = stanza.Pipeline('en')
    # end_doc = en_nlp(text_to_process)
    # for i, sent in enumerate(end_doc.sentences):
    #     for word in sent.words:
    #         print(word.lemma)
