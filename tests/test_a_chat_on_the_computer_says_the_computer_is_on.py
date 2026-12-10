"""A chat on the person's computer that brings the page up to date says the computer is on.

The maintainer's cloud chat audit, 2026-12-09: the computer's heartbeat was written only by the
chats the app starts there for LinkedIn work, so while the person's own chats ran on that
computer for three weeks its check-in stayed old, and the page said it was not seen. Now every
page update made from the computer (app.py view, the last step of the app's start) marks it on
(`alive_at`), at most every ALIVE_EVERY_S, in a field of its own: what the heartbeat says of
LinkedIn is still judged by the check-in that looked. Every person, chat and computer here is
invented.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.join(ROOT, "tests")]

import app_model  # noqa: E402
import computer  # noqa: E402
from test_a_computer_chat_is_seen_to_its_end import NOW, T, _apply, _as  # noqa: E402

THREE_WEEKS = app_model.stamp(T - timedelta(days=22))


def _beat(seen: str, **kw) -> dict:
    name = computer.this_computer()
    fields = dict(computer.beat_fields(name, app_model.parse_time(seen), browser="shown",
                                       linkedin="in", version="9.9.9", task=False,
                                       system="darwin"), **kw)
    return {"chats": {computer.beat_id(name): {"data": fields, "version": 5}}, "work": {}}


def _writes(paths) -> list[dict]:
    out = []
    for p in paths:
        for e in json.load(open(p, encoding="utf-8")):
            body = json.load(open(e["file_path"], encoding="utf-8")) if e.get("file_path") \
                else e.get("data")
            out.append(dict(e, body=body))
    return out


def test_a_page_update_from_the_computer_marks_it_on(tmp_path, monkeypatch):
    _as(monkeypatch, "computer", tmp_path)
    db = _beat(THREE_WEEKS)
    assert computer.state(db, T)["state"] == "gone"
    assert any("not seen for a week" in ln for ln in computer.check(db, T))
    got = computer.alive(db, T, str(tmp_path / "a"))
    writes = _writes(got)
    assert len(writes) == 1 and writes[0]["op"] == "update" and writes[0]["if_version"] == 5
    assert writes[0]["doc_id"] == computer.beat_id(computer.this_computer())
    assert {k: v for k, v in writes[0]["body"].items() if k != "_v"} == {"alive_at": NOW}
    on = _apply(db, got)
    st = computer.state(on, T)
    assert st["state"] == "ready" and st["seen_at"] == THREE_WEEKS, st
    assert not any("not seen" in ln for ln in computer.check(on, T))
    # At most every ALIVE_EVERY_S, and only from the computer, about one they use for the
    # search: with no heartbeat yet, one is made (a computer whose only chat was its own read
    # as never seen, the maintainer's page, 2026-12-10), but never for a computer nobody said
    # is used for it.
    assert computer.alive(on, T + timedelta(minutes=5), str(tmp_path / "b")) == []
    import place
    monkeypatch.setattr(place, "place_record", lambda: {"works_on": "computer"})
    assert computer.alive({"chats": {}, "work": {}}, T, str(tmp_path / "c0")) == []   # unread
    (made,) = _writes(computer.alive({"chats": {}, "work": {}}, T, str(tmp_path / "c"),
                                     create=True))
    assert made["op"] == "set" and made["doc_id"] == computer.beat_id(computer.this_computer())
    assert made["body"]["alive_at"] == NOW and made["body"]["kind"] == "computer"
    monkeypatch.setattr(place, "place_record", lambda: {"works_on": "phone"})
    assert computer.alive({"chats": {}, "work": {}}, T, str(tmp_path / "c2"), create=True) == []
    _as(monkeypatch, "cloud", tmp_path)
    assert computer.alive(db, T, str(tmp_path / "d")) == []


def test_what_it_says_of_linkedin_is_still_the_check_in_that_looked(tmp_path, monkeypatch):
    _as(monkeypatch, "computer", tmp_path)
    old = app_model.stamp(T - timedelta(days=3))
    db = _beat(old, linkedin="out")
    on = _apply(db, computer.alive(db, T, str(tmp_path / "a")))
    assert computer.state(on, T)["state"] == "signed_out"


def test_the_apps_page_update_on_the_computer_sends_it(tmp_path):
    """The real page update (`app.py view`), run on the computer: once its batches are sent,
    the computer's heartbeat says it is on, and nothing else of it changed."""
    import test_one_chat_answers_the_page as one
    from test_a_page_from_4_2_moves_to_its_new_names import read
    c = one.Copy(tmp_path)
    try:
        c.page(current=True)
        did = computer.beat_id(computer.this_computer())
        old = dict(_beat("2026-10-03T18:00:00Z")["chats"][did]["data"], _v=5)
        os.makedirs(os.path.join(c.db, "beats"))
        with open(os.path.join(c.db, "beats", did + ".json"), "w", encoding="utf-8") as fh:
            json.dump({"data": old, "version": 5}, fh)
        d = read(c, os.path.join(c.root, "read"), ("screen", "meta", "addr", "work", "holds",
                                                   "beats"))
        out = json.loads(c.run("view", os.path.join(c.root, "out"), "--dump", d,
                               "--now", "2026-10-25T18:00:00Z", "--chat", "local-chat-1"))
        assert c.send("\n".join(out["batches"])), out
        got = json.load(open(os.path.join(c.db, "beats", did + ".json"), encoding="utf-8"))
        assert got["data"]["alive_at"] == "2026-10-25T18:00:00Z", got
        assert got["data"]["seen_at"] == old["seen_at"] and got["data"]["linkedin"] == "in"
    finally:
        sys.path.remove(c.root)
