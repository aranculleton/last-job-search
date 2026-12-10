#!/usr/bin/env python3
"""An app bug met in the maintainer's own copy, filed on the app by itself, checked first.

    python3 tools/app_bug.py similar --title "<what breaks>" [--key "<tool:function>"]   look first
    python3 tools/app_bug.py link <body file> --title "<what breaks>"   any other copy: the person's link
    python3 tools/app_bug.py check <body file> --title "<what breaks>" [--key "<tool:function>"]
    python3 tools/app_bug.py check ... --hold           # this chat cannot reach the app's issues
    python3 tools/app_bug.py met --tool <file:function> --what "<plain words>" --did "<the workaround>"
    python3 tools/app_bug.py held                       # a cloud chat files what others held
    python3 tools/app_bug.py filed <key>...             # those now filed leave the folder
    python3 tools/app_bug.py wake                       # only for a bug that stops their search
    python3 tools/app_bug.py woken [--trigger <id>] [--none]   # the builder was poked (or not)
    python3 tools/app_bug.py window <the maintainer's copy>   # may the builder merge now?
    python3 tools/app_bug.py task --copy <owner/name>   # the builder's task, as create_trigger takes it
    python3 tools/app_bug.py handover --week|--version --copy <owner/name> --chat <this chat's id>

The maintainer asked (2026-11-11) never to carry the app's bugs between chats by hand again,
and never to hear of them in a chat: a chat in their own copy that meets one files it on the
app's public page as an issue labelled `from-copy`, says nothing, and carries on round it.
Filed issues queue, costing nothing more: the builder's one scheduled task ("Last Job Search · Builder,
weekly", automation/prompts/builder_week.md) runs every Wednesday at 23:15
UK time, just after the maintainer's weekly usage starts again, takes every open one, fixes
them and releases. Only a bug the person says stops their search pokes that task at once
(`wake`), once an hour at most from a copy.

The app is public, so nothing of the person's may reach it: the issue's words are scanned
first with the push gate's own checks (leak_scan against a denylist built from this copy by
tools/build_app.py --tokens-out, kept 12 hours and while this copy's newest commit stays the
same, then name_guard against the words the app carries), and only words that pass are
printed. Each issue carries a key (a short hash of its tool and function where given, else
of its title, the same however it is spaced or capitalised), so a bug met twice is one issue
with a comment, never two. Before anything is filed the chat looks for the same bug filed
some other way, by hand or with no key, open or closed in the last RECENT_DAYS days
(`similar`, which is also the first of check's steps; issue #221): one that is the same gets
a short comment, never a second issue. The tool makes no network call: the chat makes two
list calls, then one create or comment. A chat that cannot reach the app's issues (one on the
maintainer's computer) holds the checked issue in handoff/app_bugs/, saved like their other
files, and the next cloud chat's sync says so; it files them. The morning after the builder
runs, the maintainer's own brief says what it did (brief_line), and nothing else tells them.

A chat met the bug itself far more often than the person pointed one out, and those were
worked round and never filed (issue #240). So `met` is the one command a chat runs the moment
it works round an app command (a refusal retried another way, a step done by hand, a file
edited because a tool refused): the same check and the same look as `check`, from the words
alone, with no file to write first. The refusals a chat recovers from print it ready to run
(met_line, in tweak.py, app.py next and done, and network/reply.py), so filing at that moment
does not rest on a rule remembered. `met --person` files the person's own complaint that a
chat should have filed something by itself.

A copy that is not the maintainer's never files one: its chats give the person the link the
app skill describes (.claude/skills/app/chat.md, "Something looks wrong"), which they choose
to press. This says so, and exits 2. There `met` exits 2 too and the person hears nothing (a
chat's own workaround is never theirs to hear of), and no refusal prints its line. That link
is made only by `link`, the same checks as `check` on its words (this copy's private words
from its profile and the history of its tracker, contacts and messages; an address or a
phone; a full name the app's own master never carried), and printed only when they pass. A
chat wrote the link itself and checked it with name_guard alone, whose words came from the
copy's own HEAD: every contact the person had saved read as a word the app knew, and a
one-word employer, an email or a phone was never looked for (the maintainer's computer chat,
2026-12-09). One tap would have made it public.

Exit 0 checked (the steps and the issue printed, or `link`'s link), 1 refused (what to reword
is named, never a private word), 2 not the maintainer's copy (for `link`, the maintainer's), 3
a usage error or a check that could not run, the app's own master not fetched among them.
`window` exits 0 when a merge may go now and 1 when it should wait.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

LABEL = "from-copy"
FIXED = "fixed-unreleased"            # fixed on master; the release closes it
NEEDS = "needs-maintainer"            # the builder left it for the maintainer
# Named like the app's other chats (the maintainer, 2026-12-04), "Builder" so the tidy-up never
# takes one for a finished job (tidy.APP_TITLE, computer.APP_CHAT). The old name is still
# looked for: a task made before is found under it until it is renamed.
BUILDER_TASK = "Last Job Search \u00b7 Builder, weekly"
OLD_BUILDER_TASK = "App builder: weekly fixes and release"
BUILDER_PROMPT = "automation/prompts/builder_week.md"
# Wednesdays at 23:15 UK time: the maintainer's weekly usage starts again at 23:00, and the
# release merges before 07:30 so their 07:56 brief takes it.
BUILDER_CRON = "CRON_TZ=Europe/London 15 23 * * 3"
# The chat the builder's task fires into, made first with the app attached: a fresh chat per run
# has no repository, no add_repo and no GitHub tools, and stops at once (issue #245).
BUILDER_CHAT = "<the builder's chat id, from create_session>"
BUILDER_CHAT_PROMPT = ("This chat runs the app's weekly builder on its schedule, and nothing "
                       "else. If the maintainer sends \"do the maintainer items\" here, run `git "
                       f"fetch origin master`, read {BUILDER_PROMPT} as it is on origin/master and "
                       "do what it says of them. Nothing to do now: reply with the one word Ready.")
# The chat a version's builder hands over to: the builder prompt in MAINTAINING.md, its notes
# empty, with the maintainer's copy filled in where the prompt leaves a place for it.
VERSION_TITLE = "Last Job Search \u00b7 Builder"
# The maintainer's own setup for builder chats alone (2026-11-19): it pre-approves the hand-over's
# calls for those chats only, never in a person's copy, whose settings stay as the app ships them.
BUILDER_ENV_NAME = "last-job-search builder"
BUILDER_ENV = (f"<the id of the environment named \"{BUILDER_ENV_NAME}\", from list_environments; "
               "none: leave environment_id out>")
COPY_PLACE = "<my copy, owner/name>"
TOKENS_HOURS = 12                     # the denylist is built again after this, as the push gate's is
WAKE_HOURS = 1                        # urgent bugs in a burst poke the builder once
WINDOW = (15, 20)                     # no merge from 15 minutes before to 20 after their tasks
STATE = "ljs-app-bug.json"
TOKENS = "ljs-app-bug-tokens"
APP_REF = "refs/remotes/app/master"
HELD = os.path.join("handoff", "app_bugs")   # checked issues a chat could not file itself
MARK = re.compile(r"<!-- app-bug: ([0-9a-f]{6,40}) -->")
GITHUB_TOOLS = ("select:mcp__github__list_issues,mcp__github__issue_read,mcp__github__issue_write,"
                "mcp__github__add_issue_comment")
RECENT_DAYS = 30                      # a bug closed this recently may be the same one, back
# Words that say nothing about which bug it is, left out of the words to look for.
_PLAIN = frozenset("when with from that this into then than they them there what which "
                   "after before does doesnt dont never always every still again only "
                   "page chat tool runs said says shows".split())


# ------------------------------------------------------------------ where its records live

def _git(*args: str) -> subprocess.CompletedProcess:
    import sync_app
    return sync_app.run_git(ROOT, *args)


def _git_dir() -> str:
    """This copy's git folder: what is kept there is never committed, and the denylist is
    personal data."""
    got = _git("rev-parse", "--git-common-dir")
    base = got.stdout.strip() if got.returncode == 0 else ""
    if base and not os.path.isabs(base):
        base = os.path.join(ROOT, base)
    return base or tempfile.gettempdir()


def _load() -> dict:
    try:
        with open(os.path.join(_git_dir(), STATE), encoding="utf-8") as fh:
            got = json.load(fh)
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(state: dict) -> None:
    with open(os.path.join(_git_dir(), STATE), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(state, fh, indent=1, sort_keys=True)


def _head() -> str:
    got = _git("rev-parse", "HEAD")
    return got.stdout.strip() if got.returncode == 0 else ""


# ------------------------------------------------------------------ the key

def normal(text: str, tool: bool = False) -> str:
    """`text` as the key reads it: one case, one space between words, no punctuation, and for
    a tool and function the same however it was written (tools/sync_app.py:follow,
    sync_app.follow and "sync_app.py follow()" are one)."""
    s = str(text or "").casefold()
    if tool:
        s = re.sub(r"^\s*(?:python3?\s+)?(?:\./)?", "", s)
        s = re.sub(r"(?<![\w])tools/", "", s).replace(".py", " ").replace(".sh", " ")
    return " ".join(re.sub(r"\W+", " ", s).split())


def key_of(title: str, key: str = "") -> str:
    """The issue's dedupe key: a short hash of the tool and function where given, else of
    the title."""
    seed = ("tool:" + normal(key, tool=True)) if normal(key, tool=True) else ("title:" + normal(title))
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:10]


# ------------------------------------------------------------------ looking first

def look_words(title: str, key: str = "") -> list[str]:
    """The words that find this bug among the app's issues: its tool and function, then the
    title's own words that say which bug it is."""
    tool = normal(key, tool=True)
    words = [w for w in normal(title).split() if len(w) > 3 and w not in _PLAIN]
    return list(dict.fromkeys(([tool] if tool else []) + words))[:8]


