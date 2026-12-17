# import IO_libraries_util

# if IO_libraries_util.install_all_Python_packages(GUI_util.window, "IO_internet_util",
# 								['os', 'tkinter','urllib']) == False:
# 	sys.exit(0)

import contextlib
import os
from tkinter import *
import tkinter.messagebox as mb
from urllib.request import urlopen  # to check internet connection

import progress_window_util

# check internet connection
# if internet connection is available, return True #otherwise, return False
# If you ARE connected to the internet, and the check ALWAYS returns false, from cmmand line you will need
#   /Applications/Python 3.7/Install Certificates.command then import from urllib.request import urlopen
#   on some machines the SSL certificate is required
#   https://docs.python.org/3/library/urllib.request.html


def internet_on():
    # A raw TCP connection to a public DNS server is the most reliable "is the internet up" check --
    # it doesn't depend on HTTP/HTTPS, SSL certificates, or any single web host being reachable. The old
    # check hit only http://www.google.com with a 10s timeout, so a single flaky request (SSL error,
    # momentary timeout, that host blocked) produced a FALSE "no internet" even when the user was online.
    import socket

    for host in ("1.1.1.1", "8.8.8.8"):  # Cloudflare and Google public DNS
        try:
            with socket.create_connection((host, 53), timeout=3):
                return True
        except Exception:
            continue
    # fallback: an HTTPS fetch, in case port 53 is firewalled but the web works
    for url in ("https://www.google.com", "https://www.github.com"):
        try:
            urlopen(url, timeout=5)
            return True
        except Exception:
            continue
    return False


GITHUB_RELEASE_ENV = "NLP_SUITE_GITHUB_RELEASE"
_RELEASE_URL = "https://raw.githubusercontent.com/NLP-Suite/NLP-Suite/current-stable/lib/release_version.txt"


def fetch_GitHub_release_version():
    """The newest release on GitHub ('1.6.50'), or '0.0.0' when it cannot be checked. No Tk: safe on a thread.

    Asked once per session: every window used to ask GitHub before it could be used, up to about 30 s on a
    blocked network. The answer is kept in the environment, which the windows the
    menu starts inherit. A failure is not kept, so the next window tries again.
    """
    cached = os.environ.get(GITHUB_RELEASE_ENV, "").strip()
    if cached:
        return cached
    # A non-essential check: offline it must stay quiet; the 0.0.0 shown top-left already says "couldn't check".
    if not internet_on():
        print("NLP Suite version check: no internet connection; the latest release on GitHub was not checked.")  # noqa: T201 (quiet by design)
        return "0.0.0"
    # requests is imported here, not at the top: importing it costs about 1.3 s
    import requests

    # a single transient blip (DNS hiccup, momentary SSL, slow IPv6->IPv4 fallback) must not nag the user:
    # retry a few times with a short timeout, then fail quietly to the console
    last_err = None
    for _attempt in range(3):
        try:
            resp = requests.get(_RELEASE_URL, timeout=6)
            if resp.status_code == 200 and resp.text.strip():
                version = resp.text.strip()
                os.environ[GITHUB_RELEASE_ENV] = version
                return version
            last_err = "HTTP " + str(resp.status_code)
        except Exception as e:
            last_err = type(e).__name__ + ": " + str(e)
    print(  # noqa: T201 (quiet by design: no popup for a non-essential check)
        "NLP Suite version check: could not reach GitHub to check the latest release after 3 tries "
        "(continuing with the current release). Detail: " + str(last_err)
    )
    return "0.0.0"


def wait_for_server(port, process=None, timeout=60):
    """Wait until a local server (the CoreNLP server: port 9000) accepts connections. True if it does.

    Replaces a fixed time.sleep(5): the server is often ready sooner, and on a
    slow machine sometimes not after 5 s. Stops early, returning False, when process (the server's Popen)
    has exited, and after timeout seconds.
    """
    import socket
    import time

    end = time.monotonic() + timeout
    while True:
        try:
            with socket.create_connection(("localhost", port), timeout=0.5):
                return True
        except OSError:
            pass
        if process is not None and process.poll() is not None:
            return False
        if time.monotonic() >= end:
            return False
        time.sleep(0.2)


