"""A message the person approved is never shown as a shape to follow once it says what they
have since said never to say.

The brief before drafting put the approved notes first, "follow their shape". One approved in
October said the person "just moved" there; in November the person said never to say that.
The drafter copied the example, the draft check refused the note, and the chat rewrote it
again and again (the maintainer's copy, 2026-11-17). Every name, employer and message here is
invented.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "network")]

MOVED = ("Hi Ana, I saw your talk on stock cover at the Kestrel Mutual analytics day and "
         "just moved to Leeds from Manchester. Would you have 15 minutes?")
PLAIN = ("Hi Bo, your post on promotion lift stuck with me. I build demand forecasts and "
         "would value 15 minutes of your view.")


@pytest.fixture
def two_approved(tmp_path, monkeypatch):
    import learned
    import person
    d = tmp_path / "profile"
    shutil.copytree(os.path.join(ROOT, "profile.example"), d)
    monkeypatch.setenv(person.ENV, str(d))
    monkeypatch.setenv("LJS_STATE", str(tmp_path / "state"))
    monkeypatch.setenv("LJS_LEDGER", str(tmp_path / "ledger"))
    (tmp_path / "state").mkdir()
    person._modules.clear()
    person._data.clear()
    learned.approve("this one is good", MOVED, channel="connection", reader="peer",
                    today="2026-10-22")
    learned.approve("great", PLAIN, channel="connection", reader="peer", today="2026-10-20")
    yield learned
    person._modules.clear()
    person._data.clear()


def test_both_examples_are_shown_while_nothing_bans_them(two_approved):
    learned = two_approved
    assert [x["text"] for x in learned.approved_examples("connection", "peer")] == [MOVED, PLAIN]
    import reading
    assert reading.approved_notes() == [MOVED, PLAIN]


def test_an_example_saying_what_was_banned_later_is_left_out(two_approved):
    learned = two_approved
    learned.record("messages", "never say I just moved here",
                   "Never say the person just moved", never_say=["just moved here"],
                   today="2026-11-16")
    assert [x["text"] for x in learned.approved_examples("connection", "peer")] == [PLAIN]
    brief = learned.brief("messages", "connection", "peer")
    assert "promotion lift" in brief
    assert "just moved to Leeds" not in brief
    # The recipe the reading step repeats openings and closings from leaves it out too.
    import reading
    assert reading.approved_notes() == [PLAIN]
    # It is still kept: the person approved it, and only showing it is stopped.
    assert MOVED in [x["text"] for x in learned.approved()]


def test_the_brief_before_drafting_says_the_length_the_check_holds_to(two_approved):
    """Only the refusal said the limit: notes were refused at 310, 308 and 321 characters,
    and one took four tries (2026-11-17). The brief says it first."""
    learned = two_approved
    import compose
    import schema
    compose._limits_changed(schema.limits_now())
    plan = compose.KIND_LIMITS["connection"]["chars"]
    line = learned.length_line("connection", "peer")
    assert line.startswith(f"Length: a connection note runs to at most {plan} characters")
    assert "greeting and sign-off included" in line and "refuses" in line
    senior = learned.length_line("connection", "decision_maker")
    assert f"at most {compose.note_chars('brief')})" in senior
    assert "words" in learned.length_line("inmail")
    # A channel with no fixed length gets no line.
    assert learned.length_line("reply") == "" and learned.length_line(None) == ""
    import subprocess
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "learned.py"), "brief",
                          "messages", "--channel", "connection", "--reader", "peer"],
                         capture_output=True, encoding="utf-8", errors="replace", env=os.environ,
                         check=True).stdout
    assert out.splitlines()[0] == line
