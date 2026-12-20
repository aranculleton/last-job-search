"""The day's update never sticks on its own half-finished merge, or on a network that stalls.

From the update audit of 2026-12-20, on throwaway copies:

- A computer chat closed (or a laptop put to sleep) while the update was merging left the
  app's merge half made. Every later check stopped on it ("Commit or stash these first",
  over a thousand files from an old copy), every day, and a chat told to commit them would
  have saved a half-made update. The update's own merge is now undone and taken again; a
  merge of anything else is still left for whoever started it.
- A network that answers and then sends nothing held a fetch for the whole ten minutes the
  sync gives git, at every step that reaches the app (the start, a page's wake, the brief):
  git now gives up on a transfer that has moved almost nothing for a minute.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "tools"), HERE]

import sync_app  # noqa: E402
from test_sync_app import commit, read, repos, run, sh, write  # noqa: E402,F401


def _half_merged(me, app):
    """The app's newest commit merged into `me` and left there, as a sync stopped mid-merge
    leaves it."""
    sh(me, "git", "fetch", "-q", "app", "master")
    sh(me, "git", "merge", "-q", "--no-ff", "--no-commit", "app/master")
    assert os.path.exists(os.path.join(me, ".git", "MERGE_HEAD"))


def test_an_update_stopped_halfway_is_taken_again(repos):  # noqa: F811
    app, me = repos
    assert run(me, app)[0] == 0
    write(app, "tools/x.py", "a = 2\n")
    write(app, "tools/new.py", "b = 1\n")
    commit(app, "app v2")
    _half_merged(me, app)
    os.remove(os.path.join(me, ".git", sync_app.STAMP))     # the next day's check
    rc, out = run(me, app, "--if-stale")
    assert rc == 0, out
    assert "Commit or stash" not in out
    assert not os.path.exists(os.path.join(me, ".git", "MERGE_HEAD"))
    assert read(me, "tools/x.py") == "a = 2\n" and read(me, "tools/new.py") == "b = 1\n"
    assert sh(me, "git", "status", "--porcelain", "--untracked-files=no").strip() == ""
    assert sh(me, "git", "log", "-1", "--format=%s").startswith(sync_app.SYNC_SUBJECT)


def test_their_edit_made_over_a_stopped_update_is_kept(repos):  # noqa: F811
    app, me = repos
    assert run(me, app)[0] == 0
    write(app, "tools/x.py", "a = 2\n")
    commit(app, "app v2")
    _half_merged(me, app)
    write(me, "tools/x.py", "a = 'mine'\n")
    rc, out = run(me, app)
    assert rc == 0, out
    assert read(me, "tools/x.py") == "a = 2\n"
    assert read(me, ".set-aside/tools/x.py.mine") == "a = 'mine'\n"


def test_a_merge_that_is_not_the_updates_is_left_alone(repos):  # noqa: F811
    app, me = repos
    assert run(me, app)[0] == 0
    sh(me, "git", "switch", "-q", "-c", "theirs")
    write(me, "profile/notes.md", "a note\n")
    commit(me, "a note of theirs")
    sh(me, "git", "switch", "-q", "master")
    sh(me, "git", "merge", "-q", "--no-ff", "--no-commit", "theirs")
    rc, out = run(me, app)
    assert rc == 1, out
    assert os.path.exists(os.path.join(me, ".git", "MERGE_HEAD"))


def test_git_gives_up_on_a_transfer_that_stalls(monkeypatch):
    monkeypatch.delenv("GIT_HTTP_LOW_SPEED_LIMIT", raising=False)
    monkeypatch.delenv("GIT_HTTP_LOW_SPEED_TIME", raising=False)
    env = sync_app._git_env()
    assert int(env["GIT_HTTP_LOW_SPEED_LIMIT"]) > 0
    assert 0 < int(env["GIT_HTTP_LOW_SPEED_TIME"]) <= 120
    # A setting of the computer's own is kept.
    monkeypatch.setenv("GIT_HTTP_LOW_SPEED_TIME", "300")
    assert sync_app._git_env()["GIT_HTTP_LOW_SPEED_TIME"] == "300"