# if internet connection is available, return True #otherwise, pop up warning
# script can be Gensim, Stanford CoreNLP or any script that requires internet cnnection to run
def check_internet_availability_warning(script):
    if not internet_on():
        print(
            "Internet is not available... The script '"
            + script
            + "' requires internet connection to run. Please, check internet connection and try again."
        )
        # mb.showwarning(title='Internet Connection', message='Internet is not available... The script "' + script + '" requires internet connection to run.\n\nPlease, check internet connection and try again.')
        answer = mb.askyesno(
            "Warning",
            "Internet is not available... The script '"
            + script
            + "' requires internet connection to run.\n\nPlease, check internet connection and try again.\n\n\nIf you are running '"
            + script
            + "' from a country (e.g., China) with internet access barriers but you are connected to internet by other means (e.g., VPN) you can bypass the NLP Suite internet check.\n\nWould you like to bypass the check and run '"
            + script
            + "' anyway?",
        )
        if answer == True:
            return True
        else:
            return False
    else:
        return True


def internet_needed(script, missing):
    """Ask about the internet only when something has to be downloaded (1.6.60). True: go on.

    missing: whether anything the run needs is not on disk yet. The tools that run a model asked before every run,
    whether or not the model was there, and answering No ended the run, so they could not run offline. What really
    uses the network (geocoding, DBpedia, YAGO, websites) asks with check_internet_availability_warning itself."""
    if not missing:
        return True
    return check_internet_availability_warning(script)


def parser_model_missing(package, language):
    """Whether the model of a parser (spaCy or Stanza) for a language ('English' or 'en') still has to be
    downloaded. CoreNLP's models are in its own folder: nothing to download."""
    import basic_NLP_util

    lang = basic_NLP_util._lang_code(language[0] if isinstance(language, list) and language else language)
    package = str(package or "").lower()
    if "spacy" in package:
        import spacy_model_util

        return not spacy_model_util.installed(
            spacy_model_util.model_name(lang, spacy_model_util.is_transformer(package))
        )
    if "stanza" in package:
        return not stanza_model_present(lang)
    return False


# What a first download of each Hugging Face model weighs: the files its load fetches (the weights, once), in MB.
# Shown in the download window; a model not listed is shown without a size.
MODEL_SIZES_MB = {
    "urchade/gliner_medium-v2.1": 750,
    "djagatiya/ner-roberta-base-ontonotesv5-englishv4": 500,
    "cardiffnlp/twitter-roberta-base-sentiment-latest": 500,
    "cardiffnlp/twitter-xlm-roberta-base-sentiment": 1100,
    "BAAI/bge-small-en-v1.5": 130,
    "BAAI/bge-base-en-v1.5": 440,
    "sentence-transformers/all-MiniLM-L6-v2": 90,
    "sentence-transformers/all-mpnet-base-v2": 420,
    "sentence-transformers/all-distilroberta-v1": 330,
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2": 470,
    "sentence-transformers/paraphrase-multilingual-mpnet-base-v2": 1100,
    "bert-base-uncased": 440,
    "biu-nlp/f-coref": 360,
    "sapienzanlp/maverick-mes-litbank": 2000,
}


def huggingface_cache_dir(repo_id):
    """The Hugging Face cache folder of a model (models--org--name), where its download is written."""
    try:
        import huggingface_hub.constants as hf_constants

        hub = hf_constants.HF_HUB_CACHE
    except ImportError:
        hub = os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub")
    return os.path.join(hub, "models--" + str(repo_id).replace("/", "--"))


def size_text(mb):
    """'about 750 MB', 'about 1.1 GB'; '' when not known."""
    if not mb:
        return ""
    return "about " + (str(round(mb / 1000, 1)) + " GB" if mb >= 1000 else str(int(mb)) + " MB")


