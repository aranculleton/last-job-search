"""The public app is checked for the maintainer's names from the maintainer's own repo.

CI could check names only through a secret someone rebuilt and pasted in by hand, and it
fell behind. tools/app_watch.py needs neither: in the repo whose owner is the app's, every
sync scans what is new in the app (each unmerged branch's files, commit messages, pull
request text) against the denylist built from that repo. Elsewhere it does nothing.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import app_watch  # noqa: E402
import build_app  # noqa: E402


def _git(cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), "-c", "user.name=t", "-c",
                           "user.email=t@example.com", *a], check=True, capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout


def _setup(tmp_path, monkeypatch, body="All fine here.\n"):
    app = tmp_path / "example-owner" / "app"
    app.mkdir(parents=True)
    _git(app, "init", "-q", "-b", "master")
    (app / "README.md").write_text(body)
    _git(app, "add", "-A")
    _git(app, "commit", "-qm", "Merge pull request #7 from example-owner/topic")
    mine = tmp_path / "mine"
    (mine / "profile").mkdir(parents=True)
    _git(mine, "init", "-q")
    _git(mine, "remote", "add", "origin", str(tmp_path / "example-owner" / "my-search"))
    monkeypatch.setenv("LJS_APP_URL", str(app))
    monkeypatch.setattr(app_watch, "ROOT", str(mine))
    monkeypatch.setattr(build_app, "recorded", lambda: {"Zorblax Quux": None})
    monkeypatch.setattr(app_watch, "_pull_requests", lambda since: ([], ""))
    return app, mine


def test_only_the_maintainers_repo_is_checked(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch)
    assert app_watch.is_maintainers()
    monkeypatch.setenv("LJS_APP_URL", "https://github.com/someone-else/last-job-search")
    assert not app_watch.is_maintainers()
    assert app_watch.main([]) == 0                      # says nothing, does nothing


def test_a_name_in_the_app_is_found_and_said_first(tmp_path, monkeypatch, capsys):
    app, _ = _setup(tmp_path, monkeypatch, "Thanks to Zorblax Quux for the idea.\n")
    assert app_watch.main([]) == 1
    out = capsys.readouterr().out
    assert out.startswith("APP LEAK: 1 match(es) in the public app's files, all of them 'Zorblax Quux'.")
    assert "change nothing in the app without them" in out
    assert "README.md" not in out and "app_watch.py --all" in out
    # --all is where every match is, with where it is.
    assert app_watch.main(["--all"]) == 1
    assert "README.md:1" in capsys.readouterr().out


def test_many_matches_of_one_entry_are_one_line_and_all_listed_with_all(tmp_path, monkeypatch,
                                                                        capsys):
    body = "".join(f"line {n}: thanks Zorblax Quux\n" for n in range(64))
    _setup(tmp_path, monkeypatch, body)
    assert app_watch.main([]) == 1
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("APP LEAK: 64 match(es) in the public app's files, all of "
                             "them 'Zorblax Quux'.")
    assert len(out) == 2                    # the line for the person, and where the rest is
    assert app_watch.main(["--all"]) == 1
    listed = [ln for ln in capsys.readouterr().out.splitlines() if ln.startswith("  - ")]
    assert len(listed) == 64                # every one, where it stopped at forty


def test_the_headline_counts_each_entry():
    found = (["README.md:%d: denylist entry 3 (Hi Wren)" % n for n in range(3)]
             + ["NOTES.md:1: email address someone@example.org",
                "docs/a.md:2: personal path (tools/personal_paths.py)"])
    line = app_watch.headline(found)
    assert line.startswith("5 matches in the public app's files, of 3 entries: 'Hi Wren' (3)")
    assert "email address someone@example.org (1)" in line
    mixed = app_watch.headline(["branch master: README.md:1: denylist entry 1 (Hi Wren)",
                                "commit 0123456789ab message: messages:1: denylist entry 1 "
                                "(Hi Wren)"])
    assert mixed == ("2 match(es) in the public app (1 in files, 1 in commit messages), all of "
                     "them 'Hi Wren'")


def test_clean_says_so_once_and_the_next_look_reads_only_what_is_new(tmp_path, monkeypatch, capsys):
    app, _ = _setup(tmp_path, monkeypatch)
    assert app_watch.main([]) == 0
    assert capsys.readouterr().out.startswith("App watch: clean (1 branch(es), 1 new file")
    assert app_watch.main([]) == 0
    assert "0 new file version(s), 0 commit message(s)" in capsys.readouterr().out
    # A commit message with a name in it is found, the owner in a merge line never is.
    (app / "NOTES.md").write_text("x\n")
    _git(app, "add", "-A")
    _git(app, "commit", "-qm", "Thanks Zorblax Quux")
    assert app_watch.main([]) == 1
    assert "commit messages" in capsys.readouterr().out


def test_a_word_the_app_had_before_it_was_recorded_is_not_a_leak(tmp_path, monkeypatch, capsys):
    """An employer whose name is an ordinary word in the app ("Batch-Zorblax") is the
    app's word when the app used it before this repo recorded the employer, and a leak
    when the app took it up afterwards (2026-10-24)."""
    import calendar
    import time
    for v in ("GIT_COMMITTER_DATE", "GIT_AUTHOR_DATE"):
        monkeypatch.setenv(v, "2026-01-10T12:00:00Z")
    _setup(tmp_path, monkeypatch, "Batch-Zorblax the postings.\n")
    later = calendar.timegm(time.strptime("2026-02-01", "%Y-%m-%d"))
    monkeypatch.setattr(build_app, "recorded", lambda: {"=Zorblax": float(later)})
    assert app_watch.main([]) == 0
    assert "1 set aside, carried by the app before this repo recorded them" in \
        capsys.readouterr().out
    earlier = calendar.timegm(time.strptime("2025-12-01", "%Y-%m-%d"))
    monkeypatch.setattr(build_app, "recorded", lambda: {"=Zorblax": float(earlier)})
    assert app_watch.main(["--all"]) == 1
    assert capsys.readouterr().out.startswith("APP LEAK: 1 match(es) in the public app's files")


def test_a_copy_set_up_as_the_example_person_is_not_a_leak(tmp_path, monkeypatch, capsys):
    """A copy whose profile is the app's invented example person, made to try the app,
    reported that person's name in the app as a leak (2026-10-25). The example is the
    app's own; anyone else's name in the app is still found."""
    import json
    _setup(tmp_path, monkeypatch, "Thanks to Zorblax Quux and Morgan Ellis.\n")
    _, mine = tmp_path / "example-owner" / "app", tmp_path / "mine"
    (mine / "profile.example").mkdir()
    for folder in ("profile.example", "profile"):
        (mine / folder / "person.json").write_text(
            json.dumps({"identity": {"name": "Morgan Ellis"}}), encoding="utf-8")
    monkeypatch.setattr(build_app, "recorded",
                        lambda: {"Morgan Ellis": None, "Zorblax Quux": None})
    assert app_watch.main(["--all"]) == 1
    out = capsys.readouterr().out
    assert "'Zorblax Quux'" in out and "Morgan Ellis" not in out.split("\n")[0]
    (mine / "profile" / "person.json").write_text(
        json.dumps({"identity": {"name": "Corwin Haldane"}}), encoding="utf-8")
    assert app_watch.main(["--all"]) == 1
    assert "2 matches" in capsys.readouterr().out


def test_an_entry_holding_a_line_break_shifts_no_other_entry(tmp_path, monkeypatch, capsys):
    """Written to a file and read back, a tracker cell with a line break took two numbers,
    and the real leak after it was judged as its neighbour, an ordinary word the app had
    always used, and dropped."""
    import calendar
    import time
    for v in ("GIT_COMMITTER_DATE", "GIT_AUTHOR_DATE"):
        monkeypatch.setenv(v, "2026-01-10T12:00:00Z")
    _setup(tmp_path, monkeypatch, "Batch-Zorblax the postings.\nQuillhaven replied.\n")
    feb = float(calendar.timegm(time.strptime("2026-02-01", "%Y-%m-%d")))
    monkeypatch.setattr(build_app, "recorded", lambda: {
        "=Northgate\nHoldings": feb, "=Zorblax": feb, "=Quillhaven": None})
    assert app_watch.main(["--all"]) == 1
    out = capsys.readouterr().out
    assert out.startswith("APP LEAK: 1 match(es) in the public app's files, all of them ")
    assert "README.md:2: denylist entry 3 (Quillhaven)" in out and "Zorblax" not in out


def test_a_pull_request_description_is_checked(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(app_watch, "_pull_requests", lambda since: (
        [{"number": 9, "title": "Fix", "body": "Found by Zorblax Quux", "updated_at": "2026-10-19"}], ""))
    findings, _ = app_watch.watch()
    assert findings == ["pull request #9: denylist entry 1 (Zorblax Quux)"]


def _pages(monkeypatch, prs):
    """GitHub's pull request list, newest update first, a page at a time."""
    import io
    import json
    import urllib.parse
    asked = []

    def urlopen(req, timeout=15):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(req.full_url).query)
        page, per = int(q["page"][0]), int(q["per_page"][0])
        asked.append(page)
        return io.BytesIO(json.dumps(prs[(page - 1) * per:page * per]).encode())
    monkeypatch.setattr(app_watch.urllib.request, "urlopen", urlopen)
    return asked


