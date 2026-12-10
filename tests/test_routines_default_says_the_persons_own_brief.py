"""`routines.py default` says the person's own brief, never the app's first-made one.

The maintainer's copy, 2026-12-09: `python3 tools/routines.py default` printed "Every day at
7:38, Toronto time" for a person whose brief comes at 8:00 London time. 7:38 is the time the
app first makes a brief at, and Toronto the profile's home: neither was their setting. Where a
brief is recorded it is said as it is; where none is, the first-made one, as before. The
profile is the example person's copy, moved to an invented home.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]

import app_state  # noqa: E402


def _profile(tmp_path, brief_cron=None):
    profile = app_state.profile_copy(str(tmp_path / "profile"))
    net = os.path.join(profile, "networking.py")
    with open(net, encoding="utf-8") as fh:
        text = fh.read()
    text = re.sub(r'(?m)^HOME_CITY = .*$', 'HOME_CITY = "Toronto"', text)
    text = re.sub(r'(?m)^TIMEZONE = .*$', 'TIMEZONE = "Eastern (America/Toronto)"', text)
    with open(net, "w", encoding="utf-8") as fh:
        fh.write(text)
    reg = os.path.join(profile, "routines.json")
    if brief_cron is None:
        os.remove(reg)
    else:
        with open(reg, encoding="utf-8") as fh:
            got = json.load(fh)
        got.pop("_about", None)
        for r in got["routines"]:
            if r["key"] == "morning_brief":
                r["cron"] = brief_cron
        with open(reg, "w", encoding="utf-8") as fh:
            json.dump(got, fh)
    return profile


def _default(profile):
    env = dict(os.environ, LJS_PROFILE=profile, LJS_STATE=os.path.dirname(profile),
               LJS_COPY="private")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "routines.py"), "default"],
                       env=env, capture_output=True, encoding="utf-8", timeout=60, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    return json.loads(r.stdout)


def test_a_recorded_brief_is_said_as_it_is_set(tmp_path):
    got = _default(_profile(tmp_path, "CRON_TZ=Europe/London 0 8 * * *"))
    assert got["say"] == "Your brief comes every day at 8:00, London time.", got
    assert got["cron"] == "CRON_TZ=Europe/London 0 8 * * *" and got["own"] is True
    assert "7:38" not in json.dumps(got) and "Toronto" not in json.dumps(got)


def test_with_no_brief_recorded_it_is_the_first_made_one_in_their_own_zone(tmp_path):
    got = _default(_profile(tmp_path))
    assert got["zone"] == "America/Toronto" and "7:38" in got["say"] and not got.get("own")