def model_download_message(resource, size_mb=None):
    """What the user reads while a model downloads."""
    size = size_text(size_mb)
    return (
        "Downloading " + resource + (" (" + size + ")" if size else "") + ".\n\n"
        "This happens only the first time it is used. It may take several minutes, depending on your internet "
        "connection.\n\nThis window closes by itself when the download is done."
    )


class hub_offline:
    """Hugging Face in offline mode inside this `with` block: a load uses the files on disk and raises OSError
    (LocalEntryNotFoundError, OfflineModeIsEnabled...) when one is missing, without touching the network.
    huggingface_hub and transformers read this constant on every call (is_offline_mode()), so it works at run time,
    as xet_off does. The previous value is restored on the way out."""

    def __enter__(self):
        try:
            import huggingface_hub.constants as hf_constants
        except ImportError:
            self._constants = None
            return self
        self._constants = hf_constants
        self._previous = hf_constants.HF_HUB_OFFLINE
        hf_constants.HF_HUB_OFFLINE = True
        return self

    def __exit__(self, *exc):
        if self._constants is not None:
            self._constants.HF_HUB_OFFLINE = self._previous
        return False


def _default_window():
    """The GUI's Tk root when there is one (for modules that do not import GUI_util), else None."""
    import tkinter

    root = getattr(tkinter, "_default_root", None)
    try:
        return root if root is not None and root.winfo_exists() else None
    except Exception:  # a destroyed root
        return None


def load_model(script, load, resource, *, repo_ids=(), window=None, size_mb=None):
    """load() a Hugging Face model, downloading only what is not on disk, behind a window (1.6.60). Returns what
    load() returns, or None when it could not be loaded (the reason has been shown in a dialog).

    load() is first run with the Hub offline: when every file it needs is on disk it runs, with no question about
    the internet and no window, whether or not there is a network. A file that is missing (a first run, or a download
    stopped halfway: a cache folder that exists proves nothing) raises OSError; only then is the user asked about
    the internet (internet_needed), and load() runs again in the background behind run_with_progress's window, which
    names the model, gives its size (MODEL_SIZES_MB, the sum over repo_ids) and the MB written so far to the
    repo_ids' cache folders, and closes by itself. A failure is shown in a dialog (report_download_failure).
    Errors other than a missing file are raised as before."""
    try:
        with hub_offline():
            return load()
    except OSError as e:
        print("Not on disk yet, to download for '" + script + "': " + type(e).__name__)  # noqa: T201
    if not internet_needed(script, True):
        return None
    if size_mb is None:
        size_mb = sum(MODEL_SIZES_MB.get(r, 0) for r in repo_ids) or None
    loaded = {}

    def work():
        with xet_off():
            loaded["model"] = load()

    try:
        run_with_progress(
            work,
            window if window is not None else _default_window(),
            title="Model download",
            message=model_download_message(resource, size_mb),
            watch_dir=[huggingface_cache_dir(r) for r in repo_ids],
        )
    except Exception as e:  # a download or a load that failed: say why in a dialog
        report_download_failure(script, e, resource)
        return None
    return loaded.get("model")


def report_download_failure(script, err, resource="a language model"):
    """Show, in the GUI, WHY a model download failed.

    Without this the exception reaches the terminal only. A user who launched the Suite from the app --
    which is everyone outside development -- then sees the window close with no explanation at all,
    because the traceback goes to a console they never look at."""
    detail = type(err).__name__ + ": " + str(err)
    print("Download failed in '" + script + "': " + detail)
    mb.showerror(
        title="Language model could not be downloaded",
        message="The NLP Suite could not download " + resource + " needed by '" + script + "'.\n\n"
        "Technical detail\n" + detail + "\n\n"
        "The models are fetched from the internet the first time they are used, then cached, so "
        "this normally happens only once.\n\n"
        "What to do\n"
        "  1. Check that you are connected to the internet, and try again.\n"
        "  2. A VPN, a proxy or an institutional firewall may block the download even when other "
        "sites open normally: the models come from raw.githubusercontent.com and "
        "huggingface.co.\n"
        "  3. If you cannot reach those sites, you can select a different NLP package (Stanford "
        "CoreNLP or spaCy) in the NLP Suite setup, under 'Setup NLP package (parsers & annotators) and corpus language'.\n\n"
        "The analysis cannot run until the model is available.",
    )