def _prs(n):
    return [{"number": i, "title": "t", "body": "b",
             "updated_at": f"2026-10-{1 + i // 10:02d}T00:00:{i % 60:02d}Z"}
            for i in range(n, 0, -1)]


def test_every_pull_request_is_read_not_only_the_newest_fifty(monkeypatch):
    # One page of fifty was read, so --all checked fifty and called it everything.
    asked = _pages(monkeypatch, _prs(230))
    got, unread = app_watch._pull_requests("")
    assert (len(got), unread, asked) == (230, "", [1, 2, 3, 4, 5])


def test_a_look_reads_back_only_to_the_last_one_it_read(monkeypatch):
    prs = _prs(230)
    asked = _pages(monkeypatch, prs)
    since = prs[149]["updated_at"]                     # 150 changed since the last look
    got, unread = app_watch._pull_requests(since)
    assert (len(got), unread, asked) == (149, "", [1, 2, 3])


def test_a_page_that_cannot_be_read_moves_no_mark(monkeypatch):
    def down(req, timeout=15):
        raise OSError("unreachable")
    monkeypatch.setattr(app_watch.urllib.request, "urlopen", down)
    assert app_watch._pull_requests("") == ([], "pull request text not checked (OSError)")


def test_the_sync_runs_it_after_every_successful_sync_and_look(sync_steps, monkeypatch):
    # Run the sync and read what it did, rather than search its source for the call. Where
    # updates wait for the person's word the day's run is a look, and it runs the watch
    # too: the maintainer's names are checked every day whether or not an update is taken.
    import sync_app
    rc, steps = sync_steps()
    assert rc == 0 and "look" not in steps
    assert steps.index("sync") < steps.index("_record_check") < steps.index("app_watch")
    monkeypatch.setattr(sync_app, "updates", lambda: "when_asked")
    rc, steps = sync_steps()
    assert rc == 0 and "sync" not in steps
    assert steps.index("look") < steps.index("_record_check") < steps.index("app_watch")
    rc, steps = sync_steps("--update")
    assert rc == 0 and "look" not in steps
    assert steps.index("sync") < steps.index("_record_check") < steps.index("app_watch")
    rc, steps = sync_steps(sync_rc=1)
    assert rc == 1 and "app_watch" not in steps and "_record_check" not in steps


