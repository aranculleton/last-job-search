"""Old finished work leaves the page's store, a little at a time, with each page update.

The maintainer's copy, 2026-12-09: the page's work list held 318 records, 307 of them done or
stopped, every one read again by each whole read of the page, and only a listener's wake ever
took any off, and only past 60 days. Each `app.py view` now sends, last and in a batch of its
own, the deletes of finished work the page no longer lists, older than a month, at most a few
dozen at a time; never anything still going, a change Claude made to a message (it holds the
message and counts its fixes), work the engine queued by itself, or an interview's prep.

The page's database is the folder test_one_chat_answers_the_page.py keeps with the real one's
rules. Every piece of work here is invented.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]

import pytest  # noqa: E402

import page_db  # noqa: E402
import test_one_chat_answers_the_page as one  # noqa: E402
from test_a_page_from_4_2_moves_to_its_new_names import read  # noqa: E402

NOW = "2026-12-09T08:00:00Z"
READS = ("screen", "meta", "addr", "work", "beats")


def _put(c, wid, fields, version=3):
    os.makedirs(os.path.join(c.db, "work"), exist_ok=True)
    with open(os.path.join(c.db, "work", wid + ".json"), "w", encoding="utf-8") as fh:
        json.dump({"data": dict(fields, _v=version), "version": version}, fh)


def _day(days_ago, hour=9):
    t = dt.datetime(2026, 12, 9, hour, tzinfo=dt.timezone.utc) - dt.timedelta(days=days_ago)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def _done(kind, days_ago, status="done", **extra):
    return dict({"kind": kind, "status": status, "title": "Some work", "to": "cloud",
                 "asked_at": _day(days_ago, 8), "claimed_at": _day(days_ago, 8),
                 "finished_at": _day(days_ago, 9)}, **extra)


@pytest.fixture
def busy(tmp_path):
    """A page drawn once, whose work list holds months of finished work."""
    c = one.Copy(tmp_path)
    c.page(current=True)
    for i in range(70):                       # two months of talk, one a day or so
        _put(c, f"talk~old~{i:03d}", _done("talk", 40 + i))
    for i in range(30):                       # the last month: the page lists these
        _put(c, f"network~recent~{i:03d}", _done("network", i % 25))
    _put(c, "search~running~1", dict(_done("search", 50), status="running", finished_at=None))
    _put(c, "tweak~msg-anna~fix~1", _done("tweak", 60))
    _put(c, "draft~auto~1", _done("draft", 61, args={"auto": True}))
    _put(c, "prep~iv-1", _done("prep", 62, status="stopped"))
    _put(c, "files~piece~1", _done("files", 63, part_of="draft~whole~1"))
    _put(c, "draft~whole~1", dict(_done("draft", 63), status="needs_you", finished_at=None))
    yield c
    sys.path.remove(c.root)


def _view(c, name):
    d = read(c, os.path.join(c.root, name + "-read"), READS)
    out = json.loads(c.run("view", os.path.join(c.root, name + "-out"), "--dump", d,
                           "--now", NOW, "--chat", "cloud-helper"))
    return out


def _deletes(out):
    return [e for b in out["batches"] for e in json.load(open(b, encoding="utf-8"))
            if e["op"] == "delete" and e["collection"] == "work"]


def test_a_page_update_takes_old_finished_work_off_a_few_dozen_at_a_time(busy):
    c = busy
    listed = _newest(c, page_db.WORK_SHOWN)
    out = _view(c, "first")
    gone = [e["doc_id"] for e in _deletes(out)]
    assert 0 < len(gone) <= page_db.WORK_PRUNE_CAP, gone
    # The oldest go first, in a batch of their own, sent last.
    assert gone == [f"talk~old~{i:03d}" for i in range(69, 69 - len(gone), -1)], gone
    last = json.load(open(out["batches"][-1], encoding="utf-8"))
    assert {e["op"] for e in last} == {"delete"} and len(last) == len(gone)
    assert c.send("\n".join(out["batches"]))
    # The next update takes the rest, and never what must stay.
    out = _view(c, "second")
    assert c.send("\n".join(out["batches"]))
    left = {n[:-5] for n in os.listdir(os.path.join(c.db, "work"))
            if (json.load(open(os.path.join(c.db, "work", n), encoding="utf-8"))["data"])}
    for keep in ("search~running~1", "tweak~msg-anna~fix~1", "draft~auto~1", "prep~iv-1",
                 "files~piece~1", "draft~whole~1"):
        assert keep in left, keep
    # What the page lists (its newest 60 by when asked) all stays, and the rest has gone.
    assert listed <= left and len(left) == len(listed), sorted(left - listed)


def _newest(c, n):
    got = {}
    for name in os.listdir(os.path.join(c.db, "work")):
        with open(os.path.join(c.db, "work", name), encoding="utf-8") as fh:
            got[name[:-5]] = json.load(fh)["data"]["asked_at"]
    return set(sorted(got, key=got.get, reverse=True)[:n])


def test_nothing_recent_still_going_or_asked_once_is_ever_taken_off():
    now = dt.datetime(2026, 12, 9, 8, tzinfo=dt.timezone.utc)
    db = {"work": {
        "a": {"data": _done("talk", 10), "version": 2},
        "b": {"data": dict(_done("talk", 90), status="queued"), "version": 2},
        "c": {"data": _done("talk", 90), "version": 2},
        "tweak~msg-anna~fix~1": {"data": _done("tweak", 90), "version": 2},
        "draft~auto~1": {"data": _done("draft", 90, args={"auto": True}), "version": 2},
        "prep~iv-1": {"data": _done("prep", 90, status="stopped"), "version": 2},
        "files~piece~1": {"data": _done("files", 90, part_of="draft~whole~1"), "version": 2},
        "draft~whole~1": {"data": dict(_done("draft", 90), status="needs_you"), "version": 2}}}
    import tempfile
    with tempfile.TemporaryDirectory() as out:
        got = page_db.prune_work(db, now, out, shown=0)
        sent = [e for b in got for e in json.load(open(b, encoding="utf-8"))]
    assert [e["doc_id"] for e in sent] == ["c"]