def download_with_warning(script, download_function, resource="a language model"):
    """Download a model, surfacing any failure in the GUI instead of only on the terminal.

    On failure the user is offered the usual internet-check bypass (for VPN or proxy users whose
    connection the Suite's own check cannot see); if they accept, the download is RETRIED -- the previous
    code offered the bypass but never tried again, so answering Yes changed nothing and the script
    carried on to crash later with an unhandled ConnectionError.

    Returns True when the model is available, False when it is not, so callers can degrade instead of
    dying."""
    try:
        download_function()
        return True
    except Exception as first_err:
        failure = first_err
        if check_internet_availability_warning(script):
            try:
                download_function()
                return True
            except Exception as retry_err:
                failure = retry_err
        report_download_failure(script, failure, resource)
        return False


def stanza_resources_dir():
    """Where Stanza keeps its models, asked of Stanza itself.

    Since Stanza 1.10 this is a per-version cache folder (STANZA_RESOURCES_DIR if set), e.g.
    ~/Library/Caches/stanza/1.14.0/resources on Mac. The old ~/stanza_resources is no longer used; checking
    it made the model look missing on every machine, so it was re-downloaded at every import (issue #1703)."""
    fast = _stanza_resources_dir_without_stanza()
    if fast:
        return fast
    from stanza.resources.common import DEFAULT_MODEL_DIR

    return DEFAULT_MODEL_DIR


def _stanza_resources_dir_without_stanza():
    """Stanza's DEFAULT_MODEL_DIR, computed as Stanza computes it but without importing Stanza (3.4 s on a Mac,
    paid by the Parser & language setup window only to list the languages). None if it cannot be worked out."""
    import importlib.util
    import re

    if os.getenv("STANZA_RESOURCES_DIR"):
        return os.getenv("STANZA_RESOURCES_DIR")
    try:
        spec = importlib.util.find_spec("stanza")
        with open(os.path.join(os.path.dirname(spec.origin), "_version.py"), encoding="utf-8") as f:
            version = re.search(r"__resources_version__\s*=\s*['\"]([^'\"]+)['\"]", f.read()).group(1)
        from platformdirs import user_cache_dir

        return os.path.join(user_cache_dir("stanza", "StanfordNLP", version), "resources")
    except Exception:  # no stanza, or its layout changed: ask Stanza itself
        return None


def _fetch_stanza_resources_json(model_dir):
    from stanza.resources.common import download_resources_json

    download_resources_json(model_dir=model_dir)


def stanza_languages(model_dir=None, fetch=None):
    """({code: language name}, {language name: code}) from Stanza's resources.json.

    On a new install the file is not there yet (the model itself is downloaded only when a tool runs), so it
    is fetched first: about 0.5 MB, not a model. If it cannot be fetched or read, both are empty and the
    caller carries on: Stanza_util used to close every GUI that imported it instead (issue #1728)."""
    import json
    import os

    model_dir = model_dir or stanza_resources_dir()
    path = os.path.join(model_dir, "resources.json")
    try:
        if not os.path.isfile(path):
            (fetch or _fetch_stanza_resources_json)(model_dir)
        with open(path, encoding="utf-8") as f:
            resources = json.load(f)
    except Exception:  # no internet, a blocked site, a damaged file: the caller tells the user
        return {}, {}
    names = {k: v["lang_name"] for k, v in resources.items() if isinstance(v, dict) and "lang_name" in v}
    return names, {name: code for code, name in names.items()}


