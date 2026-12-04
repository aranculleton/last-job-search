"""The person's page is published as a small page and small code files, never one big file.

The Artifact tool has a chat read every file it did not write, whole, before it publishes it.
The page was one document of 0.7 to 1.6 MB (about 200,000 tokens), so a chat whose window
holds 200,000 could not publish it at all, and every republish read it all again (the
stranger audit, 3 November, X-3). Now `app.py page --out-dir` writes the page in parts: a
small page.html, whatever the size of the search (the search reaches the page through its
own store), and one small file for each section of the page's code. A file the published
page already holds is left out of the next publish, so a change to one section sends one
small file. Every person, page and chat id here is invented.
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests"),
                os.path.join(ROOT, "templates", "app")]

import pytest  # noqa: E402

import app_page  # noqa: E402
import app_state  # noqa: E402
from test_one_chat_answers_the_page import Copy, PAGE  # noqa: E402

FIXTURE = os.path.join(ROOT, "tests", "fixtures", "app_model_sample.json")


@pytest.fixture
def copy(tmp_path):
    c = Copy(tmp_path)
    yield c
    sys.path.remove(c.root)


def _app_json(c) -> dict:
    p = os.path.join(c.profile, "app.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def _files_named(said: str, resolve: bool = True) -> dict:
    """{published path: local path} from every files map the plan prints, each source found
    from the publish's own `root` (`resolve`), or as the map names it."""
    out = {}
    for line in said.splitlines():
        m = re.search(r"files (\{.*?\}|\[.*?\])(?=[,.;]? |$)", line)
        if not m:
            continue
        root = re.search(r"root (.+?), files ", line)
        got = json.loads(m.group(1))
        if isinstance(got, list):              # each at its own path under the root
            got = {f["path"]: f["path"] for f in got}
        if resolve and root:
            got = {k: (os.path.join(root.group(1), v) if v else v) for k, v in got.items()}
        out.update(got)
    return out


def _listing(out: str, drop: tuple = (), resize: tuple = (), extra: tuple = ()) -> str:
    """What Artifact, action list, scope files printed for a page published from `out`, in
    the host's own words (read off a real publish, 2026-11-04): a file left out (`drop`), at
    another size (`resize`), or one the build no longer makes (`extra`)."""
    rows = []
    for root, _, names in os.walk(os.path.join(out, "code")):
        for n in names:
            rel = os.path.relpath(os.path.join(root, n), out).replace(os.sep, "/")
            if rel in drop:
                continue
            size = os.path.getsize(os.path.join(root, n)) + (7 if rel in resize else 0)
            kind = "text/css" if rel.endswith(".css") else "text/javascript"
            rows.append(f'- "{rel}"  {kind}  {size} bytes')
    rows += [f'- "{p}"  text/javascript  10 bytes' for p in extra]
    rows.append('- "index.html"  text/html  10372 bytes')
    return f"Published files of {PAGE} (version 1-ab), {len(rows)} files by path:\n" + "\n".join(sorted(rows))


