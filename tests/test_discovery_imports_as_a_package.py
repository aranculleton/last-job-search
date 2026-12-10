"""Discovery finds its sibling modules however it is imported.

`printed_date` imports `sources` by name, which only tools/network on the path finds: a chat
that imported discovery as `network.discovery` from tools/ stopped on "No module named
'sources'" in the middle of a triage (the maintainer's copy, 2026-12-09).
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_printed_date_runs_when_imported_as_network_discovery():
    code = ("import sys; sys.path[:] = [p for p in sys.path if not p.endswith('network')]\n"
            "from network import discovery as d\n"
            "print(d.printed_date({'found_via': 'press'}), d.printed_date({}))")
    r = subprocess.run([sys.executable, "-c", code], cwd=os.path.join(ROOT, "tools"),
                       capture_output=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONPATH=""))
    assert r.returncode == 0, r.stderr
    assert r.stdout.split()[-1] == "False"