def test_a_leak_is_reported_on_every_look_until_it_is_gone(tmp_path, monkeypatch, capsys):
    """Every blob, commit and pull request scanned was marked read, findings or not, so the
    next sync said "App watch: clean" while the name was still public (found 2026-10-25).
    One missed morning and the daily check reassured from then on."""
    app, _ = _setup(tmp_path, monkeypatch)
    _git(app, "switch", "-q", "-c", "leaky")
    (app / "docs_note.md").write_text("Thanks to Zorblax Quux.\n")
    _git(app, "add", "-A")
    _git(app, "commit", "-qm", "A note from Zorblax Quux")
    pr = {"number": 4, "title": "Fix", "body": "Found by Zorblax Quux",
          "updated_at": "2026-10-19T00:00:00Z"}
    asked = []

    def prs(since):
        asked.append(since)
        return ([pr] if pr["updated_at"] > since else []), ""
    monkeypatch.setattr(app_watch, "_pull_requests", prs)
    for _look in range(3):
        assert app_watch.main([]) == 1
        out = capsys.readouterr().out
        assert out.startswith("APP LEAK: 3 match(es) in the public app (1 in files, "
                              "1 in commit messages, 1 in pull request text)"), out
    # The branch is deleted and the pull request edited: clean, and the marks move on.
    _git(app, "switch", "-q", "master")
    _git(app, "branch", "-q", "-D", "leaky")
    pr.update(body="Found by a reader", updated_at="2026-10-20T00:00:00Z")
    assert app_watch.main([]) == 0
    assert capsys.readouterr().out.startswith("App watch: clean")
    assert app_watch.main([]) == 0
    assert asked[-1] == "2026-10-20T00:00:00Z"