def _with_list(copy, out: str, listing: str, *more: str) -> str:
    path = os.path.join(copy.root, "listing.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(listing)
    return copy.run("page", "--out-dir", out, "--url", PAGE, "--on-page", path, *more)


def test_a_republish_puts_back_what_the_host_lost_and_a_whole_one_sends_everything(copy):
    """The record says what the page holds; the host's own list is what it holds. A file
    the record names and the host lacks (a publish cut short) or holds at another size goes
    up again, a file the build no longer makes comes off, and the page's "did not load
    fully" button (--whole) sends every code file again."""
    copy.page(current=True)
    out = os.path.join(copy.root, "built")
    copy.run("page", "--out-dir", out, "--url", PAGE)
    copy.run("published", PAGE, "--parts", out)
    held = _app_json(copy)["code"]
    js = sorted(p for p in held if p.endswith(".js"))
    lost, bent, stray = js[3], held[0], "code/js/old-part.0123456789.js"
    said = _with_list(copy, out, _listing(out, drop=(lost,), resize=(bent,), extra=(stray,)))
    sent = _files_named(said)
    assert set(sent) == {lost, bent, stray}, said
    assert sent[stray] is None and os.path.isfile(sent[lost]) and os.path.isfile(sent[bent])
    assert "should hold are not on it" in said
    said = _with_list(copy, out, _listing(out), "--whole")
    assert set(_files_named(said)) == set(held), said
    assert "with no capabilities" in said            # the page keeps its own


def test_the_page_s_ask_for_itself_whole_is_taken_by_its_listener(copy, monkeypatch):
    """The work the page's button writes is a republish the listener takes even when the
    page is current, and is closed with nothing published when the page went up since."""
    import app_listen
    import app_setup
    monkeypatch.setenv("LJS_PROFILE", copy.profile)
    item = {"kind": "republish", "args": {"whole": True}, "status": "queued",
            "asked_at": "2026-11-04T09:00:00Z"}
    db = {"work": {"republish~whole": {"data": item, "version": 3}}}
    monkeypatch.setattr(app_listen, "record", lambda d: ({"chat": "session_L"}, None))
    monkeypatch.setattr(app_setup, "page_record", lambda: {"url": PAGE, "published_at": "2026-11-04T08:00:00Z"})
    got = app_listen.next_republish(db, "session_L", None)
    assert got["whole"] is True and got["already"] is False, got
    monkeypatch.setattr(app_setup, "page_record", lambda: {"url": PAGE, "published_at": "2026-11-04T09:05:00Z"})
    assert app_listen.next_republish(db, "session_L", None)["already"] is True


def test_a_chat_reads_only_small_files_to_publish_a_big_search(copy):
    """X-3: a search with hundreds of contacts made a page of over a megabyte. In parts, the
    page a chat reads is small however big the search, and every code file fits one read."""
    app_state.large(copy.state, tracker_rows=150, contacts=400, threads=600)
    out = os.path.join(copy.root, "built")
    said = copy.run("page", "--out-dir", out, "--now", "2026-10-25T18:00:00Z",
                    "--today", "2026-10-25")
    page = os.path.join(out, "page.html")
    assert os.path.getsize(page) <= app_page.PAGE_MAX, os.path.getsize(page)
    # It says when it was built, so a file missing minutes later reads as an update under way.
    assert 'data-built="2026-10-25T18:00:00Z"' in open(page, encoding="utf-8").read()
    files = _files_named(said)
    assert files, said
    for rel, path in files.items():
        assert rel.startswith("code/") and os.path.getsize(path) <= app_page.PART_MAX, rel
    # The plan says to read each file whole first, and names the page as the one to publish.
    assert f"file_path {page}" in said and "read each" in said.lower()
    # The first publish carries the capabilities; it is a new page, so it is published with
    # the briefcase icon and no address yet.
    assert "capabilities" in said and "icon briefcase" in said


def test_a_republish_sends_only_the_files_that_changed(copy, tmp_path, monkeypatch):
    """Once a page is published in parts, a change to one section of the page's code sends
    that one file, the rest is left out (and kept), and the capabilities are not declared
    again, so the publish never stops on an approval nobody is there to give (X-8)."""
    copy.page(current=True)
    out = os.path.join(copy.root, "built")
    # A page published as one file before: its list holds only the page itself.
    first = _with_list(copy, out, '- "index.html"  text/html  900 bytes')
    assert len(_files_named(first)) > 20, first       # never published in parts: every file
    copy.run("published", PAGE, "--parts", out)
    held = _app_json(copy).get("code")
    assert held and all(p.startswith("code/") for p in held)
    # Published without the folder (an older chat's steps), nothing is assumed held.
    copy.run("published", PAGE)
    assert "code" not in _app_json(copy)
    copy.run("published", PAGE, "--parts", out)
    said = copy.run("page", "--out-dir", out, "--url", PAGE)
    # Planned from the copy's own record of the last publish: no list asked (issue #229).
    assert "action list, scope files" not in said and "--on-page" not in said, said
    assert _files_named(said) == {}, said              # nothing changed: only the page
    publish = said.split("Artifact, action publish", 1)[-1].split("\n")[0]
    assert "--capabilities" not in publish and "with no capabilities" in publish
    said = _with_list(copy, out, _listing(out))
    assert _files_named(said) == {}, said              # the host's own list agrees
    # One section of app.js changed: its one file is new, the old one goes.
    tpl = tmp_path / "tpl"
    import shutil
    shutil.copytree(app_page.TEMPLATE_DIR, tpl)
    js = (tpl / "app.js").read_text(encoding="utf-8")
    js = js.replace("  // ------------------------------------------------------------------ dates and words",
                    "  // ------------------------------------------------------------------ dates and words\n"
                    "  const CHANGED_FOR_A_TEST = 1;", 1)
    (tpl / "app.js").write_text(js, encoding="utf-8")
    monkeypatch.setattr(app_page, "TEMPLATE_DIR", str(tpl))
    import app_setup
    monkeypatch.setenv("LJS_PROFILE", copy.profile)
    built = app_page.write_parts({"model": 1, "person": {"first_name": "Morgan"}}, out)
    got = app_page.plan(built, held, _app_json(copy).get("caps", ""), PAGE)
    assert len(got["new"]) == 1 and got["new"][0].startswith("code/js/dates-and-words."), got
    assert len(got["gone"]) == 1 and got["gone"][0].startswith("code/js/dates-and-words."), got
    assert got["capabilities"] is False
    assert app_setup  # the record read above is the copy's own


def _edited(monkeypatch, tmp_path, edit):
    """app.js with `edit` applied to its lines, as the page's template."""
    import shutil
    tpl = tmp_path / f"tpl{len(list(tmp_path.glob('tpl*')))}"
    shutil.copytree(app_page.TEMPLATE_DIR, tpl)
    lines = (tpl / "app.js").read_text(encoding="utf-8").split("\n")
    (tpl / "app.js").write_text("\n".join(edit(lines)), encoding="utf-8")
    monkeypatch.setattr(app_page, "TEMPLATE_DIR", str(tpl))


def _code_files() -> dict:
    """{published path: its text} for every code file the page in parts loads, as the build
    makes them (app_page.code_files, which nothing in the app used, was retired: CS-3)."""
    return dict(app_page.css_parts() + app_page.js_parts())


def test_a_small_edit_re_reads_a_small_part_and_the_page_once(copy, tmp_path, monkeypatch):
    """A release re-read 480 to 706 KB of parts for about 150 KB of changed code: a part was a
    whole section of up to 60 KB, so 310 characters changed in the capability map re-read 59
    KB, and a first publish named the page in all nine publishes (the efficiency audit, E-1).
    Parts now end where a declaration's own name says (never where a size falls, which moved
    every later boundary), so one edit re-reads one small part; the page is read once, before
    the first publish, and each publish names its files from the page's own folder."""
    before = _code_files()
    biggest = max(before.values(), key=len)

    def one_line_in_a_big_section(lines):
        start = next(i for i, ln in enumerate(lines) if ln.startswith("  // ") and
                     "capability map's page halves" in ln)
        fn = next(i for i in range(start + 1, len(lines))
                  if lines[i].startswith("  function ") and i > start + 200)
        return lines[:fn + 1] + ["    void 0;"] + lines[fn + 1:]
    _edited(monkeypatch, tmp_path, one_line_in_a_big_section)
    after = _code_files()
    new = [p for p in after if p not in before]
    assert len(new) == 1 and len([p for p in before if p not in after]) == 1, new
    assert len(after[new[0]]) <= app_page.PART_CAP < len(biggest) // 2, len(after[new[0]])
    # A declaration put first in a section moves no boundary past the next one a name ends.
    _edited(monkeypatch, tmp_path, lambda ls: [
        ln + ("\n  const ADDED_FOR_A_TEST = 1;" if "capability map's page halves" in ln
              and ln.startswith("  // ") else "") for ln in ls])
    moved = [p for p in _code_files() if p not in before]
    assert 1 <= len(moved) <= 2 and all(p.startswith("code/js/the-capability-map")
                                         for p in moved), moved
    # The plan: every code file named from the page's own folder, the page read once.
    out = os.path.join(copy.root, "built")
    said = copy.run("page", "--out-dir", out)
    publishes = [ln for ln in said.splitlines() if "Artifact, action publish" in ln]
    assert len(publishes) > 2, said
    assert all(f"root {out}," in ln for ln in publishes), publishes[0]
    files = _files_named(said, resolve=False)
    assert files and all(not os.path.isabs(v) and v == k for k, v in files.items()), files
    assert said.count("page.html once") == 1 and "read page.html again" not in said.lower()


def test_the_page_never_holds_more_files_than_a_version_may(monkeypatch):
    """A published page may hold 511 files a version, and the parts grow with the page's code
    (417 KB of app.js on 26 October, about 1.2 MB and 216 files on 11 November): at about 3 MB
    every republish would be refused (the review of 2026-11-11, E-1). The build keeps the code
    files under FILES_MAX, making its parts bigger by itself when the code would pass it."""
    assert len(_code_files()) <= app_page.FILES_MAX <= 300
    real = app_page._read
    js = real("app.js").split("\n")
    start, end = js.index("(function () {"), len(js) - 1 - js[::-1].index("})();")
    big = "\n".join(js[:start + 1] + js[start + 1:end] * 4 + js[end:])
    assert len(big) > 3_000_000
    monkeypatch.setattr(app_page, "_read", lambda name: big if name == "app.js" else real(name))
    files = _code_files()
    assert len(files) <= app_page.FILES_MAX, len(files)
    assert max(len(t) for t in files.values()) <= app_page.PART_MAX + 64 * 1024


def test_a_chat_the_app_starts_is_granted_only_what_this_chat_holds(monkeypatch):
    """X-8: a job's chat and a fresh helper were said to carry Artifact so they "never stop on
    a permission prompt", but create_session drops a tool its caller has not pre-approved, and
    nothing pre-approves Artifact. What they are given is what .claude/settings.json allows."""
    import datetime as dt
    import app
    import app_listen
    allow = set(json.load(open(os.path.join(ROOT, ".claude", "settings.json"),
                               encoding="utf-8"))["permissions"]["allow"])
    assert set(app.CHILD_TOOLS) <= allow
    monkeypatch.setattr(app_listen, "chat_kind", lambda: "cloud")
    monkeypatch.setattr(app_listen, "history_tokens", lambda: 0)
    monkeypatch.setattr(app_listen, "seen", lambda: {})
    monkeypatch.setattr(app_listen, "_save_seen", lambda got: None)
    monkeypatch.setattr("app_setup.origin", lambda: ("example-owner", "my-job-search"))
    rec = {"chat": "session_H", "kind": "cloud", "helper": True, "since": "2026-11-01T08:00:00Z"}
    got = app_listen.renewal(rec, {"work": {}}, "session_H",
                             dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc))
    assert got and set(got["extra_allowed_tools"]) <= allow