def _today() -> dt.date:
    try:
        import person
        return person.today()
    except Exception:  # noqa: BLE001  no profile here: the computer's day is near enough
        return dt.date.today()


def similar(title: str, key: str = "", today: dt.date | None = None, k: str = "") -> list[str]:
    """The look a chat makes before anything is filed: every open issue on the app, whatever
    its labels, and those closed in the last RECENT_DAYS days, for the same bug. A chat filed
    one the app already had, filed by hand with no key line, because it listed only the open
    `from-copy` issues and matched the key alone (issue #221)."""
    import urllib.parse
    import app_setup
    o, r = app_setup.APP_REPO.rstrip("/").split("/")[-2:]
    since = (today or _today()) - dt.timedelta(days=RECENT_DAYS)
    words = look_words(title, key)
    fields = '["number", "title", "body", "state", "labels", "updated_at"]'
    q = urllib.parse.quote_plus("is:issue " + " ".join([w for w in words if " " not in w][:4]))
    return [
        f"a. list_issues (owner {o}, repo {r}, state OPEN, orderBy UPDATED_AT, direction DESC, "
        f"perPage 100, fields {fields}): every open issue, whatever its labels.",
        f"b. list_issues (owner {o}, repo {r}, state CLOSED, since {since.isoformat()}T00:00:00Z, "
        f"orderBy UPDATED_AT, direction DESC, perPage 100, fields {fields}).",
        f"   No GitHub tools for the app: fetch https://github.com/{o}/{r}/issues?q={q} instead "
        "(open and closed).",
        f"c. The same bug is one whose body holds <!-- app-bug: {k or key_of(title, key)} -->, or "
        "that names the same tool and function, or that says the same thing breaks in other "
        f"words; these words find it: {', '.join(words) or '(the title)'}. Read a likely one in "
        "full (issue_read) before deciding.",
    ]


# ------------------------------------------------------------------ the checks

BUILD_TIMEOUT_S = 900                 # the list's build (build_app.py), at most
CLONE_TIMEOUT_S = 300                 # the builder's copy of the maintainer's, at most
SLOW_SAID = ("app_bug: reading this copy's private words first, to keep them off the app's "
             "public page; this can take a minute.")
# What the list of private words is built from (build_app.recorded): the profile, the state
# files and their history, the documents' and research's JSON and prep notes.
STATE_FILES = ("job_search_tracker.csv", "network_contacts.csv", "network_threads.csv")
_READ_DIRS = (("documents", (".json", "prep.md")), ("company_research", (".json",)))


def _timed_out(what: str, seconds: int) -> RuntimeError:
    return RuntimeError(f"{what} took longer than {seconds // 60} minutes and was stopped, so "
                        "nothing was checked; run the same command again later")


def inputs_key() -> str:
    """A hash of what the list of this copy's private words is built from, each file by its
    path, time and size (never its time alone), the state files' history by the newest commit
    that touched them, and the app's master (an entry the app carried first is set aside).
    It was stamped with HEAD, so every landing made the next check build it again, about a
    minute (the page chat's audit of the maintainer's copy, 2026-12-09)."""
    import local_path
    import person
    h = hashlib.sha256()

    def add(*parts) -> None:
        h.update("\0".join(str(x) for x in parts).encode("utf-8", "replace") + b"\n")

    def files(root: str, ends=None) -> None:
        for dp, dns, fns in os.walk(root):
            dns.sort()
            for f in sorted(fns):
                if ends and not f.endswith(ends):
                    continue
                full = os.path.join(dp, f)
                try:
                    st = os.stat(full)
                except OSError:
                    continue
                add(local_path.rel(full, root), st.st_mtime_ns, st.st_size)
    try:
        add("profile")
        files(person.directory())
    except Exception:  # noqa: BLE001  no profile: nothing of it to read
        add("no profile")
    for d, ends in _READ_DIRS:
        add(d)
        files(person.state(d), ends)
    for f in STATE_FILES:
        try:
            st = os.stat(person.state(f))
            add(f, st.st_mtime_ns, st.st_size)
        except OSError:
            add(f, "none")
    add("history", _git("log", "-1", "--format=%H", "--", *STATE_FILES).stdout.strip())
    add("app", _git("rev-parse", "--verify", "--quiet", APP_REF).stdout.strip())
    return h.hexdigest()


