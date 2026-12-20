"""Business days skip the person's public holidays, worked out by rule for any year.

From one person's repo: the 5-to-7-business-day follow-up counted Canada's Thanksgiving
(12 October 2026) as a working day. Holidays come from rules (Easter by the computus,
"the second Monday of October" by the calendar), by country and region, with a
profile list for anywhere the rules do not cover.
"""
from __future__ import annotations

import datetime as dt
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]

import holidays as H  # noqa: E402
import state  # noqa: E402

D = dt.date


def test_easter_and_the_nth_weekday_rules():
    assert [H.easter(y) for y in (2024, 2025, 2026, 2027)] == [
        D(2024, 3, 31), D(2025, 4, 20), D(2026, 4, 5), D(2027, 3, 28)]
    assert H.nth(2026, 10, 0, 2) == D(2026, 10, 12)          # second Monday of October
    assert H.nth(2026, 5, 0, -1) == D(2026, 5, 25)           # last Monday of May
    assert H.monday_before(D(2026, 5, 25)) == D(2026, 5, 18)  # Victoria Day


def test_a_province_a_nation_and_a_state_each_get_their_own_days():
    on = H.for_year(2026, "CA", "ON", ())
    assert {D(2026, 2, 16), D(2026, 5, 18), D(2026, 8, 3), D(2026, 10, 12)} <= set(on)
    assert D(2026, 12, 28) in on                              # Boxing Day, a Saturday, moved
    qc = H.for_year(2026, "CA", "QC", ())
    assert D(2026, 6, 24) in qc and D(2026, 2, 16) not in qc
    eng, sct = H.for_year(2026, "GB", "", ()), H.for_year(2026, "GB", "SCT", ())
    assert D(2026, 4, 6) in eng and D(2026, 4, 6) not in sct   # Easter Monday
    assert D(2026, 8, 31) in eng and D(2026, 8, 3) in sct      # Summer bank holiday
    us, tx, ma = (H.for_year(2026, "US", r, ()) for r in ("", "TX", "MA"))
    assert D(2026, 7, 3) in us                                # 4 July, a Saturday, on the Friday
    assert D(2026, 11, 27) in tx and D(2026, 11, 27) not in us
    assert D(2026, 4, 20) in ma                               # Patriots' Day
    assert H.for_year(2026, "ZZ", "", ()) == {}               # no rules: nothing invented


@pytest.mark.parametrize("country,location,region", [
    ("CA", "Toronto, ON, Canada", "ON"), ("CA", "Montréal, Québec", "QC"),
    ("GB", "Edinburgh, Scotland", "SCT"), ("GB", "Manchester, UK", ""),
    ("US", "Austin, TX", "TX"), ("US", "Seattle, Washington", "WA"),
    ("US", "Washington, D.C.", ""), ("US", "Remote", "")])
def test_the_region_is_read_from_where_they_live(country, location, region):
    assert H.region_from(country, location) == region


@pytest.fixture
def ontario(monkeypatch):
    H.for_year.cache_clear()
    monkeypatch.setattr(H, "_settings", lambda: ("CA", "ON", ("2026-10-13",)))
    yield
    H.for_year.cache_clear()


def test_business_days_skip_them(ontario):
    # Friday 9 October to Friday 16 October 2026: Thanksgiving (Monday) and the person's
    # own day off (Tuesday, PUBLIC_HOLIDAYS) are not working days.
    assert state.business_days_between(D(2026, 10, 9), D(2026, 10, 16)) == 3
    assert state.add_business_days(D(2026, 10, 9), 1) == D(2026, 10, 14)
    assert state.business_days_between(D(2026, 10, 16), D(2026, 10, 9)) == -3


def test_without_a_profile_weekends_alone_count(monkeypatch):
    H.for_year.cache_clear()
    monkeypatch.setattr(H, "_settings", lambda: ("", "", ()))
    assert state.business_days_between(D(2026, 10, 9), D(2026, 10, 16)) == 5
    H.for_year.cache_clear()


def test_a_day_kept_in_the_next_years_table_still_counts(monkeypatch):
    # New Year's Day 2022 was a Saturday; the US keeps it on Friday 31 December 2021, in
    # 2022's table. A range ending in December read only its own year and counted it as a
    # working day (networking audit, 2026-10-25).
    monkeypatch.setattr(H, "_settings", lambda: ("US", "", ()))
    assert dt.date(2021, 12, 31) in H.for_year(2022)
    assert state.business_days_between("2021-12-30", "2021-12-31") == 0
    assert state.business_days_between("2021-12-29", "2022-01-03") == 2
    assert state.add_business_days(dt.date(2021, 12, 30), 1) == dt.date(2022, 1, 3)


def test_is_holiday_stays_and_agrees_with_the_count(monkeypatch):
    # holidays.is_holiday is a public name, and a person's own tests (profile/tests) may use
    # one: it went on 2026-10-25 as unused, and a person's test that walks a span day by day
    # with it, to check the business-day count, failed on the name. It is back, reading the
    # next year's table the way the count does, so a day kept there counts as a holiday.
    monkeypatch.setattr(H, "_settings", lambda: ("US", "", ()))
    H.for_year.cache_clear()
    assert H.is_holiday(D(2021, 12, 31))                     # New Year's Day 2022, observed
    assert H.is_holiday(D(2022, 7, 4)) and not H.is_holiday(D(2022, 7, 5))
    start, end = D(2021, 1, 1), D(2022, 12, 31)
    walked = sum(1 for n in range(1, (end - start).days + 1)
                 if (start + dt.timedelta(days=n)).weekday() < 5
                 and not H.is_holiday(start + dt.timedelta(days=n)))
    assert state.business_days_between(start, end) == walked
    H.for_year.cache_clear()


def test_new_zealand_keeps_matariki_on_the_day_its_law_sets():
    # Matariki is a public holiday in New Zealand since 2022, set by a schedule of dates:
    # missing here, a follow-up counted it as a working day.
    got = H.for_year(2026, "NZ", "", ())
    assert got.get(dt.date(2026, 7, 10)) == "Matariki"
    assert H.for_year(2030, "NZ", "", ()).get(dt.date(2030, 6, 21)) == "Matariki"
    assert all(dt.date(y, *md).weekday() == 4 for y, md in H.MATARIKI.items())