def test_two_chats_that_each_republished_merge_with_nothing_to_ask():
    """What the published page holds (`code`, `caps`) goes with the publish dated later, and
    the day the person was told what their page is is a date: two chats that each republished
    and each said it merge with nothing left for the person to settle."""
    import merge_state
    base = json.dumps({"url": "https://claude.ai/code/artifact/x", "published_at": "2026-11-01T08:00:00Z",
                       "code": ["code/js/a.1.js"], "caps": "c1"})
    ours = json.dumps({"url": "https://claude.ai/code/artifact/x", "published_at": "2026-11-03T08:00:00Z",
                       "code": ["code/js/a.2.js"], "caps": "c1", "introduced": "2026-11-03"})
    theirs = json.dumps({"url": "https://claude.ai/code/artifact/x", "published_at": "2026-11-03T09:00:00Z",
                         "code": ["code/js/a.3.js"], "caps": "c2", "introduced": "2026-11-02"})
    text, problems = merge_state.merge(base, ours, theirs, "profile/app.json")
    got = json.loads(text)
    assert problems == [], problems
    assert got["code"] == ["code/js/a.3.js"] and got["caps"] == "c2"
    assert got["introduced"] in ("2026-11-02", "2026-11-03")


def test_the_page_in_parts_loads_its_own_files_only():
    """The small page loads its code from beside it, in order, and nothing from anywhere
    else; every script part parses on its own and they share one scope."""
    model = json.load(open(FIXTURE, encoding="utf-8"))
    page, files = app_page.render_parts(model)
    srcs = re.findall(r'<script src="([^"]+)"', page)
    links = re.findall(r'<link rel="stylesheet" href="([^"]+)"', page)
    assert srcs and links and set(srcs) | set(links) == set(files)
    assert not re.search(r"(src|href)=\"https?:", page)
    assert len(page.encode("utf-8")) <= app_page.PAGE_MAX
    # The search is not in the page: it comes from the page's own store.
    embedded = json.loads(re.search(r'id="ljs-model">(.*?)</script>', page, re.S).group(1))
    assert embedded.get("slim") is True and "jobs" not in embedded and "people" not in embedded
    assert embedded["person"] == model["person"]
    # Joined again, the parts are the page's whole script, nothing lost or doubled.
    whole = app_page.compact_js(app_page._read("app.js"))
    for p in srcs:
        body = files[p].split("\n", 1)[1]
        assert body.strip() and body.strip().split("\n")[0] in whole


