"""Someone the person closed never comes back as a second, open row from LinkedIn's download.

The maintainer's copy, 2026-12-09: a person closed (ruled out by the person's bar) was in the
download at another profile address, with letters after the name. The import of 2026-10-23
took them for someone new and made a second row, open, with their messages copied under it;
the brief put them first as a reply "34 days late", the brief linking the closed row and the
page's due list the new one. The download now finds the row by the name, folded the app's one
way, with the employer where both sides know it; a closed row stays closed; and a book that
already holds the two rows joins them with the closed one kept. Every person, employer and
address here is invented.
"""
from __future__ import annotations

import csv
import datetime
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "network")]

import export as E  # noqa: E402
import state  # noqa: E402

TODAY = datetime.date(2026, 12, 9)
ME = "https://www.linkedin.com/in/morgan-ellis-example"
OLD = "https://www.linkedin.com/in/example-juno-castellan"
NEW = "https://www.linkedin.com/in/example-juno-castellan-b"   # the same person, another address
CID = "larkspur_retail_castellan"
FIRST = "Hi Morgan, happy to help. Send me your CV and I'll pass it on to the team."
LATER = "No problem at all, book any slot on my calendar that suits you."


@pytest.fixture(autouse=True)
def _utc_clock(monkeypatch):
    monkeypatch.setattr(E, "HERE", datetime.timezone.utc)


def _row(cid, name, **kw):
    return {"contact_id": cid, "name": name, "company": "", "company_key": "", "title": "",
            "linkedin_url": "", "status": "awaiting_reply", "notes": "", "outcome": "",
            "next_action": "", "next_action_due": "", "first_contacted": "2026-09-10", **kw}


def _closed(**kw):
    return _row(CID, "Juno Castellan", **{"company": "Larkspur Retail", "linkedin_url": OLD,
                                          "status": "closed",
                                          "notes": "2026-10-13: ruled out by your bar", **kw})


def _msg(cid, day, direction, text, summary="logged"):
    return {"contact_id": cid, "date": day, "direction": direction, "channel": "message",
            "scenario": "", "summary": summary, "full_text": text, "subject": ""}


def _download(folder, name="Juno Castellan, PhD", url=NEW, connections=None):
    folder.mkdir(exist_ok=True)
    with open(folder / "messages.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["CONVERSATION ID", "FROM", "SENDER PROFILE URL", "TO",
                    "RECIPIENT PROFILE URLS", "DATE", "CONTENT"])
        w.writerow(["c1", "Morgan Ellis", ME, name, url, "2026-09-10 09:00:00 UTC",
                    "Hi Juno, I work in supply-chain analytics in Manchester. How is the "
                    "analytics team set up?"])
        w.writerow(["c1", name, url, "Morgan Ellis", ME, "2026-09-12 08:40:00 UTC", FIRST])
        w.writerow(["c1", name, url, "Morgan Ellis", ME, "2026-11-05 10:00:00 UTC", LATER])
    if connections:
        (folder / "Connections.csv").write_text(
            "First Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
            + "".join(r + "\n" for r in connections), encoding="utf-8")
    return str(folder)


def _owed(contacts, threads, cid):
    return [i for i in state.owed(contacts, threads, TODAY) if i["contact_id"] == cid]


def test_the_download_finds_a_closed_person_by_name_and_never_makes_them_owed(tmp_path):
    contacts = [_closed()]
    # Our note was logged in a chat with no words, so no message of the download is matched by
    # its words (match_more): only the name can find them.
    threads = [_msg(CID, "2026-09-10", "out", "", "First note sent")]
    plan = E.plan_history(contacts, threads, _download(tmp_path / "dl"))
    assert plan["unmatched"] == [], "listed as not in the contact book, to be added again"
    assert {r["contact_id"] for r in plan["add"]} == {CID}
    assert plan["joined"].get("name, closed") == 1, plan["joined"]
    E.apply_history(threads, plan, contacts)
    assert len(contacts) == 1
    # Their later message is on the closed row, and nothing is owed them: the close stands.
    assert state.effective_status(contacts[0], state.threads_for(threads, CID)) == "closed"
    assert _owed(contacts, threads, CID) == []


