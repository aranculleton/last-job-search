"""Every step that reads the page's screens says to follow a result's cursor.

On 2 December a read of the screens came back with 47 of 78 records and a next_cursor, and
only two of the read steps said to read on; the others stopped at the first part, and the
page was drawn from half of itself (the page chat's audit of the maintainer's copy,
2026-12-09).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import page_reads  # noqa: E402


def test_each_read_step_says_to_read_on_from_a_cursor():
    for name in ("NEED_SCREENS", "SCREENS_AGAIN", "LATE", "AGAIN"):
        assert page_reads.PAGED in getattr(page_reads, name), name


def test_the_view_steps_that_read_screens_say_it_too(tmp_path):
    import app
    said = app.no_screen(str(tmp_path), {"screen": {"x": {"data": {}, "version": 1}}})
    assert said == "" or page_reads.PAGED in said
    src = open(os.path.join(ROOT, "tools", "app.py"), encoding="utf-8").read()
    i = src.index("one for each, limit 1000, out_dir \\\"{a.dump}\\\"")
    assert "page_reads.PAGED" in src[i:i + 200]