def test_the_parts_draw_what_the_whole_page_draws(tmp_path):
    """In a real browser: the page in parts, its search coming from its store, draws every
    section exactly as the page as one document does, with no error and no empty screen
    drawn before the store answers."""
    from test_the_page_works_in_a_browser import Runner, _node_env  # noqa: F401
    import shutil
    import subprocess
    node = shutil.which("node")
    if not node:
        pytest.skip("no Node here, so no browser")
    env = _node_env()
    if subprocess.run([node, "-e", "require('playwright')"], env=env, capture_output=True).returncode:
        pytest.skip("Playwright for Node is not installed here")
    harness = os.path.join(ROOT, "tests", "app_page", "harness.js")
    proc = subprocess.Popen([node, harness], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True, encoding="utf-8", env=env)
    run = Runner(proc)
    try:
        if not run.first().get("ready"):
            pytest.skip("Chromium would not start")
        model = json.load(open(FIXTURE, encoding="utf-8"))
        whole = tmp_path / "whole.html"
        whole.write_text(app_page.standalone(app_page.render(model)), encoding="utf-8")
        page, files = app_page.render_parts(model)
        parts = tmp_path / "parts.html"
        parts.write_text(app_page.standalone(page), encoding="utf-8")
        for rel, text in files.items():
            p = tmp_path.joinpath(*rel.split("/"))
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        stored = app_page._from_store()
        seed = {f"view/{k}": {"rev": model["rev"], "made_at": model["made_at"], "data": v}
                for k, v in model.items() if k in stored}
        r = run("parts", whole=str(whole), parts=str(parts), seed=seed)
    finally:
        proc.stdin.close()
        proc.wait(timeout=60)
    assert not r["parts"]["errors"], r["parts"]["errors"]
    assert not r["whole"]["errors"], r["whole"]["errors"]
    assert r["parts"]["title"] == r["whole"]["title"]
    assert r["parts"]["broken"] is None            # every file arrived: no "did not load fully"
    for sid, text in r["whole"]["sections"].items():
        assert text and r["parts"]["sections"][sid] == text, (sid, text, r["parts"]["sections"][sid])


