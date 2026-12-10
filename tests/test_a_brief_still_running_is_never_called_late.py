"""A brief still running is never reported as a brief that did not come.

The brief asks for the calls it owes with the day (routines.calls(today=...)), and the mend
read a day as noon of it: past the two hours' grace of an 08:00 brief while that brief was
still running at 08:10, so every run of the maintainer's brief owed a look at the scheduled
tasks for "the brief due today has not come", 2 to 9 December 2026. Invented ids.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import routines  # noqa: E402


def test_a_brief_at_its_time_today_is_not_late():
    reg = {"setup": "chat_per_briefing", "timezone": "Europe/London", "routines": [{
        "key": "morning_brief", "name": routines.BRIEF_NAME, "trigger_id": "trig_EXAMPLEB",
        "cron": "CRON_TZ=Europe/London 0 8 * * *", "prompt_file": routines.BRIEF_FILE,
        "made": "2026-11-01"}]}
    running = dt.datetime(2026, 12, 9, 8, 10, tzinfo=dt.timezone.utc)
    assert routines.overdue(reg, running, {"2026-12-08"}) == ""
    noon = dt.datetime(2026, 12, 9, 12, 0, tzinfo=dt.timezone.utc)
    assert routines.overdue(reg, noon, {"2026-12-08"}) == "2026-12-09"


def test_today_is_read_on_the_real_clock(tmp_path, monkeypatch):
    path = tmp_path / "routines.json"
    path.write_text(json.dumps({"setup": "chat_per_briefing", "timezone": "Europe/London",
                                "routines": [{
        "key": "morning_brief", "name": routines.BRIEF_NAME, "trigger_id": "trig_EXAMPLEB",
        "cron": "CRON_TZ=Europe/London 0 8 * * *", "prompt_file": routines.BRIEF_FILE,
        "made": "2026-11-01", "chat": {"session_id": "session_EXAMPLEBRIEF", "own": True}}]}),
        encoding="utf-8")
    # The person's own day, as the brief passes it (brief.py: b["date"], person.today()):
    # the machine's day is another one where its clock is set far ahead (Everywhere's leg).
    today = routines.person_today()
    yesterday = (today - dt.timedelta(days=1)).isoformat()
    monkeypatch.setattr(routines, "_brief_days_on_file", lambda: {yesterday})
    seen = {}
    real = routines.overdue

    def spy(reg, now=None, days_on_file=None):
        seen["now"] = now
        return real(reg, now, days_on_file)
    monkeypatch.setattr(routines, "overdue", spy)
    routines.heal(str(path), today=today.isoformat())
    # The real clock, never noon: at 08:10 the 08:00 brief is not late.
    assert seen["now"] is None
    # Another day is still read at its noon.
    routines.heal(str(path), today=yesterday)
    assert seen["now"] is not None and seen["now"].hour == 12