def test_a_grown_list_reads_old_files_for_the_new_entries_only(tmp_path, monkeypatch, capsys):
    """The list changes with the tracker nearly every day, and every change started the whole
    look again: it never once finished in its five minutes (2026-12-09). Old files are read
    again only for what the list gained, and a name it gained is still found in them."""
    app, _ = _setup(tmp_path, monkeypatch, body="Met Blorvak Tesh at the fair.\n")
    assert app_watch.main([]) == 0
    capsys.readouterr()
    monkeypatch.setattr(build_app, "recorded", lambda: {"Zorblax Quux": None, "Blorvak Tesh": None})
    assert app_watch.main([]) == 1
    out = capsys.readouterr().out
    assert "Blorvak Tesh" in out or "APP LEAK" in out


def test_a_look_that_runs_out_of_time_keeps_what_it_read(tmp_path, monkeypatch, capsys):
    """Saved only at its end, a look that ran out kept nothing, and the next began from
    nothing again (2026-12-09)."""
    app, _ = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(app_watch, "BUDGET_S", -1)
    # Never the day's look, and never "clean": marked as the day's, the rest waited a day
    # (the page chat's audit, 2026-12-09).
    assert app_watch.main([]) == 3
    out = capsys.readouterr().out
    assert "the next sync carries on" in out and "clean" not in out
    monkeypatch.setattr(app_watch, "BUDGET_S", 200)
    assert app_watch.main([]) == 0
    out = capsys.readouterr().out
    assert "1 branch(es), 1 new file" in out          # the cut look kept the list it used


def test_many_files_are_read_from_one_buffer_by_offset(tmp_path, monkeypatch):
    """Each file sliced the rest of the buffer off again, quadratic in its size: about 190 of
    the look's 200 seconds over 80 MB in 4,000 files (the page chat's audit, 2026-12-09)."""
    import subprocess
    root = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    blobs = {}
    for i in range(300):
        body = (f"file {i}\n" + "x" * 2000 + "\n").encode()
        r = subprocess.run(["git", "-C", str(root), "hash-object", "-w", "--stdin"], input=body,
                           capture_output=True, check=True)
        blobs[f"d/f{i}.txt"] = r.stdout.decode().strip()
    monkeypatch.setattr(app_watch, "ROOT", str(root))
    seen = {}
    import leak_scan

    def scan(d, *a, **k):
        for p in blobs:
            with open(os.path.join(d, p), encoding="utf-8") as fh:
                seen[p] = fh.read()
        return []
    monkeypatch.setattr(leak_scan, "scan", scan)
    assert app_watch._files_findings(blobs, []) == []
    assert len(seen) == 300 and all(seen[f"d/f{i}.txt"].startswith(f"file {i}\n")
                                    for i in range(300))


def test_all_is_bounded_and_carries_on_where_it_stopped(tmp_path, monkeypatch, capsys):
    """`--all` read every branch again in one go and ran past a minute, so the chat's command
    was stopped with nothing said (a person's chats, 2026-12). It now stops at ALL_BUDGET_S
    between branches, says plainly how far it got and that the same command carries on, and
    the next run starts where it stopped, so it finishes."""
    app, _ = _setup(tmp_path, monkeypatch, "Thanks to Zorblax Quux.\n")
    for n in range(3):
        _git(app, "checkout", "-q", "-b", f"topic-{n}", "master")
        (app / f"f{n}.md").write_text(f"Zorblax Quux, part {n}.\n")
        _git(app, "add", "-A")
        _git(app, "commit", "-qm", f"part {n}")
    _git(app, "checkout", "-q", "master")
    clock = iter(range(0, 10_000, 40))
    monkeypatch.setattr(app_watch.time, "monotonic", lambda: next(clock))
    monkeypatch.setattr(app_watch, "ALL_BUDGET_S", 50)
    code = app_watch.main(["--all"])
    out = capsys.readouterr().out
    assert "run the same command again" in out, out
    seen = 0
    for _ in range(6):
        if code != 3 and "run the same command again" not in out:
            break
        code = app_watch.main(["--all"])
        out = capsys.readouterr().out
        seen += 1
    assert code == 1 and "run the same command again" not in out, out
    listed = [ln for ln in out.splitlines() if ln.startswith("  - ")]
    assert len(listed) == 4, listed          # master's and each branch's, all in the end
    # The finding's file is not marked read: the daily look still reports it while it stands.
    assert app_watch.main([]) == 1
