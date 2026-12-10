"""The steps for saving say what tools/land.py does now, and agree with one another.

Audit E-7 and its review (2026-11-11): CLAUDE.md "Saving", RUNBOOK.md step 4 and the routines'
"Landing work" told every chat to run plain land.py in the background and then make four calls,
though land.py opens and merges its pull request itself where it can (and the background run's
end woke the chat, a turn of the whole history, about $0.43 in the brief). A chat saves with
--detach, which wakes nobody. The scheduled runs were left on the background run and "When it
wakes you", the costly wake --detach replaced, and the job chat's step said job chats might not
see CLAUDE.md, which loads in every chat (the maintainer's computer chat, 2026-12-09). Now a
scheduled run saves with --detach too, and the one exception, a big job's own chat, which
waits in the foreground because it says how its landing went or puts itself away next, is
said in one place, RUNBOOK.md step 4, and carried by its steps.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))


def _read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def _flat(*parts):
    return " ".join(_read(*parts).split())


def test_a_chat_saves_with_detach_and_the_steps_name_what_land_prints():
    core = _read("CLAUDE.md")
    saving = core.split("## Saving", 1)[1].split("\n## ", 1)[0]
    assert "tools/land.py --detach" in saving and "then the calls it prints" not in saving
    step4 = _read("RUNBOOK.md").split("2. **Finish by getting the work onto master.**", 1)[1]
    step4 = step4.split("\n## ", 1)[0]
    assert "land.py --detach" in step4 and "land: saved to master" in step4


def test_a_scheduled_run_saves_detached_and_nothing_wakes_it():
    common = _flat("automation", "prompts", "_common.md")
    landing = common.split("## Landing work", 1)[1].split(" ## ", 1)[0]
    brief = _flat("automation", "prompts", "morning_brief.md")
    land = brief.split("## 6. Land, after the message", 1)[1]
    for text in (landing, land):
        assert "python3 tools/land.py --detach --message" in text, text
        assert "When it wakes you" not in text and "in the background (Bash" not in text, text
    assert "Never `run_in_background` it" in landing and "its end wakes nobody" in landing
    assert "Nothing wakes you after it" in land


def test_the_one_exception_is_a_jobs_own_chat_said_once_and_carried_by_its_steps():
    import app
    step4 = _flat("RUNBOOK.md").split("2. **Finish by getting the work onto master.**", 1)[1]
    assert "Every chat lands this way, a scheduled run included." in step4
    assert "The one exception is a big job's own chat" in step4
    assert "a scheduled run that must see it end" not in step4
    said = " ".join(app.LAND_AND_WAIT.split())
    assert "the one exception to CLAUDE.md's --detach (RUNBOOK.md step 4" in said
    assert "python3 tools/land.py in the foreground (never --detach" in said
    # Nowhere does the code still say a job's chat may not see CLAUDE.md.
    assert "may never see CLAUDE.md" not in _read("tools", "app.py")