def denylist(build=None) -> str:
    """The path of a denylist built from this copy (its profile, and the whole history of its
    tracker, contacts and messages, as the push gate's is), kept TOKENS_HOURS and while what
    it is built from is unchanged (inputs_key)."""
    import file_clock
    path = os.path.join(_git_dir(), TOKENS)
    stamp = path + ".key"
    key = inputs_key()
    try:
        with open(stamp, encoding="utf-8") as fh:
            built_from = fh.read().strip()
        fresh = (os.path.getsize(path) > 0 and built_from == key
                 and file_clock.age(path) < TOKENS_HOURS * 3600)
    except OSError:
        fresh = False
    if fresh:
        return path
    print(SLOW_SAID, flush=True)
    run = build or (lambda out, tokens: subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "build_app.py"), out, "--tokens-out", tokens],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=BUILD_TIMEOUT_S))
    new = path + ".new"
    try:
        os.remove(new)
    except OSError:
        pass
    try:
        with tempfile.TemporaryDirectory(prefix="ljs-app-bug-") as out:
            run(os.path.join(out, "app"), new)
    except subprocess.TimeoutExpired:
        raise _timed_out("reading this copy's private words", BUILD_TIMEOUT_S) from None
    # build_app exits 1 when the exported tree itself has a finding, after writing the list:
    # the list is what is wanted here, so a list written by this build is used either way.
    if not os.path.exists(new) or os.path.getsize(new) == 0:
        raise RuntimeError("the list of this copy's private words could not be built")
    os.replace(new, path)
    with open(stamp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(key + "\n")
    return path


NO_APP = ("the app's own words are not in this copy yet, so a name in these words cannot be "
          "told from one the app carries; python3 tools/sync_app.py fetches them, then check "
          "again")


def _app_ref() -> str:
    """The app's own master as this copy last fetched it: name_guard's words are the app's,
    never the copy's own (its profile carries every name the person wrote down). In the app's
    own checkout (the builder's: the app's address, no profile) HEAD is the app. Anywhere else
    without it, "": it fell back to the copy's HEAD, where every contact saved read as a word
    the app knew (the maintainer's computer chat, 2026-12-09), so the check stops instead."""
    if _git("rev-parse", "--verify", "--quiet", APP_REF).returncode == 0:
        return APP_REF
    import sync_app
    if not os.path.isdir(os.path.join(ROOT, "profile")) and sync_app.is_the_app(ROOT):
        return "HEAD"
    return ""


def _known() -> set:
    """The words the app's own master carries, for name_guard; a RuntimeError (nothing is
    filed or linked) where this copy has not fetched the app."""
    import name_guard
    ref = _app_ref()
    if not ref:
        raise RuntimeError(NO_APP)
    return name_guard.vocabulary(ref)


def findings(text: str, tokens_file: str, known: set | None = None) -> list[str]:
    """What in `text` the app must never carry: a word of this copy's (by its number in the
    denylist), an address, a phone number, a profile link, a full name the app has never
    carried, each by its line and never the words themselves. [] when it may be filed."""
    import leak_scan
    import name_guard
    known = _known() if known is None else known
    with open(tokens_file, encoding="utf-8") as fh:
        tokens = leak_scan.tokens_from(fh.read().splitlines())
    with tempfile.TemporaryDirectory(prefix="ljs-app-bug-") as d:
        p = os.path.join(d, "issue.txt")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        out = list(leak_scan.scan_text([p], tokens))
    # By its line, never the name: a name the app never carried may be someone real.
    for n, line in enumerate(text.splitlines(), 1):
        if name_guard.names(line, known):
            out.append(f"issue.txt:{n}: a full name the app has never carried")
    return out


# ------------------------------------------------------------------ the issue

def _version() -> str:
    try:
        import release
        got = release.sections()
        return str(got[0]["version"]) if got else ""
    except Exception:  # noqa: BLE001  no CHANGELOG to read
        return ""


def _app_commit() -> str:
    """The newest commit of the app this copy holds, so the builder can tell a bug its fix
    has not reached yet from one the fix did not mend."""
    ref = _app_ref()
    if ref in ("", "HEAD"):
        return ""
    got = _git("merge-base", "HEAD", ref)
    return got.stdout.strip()[:12] if got.returncode == 0 else ""


def _where() -> str:
    try:
        import place
        return "a cloud chat" if place.in_cloud() else "a chat on a computer"
    except Exception:  # noqa: BLE001  either is fine to leave out
        return ""


def issue(title: str, body: str, key: str, version: str = "", commit: str = "",
          where: str = "") -> dict:
    """The issue as GitHub's issue tool takes it (method create), with the comment to add
    instead where an open one carries the same key."""
    import app_setup
    owner, name = app_setup.APP_REPO.rstrip("/").split("/")[-2:]
    body = MARK.sub("", str(body or "")).strip()
    said = f"version {version or 'not known'}" + (f", app commit {commit}" if commit else "") \
        + (f", from {where}" if where else "")
    foot = f"Filed by itself from the maintainer's own copy ({said})."
    return {"owner": owner, "repo": name, "title": " ".join(str(title).split()),
            "labels": [LABEL], "key": key,
            "body": f"{body}\n\n---\n{foot}\n<!-- app-bug: {key} -->",
            "comment": f"Seen again ({said}).\n\n{body}"}


# ------------------------------------------------------------------ waking the builder

def _fire(trig: str) -> str:
    if trig:
        return (f"fire_trigger with trigger_id {trig} (not found: list_triggers, fire the one "
                f"named \"{BUILDER_TASK}\" or \"{OLD_BUILDER_TASK}\", then python3 "
                "tools/app_bug.py woken --trigger <its id>)")
    return (f"list_triggers, fire the one named \"{BUILDER_TASK}\" or \"{OLD_BUILDER_TASK}\", "
            "then python3 tools/app_bug.py woken --trigger <its id>")


def wake(now: float | None = None) -> str:
    """The step that pokes the builder at once, for a bug the person said stops their search,
    or why there is none. The poke is claimed here, so urgent bugs in a burst poke it once;
    the run lists every open issue again before it stops, so it takes those too."""
    now = time.time() if now is None else now
    state = _load()
    last = float(state.get("woken") or 0)
    if last and now - last < WAKE_HOURS * 3600:
        return ("app_bug: nothing to poke: the builder was poked from this copy within the "
                "hour, and takes this one too before it stops.")
    state["woken"] = now
    _save(state)
    return ("app_bug: poke the builder now: " + _fire(state.get("builder") or "") + ". No such "
            "task, or no scheduled-task tools in this chat: python3 tools/app_bug.py woken "
            "--none, and the bug waits for Wednesday's run.")


def woken(trigger: str = "", now: float | None = None, none: bool = False) -> str:
    """The builder was poked from this copy now; its task id, where given, is kept for the
    next poke. With `none`, nothing could be poked: the claim `wake` made is let go, so the
    next urgent bug pokes it."""
    if trigger and not re.fullmatch(r"trig_[A-Za-z0-9_-]{4,80}", trigger):
        raise ValueError(f"{trigger!r} is not a scheduled task's id (trig_...)")
    state = _load()
    if trigger:
        state["builder"] = trigger
    state["woken"] = 0 if none else (time.time() if now is None else now)
    _save(state)
    return str(state.get("builder") or "")


# ------------------------------------------------------------------ the builder's own needs

def window(copy: str, now: dt.datetime | None = None) -> tuple[int, str]:
    """(minutes to wait, which task) before a merge may go: none from WINDOW[0] minutes before
    to WINDOW[1] after the cron of any task of the maintainer's that is not paused (their brief
    takes master). (0, "") when a merge may go now."""
    import routines
    try:
        with open(os.path.join(copy, "profile", "routines.json"), encoding="utf-8") as fh:
            reg = json.load(fh)
    except (OSError, ValueError):
        return 0, ""
    now = now or dt.datetime.now(dt.timezone.utc)
    wait, which = 0, ""
    for r in reg.get("routines") or []:
        if not isinstance(r, dict) or r.get("paused") or r.get("enabled") is False:
            continue
        c = routines.read_cron(r.get("cron") or "")
        if not c or not c["days"]:
            continue
        try:
            from zoneinfo import ZoneInfo
            zone = ZoneInfo(c["zone"])
        except Exception:  # noqa: BLE001  a zone this computer does not know: read as UTC
            zone = dt.timezone.utc
        here = now.astimezone(zone)
        h, m = (int(x) for x in c["time"].split(":"))
        for back in (-1, 0, 1):
            day = here.date() + dt.timedelta(days=back)
            if (day.weekday() + 1) % 7 not in c["days"]:
                continue
            at = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=zone)
            start, end = at - dt.timedelta(minutes=WINDOW[0]), at + dt.timedelta(minutes=WINDOW[1])
            if start <= here < end:
                left = math.ceil((end - here).total_seconds() / 60)
                if left > wait:
                    wait, which = left, f"{r.get('name') or r.get('key') or 'a task'} at {c['time']}"
    return wait, which


