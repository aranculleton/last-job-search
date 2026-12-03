"""Pulling out of a process is one command, and nothing is left due afterwards.

Withdrawing took hand edits to the tracker's status, outcome.md's Status and notes, and the
recruiter's record so no follow-up came due (issue 371). `confirm.py withdraw <employer>
[--role]` does all of it: the tracker at withdrawn with a dated note, outcome.md resolved with
a dated line, and the people who were part of the process (the recruiter, whoever it was with)
left with nothing owed; anyone else there is left as they were and named. It refuses, writing
nothing, where it is not one open process. Every person and employer here is invented.
"""
from __future__ import annotations

import csv
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "network"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import app_state  # noqa: E402
import schema  # noqa: E402
import what_works  # noqa: E402

TODAY = "2026-10-25"
OUTCOME = os.path.join("documents", "applications", "thornbury_bank_risk_analyst_thornbury",
                       "outcome.md")


def _contact(cid, name, title, status, action, due):
    row = {c: "" for c in schema.CONTACT_COLUMNS}
    row.update(contact_id=cid, name=name, title=title, company="Thornbury Bank",
               company_key="thornbury", status=status, next_action=action,
               next_action_due=due, first_contacted="2026-10-01", channel="email")
    return row


@pytest.fixture()
def root(tmp_path):
    root = app_state.small(str(tmp_path / "s"))
    path = os.path.join(root, "network_contacts.csv")
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    rows += [_contact("thornbury_quill", "Avery Quill", "Talent Acquisition Partner",
                      "in_conversation", "Follow up on the panel date", "2026-10-24"),
             _contact("thornbury_marsh", "Rowan Marsh", "Data Engineer", "not_contacted",
                      "Send the first note", "2026-10-27")]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=schema.CONTACT_COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return root


def _run(root, *args):
    env = dict(os.environ, LJS_PROFILE=app_state.EXAMPLE, LJS_STATE=root, LJS_COPY="private")
    env.pop("CLAUDE_CODE_REMOTE", None)
    return subprocess.run([sys.executable, os.path.join(ROOT, "tools", "confirm.py"),
                           "withdraw", *args, "--today", TODAY], env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def _rows(root, name):
    with open(os.path.join(root, name), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_one_command_sets_the_tracker_the_record_and_leaves_nothing_due(root):
    got = _run(root, "Thornbury", "--why", "took another offer")
    assert got.returncode == 0, got.stdout + got.stderr
    row = next(r for r in _rows(root, "job_search_tracker.csv") if r["company"] == "Thornbury Bank")
    assert row["status"] == "withdrawn"
    assert f"{TODAY}: withdrew, took another offer" in row["notes"]
    with open(os.path.join(root, OUTCOME), encoding="utf-8") as fh:
        record = fh.read()
    assert what_works.outcome_status(record) == "withdrawn"
    assert f"**Date resolved:** {TODAY}" in record
    assert f"- {TODAY}: withdrew from the process: took another offer." in record
    book = {c["contact_id"]: c for c in _rows(root, "network_contacts.csv")}
    quill = book["thornbury_quill"]
    assert quill["next_action"].startswith(f"Nothing owed ({TODAY})")
    assert quill["next_action_due"] == ""
    # Someone else there, not part of this process, is left as they were and named.
    assert book["thornbury_marsh"]["next_action"] == "Send the first note"
    assert "Rowan Marsh" in got.stdout and "--contact" in got.stdout
    assert "Avery Quill: nothing owed now" in got.stdout
    assert "python3 tools/app.py view" in got.stdout
    # Nothing at the employer is due any more: not the application, not the recruiter.
    import state
    contacts = state.load_contacts(os.path.join(root, "network_contacts.csv"))
    threads = state.load_threads(os.path.join(root, "network_threads.csv"))
    owed = state.owed([c for c in contacts if c["contact_id"] == "thornbury_quill"], threads, TODAY)
    assert owed == []


def test_someone_named_is_closed_too(root):
    got = _run(root, "Thornbury", "--contact", "Rowan Marsh")
    assert got.returncode == 0, got.stdout
    book = {c["contact_id"]: c for c in _rows(root, "network_contacts.csv")}
    assert book["thornbury_marsh"]["next_action"].startswith("Nothing owed")


def test_it_refuses_and_writes_nothing_where_it_is_not_one_open_process(root):
    before = _rows(root, "job_search_tracker.csv")
    got = _run(root, "Nobody Such")
    assert got.returncode == 1 and "nothing changed" in got.stdout
    assert _run(root, "Thornbury").returncode == 0
    again = _run(root, "Thornbury")
    assert again.returncode == 1 and "nothing there is still open" in again.stdout
    assert len(_rows(root, "job_search_tracker.csv")) == len(before)


def test_chats_are_routed_to_it():
    for rel in ("RUNBOOK.md", os.path.join(".claude", "skills", "app", "chat.md"),
                os.path.join(".claude", "commands", "outcome.md")):
        with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
            assert "python3 tools/confirm.py withdraw" in fh.read(), rel
