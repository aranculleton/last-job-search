"""An invitation to the next round is not a resume asked for, and a no is not an offer.

The maintainer's copy, 2026-12-09: a recruiter's round 2 invitation, which names the role and
is signed with an address, was logged as `send_resume` ("a role is being discussed, and they
gave the way to email them"), so the brief listed "a resume owed ... (asked 2026-11-25)" and
counted it among what was owed. Only their words asking for the resume make one owed, and a
row an older reading logged that way is read again from its words, so the first run after
the update owes nothing for it.

The same day: "I won't be able to refer you, but good luck!" read as `referral_offered` at
0.92, and "No need to send your resume, just apply online" as `send_resume`, so the guidance
said to accept an offer nobody made and send a resume to someone who had said no. A cue with
a no in front of it ("won't be able to", "not able to", "no need to") is no offer and no ask.
Every person and employer is invented.
"""
from __future__ import annotations

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]

import reply  # noqa: E402
import state  # noqa: E402

CID = "kestrel_rook"
ROUND_TWO = ("Hi Juno,\n\nThanks for completing the assessment and for your time in round 1. "
             "I'm pleased to say we'd like to invite you to a second round interview for the "
             "Data Analyst role, a 60 minute panel with the head of data. Could you let me know "
             "your availability next week?\n\nKind regards,\nAna Rook\nTalent Acquisition, "
             "Kestrel Mutual\nana.rook@example.com")
INVITATIONS = (
    ROUND_TWO,
    "Hi Juno, we'd love to move you forward to the final stage for the Analyst position. "
    "Please send over your availability for next week. Thanks, Ana | ana.rook@example.com",
    "Hi Juno, the hiring manager would like to invite you to the next stage. I'll send through "
    "some background on the panel ahead of time. Are you free Thursday at 2pm? Ana",
)


@pytest.mark.parametrize("text", INVITATIONS)
def test_an_invitation_to_the_next_round_is_not_a_resume_ask(text):
    got = reply.classify(text)
    assert got["scenario"] != "send_resume", got
    assert not reply.asks_for_resume(text)


def test_an_invitation_that_asks_for_the_resume_in_words_still_does():
    text = ("Hi Juno, could you send me your updated CV ahead of the second round interview? "
            "Ana | ana.rook@example.com")
    assert reply.classify(text)["scenario"] == "send_resume"
    assert reply.asks_for_resume(text)
    assert reply.classify("Before we book the panel interview, could you share your "
                          "background with me?")["scenario"] == "send_resume"


def _book(scenario, text):
    contacts = [{"contact_id": CID, "name": "Ana Rook", "company": "Kestrel Mutual",
                 "title": "Talent Acquisition Partner", "status": "replied_needs_response",
                 "next_action": "", "next_action_due": "", "notes": ""}]
    threads = [{"contact_id": CID, "date": "2026-11-12", "direction": "out", "channel": "email",
                "scenario": "reply", "summary": "my availability",
                "full_text": "Hi Ana, Thursday works for the assessment."},
               {"contact_id": CID, "date": "2026-11-25", "direction": "in", "channel": "email",
                "scenario": scenario, "summary": "They replied (email)", "full_text": text}]
    return contacts, threads


def test_an_invitation_logged_as_a_resume_ask_owes_no_resume():
    # The backlog: the row an older reading logged as send_resume.
    contacts, threads = _book("send_resume", ROUND_TWO)
    assert state.resumes_owed(contacts, threads) == []
    import open_actions
    items = open_actions.due_items(contacts, threads, [], "2026-12-09")
    assert [i["kind"] for i in items if i.get("contact_id") == CID] == ["reply"], items
    assert not any("owed to" in (i.get("what") or "") for i in items), items
    # A real ask, logged the same way, is owed as before.
    contacts, threads = _book("send_resume", "Hi Juno, please send me your CV before Friday. Ana")
    assert [r["contact_id"] for r in state.resumes_owed(contacts, threads)] == [CID]


@pytest.mark.parametrize("text", (
    "I won't be able to refer you, but good luck!",
    "Unfortunately I'm not able to refer external candidates.",
    "I wouldn't be able to put you forward, sorry.",
    "I don't know anyone on that team, I'm afraid.",
))
def test_a_referral_said_with_a_no_is_not_an_offer(text):
    got = reply.classify(text)
    assert got["scenario"] != "referral_offered", got
    assert "referral_offered" not in [r["scenario"] for r in got["runners_up"]], got


@pytest.mark.parametrize("text", (
    "No need to send your resume, just apply online.",
    "Please don't send your CV over, the portal is the way in.",
))
def test_a_resume_said_with_a_no_is_not_asked_for(text):
    got = reply.classify(text)
    assert got["scenario"] != "send_resume", got
    assert not reply.asks_for_resume(text)


@pytest.mark.parametrize("text,scenario", (
    ("Happy to refer you, send me the link.", "referral_offered"),
    ("I can refer you once a role opens.", "referral_offered"),
    ("I'll put you forward for it.", "referral_offered"),
    ("I'd be happy to introduce you to Ana on the data team.", "referral_offered"),
    ("I can't refer you myself, but you should talk to Ana Rook on the data team.",
     "referral_offered"),
    ("Send me your resume and I'll pass it on.", "send_resume"),
    ("Not sure I can refer you, but send me your CV and I'll try.", "send_resume"),
))
def test_a_plain_offer_or_ask_is_still_read_as_one(text, scenario):
    assert reply.classify(text)["scenario"] == scenario, reply.classify(text)