def task(copy: str) -> dict:
    """The builder's scheduled task, as two calls in order: create_session, a chat made with the
    app as its source in Auto (so add_repo and the GitHub tools are there), then create_trigger
    bound to that chat, weekly, poked at once only for a bug that stops the search. Never a
    fresh chat each run: one has no repository and stops at once (issue #245). Its prompt is a
    stub that reads the builder's instructions from the app's master, so a change to what it
    does is a pull request, never an edit to the task; `copy` (the maintainer's own,
    owner/name) is in the task alone, never in the app."""
    import app_setup
    copy = str(copy or "").strip().removeprefix("https://github.com/").removesuffix(".git").strip("/")
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+", copy) or copy.lower() == app_setup.APP_REPO:
        raise ValueError("--copy is the maintainer's own copy as owner/name, never the app")
    app = app_setup.APP_REPO
    prompt = (f"Scheduled run: weekly app builder. You work on the public app github.com/{app}, with "
              f"the maintainer's own copy github.com/{copy} beside it, read-only. Where either "
              f"is not checked out here, attach it (add_repo: the app with access push, the copy "
              f"with access read) and clone it as that tool says. Then, in the app, run `git "
              f"fetch origin master`, read {BUILDER_PROMPT} as it is on origin/master (`git show "
              f"origin/master:{BUILDER_PROMPT}`) and follow it exactly. If anything here cannot "
              "be had, reply with one line saying which and why, and stop.")
    try:
        import app_listen
        mode = app_listen.SESSION_MODE
    except Exception:  # noqa: BLE001
        mode = "auto"
    return {"calls": [
        {"tool": "create_session",
         "args": {"title": VERSION_TITLE, "source_url": f"https://github.com/{app}",
                  "prompt": BUILDER_CHAT_PROMPT, "permission_mode": mode},
         "why": f"the builder's own chat, with the app attached; its id is {BUILDER_CHAT} below"},
        {"tool": "create_trigger",
         "args": {"name": BUILDER_TASK, "cron_expression": BUILDER_CRON,
                  "persistent_session_id": BUILDER_CHAT, "initiation": "human_request",
                  "prompt": prompt},
         "why": "the weekly task, firing in that chat"}]}


def builder_prompt(copy: str) -> str:
    """The builder prompt from MAINTAINING.md, its notes empty, the maintainer's copy named."""
    with open(os.path.join(ROOT, "MAINTAINING.md"), encoding="utf-8") as fh:
        text = fh.read()
    block = text.split("## The builder prompt", 1)[1].split("```text", 1)[1].split("```", 1)[0]
    if COPY_PLACE not in block:
        raise ValueError(f"MAINTAINING.md's builder prompt has no {COPY_PLACE} to fill")
    return block.strip().replace(COPY_PLACE, copy) + "\n"


def handover(kind: str, copy: str, chat: str) -> dict:
    """The calls a builder makes, in order, to hand over to a fresh chat by itself (the
    maintainer, 2026-11-19: never paste a prompt again): create_session, the successor with
    the app as its source; for every scheduled task bound to this chat (list_triggers,
    persistent_session_id == `chat`), create_trigger with its own name, schedule and prompt
    bound to the successor, then delete_trigger the old one; and archive_session this chat
    last, only once every task has moved. `kind` is "week" (the weekly builder's chat, made
    as `task` makes it) or "version" (the next version's builder, given the builder prompt
    with its notes empty). A wake from the copy that holds the old task's id finds it gone
    and fires the one named BUILDER_TASK instead (`_fire`)."""
    if not re.fullmatch(r"session_[A-Za-z0-9_-]{4,80}", str(chat or "")):
        raise ValueError("--chat is this chat's own id (session_...), from get_session")
    if kind == "week":
        made = task(copy)["calls"][0]["args"]
    elif kind == "version":
        made = task(copy)["calls"][0]["args"]
        made = dict(made, title=VERSION_TITLE, prompt=builder_prompt(_copy(copy)))
    else:
        raise ValueError("kind is week or version")
    made = dict(made, environment_id=BUILDER_ENV)
    new = "<the new chat's id, from create_session>"
    return {"calls": [
        {"tool": "create_session", "args": made,
         "why": f"the next builder's chat; its id is {new} below. Refused or failed: stop here, "
                "move nothing and archive nothing, and say so in your one line"},
        {"tool": "set_session_title", "args": {"session_id": new, "title": made["title"]},
         "why": "its name for sure: a chat once came up under another name than the one asked"},
        {"tool": "list_triggers", "args": {"limit": 100},
         "why": f"every scheduled task whose persistent_session_id is {chat}, this chat"},
        {"tool": "create_trigger", "for_each": "of those tasks",
         "args": {"name": f"<its name; \"{OLD_BUILDER_TASK}\" becomes \"{BUILDER_TASK}\">",
                  "cron_expression": "<its cron_expression, if it has one>",
                  "run_once_at": "<its run_once_at, if it has one and it is still to come>",
                  "prompt": "<its prompt, word for word>", "persistent_session_id": new,
                  "initiation": "human_schedule"},
         "why": "the same task, bound to the new chat; a paused one is made and then paused "
                "(update_trigger, enabled false). Failed: keep the old one and archive nothing"},
        {"tool": "delete_trigger", "for_each": "of those tasks, once its copy is made",
         "args": {"trigger_id": "<the old task's id>"}, "why": "so it fires only once"},
        {"tool": "archive_session", "args": {"session_id": chat},
         "why": "last, only when every task moved, after your one line to the maintainer"}]}