def stanza_model_present(lang="en", resources_dir=None):
    """True when the Stanza model for `lang` is already on disk, every part of it.

    Each processor resources.json lists as a default (tokenize, pos, lemma, depparse, ner...) must have its file,
    <resources>/<lang>/<processor>/<model>.pt: Stanza copies a file there only once it is complete, so a download
    stopped after the tokenizer (the app closed, the laptop asleep) is not taken for a model, and the next tool
    downloads the rest behind its progress window instead of RUN fetching it without one (1.6.58). Without a
    readable resources.json the unpacked tokenizer decides. The folder alone is never enough: a first download
    that was interrupted leaves <lang>/default.zip and nothing usable."""
    import json
    import os

    root = resources_dir or stanza_resources_dir()
    tokenize_dir = os.path.join(root, lang, "tokenize")
    try:
        if not any(name.endswith(".pt") for name in os.listdir(tokenize_dir)):
            return False
    except OSError:
        return False
    try:
        with open(os.path.join(root, "resources.json"), encoding="utf-8") as f:
            defaults = json.load(f)[lang]["default_processors"]
    except (OSError, ValueError, KeyError, TypeError):
        return True  # no list of the parts to check: the tokenizer is there
    return all(
        os.path.isfile(os.path.join(root, lang, processor, model + ".pt"))
        for processor, model in defaults.items()
        if isinstance(model, str)  # "optional" (coref) is a dict of models not downloaded by default
    )


def folder_size_mb(path):
    """Size of everything under `path`, in whole MB (0 if it does not exist yet). Links are not followed."""
    import os

    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            file = os.path.join(root, name)
            if os.path.islink(file):  # Hugging Face's snapshots link to blobs/: count each file once
                continue
            try:
                total += os.path.getsize(file)
            except OSError:
                continue  # a file the download is renaming or unpacking right now; counted on the next pass
    return total // (1024 * 1024)


def downloaded_mb(dirs):
    """MB written so far to the first of `dirs` that exists (None entries are skipped).

    A download may land in more than one folder (a cache first, then a copy); counting only the first
    one that exists shows the bytes that came over the network, without counting the copy twice."""
    import os

    for path in dirs:
        if path and os.path.isdir(path):
            return folder_size_mb(path)
    return 0


def huggingface_stanza_cache_dir(lang):
    """The Hugging Face cache folder that a Stanza `lang` download writes to first, or None without
    huggingface_hub (older Stanza versions download straight into their own folder)."""
    import os

    try:
        import huggingface_hub.constants as hf_constants
    except ImportError:
        return None
    return os.path.join(hf_constants.HF_HUB_CACHE, "models--stanfordnlp--stanza-" + lang)


class xet_off:
    """Download from Hugging Face over plain HTTP, not Xet, while inside this `with` block.

    Xet downloads of the Stanza models stalled at 0 bytes on a Mac for minutes, while the same files over
    plain HTTP finished (issue #1703). huggingface_hub reads the HF_HUB_DISABLE_XET environment variable
    only at import, but it checks this constant on every download, so setting it here works at run time.
    The previous value is restored on the way out."""

    def __enter__(self):
        try:
            import huggingface_hub.constants as hf_constants
        except ImportError:
            self._constants = None  # older Stanza: no huggingface_hub, no Xet
            return self
        self._constants = hf_constants
        self._previous = hf_constants.HF_HUB_DISABLE_XET
        hf_constants.HF_HUB_DISABLE_XET = True
        return self

    def __exit__(self, *exc):
        if self._constants is not None:
            self._constants.HF_HUB_DISABLE_XET = self._previous
        return False


def run_with_progress(work, window=None, **options):
    """_run_with_progress, with the Run's progress window (progress_window_util) out of the way of this one."""
    run = progress_window_util.current()
    with run.hidden() if run is not None and window is not None else contextlib.nullcontext():
        _run_with_progress(work, window, **options)


