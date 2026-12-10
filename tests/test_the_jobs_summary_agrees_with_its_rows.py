"""Jobs' one line agrees with the rows under it.

The maintainer's copy, 2026-12-09: screen/jobs said "0 roles from the last search to look at"
over twelve rows, ten of them with drafts ready. Every role was decided, so none was left to
look at, and the line said nothing of what each had become. It now says where they stand,
counted from the rows themselves. Every employer here is invented.
"""
from __future__ import annotations

import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import app_model  # noqa: E402
from test_a_tick_on_the_page_is_applied_once import Search  # noqa: E402
from test_jobs_and_drafts_say_what_is_true import _json, _row  # noqa: E402

FIRMS = (("Brindle Hart Logistics", "Demand Planning Analyst", "drafted"),
         ("Fernhill Freight", "Logistics Analyst", "drafted"),
         ("Ottergate Foods", "Supply Analyst", "applied"))


def _search(tmp_path, decided=True):
    s = Search(str(tmp_path))
    st = s.state
    _json(os.path.join(st, "documents", "rounds", "r9.json"),
          [_row(i, company, role) for i, (company, role, _) in enumerate(FIRMS, 1)])
    tracker = os.path.join(st, "job_search_tracker.csv")
    with open(tracker, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    columns = list(rows[0].keys())
    for i, (company, role, status) in enumerate(FIRMS if decided else (), 1):
        rows.append(dict.fromkeys(columns, "") | {
            "date": "2026-10-25", "company": company, "role": role, "status": status,
            "fit_rating": "80", "source": f"https://jobs.example/{company.split()[0].lower()}/{i}",
            "cv_file": f"documents/applications/x{i}/resume.pdf",
            **({"applied_on": "2026-10-25"} if status == "applied" else {})})
    with open(tracker, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)
    return s.model()["jobs"]


def test_a_search_whose_every_role_is_decided_says_where_each_stands(tmp_path):
    jobs = _search(tmp_path)
    mine = [r for r in jobs["rows"] if r["company"] in {f for f, _, _ in FIRMS}]
    assert len(mine) == 3 and not [r for r in jobs["rows"] if app_model.to_look_at(r)], \
        [(r["company"], r["status"]) for r in jobs["rows"]]
    said = jobs["summary"]
    assert not said.startswith("0 roles"), said
    ready = sum(1 for r in jobs["rows"] if r["status"] == "ready")
    applied = sum(1 for r in jobs["rows"] if r["status"] == "applied")
    assert ready == 2 and applied == 1
    assert said.startswith("Nothing from the last search is left to look at.")
    assert f"Of the {len(jobs['rows'])} roles here, 2 have a draft ready and 1 has been applied " \
           f"for." in said, said


def test_a_search_with_roles_to_look_at_counts_them_as_before(tmp_path):
    jobs = _search(tmp_path, decided=False)
    look = [r for r in jobs["rows"] if app_model.to_look_at(r)]
    assert look and jobs["summary"].startswith(f"{len(look)} roles from the last search to look at")