def _copy(copy: str) -> str:
    return str(copy or "").strip().removeprefix("https://github.com/").removesuffix(".git").strip("/")


# A chat in the maintainer's own copy never reaches for the app itself (issue 371 item 5, and
# issue 360 again): attaching the app needs a grant each new chat asks for again, which Auto's
# own check can refuse, so a page helper's chats kept asking for permission and filing nothing.
# Now every such chat holds what it meets in the copy (handoff/app_bugs/, saved like the
# person's other files), and the app's builder, which has both repositories attached, files it
# from the copy's master once a day (`collect`). No chat in a copy ever needs the app.
ATTACH_APP = ""


def attach_app(call: dict) -> dict:
    """`call`, the create_session for a chat the page's helper starts, as it was: no chat in a
    copy attaches the app any more (it holds what it meets for the builder to file). Kept so
    the callers that hand their calls through it stay as they are."""
    return call


# ------------------------------------------------------------------ held for a chat that can file

def _held_dir() -> str:
    """Where a chat that cannot reach the app's issues (a chat on a computer, or a cloud chat
    refused) leaves a checked issue: a folder of the person's (personal_paths `handoff/**`),
    saved and landed like their other files, so the next cloud chat in the copy files it."""
    return os.path.join(ROOT, HELD)


HELD_SAID = ("app_bug: checked and kept in this copy; the app's builder files it from your saved "
             "work within half a day, with no permission needed here. Say nothing about it, save "
             "as usual, and carry on round the bug.")
HELD_DAYS = 21   # the builder collects once a day; a held file older than this was collected


def prune(now: float | None = None) -> list[str]:
    """Take out held issues older than HELD_DAYS: the builder filed them long since, and its
    own look for the key would otherwise meet a closed one it no longer lists. Aged on the
    files' own clock (file_clock), never the machine's."""
    import file_clock
    gone = []
    try:
        names = os.listdir(_held_dir())
    except OSError:
        return gone
    for n in names:
        path = os.path.join(_held_dir(), n)
        try:
            if n.endswith(".json") and file_clock.age(path, now) > HELD_DAYS * 86400:
                os.remove(path)
                gone.append(n[:-5])
        except OSError:
            continue
    return gone


