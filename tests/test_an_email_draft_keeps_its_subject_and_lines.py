"""An email drafted with `reply.py finish` keeps its subject and its line breaks end to end.

A person's page showed an email put on a contact's card by `finish` as one paragraph: the
subject and the breaks between greeting, paragraphs and sign-off were gone. The draft file,
the page's model and the page's Copy must all hold the email as written. Every person and
employer is invented (tests/app_state.py's search).
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_a_reply_takes_two_commands import JUNO, ROOT, batch, run, search  # noqa: E402,F401
from test_a_tick_on_the_page_is_applied_once import NOW  # noqa: E402

EMAIL = ("Subject: Following up on the analyst role\n\n"
         "Hi Juno,\n\n"
         "Thanks again for the time last week. The work your team does on lending risk is "
         "close to what I built at my last role.\n\n"
         "I have attached a short note on that project.\n\n"
         "Best,\nMorgan")


def _draft(s, cid):
    with open(os.path.join(s.state, "documents", "network", cid, "draft.md"),
              encoding="utf-8") as fh:
        return fh.read()


def _find(node, mid):
    if isinstance(node, dict):
        if node.get("id") == mid and "body" in node:
            return node
        node = list(node.values())
    if isinstance(node, list):
        for x in node:
            hit = _find(x, mid)
            if hit:
                return hit
    return None


def _model_message(s, cid):
    code, out = run(s, os.path.join(ROOT, "tools", "app.py"), "view",
                    os.path.join(str(s.tmp), "v"), "--dump", s.dump, "--now", NOW)
    assert code == 0, out
    got = json.loads(out)
    for b in got["batches"]:
        for e in batch(b):
            hit = _find(e.get("body"), f"msg-{cid}")
            if hit:
                return hit
    raise AssertionError("no message for the contact in the page's model")


def test_finish_keeps_an_emails_subject_and_paragraphs(search):  # noqa: F811
    code, out = run(search, "tools/network/reply.py", "finish", JUNO, "--draft-file", "-",
                    "--today", "2026-10-25", "--now", NOW, given=EMAIL + "\n")
    assert code == 0, out
    assert _draft(search, JUNO) == EMAIL + "\n"
    m = _model_message(search, JUNO)
    assert m["subject"] == "Following up on the analyst role"
    assert m["body"].startswith("Hi Juno,\n\nThanks again"), m["body"]
    assert m["body"].endswith("Best,\nMorgan"), m["body"]


FLAT = " ".join(EMAIL.split())


def test_finish_refuses_an_email_run_together_on_one_line(search):  # noqa: F811
    code, out = run(search, "tools/network/reply.py", "finish", JUNO, "--draft-file", "-",
                    "--today", "2026-10-25", "--now", NOW, given=FLAT + "\n")
    assert code == 1 and "REFUSED, nothing saved" in out and "one line" in out, out
    assert not os.path.exists(os.path.join(search.state, "documents", "network", JUNO,
                                           "draft.md"))
    # A short reply written on one line is no flattened email.
    code, out = run(search, "tools/network/reply.py", "finish", JUNO, "--draft-file", "-",
                    "--today", "2026-10-25", "--now", NOW,
                    given="Subject: Thursday\n\nHi Juno, Thursday at 2pm suits me well.\n")
    assert code == 0, out


def test_a_flattened_email_already_on_a_card_gets_its_lines_back(search):  # noqa: F811
    folder = os.path.join(search.state, "documents", "network", JUNO)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "draft.md"), "w", encoding="utf-8") as fh:
        fh.write(FLAT + "\n")
    code, out = run(search, "tools/network/state.py", "emails-unflattened", "--dry")
    assert code == 0 and out.strip() == "1", out
    code, out = run(search, "tools/network/state.py", "emails-unflattened", "--apply")
    assert code == 0, out
    got = _draft(search, JUNO)
    assert got.startswith("Subject: Following up on the analyst role\n\nHi Juno,\n\nThanks"), got
    assert got.endswith("project.\n\nBest,\nMorgan\n"), got
    m = _model_message(search, JUNO)
    assert m["subject"] == "Following up on the analyst role" and m["body"].startswith("Hi Juno,\n\n")
    # Once given back, there is nothing left to put right.
    code, out = run(search, "tools/network/state.py", "emails-unflattened", "--dry")
    assert out.strip() == "0", out


def test_a_note_on_one_line_is_left_as_it_is():
    sys.path.insert(0, os.path.join(ROOT, "tools", "network"))
    import state
    assert state.flattened_email("Hi Juno, Thursday at 2pm suits me. Best, Morgan") == ""
    assert state.flattened_email("Hi Juno, Thursday at 2pm suits me. Best, Morgan", email=True)
    assert state.unflattened_email("Thanks, that works for me.") == ""


def test_a_draft_written_on_one_line_is_saved_with_its_lines(search):  # noqa: F811
    # The upgrade put the file right, and the next morning's draft was written on one line
    # again, so it came back every day (issue 401): the one writer of a draft gives it back.
    code, out = run(search, "-c", "import sys; sys.path[:0] = ['tools', 'tools/network']; "
                    "import reading; reading.write_draft(sys.argv[1], sys.argv[2])", JUNO, FLAT)
    assert code == 0, out
    got = _draft(search, JUNO)
    assert "\n\nHi Juno,\n\n" in got and got.endswith("Best,\nMorgan\n"), got
    code, out = run(search, "tools/network/state.py", "emails-unflattened", "--dry")
    assert out.strip() == "0", out
