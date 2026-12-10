"""Every screen the page reads is current after a page update, or taken off.

The brief's chat looked at a page's store (the maintainer's copy, 2026-12-09) and found
screens weeks old beside ones drawn that morning: the message counts made 2026-11-17, Coming
up and the whole list of interviews made 2026-11-25. The brief reads the page's screens by
hand, and a result can come in pages under its limit: a read that stopped at its first page
left screens out of the folder, `app.py view` wrote each of those with no version, the page
refused them, and the whole batch with them, every morning. A view over such a read now asks
for the screens again, to the end, before drawing anything; and a screen no section is drawn
as any more is taken off, never left for the page to draw as it was.

The page's database is the folder test_one_chat_answers_the_page.py keeps with the real one's
rules. Every person and chat here is invented.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]

import pytest  # noqa: E402

import test_one_chat_answers_the_page as one  # noqa: E402
from test_a_page_from_4_2_moves_to_its_new_names import read  # noqa: E402

BEFORE = "2026-10-25T17:00:00Z"
NOW = "2026-10-25T18:00:00Z"
READS = ("screen", "meta", "addr", "work", "beats")


@pytest.fixture
def drawn(tmp_path):
    """A page its helper has drawn once."""
    c = one.Copy(tmp_path)
    c.page(current=True)
    d = read(c, os.path.join(c.root, "first-read"), READS)
    out = json.loads(c.run("view", os.path.join(c.root, "first-out"), "--dump", d,
                           "--now", BEFORE, "--chat", "cloud-helper"))
    assert c.send("\n".join(out["batches"])), "the first drawing was refused"
    yield c
    sys.path.remove(c.root)


def _view(c, d, name, *more):
    return json.loads(c.run("view", os.path.join(c.root, name), "--dump", d, "--now", NOW,
                            "--chat", "brief", *more, ok=(0, 2)))


def test_a_read_that_stopped_early_is_read_to_the_end_before_anything_is_drawn(drawn):
    c = drawn
    d = read(c, os.path.join(c.root, "brief-read"), READS)
    # The read's first page ended before these: the folder lacks them, the page holds them.
    for name in ("message_budget.json", "coming_up.json"):
        os.remove(os.path.join(d, "screen", name))
    out = _view(c, d, "brief-out")
    assert out["batches"] == [], "nothing is drawn over a read that left screens out"
    said = " ".join(out.get("for_claude") or [])
    assert "coming_up" in said and "message_budget" in said and "next_cursor" in said, said
    # Read on to the end into the same folder, and the update draws, and lands.
    read(c, d, ("screen",))
    out = _view(c, d, "brief-out-2")
    assert "rev" in out and out["rev"]
    assert c.send("\n".join(out["batches"])), "the update over the whole read was refused"


def test_a_read_that_holds_every_screen_draws_at_once(drawn):
    c = drawn
    d = read(c, os.path.join(c.root, "brief-read"), READS)
    out = _view(c, d, "brief-out")
    assert out["rev"] and not any("next_cursor" in ln for ln in out.get("for_claude") or [])
    assert c.send("\n".join(out["batches"]))


def test_a_screen_no_section_is_drawn_as_any_more_is_taken_off(drawn):
    c = drawn
    # One an older version drew under a name no section has now: the page took it as it was.
    os.makedirs(os.path.join(c.db, "screen"), exist_ok=True)
    with open(os.path.join(c.db, "screen", "send_budget.json"), "w", encoding="utf-8") as fh:
        json.dump({"data": {"rev": "old", "made_at": "2026-10-01T08:00:00Z",
                            "data": {"line": "5 sent this week."}, "_v": 3}, "version": 3}, fh)
    d = read(c, os.path.join(c.root, "brief-read"), READS)
    out = _view(c, d, "brief-out")
    sent = [e for b in out["batches"] for e in json.load(open(b, encoding="utf-8"))]
    assert {"op": "delete", "collection": "screen", "doc_id": "send_budget",
            "if_version": 3} in sent, sent
    assert c.send("\n".join(out["batches"]))
    # Nothing else the page is drawn with goes.
    assert [e["doc_id"] for e in sent if e["op"] == "delete"] == ["send_budget"]
    # Every section the page is drawn with is still there.
    for name in ("app", "message_budget", "coming_up", "lists"):
        assert os.path.exists(os.path.join(c.db, "screen", name + ".json")), name


def test_the_briefs_own_read_of_the_page_reads_to_the_end():
    import brief
    src = open(os.path.join(ROOT, "tools", "brief.py"), encoding="utf-8").read()
    at = src.index("the page, once the news is recorded")
    assert "next_cursor" in " ".join(src[at:at + 600].split()), brief.__file__


def test_a_read_by_hand_that_holds_no_screens_is_left_as_before():
    """No screens read at all is not a read cut short: what it lacks is asked elsewhere."""
    import app
    assert app.screens_left_out({}, ["app", "jobs"]) == []
    views = {"app": {"data": {"rev": "a"}, "version": 2},
             "jobs": {"data": {"in_parts": 2, "rev": "r"}, "version": 2},
             "part~jobs~1": {"data": {"part": 1}, "version": 2}}
    assert app.screens_left_out(views, ["app", "jobs", "messages"]) == ["messages",
                                                                         "part~jobs~2"]


def test_the_app_screen_carries_no_release_line_of_its_own(drawn):
    """A release's line sat on screen/app with no version or day, days after its release
    ("A page updated many times can be updated again."): the release's lines are in Updates,
    each under its version and day, and only there."""
    c = drawn

    def screen(name):
        with open(os.path.join(c.db, "screen", name + ".json"), encoding="utf-8") as fh:
            return json.load(fh)["data"]["data"]
    assert screen("app")["news"] == []
    changed = screen("updates")["changed"]
    assert changed and changed[0]["version"] and changed[0]["date"]