def download_box(window, title, message):
    """The download window, in the tools' look (GUI_theme_util.popup, 1.6.62): the message, and under it a line for
    how many MB have come so far. Returns the window and that line. No button: it closes by itself."""
    import GUI_theme_util as theme

    box = theme.popup(window, title)
    box.resizable(False, False)
    box.transient(window)  # stays in front of the tool's window
    box.protocol("WM_DELETE_WINDOW", lambda: None)  # it closes by itself when the work ends
    body = getattr(box, "body")  # noqa: B009 (set by theme.popup)
    theme.popup_text(body, message, width=440).pack(fill="x", anchor="w")
    status = theme.popup_text(body, "", width=440, muted=True, size=12)
    status.pack(fill="x", anchor="w", pady=(10, 0))
    return box, status


def _run_with_progress(work, window=None, *, title="Please wait", message="", watch_dir=None, poll_seconds=0.1):
    """Run `work()` in a background thread, keeping the GUI alive until it ends.

    With a `window`, a small modal window shows `message` (and, with `watch_dir`, how many MB have been
    written so far) and stays up until the work ends, so a long download neither freezes the GUI nor
    disappears after a few seconds. `watch_dir` is a folder or a list of folders (see downloaded_mb).
    An exception raised by `work` is re-raised here, on the calling thread."""
    watch_dirs = [watch_dir] if isinstance(watch_dir, str) else list(watch_dir or [])
    import threading

    outcome = {}

    def target():
        try:
            work()
        except BaseException as e:  # handed back to the calling thread below
            outcome["error"] = e

    thread = threading.Thread(target=target, daemon=True)
    box = status = None
    if window is not None:
        box, status = download_box(window, title, message)
        box.grab_set()  # no second RUN while the first one waits for its model
        # No lift() or focus_force(), and the work starts only once the window is drawn: on a Mac, raising
        # the window while the Hugging Face download opened its connections crashed the whole process
        # (NSInvalidArgumentException in Tk's raise, issue #1725).
        box.update()
    thread.start()
    try:
        while thread.is_alive():
            if box is not None:
                if watch_dirs and status is not None:
                    status.configure(text="Downloaded so far: " + str(downloaded_mb(watch_dirs)) + " MB")
                box.update()
            thread.join(poll_seconds)
    finally:
        if box is not None:
            box.grab_release()
            box.destroy()
    if "error" in outcome:
        raise outcome["error"]


def stanza_download_message(lang="en", language_name=None):
    """What the user reads while a Stanza model downloads."""
    name = language_name or ("English" if lang == "en" else lang)
    size = "about 1 GB" if lang == "en" else "several hundred MB to about 1 GB"
    return (
        "Downloading the Stanza " + name + " language model (" + size + ").\n\n"
        "This happens only the first time the model is used. It may take several minutes, depending on "
        "your internet connection.\n\nThis window closes by itself when the download is done."
    )


def stanza_pipeline(*args, **kwargs):
    """stanza.Pipeline(...) that uses the models already on disk, so a tool whose model is downloaded runs offline.

    stanza.Pipeline() fetches resources.json from GitHub every time a pipeline is built (DownloadMethod.
    DOWNLOAD_RESOURCES), so with no internet every Stanza tool stopped with ConnectionError although its models
    were there (issue #1764). DownloadMethod.REUSE_RESOURCES reuses the local resources.json and models and
    downloads only what is missing: resources.json itself, or a model. Build every Stanza pipeline with this;
    tests/test_stanza_offline.py checks src/ for direct stanza.Pipeline calls. Arguments are stanza.Pipeline's."""
    import stanza
    from stanza.pipeline.core import DownloadMethod

    kwargs.setdefault("download_method", DownloadMethod.REUSE_RESOURCES)
    return stanza.Pipeline(*args, **kwargs)


