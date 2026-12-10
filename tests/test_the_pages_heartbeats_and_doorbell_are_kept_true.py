"""The page's heartbeats of long-gone chats leave its store, and its doorbell stays true.

The maintainer's cloud chat audit, 2026-12-09: the page's heartbeats (`beats`) held 46 records,
45 of them older than 14 days, from helpers of October and November; the doorbell
(meta/doorbell) still named a retired helper as the chat answering the page while meta/listen
named the live one, and its ids still held a piece of work stopped since November. Each page
update (`app.py view`) now sends, last and in a batch of its own, the deletes of heartbeats
last seen more than BEATS_KEEP_DAYS ago, never the live helper's, the brief's, the computer's
or a chat's that holds work still going, and puts the doorbell in line.

The page's database is the folder test_one_chat_answers_the_page.py keeps with the real one's
rules. Every chat and piece of work here is invented.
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

NOW = "2026-12-09T08:00:00Z"
LIVE = "session_EXAMPLEhelperlive"
READS = ("screen", "meta", "addr", "work", "beats")


def _put(c, coll, doc_id, fields, version=3):
    os.makedirs(os.path.join(c.db, coll), exist_ok=True)
    with open(os.path.join(c.db, coll, doc_id + ".json"), "w", encoding="utf-8") as fh:
        json.dump({"data": dict(fields, _v=version), "version": version}, fh)


def _beat(c, cid, seen, kind="cloud"):
    _put(c, "beats", cid, {"kind": kind, "title": "Job search", "can": [], "seen_at": seen,
                           "busy": None})


@pytest.fixture
def page(tmp_path):
    c = one.Copy(tmp_path)
    c.page(current=True)
    _put(c, "meta", "listen", {"chat": LIVE, "since": "2026-12-01T08:00:00Z",
                               "answered_at": "2026-12-09T07:00:00Z"})
    _beat(c, "session_EXAMPLEoldhelper", "2026-10-20T09:00:00Z")
    _beat(c, LIVE, "2026-11-01T09:00:00Z")
    _beat(c, "session_EXAMPLEholding", "2026-10-01T09:00:00Z")
    _beat(c, "session_EXAMPLEtoday", "2026-12-08T09:00:00Z")
    _beat(c, "computer~studio-mac", "2026-10-02T09:00:00Z", kind="computer")
    _beat(c, "computer~old-laptop", "2026-09-01T09:00:00Z", kind="computer")
    _put(c, "work", "search~long~1", {"kind": "search", "status": "running", "title": "A search",
                                      "to": "cloud", "asked_at": "2026-10-01T08:00:00Z",
                                      "claimed_by": "session_EXAMPLEholding"})
    _put(c, "work", "talk~stopped~1", {"kind": "talk", "status": "stopped", "title": "A question",
                                       "to": "cloud", "asked_at": "2026-11-20T08:00:00Z",
                                       "finished_at": "2026-11-20T09:00:00Z"})
    _put(c, "work", "talk~waiting~1", {"kind": "talk", "status": "queued", "title": "A question",
                                       "to": "cloud", "asked_at": "2026-12-09T07:30:00Z"})
    _put(c, "meta", "doorbell", {"rung_at": "2026-12-09T07:30:00Z", "tab": "t1",
                                 "listener": "session_EXAMPLEretired", "thread": "thread-old",
                                 "ids": ["talk~stopped~1", "talk~waiting~1"],
                                 "rung": {"talk~stopped~1": "2026-11-20T08:00:00Z",
                                          "talk~waiting~1": "2026-12-09T07:30:00Z"},
                                 "wakes": [40], "woke_for": None})
    yield c
    sys.path.remove(c.root)


def _view(c):
    d = read(c, os.path.join(c.root, "read"), READS)
    out = json.loads(c.run("view", os.path.join(c.root, "out"), "--dump", d, "--now", NOW,
                           "--chat", "brief"))
    sent = [e for b in out["batches"] for e in json.load(open(b, encoding="utf-8"))]
    return out, sent


def test_heartbeats_of_chats_long_gone_leave_and_the_rest_stay(page):
    out, sent = _view(page)
    gone = sorted(e["doc_id"] for e in sent if e["collection"] == "beats" and e["op"] == "delete")
    assert gone == ["computer~old-laptop", "session_EXAMPLEoldhelper"], gone
    # In the last batch, on its own.
    last = json.load(open(out["batches"][-1], encoding="utf-8"))
    assert {e["doc_id"] for e in last} >= set(gone)
    assert page.send("\n".join(out["batches"]))


def test_the_doorbell_names_the_live_helper_and_only_work_not_ended(page):
    out, sent = _view(page)
    bell = [e for e in sent if e["collection"] == "meta" and e["doc_id"] == "doorbell"]
    assert len(bell) == 1 and bell[0]["op"] == "update" and bell[0]["if_version"] == 3
    with open(bell[0]["file_path"], encoding="utf-8") as fh:
        got = json.load(fh)
    assert got["listener"] == LIVE and got["thread"] is None
    assert got["ids"] == ["talk~waiting~1"] and list(got["rung"]) == ["talk~waiting~1"]
    assert page.send("\n".join(out["batches"]))
    with open(os.path.join(page.db, "meta", "doorbell.json"), encoding="utf-8") as fh:
        kept = json.load(fh)["data"]
    assert kept["wakes"] == [40] and kept["rung_at"] == "2026-12-09T07:30:00Z"


def test_a_doorbell_already_true_is_left_as_it_is(page):
    _put(page, "meta", "doorbell", {"rung_at": "2026-12-09T07:30:00Z", "listener": LIVE,
                                    "thread": "thread-live", "ids": ["talk~waiting~1"],
                                    "rung": {"talk~waiting~1": "2026-12-09T07:30:00Z"}})
    _out, sent = _view(page)
    assert not [e for e in sent if e["doc_id"] == "doorbell"]
