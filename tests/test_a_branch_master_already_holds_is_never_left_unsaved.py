"""A chat's branch whose work master already holds is never named as work left unsaved.

The brief's chat in the maintainer's copy, 2026-12-09: a landing said "left
origin/claude/<branch> as it is: its own work is 31 days older than master's later changes"
of a branch that was an ancestor of master (nothing on it master lacked). The brief runs in a
fresh cloud clone that holds only master's last few dozen commits: the branch's own commits,
a month old and long since on master, lay past where that history stops, so git could not see
that master held them, and the branch read as work never saved. A branch is judged only once
master's history reaches back past it. Real git in a temp dir, the person's own files alone (a
real copy's commits from the app are set aside by the app's own history); invented names.
"""
from __future__ import annotations

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import land  # noqa: E402
from tests.test_a_chat_lands_its_work_in_one_command import (  # noqa: E402
    _commit_days_ago, git, write)


@pytest.fixture
def origin(tmp_path, monkeypatch):
    """GitHub's copy: master holds a chat's branch from 31 days ago, then a month of later
    work on the same file, a commit a day; the branch is still there."""
    for k, v in (("GIT_AUTHOR_NAME", "t"), ("GIT_AUTHOR_EMAIL", "t@example.com"),
                 ("GIT_COMMITTER_NAME", "t"), ("GIT_COMMITTER_EMAIL", "t@example.com")):
        monkeypatch.setenv(k, v)
    origin, seed = tmp_path / "origin.git", tmp_path / "seed"
    git(tmp_path, "init", "-q", "--bare", "-b", "master", str(origin))
    git(tmp_path, "init", "-q", "-b", "master", str(seed))
    write(seed, "profile/person.json", "{}\n")
    write(seed, "profile/notes.md", "first\n")
    _commit_days_ago(seed, "the person's start", 60)
    git(seed, "remote", "add", "origin", str(origin))
    git(seed, "push", "-q", "origin", "master")
    git(seed, "switch", "-q", "-c", "claude/old-chat")
    write(seed, "profile/stories.md", "A story about Lindenmoor\n")
    _commit_days_ago(seed, "a chat's work", 31)
    git(seed, "push", "-q", "origin", "claude/old-chat")
    git(seed, "switch", "-q", "master")
    git(seed, "merge", "-q", "--ff-only", "claude/old-chat")
    for day in range(25, 0, -1):
        write(seed, "profile/stories.md", "A story about Lindenmoor\n" + "more\n" * (26 - day))
        _commit_days_ago(seed, "later work", day)
    git(seed, "push", "-q", "origin", "master")
    assert git(seed, "rev-list", "--count", "master..claude/old-chat").stdout.strip() == "0"
    return origin


def _clone(tmp_path, origin, name, *how):
    where = tmp_path / name
    git(tmp_path, "clone", "-q", *how, "file://" + str(origin), str(where))
    git(where, "switch", "-q", "-c", "claude/brief")
    assert land.fetch_waiting(str(where))
    return str(where)


def test_a_shallow_clone_never_names_a_branch_master_holds_as_left_behind(origin, tmp_path):
    cloud = _clone(tmp_path, origin, "cloud", "--depth", "5")
    assert land.left_behind(cloud) == {}
    assert "origin/claude/old-chat" not in land.waiting(cloud)


def test_a_whole_clone_never_named_it_either(origin, tmp_path):
    computer = _clone(tmp_path, origin, "computer")
    assert land.left_behind(computer) == {} and land.waiting(computer) == []


def test_a_branch_master_lacks_is_still_named_from_a_shallow_clone(origin, tmp_path):
    """Work master does not hold, a month old, is still left and named, shallow or not."""
    seed = tmp_path / "seed"
    git(seed, "switch", "-q", "-c", "claude/lost-chat", "master~24")
    write(seed, "profile/stories.md", "Another story about Lindenmoor\n")
    _commit_days_ago(seed, "work a chat could not save", 23)
    git(seed, "push", "-q", "origin", "claude/lost-chat")
    cloud = _clone(tmp_path, origin, "cloud", "--depth", "5")
    assert list(land.left_behind(cloud)) == ["origin/claude/lost-chat"]
