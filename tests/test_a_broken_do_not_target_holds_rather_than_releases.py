"""A do_not_target.json that is there but cannot be read holds, never releases.

It was read as no file at all, so a half-written or hand-broken file silently turned off
every employer it held back, in the throttle and in the prefilter alike. Now a missing (or
empty) file holds nobody, and a broken one stops the run with one plain line naming it, as a
file a merge left markers in does. Invented employers throughout.
"""
from __future__ import annotations

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import csv_store  # noqa: E402
import prefilter  # noqa: E402
import throttle  # noqa: E402


def test_a_missing_or_empty_file_holds_nobody(tmp_path):
    assert throttle.load_do_not_target(str(tmp_path / "none.json"), today="2026-12-01") == {}
    empty = tmp_path / "empty.json"
    empty.write_text("\n", encoding="utf-8")
    assert throttle.load_do_not_target(str(empty), today="2026-12-01") == {}


def test_a_broken_file_is_named_and_stops_the_read(tmp_path):
    broken = tmp_path / "do_not_target.json"
    broken.write_text('{"companies": {"Fernhill Freight": {"review_after": "2099-01-01"',
                      encoding="utf-8")
    with pytest.raises(csv_store.Conflicted) as got:
        throttle.load_do_not_target(str(broken), today="2026-12-01")
    assert "do_not_target.json" in str(got.value)
    with pytest.raises(csv_store.Conflicted):
        throttle.expired_do_not_target(str(broken), today="2026-12-01")


def test_the_prefilter_refuses_rather_than_lets_every_employer_through(tmp_path):
    broken = tmp_path / "do_not_target.json"
    broken.write_text("[1, 2", encoding="utf-8")
    contacts = tmp_path / "contacts.csv"
    contacts.write_text("contact_id,name,company,status\n", encoding="utf-8")
    with pytest.raises(csv_store.Conflicted):
        prefilter.already_ruled_out(str(tmp_path / "seen.json"), contacts=str(contacts),
                                    do_not_target=str(broken))
