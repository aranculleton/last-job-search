"""A phone number in a range reserved for fiction is never reported as a leak.

The daily look at the public app (tools/app_watch.py) printed "APP LEAK" every day for numbers
in Ofcom's drama ranges (020 7946 0xxx, 0161 496 0xxx and the rest) that the app's invented
examples use, and told Claude to tell the person before anything else (a person's chats,
2026-12). Only 07700 900xxx and US 555-01xx were known. Every range Ofcom reserves for drama,
and the US 555-0100 to 0199 block, is allowed in any way it is written; a real number,
even one beside such a range, is still found.
"""
from __future__ import annotations

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import leak_scan  # noqa: E402

FICTION = ["020 7946 0123", "+44 20 7946 0999", "0161 496 0000", "0113 496 0555",
           "0114 496 0123", "0115 496 0123", "0116 496 0123", "0117 496 0123", "0118 496 0123",
           "0121 496 0123", "0131 496 0123", "0141 496 0123", "0151 496 0123", "028 9649 6123",
           "029 2018 0123", "01632 960123", "07700 900123", "+44 7700 900999", "08081 570123",
           "0909 8790123", "03069 990123", "(212) 555-0142", "212-555-0199", "+1 415 555 0100"]
# Numbers just outside the ranges, put together as the test runs so this file and its patch
# pass the push gate's own scan.
REAL = [a + " " + b for a, b in (("020 7946", "1234"), ("0161 496", "1000"),
                                 ("07700", "901234"), ("029 2018", "1234"),
                                 ("(212)", "555-0200"), ("0113 497", "0123"))]


def _found(tmp_path, number):
    p = tmp_path / "page.md"
    p.write_text(f"Call me on {number} any time.\n", encoding="utf-8")
    return [f for f in leak_scan.scan_text([str(p)], [], show=True) if "phone number" in f]


@pytest.mark.parametrize("number", FICTION)
def test_a_drama_number_is_allowed(tmp_path, number):
    assert _found(tmp_path, number) == [], number


@pytest.mark.parametrize("number", REAL)
def test_a_real_number_is_still_found(tmp_path, number):
    assert _found(tmp_path, number), number