def stanza_multilingual_pipeline(*args, **kwargs):
    """stanza's MultilingualPipeline(...), reusing the models on disk as stanza_pipeline does (issue #1764)."""
    from stanza.pipeline.core import DownloadMethod
    from stanza.pipeline.multilingual import MultilingualPipeline

    kwargs.setdefault("download_method", DownloadMethod.REUSE_RESOURCES)
    return MultilingualPipeline(*args, **kwargs)


def ensure_stanza_model(
    script, download_function=None, resource=None, *, lang="en", resources_dir=None, window=None, language_name=None
):
    """Download the Stanza model only when it is not on disk yet. Returns True when it is available.

    Call it when a tool is about to use Stanza, not at import. stanza.download() fetches the resources
    list from GitHub and re-hashes every model file even when nothing is missing (9-11 s per call), and
    with no network it waits. A model that is present is trusted here; if one of its files is missing,
    stanza.Pipeline() fetches that file itself when the pipeline is built.

    With a `window`, the download runs in the background behind a window that stays up until it ends
    (see run_with_progress). A failed download is shown in a dialog (download_with_warning)."""
    import os

    if stanza_model_present(lang, resources_dir):
        return True

    def stanza_download():
        import stanza

        with xet_off():
            stanza.download(lang, model_dir=resources_dir or stanza_resources_dir())

    if resource is None:
        resource = "the Stanza " + (language_name or lang) + " language model"
    # Stanza 1.14 downloads into the Hugging Face cache and copies each file over only when it is complete,
    # so the Stanza folder alone stays at 0 MB until the end
    watch_dir = [huggingface_stanza_cache_dir(lang), os.path.join(resources_dir or stanza_resources_dir(), lang)]

    def download():
        run_with_progress(
            download_function or stanza_download,
            window,
            title="Stanza model download",
            message=stanza_download_message(lang, language_name),
            watch_dir=watch_dir,
        )

    return download_with_warning(script, download, resource)


class LazyModel:
    """A model (e.g. a Stanza pipeline) that is built the first time it is used, not at import.

    It stands in for the real object: calling it, or reading an attribute of it, builds the model once
    and passes the call through, so code written as `stanzaPipeLine(text)` needs no change. Building it
    at import made every GUI that might use it wait for it (8.7 s for the shared Stanza pipeline) before
    drawing its window.

    A failed build is shown in the GUI and then raised: the caller cannot go on without the model, and
    the next use tries again (the connection may be back)."""

    def __init__(self, build, script, resource="a language model"):
        self._build = build
        self._script = script
        self._resource = resource
        self._model = None

    def _get(self):
        if self._model is None:
            try:
                model = self._build()
                if model is None:
                    raise RuntimeError(self._resource + " is not available")
            except Exception as e:
                report_download_failure(self._script, e, self._resource)
                raise
            self._model = model
        return self._model

    def __call__(self, *args, **kwargs):
        return self._get()(*args, **kwargs)

    def __getattr__(self, name):
        # only reached for names not set in __init__, i.e. the real model's attributes
        if name.startswith("_"):
            raise AttributeError(name)
        return getattr(self._get(), name)


"""
'strict' to raise a ValueError exception if there is an encoding error. The default value of None has the same effect.
'ignore' ignores errors. Note that ignoring encoding errors can lead to data loss. IT WILL SIMPLY TAKE OUT THE OFFENDING CHARACTER
'replace' causes a replacement marker (such as '?') to be inserted where there is malformed data.
'surrogateescape' will represent any incorrect bytes as code points in the Unicode Private Use Area ranging from U+DC80 to U+DCFF.
   These private code points will then be turned back into the same bytes when the surrogateescape error handler is used when writing data. 
   This is useful for processing files in an unknown encoding.

Opening the file with anything other than 'strict' 
    ('ignore',  'replace', etc.) will let you read 
    the file without exceptions being raised.

Note that decoding takes place per buffered block of data, 
not per textual line. 
If you must detect errors on a line-by-line basis, use the 
surrogateescape handler and test each line read for codepoints 
in the surrogate range

"""
