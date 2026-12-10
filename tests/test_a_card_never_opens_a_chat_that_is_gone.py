"""A To do card never offers to open a chat the app knows is gone.

The maintainer's copy, 2026-12-09: the card that asks for Auto (q-setup-auto) still said
"Open that chat" for the chat that starts work on the computer, which the page's own record
(meta/computer_starter) had marked gone on 2026-11-12: a newer one had been made in its place.
The refusal went with the chat that made it; a new one refused says so again, with its own
link. The page's database is the folder test_one_chat_answers_the_page.py keeps with the
real one's rules. Every chat here is invented.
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

OLD = "session_EXAMPLEstarter1"
NOW = "2026-10-25T18:00:00Z"
READS = ("screen", "meta", "addr", "work", "beats")


@pytest.fixture
def copy(tmp_path):
    c = one.Copy(tmp_path)
    c.page(current=True)
    # The starter refused a chat it tried to start, as it was not in Auto.
    c.run("mode-refused", "--chat", OLD, "--now", "2026-10-25T16:00:00Z")
    yield c
    sys.path.remove(c.root)


def _starter(c, fields):
    os.makedirs(os.path.join(c.db, "meta"), exist_ok=True)
    with open(os.path.join(c.db, "meta", "computer_starter.json"), "w", encoding="utf-8") as fh:
        json.dump({"data": dict(fields, _v=4), "version": 4}, fh)


def _cards(c, name):
    d = read(c, os.path.join(c.root, name + "-read"), READS)
    out = json.loads(c.run("view", os.path.join(c.root, name + "-out"), "--dump", d,
                           "--now", NOW, "--chat", "cloud-helper"))
    assert c.send("\n".join(out["batches"]))
    with open(os.path.join(c.db, "screen", "needs_you.json"), encoding="utf-8") as fh:
        return json.load(fh)["data"]["data"]


def _opens(cards):
    return [(q["id"], (q.get("open") or {}).get("url")) for q in cards if q.get("open")]


def test_the_auto_card_links_the_chat_that_was_refused_while_it_is_there(copy):
    _starter(copy, {"chat": OLD, "bell": "https://claude.ai/code/artifact/example-bell",
                    "made_at": "2026-10-24T09:00:00Z"})
    assert ("q-setup-auto", "https://claude.ai/code/" + OLD) in _opens(_cards(copy, "here"))


def test_no_card_offers_to_open_a_chat_the_page_marked_gone(copy):
    # The starter was found gone (archived) and its record cleared for a new one.
    _starter(copy, {"chat": "", "bell": "", "checked": "archived",
                    "checked_at": "2026-10-25T17:00:00Z",
                    "gone": {"chat": OLD, "at": "2026-10-25T17:00:00Z"}})
    opens = _opens(_cards(copy, "gone"))
    assert not [o for o in opens if o[1] and OLD in o[1]], opens