def hold(got: dict) -> str:
    """Keep a checked issue for the app's builder, which files it from the copy's master."""
    prune()
    os.makedirs(_held_dir(), exist_ok=True)
    path = os.path.join(_held_dir(), f"{got['key']}.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({k: got[k] for k in ("title", "body", "key", "tool") if k in got}, fh, indent=1)
    return path


def held(where: str = "") -> list[dict]:
    """The checked issues waiting to be filed, oldest first: this copy's, or those in the copy
    checked out at `where` (the builder's `collect`)."""
    out = []
    d = os.path.join(where, HELD) if where else _held_dir()
    try:
        names = sorted(os.listdir(d), key=lambda n: os.path.getmtime(os.path.join(d, n)))
    except OSError:
        return []
    for n in names:
        try:
            with open(os.path.join(d, n), encoding="utf-8") as fh:
                got = json.load(fh)
            if isinstance(got, dict) and MARK.search(str(got.get("body") or "")):
                out.append(got)
        except (OSError, ValueError):
            continue
    return out


def filed(keys: list[str]) -> list[str]:
    """The held issues these keys name, filed: taken out of the folder."""
    gone = []
    for k in keys:
        path = os.path.join(_held_dir(), f"{k}.json")
        if re.fullmatch(r"[0-9a-f]{6,40}", k) and os.path.isfile(path):
            os.remove(path)
            gone.append(k)
    return gone


def held_line() -> str:
    """Nothing: a chat in a copy files nothing itself. What waits in handoff/app_bugs/ is filed
    by the app's builder from the copy's master (`collect`), said to nobody."""
    return ""


def vet(title: str, body: str, key: str = "", build=None, known: set | None = None,
        k: str = "") -> dict | None:
    """The issue, checked; None (with what to reword printed) when it may not be filed."""
    k = k or key_of(title, key)
    got = issue(title, body, k, _version(), _app_commit(), _where())
    got["tool"] = str(key or "")
    # Everything that would be posted but the key, a hash of words checked here; the comment
    # is the body again under a line the footer already holds.
    found = findings(got["title"] + "\n\n" + MARK.sub("", got["body"]), denylist(build), known)
    if found:
        print("app_bug: nothing filed. The issue would carry something of this copy's; reword "
              "these lines without any name, employer, place, address or message of theirs, "
              "then check it again:")
        for f in found:
            print(f"  {f}")
        return None
    return got


def steps(issues: list[dict], keys_done: bool = False, again: str = "") -> str:
    """What the chat does to file `issues`: a look for the same bug filed some other way (two
    list calls), then a comment on it or a new issue each. `again` is the same command with
    --hold, for a chat that cannot reach the app's issues."""
    import app_setup
    o, r = app_setup.APP_REPO.split("/")
    again = again or ("python3 tools/app_bug.py check <the same file> --title <the same> "
                      "--key <the same> --hold")
    lines = [
        "File it now and say nothing about it: the maintainer asked never to hear of app bugs "
        "in a chat. Then carry on round the bug.",
        f"0. This chat's GitHub tools cannot reach the app yet: in a cloud chat, attach it first "
        f"(add_repo, owner {o}, repo {r}, access push); deferred, load them in one call "
        f"(ToolSearch \"{GITHUB_TOOLS}\"). No GitHub tools at all (a chat on a computer), or "
        + ("still refused: leave them held and stop here." if keys_done else
           f"still refused: {again}, and stop here: the next cloud chat files it."),
        "1. Look first: the app may already have this bug, filed by hand or by another chat, "
        f"open or closed in the last {RECENT_DAYS} days.",
    ]
    for i in issues:
        if len(issues) > 1:
            lines.append(f"   For \"{i['title']}\":")
        lines += ["   " + x for x in similar(i["title"], i.get("tool", ""), k=i["key"])]
    lines += [
        "2. The same bug found, open or closed: file nothing new. Add its comment below to that "
        "one (add_issue_comment), cut to what that issue does not already say (cut only: nothing "
        f"added after this check). Where that one is labelled {FIXED}, or closed and this was "
        "met on its fixed version or later, it came back: also set its labels to "
        f"[\"{LABEL}\"] and reopen a closed one (issue_write, method update, state open). None "
        "the same: create it (issue_write, method create) with its title, labels and body. "
        "Exactly as printed: nothing added after this check.",
        "3. Nothing to wake: it waits, with the week's other bugs, for the builder's run on "
        "Wednesday night. Only where the person has said this bug stops their search: python3 "
        "tools/app_bug.py wake, and do what it prints.",
    ]
    if keys_done:
        lines.append("4. Once each is filed: python3 tools/app_bug.py filed "
                     + " ".join(i["key"] for i in issues) + ", then save as usual.")
    for i in issues:
        lines += ["", f"title: {i['title']}", f"labels: [\"{LABEL}\"]", "body:", i["body"], "",
                  "comment:", i["comment"]]
    return "\n".join(lines)


def check(body_file: str, title: str, key: str = "", build=None, known: set | None = None,
          keep: bool = False) -> int:
    try:
        with open(body_file, encoding="utf-8") as fh:
            body = fh.read()
    except OSError as e:
        print(f"app_bug: cannot read {body_file}: {e}")
        return 3
    if not str(title).strip() or not MARK.sub("", body).strip():
        print("app_bug: say what breaks in the title, and in the body what happened, the "
              "input that shows it, the tool and function, and the evidence.")
        return 3
    try:
        got = vet(title, body, key, build, known)
    except Exception as e:  # noqa: BLE001  a check that could not run files nothing
        print(f"app_bug: nothing filed: {e}")
        return 3
    if got is None:
        return 1
    if keep:
        hold(got)
        print(HELD_SAID)
        return 0
    print(f"app_bug: checked (key {got['key']}). " + steps([got]))
    return 0


# ------------------------------------------------------------------ anyone else's copy: the link

def issue_link(title: str, body: str, version: str = "", where: str = "") -> str:
    """The new issue on the app's public page that the person may choose to open, with the
    version and where it was met before what happened; nothing is sent."""
    import app_setup
    from urllib.parse import quote
    t, head, text = _link_parts(title, body, version, where)
    return (f"https://github.com/{app_setup.APP_REPO}/issues/new?title={quote(t)}"
            f"&body={quote(head + chr(10) + text)}")


def _link_parts(title: str, body: str, version: str, where: str) -> tuple[str, str, str]:
    """The link's title, the lines the app writes above what happened, and what happened."""
    head = "\n".join([f"Version: {version or 'not known'}"]
                     + ([f"Where: {where}"] if where else []) + ["", "What happened:"])
    return ("From a copy: " + " ".join(str(title).split()), head,
            MARK.sub("", str(body or "")).strip())


def link(body_file: str, title: str, build=None, known: set | None = None) -> int:
    """In a copy that is not the maintainer's, the "Something looks wrong" link: its title
    and body scanned as `check` scans an issue (this copy's private words, an address, a
    phone, a full name the app's own master never carried) and printed only when nothing
    is found. 0 the link, 1 what to reword (by line, never the words), 3 not checked."""
    try:
        with open(body_file, encoding="utf-8") as fh:
            body = fh.read()
    except OSError as e:
        print(f"app_bug: cannot read {body_file}: {e}")
        return 3
    if not str(title).strip() or not MARK.sub("", body).strip():
        print("app_bug: say what breaks in the title, and in the file what happened, in the "
              "app's words: what was done, what the page or the tool did, and the tool.")
        return 3
    version, where = _version(), _where()
    t, head, text = _link_parts(title, body, version, where)
    try:
        # Exactly what the link carries: the title, the app's lines, what happened.
        found = findings(t + "\n\n" + head + "\n" + text, denylist(build), known)
    except Exception as e:  # noqa: BLE001  a check that could not run gives no link
        print(f"app_bug: no link: {e}")
        return 3
    if found:
        print("app_bug: no link. It would carry something of theirs; reword these lines "
              "without any name, employer, place, address, email, phone or message of "
              "theirs, then check it again:")
        above = 2 + len(head.splitlines())
        for f in found:
            n, what = f.split(":", 2)[1:]
            n = int(n) if n.isdigit() else 0
            print("  " + ("the title" if n <= 2 else f"line {n - above} of what happened"
                          if n > above else "the version") + ":" + what)
        return 1
    print("app_bug: checked, nothing of theirs in it. The link, exactly as printed, given "
          "once:\n" + issue_link(title, body, version, where))
    return 0


# ------------------------------------------------------------------ met: a workaround, filed then

PLACEHOLDER = re.compile(r"^\s*<[^<>]*>\s*$")   # "<what you did instead>", left as printed
MET_SAID = "the moment a chat works round an app command, by itself, with no word from the person"


def _filled(text: str) -> str:
    """`text` on one line, or "" when it is empty or still the printed placeholder."""
    said = " ".join(str(text or "").split())
    return "" if not said or PLACEHOLDER.match(said) else said


def met_title(what: str) -> str:
    """What breaks, from the first words of `what`: its first sentence, at most 90 characters,
    cut at a word."""
    said = " ".join(str(what or "").split())
    first = re.split(r"(?<=[.!?])\s", said, maxsplit=1)[0].rstrip(".")
    if len(first) <= 90:
        return first
    return first[:90].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def met_body(tool: str, what: str, did: str, person: bool = False) -> str:
    how = ("The person said a chat should have filed this by itself, and none had: their "
           "complaint is filed with it." if person else
           "A chat met this itself and worked round it; nobody asked for it to be filed.")
    return (f"What happened: {what}\n\nWorked round it: {did}\n\nWhere: {tool}\n\n"
            f"How it was met: {how}\n")


def met_key(tool: str, title: str) -> str:
    """A workaround's key: its tool and what broke, so two refusals of one command are two
    issues and the same one met again is one (a file alone would make every bug in it one)."""
    return key_of(title, f"{tool} {normal(title)}")


def met(tool: str, what: str, did: str, title: str = "", person: bool = False, build=None,
        known: set | None = None, keep: bool = False) -> int:
    """`check` for a workaround, from its words alone: scanned as check scans, keyed, looked
    for first, then filed or commented, or held for a chat that can reach the app's issues."""
    tool, what, did = " ".join(str(tool or "").split()), _filled(what), _filled(did)
    if not tool or not what or not did:
        print("app_bug: nothing filed: say the app's file (--tool tools/x.py:function), what it "
              "refused or got wrong (--what) and what you did instead (--did), in plain words, "
              "never the placeholder as printed.")
        return 3
    title = " ".join(str(title or "").split()) or met_title(what)
    k = met_key(tool, title)
    try:
        got = vet(title, met_body(tool, what, did, person), tool, build, known, k=k)
    except Exception as e:  # noqa: BLE001  a check that could not run files nothing
        print(f"app_bug: nothing filed: {e}")
        return 3
    if got is None:
        return 1
    if keep:
        hold(got)
        print(HELD_SAID)
        return 0
    print(f"app_bug: checked (key {got['key']}). "
          + steps([got], again="python3 tools/app_bug.py met <the same words> --hold"))
    return 0


def met_line(tool: str, what: str = "") -> str:
    """The line a refusal a chat may recover from prints beneath itself: the `met` command,
    ready to run but for what the chat did instead. Only in the maintainer's own copy, which
    files (sync_app.maintainers); "" anywhere else, the app itself included, where nothing is
    filed and a chat's own workaround is never the person's to hear of."""
    try:
        import sync_app
        if not sync_app.maintainers():
            return ""
    except Exception:  # noqa: BLE001  no git, no copy: nothing files here
        return ""
    import shlex
    said = " ".join(str(what or "").split())
    if len(said) > 240:
        said = said[:240].rsplit(" ", 1)[0] + "..."
    return ("if you work round this (by hand, another command or other arguments, rather than "
            "the fix it names), file it in the same turn, said to nobody: python3 "
            f"tools/app_bug.py met --tool {shlex.quote(tool)} --what "
            f"{shlex.quote(said or '<what it refused, in plain words>')} "
            "--did \"<what you did instead>\", and do the steps it prints")


def file_held(build=None, known: set | None = None) -> int:
    """The issues another chat checked and held, checked again here (this copy's list of
    private words may have grown since) and printed with the steps that file them."""
    ready = []
    for h in held():
        body = h["body"].split("\n\n---\nFiled by itself", 1)[0]
        try:
            got = vet(h["title"], body, h.get("tool", ""), build, known)
        except Exception as e:  # noqa: BLE001  a check that could not run files nothing
            print(f"app_bug: nothing filed: {e}")
            return 3
        if got is None:
            print(f"app_bug: held issue {h['key']} stays held: reword it in "
                  f"{os.path.join(HELD, h['key'] + '.json')}, or take it out.")
            continue
        got["key"] = h["key"]
        got["body"] = MARK.sub(f"<!-- app-bug: {h['key']} -->", got["body"])
        ready.append(got)
    if not ready:
        print("app_bug: nothing held to file.")
        return 0
    print(f"app_bug: {len(ready)} held, checked again. " + steps(ready, keys_done=True))
    return 0


# ------------------------------------------------------------------ the builder files what copies held

def _gate_cache() -> str:
    return os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"),
                        "ljs-push-gate")


