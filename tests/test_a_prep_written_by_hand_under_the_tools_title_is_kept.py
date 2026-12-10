"""A prep written by hand is never rebuilt over, even under the tool's own title.

The page chat's audit of the maintainer's copy, 2026-12-09, the root of the damage to a prep
on 2 December: the page (`hand_written`) called a prep with no build record and no stages mark
written by hand, while the rebuild's guard (`merge_living`, the only one `_rebuild` asked)
looked only at its title. A prep written by hand that began "# Interview prep: <role> at
<employer>" was rebuilt over: its sections laid out again and its own lines folded into Notes.
Both now ask one question (`hand_built`), and the rebuild asks it before anything is built.

Every person and employer here is invented; the candidate is the example person.
"""
from __future__ import annotations

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.dirname(os.path.abspath(__file__))]

import interview_pack as P  # noqa: E402
from test_interview_pack import COMPANY, ROLE, TODAY, _ctx, app  # noqa: E402,F401

# Written by hand, under the tool's own title, with no stages mark and no build record.
TITLED = """# Interview prep: %s at %s

Round 2: case study and behavioural, in person, with Ana Rook and Kit Marden.

## On one screen

**What they are assessing:** how you structure an unfamiliar operations problem out loud.

## Your answers

### How would you cut late deliveries at one depot?

I'd start by splitting late deliveries by cause, because the fix for a loading delay is not
the fix for a routing one.

## My own notes

Ask about the depot visit.
""" % (ROLE, COMPANY)


def _doc(folder):
    with open(os.path.join(folder, P.LIVING), encoding="utf-8") as fh:
        return fh.read()


def test_a_titled_prep_with_no_mark_and_no_record_is_left_as_it_is(app, capsys):  # noqa: F811
    path = os.path.join(app, P.LIVING)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(TITLED)
    assert not os.path.exists(P.built_path(app))
    # The page and the builder give one answer.
    assert P.hand_written(app) and P.hand_built(TITLED)
    with pytest.raises(P.WouldLose) as got:
        P.write_pack(_ctx())
    assert "written by hand" in str(got.value) and "nothing was written" in str(got.value)
    assert _doc(app) == TITLED and not os.path.exists(P.built_path(app))
    # The merge on its own refuses it too, and so does the command.
    with pytest.raises(P.WouldLose):
        P.merge_living(TITLED, P.pack_markdown(_ctx()), None)
    capsys.readouterr()
    assert P.main(["pack", COMPANY, "--today", TODAY, "--write"]) == 1
    assert "written by hand" in capsys.readouterr().err and _doc(app) == TITLED


def test_the_tools_own_prep_is_still_rebuilt(app):  # noqa: F811
    path = P.write_pack(_ctx())
    built = _doc(app)
    assert not P.hand_written(app) and not P.hand_built(built, P.built_record(app)["generated"])
    # Built before there was a record, it carries the tool's title and stages mark: rebuilt.
    os.remove(P.built_path(app))
    assert not P.hand_built(built)
    assert P.write_pack(_ctx()) == path
