"""Two upgrades made for a backlog never run again as upgrades once it is cleared.

The maintainer's copy, 2026-12-09: "threads-gone-cold" and "seen-compacted" ran as profile
upgrades nearly every morning (commits on 12-05, 12-06 twice, 12-08 and 12-09), and one of
those runs rewrote seen_jobs.json by about 13,000 lines. Each judged by today what it was made
to do once: a conversation that went quiet since, or a record seen a month ago, came due every
day. That is everyday upkeep, which the follow-ups (state.write_follow_ups) and each search
(throttle.write_back) do themselves. Each upgrade now judges as on the day it came, so the
backlog it was made for is all it ever finds. Invented people and postings only.
"""
from __future__ import annotations

import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.join(ROOT, "tests")]

import pytest  # noqa: E402

import app_state  # noqa: E402
import profile_upgrades  # noqa: E402

TODAY = "2026-12-09"


@pytest.fixture
def copy(tmp_path, monkeypatch):
    st = app_state.small(str(tmp_path / "state"))
    pr = app_state.profile_copy(str(tmp_path / "profile"))
    for k, v in (("LJS_STATE", st), ("LJS_PROFILE", pr), ("LJS_COPY", "private"),
                 ("LJS_TODAY", TODAY)):
        monkeypatch.setenv(k, v)
    return st


def _append(path, rows):
    with open(path, encoding="utf-8", newline="") as fh:
        have = list(csv.DictReader(fh))
    cols = list(have[0].keys())
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(have + [dict.fromkeys(cols, "") | r for r in rows])


def _waiting_since(st, cid, day):
    _append(os.path.join(st, "network_contacts.csv"), [{
        "contact_id": cid, "name": "Ottilie Brack", "company": "Harrowgate Software",
        "company_key": "harrowgate software", "status": "awaiting_reply", "first_contacted": day,
        "route": "cold"}])
    _append(os.path.join(st, "network_threads.csv"), [{
        "contact_id": cid, "date": day, "direction": "outbound", "channel": "linkedin",
        "summary": "message", "full_text": "Hello"}])


def test_a_conversation_gone_quiet_since_the_upgrade_is_left_to_the_follow_ups(copy):
    # 106 days silent today, 77 on the upgrade's day: everyday upkeep, never an upgrade.
    _waiting_since(copy, "harrowgate_ottilie", "2026-08-25")
    assert profile_upgrades._gone_cold() == ""


def test_the_backlog_the_upgrade_was_made_for_is_still_found(copy):
    # Silent since June: past the 90 days on the upgrade's own day.
    _waiting_since(copy, "harrowgate_ottilie", "2026-06-01")
    assert profile_upgrades._gone_cold().startswith("1 conversation")


def _seen(st, entries):
    path = os.path.join(st, "job_scraper", "seen_jobs.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    data.setdefault("seen", {}).update(entries)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
    return path


def _records(n, day, **extra):
    """n postings a search only saw, last on `day`, as a search writes them in full."""
    return {f"https://www.linkedin.com/jobs/view/43{i:07d}": dict({
        "url": f"https://www.linkedin.com/jobs/view/43{i:07d}", "title": "Demand Planner",
        "company": "Oakmere Foods", "location": "Manchester, England, United Kingdom",
        "first_seen": day, "last_seen": day, "status": "surfaced", "fit": 62,
        "priority": 34.1}, **extra) for i in range(n)}


def test_records_a_search_kept_short_are_never_compacted_again_as_an_upgrade(copy):
    # A search on 1 November kept these as it keeps them (throttle.compact): in full while
    # they can be relisted. A month on they pass that window, which the next search handles.
    import throttle
    entries = _records(4000, "2026-11-01")
    throttle.compact(entries, "2026-11-01")
    path = _seen(copy, entries)
    assert os.path.getsize(path) >= profile_upgrades.SEEN_COMPACT_FROM
    before = open(path, encoding="utf-8").read()
    assert profile_upgrades._seen_compacted() == ""
    assert open(path, encoding="utf-8").read() == before


def test_a_file_grown_before_the_upgrade_is_still_found(copy):
    # Written before searches kept records short: every field and a sentence of reason.
    entries = _records(3000, "2026-10-01", status="skipped", portal="linkedin",
                       location_verdict="PASS", opportunity=55,
                       skip_reason="same-employer duplicate: a higher-ranked role at Oakmere "
                                   "Foods was surfaced, and one role per employer is shown")
    path = _seen(copy, entries)
    assert os.path.getsize(path) >= profile_upgrades.SEEN_COMPACT_FROM
    assert profile_upgrades._seen_compacted().startswith("your record of jobs already seen")
