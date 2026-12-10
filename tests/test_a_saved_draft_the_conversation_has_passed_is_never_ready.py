"""A saved draft the conversation has since passed is never offered as ready.

The maintainer's copy, 2026-12-09: the brief showed "draft ready" for a live recruiter with a
reply drafted in mid-November ("I'm speaking to my manager later today ... so we can get the
assessment booked"), though the assessment and the first round were done and the second was
booked since. Each day's pack wrote the draft again, and a pack's draft was judged against the
pack's own day, so it never grew old. Now a pack keeps the day the words were made and what of
theirs they knew; a message since, or a round held since (outcome.md), makes it one to write
again, and the same words on their card are set aside. Packs written before this are dated by
the first pack that holds the words. Invented people and employers.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]

import brief  # noqa: E402
import docpaths  # noqa: E402
import followup_drafts as F  # noqa: E402
import open_actions  # noqa: E402

CID = "kestrel_rook"
TODAY = "2026-12-09"
OLD_REPLY = ("Hi Ana, thanks for this. I'm speaking to my manager later today about the time "
             "off, so we can get the assessment booked. I'll come back to you by Friday.")


def _contact():
    return {"contact_id": CID, "name": "Ana Rook", "company": "Kestrel Mutual",
            "title": "Talent Acquisition Partner", "channel": "linkedin",
            "status": "replied_needs_response", "next_action": "", "next_action_due": "",
            "notes": ""}


def _t(date, direction, text):
    return {"contact_id": CID, "date": date, "direction": direction, "channel": "linkedin",
            "summary": "logged", "full_text": text}


ASKED = _t("2026-11-12", "in", "Hi Juno, thanks for applying. Could you do the online "
                               "assessment this week or next?")
INVITED = _t("2026-11-25", "in", "Hi Juno, great news: we'd like to invite you to a second "
                                 "round interview. Could you let me know your availability?")


def _legacy_pack(folder, day, text=OLD_REPLY):
    """A pack as written before packs said when a draft's words were made."""
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "followup_pack_%s.md" % day), "w", encoding="utf-8") as fh:
        fh.write("# Follow-ups, %s\n\n## Ana Rook, Kestrel Mutual\n"
                 "<!-- draft id=%s kind=reply source=written -->\n```text\n%s\n```\n"
                 % (day, CID, text))


def _drafts(threads, tracker=()):
    contacts = [_contact()]
    items = open_actions.due_items(contacts, threads, list(tracker), TODAY)
    got = F.drafts(items, contacts, threads, list(tracker), TODAY)
    return [i for i in got if i.get("contact_id") == CID]


def test_a_reply_written_before_their_newest_message_is_to_write_again(tmp_path, monkeypatch):
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    net = tmp_path / "documents" / "network"
    # Written on 14 November, then into every day's pack since, the newest two kept.
    _legacy_pack(str(net / "old"), "2026-11-14")
    _legacy_pack(str(net), "2026-12-07")
    _legacy_pack(str(net), "2026-12-08")
    assert F.earlier_drafts(TODAY)[CID]["made"] == "2026-11-14"
    # The card holds the same words, put there from the pack.
    card = tmp_path / "documents" / "network" / CID
    card.mkdir(parents=True)
    (card / "draft.md").write_text(OLD_REPLY + "\n", encoding="utf-8")
    [item] = _drafts([ASKED, INVITED])
    d = item["draft"]
    assert d["status"] == "write" and d.get("stale"), d
    assert "2026-11-14" in d["why"] and "their message of 2026-11-25" in d["why"], d["why"]
    line = brief._owed_line(item)["text"]
    assert "draft ready" not in line and line.endswith("reply to rewrite"), line
    F.keep_drafted([item])
    assert not (card / "draft.md").exists() and (card / "draft.older.md").exists()


def test_a_pack_keeps_the_day_its_words_were_made(tmp_path, monkeypatch):
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    contact = _contact()
    item = {"half": "contact", "kind": "reply", "contact_id": CID, "id": CID,
            "name": "Ana Rook (Kestrel Mutual)", "late": 2, "held": [], "quiet": False}
    item["draft"] = F._new("ready", kind="reply", text=OLD_REPLY, source="written")
    item["draft"]["knew"] = "2026-11-12:1"
    F.write_pack("2026-11-14", [item], [contact])
    # Reused the next day, it is written into that day's pack with the day it was made.
    again = F.draft(dict(item, text=""), {CID: contact}, {CID: [ASKED]}, (),
                    F.earlier_drafts("2026-11-15"), [], today="2026-11-15")
    assert again["source"] == "pack" and again["made"] == "2026-11-14", again
    F.write_pack("2026-11-15", [dict(item, draft=again)], [contact])
    got = F.earlier_drafts("2026-11-16")[CID]
    assert (got["day"], got["made"], got["knew"]) == ("2026-11-15", "2026-11-14", "2026-11-12:1")
    # A second message of theirs from the day it knew of, logged late, dated before the
    # words were made: still one it never saw.
    late = _t("2026-11-12", "in", "Hi Juno, one more thing: what is your notice period?")
    d = F.draft(dict(item, text=""), {CID: contact}, {CID: [ASKED, late]}, (), {CID: got}, [],
                today="2026-11-16")
    assert d["status"] == "write" and d.get("stale"), d
    assert "their message of 2026-11-12" in d["why"], d["why"]


def test_a_round_held_since_makes_it_one_to_write_again(tmp_path, monkeypatch):
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    net = tmp_path / "documents" / "network"
    _legacy_pack(str(net), "2026-12-08")
    tracker = [{"company": "Kestrel Mutual", "role": "Data Analyst", "status": "interview",
                "date": "2026-11-05", "notes": "", "cv_file": ""}]
    folder = docpaths.app_folder("Kestrel Mutual", "Data Analyst")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "outcome.md"), "w", encoding="utf-8") as fh:
        fh.write("# Outcome\n\n## Interview stages reached\n\n"
                 "- [x] Online assessment (done 2026-11-20)\n"
                 "- [x] Round 1 interview (done 2026-12-08, with Ana Rook)\n"
                 "- [ ] Round 2 interview (scheduled 2026-12-15)\n")
    # Nothing logged since the pack's day, but a round was held after the words were made.
    old = dict(F.earlier_drafts(TODAY)[CID], made="2026-12-01")
    d = F.draft({"half": "contact", "kind": "reply", "contact_id": CID, "held": [],
                 "quiet": False, "text": ""}, {CID: _contact()}, {CID: [ASKED]}, tracker,
                {CID: old}, [], today=TODAY)
    assert d["status"] == "write" and "the Round 1 interview on 2026-12-08" in d["why"], d
    # Made after the round: still the right draft.
    fresh = dict(old, made="2026-12-08")
    d = F.draft({"half": "contact", "kind": "reply", "contact_id": CID, "held": [],
                 "quiet": False, "text": ""}, {CID: _contact()}, {CID: [ASKED]}, tracker,
                {CID: fresh}, [], today=TODAY)
    assert d["source"] == "pack" and not d.get("stale"), d
