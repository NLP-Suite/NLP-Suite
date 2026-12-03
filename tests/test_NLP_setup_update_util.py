"""Auto-update must not depend on pygit2, and must not try git on the installer build.

Most students run the prebuilt installer (no Python, no pygit2, no .git folder) or a source
install that never got pygit2. Before this fix both hit "pygit2 is not available" on every exit.
"""

import os
import shutil
import subprocess
import sys
from unittest import mock

import pytest

import NLP_setup_update_util as upd


def test_module_does_not_import_pygit2():
    assert "pygit2" not in sys.modules or not hasattr(upd, "Repository")
    assert not hasattr(upd, "_has_pygit2")


def test_installer_build_uses_download_page(tmp_path):
    (tmp_path / ".git").mkdir()
    assert upd.update_method(str(tmp_path), frozen=True) == "download"


def test_folder_without_git_uses_download_page(tmp_path):
    assert upd.update_method(str(tmp_path), frozen=False) == "download"


def test_git_checkout_without_git_program_asks_for_git(tmp_path):
    (tmp_path / ".git").mkdir()
    with mock.patch.object(upd.shutil, "which", return_value=None):
        assert upd.update_method(str(tmp_path), frozen=False) == "install_git"


def test_git_checkout_with_git_program_uses_git(tmp_path):
    (tmp_path / ".git").mkdir()
    with mock.patch.object(upd.shutil, "which", return_value="/usr/bin/git"):
        assert upd.update_method(str(tmp_path), frozen=False) == "git"


@pytest.mark.skipif(shutil.which("git") is None, reason="needs the git program")
def test_current_git_branch_reads_branch_without_pygit2(tmp_path):
    subprocess.run(["git", "init", "-q", "-b", "current-stable", str(tmp_path)], check=True)
    env = dict(
        os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t"
    )
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-q", "--allow-empty", "-m", "x"], check=True, env=env)
    assert upd.current_git_branch(str(tmp_path)) == "current-stable"


@pytest.mark.skipif(shutil.which("git") is None, reason="needs the git program")
def test_current_git_branch_returns_none_outside_a_repo(tmp_path):
    with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(tmp_path.parent)}):
        assert upd.current_git_branch(str(tmp_path)) is None


@pytest.mark.parametrize(
    ("local", "remote", "expected"),
    [
        ("1.6.40\n", "1.6.41\n", True),
        ("1.6.40", "1.6.40\n", False),
        ("1.6.40", "0.0.0", False),  # offline
        ("1.6.41", "1.6.40", False),  # developer copy ahead of GitHub
        ("1.6.9", "1.6.10", True),
        ("1.6.40", "404: Not Found", False),
    ],
)
def test_newer_release_available(local, remote, expected):
    assert upd.newer_release_available(local, remote) is expected


@pytest.mark.parametrize(
    ("error", "damaged"),
    [
        ("fatal: not a git repository (or any of the parent directories): .git", True),
        ("error: object file .git/objects/ab/cd is empty\nfatal: loose object abcd is corrupt", True),
        ("fatal: detected dubious ownership in repository at 'C:/NLP-Suite'", False),
        ("fatal: Unable to create '.git/index.lock': File exists.", False),
        ("Could not run git: timed out", False),
        ("", False),
    ],
)
def test_git_folder_is_damaged_only_for_real_damage(error, damaged):
    # deleting .git on any other error would wipe a working checkout (e.g. a lab machine where the folder
    # belongs to another account and git refuses it as "dubious ownership")
    assert upd.git_folder_is_damaged(error) is damaged


@pytest.mark.skipif(shutil.which("git") is None, reason="needs the git program")
def test_read_git_branch_returns_gits_error_outside_a_repo(tmp_path):
    with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(tmp_path.parent)}):
        branch, error = upd.read_git_branch(str(tmp_path))
    assert branch is None
    assert "not a git repository" in error.lower()


# The Git update on current-stable (30 Nov 2026: it ran 'git add -A' + 'git stash' and stashed Roberto's config/)
_GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def _g(cwd, *args):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, env=dict(os.environ, **_GIT_ENV)
    )


def _checkout_behind_github(tmp_path):
    """A 'GitHub' repo with current-stable one commit ahead of the user's source checkout."""
    github, dev, user = tmp_path / "github.git", tmp_path / "dev", tmp_path / "user"
    _g(tmp_path, "init", "-q", "--bare", "-b", "current-stable", str(github))
    _g(tmp_path, "clone", "-q", str(github), str(dev))
    (dev / "src").mkdir()
    (dev / "reminders").mkdir()
    (dev / "src" / "tool.py").write_text("v1\n")
    (dev / "src" / "other.py").write_text("a\n")
    (dev / "reminders" / "reminders.csv").write_text("shipped\n")
    (dev / ".gitignore").write_text("/config/\n")
    _g(dev, "add", "-A")
    _g(dev, "commit", "-q", "-m", "1.6.49")
    _g(dev, "push", "-q", "origin", "current-stable")
    _g(tmp_path, "clone", "-q", str(github), str(user))
    (dev / "src" / "tool.py").write_text("v2\n")
    _g(dev, "commit", "-q", "-am", "1.6.50")
    _g(dev, "push", "-q", "origin", "current-stable")
    return user


@pytest.mark.skipif(shutil.which("git") is None, reason="needs the git program")
def test_git_update_keeps_settings_and_reminders_and_says_what_it_stashed(tmp_path):
    user = _checkout_behind_github(tmp_path)
    (user / "config").mkdir()
    (user / "config" / "NLP_default_IO_config.csv").write_text("mine\n")
    (user / "reminders" / "reminders.csv").write_text("my reminders\n")
    (user / "my_notes.txt").write_text("untracked\n")
    (user / "src" / "other.py").write_text("my edit\n")

    with mock.patch.dict(os.environ, _GIT_ENV):
        updated, note = upd.git_update_current_stable(str(user))

    assert updated, note
    assert (user / "src" / "tool.py").read_text() == "v2\n"
    assert (user / "config" / "NLP_default_IO_config.csv").read_text() == "mine\n"
    assert (user / "reminders" / "reminders.csv").read_text() == "my reminders\n"
    assert (user / "my_notes.txt").read_text() == "untracked\n"
    # the edit to an NLP Suite file is set aside, named, and the message says how to get it back
    assert (user / "src" / "other.py").read_text() == "a\n"
    assert "NLP Suite update" in _g(user, "stash", "list").stdout
    assert "git stash pop" in note


@pytest.mark.skipif(shutil.which("git") is None, reason="needs the git program")
def test_git_update_without_local_edits_stashes_nothing(tmp_path):
    user = _checkout_behind_github(tmp_path)
    updated, note = upd.git_update_current_stable(str(user))
    assert updated and note == ""
    assert _g(user, "stash", "list").stdout == ""
    assert (user / "src" / "tool.py").read_text() == "v2\n"


@pytest.mark.skipif(shutil.which("git") is None, reason="needs the git program")
def test_git_update_reports_failure_instead_of_claiming_success(tmp_path):
    user = _checkout_behind_github(tmp_path)
    _g(user, "remote", "set-url", "origin", str(tmp_path / "no-such-repo.git"))
    updated, note = upd.git_update_current_stable(str(user))
    assert not updated
    assert "Git could not update" in note
    assert (user / "src" / "tool.py").read_text() == "v1\n"
