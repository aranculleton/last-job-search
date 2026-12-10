"""A chat in the maintainer's copy never needs permission to report an app bug.

The maintainer (2026-12-03): every page chat in their copy said it had no permission to log
an issue; given it, it started a new chat that again had none (issue 371 item 5, issue 360
again). Attaching the app needed a grant each new chat asked for afresh. Now a chat in the
copy only holds what it meets (handoff/app_bugs/, saved like the person's other files), and
the app's builder, with both repositories attached, files it from the copy twice a day
(`app_bug.py collect`). No network here; invented names only.
"""
from __future__ import annotations

import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import app_bug  # noqa: E402
import sync_app  # noqa: E402

KNOWN = {"The", "Sync", "Stops", "On", "Start", "What", "Steps", "Filed", "Seen"}
BODY = "What happened: tools/sync_app.py follow stops when the copy has no tag.\n"


@pytest.fixture
def copy(tmp_path, monkeypatch):
    git = tmp_path / "git"
    git.mkdir()
    monkeypatch.setattr(app_bug, "ROOT", str(tmp_path))
    monkeypatch.setattr(app_bug, "_git_dir", lambda: str(git))
    monkeypatch.setattr(app_bug, "_head", lambda: "a" * 40)
    monkeypatch.setattr(app_bug, "inputs_key", lambda: "a" * 64)
    monkeypatch.setattr(app_bug, "_version", lambda: "4.18.0")
    monkeypatch.setattr(app_bug, "_app_commit", lambda: "0123456789ab")
    monkeypatch.setattr(app_bug, "_where", lambda: "a cloud chat")
    monkeypatch.setattr(sync_app, "maintainers", lambda: True)
    # The app's master fetched, as every sync fetches it: without it nothing is checked.
    monkeypatch.setattr(app_bug, "_app_ref", lambda: app_bug.APP_REF)

    def build(out, tokens):
        with open(tokens, "w", encoding="utf-8") as fh:
            fh.write("Wexmoor Lending\n")
    (tmp_path / "bug.md").write_text(BODY, encoding="utf-8")
    return {"tmp": tmp_path, "build": build}


def test_a_chat_in_the_copy_holds_the_bug_and_is_never_told_to_attach_the_app(copy, capsys,
                                                                             monkeypatch):
    import name_guard
    monkeypatch.setattr(name_guard, "vocabulary", lambda ref: KNOWN)
    code = app_bug.main(["check", str(copy["tmp"] / "bug.md"), "--title", "Sync stops on start"],
                        build=copy["build"])
    out = capsys.readouterr().out
    assert code == 0 and "no permission needed" in out
    assert "add_repo" not in out and "list_issues" not in out
    assert len(os.listdir(copy["tmp"] / "handoff" / "app_bugs")) == 1
    # The same from a workaround.
    code = app_bug.main(["met", "--tool", "tools/tweak.py:apply", "--what", "it refused a change",
                         "--did", "edited the file by hand"], build=copy["build"])
    out = capsys.readouterr().out
    assert code == 0 and "no permission needed" in out and "add_repo" not in out
    # Nothing waits for a chat in the copy to do.
    assert app_bug.held_line() == ""


def test_no_chat_the_page_starts_is_told_to_attach_the_app():
    call = {"prompt": "Help with the page.\nMore.", "sources": ["copy"]}
    assert app_bug.attach_app(dict(call)) == call


def test_the_builder_files_what_the_copy_held_once_and_keeps_back_a_private_word(copy, tmp_path):
    held = tmp_path / "copy" / "handoff" / "app_bugs"
    held.mkdir(parents=True)
    for k, title in (("aaaaaa1111", "Sync stops on start"), ("bbbbbb2222", "Already there"),
                     ("cccccc3333", "Wexmoor Lending page breaks")):
        (held / f"{k}.json").write_text(json.dumps({
            "title": title, "key": k,
            "body": f"What happened.\n\n---\nFiled by itself.\n<!-- app-bug: {k} -->"}),
            encoding="utf-8")
    tokens = tmp_path / "tokens"
    tokens.write_text("Wexmoor Lending\n", encoding="utf-8")
    calls = []

    def gh(*args):
        calls.append(args)
        if args[0].startswith("repos/") and "issues?" in args[0]:
            return json.dumps([{"body": "x <!-- app-bug: bbbbbb2222 -->"}])
        return "{}"
    orig = app_bug.copy_tokens
    app_bug.copy_tokens = lambda d, build=None: str(tokens)
    try:
        assert app_bug.collect(str(tmp_path / "copy"), known=KNOWN, gh=gh) == 0
    finally:
        app_bug.copy_tokens = orig
    posts = [c for c in calls if c[:2] == ("-X", "POST")]
    assert len(posts) == 1 and "title=Sync stops on start" in posts[0]
    assert "labels[]=from-copy" in posts[0]
    # The copy itself is never changed.
    assert len(os.listdir(held)) == 3


def test_a_held_bug_leaves_the_copy_once_the_builder_has_long_since_filed_it(copy):
    d = copy["tmp"] / "handoff" / "app_bugs"
    d.mkdir(parents=True)
    old, new = d / "aaaaaa1111.json", d / "bbbbbb2222.json"
    for p in (old, new):
        p.write_text("{}", encoding="utf-8")
    # On the files' own clock: a machine whose clock runs ahead takes out nothing new.
    written = os.path.getmtime(new)
    past = written - (app_bug.HELD_DAYS + 1) * 86400
    os.utime(old, (past, past))
    assert app_bug.prune(now=written + 60) == ["aaaaaa1111"]
    assert not old.exists() and new.exists()


def test_the_builder_collects_before_it_looks_at_the_issues():
    with open(os.path.join(ROOT, "automation", "prompts", "builder_week.md"), encoding="utf-8") as fh:
        week = fh.read()
    assert "tools/app_bug.py collect" in week


def test_the_builder_prompt_never_holds_the_weekly_release_for_the_maintainer():
    # 2026-12-03: a builder chat read "nothing is released until I say" and skipped the weekly
    # run that fired into it; the maintainer: "THIS IS ALL MEANT TO BE WITHOUT MY INPUT".
    with open(os.path.join(ROOT, "MAINTAINING.md"), encoding="utf-8") as fh:
        maint = fh.read()
    prompt = maint.split("## The builder prompt", 1)[1].split("\n## ", 1)[0]
    assert "weekly fixes-and-release run releases by itself" in prompt
    assert "every week by itself" in maint.split("### Releasing", 1)[1]