def _runner():
    from test_the_page_works_in_a_browser import Runner, _node_env  # noqa: F401
    import shutil
    import subprocess
    node = shutil.which("node")
    if not node:
        pytest.skip("no Node here, so no browser")
    env = _node_env()
    if subprocess.run([node, "-e", "require('playwright')"], env=env, capture_output=True).returncode:
        pytest.skip("Playwright for Node is not installed here")
    harness = os.path.join(ROOT, "tests", "app_page", "harness.js")
    proc = subprocess.Popen([node, harness], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True, encoding="utf-8", env=env)
    return proc, Runner(proc)


# The moment the harness opens every page on (tests/app_page/harness.js, `open`), and a page
# built a minute before it (a republish under way) or twenty minutes before (one that stopped).
OPENED = "2026-10-25T09:00:00Z"
MOMENTS_AGO = "2026-10-25T08:59:00Z"
LONG_AGO = "2026-10-25T08:40:00Z"


def _open_broken(tmp_path, how: str, built: str, tap: bool = True, later: int = 0,
                 scheme: str = "light", still: bool = False) -> dict:
    """The page in parts built at `built`, opened at OPENED with one code file withheld, a
    stylesheet withheld, or a part that throws ("throws then withheld": a part throws and a
    later one is missing too)."""
    model = json.load(open(FIXTURE, encoding="utf-8"))
    page, files = app_page.render_parts(model, built=built)
    (tmp_path / "parts.html").write_text(app_page.standalone(page), encoding="utf-8")
    for rel, text in files.items():
        p = tmp_path.joinpath(*rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    js = [p for p in files if p.endswith(".js")]
    css = [p for p in files if p.endswith(".css")]
    if how.startswith("throws"):
        f = tmp_path.joinpath(*js[1].split("/"))
        f.write_text(f.read_text(encoding="utf-8") + "\nthrow new Error(\"a part that throws\");\n", encoding="utf-8")
    if how in ("withheld", "throws then withheld"):
        tmp_path.joinpath(*js[len(js) // 2].split("/")).unlink()
    elif how == "no-style":
        tmp_path.joinpath(*css[-1].split("/")).unlink()
    stored = app_page._from_store()
    seed = {f"view/{k}": {"rev": model["rev"], "made_at": model["made_at"], "data": v}
            for k, v in model.items() if k in stored}
    proc, run = _runner()
    try:
        if not run.first().get("ready"):
            pytest.skip("Chromium would not start")
        return run("broken", parts=str(tmp_path / "parts.html"), seed=seed, tap=tap, clock=OPENED,
                   later=later, scheme=scheme, still=still)
    finally:
        proc.stdin.close()
        proc.wait(timeout=60)


def _asks_for_itself_whole(r: dict, how: str) -> None:
    assert r["box"] and r["box"].startswith("Your page did not load fully."), r
    assert r["button"], r
    assert not r["opening"], r                       # never "Opening your job search…" for ever
    if how != "no-style":
        assert not r["shell"], r                     # nothing half drawn left on show
    assert r["rings"] == [{"text": "[app] [work:republish~whole]", "active": True}], r
    w = r["work"]
    assert w["kind"] == "republish" and w["status"] == "queued" and w["args"]["whole"] is True, w
    if not how.startswith("throws"):
        assert w["args"]["missing"], w
    assert "Claude has been told" in r["note"], r


@pytest.mark.parametrize("how", ["withheld", "no-style"])
def test_a_page_built_moments_ago_with_a_file_still_coming_says_it_is_being_updated(tmp_path, how):
    """A republish goes up in batches, each with the new page.html, so a page opened between
    them finds a code file not there yet. That is an update under way, not a page that
    failed: built minutes ago, it says it is being updated, offers no button and rings
    nothing, and opens itself again until its files are all there."""
    r = _open_broken(tmp_path, how, MOMENTS_AGO, later=46_000)
    assert r["built"] == MOMENTS_AGO, r                # the page carries when it was built
    assert r["box"] == "Your page is being updated. It will be ready in a moment.", r
    assert not r["button"], r
    assert r["rings"] == [] and r["work"] is None, r
    assert not r["opening"], r
    if how != "no-style":
        assert not r["shell"], r
    # 45 seconds on, it has opened itself again, and still waits on its update.
    assert r["reloads"] == 1 and r["later"] == r["box"], r


@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_being_updated_it_turns_a_small_ring_in_the_pages_own_colours(tmp_path, scheme):
    """"Your page is being updated" was a plain line on a blank page, in the device's colours
    (the maintainer, 2026-11-10). It is the page's own now: its surface and ink, with the small
    ring every running piece of work turns (DESIGN.md, Moving parts), in light and dark, even
    with the stylesheet the one file missing; reduced motion stills it. CSS alone: nothing is
    polled for it."""
    r = _open_broken(tmp_path, "no-style", MOMENTS_AGO, scheme=scheme, still=True)
    assert r["box"] == "Your page is being updated. It will be ready in a moment.", r
    look = r["look"]
    assert look["spin"] and look["hidden"] == "true" and look["anim"] == "ljs-turn", look
    assert look["top"] == look["mark"] and look["bg"] == look["surface"] and look["ink"] == look["text"], look
    assert r["still"]["anim"] == "none", r["still"]
    # The failure keeps the device's own colours, and no ring: nothing is under way.
    (tmp_path / "f").mkdir()
    failed = _open_broken(tmp_path / "f", "withheld", LONG_AGO, tap=False, scheme=scheme)
    assert not failed["look"]["spin"], failed["look"]


@pytest.mark.parametrize("how", ["withheld", "throws", "no-style"])
def test_a_page_whose_code_did_not_all_arrive_says_so_and_asks_for_itself_whole(tmp_path, how):
    """A code file still missing, or one that throws, twenty minutes after the page was built
    (no update takes that long): the page never sits blank or half drawn. It says in one line
    that it did not load fully, and its one button writes the request for the whole page and
    then rings Claude, inside the tap."""
    r = _open_broken(tmp_path, how, LONG_AGO)
    assert r["built"] == LONG_AGO, r
    _asks_for_itself_whole(r, how)


@pytest.mark.parametrize("how", ["throws", "throws then withheld"])
def test_a_part_that_throws_is_never_said_to_be_updating(tmp_path, how):
    """A part that arrived and threw is a fault, not an update under way: whatever the build
    moment, the page says at once that it did not load fully, with its button, even when a
    later part is missing too."""
    r = _open_broken(tmp_path, how, MOMENTS_AGO)
    assert r["built"] == MOMENTS_AGO, r
    _asks_for_itself_whole(r, how)


# ---------------------------------------------------------------- issue #229: the record first


def _published_older(copy, out: str, pick) -> tuple:
    """The page published in parts from `out`, then the record saying it holds an older
    build of each file `pick(held)` names: the page as last published, before an update
    changed those files. The files picked, as the build now names them."""
    copy.page(current=True)
    _with_list(copy, out, '- "index.html"  text/html  900 bytes')             # the first publish in parts, planned from the page's own list
    copy.run("published", PAGE, "--parts", out)
    rec = _app_json(copy)
    assert rec["left"] == [], rec                      # it holds nothing it no longer loads
    older = tuple(pick(rec["code"]))
    swap = {p: re.sub(r"\.[0-9a-f]{6,}\.(js|css)$", r".0a1b2c3d4e.\1", p) for p in older}
    assert all(swap[p] != p for p in older), swap
    rec["code"] = sorted(swap.get(p, p) for p in rec["code"])
    with open(os.path.join(copy.profile, "app.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh)
    return older


def test_two_changed_files_go_up_from_the_record_with_no_list(copy):
    """After an update that changed two of the page's code files, the copy's record of its
    last publish says what the page holds: the plan sends those two files and nothing else,
    with no list of the page's files asked for, and takes nothing off unseen. Copied by hand,
    that list of 200 lines came back short or with every size "1 bytes", and the whole page
    went up again, about 1 MB in seven publishes (issue #229)."""
    out = os.path.join(copy.root, "built")

    def two(held):
        js = sorted(p for p in held if p.endswith(".js"))
        return [js[2], js[-3]]
    changed = _published_older(copy, out, two)
    said = copy.run("page", "--out-dir", out, "--url", PAGE)
    assert "action list, scope files" not in said and "--on-page" not in said, said
    sent = _files_named(said)
    assert set(sent) == set(changed), said
    assert all(v and os.path.isfile(v) for v in sent.values()), sent   # nothing taken off
    assert said.count("Artifact, action publish") == 1, said
    assert "2 of them to put up" in said, said


def test_the_list_is_asked_for_only_where_the_record_cannot_say(copy, tmp_path):
    """No record of what the page holds, a record of another page, or one older than the
    page's last publish this copy has read (another chat published it since): then, and only
    then, the published page's own list is asked for."""
    out = os.path.join(copy.root, "built")
    copy.page(current=True)                            # an address, and no record of files
    said = copy.run("page", "--out-dir", out, "--url", PAGE)
    assert "action list, scope files" in said and f"--url {PAGE} --on-page -" in said, said
    assert "Artifact, action publish" not in said, said
    _with_list(copy, out, '- "index.html"  text/html  900 bytes')
    copy.run("published", PAGE, "--parts", out)
    other = PAGE + "-other"
    said = copy.run("page", "--out-dir", out, "--url", other)
    assert f"action list, scope files, url {other}" in said, said
    # The page's own meta/now, as this copy last read it, says it went up after the record.
    mirror = tmp_path / "mirror"
    (mirror / "meta").mkdir(parents=True)
    (mirror / ".mirror.json").write_text(json.dumps({"url": PAGE}), encoding="utf-8")
    later = {"data": {"published_at": "2099-01-01T00:00:00Z"}, "version": 4}
    (mirror / "meta" / "now.json").write_text(json.dumps(later), encoding="utf-8")
    said = copy.run("page", "--out-dir", out, "--url", PAGE, LJS_PAGE_MIRROR=str(mirror))
    assert "action list, scope files" in said, said
    earlier = dict(later, data={"published_at": "2000-01-01T00:00:00Z"})
    (mirror / "meta" / "now.json").write_text(json.dumps(earlier), encoding="utf-8")
    said = copy.run("page", "--out-dir", out, "--url", PAGE, LJS_PAGE_MIRROR=str(mirror))
    assert "action list, scope files" not in said, said


def test_a_list_copied_short_or_with_placeholder_sizes_is_refused(copy):
    """A list whose sizes are all the same placeholder, or far shorter than the record, was
    not the host's own: it is refused in plain words, never read as "everything differs"."""
    out = os.path.join(copy.root, "built")
    copy.page(current=True)
    copy.run("page", "--out-dir", out, "--url", PAGE)
    copy.run("published", PAGE, "--parts", out)
    ones = re.sub(r"\d+ bytes", "1 bytes", _listing(out))
    path = os.path.join(copy.root, "listing.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(ones)
    said = copy.run("page", "--out-dir", out, "--url", PAGE, "--on-page", path, ok=(2,))
    assert "does not look like the one the Artifact tool printed" in said, said
    assert "same size (1 bytes)" in said and "Artifact, action publish" not in said, said
    short = "\n".join(_listing(out).splitlines()[:6])
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(short)
    said = copy.run("page", "--out-dir", out, "--url", PAGE, "--on-page", path, ok=(2,))
    assert "does not look like" in said and "Artifact, action publish" not in said, said
    # --whole, the way out the refusal names, puts every file up whatever the list says.
    said = copy.run("page", "--out-dir", out, "--url", PAGE, "--on-page", path, "--whole")
    assert len(_files_named(said)) == len(_app_json(copy)["code"]), said


def _stale(n: int) -> tuple:
    return tuple(f"code/js/old-part-{i:03d}.0a1b2c3d4e.js" for i in range(n))


def test_a_page_full_of_old_builds_is_emptied_before_anything_goes_up(copy):
    """A page republished about 90 times held 511 files, most of them code from old builds,
    since each publish keeps every file it does not name; the next republish was refused
    ("manifest exceeds 512 entries") and retrying could not help (issue #379). An older
    copy's record says nothing of what was left, so the page's own list is read first, every
    old file comes off in publishes of their own of at most GONE_MAX, before the page goes
    up, and the record then says nothing is left."""
    import app_listen
    out = os.path.join(copy.root, "built")
    copy.page(current=True)
    _with_list(copy, out, '- "index.html"  text/html  900 bytes')
    copy.run("published", PAGE, "--parts", out)
    rec = _app_json(copy)
    rec.pop("left")                                    # a record written before this fix
    with open(os.path.join(copy.profile, "app.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh)
    said = copy.run("page", "--out-dir", out, "--url", PAGE)
    assert "action list, scope files" in said and "--on-page -" in said, said
    assert "Artifact, action publish" not in said, said
    old = _stale(511 - len(rec["code"]) - 1)
    said = _with_list(copy, out, _listing(out, extra=old))
    publishes = [ln for ln in said.splitlines() if "Artifact, action publish" in ln]
    named = [json.loads(m.group(1)) if (m := re.search(r"files (\{.*\})$", ln)) else {}
             for ln in publishes]
    assert all(len(m) <= app_listen.GONE_MAX for m in named), [len(m) for m in named]
    off = [p for m in named for p, v in m.items() if v is None]
    assert sorted(off) == sorted(old), said            # every old file, once
    firsts = len(old) // app_listen.GONE_MAX + bool(len(old) % app_listen.GONE_MAX)
    assert all(v is None for m in named[:firsts] for v in m.values()), said
    assert len(publishes) == firsts + 1 and "url " + PAGE in publishes[0], said
    copy.run("published", PAGE, "--parts", out)
    assert _app_json(copy)["left"] == []


def test_files_left_by_record_publishes_are_counted_and_cleared_before_the_page_fills(copy):
    """Planned from the record, nothing is taken off unseen (issue #229), so the record
    counts what each such publish leaves on the page; once the page would pass
    PAGE_FILES_SAFE files, the page's own list is read and they come off."""
    import app_listen
    out = os.path.join(copy.root, "built")
    changed = _published_older(copy, out, lambda held: [p for p in held if p.endswith(".js")][:3])
    said = copy.run("page", "--out-dir", out, "--url", PAGE)
    assert "action list, scope files" not in said and set(_files_named(said)) == set(changed)
    copy.run("published", PAGE, "--parts", out)
    rec = _app_json(copy)
    assert len(rec["left"]) == 3 and not set(rec["left"]) & set(rec["code"]), rec
    # Many updates later: the record says the page holds nearly all it may.
    rec["left"] = sorted(set(rec["left"]) | set(_stale(app_listen.PAGE_FILES_SAFE - len(rec["code"]) - 2)))
    rec["code"] = sorted(re.sub(r"\.[0-9a-f]{6,}\.(js|css)$", r".0a1b2c3d4e.\1", p)
                         if i < 5 else p for i, p in enumerate(rec["code"]))
    with open(os.path.join(copy.profile, "app.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh)
    said = copy.run("page", "--out-dir", out, "--url", PAGE)
    assert "action list, scope files" in said and "Artifact, action publish" not in said, said