def test_the_same_name_at_the_same_employer_is_them_at_any_address(tmp_path):
    # Open, at Larkspur Retail; the download's connection is the same name there, at another
    # address, the employer written longer: the app's own folding makes them one employer.
    contacts = [_row(CID, "Juno Castellan", company="Larkspur Retail", linkedin_url=OLD)]
    threads = [_msg(CID, "2026-09-10", "out", "", "First note sent")]
    conn = [f"Juno,Castellan,{NEW},,Larkspur Retail Ltd,Analytics Lead,11 Sep 2026"]
    plan = E.plan_history(contacts, threads, _download(tmp_path / "dl", connections=conn))
    assert plan["unmatched"] == [] and {r["contact_id"] for r in plan["add"]} == {CID}
    assert plan["joined"].get("name and employer") == 1, plan["joined"]
    # At another employer, and open: someone else, as before.
    conn = [f"Juno,Castellan,{NEW},,Kestrel Mutual,Analyst,11 Sep 2026"]
    plan = E.plan_history(contacts, threads, _download(tmp_path / "other", connections=conn))
    assert [u["name"] for u in plan["unmatched"]] == ["Juno Castellan, PhD"]
    # Nor is a closed row joined by a name at an employer that is not its own.
    contacts = [_closed()]
    plan = E.plan_history(contacts, threads, _download(tmp_path / "third", connections=conn))
    assert [u["name"] for u in plan["unmatched"]] == ["Juno Castellan, PhD"]


def _two_rows(tmp_path, closed_row):
    """The book the 2026-10-23 import left: the closed row, and a second row for the same
    person at the download's address, the same messages logged under both."""
    second = "castellan_phd"
    contacts = [closed_row, _row(second, "Juno Castellan, PhD", linkedin_url=NEW,
                                 status="replied_needs_response",
                                 notes="2026-10-23: added from the LinkedIn export")]
    threads = []
    for cid in (CID, second):
        threads += [_msg(cid, "2026-09-12", "in", FIRST), _msg(cid, "2026-11-05", "in", LATER)]
    cp, tp = str(tmp_path / "network_contacts.csv"), str(tmp_path / "network_threads.csv")
    state.save_contacts(contacts, cp)
    state.save_threads(threads, tp)
    nothing = tmp_path / "linkedin"
    nothing.mkdir()
    return cp, tp, str(nothing), second


def test_a_book_holding_both_rows_joins_them_and_the_close_stands(tmp_path):
    cp, tp, src, second = _two_rows(tmp_path, _closed())
    # Before: the second row is owed a reply, first on the brief.
    contacts, threads = state.load_contacts(cp), state.load_threads(tp)
    assert [i["kind"] for i in _owed(contacts, threads, second)] == ["reply"]
    got = E.one_record(cp, tp, src=src, today=TODAY)
    assert got["joined"] == [(CID, [second])], got
    contacts, threads = state.load_contacts(cp), state.load_threads(tp)
    rows = {c["contact_id"]: c for c in contacts}
    assert rows[CID]["status"] == "closed"
    assert rows[second]["status"] == "closed" and rows[second]["outcome"] == f"duplicate of {CID}"
    # Undoable: the row says what it was.
    assert "replied_needs_response" in rows[second]["notes"]
    assert _owed(contacts, threads, CID) == [] and _owed(contacts, threads, second) == []
    # Run again, nothing more: the profile upgrade that runs it is no longer pending.
    assert E.one_record(cp, tp, dry=True, src=src, today=TODAY) == {"joined": [], "filled": []}


def test_a_row_a_chat_closed_as_a_copy_of_the_other_is_never_the_one_kept(tmp_path):
    # Closed as "duplicate record of" the live row in a chat's own words, which say nothing of
    # the person: the live conversation is kept, as before.
    copy = _closed(notes="2026-11-05: duplicate record of Juno Castellan (castellan_phd holds "
                         "the thread)")
    cp, tp, src, second = _two_rows(tmp_path, copy)
    got = E.one_record(cp, tp, src=src, today=TODAY)
    assert got["joined"] == [(second, [CID])], got