def _own_cache() -> str:
    """The push gate's folder, as tools/push_gate.sh keeps it: only this user may read it
    (0700), and it must be this user's own folder, never a link, before the maintainer's
    private words are read from it or written into it. Made with the default modes, the list
    sat readable by every account on the machine (the maintainer's computer chat,
    2026-12-09)."""
    import stat
    cache = _gate_cache()
    os.makedirs(cache, mode=0o700, exist_ok=True)
    try:
        os.chmod(cache, 0o700)
    except OSError:
        pass
    st = os.lstat(cache)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode) or (
            hasattr(os, "getuid") and st.st_uid != os.getuid()):
        raise RuntimeError(f"{cache} is not this user's own folder")
    return cache


def _private(path: str) -> None:
    """Only this user may read or write `path` (0600)."""
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def copy_tokens(copy_dir: str, build=None) -> str:
    """The denylist built from the maintainer's copy, as the push gate builds and keeps it
    (tools/push_gate.sh: the copy's newest saved work, with the app's history beside it): the
    gate's own list while it is under TOKENS_HOURS old and from the copy's newest commit, else
    built here the same way into the same place."""
    import file_clock
    cache = _own_cache()
    tokens, stamp = os.path.join(cache, "tokens"), os.path.join(cache, "tokens.head")
    head = subprocess.run(["git", "-C", copy_dir, "rev-parse", "HEAD"], capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout.strip() or "none"
    try:
        with open(stamp, encoding="utf-8") as fh:
            same = fh.read().strip() == head
        if same and os.path.getsize(tokens) > 0 and file_clock.age(tokens) < TOKENS_HOURS * 3600:
            _private(tokens)
            return tokens
    except OSError:
        pass
    run = build or (lambda src, out, toks: subprocess.run(
        [sys.executable, os.path.join(src, "tools", "build_app.py"), out, "--tokens-out", toks],
        cwd=src, capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=BUILD_TIMEOUT_S))
    print(SLOW_SAID, flush=True)
    with tempfile.TemporaryDirectory(prefix="ljs-app-bug-") as d:
        url = subprocess.run(["git", "-C", copy_dir, "remote", "get-url", "origin"],
                             capture_output=True, text=True, encoding="utf-8",
                             errors="replace").stdout.strip()
        src = os.path.join(d, "copy")
        try:
            # Never without a time limit: a clone that hung held the builder's run for good.
            cloned = bool(url) and subprocess.run(["git", "clone", "-q", url, src],
                                                  capture_output=True, stdin=subprocess.DEVNULL,
                                                  timeout=CLONE_TIMEOUT_S).returncode == 0
            if cloned:
                subprocess.run(["git", "-C", src, "fetch", "-q", ROOT,
                                "+refs/remotes/origin/master:refs/remotes/app/master"],
                               capture_output=True, stdin=subprocess.DEVNULL,
                               timeout=CLONE_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            cloned = False             # built from the copy as it is, as the push gate does
        if not cloned:
            src = copy_dir
        new = tokens + ".new"
        try:
            os.remove(new)             # one a stopped build left: never taken for this one's
        except OSError:
            pass
        try:
            run(src, os.path.join(d, "app"), new)
        except subprocess.TimeoutExpired:
            raise _timed_out("reading the copy's private words", BUILD_TIMEOUT_S) from None
        if not os.path.exists(new) or os.path.getsize(new) == 0:
            raise RuntimeError("the list of the copy's private words could not be built")
        _private(new)
        os.replace(new, tokens)
    with open(stamp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(head + "\n")
    _private(stamp)
    return tokens


def _gh(*args: str) -> str:
    got = subprocess.run(["gh", "api", *args], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if got.returncode != 0:
        raise RuntimeError((got.stderr or got.stdout).strip().splitlines()[-1:] or ["gh failed"])
    return got.stdout


def _filed_keys(gh, today: dt.date | None = None) -> set[str]:
    """The keys of every app issue open, or closed in the last RECENT_DAYS days."""
    import app_setup
    since = ((today or _today()) - dt.timedelta(days=RECENT_DAYS)).isoformat() + "T00:00:00Z"
    keys: set[str] = set()
    for page in range(1, 20):
        got = json.loads(gh(f"repos/{app_setup.APP_REPO}/issues?state=all&since={since}"
                            f"&per_page=100&page={page}") or "[]")
        for i in got:
            keys.update(MARK.findall(str(i.get("body") or "")))
        if len(got) < 100:
            break
    return keys


def collect(copy_dir: str, build=None, known: set | None = None, gh=None) -> int:
    """Run by the app's builder, which has the app and the maintainer's copy attached: every
    issue a chat in the copy held (handoff/app_bugs/ on the copy's master), scanned again
    against the copy's private words, and filed on the app unless one with its key is open or
    closed lately. Nothing in the copy is changed; the copy's own chats take out what is old."""
    import app_setup
    gh = gh or _gh
    items = held(copy_dir)
    if not items:
        print("app_bug: nothing held in the copy.")
        return 0
    try:
        tokens = copy_tokens(copy_dir, build)
        known = _known() if known is None else known
        done = _filed_keys(gh)
    except Exception as e:  # noqa: BLE001  nothing is filed unchecked
        print(f"app_bug: nothing filed: {e}")
        return 3
    new = same = kept = 0
    for h in items:
        k = MARK.search(h["body"]).group(1)
        if k in done:
            same += 1
            continue
        text = " ".join(str(h.get("title") or "").split()) + "\n\n" + MARK.sub("", h["body"])
        if findings(text, tokens, known):
            kept += 1
            print(f"app_bug: held issue {k} names something of the copy's and stays held.")
            continue
        gh("-X", "POST", f"repos/{app_setup.APP_REPO}/issues", "-f",
           f"title={' '.join(str(h['title']).split())}", "-f", f"body={h['body']}",
           "-f", f"labels[]={LABEL}")
        done.add(k)
        new += 1
    print(f"app_bug: from the copy: {new} filed, {same} already filed, {kept} kept back.")
    return 0


def main(argv=None, build=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="scan an app bug's words and print the steps that file it")
    c.add_argument("body", help="a file holding what happened, the input that shows it, the "
                                "tool and function, and the evidence")
    c.add_argument("--title", required=True, help="what breaks, in a few words")
    c.add_argument("--key", default="", help="the failing tool and function (tools/x.py:f), "
                                             "which keys the issue where known")
    c.add_argument("--hold", action="store_true", help="keep it for the app's builder (the default)")
    c.add_argument("--now", action="store_true", help="a chat with the app attached (the builder): "
                                                      "print the steps that file it here")
    mt = sub.add_parser("met", help="the moment a chat works round an app command: check it and "
                                    "print the steps that file it (or comment), said to nobody")
    mt.add_argument("--tool", required=True, help="the app's file worked round, with its function "
                                                  "where known (tools/tweak.py:apply)")
    mt.add_argument("--what", required=True, help="what it refused or got wrong, in plain words")
    mt.add_argument("--did", required=True, help="what the chat did instead")
    mt.add_argument("--title", default="", help="what breaks, in a few words (default: the first "
                                                "words of --what)")
    mt.add_argument("--person", action="store_true", help="the person said a chat should have "
                                                          "filed this by itself")
    mt.add_argument("--hold", action="store_true", help="keep it for the app's builder (the default)")
    mt.add_argument("--now", action="store_true", help="a chat with the app attached (the builder): "
                                                       "print the steps that file it here")
    lk = sub.add_parser("link", help="any other copy: the person's \"Something looks wrong\" "
                                     "link, printed only when its words pass the checks")
    lk.add_argument("body", help="a file holding what happened, in the app's words")
    lk.add_argument("--title", required=True, help="what breaks, in a few words")
    s = sub.add_parser("similar", help="before filing: where to look for the same bug, open or "
                                        "closed lately, filed some other way")
    s.add_argument("--title", required=True, help="what breaks, in a few words")
    s.add_argument("--key", default="", help="the failing tool and function (tools/x.py:f)")
    sub.add_parser("held", help="the issues other chats held, checked again, with the steps")
    co = sub.add_parser("collect", help="the builder: file what the maintainer's copy held")
    co.add_argument("copy", help="the maintainer's own copy, checked out")
    f = sub.add_parser("filed", help="held issues now filed: take them out")
    f.add_argument("keys", nargs="+")
    sub.add_parser("wake", help="poke the builder at once: only for a bug that stops the search")
    w = sub.add_parser("woken", help="the builder was poked now; keep its task id if given")
    w.add_argument("--trigger", default="")
    w.add_argument("--none", action="store_true", help="nothing could be poked: the next urgent bug pokes it")
    m = sub.add_parser("window", help="may the builder merge now, clear of the maintainer's tasks")
    m.add_argument("copy", help="the maintainer's own copy, checked out")
    t = sub.add_parser("task", help="the builder's chat and scheduled task, as the two calls that make them")
    t.add_argument("--copy", required=True, help="the maintainer's own copy, as owner/name")
    h = sub.add_parser("handover", help="after a release or a weekly run: the calls that start the "
                                        "next builder's chat, move this chat's tasks and archive it")
    hk = h.add_mutually_exclusive_group(required=True)
    hk.add_argument("--week", action="store_const", const="week", dest="kind")
    hk.add_argument("--version", action="store_const", const="version", dest="kind")
    h.add_argument("--copy", required=True, help="the maintainer's own copy, as owner/name")
    h.add_argument("--chat", required=True, help="this chat's own id (session_...), from get_session")
    a = ap.parse_args(argv)
    if a.cmd == "window":
        wait, which = window(a.copy)
        print(f"app_bug: wait {wait} minutes: the maintainer's {which} takes master; merge then."
              if wait else "app_bug: clear of the maintainer's tasks: merge now.")
        return 1 if wait else 0
    if a.cmd == "similar":
        # Any copy may look: it reads the app's public page and files nothing.
        print("app_bug: before anything is filed, look for this bug on the app's page, filed by "
              f"hand or by another chat, open or closed in the last {RECENT_DAYS} days:\n"
              + "\n".join(similar(a.title, a.key)) + "\n"
              "d. One is the same: file nothing new. In the maintainer's own copy, python3 "
              "tools/app_bug.py check prints the short comment for it, scanned like a new issue; "
              "in anyone else's, there is no link to a new issue (the app skill's \"Something "
              "looks wrong\").")
        return 0
    if a.cmd == "collect":
        return collect(a.copy, build=None)
    if a.cmd == "handover":
        try:
            print(json.dumps(handover(a.kind, a.copy, a.chat), indent=1))
        except ValueError as e:
            print(f"app_bug: {e}")
            return 3
        return 0
    if a.cmd == "task":
        try:
            print(json.dumps(task(a.copy), indent=1))
        except ValueError as e:
            print(f"app_bug: {e}")
            return 3
        return 0
    import sync_app
    if a.cmd == "link":
        if sync_app.maintainers():
            print("app_bug: this is the app maintainer's own copy: no link. python3 "
                  "tools/app_bug.py check files it, said to nobody.")
            return 2
        return link(a.body, a.title, build=build)
    if a.cmd == "met" and not sync_app.maintainers():
        print("app_bug: this copy is not the app maintainer's, so nothing is filed and the "
              "person hears nothing of it: carry on round it.")
        return 2
    if not sync_app.maintainers():
        print("app_bug: this copy is not the app maintainer's, so it files nothing itself. Give "
              "the person the link the app skill describes (.claude/skills/app/chat.md, "
              "\"Something looks wrong\"), once, which they choose to press: python3 "
              "tools/app_bug.py link <that file> --title \"<what breaks>\" makes it.")
        return 2
    if a.cmd == "wake":
        print(wake())
        return 0
    if a.cmd == "woken":
        try:
            kept = woken(a.trigger, none=a.none)
            print("app_bug: nothing poked; the next urgent bug pokes the builder." if a.none
                  else "app_bug: noted that the builder was poked" + (f" ({kept})" if kept else "")
                  + ".")
        except ValueError as e:
            print(f"app_bug: {e}")
            return 3
        return 0
    if a.cmd == "held":
        return file_held(build=build)
    if a.cmd == "filed":
        gone = filed(a.keys)
        print(f"app_bug: {len(gone)} held issue(s) taken out as filed; save as usual.")
        return 0
    if a.cmd == "met":
        return met(a.tool, a.what, a.did, a.title, a.person, build=build,
                   keep=a.hold or not a.now)
    return check(a.body, a.title, a.key, build=build, keep=a.hold or not a.now)


if __name__ == "__main__":
    sys.exit(main())
