#!/usr/bin/env python3
"""The page's database, as files: what a chat reads back from it and what it writes to it.

A chat never types a document into a tool call. It saves what it reads with ArtifactData's
`out_dir` (`<dir>/<collection>/<doc_id>.json`), runs code over those files, and sends what
the code wrote back in one ArtifactData `batch`, each entry naming a `file_path`. This module
is both halves: `load()` reads a dump in either shape a document can come back in, and
`Writes` builds the batch files (at most 50 entries each, the tool's limit).

It also holds the shared rules every chat follows for the work list (CONTRACT.md section 2,
WORKFLOWS.md section 2):

  WORK_KINDS   each kind of work: where it runs by default, where it can run, how heavy it
               is, and the stages a chat reports at, with their usual seconds
  next_item()  which queued item a chat should claim: its own kind of chat, the oldest of
               the most urgent, never one whose employer, contact or search another job holds
  claim()      the claim as one batch: the item pinned to the version read (`if_version`),
               each lock created (refused if it exists), and the chat's own heartbeat
  pin()        one stage's progress on a running item, and how long is left when it is known
               (a search's job sites say it themselves: round_progress())
  busy_beat()  the line the page shows while the chat does something asked in the chat

Pure code, standard library only, no network.
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import shutil
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

COLLECTIONS = ("actions", "receipts", "work", "chats", "locks", "talk", "meta", "view",
               "reach", "addr", "practice")

# Where each record lives in the store. The code names a record by what it is (`view`,
# `meta/listener`); the store keeps the ones only chats write under names of 4.3's own, so
# no write ever needs the version of a record made before every write carried it (`_v`,
# below). Before 4.3 those records came back with no version, and every write to them was
# refused (the maintainer's copy, 2026-10-29).
STORE = {"view": "screen", "chats": "beats", "locks": "holds"}
STORE_DOC = {("meta", "listener"): "listen", ("meta", "current"): "now"}
_LOGICAL = {v: k for k, v in STORE.items()}
_LOGICAL_DOC = {("meta", v): k for (c, k), v in STORE_DOC.items()}


def stored(collection: str, doc_id: str = "") -> tuple[str, str]:
    """(collection, doc id) as the store holds them."""
    return STORE.get(collection, collection), STORE_DOC.get((collection, doc_id), doc_id)


# The access levels a database rule names, lowest first, and the levels a document has with
# no rule at all (artifact-capabilities, db: "view < interact < admin < owner").
LEVELS = ("view", "interact", "admin", "owner")
DEFAULT_LEVEL = {"read": "view", "write": "interact"}


def can(rules, path: str, op: str, level: str) -> bool:
    """Whether a viewer at `level` may `op` ("read" or "write") the document at `path`,
    under `rules` as the page declares them: the most specific rule naming the op wins (a
    rule's path is a prefix of whole segments), else the platform's default."""
    segs = [x for x in str(path or "").split("/") if x]
    need, best = DEFAULT_LEVEL[op], -1
    for rule in rules or ():
        rsegs = [x for x in str(rule.get("path") or "").split("/") if x]
        if op not in rule or len(rsegs) > len(segs) or len(rsegs) <= best:
            continue
        if all(a == b or (a.startswith("{") and a.endswith("}")) for a, b in zip(rsegs, segs)):
            need, best = rule[op], len(rsegs)
    return LEVELS.index(level) >= LEVELS.index(need)
BATCH_MAX = 50
DOC_MAX = 256 * 1024
# No "@": ArtifactData writes a "~" as "@" in a saved file's name, so an "@" of an id's own
# could not be told from it.
_SAFE_ID = re.compile(r"[^A-Za-z0-9_\-.~:+]+")
# One batch's body stays under the tool's 1 MiB, with room for the entries around the files.
BATCH_BYTES = 900_000

# ------------------------------------------------------------------ reading a dump

# Fields a document's wrapper may carry beside its data, as a tool or a page writes it.
_WRAPPER = {"id", "doc_id", "version", "data", "path", "collection", "created_at",
            "updated_at", "create_time", "update_time", "__version__", "_version"}


# Every write, by a chat or by the page, carries the version the record will have once it
# lands (`_v`): the store counts up by one a write, starting at 1 (checked against the store
# itself, 2026-10-29). ArtifactData's `out_dir` saves a record's fields and nothing else, so
# `_v` is how a chat reading a dump knows what to pin its next write to.
VERSION_FIELD = "_v"

# Every write to a work item, by a chat or by the page, also says when it was made
# (`changed_at`), so a read can ask for only the work that changed since the last one
# (page_reads.plan). Work has no other field every write moves: a read asked for every item
# not finished, and each tap brought back every open item, a follow-up nobody had touched
# since the day before among them (issue 217).
CHANGED_FIELD = "changed_at"
CHANGED_COLLECTIONS = ("work",)


def changed_now() -> str:
    """The moment a write is made, as the store's other times are written."""
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _version_of(obj) -> tuple[dict, int | None, bool]:
    """(fields, version, whether the store itself gave the version): the wrapper's or
    `__version__` beside the fields is the store's own; `_v` is only what the last writer
    said it would be."""
    if not isinstance(obj, dict):
        return {}, None, False
    if isinstance(obj.get("data"), dict) and set(obj) <= _WRAPPER:
        version = obj.get("version", obj.get("__version__", obj.get("_version")))
        fields = dict(obj["data"])
    else:
        fields = {k: v for k, v in obj.items() if k not in ("__version__", "_version")}
        version = obj.get("__version__", obj.get("_version"))
    own = fields.pop(VERSION_FIELD, None)
    real = isinstance(version, int) and not isinstance(version, bool)
    if not real:
        version = own if isinstance(own, int) and not isinstance(own, bool) and own > 0 else 1
    return fields, version, real


def unwrap(obj) -> tuple[dict, int | None]:
    """(the document's fields, its version) from one dumped file. A dump holds either the
    fields themselves, or a wrapper {id, version, data}. The version is the wrapper's, else
    `__version__` or `_version` beside the fields, else the record's own `_v`, else 1: a
    record from before `_v` that a chat never rewrote was made once, by the page."""
    fields, version, _real = _version_of(obj)
    return fields, version


# ------------------------------------------------------------------ the store's own number
#
# `_v` is a stamp the last writer put in the record, not the store's count. One write that
# stamped it wrong (a write by hand, a page with an old copy of the record) and every chat
# read the wrong number back, every write pinned to it was refused, and a new read gave the
# same number again: the listener's check-in bounced on every wake (the maintainer, 4
# November). The store names its real version when it refuses; `app.py version` keeps that
# here, in the copy's git folder, beside the stamp it corrects, and every later read whose
# record still carries that stamp is pinned to the store's number, so the next write lands
# and stamps the record right again. A record the store gave its own version for is never
# corrected: the store's number always wins.
KNOWN_VERSIONS = "ljs-versions.json"
KNOWN_DAYS = 7
_KNOWN_PATH: list = []


def _known_path() -> str:
    """Where the versions the store named are kept: LJS_VERSIONS (tests), else the copy's git
    folder (never committed), else "" (nothing kept)."""
    given = os.environ.get("LJS_VERSIONS")
    if given:
        return given
    if _KNOWN_PATH:
        return _KNOWN_PATH[0]
    path = ""
    try:
        import subprocess
        import person
        r = subprocess.run(["git", "-C", person.state(), "rev-parse", "--absolute-git-dir"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=10, stdin=subprocess.DEVNULL)
        if r.returncode == 0 and r.stdout.strip():
            path = os.path.join(r.stdout.strip(), KNOWN_VERSIONS)
    except Exception:  # noqa: BLE001  no copy, no git: nothing is kept
        path = ""
    _KNOWN_PATH.append(path)
    return path


def known_versions() -> dict:
    """{"<stored collection>/<stored doc id>": {"stamp": n, "real": m, "at": iso}}."""
    path = _known_path()
    got = _read_json(path) if path else None
    return got if isinstance(got, dict) else {}


def remember_version(ref: str, stamp: int | None, real: int, now: dt.datetime | None = None) -> None:
    """Keep the store's version for a record whose stamp read `stamp`."""
    path = _known_path()
    if not path or not isinstance(stamp, int):
        return
    now = now or dt.datetime.now(dt.timezone.utc)
    cutoff = (now - dt.timedelta(days=KNOWN_DAYS)).strftime("%Y-%m-%dT%H:%M:%S")
    got = {k: v for k, v in known_versions().items()
           if isinstance(v, dict) and str(v.get("at") or "") >= cutoff}
    got[ref] = {"stamp": int(stamp), "real": int(real), "at": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(got, fh, indent=1, sort_keys=True)
            fh.write("\n")
        os.replace(tmp, path)
    except OSError:
        pass


def _read_json(path: str):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


# ------------------------------------------------------------------ the store's version, as read
#
# ArtifactData's `out_dir` saves a record's fields and nothing else: the version is only in the
# lines the read prints, one a record (checked against the store itself, 2026-11-09):
#     - "due"  13 bytes  version 2  "<out_dir>/screen/due.json"
# Read from the files alone, every record came back at its `_v` stamp, which the page writes from
# its own copy and so can be behind or ahead, or at 1 for a record no stamp was kept for: every
# screen of a page update was pinned to 1 while the page held them at 82, and refused, and a
# chat put the right numbers in by hand, fifty at a time (a person's computer, 2026-11-09).
# `keep_listed` writes each listed version into its file, beside the fields (`__version__`,
# which `load()` takes as the store's own number), so every command over the folder pins to the
# page's own number. The app's hook keeps them after every read of the page's database
# (`learned.py hook` on PostToolUse for ArtifactData, keep_listed_event; registered on
# 2026-11-09 by the maintainer, since Claude may not add a hook itself). `app.py versions`
# does it from the lines given to it, for a copy whose settings do not register the hook
# yet (`hook_keeps_versions`), so the step is asked for only there.
LISTED = re.compile(r'\bversion\s+(\d+)\s+"([^"\r\n]+?\.json)"')
SHORT = re.compile(r"^\s*([A-Za-z0-9_\-.~:@+]+(?:/[A-Za-z0-9_\-.~:@+]+)*)/([A-Za-z0-9_\-.~:@+]+)"
                   r"\s*[\s=]\s*(\d+)\s*$")
STORE_VERSION = "__version__"
LISTED_MARK = ".versions.json"      # in a dump folder: the read's versions were kept here
# What a chat is told to do after its reads where the app's hook does not keep the versions.
VERSIONS_STEP = ("(a read saved by db_query as_file carries its versions: skip this) then keep the page's own version of each record: python3 tools/app.py versions "
                 "\"{dump}\" with the lines those reads printed on its input (a heredoc), each "
                 "`- \"<id>\"  N bytes  version V  \"<file>\"` as printed, or typed short, "
                 "`<collection>/<doc id> V` a line")


# The page's database tool, by where the chat runs. A cloud chat has it as ArtifactData, and
# the hook fires there (checked in a cloud chat, 2026-12-09). A chat in the Claude desktop app
# has it as a server's four tools, which a matcher of "ArtifactData" never names, so on a
# computer no read kept its versions while hook_keeps_versions said they were kept, and the
# step that keeps them by hand was never asked for (the maintainer's computer chat,
# 2026-12-09). The reads (get, list, query) are what keep versions; db_write is the send.
CLOUD_DB_READS = ("ArtifactData",)
DESKTOP_DB_SERVER = "claude-artifacts"
DESKTOP_DB = {"db_get": "get", "db_list": "list", "db_query": "query", "db_write": "batch"}
DESKTOP_DB_READS = tuple(f"mcp__{DESKTOP_DB_SERVER}__{t}" for t, a in DESKTOP_DB.items()
                         if a != "batch")


def _matcher_covers(matcher: str, name: str) -> bool:
    """Does a hook's `matcher` fire for the tool `name`, as Claude Code reads it
    (code.claude.com/docs/en/hooks, "Matcher patterns"): "*", "" or none, every tool; only
    letters, digits, "_", "-", spaces, "," and "|", exact names split on "|" or ","; anything
    else, a regular expression tested anywhere in the name."""
    m = str(matcher if matcher is not None else "").strip()
    if m in ("", "*"):
        return True
    if re.fullmatch(r"[A-Za-z0-9_\- ,|]+", m):
        return name in {x.strip() for x in re.split(r"[|,]", m)}
    try:
        return re.search(m, name) is not None
    except re.error:
        return False


def hook_keeps_versions(cloud: bool | None = None) -> bool:
    """Does this copy's Claude Code settings run the app's hook after a read of the page, under
    the name the page's database tool has where the chat runs (`cloud`; else where this chat
    runs, place.in_cloud): ArtifactData in a cloud chat, the desktop app's db_get, db_list and
    db_query on a computer. False there until the settings' matcher names those too, so a
    chat on a computer is asked for the step that keeps them by hand (versions_step)."""
    if cloud is None:
        try:
            import place
            cloud = place.in_cloud()
        except Exception:  # noqa: BLE001  where it runs cannot be told: the step is asked for
            cloud = False
    names = CLOUD_DB_READS if cloud else DESKTOP_DB_READS
    path = os.path.join(os.path.dirname(_HERE), ".claude", "settings.json")
    got = _read_json(path)
    entries = ((got or {}).get("hooks") or {}).get("PostToolUse") if isinstance(got, dict) else None
    for e in entries if isinstance(entries, list) else ():
        if not isinstance(e, dict) or not all(_matcher_covers(e.get("matcher"), n) for n in names):
            continue
        if any("learned.py hook" in str((h or {}).get("command") or "")
               for h in e.get("hooks") or [] if isinstance(h, dict)):
            return True
    return False


def versions_step(dump: str) -> str:
    """The step that keeps the read's versions by hand. Asked for only where the hook did not
    keep them (`after_read`, `wake`'s own check): a chat's hooks are the ones its settings
    held when it started, so a helper started before the update added the hook kept none, was
    told the hook did it, and pinned every write to a stale number (a person's copy,
    2026-11-10). Asked after every read all the same, the chat retyped each record's version,
    3,837 to some 36,000 characters a whole read, for nothing (the efficiency audit, E-6)."""
    return VERSIONS_STEP.format(dump=dump)


def kept_by_hook(dump_dir: str) -> bool:
    """Did the app's hook keep a read's versions in this folder (keep_listed_event)? Then it
    runs in this chat, and keeps every later read's too."""
    take_exports(dump_dir)
    got = _read_json(os.path.join(dump_dir, LISTED_MARK))
    return isinstance(got, dict) and bool(got.get("hook"))


def after_read(dump: str, fresh_chat: bool = False, cloud: bool | None = None) -> str:
    """The versions step for a read into `dump` that this chat makes next: "" where the hook
    keeps them (it kept this folder's first read, or, for a chat that starts now, `fresh_chat`,
    its settings register it for the tool it reads with: `cloud`, where that chat runs, else
    where this one does), else the step."""
    if kept_by_hook(dump) or (fresh_chat and hook_keeps_versions(cloud)):
        return ""
    return versions_step(dump)


def keep_listed(text: str, out_dir: str, hook: bool = False) -> int:
    """Each record the read's lines name under `out_dir`, given the version the store listed
    it at. Returns how many files took one. A file outside `out_dir`, or not a record the read
    saved, is left alone. The folder's mark says the versions were kept, and by the hook
    (`hook`) or by hand (`app.py versions`)."""
    if not text or not out_dir:
        return 0
    root = os.path.realpath(out_dir)
    n = 0
    found = list(LISTED.findall(str(text)))
    for line in str(text).splitlines():
        # The short form a chat may type instead: "<collection>/<doc id> <version>".
        got = SHORT.match(line)
        if got and not LISTED.search(line):
            coll, doc_id, version = got.group(1), got.group(2), got.group(3)
            found.append((version, os.path.join(root, *coll.split("/"),
                                                doc_id.replace("~", "@") + ".json")))
    # Kept in one index beside the files (LISTED_MARK), which `load` reads: every saved file
    # rewritten with its version was about 4 MB and 600 files on each start (the second audit
    # of 2026-11-10, D15). A file is rewritten only where its own stamp says another number,
    # so the copy this checkout keeps of the page (page_reads.absorb) still carries it.
    index: dict = {}
    read_keys: list[str] = []
    for version, path in found:
        real = os.path.realpath(path if os.path.isabs(path) else os.path.join(root, path))
        if not real.startswith(root + os.sep) or not os.path.isfile(real):
            continue
        got = _read_json(real)
        if not isinstance(got, dict):
            continue
        index[_index_key(root, real)] = int(version)
        read_keys.append(_index_key(root, real).replace("@", "~"))
        n += 1
        if _version_of(got)[1] == int(version):
            continue
        got[STORE_VERSION] = int(version)
        try:
            tmp = f"{real}.{os.getpid()}.tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(got, fh, ensure_ascii=False, indent=2)
                fh.write("\n")
            os.replace(tmp, real)
        except OSError:
            continue
    if n:
        mark_listed(root, n, hook, index)
        _forget_read(root, read_keys)
    return n


def mark_listed(dump_dir: str, n: int = 0, hook: bool = False,
                versions: dict | None = None) -> None:
    """The folder's mark that its read's versions were kept: how many, whether by the hook,
    and each record's version as the read listed it (the index `load` reads, listed_versions)."""
    mark = os.path.join(dump_dir, LISTED_MARK)
    had = _read_json(mark)
    had = had if isinstance(had, dict) else {}
    kept = dict(had.get("versions") or {}) if isinstance(had.get("versions"), dict) else {}
    kept.update(versions or {})
    try:
        os.makedirs(dump_dir, exist_ok=True)
        with open(mark, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"records": int(had.get("records") or 0) + n, "versions": kept,
                       "hook": bool(had.get("hook")) or hook}, fh)
    except OSError:
        pass


def unkept(dump_dir: str) -> int:
    """How many records a read saved in this folder with no version kept, where neither the
    hook nor `app.py versions` marked it: the records `wake` asks the versions of first."""
    if listed_here(dump_dir):
        return 0
    n = 0
    for coll in COLLECTIONS:
        for where in dict.fromkeys((coll, STORE.get(coll, coll))):
            n += len(glob.glob(os.path.join(dump_dir, where, "*.json")))
    return n


def _index_key(root: str, path: str) -> str:
    """A saved file's name in the versions index: `<collection folder>/<file name>`."""
    import local_path
    rel = local_path.rel(path, root)
    return rel[:-5] if rel.endswith(".json") else rel


def index_versions(dump_dir: str, versions: dict, drop=()) -> None:
    """Add `versions` ({"<collection folder>/<file name>": n}) to the folder's index, after
    dropping every key in `drop`."""
    if not dump_dir or not os.path.isdir(dump_dir):
        return
    mark = os.path.join(dump_dir, LISTED_MARK)
    had = _read_json(mark)
    had = had if isinstance(had, dict) else {}
    kept = dict(had.get("versions") or {}) if isinstance(had.get("versions"), dict) else {}
    for k in drop:
        kept.pop(k, None)
    kept.update(versions)
    try:
        with open(mark, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(dict(had, versions=kept, records=int(had.get("records") or 0)), fh)
    except OSError:
        pass


def listed_versions(dump_dir: str) -> dict:
    """{"<collection folder>/<file name>": the store's own version} the read listed (keep_listed)."""
    got = _read_json(os.path.join(dump_dir, LISTED_MARK)) if dump_dir else None
    v = got.get("versions") if isinstance(got, dict) else None
    return v if isinstance(v, dict) else {}


def _strings(obj, out: list) -> None:
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            _strings(v, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _strings(v, out)


def is_page_db_tool(name) -> bool:
    """The page's database tool under any name a hook is given: "ArtifactData" in the docs,
    and a longer name where the host serves it as a server's tool (mcp__<server>__ArtifactData).
    Matched exactly, the hook never ran after a read in a cloud chat, so every chat was told
    its reads kept their versions and pinned its writes to stale numbers (the maintainer's
    copy, 2026-12-09: meta/tidy stamped 14 where the page held 28). The desktop app's own
    four (mcp__claude-artifacts__db_get, db_list, db_query, db_write) are it too, so the hook
    keeps their reads once the settings' matcher names them (DESKTOP_DB)."""
    n = str(name or "")
    return n == "ArtifactData" or n.endswith("__ArtifactData") or bool(_desktop_action(n))


def _desktop_action(name: str) -> str:
    """"get", "list", "query" or "batch" for one of the desktop app's page database tools
    (mcp__<a server with "artifact" in its name>__db_get and the rest), else ""."""
    parts = str(name or "").split("__")
    if len(parts) != 3 or parts[0] != "mcp" or "artifact" not in parts[1].lower():
        return ""
    return DESKTOP_DB.get(parts[2], "")


def db_action(event: dict) -> str:
    """What a call of the page's database tool did ("get", "list", "query", "batch"), from
    its input's `action` (ArtifactData) or its own name (the desktop app's); "" for any
    other tool."""
    name = str(event.get("tool_name") or "")
    if not is_page_db_tool(name):
        return ""
    given = event.get("tool_input") if isinstance(event.get("tool_input"), dict) else {}
    return _desktop_action(name) or str(given.get("action") or "")


def keep_listed_event(event: dict) -> int:
    """The hook's half, for a copy whose settings run `learned.py hook` on PostToolUse after an
    ArtifactData read with `out_dir` (hook_keeps_versions): the versions its
    result lists, kept in the files it saved. Any other call: nothing."""
    if not isinstance(event, dict) or db_action(event) not in ("get", "list", "query"):
        return 0
    given = event.get("tool_input") if isinstance(event.get("tool_input"), dict) else {}
    out = str(given.get("out_dir") or given.get("outDir") or "")
    if not out:
        return 0
    if not os.path.isabs(out):
        out = os.path.join(str(event.get("cwd") or os.getcwd()), out)
    said: list = []
    _strings(event.get("tool_response"), said)
    # The hook is given the read's result as data, never the listing the chat reads:
    # {"db_read": {"saved": {"files": [{"path": ..., "version": 28}]}}}. Read only as text,
    # no version was ever kept by the hook, in any copy (a cloud chat's own hook, 2026-12-09).
    said += [f'version {v} "{p}"' for p, v in _saved_files(event.get("tool_response"))]
    return keep_listed("\n".join(said), out, hook=True)


def _saved_files(obj, depth: int = 0) -> list[tuple[str, int]]:
    """(path, version) for each file a read's result says it saved, at any depth, the result
    given as data or, as a server's tool gives it, as JSON in a text part (read defensively:
    a text that is not JSON is skipped, never a failure)."""
    out: list = []
    if isinstance(obj, str):
        t = obj.strip()
        if depth < 3 and t[:1] in ("{", "[") and len(t) < 20_000_000:
            try:
                out += _saved_files(json.loads(t), depth + 1)
            except ValueError:
                pass
        return out
    if isinstance(obj, dict):
        p, v = obj.get("path"), obj.get("version")
        if isinstance(p, str) and p.endswith(".json") and isinstance(v, int) \
                and not isinstance(v, bool):
            out.append((p, v))
        for x in obj.values():
            out += _saved_files(x, depth)
    elif isinstance(obj, (list, tuple)):
        for x in obj:
            out += _saved_files(x, depth)
    return out


def listed_here(dump_dir: str) -> bool:
    """Were the store's own versions kept in this folder by a read (`keep_listed`)?"""
    take_exports(dump_dir)
    return os.path.isfile(os.path.join(dump_dir, LISTED_MARK))


# ------------------------------------------------------------------ a read saved as JSON lines
#
# The page's database tools changed (a cloud chat, 2026-12-23; the desktop app's too): the
# claude-artifacts server's db_query, db_list and db_get have no `out_dir`. With `as_file` they
# save one text file of their own naming, one JSON object a line ({id, data, version,
# updatedAt}), and the version on each line is the store's own. A chat copies each file into
# the read's folder under its collection's path (`$D/screen/`, `$D/talk/<id>/messages/`, or
# `$D/screen.jsonl` for a top-level one) and every command over the folder reads it as it
# reads a dump: each line becomes `<collection>/<id>.json` with its version, and the file is
# set aside as taken, so a later write of the folder's own is never overwritten by it. Before
# this every brief converted the export by hand (issue 396).
EXPORT_EXT = ".jsonl"
TAKEN_EXT = ".taken"
# What a chat is told where its tools are the server's (db_query, db_write_files): the one
# translation of every step that names ArtifactData, printed where a chat starts work.
NEW_TOOLS = (
    "Where this chat's page tools are db_query, db_list, db_get, db_write and db_write_files "
    "(ArtifactData and ArtifactComments are not offered): an ArtifactData query of a "
    "collection with out_dir a folder is db_query (slug <the page>, that collection, "
    "as_file true, limit 1000; next page with cursor; a query's where [[field, op, value]] "
    "is where [{field, op, value}]), then the file it saved copied into "
    "that folder under the collection's path (mkdir -p \"<folder>/<collection>\" and cp "
    "the file there; a page each, the names do not matter). Their versions come with them: "
    "skip any step that keeps the read's versions. An ArtifactData batch file is sent with "
    "db_write_files: for each entry its op and file_path, path \"<collection>/<doc_id>\" and "
    "ifVersion its if_version where it has one (an entry whose op is delete goes in one "
    "db_write instead: op delete, that path and ifVersion); one call at a time, at most 50 "
    "entries. ArtifactComments resolve is "
    "resolve_comment, and reading a thread is read_comments.")


def _export_lines(path: str) -> list[dict]:
    """The records one saved file holds, each {id, data, version}; a line that is not one is
    skipped, never a failure (a record too large to be sent whole comes with no data)."""
    out = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line.startswith("{"):
                    continue
                try:
                    got = json.loads(line)
                except ValueError:
                    continue
                doc_id = got.get("id") if isinstance(got, dict) else None
                if not isinstance(doc_id, str) or not doc_id or doc_id in (".", "..") \
                        or "/" in doc_id or "\\" in doc_id or not isinstance(got.get("data"), dict):
                    continue
                v = got.get("version")
                out.append({"id": doc_id, "data": got["data"],
                            "version": v if isinstance(v, int) and not isinstance(v, bool) else None})
    except OSError:
        return []
    return out


def take_exports(dump_dir: str) -> int:
    """Every JSON-lines file a read saved into `dump_dir`, laid out as a dump: each record
    `<collection>/<id>.json` ({id, version, data}, "~" spelled "@" in its name as load reads
    it), the versions kept in the folder's index, and the file renamed `.taken`. Returns how
    many records were laid out."""
    if not dump_dir or not os.path.isdir(dump_dir):
        return 0
    root = os.path.realpath(dump_dir)
    found = []
    for here, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in sorted(files):
            # Copied in as the tool saved it, whatever its name (a `.txt` of the tool's own
            # naming, issue 402): any file that is not a record, a mark or one already taken.
            if name.startswith(".") or name.endswith((".json", TAKEN_EXT)):
                continue
            if os.path.normcase(here) == os.path.normcase(root):
                coll = name.split(".")[0]
                if not re.fullmatch(r"[A-Za-z0-9_\-]+", coll):
                    continue
                folder = os.path.join(root, coll)
            else:
                folder = here
            path = os.path.join(here, name)
            if _export_lines(path):
                found.append((path, folder))
    n = 0
    versions: dict = {}
    for path, folder in found:
        for rec in _export_lines(path):
            os.makedirs(folder, exist_ok=True)
            target = os.path.join(folder, rec["id"].replace("~", "@") + ".json")
            body = {"id": rec["id"], "data": rec["data"]}
            if rec["version"] is not None:
                body["version"] = rec["version"]
                versions[_index_key(root, target)] = rec["version"]
            with open(target, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(body, fh, ensure_ascii=False, indent=1)
                fh.write("\n")
            n += 1
        try:
            os.replace(path, path + TAKEN_EXT)
        except OSError:
            pass
    if found:
        mark_listed(dump_dir, n, hook=True, versions=versions)
    return n


def load(dump_dir: str) -> dict:
    """{collection: {doc_id: {"data": fields, "version": n or None}}} for every collection
    the chat dumped into `dump_dir`. A collection not dumped is empty.

    A record read under its 4.2 name (`view/jobs`, `meta/listener`) stands for its new one
    only while the new one does not exist, and then with no version and `"old": True`: its
    version is the old record's, which the new name never had, so a write pinned to it was
    refused (2026-10-29). The first write makes the new record, and `move()` makes them all."""
    take_exports(dump_dir)
    out: dict = {c: {} for c in COLLECTIONS}
    known = None
    listed = listed_versions(dump_dir)
    for coll in COLLECTIONS:
        new = STORE.get(coll, coll)
        # The old name first, so a record under its new name always wins.
        for where in dict.fromkeys((coll, new)):
            for path in sorted(glob.glob(os.path.join(dump_dir, where, "*.json"))):
                got = _read_json(path)
                if got is None:
                    continue
                fields, version, real = _version_of(got)
                stem_key = f"{where}/{os.path.splitext(os.path.basename(path))[0]}"
                if not real and listed.get(stem_key) == version:
                    # Its stamp is the number the read listed (keep_listed): the store's own.
                    # One moved on since by this folder's own write is a stamp again.
                    real = True
                if not real:
                    # Its own stamp only: a wrong one the store has corrected is read as the
                    # store's number (KNOWN_VERSIONS).
                    if known is None:
                        known = known_versions()
                    stem = os.path.splitext(os.path.basename(path))[0].replace("@", "~")
                    fix = known.get(f"{where}/{stem}") if known else None
                    if isinstance(fix, dict) and fix.get("stamp") == version \
                            and isinstance(fix.get("real"), int) and fix["real"] > 0:
                        version = fix["real"]
                # ArtifactData spells a "~" in an id as "@" in the file's name; ids never
                # hold an "@" of their own (safe_id), so every "@" is a "~".
                doc_id = os.path.splitext(os.path.basename(path))[0].replace("@", "~")
                old = where != new
                if coll == "meta":
                    old = ("meta", doc_id) in STORE_DOC
                    doc_id = _LOGICAL_DOC.get(("meta", doc_id), doc_id)
                if not old:
                    out[coll][doc_id] = {"data": fields, "version": version}
                elif doc_id not in out[coll] or out[coll][doc_id].get("old"):
                    out[coll][doc_id] = {"data": fields, "version": None, "old": True}
    return out


# ------------------------------------------------------------------ moving a 4.2 page

# A page a 4.2 chat left holds its records under the old names. The first chat on 4.3 that
# answers the page makes every new record from its old one, in code: the old one's fields
# with the version a new record has (1, as `_v`), and last `meta/moved`, so no chat moves
# them twice. The old records are left as they are: a write to one needs its version, which
# a 4.2 read never kept.
MOVED = "moved"
# What a move reads, besides what every wake reads: both names of each renamed collection,
# so a create never meets a record it did not know was there (a batch is all or nothing).
MOVE_READS = ("view", "screen", "chats", "beats", "locks", "holds")
_ASKED = ".move-asked"      # in a dump folder: the chat was asked to read MOVE_READS into it


def unmoved(dump_dir: str, db: dict) -> bool:
    """Does the store still hold a 4.2 page's records that were never moved? Told by meta,
    which every check-in reads: 4.2's `meta/listener` or `meta/current`, and no mark."""
    if MOVED in (db.get("meta") or {}):
        return False
    return any(os.path.isfile(os.path.join(dump_dir, "meta", doc_id + ".json"))
               for (_c, doc_id) in STORE_DOC)


def to_read(dump_dir: str, db: dict) -> list[str]:
    """The collections a chat reads into `dump_dir` before a move, once: [] when nothing
    needs moving, the old ones are there, or the chat was asked already. An empty collection
    leaves no folder, so a new one missing is no reason to ask: a create that meets a record
    the chat did not read is refused, and the chat reads again. Asking is noted in the
    folder."""
    if not unmoved(dump_dir, db) or os.path.exists(os.path.join(dump_dir, _ASKED)):
        return []
    if all(os.path.isdir(os.path.join(dump_dir, c)) for c in STORE):
        return []
    missing = [c for c in MOVE_READS if not os.path.isdir(os.path.join(dump_dir, c))]
    with open(os.path.join(dump_dir, _ASKED), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(missing) + "\n")
    return missing


def move(db: dict, dump_dir: str, out_dir: str, at: str, chat: str = "") -> dict:
    """The move as batch files: every record read only under its old name created under its
    new one, then the mark, in the last batch. {"batches", "entries", "db"}: `db` is the dump
    as it will be once they land, each moved record at version 1, for the writes this chat
    builds next. Nothing to move, no batches (and `db` as it was)."""
    if not unmoved(dump_dir, db):
        return {"batches": [], "entries": [], "db": db}
    w = Writes(out_dir)
    after = {c: dict(docs) for c, docs in db.items()}
    for coll in COLLECTIONS:
        for doc_id, doc in sorted((db.get(coll) or {}).items()):
            if not doc.get("old"):
                continue
            try:
                w.add("set", coll, doc_id, doc["data"])
            except ValueError:      # over the cap as it stands: its next write makes it
                continue
            after[coll][doc_id] = {"data": doc["data"], "version": 1}
    w.add("set", "meta", MOVED, {"at": at, "by": chat or None,
                                 "records": len(w.entries)})
    after.setdefault("meta", {})[MOVED] = {"data": {"at": at}, "version": 1}
    return {"batches": w.save("move"), "entries": w.entries, "db": after}


def moved_into(dump_dir: str, got: dict) -> None:
    """Write the moved records into the dump, as a read would save them once the move has
    landed, so every later step that reads the same folder pins to the versions they have."""
    for e in got.get("entries") or []:
        where = os.path.join(dump_dir, e["collection"])
        os.makedirs(where, exist_ok=True)
        with open(e["file_path"], encoding="utf-8") as fh:
            body = fh.read()
        name = e["doc_id"].replace("~", "@") + ".json"
        with open(os.path.join(where, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)


def safe_id(text: str) -> str:
    """A document id the database takes: letters, digits and _ - . ~ : + only."""
    return _SAFE_ID.sub("_", str(text or "")).strip("_")[:200] or "x"


# ------------------------------------------------------------------ a document too big for one

# A document the database would refuse (over DOC_MAX as `Writes` stores it) goes as parts: a
# head without the big field, naming how many parts (`in_parts`), then `part~<doc id>~<n>`,
# each holding a piece of that field's JSON text under `text` and the head's `rev`. The page
# joins them only when every part is there at the head's rev (templates/app/app.js joined()),
# and `joined()` below reads them back the same way. Each part stays well under the cap.
PART_BYTES = 200_000
PART_PREFIX = "part~"


# What one record of addresses holds, about. Their count is kept while each stays between a
# quarter of this and twice it: worked out afresh from the size, a few new people changed the
# count and moved every address, and a record of 120 KB went again for each new person, so
# eight new people rewrote every address there was (issue 254).
ADDR_BYTES = 40_000


def addr_docs(reach: dict, held: int = 0) -> dict:
    """Each contact's address (`app_model.reach_docs`) in `addr/part~<n>`, a contact always
    in the same one while the count of documents holds, so a change rewrites one document.
    `held`: how many the database holds now (`addr_held`), kept while it fits."""
    import zlib
    if not reach:
        return {}
    size = len(json.dumps(reach, ensure_ascii=False).encode("utf-8"))
    n = held if held > 0 and ADDR_BYTES // 4 <= size / held <= 2 * ADDR_BYTES else 0
    if not n:
        n = 1
        while size / n > ADDR_BYTES:
            n *= 2
    out: dict = {}
    for cid in sorted(reach):
        k = f"part~{zlib.crc32(str(cid).encode('utf-8')) % n + 1}"
        out.setdefault(k, {"contacts": {}, "of": n})["contacts"][str(cid)] = reach[cid]
    return out


def addr_held(addr: dict) -> int:
    """How many records of addresses the database's `addr` (as load() gives it) holds: the
    count they say they are of, else how many there are."""
    for got in (addr or {}).values():
        data = got.get("data") if isinstance(got, dict) else None
        if isinstance(data, dict) and isinstance(data.get("of"), int) and data["of"] > 0:
            return data["of"]
    return len(addr or {})


def stored_size(doc) -> int:
    """Its bytes as `Writes.add` stores it."""
    return len(json.dumps(doc or {}, ensure_ascii=False, indent=1, sort_keys=True)
               .encode("utf-8"))


def part_id(doc_id: str, n: int) -> str:
    return f"{PART_PREFIX}{doc_id}~{n}"


def _pieces(text: str, limit: int) -> list[str]:
    """`text` cut into pieces, in order, each under `limit` bytes as a stored JSON string.
    Python cuts between code points, so a character is never split."""
    out, start = [], 0
    while start < len(text):
        piece = text[start:start + limit]
        while len(piece) > 1:
            n = stored_size({"text": piece}) + 200
            if n <= limit:
                break
            piece = piece[:max(1, int(len(piece) * limit / n) - 16)]
        out.append(piece)
        start += len(piece)
    return out or [""]


# Where a section in parts is cut. A part was the next 200 KB of the section's text, so one
# person's note grown by a line moved every later cut, and each part also carried the page's
# rev: an update rewrote every part of a section that changed at all, 1.59 MB when 8 of 395
# people had changed (the second audit, 2026-11-10, D6). A section is now cut between its own
# items (each element of a big list, each value of a big object), after an item whose own text
# says so, by its hash, with a chance in proportion to its size (about one cut each PART_SPAN
# bytes); each part's rev is a hash of what it holds, and the head lists them (`part_revs`), so
# a part that holds what it held is never written again and still joins. Cut only once a part
# held 48 KB, eight people put in near the start moved the cuts after them, and parts holding
# none of them went again (issue 254): a cut now rests on its item alone.
PART_SPAN = 64_000
_ITEM_MIN = 64                   # a piece this short (a comma, a bracket) never ends a part
_OPEN_PAST = 4_096               # a list or object longer than this is cut between its items


def _items(value) -> list[str]:
    """`value`'s JSON text (compact, keys sorted) in pieces that join to exactly that text."""
    out: list[str] = []

    def emit(v) -> None:
        text = json.dumps(v, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        if len(text) <= _OPEN_PAST or not isinstance(v, (list, dict)) or not v:
            out.append(text)
            return
        if isinstance(v, list):
            out.append("[")
            for i, e in enumerate(v):
                if i:
                    out.append(",")
                emit(e)
            out.append("]")
            return
        out.append("{")
        for i, k in enumerate(sorted(v)):
            out.append(("," if i else "") + json.dumps(k, ensure_ascii=False) + ":")
            emit(v[k])
        out.append("}")
    emit(value)
    return out


def _ends_part(piece: str) -> bool:
    import hashlib
    return len(piece) >= _ITEM_MIN and \
        int(hashlib.sha1(piece.encode("utf-8")).hexdigest()[:8], 16) % PART_SPAN < len(piece)


def _part_texts(value, limit: int) -> list[str]:
    """`value`'s text cut into parts, each under `limit` bytes as a stored JSON string, ending
    where its items say (_ends_part); an item bigger than a part is cut by its text alone."""
    texts, cur, size = [], [], 0

    def close():
        nonlocal cur, size
        if cur:
            texts.append("".join(cur))
        cur, size = [], 0
    for piece in _items(value):
        n = len(json.dumps(piece, ensure_ascii=False)) + 200
        if n > limit:
            close()
            texts.extend(_pieces(piece, limit))
            continue
        if cur and size + n > limit:
            close()
        cur.append(piece)
        size += n - 200
        if _ends_part(piece):
            close()
    close()
    return texts or [""]


def part_rev(text: str) -> str:
    """What a part holds, as a short hash of its text."""
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def split(doc_id: str, doc: dict, field: str = "data",
          limit: int = PART_BYTES, by_hold: bool = True) -> list[tuple[str, dict]]:
    """[(doc id, document)] to write for `doc`: itself when it fits in one document, else its
    parts first and the head last, so a reader that sees the head finds its parts there.
    `by_hold` False: for a published page whose code is from before parts were joined by what
    each holds (app_page.joins_by_hold): every part under the head's own rev, as it joins them."""
    if stored_size(doc) <= DOC_MAX or field not in doc:
        return [(doc_id, doc)]
    pieces = _part_texts(doc[field], limit)
    head = {k: v for k, v in doc.items() if k != field}
    head["in_parts"] = len(pieces)
    revs = [part_rev(p) for p in pieces] if by_hold else [doc.get("rev")] * len(pieces)
    if by_hold:
        head["part_revs"] = revs
    parts = [(part_id(doc_id, n), {"of": doc_id, "part": n, "rev": revs[n - 1],
                                   "made_at": doc.get("made_at"), "text": piece})
             for n, piece in enumerate(pieces, 1)]
    return parts + [(doc_id, head)]


def same_part(old, doc: dict) -> bool:
    """Does the store already hold this part (`old`, as load() gives it) as `doc` would write it?"""
    data = (old or {}).get("data") if isinstance(old, dict) else None
    return isinstance(data, dict) and "part" in doc and data.get("rev") == doc.get("rev") \
        and data.get("text") == doc.get("text")


def joined(docs: dict, doc_id: str, field: str = "data"):
    """The value of `field` in `docs[doc_id]`, whole or joined from its parts; None when it
    is missing or a part is (or holds another rev). `docs` is one collection as `load()`
    returns it: {doc id: {"data": the document, "version": n}}."""
    def fields(i):
        got = (docs or {}).get(i)
        return got.get("data") if isinstance(got, dict) and isinstance(got.get("data"), dict) \
            else {}
    head = fields(doc_id)
    if field in head:
        return head[field]
    n = head.get("in_parts")
    if not isinstance(n, int) or n < 1:
        return None
    # Each part as the head says it holds it (`part_revs`), whenever it was written; a head
    # from before lists none, and its parts carry its own rev.
    want = head.get("part_revs")
    want = want if isinstance(want, list) and len(want) == n else [head.get("rev")] * n
    text = ""
    for i in range(1, n + 1):
        part = fields(part_id(doc_id, i))
        if part.get("rev") != want[i - 1] or not isinstance(part.get("text"), str):
            return None
        text += part["text"]
    try:
        return json.loads(text)
    except ValueError:
        return None


def stale_parts(docs: dict, written) -> list[str]:
    """The part documents `docs` holds that this write does not fill again: a section that
    shrank by a part, or one that fits in one document again."""
    keep = set(written)
    return sorted(d for d in (docs or {}) if d.startswith(PART_PREFIX) and d not in keep)


# ------------------------------------------------------------------ writing a batch


# A body file is named after its record, never spelled as the id is. Claude Code reads a
# name with "~" and a digit ("part~jobs~1.json") as a short Windows name that can stand for
# another file, so a write from it was a safety check a person had to allow every time, and
# no setting or earlier yes covered it: a new chat asked about 50 times (2026-10-30, its
# prompts read back from the chat). ArtifactData spells "~" as "@" in the files it saves for
# the same reason; ids never hold "@" or "=" (_SAFE_ID), and ":" is no name on Windows.
def body_name(part: str) -> str:
    return str(part).replace("~", "@").replace(":", "=")


def body_path(out_dir: str, collection: str, doc_id: str) -> str:
    """Where `Writes.add` keeps one record's body under `out_dir`."""
    return os.path.join(out_dir, "files", *[body_name(p) for p in collection.split("/") if p],
                        body_name(doc_id) + ".json")


def sent_size(entry: dict) -> int:
    """One batch entry's bytes as the request carries it, at the most: its body as JSON text
    inside JSON (every quote and backslash escaped again) with every character past ASCII
    written as an escape, plus the entry around it. Sized by the file on disk, one page update
    went as a 2.86 MB request against the 1 MiB limit: the screens' own JSON text, and their
    curly quotes and dots, grow by up to three times as they are sent (a person's copy,
    2026-11-09)."""
    head = len(json.dumps({k: v for k, v in entry.items() if k != "file_path"})) + 64
    path = entry.get("file_path")
    if not path:
        return head
    body = _read_json(path)
    if body is None:
        return head + 3 * os.path.getsize(path) if os.path.isfile(path) else head
    return head + max(os.path.getsize(path),
                      len(json.dumps(json.dumps(body, separators=(",", ":")))))


def _unit(entry: dict) -> tuple:
    """What a write belongs to, to keep together in one batch: a tap's writes and its receipt
    (`Writes.unit`), a section, its head and its parts (`part~<section>~<n>`), or the record
    itself."""
    if entry.get(_TAP):
        return ("tap", str(entry[_TAP]))
    doc = str(entry.get("doc_id") or "")
    if doc.startswith(PART_PREFIX):
        doc = doc[len(PART_PREFIX):].rpartition("~")[0] or doc
    return (str(entry.get("collection") or ""), doc)


# On an entry while it is built, never in a batch file: the tap whose writes it is part of.
_TAP = "_tap"


class Writes:
    """The writes one chat turn sends back, each body in a file of its own.

    `add()` keeps the body under `<out>/files/<collection>/<doc_id>.json` (its name spelled by
    `body_name`) and the entry ({op, collection, doc_id, file_path, if_version}); `save()`
    writes the entries as batch files of at most 50, and returns their paths."""

    def __init__(self, out_dir: str, db: dict | None = None):
        self.out_dir = out_dir
        self.entries: list[dict] = []
        # The dump the writes are made from: a write that names no version, to a record the
        # dump holds, is pinned to the version read. An unpinned write to a record that
        # exists is refused by the store, and the whole batch with it: answering the same
        # profile question or changing the same search setting twice stranded every tap in
        # that wake (engine audit, 2026-11-03).
        self.db = db
        # The tap the writes added now carry out (app_actions.apply_dir): they and its receipt
        # go in one batch, so the receipt never reaches the page without them, nor they
        # without it. A Stop's receipt landed in one batch while the Stop itself was in one
        # never sent, and the next wake, finding the tap applied, sent the receipt alone.
        self.unit = None

    def _read_version(self, collection: str, doc_id: str) -> int | None:
        if not self.db:
            return None
        logical = _LOGICAL.get(collection, collection)
        if collection == "meta":
            doc_id = _LOGICAL_DOC.get(("meta", doc_id), doc_id)
        doc = (self.db.get(logical) or {}).get(doc_id)
        v = (doc or {}).get("version")
        return v if isinstance(v, int) and not isinstance(v, bool) and not doc.get("old") else None

    def add(self, op: str, collection: str, doc_id: str, data: dict | None = None,
            if_version: int | None = None) -> dict:
        if op not in ("set", "update", "delete"):
            raise ValueError(f"page_db: no write {op!r}")
        collection, doc_id = stored(collection, safe_id(doc_id))
        if if_version is None:
            if_version = self._read_version(collection, doc_id)
        self.entries = [e for e in self.entries
                        if not (e["collection"] == collection and e["doc_id"] == doc_id)]
        entry = {"op": op, "collection": collection, "doc_id": doc_id}
        if self.unit is not None:
            entry[_TAP] = str(self.unit)
        if op != "delete":
            data = dict(data or {})
            data[VERSION_FIELD] = int(if_version) + 1 if if_version is not None else 1
            if collection in CHANGED_COLLECTIONS:
                data[CHANGED_FIELD] = changed_now()
            body = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
            if len(body.encode("utf-8")) > DOC_MAX:
                raise ValueError(f"page_db: {collection}/{doc_id} is over 256 KiB"
                                 " (page_db.split() writes it as parts)")
            path = body_path(self.out_dir, collection, doc_id)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(body + "\n")
            entry["file_path"] = os.path.abspath(path)
        if if_version is not None:
            entry["if_version"] = int(if_version)
        self.entries.append(entry)
        return entry

    def drop(self, collection: str, doc_id: str) -> bool:
        collection, doc_id = stored(collection, doc_id)
        before = len(self.entries)
        self.entries = [e for e in self.entries
                        if not (e["collection"] == collection and e["doc_id"] == doc_id)]
        return len(self.entries) != before

    def save(self, name: str = "batch") -> list[str]:
        os.makedirs(self.out_dir, exist_ok=True)
        # At most 50 entries a batch, and at most BATCH_BYTES of bodies: one view went as a
        # 1.5 MB batch the tool refused (2026-10-26 and again 2026-10-29).
        # A section and its parts go in one batch wherever they fit in one, starting a new batch
        # rather than splitting them, and the page's `meta/now` goes last: cut by size alone, a
        # section's first parts went in a batch that was refused and its last parts and head in
        # one that landed, and the page mixed two versions of People (the audit of 2026-11-10,
        # PE-9). A section bigger than a batch is cut, parts first and its head last, as before.
        units: dict = {}
        for e in self.entries:
            units.setdefault(_unit(e), []).append(e)
        order = sorted(units, key=lambda u: u == ("meta", "now"))
        parts: list[list[dict]] = [[]]
        size = 0
        for u in order:
            sizes = [sent_size(e) for e in units[u]]
            whole = sum(sizes)
            if parts[-1] and (len(parts[-1]) + len(sizes) > BATCH_MAX or size + whole > BATCH_BYTES):
                parts.append([])
                size = 0
            for e, n in zip(units[u], sizes):
                if parts[-1] and (len(parts[-1]) >= BATCH_MAX or size + n > BATCH_BYTES):
                    parts.append([])
                    size = 0
                parts[-1].append(e)
                size += n
        parts = [p for p in parts if p]
        paths = []
        for i, part in enumerate(parts):
            suffix = "" if len(parts) == 1 else f"_{i + 1}"
            path = os.path.join(self.out_dir, f"{name}{suffix}.json")
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                json.dump([{k: v for k, v in e.items() if k != _TAP} for e in part], fh,
                          ensure_ascii=False, indent=1)
                fh.write("\n")
            paths.append(os.path.abspath(path))
        return paths


# ------------------------------------------------------------------ the kinds of work

# Default stages, in plain words, from the app's own steps; the page replaces the seconds
# with the medians of the last ten finished items of the kind once there are ten.
#   search   run_round.py: scrape_wide, prefilter, hydrate, text_screen + opportunity + fit,
#            throttle and the round's summary
#   draft    the drafting path (RUNBOOK.md, "2. Draft"): stage_picks stage and consent,
#            employer research, draft_pack + the one drafting call, both audits,
#            fit_to_page, verify_batch
#   network  /network: sources and discovery, reading.py, compose, surface.check and advise
#   files    an application's resume and letter put in the page's own file store
#   tweak    one part of one output changed (TWEAKS.md): the part rewritten or a setting
#            changed, the app's checks and the session's own check, the PDF redrawn
#   prep     an interview pack (args.interview: interview_pack.py pack --write), or, with
#            args.contact, a networking call's prep (tools/network/prep.py "<contact>")
#   republish  the page's own code, published again by the listener only (app_listen.py)
# The page has a table of its own for the moment before a chat writes the stages
# (templates/app/app.js STAGES); a test keeps the two naming the same kinds.
STAGES = {
    # A search's job sites and a networking run's finding took 15 and 23 minutes in a real
    # copy (2026-10-29), against 5 and 4 here, so the page said "Stalled" on work that was
    # fine. A search says how long is left as it goes (`app.py pin --log`); these are only
    # the estimates before it does.
    # The job sites took 31 minutes in a real copy on 2026-10-30 against the 15 above, and the
    # person asked whether it had stuck: the estimate is the slower one, and the step says it is
    # the long part. Ten finished searches replace it with their own median.
    "search": [("start", "Getting started", 60), ("scrape", "Searching job sites, the long part", 1800),
               ("seen", "Setting aside ones already seen", 60),
               ("read", "Reading postings", 180), ("score", "Scoring", 120),
               ("shortlist", "Shortlist ready", 30)],
    "draft": [("start", "Getting started", 60), ("research", "Employer research", 120),
              ("write", "Writing", 120), ("audit", "Checking every fact", 120),
              ("render", "Making the PDFs", 60), ("verify", "Final checks", 60)],
    # A resume made for a contact took about 15 minutes in a real run (2026-11-11) against the
    # 6.5 these said, and its card sat at the end of its bar long before it finished (issue
    # #238): the writing and the fact check are the long part, the rest as measured.
    "resume_for_contact": [("start", "Getting started", 60), ("write", "Writing", 360),
                           ("audit", "Checking every fact", 300),
                           ("render", "Making the PDF", 90), ("verify", "Final checks", 90)],
    "prep": [("start", "Getting started", 60), ("research", "Research", 120),
             ("build", "Building the pack", 120), ("questions", "Likely questions", 60)],
    "network": [("start", "Getting started", 60), ("find", "Finding people", 900),
                ("read", "Reading profiles", 150), ("write", "Writing notes", 180),
                ("check", "Checking", 120)],
    "reply": [("start", "Getting started", 30), ("read", "Reading the thread", 30),
              ("write", "Writing the reply", 60), ("check", "Checking", 60)],
    "follow_up": [("start", "Getting started", 30), ("write", "Writing the follow-up", 45),
                  ("check", "Checking", 45)],
    "brief": [("start", "Getting started", 60), ("owed", "What is owed", 60),
              ("news", "News that matters", 180), ("write", "Writing the brief", 60)],
    "research": [("start", "Getting started", 30), ("find", "Reading their own pages", 120),
                 ("quote", "Quoting what was found", 60), ("save", "Saving it", 30)],
    "update": [("start", "Getting started", 30), ("take", "Taking the update", 60),
               ("apply", "Setting up what is new", 120), ("check", "Checking", 120)],
    "talk": [("read", "Reading", 30), ("answer", "Answering", 60)],
    "files": [("find", "Finding the files", 30), ("upload", "Putting them on your page", 60)],
    "tweak": [("start", "Getting started", 15), ("write", "Changing it", 45),
              ("check", "Checking every fact", 30), ("render", "Making the PDF", 30)],
    # One posting the person pasted or linked: scored first, as /apply Step 1 does
    # (stage_picks.py single, then the gates and fit), and put at the top of their jobs.
    "evaluate": [("read", "Reading the posting", 45), ("score", "Scoring it", 60),
                 ("save", "Adding it to your jobs", 15)],
    # The resume for when nobody named a role (stage_picks.py general): no drafting call.
    "general_resume": [("start", "Getting started", 15), ("render", "Making the PDF", 60),
                       ("verify", "Final checks", 45)],
    # A look over their own LinkedIn profile (tools/network/own_profile.py check).
    "own_profile": [("read", "Reading your profile", 60), ("check", "Checking it", 60),
                    ("write", "Writing what to fix", 45)],
    # A change to what their profile holds, asked on the page (Settings, Your profile): made
    # in 01-candidate-profile.md first, then the files the resume is built from.
    "profile": [("read", "Reading your profile", 20), ("change", "Making the change", 60),
                ("check", "Checking your resume still fits", 45)],
    # The page's own code changed: the listener alone builds it and publishes it
    # (tools/app_listen.py; `already` closes it with nothing published).
    "republish": [("build", "Building the new page", 20), ("publish", "Putting it up", 20)],
    # An application form's own questions, pasted on its card ("Why us?", "An example of
    # when you used X"): answered from the profile and the posting and kept with the
    # application (tools/form_answers.py); never the resume or the letter.
    "form_answers": [("read", "Reading the questions", 20), ("write", "Writing your answers", 60),
                     ("check", "Checking every fact", 30), ("save", "Saving them with the application", 15)],
}
# Where each kind runs by default, where it can run, and whether it is a heavy job (a whole
# session of its own) that counts against the cap.
WORK_KINDS = {
    "search": {"to": "cloud", "can": ("cloud", "computer"), "heavy": True},
    "draft": {"to": "cloud", "can": ("cloud", "computer"), "heavy": True},
    "resume_for_contact": {"to": "cloud", "can": ("cloud", "computer"), "heavy": True},
    "prep": {"to": "cloud", "can": ("cloud", "computer"), "heavy": True},
    "network": {"to": "cloud", "can": ("cloud", "computer"), "heavy": True},
    "reply": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "follow_up": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "brief": {"to": "cloud", "can": ("cloud",), "heavy": False},
    "research": {"to": "cloud", "can": ("cloud", "computer"), "heavy": False},
    "update": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "talk": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "files": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "tweak": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "evaluate": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "general_resume": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "own_profile": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "republish": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "profile": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
    "form_answers": {"to": "either", "can": ("cloud", "computer"), "heavy": False},
}
assert set(STAGES) == set(WORK_KINDS)
# Three big jobs at once on one computer (a search, a networking run and an interview prep, the
# maintainer's own example, 2026-10-29), and an urgent one more. The work and its cost are the
# same run side by side or one after another; the cap only keeps one computer's disk and memory
# clear (a search round's stage files, a batch's LaTeX compiles). In the cloud each big job runs
# in a chat of its own, on a computer of its own, so ten run at once: three at a time held a
# fourth and fifth application back while the first three were still starting (the maintainer,
# 2026-11-03: "i could generate 5, 10, 20 cvs and cover letters in one go").
HEAVY_CAP = 3
HEAVY_CAP_CHATS = 10
ACTIVE = ("claimed", "running")
# A job whose chat stopped is started again by itself this many times in all (the first try
# included); after that it waits for the person's "Ask Claude again".
AUTO_TRIES = 2
FINISHED = ("done", "failed", "stopped")
# A job stopped on the same sign-in more than this many times is asked in words the page never
# answers by itself (SIGNIN_ON_COMPUTER; CC-11). Never "signed out": the page takes those words
# for a sign-in it makes itself (app.js signinNeeded).
SIGNIN_STOPS_MAX = 2
SIGNIN_ON_COMPUTER = ("LinkedIn keeps asking Claude's browser on your computer to sign in. Sign "
                      "in there, in the Claude app on your computer, then answer this so Claude "
                      "carries on.")
# The sign-ins a question can be (finish, `signin`): the page has its own way to make each.
SIGNINS = ("linkedin",)
# A claim not moved on in this long is not believed: a lock it holds is free again.
LEASE_S = 30 * 60


# ------------------------------------------------------------------ status changes

# Every change of a work item's status is made by one of the functions here, so each sets and
# clears the same fields every time, whoever writes it: an answer on the page left the question
# (`needs`, `asked_you_at`) on work back in the queue, a claim kept it, a pin made work running
# with nobody's claim, and a sign-in seen on the computer had its own list again (the audit of
# 2026-11-10, PE-1, PE-11 and CC-3). The page's own answer (templates/app/app.js answerWork)
# writes what `answered` writes, and a test holds the two together.
ASKED = ("note", "needs", "asked_you_at", "choices")    # a question put to the person
HELD = ("claimed_by", "claimed_at", "lease_until")      # a chat's hold on the work


def answered(item: dict, answer: str, at: str) -> dict:
    """needs_you -> queued: the person's answer kept in `args.answers` under the question it
    answers, the question cleared, nobody's claim, and back in the queue as a job of its own
    (the batch it was drafted `with` may have finished long since). When the question was
    asked is kept as `last_asked_at`: a chat on the computer still waiting for a sign-in is at
    work until SIGNIN_WAIT_S from it (tools/computer.py waiting)."""
    args = dict(item.get("args")) if isinstance(item.get("args"), dict) else {}
    answers = dict(args.get("answers")) if isinstance(args.get("answers"), dict) else {}
    answers[str(item.get("note") or "question")[:200]] = answer
    args["answers"] = answers
    return {"args": args, "status": "queued", "answered_at": at,
            "last_asked_at": item.get("asked_you_at") or None, "with": None,
            **{k: None for k in ASKED + HELD}}


def taken(item: dict, chat: str, kind: str, at: str, until: str, running: bool = False) -> dict:
    """queued (or answered, or a claim gone quiet) -> claimed, or running at its first stage:
    this chat's claim, as the kind of chat it claimed as, and nothing of the last try left
    (its batch, stage, waiting line, error, and the question its answer replied to). A
    question answered on the page put the item back with the last try's batch, stage, steps
    and a waiting line, and it was then counted as part of a job that had ended (engine
    audit, 2026-11-03)."""
    out: dict = {"status": "running" if running else "claimed", "claimed_by": chat,
                 "claimed_at": at, "lease_until": until, "claimed_as": kind,
                 "stage": 0, "stage_at": at if running else None}
    for k in ("with", "stage_line", "error", "in_chat", "blocked_at", "last_asked_at",
              "run_by") + ASKED:
        if item.get(k) not in (None, "", [], {}):
            out[k] = {"__delete__": True}
    if item.get("answered_at"):
        out["steps"] = [{"at": at, "text": "Carrying on with your answer."}]
    return out


def asked(question: str, needs: dict, choices, at: str) -> dict:
    """claimed or running -> needs_you: the question on the card, nobody's claim, so their
    answer puts it back in the queue (`answered`)."""
    return {"status": "needs_you", "note": question[:600], "needs": needs, "asked_you_at": at,
            "choices": choices, "lease_until": None, "claimed_by": None}


def retried(item: dict, at: str, tab: str = "") -> dict:
    """failed, stopped or gone quiet -> queued, from the top, by the person's Try again (the
    page's retryWork writes this, field for field): nobody's claim or chat, no question, no
    error, its next attempt."""
    return {"status": "queued", "stop_asked": False, "asked_at": at, "asked_from": {"tab": tab},
            "stage": 0, "stage_at": None, "steps": [], "error": None, "finished_at": None,
            "with": None, "attempt": int(item.get("attempt") or 1) + 1, "claimed_as": None,
            "run_by": None, "in_chat": None, "blocked_at": None, "withdrawn": None,
            **{k: None for k in ASKED + HELD}}


def applied(item: dict, fields: dict) -> dict:
    """`item` as the store holds it once `fields` are written: None and a delete clear a field.
    For a folder kept as the write will leave it (_keep_dump)."""
    out = dict(item)
    for k, v in fields.items():
        if v is None or (isinstance(v, dict) and v.get("__delete__")):
            out.pop(k, None)
        else:
            out[k] = v
    return out


def ended(item: dict, status: str, at: str) -> dict:
    """-> done, failed or stopped: finished, its lease gone, and no question left on it (a
    question withdrawn kept its Answer box under "Stopped")."""
    return {"status": status, "finished_at": at, "lease_until": None,
            **{k: None for k in ASKED if item.get(k) not in (None, "", [], {})}}


def work_times(db: dict, now: dt.datetime, days: int = 30, least: int = 3) -> dict:
    """{kind: seconds} for each kind of work this copy has finished at least `least` times in
    the last `days`: the median of finished_at minus claimed_at, one item at a time (a batch
    of drafts is that many items). The page's gauge says it, falling back to the kind's
    default stages where there is no history (templates/app/DESIGN.md, the gauge): "about 3
    minutes" for work that takes this person's Claude twelve said nothing true (the
    maintainer, 2026-11-05)."""
    import app_model
    now = now if now.tzinfo else now.replace(tzinfo=dt.timezone.utc)
    by: dict = {}
    for doc in (db.get("work") or {}).values():
        w = doc.get("data") if isinstance(doc, dict) and "data" in doc else doc
        if not isinstance(w, dict) or str(w.get("status") or "") != "done":
            continue
        start = app_model.parse_time(w.get("claimed_at"))
        end = app_model.parse_time(w.get("finished_at"))
        if not start or not end or (now - end).days > days:
            continue
        took = (end - start).total_seconds()
        if 5 <= took <= 4 * 3600 and str(w.get("kind") or "") in STAGES:
            # A note rewritten on a profile read is `network` work, but one note, not a run:
            # counted apart, so neither's minutes are the other's (REWRITE_STAGES). The CV
            # drafted alone likewise (RESUME_ONLY_STAGES).
            rewrite = w["kind"] == "network" and isinstance(w.get("args"), dict) \
                and w["args"].get("rewrite")
            by.setdefault(REWRITE_KIND if rewrite else RESUME_ONLY_KIND if resume_only(w)
                          else str(w["kind"]), []).append(took)
    out = {}
    for kind, xs in sorted(by.items()):
        if len(xs) >= least:
            xs.sort()
            mid = len(xs) // 2
            out[kind] = int(round(xs[mid] if len(xs) % 2 else (xs[mid - 1] + xs[mid]) / 2))
    return out


# A note rewritten on a profile just read or pasted (app_actions._queue_rewrite: `network` work
# with args.rewrite): one note written and checked, never a run's finding and reading. The
# "Paste their profile" gauge says this, or this copy's own rewrites' time once it has three
# (work_times, under REWRITE_KIND), never a whole networking run's: it said "a lot of your
# allowance" (the maintainer, 2026-11-07).
REWRITE_KIND = "rewrite"
REWRITE_STAGES = [("start", "Getting started", 30), ("write", "Rewriting the note", 60),
                  ("check", "Checking", 45)]


# The resume drafted alone (`draft` work with args.resume_only, the page's "Draft the resume
# only"): the draft's own stages without the employer research, which the drafting workflow never
# runs for it, the research being only for the letter (.claude/workflows/draft-applications.js,
# NO_RESEARCH). The other stages are the draft's as they are: nothing measures how much of each
# the letter takes. Its gauge says this copy's own CV-only drafts' time once it has three
# (work_times, under RESUME_ONLY_KIND), else these: it said a full draft's minutes, and the
# cheaper choice read as no cheaper (the screen review, 2026-11-11).
RESUME_ONLY_KIND = "draft_resume_only"
RESUME_ONLY_STAGES = [s for s in STAGES["draft"] if s[0] != "research"]


def resume_only(item: dict) -> bool:
    """Whether this work drafts the resume alone."""
    return str(item.get("kind") or "") == "draft" and isinstance(item.get("args"), dict) \
        and item["args"].get("resume_only") is True


def rewrite_seconds(work_time: dict | None = None) -> int:
    """How long one note's rewrite takes this copy's Claude: its own median, else the default."""
    got = (work_time or {}).get(REWRITE_KIND)
    if isinstance(got, (int, float)) and not isinstance(got, bool) and got > 0:
        return int(got)
    return sum(s for _, _, s in REWRITE_STAGES)


def progress(kind: str) -> dict:
    """The default stages of a kind of work, with their usual seconds (the resume drafted alone
    by its own name, RESUME_ONLY_KIND)."""
    rows = RESUME_ONLY_STAGES if kind == RESUME_ONLY_KIND else STAGES.get(kind)
    if rows is None:
        raise KeyError(f"no kind of work {kind!r}; one of {', '.join(sorted(STAGES))}")
    stages = [{"key": k, "name": n, "est_s": s} for k, n, s in rows]
    return {"kind": kind, "stages": stages, "total_s": sum(s["est_s"] for s in stages)}


# A search asked to draft what it finds (args.draft: the page's Find jobs, "Draft every one as
# it is found") is one job: the search, then a draft of each job that passes every rule, each
# claimed with it as it is found (search_drafts), so the drafting workflow writes them together
# in the search's own chat while it goes on, and its card counts them, "2 of 5 drafted". "Find
# N jobs and draft them all" took two searches and 13 chats run by hand (the maintainer,
# 2026-11-05). Its stages end with this one; DRAFT_ALL_MAX is the most it drafts in one go.
SEARCH_DRAFT_STAGE = ("draft", "Drafting each one", 900)
DRAFT_ALL_MAX = 25
DRAFTED = "drafted"


def drafts_all(item: dict) -> bool:
    """Whether this work is a search that drafts every job it finds."""
    args = item.get("args") if isinstance(item.get("args"), dict) else {}
    return str(item.get("kind") or "") == "search" and args.get("draft") is True


def draft_total(item: dict) -> int:
    """How many a search that drafts what it finds drafts: the number asked for (every one
    that fits, 0, is DRAFT_ALL_MAX), never more than DRAFT_ALL_MAX."""
    args = item.get("args") if isinstance(item.get("args"), dict) else {}
    try:
        n = int(args.get("size") or 10)
    except (TypeError, ValueError):
        n = 10
    return DRAFT_ALL_MAX if n <= 0 else min(n, DRAFT_ALL_MAX)


def item_stages(item: dict) -> list[dict]:
    """A work item's stages, its kind's own, and a search's that drafts what it finds ending
    with drafting each one."""
    stages = progress(str(item.get("kind") or ""))["stages"]
    if drafts_all(item):
        k, n, s = SEARCH_DRAFT_STAGE
        stages = stages + [{"key": k, "name": n, "est_s": s}]
    return stages


def can_take(item: dict, chat_kind: str) -> bool:
    """Whether a chat of this kind can do a work item. One chat answers the page
    (tools/app_listen.py), so work never waits for a chat of the other kind: the item's `to`
    is only where the page expected it to run. A brief alone needs the cloud, since it comes
    with the computer off; work sent to the computer (`to: computer`, a LinkedIn read) needs a
    chat with the computer's browser (computer_only)."""
    kind = WORK_KINDS.get(str(item.get("kind") or ""))
    return kind is not None and chat_kind in kind["can"] and not computer_only(item, chat_kind)


# Work that needs the person's own computer: a LinkedIn read, in the Browser pane of the
# Claude desktop app there. A cloud chat claimed such a run and closed it with "Can't read
# LinkedIn from here" (2026-11-09), so the engine refuses it to any chat but a computer one:
# a chat on the computer, or a cloud chat lent the computer's browser, which says so with
# `--kind computer` (tools/computer.py route). What such a chat is told instead is here.
COMPUTER_ONLY_REFUSAL = ("this needs the person's computer (a LinkedIn read): a cloud chat never "
                      "claims, finishes or fails it. Start it there instead: python3 "
                      "tools/computer.py route")
# The kinds whose `to: computer` means a LinkedIn read (a networking run, its reads and
# rewrites), and the flag any other item sets when it needs one (`args.read_on_computer`).
# Elsewhere `to: computer` is only where the page expected it to run (its listener was on
# the computer), and any chat may still take it: 4.3 stranded work that way.
READS_ON_COMPUTER = ("network",)


def claimed_kind(item: dict, chat_kind: str, chat: str = "") -> str:
    """The kind of chat writing to `item`: the kind its claim was made as (`claimed_as`) when
    `chat` is the one that claimed it, else `chat_kind`. A cloud chat lent the computer's
    browser claims as a computer chat, and the finish it runs is its claim's."""
    if chat and str(item.get("claimed_by") or "") == str(chat) \
            and str(item.get("claimed_as") or "") == "computer":
        return "computer"
    return chat_kind


def computer_only(item: dict, chat_kind: str) -> str:
    """Why a chat of `chat_kind` may not claim, finish or fail `item`, or "": it is sent to the
    computer for a LinkedIn read and this chat is not one. Their own Stop is the one way a
    cloud chat ends it."""
    if str(item.get("to") or "") != "computer" or chat_kind == "computer":
        return ""
    args = item.get("args") if isinstance(item.get("args"), dict) else {}
    if str(item.get("kind") or "") in READS_ON_COMPUTER or args.get("read_on_computer"):
        return COMPUTER_ONLY_REFUSAL
    return ""


def _key(text) -> str:
    try:
        from company_key import key
        k = key(text)
    except Exception:  # noqa: BLE001
        k = str(text or "").lower()
    return safe_id(k.replace(" ", "_"))


def locks_for(item: dict) -> list[str]:
    """The locks a work item holds while it runs (WORKFLOWS.md section 2): one job that
    writes resumes or letters per employer, one search, one networking run per employer,
    one job per contact, one update. A tweak takes its employer's lock (or its contact's,
    for a message), so it and a draft there never run at once."""
    kind = str(item.get("kind") or "")
    args = item.get("args") or {}
    target = args.get("target") if isinstance(args.get("target"), dict) else {}
    company = args.get("company") or args.get("employer") or target.get("company") or ""
    contact = args.get("contact_id") or args.get("contact") or target.get("contact") or ""
    out = []
    if kind in ("draft", "resume_for_contact", "tweak") and company:
        out.append(f"emp~{_key(company)}")
    if kind == "search":
        out.append("search")
    if kind == "network":
        # A read of named people (args.contacts, read_first or rewrite, as a read for the
        # computer is queued) holds each person's lock: held by the whole run's "network", it
        # waited behind any networking run in the cloud (the builder audit, 2026-11-10, CC-7).
        named = [str(c) for c in (args.get("contacts") or [])
                 if str(c or "").strip()] if isinstance(args.get("contacts"), list) else []
        if not named and contact and args.get("rewrite"):
            named = [str(contact)]
        if company:
            out.append(f"net~{_key(company)}")
        elif named and (args.get("read_first") or args.get("rewrite")):
            out.extend(f"contact~{safe_id(c)}" for c in dict.fromkeys(named))
        else:
            out.append("network")
    if kind in ("reply", "follow_up", "resume_for_contact", "tweak", "prep") and contact:
        out.append(f"contact~{safe_id(contact)}")
    if kind == "update":
        out.append("update")
    return out


def _time(value) -> dt.datetime | None:
    import app_model
    return app_model.parse_time(value)


def _live_claim(item: dict, now: dt.datetime, work: dict | None = None) -> bool:
    """Is this item held by a chat right now: claimed or running, and moved on lately? An
    item claimed `with` another (a draft batch is one job) is held while its leader is: the
    job pins the leader, and the other postings of the batch were taken again by a second
    job half an hour in, while the first still wrote them (engine audit, 2026-11-03)."""
    if str(item.get("status") or "") not in ACTIVE:
        return False
    lead = str(item.get("with") or "") if work is not None else ""
    if lead and lead in work:
        led = work[lead]["data"]
        if str(led.get("claimed_by") or "") == str(item.get("claimed_by") or "") and \
                _live_claim(led, now):
            return True
    until = _time(item.get("lease_until"))
    if until is not None:
        return until > now
    last = max([t for t in (_time(item.get("stage_at")), _time(item.get("claimed_at"))) if t],
               default=None)
    return last is None or (now - last).total_seconds() < LEASE_S


def held_locks(db: dict, now: dt.datetime) -> dict:
    """{lock id: work id} for every lock some live job holds, from the locks collection and
    from the running items themselves (a lock document may not have been written yet)."""
    held = {}
    work = db.get("work") or {}
    for wid, doc in work.items():
        if _live_claim(doc["data"], now, work):
            for lock in locks_for(doc["data"]):
                held[lock] = wid
    for lid, doc in (db.get("locks") or {}).items():
        d = doc["data"]
        owner = str(d.get("work") or "")
        until = _time(d.get("until"))
        item = (work.get(owner) or {}).get("data")
        if item is None or not _live_claim(item, now, work):
            # Its job finished, stalled or is gone: the lock is free. A finished job is not
            # in a read of the queue, so its lock held the next draft for that employer for
            # half an hour, with nothing to wake the queue after (engine audit, 2026-11-03).
            continue
        if until is not None and until <= now:
            continue
        held.setdefault(lid, owner)
    return held


# A question typed in the page's Chat (a `talk` with its thread and no card it is about) gets a
# chat of its own where the chat that answers the page can start one, as a big job does: the
# maintainer, issue #226, "like as if u did a job search or people search etc with the same
# limits and cleanups". One such chat at a time answers every Chat question: it takes the next
# one waiting when it finishes (`next --job-chat --questions`), and while it is at work the
# chat that answers the page leaves Chat questions to it. It counts against the same cap as
# the big jobs' chats (HEAVY_CAP_CHATS) and is put away as theirs are, when its work has ended
# (tidy.py finished_jobs). Where none can be started, the question is answered first, here.
# Its name is this and its day ("Last Job Search · Chat questions, 16 Nov", issue #289);
# "Job search: Chat" before, which a claim made then still carries.
QUESTION_CHAT_TITLE = "Last Job Search \u00b7 Chat questions"
OLD_QUESTION_CHAT_TITLE = "Job search: Chat"


def chat_question(item: dict) -> bool:
    """Is this work a question typed in the page's Chat (QUESTION_CHAT_TITLE)?"""
    args = item.get("args") if isinstance(item.get("args"), dict) else {}
    return str(item.get("kind") or "") == "talk" and not args.get("about")


def in_question_chat(item: dict) -> bool:
    """Was this work claimed for the Chat's own chat (its claim names that chat's title)?"""
    return str(item.get("chat_title") or "").startswith((QUESTION_CHAT_TITLE,
                                                          OLD_QUESTION_CHAT_TITLE))


def question_chat_live(db: dict, now: dt.datetime) -> bool:
    """Is the Chat's own chat at work: a question claimed for it, its claim not run out?"""
    work = db.get("work") or {}
    return any(in_question_chat(d["data"]) and _live_claim(d["data"], now, work)
               for d in work.values())


def busy_here(db: dict, chat: str, chat_kind: str, now: dt.datetime, but: str = "") -> bool:
    """Has the chat that answers the page other work of its own, running or waiting? Only then
    does a Chat question get a chat of its own (the coordinator, issue #226): with nothing else
    going on it is answered in place, which is quicker than a fresh chat's full start. Its own
    is work it does itself: small work queued that it can take (never a big job, which runs in
    a chat of its own, nor another Chat question, answered in the same pass), and work it holds
    a live claim on that runs here (no chat of its own named on it)."""
    work = db.get("work") or {}
    for wid, doc in work.items():
        d = doc["data"]
        if wid in (but, safe_id(but)) or WORK_KINDS.get(str(d.get("kind") or "")) is None:
            continue
        status = str(d.get("status") or "")
        heavy = WORK_KINDS[str(d["kind"])].get("heavy")
        if status == "queued" and not d.get("stop_asked") and not heavy \
                and not chat_question(d) and can_take(d, chat_kind):
            return True
        if status in ACTIVE and str(d.get("claimed_by") or "") == chat and not heavy \
                and not d.get("chat_title") and not d.get("run_by") \
                and _live_claim(d, now, work):
            return True
    return False


def let_go(db: dict, work_id: str, chat: str, now: dt.datetime, out_dir: str) -> list[str]:
    """claimed for the Chat's own chat -> queued again, at once, when that chat could not be
    started (create_session refused or failed): nobody's claim, no chat named on it, and
    `own_chat: "refused"`, so the chat that answers the page takes it next and answers it in
    place (app.choose), never after the claim's thirty minutes ran out (issue #226). The batch
    files, pinned to the item's version; ValueError where it is not this chat's to let go."""
    doc = (db.get("work") or {}).get(safe_id(work_id))
    if doc is None:
        raise ValueError(f"no work item {work_id} in this read")
    item = doc["data"]
    if str(item.get("status") or "") not in ACTIVE or str(item.get("claimed_by") or "") != chat:
        raise ValueError(f"{work_id} is not claimed by this chat, so it is left as it is")
    w = Writes(out_dir)
    w.add("update", "work", safe_id(work_id),
          {"status": "queued", "claimed_by": None, "claimed_at": None, "lease_until": None,
           "claimed_as": None, "chat_title": None, "run_by": None, "stage": 0,
           "stage_at": None, "own_chat": "refused"},
          if_version=doc["version"])
    return w.save("let-go")


def chats_at_work(db: dict, now: dt.datetime) -> int:
    """How many cloud chats of their own are at work: each big job (a batch counted once) and
    the Chat's own chat, against HEAVY_CAP_CHATS."""
    work = db.get("work") or {}
    return sum(1 for d in work.values() if _live_claim(d["data"], now, work)
               and not d["data"].get("with")
               and (WORK_KINDS.get(str(d["data"].get("kind") or ""), {}).get("heavy")
                    or in_question_chat(d["data"]))
               and not (d["data"].get("claimed_as") == "computer"
                        or computer_only(d["data"], "cloud")))


# A question the person asked Claude (a `talk`: the page's Chat, or a card's Ask Claude) goes
# before every other piece of work of the same urgency: a message change, a redraft, a draft.
# Taken oldest first like the rest, a question asked behind three message changes waited while
# each was done, and the page said the answer would follow in a moment (issue #226). An update
# or a republish is never put behind it (UPDATES_FIRST): it changes the code the answer runs on.
ASKED_FIRST = ("talk",)
UPDATES_FIRST = ("update", "republish")
# A big job is handed out next, before the light work the chat that answers the page does
# itself, wherever it starts in a chat of its own (`heavy_first`: a cloud chat that starts
# them): starting it is one call, and it then runs beside that work. Taken oldest first with the
# rest, a resume asked for after four message changes sat at "Getting started" for eight
# minutes while each change was made (issue #231).


def next_item(db: dict, chat_kind: str, now: dt.datetime,
              cap: int = HEAVY_CAP, heavy_only: bool = False,
              to_only: str = "", questions_only: bool = False,
              skip_questions: bool = False, heavy_first: bool = False) -> dict | None:
    """The queued work item this chat should claim, or None.

    A kind of work it can do (can_take), the most urgent first, a question before anything
    else as urgent (ASKED_FIRST), and then the oldest asked, never past the heavy-job cap (urgent
    may take one more), and never one whose locks another live job holds. `to_only`
    ("computer"): only work sent there, for the chat the app started on the computer for it.
    `questions_only`: only a Chat question, for the Chat's own chat; `skip_questions`: none,
    for the chat that answers the page while the Chat's own chat is at work (chat_question).
    `heavy_first`: a big job before light work of the same urgency, after a question or an
    update, for a chat that starts each big job in a chat of its own (issue #231)."""
    work = db.get("work") or {}
    held = held_locks(db, now)
    # A batch is one job: its other postings (`with` its leader) take no place of their own,
    # or one batch of three filled the cap (engine audit, 2026-11-03).
    # The computer's room is its own: a chat the app started there counts only the jobs on the
    # computer (claimed as a computer chat's, or sent there). Counting the cloud's too, three
    # cloud searches or drafts left it nothing to take, and another chat was started there half
    # an hour on (the builder audit, 2026-11-10, CC-7).
    # And the cloud's room is the cloud's: reads on the computer never fill it (the second
    # audit, 2026-11-10, C7).
    def on_computer(d: dict) -> bool:
        return d.get("claimed_as") == "computer" or bool(computer_only(d, "cloud"))
    # The Chat's own chat takes a place as a big job's does (QUESTION_CHAT_TITLE).
    heavy = sum(1 for d in work.values() if _live_claim(d["data"], now, work)
                and not d["data"].get("with")
                and (WORK_KINDS.get(str(d["data"].get("kind") or ""), {}).get("heavy")
                     or in_question_chat(d["data"]))
                and (on_computer(d["data"]) if to_only == "computer" else
                     not on_computer(d["data"]) if chat_kind == "cloud" else True))
    queued = []
    for wid, doc in work.items():
        item = doc["data"]
        kind = WORK_KINDS.get(str(item.get("kind") or ""))
        if kind is None or item.get("stop_asked") or (heavy_only and not kind.get("heavy")):
            continue
        if (questions_only and not chat_question(item)) or (skip_questions and chat_question(item)):
            continue
        # A job whose chat stopped (its claim not moved on for LEASE_S) is started again,
        # once, by the next chat to look: it sat "running" for good, and work for the same
        # employer could only wait (2026-11-01). A second stop is left for the person's
        # "Ask Claude again".
        # Never one a chat began for the person in that chat (`in_chat`): they are there, and
        # a second run elsewhere would do it twice; it is ended instead (stranded).
        # A job whose own chat is known (`run_by`) waits a lease more first: the chat that
        # started it asks that chat how it is (get_session) on its wakes and keeps the job
        # going while it works or waits on the person (app.py pin --alive or --blocked).
        # Started again at once, a job paused on an approval ran twice (the second audit of
        # 2026-11-10, C1).
        again = (str(item.get("status") or "") in ACTIVE and not _live_claim(item, now, work)
                 and int(item.get("attempt") or 1) < AUTO_TRIES and not item.get("in_chat")
                 and (not item.get("run_by") or _chat_quiet(item, now)))
        if str(item.get("status") or "") != "queued" and not again:
            continue
        if not can_take(item, chat_kind) or (to_only == "computer" and not computer_only(item, "cloud")):
            continue
        queued.append((-int(item.get("priority") or 0),
                       0 if str(item.get("kind") or "") in ASKED_FIRST + UPDATES_FIRST else
                       1 if heavy_first and kind.get("heavy") else 2,
                       str(item.get("asked_at") or ""), wid))
    # An update that changes how a record file is stored (args.migration) never interrupts
    # running work: it starts once nothing else is running, and work asked for meanwhile
    # waits until it has landed ("Starts after the update"). A code-only update holds
    # nothing but its own lock.
    migrating = after_update(db)
    others_live = any(_live_claim(d["data"], now, work) for d in work.values()
                      if not _is_migration(d["data"]))
    for *_, wid in sorted(queued):
        item = work[wid]["data"]
        kind = WORK_KINDS[item["kind"]]
        if migrating and (not _is_migration(item) or others_live):
            continue
        urgent = int(item.get("priority") or 0) >= 2
        if kind["heavy"] and heavy >= cap + (1 if urgent else 0):
            continue
        busy = [lk for lk in locks_for(item) if lk in held and held[lk] != wid]
        if busy:
            continue
        got = {"work": wid, "version": work[wid]["version"], "kind": item["kind"],
               "title": item.get("title") or "", "locks": locks_for(item),
               "stages": item_stages(item)}
        if drafts_all(item):
            got["draft_all"] = draft_total(item)
        if str(item.get("status") or "") in ACTIVE:
            got["again"] = int(item.get("attempt") or 1) + 1
        if item["kind"] == "tweak":
            # Several tweaks queued on one output run as one job: one wake, one render, one
            # audit (TWEAKS.md 5.1). The others are claimed with it and applied together.
            target = str(((item.get("args") or {}).get("target") or {}).get("id") or "")
            same = sorted((str(d["data"].get("asked_at") or ""), w) for w, d in work.items()
                          if w != wid and d["data"].get("kind") == "tweak"
                          and str(d["data"].get("status") or "") == "queued"
                          and not d["data"].get("stop_asked")
                          and str(((d["data"].get("args") or {}).get("target") or {}).get("id")
                                  or "") == target and target)
            got["with"] = [{"work": w, "version": work[w]["version"]} for _, w in same]
        elif item["kind"] == "follow_up":
            # Follow-ups queued together are one job, as drafts are: "Draft all" for nine
            # queued nine items, each claimed in its own batch (every claim writes the chat's
            # heartbeat) and drafted one at a time by hand, and the maintainer saw it "burning
            # tokens" (2026-11-05). Claimed `with` this one, `app.py follow-ups` drafts them all
            # in one run, in code, and finishes them in one batch.
            mine = set(got["locks"])
            same = []
            for _at, w in sorted((str(d["data"].get("asked_at") or ""), w) for w, d in work.items()
                                 if w != wid and d["data"].get("kind") == "follow_up"
                                 and str(d["data"].get("status") or "") == "queued"
                                 and not d["data"].get("stop_asked")
                                 and can_take(d["data"], chat_kind)):
                theirs = locks_for(work[w]["data"])
                if any(lk in held and held[lk] != w for lk in theirs) or mine & set(theirs):
                    continue
                same.append(w)
                mine |= set(theirs)
                if len(same) >= FOLLOW_UP_BATCH - 1:
                    break
            got["with"] = [{"work": w, "version": work[w]["version"]} for w in same]
            got["locks"] = sorted(mine)
        elif item["kind"] == "prep":
            # Interview preps queued together are one job (the maintainer, 2026-11-10: "can't
            # multiple interviews be batched into one"): one wake, the person's stories read
            # once, an employer's research and terms shared by its rounds, and every prep's
            # words written in the same pass. Each interview keeps its own work item and prep.
            mine = set(got["locks"])
            same = []
            for _at, w in sorted((str(d["data"].get("asked_at") or ""), w) for w, d in work.items()
                                 if w != wid and d["data"].get("kind") == "prep"
                                 and str(d["data"].get("status") or "") == "queued"
                                 and not d["data"].get("stop_asked")
                                 and can_take(d["data"], chat_kind)):
                theirs = locks_for(work[w]["data"])
                if any(lk in held and held[lk] != w for lk in theirs) or mine & set(theirs):
                    continue
                same.append(w)
                mine |= set(theirs)
                if len(same) >= PREP_BATCH - 1:
                    break
            got["with"] = [{"work": w, "version": work[w]["version"]} for w in same]
            got["locks"] = sorted(mine)
        elif item["kind"] == "draft":
            # Drafts queued together are one job: the drafting workflow takes a batch in one
            # run, so ten resumes asked for at once take one chat, never ten, and never wait
            # behind the cap one by one (the maintainer, 2026-10-30). Each still has its card.
            mine = set(got["locks"])
            same = []
            for _at, w in sorted((str(d["data"].get("asked_at") or ""), w) for w, d in work.items()
                                if w != wid and d["data"].get("kind") == "draft"
                                and str(d["data"].get("status") or "") == "queued"
                                and not d["data"].get("stop_asked")):
                theirs = locks_for(work[w]["data"])
                if any(lk in held and held[lk] != w for lk in theirs) or mine & set(theirs):
                    continue
                same.append(w)
                mine |= set(theirs)
                if len(same) >= DRAFT_BATCH - 1:
                    break
            got["with"] = [{"work": w, "version": work[w]["version"]} for w in same]
            got["locks"] = sorted(mine)
        return got
    return None


# A job whose chat stopped twice is never started a third time by itself: it is failed, in
# code, at the check-in, so its card offers Try again and the queue and the page's one-at-a-time
# kinds move on. It sat "running" for good before, refusing every new search and holding the
# helper's renewal (engine audit, 2026-11-03). One they asked to stop is stopped.
STRANDED_SAID = "It stopped part way twice. Tap Try again to start it once more."
# Work a chat began for the person in that chat, gone quiet: never started again elsewhere,
# ended after a lease and as long again with no word, so a long step it forgot to pin keeps it.
CHAT_STRANDED_SAID = "It stopped before it finished. Tap Try again to start it once more."
# The page offers Try again only while a job's attempt is below this (templates/app/app.js,
# `tries < 3`): a card past it said "Tap Try again" with no button to tap (the engine review,
# 2026-11-11). There, the same words send them to the page's own Ask Claude.
TRY_AGAIN_BELOW = 3
NO_TRY_AGAIN = "Ask Claude"


def try_again_said(said: str, item: dict) -> str:
    """`said` as a card shows it: "Tap Try again" only where the page offers Try again."""
    if int((item or {}).get("attempt") or 1) < TRY_AGAIN_BELOW:
        return said
    return said.replace("Tap Try again", NO_TRY_AGAIN)


def _chat_quiet(item: dict, now: dt.datetime) -> bool:
    """Has work a chat runs itself had no word for a lease past its lease? One rule, with a
    lease or without: the claim stops being live when its lease ends (`lease_until`, or a lease
    after its last word, as _live_claim reads it), and it is quiet a lease after that. Without
    a lease it was quiet the moment it stopped being live, a lease sooner than with one, and
    from its stage's start even where its claim came later (the audit of 2026-11-10, PE-12)."""
    until = _time(item.get("lease_until"))
    if until is None:
        last = max([t for t in (_time(item.get("stage_at")), _time(item.get("claimed_at"))) if t],
                   default=None)
        until = last + dt.timedelta(seconds=LEASE_S) if last is not None else None
    return until is not None and (now - until).total_seconds() >= LEASE_S


def stranded(db: dict, now: dt.datetime) -> list[str]:
    """Ids of claimed or running items no chat holds any more, that `next_item` will not start
    again: tried AUTO_TRIES times, asked to stop, or begun in a chat that has gone quiet."""
    work = db.get("work") or {}
    out = []
    for wid, d in work.items():
        item = d["data"]
        if str(item.get("status") or "") not in ACTIVE or d.get("version") is None \
                or _live_claim(item, now, work):
            continue
        if item.get("in_chat") and not item.get("stop_asked"):
            if _chat_quiet(item, now):
                out.append(wid)
            continue
        if item.get("stop_asked") or int(item.get("attempt") or 1) >= AUTO_TRIES:
            out.append(wid)
    return sorted(out)


def fail_stranded(db: dict, now: dt.datetime, out_dir: str) -> dict:
    """The batch that ends every stranded item (failed with a plain reason, or stopped), its
    locks deleted. {"ended": [ids], "batches": [...]}."""
    import app_model
    ids = stranded(db, now)
    if not ids:
        return {"ended": [], "batches": []}
    w = Writes(out_dir)
    at = app_model.stamp(now)
    work = db.get("work") or {}
    for wid in ids:
        stop = bool(work[wid]["data"].get("stop_asked"))
        said = STOPPED_SAID if stop else CHAT_STRANDED_SAID if work[wid]["data"].get("in_chat") \
            else STRANDED_SAID
        said = try_again_said(said, work[wid]["data"])
        w.add("update", "work", wid, dict(
            ended(work[wid]["data"], "stopped" if stop else "failed", at),
            error=None if stop else said, result={"summary": said, "links": []}),
            if_version=work[wid]["version"])
    for lid, lock in sorted((db.get("locks") or {}).items()):
        if str((lock.get("data") or {}).get("work") or "") in ids and not lock.get("old"):
            w.add("delete", "locks", lid, if_version=lock["version"])
    return {"ended": ids, "batches": w.save("stranded")}


# Work whose chat finished it but could not save it before it closed (its save timed out, and
# asked once more it had nothing to save: tidy.py close and plan). Its card said done over a
# result nobody could see (the "Finding jobs" chat, 2026-11-06).
LOST_SAID = ("It finished, but its results could not be saved, so they are lost. Tap Try "
             "again to do it once more.")


def lose(db: dict, ids, now: dt.datetime, out_dir: str) -> list[str]:
    """The batch that says, on each finished item's own card, that its results were lost:
    failed with LOST_SAID, so the card offers Try again. Only items still done, each pinned
    to the version read; [] where there is none."""
    import app_model
    w = Writes(out_dir)
    work = db.get("work") or {}
    for wid in dict.fromkeys(ids):
        doc = work.get(wid) or {}
        if str((doc.get("data") or {}).get("status") or "") != "done" \
                or doc.get("version") is None:
            continue
        d = doc.get("data") or {}
        # Ended again, failed, at the time it first finished: its card offers Try again.
        said = try_again_said(LOST_SAID, d)
        w.add("update", "work", wid, dict(
            ended(d, "failed", str(d.get("finished_at") or app_model.stamp(now))),
            error=said, lost_at=app_model.stamp(now),
            result={"summary": said, "links": []}), if_version=doc["version"])
    return w.save("lost") if w.entries else []


def _is_migration(item: dict) -> bool:
    return item.get("kind") == "update" and bool((item.get("args") or {}).get("migration"))


def after_update(db: dict) -> bool:
    """Is a state migration queued or running, so new work starts after it?"""
    return any(_is_migration(d["data"]) and str(d["data"].get("status") or "")
               in ("queued",) + ACTIVE for d in (db.get("work") or {}).values())


def heartbeat(chat_id: str, chat_kind: str, now: dt.datetime, busy: str | None = None,
              title: str = "", watching: bool = True) -> dict:
    """A chat's heartbeat. `watching` False: a chat that is at work but neither answers the
    page nor sits on the computer (a job's own chat, or a cloud chat lent the computer's
    browser or folder), which the page and `computer.route` never count as a chat listening."""
    import app_model
    can = sorted(k for k, v in WORK_KINDS.items() if chat_kind in v["can"])
    return {"kind": chat_kind, "title": title or f"Job search ({chat_kind})", "can": can,
            "seen_at": app_model.stamp(now), "busy": busy,
            **({} if watching else {"watching": False})}


def claim(db: dict, chosen: dict, chat_id: str, chat_kind: str, now: dt.datetime,
          out_dir: str, running: bool = False, watching: bool = True,
          beat: bool = True, extra: dict | None = None) -> list[str]:
    """The claim for `chosen` (next_item's answer) as batch files: the item pinned to the
    version read, each lock created (a lock left by a finished job is replaced, pinned to
    its version), and the chat's heartbeat. A refused batch means another chat has it.
    `running`: small work this chat does at once (`run: here`), so the claim itself marks it
    running at its first stage, and no progress pin follows: each pin was a step of a chat
    that re-reads its whole history, for work done in a minute (2026-11-03)."""
    import app_model
    work = db.get("work") or {}
    for wid in [chosen["work"]] + [o["work"] for o in chosen.get("with") or []]:
        refused = computer_only((work.get(safe_id(wid)) or {}).get("data") or {}, chat_kind)
        if refused:
            raise ValueError(f"not claimed: {refused}")
    w = Writes(out_dir)
    at = app_model.stamp(now)
    until = app_model.stamp(now + dt.timedelta(seconds=LEASE_S))

    def fresh(wid: str) -> dict:
        return taken((work.get(wid) or {}).get("data") or {}, chat_id, chat_kind, at, until,
                     running=running)

    # The kind it was claimed as, kept on the item: a cloud chat lent the computer's browser
    # claims as a computer chat, and its finish, run without `--kind computer`, was refused as
    # a cloud chat's (the release review, 2026-11-09). `finish` believes it for the claimer.
    fields = {**fresh(chosen["work"]), **(extra or {})}
    named = str((chosen.get("create_session") or {}).get("title") or "")
    if named:
        # The name of the chat started for it, so the next one started beside it is never
        # given the same name (app.where_it_runs).
        fields["chat_title"] = named
    if chosen.get("again"):
        # Started again after its chat stopped: from the top, with the stop said on its card.
        fields.update(attempt=chosen["again"], stage=0, stage_at=at if running else None,
                      steps=[{"at": at, "text": "Started again: the last try stopped part way. "
                                                "Anything it saved is kept."}])
    w.add("update", "work", chosen["work"], fields, if_version=chosen.get("version"))
    for other in chosen.get("with") or []:
        w.add("update", "work", other["work"], dict(fresh(other["work"]), **{"with": chosen["work"]}),
              if_version=other.get("version"))
    # Each lock names the item that needs it, so finishing one posting of a batch (or
    # stopping it for a question) frees its own employer and nothing else.
    owner = {}
    for wid in [o["work"] for o in chosen.get("with") or []] + [chosen["work"]]:
        for lock in locks_for((work.get(wid) or {}).get("data") or {}):
            owner[lock] = wid
    for lock in chosen.get("locks") or []:
        old = (db.get("locks") or {}).get(safe_id(lock))
        w.add("set", "locks", lock, {"work": owner.get(lock, chosen["work"]), "chat": chat_id,
                                     "since": at, "until": until},
              if_version=old["version"] if old else None)
    chats = db.get("chats") or {}
    mine = chats.get(safe_id(chat_id))
    # `busy` is the line the page shows for work asked in the chat (busy_beat), never a work
    # id: the page shows the work itself. A line already there is kept.
    line = plain_busy(((mine or {}).get("data") or {}).get("busy"), db)
    # A chat that only does this work (`watching` False) says so on its heartbeat: written as
    # a computer chat's, a cloud chat lent the computer's browser made the page and
    # computer.route believe a chat on the computer listened for twenty minutes (the release
    # review, 2026-11-09).
    # Only where the read had the heartbeats (`beat`): unread, its record was written as new,
    # pinned to nothing while the page held it at 6, and the whole claim was refused (the
    # maintainer's helper, 2026-11-10). A batch writes only what its read listed.
    if beat:
        w.add("set", "chats", chat_id, heartbeat(chat_id, chat_kind, now, busy=line,
                                                 watching=watching),
              if_version=mine["version"] if mine else None)
    return w.save("claim")


def read_has(dump_dir: str, collection: str) -> bool:
    """Did the read into `dump_dir` take `collection` (by its stored name or its old one)?"""
    names = {collection, STORE.get(collection, collection)}
    names |= {k for k, v in STORE.items() if v == collection}
    return any(os.path.isdir(os.path.join(dump_dir, n)) for n in names)


# ------------------------------------------------------------------ progress as it goes

# scrape_wide.Tally.line(), as run_round.py copies it into round.log: "progress: <job site>
# <sent>/<total> sent, <failures>[, ...][, stopped: <why> | , done | , <k> min left]".
_PROGRESS = re.compile(r"progress: (?P<name>.+?) (?P<sent>\d+)/(?P<total>\d+) sent(?P<rest>.*)$")
_FINISHED = re.compile(r", (?:done|stopped: .*)$")
_LEFT = re.compile(r", (\d+) min left$")
# The step run_round.py is on, from the "+ <python> tools/<name>.py ..." line it prints before
# each, as the search stage that step is part of: once the job sites are done, a round goes on
# setting aside, reading and scoring under the stage the chat last pinned, which is not them.
_STEP = re.compile(r"^\+ .*?tools[\\/](?P<tool>\w+)\.py\b")
_STEP_STAGE = {"scrape_wide": "scrape", "prefilter": "seen", "hydrate": "read", "text_screen": "read",
               "opportunity": "score", "fit": "score", "throttle": "score"}


def round_progress(text: str) -> dict | None:
    """How far a search's job sites have got, from run_round.py's round.log: {done, total,
    left_s, sending, stage}. Each job site's last line counts; one that is done or stopped
    counts as complete, and the time left is the longest that any site still sending says (a
    minute at least while one is), or None once none is: "0 left" read as the stage's own
    estimate called every normal round "taking longer than usual" while it read and scored
    (the release review, 2026-10-30). `stage` is the step the round is on (`_STEP_STAGE`), or
    None before the first. None before a job site's first line, unless the round is past them."""
    last: dict = {}
    stage = None
    for raw in str(text or "").splitlines():
        m = _PROGRESS.search(raw.strip())
        if m:
            last[m.group("name")] = m
        step = _STEP.search(raw.strip())
        if step and step.group("tool") in _STEP_STAGE:
            stage = _STEP_STAGE[step.group("tool")]
    if not last and stage in (None, "scrape"):
        return None
    done = total = sending = 0
    left = None
    for m in last.values():
        sent, of, rest = int(m.group("sent")), int(m.group("total")), m.group("rest")
        total += of
        if _FINISHED.search(rest):
            done += of
            continue
        done += min(sent, of)
        sending += 1
        k = _LEFT.search(rest)
        if k:
            left = max(left or 0, int(k.group(1)) * 60, 60)
    return {"done": done, "total": total, "left_s": left if sending and stage in (None, "scrape") else None,
            "sending": sending, "stage": stage}


def stage_index(kind: str, stage, given: list | None = None) -> int:
    """A stage named by its key (`app.py progress <kind>`) or its number, as a number."""
    keys = [k for k, _, _ in STAGES.get(kind, [])] + (
        [SEARCH_DRAFT_STAGE[0]] if kind == "search" else [])
    n = len(given) if given else len(keys) - (1 if kind == "search" else 0)
    text = str(stage).strip()
    # Stages of its own (the resume drafted alone has no research): a key finds its stage by
    # name there, so "write" is Writing whichever number it is.
    names = [str((g or {}).get("name") or "") for g in given or [] if isinstance(g, dict)]
    named = dict((k, nm) for k, nm, _ in STAGES.get(kind, []))
    if text.isdigit():
        at = int(text)
    elif text in keys and named.get(text) in names and names.index(named[text]) != keys.index(text):
        at = names.index(named[text])
    elif text in keys:
        at = keys.index(text)
    else:
        raise KeyError(f"no stage {text!r} in {kind or 'this work'}; one of {', '.join(keys)}")
    return max(0, min(at, max(n, 1) - 1))


def _keep_dump(dump_dir: str, collection: str, doc_id: str, fields: dict, version: int) -> None:
    """The dump as it will be once this write lands, so the next pin from it is pinned to
    the right version without reading the page again. A refused write means read again."""
    where = os.path.join(dump_dir, STORE.get(collection, collection))
    if not os.path.isdir(where) and os.path.isdir(os.path.join(dump_dir, collection)):
        where = os.path.join(dump_dir, collection)
    os.makedirs(where, exist_ok=True)
    plain = os.path.join(where, safe_id(doc_id) + ".json")
    path = os.path.join(where, safe_id(doc_id).replace("~", "@") + ".json")
    _keep_read_stamp(dump_dir, os.path.basename(where), safe_id(doc_id), (path, plain))
    known = version_known(dump_dir, f"{os.path.basename(where)}/{safe_id(doc_id)}")
    if os.path.basename(where) in CHANGED_COLLECTIONS:
        # Changed here now, as the write says it was: a write that never lands is then told
        # from one that did by the next read (page_reads.assemble), whoever made this copy.
        fields = dict(fields, **{CHANGED_FIELD: changed_now()})
    if plain != path and os.path.exists(plain):
        os.remove(plain)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(dict(fields, **{VERSION_FIELD: version}), fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    if known:
        # Moved on from a number the store gave, by this folder's own write: still the store's
        # own once it lands (a refused one is put back, page_db.put_back). Kept in the index, so
        # the copy this checkout keeps of the page carries it too (page_reads.absorb), and the
        # next read laid from it is not taken for stamps alone (the review, 2026-11-11).
        index_versions(dump_dir, {_index_key(dump_dir, path): int(version)})


READ_STAMPS = ".read-stamps.json"     # in a dump folder: each record's own stamp as read


def _keep_read_stamp(dump_dir: str, coll: str, doc_id: str, paths) -> None:
    """Before the folder's copy of a record is moved on (as it will be once a write lands),
    keep the stamp it carried as read, once: a refusal's version is kept beside that stamp
    (note_version), the one every new read of the record still shows."""
    key = f"{coll}/{doc_id}"
    side = os.path.join(dump_dir, READ_STAMPS)
    got = _read_json(side)
    got = got if isinstance(got, dict) else {}
    if key in got:
        return
    for p in paths:
        raw = _read_json(p) if os.path.isfile(p) else None
        if isinstance(raw, dict):
            _f, v, real = _version_of(raw)
            # Its stamp the number the read listed (the versions index) is the store's own.
            stem = os.path.splitext(os.path.basename(p))[0]
            real = real or listed_versions(dump_dir).get(f"{coll}/{stem}") == v
            got[key] = None if real else v
            break
    else:
        got[key] = None                     # made by this folder's own writes: no stamp read
    try:
        with open(side, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(got, fh, indent=1, sort_keys=True)
    except OSError:
        pass


def _merged(old: dict, new: dict) -> dict:
    """An update's fields over the record's: a `{"__delete__": true}` takes a field away, at
    the top or inside a field that is itself a record."""
    out = dict(old)
    for k, v in new.items():
        if v == {"__delete__": True}:
            out.pop(k, None)
        elif isinstance(v, dict) and isinstance(out.get(k), dict) and \
                "__delete__" in json.dumps(v):
            out[k] = _merged(out[k], v)
        else:
            out[k] = v
    return out


# In a dump folder: the batches keep_landed took as landed before they were sent, in order,
# each with the folder's copy of every record it moved on as it stood before (SENT_DIR). A
# refused batch never landed, nor did any sent after it: `note_version` puts those records
# back as they were, so the same command run again makes the save again. Taken as landed and
# never put back, a refused save was dropped in silence: the view run again found its own
# unsent screens already in the folder and wrote nothing (a person's copy, 2026-11-05).
SENT = ".sent.json"
SENT_DIR = ".sent"


def _sent(dump_dir: str) -> list:
    got = _read_json(os.path.join(dump_dir, SENT))
    return got if isinstance(got, list) else []


def _keep_sent(dump_dir: str, sent: list) -> None:
    try:
        with open(os.path.join(dump_dir, SENT), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(sent, fh, indent=1)
    except OSError:
        pass


def _before(dump_dir: str, n: int, coll: str, doc_id: str, names) -> None:
    """The folder's copy of one record as it stands before batch `n` moves it on, kept once
    for that batch: its file as it is, or a mark that there was none."""
    keep = os.path.join(dump_dir, SENT_DIR, str(n), coll, doc_id.replace("~", "@") + ".json")
    if os.path.exists(keep):
        return
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    raw = next((_read_json(p) for p in names if os.path.isfile(p)), None)
    got = {"file": raw} if raw is not None else {"none": True}
    # The version the read listed for it, put back with the file: left at the number this
    # batch moved it to, the record read back as one no read confirmed (issue 358).
    listed = listed_versions(dump_dir).get(_index_key(dump_dir, names[0]))
    if listed is not None:
        got["listed"] = listed
    with open(keep, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(got, fh, ensure_ascii=False)


def put_back(dump_dir: str, ref: str) -> list[str]:
    """A batch holding `ref` (`<stored collection>/<stored doc id>`) was refused: the folder's
    copy of every record that batch, and every batch sent after it, moved on is put back as it
    was, newest first, and those batches are no longer taken as landed. Returns the records
    put back; [] when no batch in this folder held `ref`."""
    sent = _sent(dump_dir)
    at = next((i for i in range(len(sent) - 1, -1, -1)
               if ref in (sent[i].get("records") or [])), None)
    if at is None:
        return []
    return _put_back_from(dump_dir, sent, at)


def _put_back_from(dump_dir: str, sent: list, at: int) -> list[str]:
    """Every batch from `sent[at]` on put back as `put_back` puts them back."""
    back: list[str] = []
    for got in reversed(sent[at:]):
        n = str(got.get("n"))
        for key in reversed(got.get("records") or []):
            coll, _, doc_id = key.partition("/")
            kept = _read_json(os.path.join(dump_dir, SENT_DIR, n, coll,
                                           doc_id.replace("~", "@") + ".json"))
            if not isinstance(kept, dict):
                continue
            where = os.path.join(dump_dir, coll)
            names = [os.path.join(where, doc_id.replace("~", "@") + ".json"),
                     os.path.join(where, doc_id + ".json")]
            for p in dict.fromkeys(names):
                if os.path.isfile(p):
                    os.remove(p)
            if not kept.get("none"):
                os.makedirs(where, exist_ok=True)
                with open(names[0], "w", encoding="utf-8", newline="\n") as fh:
                    json.dump(kept.get("file"), fh, ensure_ascii=False, indent=1)
                    fh.write("\n")
            index = _index_key(dump_dir, names[0])
            if isinstance(kept.get("listed"), int):
                index_versions(dump_dir, {index: kept["listed"]})
            elif index in listed_versions(dump_dir):
                index_versions(dump_dir, {}, drop=[index])
            back.append(key)
        shutil.rmtree(os.path.join(dump_dir, SENT_DIR, n), ignore_errors=True)
    _keep_sent(dump_dir, sent[:at])
    return list(dict.fromkeys(back))


# Writes the app's hook saw land (PostToolUse on ArtifactData `batch`, keep_sent_event), in
# the dump folder whose kept batches they belong to: what `view` takes as the page's state
# moves only once a batch is seen on the page. Taken as landed when it was built, a page
# update built again before the first was sent found its own unsent screens already there,
# made two writes of sixteen and pinned meta/now one higher each time (issue 358).
SEEN = ".sent-seen.json"
SEEN_MAX = 4000
# Beside each write's body file: the dump folders that kept a batch holding it (keep_landed),
# so the hook, which sees only the writes, knows where to say they landed.
KEPT_IN = ".kept-in.json"


def _sig(e: dict) -> str:
    """One write, as sent: its op, record, pinned version and the body it carries."""
    import hashlib
    body = ""
    path = str(e.get("file_path") or "")
    if path:
        try:
            with open(path, "rb") as fh:
                body = hashlib.sha1(fh.read()).hexdigest()
        except OSError:
            body = "?"
    return " ".join([str(e.get("op") or ""), f"{e.get('collection')}/{e.get('doc_id')}",
                     str(e.get("if_version")), body])


def _writes_in(obj, out: list) -> None:
    if isinstance(obj, dict):
        if obj.get("collection") and obj.get("doc_id"):
            out.append(obj)
            return
        for v in obj.values():
            _writes_in(v, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _writes_in(v, out)


def keep_sent_event(event: dict) -> int:
    """The hook's half for a send: an ArtifactData `batch` the store took, its writes kept as
    landed in every dump folder that kept a batch holding them (keep_landed). A refusal, or
    any other call: nothing. Returns how many writes were kept as seen."""
    if not isinstance(event, dict) or db_action(event) != "batch":
        return 0
    given = event.get("tool_input") if isinstance(event.get("tool_input"), dict) else {}
    resp = event.get("tool_response")
    # Only the response's own error flag counts as a refusal: a word search over the reply
    # read a record holding "failed" or "refused" as a refusal, and a batch that landed would
    # have been put back and sent again. A refusal missed here is what happened before issue
    # 358 was fixed: the batch kept as landed, put right by note_version on the refusal.
    if isinstance(resp, dict) and (resp.get("is_error") or resp.get("isError")
                                   or resp.get("error")):
        return 0
    writes: list = []
    _writes_in(given, writes)
    dumps: list = []
    for e in writes:
        path = str(e.get("file_path") or "")
        if path:
            got = _read_json(os.path.join(os.path.dirname(path), KEPT_IN))
            dumps += [d for d in (got if isinstance(got, list) else []) if isinstance(d, str)]
    sigs = [_sig(e) for e in writes]
    for d in dict.fromkeys(dumps):
        if not os.path.isdir(d):
            continue
        had = _read_json(os.path.join(d, SEEN))
        had = had if isinstance(had, list) else []
        try:
            with open(os.path.join(d, SEEN), "w", encoding="utf-8", newline="\n") as fh:
                json.dump(list(dict.fromkeys(had + sigs))[-SEEN_MAX:], fh, indent=0)
        except OSError:
            pass
    if dumps and sigs:
        _mark_sends_seen()
    return len(sigs) if dumps else 0


SENDS_SEEN = "ljs-sends-seen"


def _mark_sends_seen() -> None:
    """This copy's hook has recognised a send the store took: what replace_unsent relies on."""
    path = _known_path()
    if not path:
        return
    try:
        with open(os.path.join(os.path.dirname(path), SENDS_SEEN), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("1\n")
    except OSError:
        pass


def sends_seen() -> bool:
    """Has the hook ever recognised a send here? Until it has, no unsent batch is put back: a
    send the hook cannot read (another shape of event) would otherwise make every update sent
    be put back and made again, worse than issue 358 itself."""
    path = _known_path()
    return bool(path) and os.path.isfile(os.path.join(os.path.dirname(path), SENDS_SEEN))


def unconfirmed(dump_dir: str) -> list:
    """The batches this folder took as landed that no send was seen for: those after the last
    one the hook saw land, since batches go in order and a refused one stops the rest."""
    sent = _sent(dump_dir)
    got = _read_json(os.path.join(dump_dir, SEEN))
    seen = set(got) if isinstance(got, list) else set()
    last = max([i for i, s in enumerate(sent)
                if isinstance(s.get("sigs"), list) and s["sigs"]
                and all(x in seen for x in s["sigs"])] + [-1])
    return sent[last + 1:]


def replace_unsent(dump_dir: str, by: str) -> list[str]:
    """Before a command `by` builds again over `dump_dir`: a batch an earlier run of it kept
    as landed and that no send was seen for is put back, with every one kept after it, so the
    new build carries every change and is pinned to the versions last read, never past its
    own unsent batch (issue 358). Only where this chat's hook keeps what it sees (the folder's
    read was kept by it, kept_by_hook): with no hook no send is ever seen, and every update
    sent would be made again. Returns the records put back."""
    if not dump_dir or not kept_by_hook(dump_dir) or not sends_seen():
        return []
    sent = _sent(dump_dir)
    tail = unconfirmed(dump_dir)
    start = len(sent) - len(tail)
    at = next((start + i for i, s in enumerate(tail) if s.get("by") == by), None)
    if at is None:
        return []
    return _put_back_from(dump_dir, sent, at)


def _forget_read(dump_dir: str, keys) -> None:
    """A read laid these records into the folder as the page holds them: no kept batch puts
    them back over it any more."""
    keys = set(keys)
    sent = _sent(dump_dir)
    if not keys or not sent:
        return
    changed = False
    for s in sent:
        recs = s.get("records") or []
        left = [r for r in recs if r not in keys]
        if len(left) != len(recs):
            s["records"] = left
            changed = True
    if changed:
        _keep_sent(dump_dir, sent)


def keep_landed(dump_dir: str, batches, skip=(), by: str = "") -> None:
    """The dump as it will be once `batches` land, so the next command over the same folder
    pins to the versions they leave and sees what they made (a work item a tap queued, a
    claim already taken), with no second read. Collections in `skip` are left as read: a
    tap's claim takes the person's words off the page, and the dump keeps them for `apply`.
    A refused batch is put back by `note_version` (`put_back`), never left as landed; one
    kept `by` a command and never seen sent is put back when that command builds again over
    the folder (`replace_unsent`)."""
    sent = _sent(dump_dir)
    for path in batches or ():
        sigs: list[str] = []
        for e in _read_json(path) or []:
            sigs.append(_sig(e))
            body = str(e.get("file_path") or "")
            if body:
                _kept_in(os.path.dirname(body), dump_dir)
        n = max([int(s.get("n") or 0) for s in sent] + [0]) + 1
        records: list[str] = []
        for e in _read_json(path) or []:
            coll, doc_id = str(e.get("collection") or ""), str(e.get("doc_id") or "")
            if not coll or not doc_id or coll in skip or _LOGICAL.get(coll, coll) in skip:
                continue
            where = os.path.join(dump_dir, coll)
            names = [os.path.join(where, doc_id.replace("~", "@") + ".json"),
                     os.path.join(where, doc_id + ".json")]
            try:
                _before(dump_dir, n, coll, doc_id, names)
                records.append(f"{coll}/{doc_id}")
            except OSError:
                pass
            if e.get("op") == "delete":
                for p in dict.fromkeys(names):
                    if os.path.isfile(p):
                        os.remove(p)
                continue
            body = _read_json(e.get("file_path") or "")
            if not isinstance(body, dict):
                continue
            version = body.pop(VERSION_FIELD, None)
            if not isinstance(version, int):
                version = int(e.get("if_version") or 0) + 1
            if e.get("op") == "update":
                old = next((unwrap(_read_json(p))[0] for p in names if os.path.isfile(p)), {})
                body = _merged(old, body)
            _keep_dump(dump_dir, coll, doc_id, body, version)
        if records:
            sent.append({"n": n, "batch": os.path.abspath(path), "records": records,
                         "sigs": sigs, **({"by": by} if by else {})})
    if batches:
        _keep_sent(dump_dir, sent)


def _kept_in(body_dir: str, dump_dir: str) -> None:
    mark = os.path.join(body_dir, KEPT_IN)
    had = _read_json(mark)
    had = had if isinstance(had, list) else []
    d = os.path.abspath(dump_dir)
    if d in had:
        return
    try:
        with open(mark, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(had + [d], fh)
    except OSError:
        pass


def note_version(dump_dir: str, ref: str, version: int) -> str:
    """The version a refused write named for one record (`<collection>/<doc id>`), kept in the
    dump, so the command run again pins to it. A record a writer left with a wrong `_v` was
    read back at that wrong version, every write to it refused, and the item stranded however
    often it was read again (engine audit, 2026-11-03): the store's refusal names the version
    it holds. Returns the record's id; KeyError when the dump does not hold it."""
    coll, _, doc_id = str(ref or "").strip().strip("/").rpartition("/")
    if not coll or not doc_id or int(version) < 1:
        raise KeyError("name it as <collection>/<doc id>, with the version the refusal gave")
    logical = _LOGICAL.get(coll, coll)
    if logical == "meta":
        doc_id = _LOGICAL_DOC.get(("meta", doc_id), doc_id)
    # The refused batch never landed, nor any sent after it: the folder's copy of what they
    # moved on is put back first, so the command run again makes the whole save again,
    # pinned to the store's number, rather than finding it already made and writing nothing.
    put_back(dump_dir, "/".join(stored(logical, safe_id(doc_id).replace("@", "~"))))
    db = load(dump_dir)
    doc = (db.get(logical) or {}).get(safe_id(doc_id).replace("@", "~"))
    if doc is None:
        raise KeyError(f"no {coll}/{doc_id} in {dump_dir}: read it again into this folder")
    store_coll, store_id = stored(logical, doc_id)
    # The stamp the record itself carries, as read: kept beside the store's number, so a new
    # read of the same record, still stamped wrong, is pinned right (KNOWN_VERSIONS).
    stamp = None
    side = _read_json(os.path.join(dump_dir, READ_STAMPS))
    if isinstance(side, dict) and f"{store_coll}/{store_id}" in side:
        # Moved on in this folder by a write not yet landed: the stamp as read.
        stamp = side[f"{store_coll}/{store_id}"]
    else:
        for name in (store_id.replace("~", "@"), store_id):
            raw = _read_json(os.path.join(dump_dir, store_coll, name + ".json"))
            if isinstance(raw, dict):
                _f, v, real = _version_of(raw)
                stamp = None if real else v
                break
    if stamp is not None and stamp != int(version):
        remember_version(f"{store_coll}/{store_id}", stamp, int(version))
    _keep_dump(dump_dir, store_coll, store_id, dict(doc["data"]), int(version))
    key = f"{store_coll}/{store_id}"
    _count_refusal(dump_dir, key)
    return key


def _count_refusal(dump_dir: str, key: str) -> None:
    tries = _read_json(os.path.join(dump_dir, REFUSED))
    tries = tries if isinstance(tries, dict) else {}
    tries[key] = int(tries.get(key) or 0) + 1
    try:
        with open(os.path.join(dump_dir, REFUSED), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(tries, fh, indent=1, sort_keys=True)
    except OSError:
        pass


def take_back(dump_dir: str, ref: str) -> str:
    """A refusal that named no version (the record exists, and the write carried none, as one
    the folder never read): the refused batch, and any sent after it, taken back as
    `note_version` takes it, so the same command makes the save again once the record is read
    into the folder. Returns the record's stored name."""
    key = stored_ref(ref)
    if "/" not in key or not key.rpartition("/")[0]:
        raise KeyError("name it as <collection>/<doc id>, as the refusal named it")
    put_back(dump_dir, key)
    _count_refusal(dump_dir, key)
    return key


def stored_ref(ref: str) -> str:
    """`<collection>/<doc id>` as the store names it, from either name of the record."""
    coll, _, doc_id = str(ref or "").strip().strip("/").rpartition("/")
    logical = _LOGICAL.get(coll, coll)
    if logical == "meta":
        doc_id = _LOGICAL_DOC.get(("meta", doc_id), doc_id)
    sc, sid = stored(logical, safe_id(doc_id).replace("@", "~"))
    return f"{sc}/{sid}"


def version_known(dump_dir: str, key: str) -> bool:
    """Is the folder's version of `key` (`<stored collection>/<doc id>`) the store's own: kept
    from the read's listing, or moved on from one by this folder's own writes (or made by
    them)? A record known only by its stamp may be wrong."""
    coll, _, doc_id = key.rpartition("/")
    side = _read_json(os.path.join(dump_dir, READ_STAMPS))
    if isinstance(side, dict) and key in side:
        return side[key] is None
    listed = listed_versions(dump_dir)
    for name in (doc_id.replace("~", "@"), doc_id):
        raw = _read_json(os.path.join(dump_dir, coll, name + ".json"))
        if isinstance(raw, dict):
            _f, v, real = _version_of(raw)
            return real or listed.get(f"{coll}/{name}") == v
    return False


def stamped_only(dump_dir: str, batches) -> list[str]:
    """The records these batches pin to a version this folder knows only by the stamp its last
    writer put on it (`_v`): no read kept the store's own number for it (keep_listed), and no
    write from this folder moved it on. A chat started outside the copy's folder runs no hook,
    and its whole page update was refused for a screen pinned to 4 where the store had 56 (the
    audit of 2026-11-10, PE-2)."""
    out = []
    for path in batches or ():
        entries = _read_json(path)
        for e in entries if isinstance(entries, list) else ():
            if not isinstance(e, dict) or e.get("if_version") is None:
                continue
            key = f"{e.get('collection')}/{e.get('doc_id')}"
            if key not in out and not version_known(dump_dir, key):
                out.append(key)
    return out


STAMPED_ONLY = ("view: {n} of the records this update writes over are known here only by the "
                "number their last writer stamped, as the read's own versions were not kept "
                "({some}). Send these batches as they are, in order (a refusal is put right by "
                "python3 tools/app.py version, which reads again what moved on); and after every "
                "read from now on, give the lines it printed (`- \"<id>\"  N bytes  version V  "
                "\"<file>\"`) to python3 tools/app.py versions <that folder> before anything else, "
                "so each write is pinned to the page's own number.")


# Stored collections every chat and the page itself write while a save is on its way.
MOVED_BY_OTHERS = ("screen", "meta", "beats")


def read_again(dump_dir: str, ref: str, missing: bool = False) -> list[str]:
    """The collections to read again into the folder before a refused save is made again:
    those of every record the refused batch (and any sent after it) pins only by its stamp,
    so the save run again is pinned to the page's own numbers, never refused once for each
    (fifty refusals for one page update, a person's computer, 2026-11-09). `missing`: the
    refusal named no version (the record exists and the write carried none), so its own
    collection too. Call before `note_version`, which takes the batch back."""
    key = stored_ref(ref)
    sent = _sent(dump_dir)
    at = next((i for i in range(len(sent) - 1, -1, -1)
               if key in (sent[i].get("records") or [])), None)
    recs = [r for s in sent[at:] for r in s.get("records") or []] if at is not None else []
    colls = {r.rpartition("/")[0] for r in recs if r != key and not version_known(dump_dir, r)}
    # What other chats move on all the time (the page's screens, its meta and heartbeats) is
    # read again too, whatever the read listed: the store names one record a refusal, so a
    # page update refused for screen/listener was refused again for meta/now (the
    # maintainer's helper, 2026-11-10). Read again once, the save made again lands once.
    colls |= {r.rpartition("/")[0] for r in recs if r.rpartition("/")[0] in MOVED_BY_OTHERS}
    if missing:
        colls.add(key.rpartition("/")[0])
    return sorted(colls)


# In a dump folder: how often the store refused a save of each record here (note_version).
REFUSED = ".refused.json"


def refusals(dump_dir: str, ref: str) -> int:
    """How often a save of `ref` (`<stored collection>/<stored doc id>`) was refused in this
    folder."""
    got = _read_json(os.path.join(dump_dir, REFUSED))
    return int(got.get(ref) or 0) if isinstance(got, dict) else 0


def not_its_claim(item: dict, chat: str, me: str = "") -> str:
    """Why a chat may not write to this item, or "": another chat claims it now. The pinned
    version is no guard, since a chat whose lease ran out reads the item afresh, re-claimed,
    and its write then lands on the other chat's claim (the release review, 2026-11-03).
    `me`: the writing chat's own id. A job's chat writes under the id of the chat that claimed
    it for it (`chat`), so two job chats started for one job, after the first went quiet,
    both passed: the job chat that runs it is kept as `run_by` (its first pin), and another
    is refused (the second audit of 2026-11-10, C1)."""
    who = str(item.get("claimed_by") or "").strip()
    chat = str(chat or "").strip()
    if chat and who and who != chat:
        return ("another chat took this job on after this one went quiet, and it is that "
                f"chat's now ({who}): write nothing more to it, and stop")
    runs = str(item.get("run_by") or "").strip()
    me = str(me or "").strip()
    if runs and me and me != runs and me != who:
        return ("another chat runs this job now, started for it after this one went quiet "
                f"({runs}): write nothing more to it, and stop")
    return ""


def run_by(item: dict, me: str) -> dict:
    """The field that keeps which chat runs a job, written by that chat's own writes: {} when
    it is known already, or the chat is the one that claimed it (it runs its own work)."""
    me = str(me or "").strip()
    if not me or me == str(item.get("claimed_by") or "") or me == str(item.get("run_by") or ""):
        return {}
    return {"run_by": me}


BLOCKED_LINE = "Waiting for you: Claude asked to go ahead with a step, in the Claude app."


def resume(db: dict, work_id: str, chat: str, chat_kind: str, now: dt.datetime, out_dir: str,
           answer: str = "", dump_dir: str = "") -> dict:
    """The batch that takes work into this chat because the person said so here: a question
    it put to them answered in this chat ("logged in"), or work waiting in the queue they
    asked this chat to do now ("just read them here"). Answered as the page answers it
    (`answered`), then claimed by this chat and running (`taken`), marked `in_chat`, so no
    other chat starts it and the page shows it going. A chat that saw the sign-in could not
    take its own question back, and the job stayed parked until the person found the card and
    tapped Done; and reads done in the chat ran twice, as the queued job was started too (the
    audit of 2026-11-10, CC-3 and CC-19). {work, batches}. KeyError for work not in the dump,
    finished, or held by another chat that is still at it; ValueError, in plain words, for a
    question with no answer given or work only the computer may do."""
    import app_model
    doc = (db.get("work") or {}).get(safe_id(work_id))
    if doc is None:
        raise KeyError(f"no work {work_id!r} in the dump; read work again")
    item = dict(doc["data"])
    status = str(item.get("status") or "queued")
    if status in FINISHED:
        raise KeyError(f"work {work_id!r} has finished; there is nothing to take back")
    if item.get("stop_asked"):
        raise KeyError(f"they asked for {work_id!r} to stop: leave it stopped")
    work = db.get("work") or {}
    who = str(item.get("claimed_by") or "")
    if status in ACTIVE and who and who != chat and _live_claim(item, now, work):
        raise KeyError(f"another chat is doing {work_id!r} now ({who}): leave it to that chat")
    refused = computer_only(item, chat_kind)
    if refused:
        raise ValueError(f"not taken: {refused}")
    answer = " ".join(str(answer or "").split())
    if status == "needs_you" and not answer:
        raise ValueError("say what they answered, in their words (--answer)")
    at = app_model.stamp(now)
    until = app_model.stamp(now + dt.timedelta(seconds=LEASE_S))
    base = dict(item)
    fields: dict = {}
    if status == "needs_you":
        fields = answered(item, answer[:2000], at)
        base = {k: v for k, v in dict(item, **fields).items() if v is not None}
    claim_fields = taken(base, chat, chat_kind, at, until, running=True)
    claim_fields.pop("in_chat", None)
    fields.update(claim_fields)
    for k, v in claim_fields.items():
        if isinstance(v, dict) and v.get("__delete__"):
            fields[k] = None
    fields.update(in_chat=True, last_asked_at=None)
    if not answer:
        fields["steps"] = (list(item.get("steps") or []) +
                           [{"at": at, "text": "Doing it in the chat you asked in."}])[-50:]
    w = Writes(out_dir)
    w.add("update", "work", work_id, fields, if_version=doc["version"])
    batches = w.save("resume")
    if dump_dir:
        keep_landed(dump_dir, batches)
    return {"work": work_id, "batches": batches}


def mark_alive(db: dict, work_id: str, now: dt.datetime, out_dir: str) -> dict:
    """A job running in a chat of its own whose chat is still at work (get_session says so)
    though it has not pinned for a while: its lease renewed, and nothing else, so it is never
    started a second time while it runs (the second audit of 2026-11-10, C1). {work, batches}."""
    import app_model
    doc = (db.get("work") or {}).get(safe_id(work_id))
    if doc is None:
        raise KeyError(f"no work {work_id!r} in the dump; read work again")
    if str(doc["data"].get("status") or "") not in ACTIVE:
        raise KeyError(f"work {work_id!r} is not running; write nothing to it")
    w = Writes(out_dir)
    w.add("update", "work", work_id,
          {"lease_until": app_model.stamp(now + dt.timedelta(seconds=LEASE_S))},
          if_version=doc["version"])
    return {"work": work_id, "batches": w.save("alive")}


def mark_blocked(db: dict, work_id: str, now: dt.datetime, out_dir: str) -> dict:
    """A job running in a chat of its own that stopped on a question to the person (its chat's
    status reads blocked, get_session): said on its card, in one line, with its lease kept, so
    it is never taken for stopped and ended while it waits on them (the stranger audit, X-7
    and X-8). Its own next pin clears it. {work, batches}."""
    import app_model
    doc = (db.get("work") or {}).get(safe_id(work_id))
    if doc is None:
        raise KeyError(f"no work {work_id!r} in the dump; read work again")
    item = dict(doc["data"])
    if str(item.get("status") or "") in ("done", "failed", "stopped"):
        raise KeyError(f"work {work_id!r} has finished; write nothing more to it")
    at = app_model.stamp(now)
    fields = {"blocked_at": at,
              "lease_until": app_model.stamp(now + dt.timedelta(seconds=LEASE_S))}
    steps = list(item.get("steps") or [])
    if not steps or steps[-1].get("text") != BLOCKED_LINE:
        fields["steps"] = (steps + [{"at": at, "text": BLOCKED_LINE}])[-50:]
    w = Writes(out_dir)
    w.add("update", "work", work_id, fields, if_version=doc["version"])
    return {"work": work_id, "batches": w.save("blocked")}


def pin(db: dict, work_id: str, now: dt.datetime, out_dir: str, stage=None, line: str = "",
        count: dict | None = None, left_s: int | None = None, dump_dir: str = "",
        chat: str = "", me: str = "") -> dict:
    """One pinned update of a running item: its stage (stage_at only when the stage moves
    on), one plain line in its steps, how many of how many are done, how long is left
    (`left_s`, as of `left_at`), and its lease, renewed, so long work is never taken for
    stopped. The page reads `left_s` as the stage's own estimate: a search that says
    "15 min left" is not shown as late at ten. {work, stage, count, left_s, batches}.
    `chat`: the id the job was claimed under; another chat's claim is a KeyError. `me`: the
    pinning chat's own id, kept as `run_by` (not_its_claim)."""
    import app_model
    doc = (db.get("work") or {}).get(safe_id(work_id))
    if doc is None:
        raise KeyError(f"no work {work_id!r} in the dump; read work again")
    item = dict(doc["data"])
    if str(item.get("status") or "") in ("done", "failed", "stopped"):
        raise KeyError(f"work {work_id!r} has finished; write nothing more to it")
    taken = not_its_claim(item, chat, me)
    if taken:
        raise KeyError(taken)
    if item.get("stop_asked"):
        # They tapped Stop: no stage is pinned, the work is stopped (the app skill, step 4).
        return {"work": work_id, "stop_asked": True, "batches": []}
    # Only work some chat holds is pinned: a pin on work waiting for the person, or in the
    # queue, made it running with nobody's claim, so any chat could pin or finish it, the tidy
    # passed it by, and once its lease ran out it was handed to another chat (the audit of
    # 2026-11-10, PE-1). Its claim comes first (app.py next, or app.py resume).
    if str(item.get("status") or "queued") not in ACTIVE or not str(item.get("claimed_by") or ""):
        raise KeyError(f"work {work_id!r} is not claimed by any chat ({item.get('status') or 'queued'}): "
                       "claim it first (python3 tools/app.py resume, or next), then pin it")
    if not str(chat or "").strip() and _live_claim(item, now, db.get("work") or {}) and \
            (not str(me or "") or str(me) not in (str(item.get("claimed_by") or ""),
                                                   str(item.get("run_by") or ""))):
        # Named by no chat, a pin wrote over a claim another chat holds now (the review of
        # 2026-11-11, PE-1).
        raise KeyError(f"say which chat {work_id!r} was claimed under (--chat <its id>): another "
                       f"chat holds it now ({item.get('claimed_by')})")
    at = app_model.stamp(now)
    fields: dict = {"status": "running",
                    "lease_until": app_model.stamp(now + dt.timedelta(seconds=LEASE_S)),
                    **run_by(item, me)}
    if item.get("blocked_at"):
        fields["blocked_at"] = None          # it moved on: no longer waiting on the person
    if stage is not None:
        idx = stage_index(str(item.get("kind") or ""), stage, item.get("stages"))
        if idx != item.get("stage") or not item.get("stage_at") \
                or str(item.get("status") or "") != "running":
            # A new stage starts with its own count and its own estimate.
            fields.update(stage=idx, stage_at=at, count=None, left_s=None, left_at=None)
    if line:
        fields["steps"] = (list(item.get("steps") or []) + [{"at": at, "text": line}])[-50:]
    refused = ""
    if count and int(count.get("total") or 0) > 0:
        done, total = int(count.get("done") or 0), int(count["total"])
        if done > total:
            # "reading profiles, 14 of 12 done": the people found counted against the notes
            # wanted (2026-11-12). A count is of one thing against how many of it there are.
            refused = (f"the count says {done} of {total}, more done than there are: count a "
                       "stage against its own whole (reading against the people being read, "
                       "--done <read so far> --total <on the list to read> --word read; notes "
                       "against the notes this run writes), and say the number asked in the line")
        else:
            fields["count"] = {"done": done, "total": total,
                               **({"word": str(count["word"])} if count.get("word") else {})}
    if left_s is not None:
        fields.update(left_s=max(0, int(left_s)), left_at=at)
    w = Writes(out_dir)
    w.add("update", "work", work_id, fields, if_version=doc["version"])
    # The other postings of a batch, renewed with it and shown at its stage: pinned alone, the
    # leader kept its lease while they read "may have stopped" half an hour in and were
    # handed to a second job (engine audit, 2026-11-03). One they asked to stop is named, for
    # the job to finish it stopped.
    stopped = []
    for mid, mdoc in sorted(members(db, work_id).items()):
        m = mdoc["data"]
        if m.get("stop_asked"):
            stopped.append(mid)
            continue
        mf = {"status": "running", "lease_until": fields["lease_until"]}
        # Moved with it only where they are the same kind of work: a search's drafts (one job
        # with it, search_drafts) keep their own stages, and its count is the search's alone.
        for k in ("stage", "stage_at", "count", "left_s", "left_at") \
                if m.get("kind") == item.get("kind") else ():
            if k in fields:
                mf[k] = fields[k]
        w.add("update", "work", mid, mf, if_version=mdoc["version"])
    batches = w.save("pin")
    if dump_dir:
        # The folder as it will be once the pin lands, kept the way every other batch is
        # (keep_landed), so a refused pin is put back whole by `app.py version`. Moved on
        # outside that record, a pin refused for one posting left the leader and the rest one
        # ahead of the page, and the pin run again was refused for them (the maintainer's
        # copy, 2026-11-06: if_version 3 with the page at 2).
        keep_landed(dump_dir, batches)
    return {"work": work_id, "stop_asked": False, "stage": fields.get("stage", item.get("stage")),
            "count": fields.get("count", item.get("count")),
            "left_s": fields.get("left_s", item.get("left_s")),
            **({"count_refused": refused} if refused else {}),
            **({"stopped": stopped} if stopped else {}), "batches": batches}


def members(db: dict, work_id: str) -> dict:
    """{id: doc} of the items claimed `with` this one (a draft batch's other postings, a
    tweak's others) that are still going, under the same chat's claim."""
    work = db.get("work") or {}
    lead = (work.get(safe_id(work_id)) or {}).get("data") or {}
    by = str(lead.get("claimed_by") or "")
    return {wid: d for wid, d in work.items()
            if str(d["data"].get("with") or "") == work_id and wid != work_id
            and str(d["data"].get("status") or "") in ACTIVE
            and str(d["data"].get("claimed_by") or "") == by}


def plain_busy(value, db: dict | None = None) -> str | None:
    """A busy line the page may show: a few words, never a work id (claim wrote the id there
    before 4.4)."""
    text = " ".join(str(value or "").split())
    if not text or " " not in text or text in ((db or {}).get("work") or {}):
        return None
    return text[:120]


def busy_beat(db: dict, chat_id: str, chat_kind: str, now: dt.datetime, out_dir: str,
              line: str | None, dump_dir: str = "") -> list[str]:
    """This chat's heartbeat saying what it is doing for the person in the chat (`line`, a
    few plain words), or that it is done (None). The page shows "Claude is busy in your
    chat: <line>" while it is there, so work asked in a chat is never invisible."""
    import app_model
    mine = (db.get("chats") or {}).get(safe_id(chat_id))
    busy = plain_busy(line) if line else None
    if line and busy is None:
        raise ValueError("say what it is doing in a few words")
    w = Writes(out_dir)
    if mine is None:
        fields = heartbeat(chat_id, chat_kind, now, busy=busy)
        w.add("set", "chats", chat_id, fields)
        version = 1
    else:
        beat = {"busy": busy, "seen_at": app_model.stamp(now)}
        w.add("update", "chats", chat_id, beat, if_version=mine["version"])
        fields, version = dict(mine["data"], **beat), int(mine["version"] or 1) + 1
    if dump_dir:
        _keep_dump(dump_dir, "chats", chat_id, fields, version)
    return w.save("busy")


def clear_busy(db: dict, chats, out_dir: str, dump_dir: str = "") -> list[str]:
    """The batch that takes the busy line off the page for each chat in `chats` that has one:
    chats put away (archived or gone) or handed on, which do nothing for the person any more.
    Only `busy` changes, pinned to the version read; a chat with no line, or not in the read,
    is left alone. A page chat archived after a fresh one took the page over left "Job search:
    reading 40 postings, about half done" on Claude's work panel, work no chat was doing
    (issue 318)."""
    gone = {safe_id(str(c)) for c in chats or () if str(c or "").strip()}
    w = Writes(out_dir, db)
    for cid, doc in sorted((db.get("chats") or {}).items()):
        if cid not in gone or doc.get("old") or not (doc.get("data") or {}).get("busy"):
            continue
        w.add("update", "chats", cid, {"busy": None}, if_version=doc.get("version"))
    if not w.entries:
        return []
    batches = w.save("busy-gone")
    if dump_dir:
        keep_landed(dump_dir, batches)
    return batches


# ------------------------------------------------------------------ finishing and asking, by code

# A chat wrote these by hand, a write at a time, and looked up their shape each time (a
# pasted reply took about fifteen steps before the person saw the draft, 2026-11-03). Now
# one command makes each batch: `app.py done` and `reply.py finish` the finished item,
# `app.py ask` a new one, the same documents the page itself writes.
SUMMARY_WORDS = 15
_SENTENCE_END = re.compile(r"[.!?]+(?:\s|$)")


def summary_problem(summary: str) -> str:
    """Why a finished item's summary will not do, or "": one short sentence of what is
    ready, SUMMARY_WORDS words at most. The page shows its first sentence only; a paragraph
    was too wordy to read (2026-10-30)."""
    s = " ".join(str(summary or "").split())
    if not s:
        return "say what is ready in one short sentence"
    if len(s.split()) > SUMMARY_WORDS:
        return (f"the summary has {len(s.split())} words: one short sentence of what is ready, "
                f"{SUMMARY_WORDS} words at most (the detail goes in the work itself)")
    if len([p for p in _SENTENCE_END.split(s) if p.strip()]) > 1:
        return "the summary is one sentence: the detail goes in the work itself"
    return ""


# A reply that only says the answer is coming ("The answer follows in a moment"): finished
# with it, the page showed nothing running while the chat went on with the work, and the next
# question read "Starting in a moment" (the maintainer, 2026-11-10).
_DEFERS = re.compile(r"\b(?:the )?(?:answer|reply|rest)\s+(?:follows|is coming|comes|will follow|"
                     r"will come)\b|\b(?:back|answer|reply)\s+(?:to you\s+)?(?:in a moment|shortly|"
                     r"in a minute|soon)\b|\bone moment\b|\bgive me a (?:moment|minute)\b", re.I)


def reply_defers(reply: str) -> bool:
    """Does this reply only put the answer off? A short one saying the answer comes later."""
    text = " ".join(str(reply or "").split())
    return bool(text) and len(text.split()) <= 40 and bool(_DEFERS.search(text))


def _drop_from_dump(dump_dir: str, collection: str, doc_id: str) -> None:
    where = os.path.join(dump_dir, STORE.get(collection, collection))
    for name in (safe_id(doc_id), safe_id(doc_id).replace("~", "@")):
        try:
            os.remove(os.path.join(where, name + ".json"))
        except OSError:
            pass


def message_id(now: dt.datetime) -> str:
    """A new message's id, the way the page makes one: "m", the time, four random letters."""
    import random
    import string
    return "m" + now.strftime("%Y%m%dT%H%M") + "".join(
        random.choice(string.ascii_lowercase + string.digits) for _ in range(4))


# How a chat leaves an item: finished (done, failed, stopped at the person's Stop) or put to
# them with a question (`needs_you`), each by `app.py done`, never written by hand: a hand
# write carried no version, the next write was pinned to the wrong one and refused, and the
# item sat stranded (engine audit, 2026-11-03).
LEAVES = ("done", "failed", "stopped", "needs_you")
STOPPED_SAID = "Stopped, as you asked."


# A file's age and a claim's, each on its own clock (file_clock), read a moment apart.
SAVED_SLACK_S = 120


UNSAVED_SEARCH = ("the search's shortlist is not saved yet, so Jobs would show nothing new: "
                  "wait for run_round.py to end (it saves the shortlist as it ends), then finish")
_STAMP = re.compile(r"^(round|work): (\S+)\s*$", re.M)


def search_run(work_id: str = "") -> str:
    """The round this search's run is writing, by what its round.log says (run_round.py
    round_stamp), or "": the one that names this work item, else the newest round run in
    this copy. Read from the logs, never the files' times: a job chat is a fresh copy made
    after the claim, where every saved round is newer than the claim."""
    import person
    runs = []
    for log in glob.glob(os.path.join(glob.escape(person.state("rounds")), "*", "round.log")):
        try:
            with open(log, encoding="utf-8", errors="replace") as fh:
                said = _STAMP.findall(fh.read())
        except OSError:
            continue
        names = [v for k, v in said if k == "round"]
        if not names:
            continue
        works = {v for k, v in said if k == "work"}
        num = re.match(r"^r(\d+)", names[-1])
        runs.append((bool(work_id) and safe_id(work_id) in {safe_id(w) for w in works},
                     int(num.group(1)) if num else -1, names[-1]))
    return max(runs)[2] if runs else ""


def search_unsaved(item: dict, work_id: str = "") -> str:
    """Why a search may not be marked done yet, in plain words, or "": its shortlist is not
    saved where Jobs reads it (documents/rounds). A search marked done while run_round.py
    still ran in the background said "Your shortlist of 60 ranked jobs is ready" over a Jobs
    that said "Nothing new" (2026-11-04). Its own round decides (search_run): its shortlist
    must be saved. Only where no round was run in this copy is the newest saved round's age
    weighed against the claim's. No profile here (the app itself) checks nothing."""
    import app_model
    import person
    try:
        run = search_run(work_id or str(item.get("id") or ""))
        if run:
            saved = os.path.isfile(person.state("documents", "rounds", run + ".json"))
            return "" if saved else UNSAVED_SEARCH
        newest = app_model.newest_round()
    except person.NoProfile:
        return ""
    since = app_model.parse_time(item.get("claimed_at") or item.get("asked_at"))
    # The round's age on the files' clock, the claim's on Python's, and only the two ages
    # compared: a file's time against a claim's time mixed the two, and with Python's clock
    # moved on a shortlist saved a minute ago read as saved before the search (2026-11-05).
    try:
        import file_clock
        saved_ago = file_clock.age(newest) if newest else None
    except OSError:
        saved_ago = None
    claimed_ago = (dt.datetime.now(dt.timezone.utc) - since).total_seconds() if since else None
    if saved_ago is None or (claimed_ago is not None
                             and saved_ago > claimed_ago + SAVED_SLACK_S):
        return UNSAVED_SEARCH
    return ""


# A people run asked for a number (the page's Find people: 5, 10 or 20) finds and drafts that
# many: the number is a target, not a cap. One asked for 20 read 10 profiles, kept 8, and was
# finished as done at 8 with "8 recruiter notes ready", saying nothing of the other 12 (the
# maintainer's page, 2026-11-12). Short of it, a run finishes only once it has run out of good
# people within the person's rules, saying so, and is kept as part-done (`result.short`).


def network_target(item: dict) -> int | None:
    """How many people a people run was asked to find and draft (`args.count`), or None: work
    that rewrites or reads people already named, or a run asked for no number (one employer's
    own Find people, where the person's limit at one employer is the bound)."""
    if str(item.get("kind") or "") != "network":
        return None
    args = item.get("args") if isinstance(item.get("args"), dict) else {}
    if args.get("rewrite") or args.get("read_first") or args.get("contacts"):
        return None
    try:
        n = int(str(args.get("count")).strip())
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def short_of_target(item: dict, drafted: int | None, short: str,
                    summary: str) -> tuple[dict | None, int | None, str]:
    """For a people run finished as done: (its part-done mark, or None; how many it drafted,
    or None where it asks for no number; why it may not finish, or ""). How many it drafted is
    `drafted` as the finish says it, else the count the run last pinned. Short of the number
    asked it is refused unless `short` says why no more could be found, and then its summary
    says how many of how many ("12 of 20: ...")."""
    target = network_target(item)
    if target is None:
        return None, None, ""
    if drafted is None:
        c = item.get("count") if isinstance(item.get("count"), dict) else {}
        if int(c.get("total") or 0) > 0:
            drafted = int(c.get("done") or 0)
    if drafted is None:
        return None, None, (f"say how many people this run drafted a note for (--drafted <n>): "
                            f"it was asked for {target}")
    drafted = max(0, int(drafted))
    if drafted >= target:
        return None, drafted, ""
    why = " ".join(str(short or "").split()).rstrip(".")
    rest = target - drafted
    if not why:
        return None, drafted, (
            f"only {drafted} of the {target} people asked for have a note, and the number asked "
            f"is a target, not a cap: keep finding the other {rest} (python3 "
            "tools/network/candidates.py employers --place \"<their city>\" names the employers "
            "to search next; candidates.py search \"<employer>\" ... --place \"<their city>\" "
            "searches their whole area, and says which of its places still need a number; then "
            f"candidates.py check ... --want {rest} --add --shortlist, and read and draft each), "
            f"and finish once {target} have a note. Only when that wider search has no good "
            "people left within the person's rules, finish it short, saying why: --drafted "
            f"{drafted} --short \"<why, in plain words>\" --summary \"{drafted} of {target}: "
            "<why>.\"")
    if not re.search(rf"(?<!\d){drafted} of (?:the )?{target}(?!\d)", str(summary or "")):
        return None, drafted, (f"the summary says how many of the {target} asked for are ready, "
                               f"and why no more: --summary \"{drafted} of {target}: {why}.\"")
    return {"done": drafted, "total": target, "why": why[:300]}, drafted, ""


def finish(db: dict, work_id: str, now: dt.datetime, out_dir: str, summary: str = "",
           status: str = "done", error: str = "", links=(), reply: str = "", thread: str = "",
           chat_kind: str = "cloud", dump_dir: str = "", chat: str = "",
           question: str = "", about: str = "", answer: dict | None = None,
           answered=(), left_out: str = "", outcome: str = "", signin: str = "",
           go=(), me: str = "", add: bool = False, whom=(), queue=(),
           drafted: int | None = None, short: str = "", proven: bool = False) -> dict:
    """The batch that finishes one work item (the app skill, step 5): the item `done` (or
    `failed`, with `error` in plain words, or `stopped` after their Stop), its one-sentence
    summary and links, pinned to the version read; each of its locks the dump holds, deleted
    and pinned; and with `reply`, the chat's answer in the thread,
    `talk/<thread>/messages/<id>` (`thread` defaults to the item's own, for work from the
    page's chat). With `question` the item goes to the person instead (`needs_you`, the
    question in `note`), its locks freed; their answer puts it back in the queue. `about`
    (the exact words it concerns) and `answer` ({kind, choices, min, max, time}: the kind of
    answer it needs, tools/app_actions.py ANSWER_KINDS) go with it as `needs`, and the page
    draws the control that fits on the card (templates/app/DESIGN.md, "Asking the person").
    `go` ([{label, to}], tools/touched.py `buttons`): where on the page what it changed is, as
    buttons under its answer and on its result, worked out from the records it wrote.
    Finished already from this folder and given a new answer or new buttons, the finish is made
    again in place of the one this folder holds, its buttons kept and the new ones added, and
    `add` keeps its answer too, the new one after it (several replies answered in one item).
    Made again from the same read, it carries the same version, so a finish that landed already
    has the new one refused whole by the store: it is never sent twice.
    `queue` ([(id, fields)], fields as `queued` makes them): work that goes with this answer,
    queued in the same batch, so the two reach the page together (a resume made for someone
    who asked for it, with the reply that says it is coming, #232). Kept with the finish, so
    one made again carries it, and an id already queued is never queued twice.
    `drafted` and `short`: a people run asked for a number (`network_target`) says how many it
    drafted, and is done only at that number; short of it, only with `short` saying why no more
    good people were found, kept as part-done (`result.short`, short_of_target).
    `proven`: a read for the computer whose every profile is proven read already (app.py
    read_proven), so any chat may finish it as done while no chat is at it (issue 318).
    {work, status, thread, message, locks, batches}. Raises ValueError, in plain words, for a
    summary that will not do or a reply with no thread; KeyError for an item not in the dump
    or already finished."""
    import app_model
    doc = (db.get("work") or {}).get(safe_id(work_id))
    if doc is None:
        raise KeyError(f"no work {work_id!r} in the dump; read work again")
    item = dict(doc["data"])
    keep_mid = ""
    if str(item.get("status") or "") in FINISHED:
        made = finished_here(dump_dir, work_id) if dump_dir else None
        if not made:
            raise KeyError(f"work {work_id!r} has already finished; write nothing more to it")
        kept = kept_finish(dump_dir, work_id)
        old_go = [b for b in kept.get("go") or [] if isinstance(b, dict)]
        new_go = [{"label": str(b["label"]), "to": str(b["to"])} for b in go or ()
                  if isinstance(b, dict) and b.get("label") and b.get("to")]
        new_go = [b for b in new_go if b not in old_go]
        said = str(reply or "").strip()
        old_q = [q for q in kept.get("queue") or [] if isinstance(q, list) and len(q) == 2]
        new_q = [[str(i), f] for i, f in queue or () if str(i) not in {q[0] for q in old_q}]
        fresh = bool(new_go) or bool(new_q) or (
            bool(said) and said != str(kept.get("reply") or "").strip()
            and not (add and said in str(kept.get("reply") or "")))
        if fresh and kept:
            # One item answering several replies (one message with three people's answers):
            # each finish after the first, and the answer given at the end, was handed back
            # the first finish, and the page said only that the first reply was ready
            # (#228). Made again from the read the first was made from, with every button.
            _unland(dump_dir, made["batches"])
            db = load(dump_dir)
            doc = (db.get("work") or {}).get(safe_id(work_id))
            item = dict(doc["data"]) if doc else {}
        if not fresh or not kept or doc is None or str(item.get("status") or "") in FINISHED:
            # Finished by this folder, its batch kept: the same batch again, never refused,
            # so a finish that was never sent is never lost (two finishes in a row wrote one
            # file, and the second refused the first as already finished, 2026-11-09).
            return made
        go = old_go + new_go
        queue = old_q + new_q
        if add and said and str(kept.get("reply") or "").strip():
            reply = str(kept["reply"]).strip() + "\n\n" + said
        elif not said:
            reply = str(kept.get("reply") or "")
        thread = thread or str(kept.get("thread") or "")
        summary = summary or str(kept.get("summary") or "")
        # A people run's count and its reason for stopping short, as the first finish said them.
        drafted = drafted if drafted is not None else kept.get("drafted")
        short = short or str(kept.get("short") or "")
        keep_mid = str(kept.get("message") or "")
    # Work nobody is doing may be withdrawn by any chat, with its reason on the card: work for
    # the computer nobody has started yet (a repeat of a read already done could only be called
    # off by the person's own Stop, the maintainer, 2026-11-10), a question waiting on the
    # person (a sign-in), and work another chat claimed and went quiet on. A cloud chat could
    # end none of these but the first, and only the person's Stop worked (the audit of
    # 2026-11-10, PE-6). Another chat's claim still moving on is that chat's.
    cur = str(item.get("status") or "queued")
    unstarted = cur == "queued" and not item.get("claimed_by")
    quiet = cur in ACTIVE and str(item.get("claimed_by") or "") != str(chat or "") and \
        not _live_claim(item, now, db.get("work") or {})
    withdrawn = status == "stopped" and not item.get("stop_asked") and not question and \
        (unstarted or cur == "needs_you" or quiet)
    # A repeat of a read already done and saved, closed as done the same way: only while no
    # chat is at it (a read for the computer queued again before the first one's save reached
    # this copy showed "Waiting for your computer" for good, issue 318).
    proven = bool(proven) and status == "done" and not question and \
        (unstarted or cur == "needs_you" or quiet)
    # `chat`: the id it was claimed under; `me`: this chat's own (not_its_claim).
    taken = "" if withdrawn or proven else not_its_claim(item, chat, me)
    if taken:
        raise KeyError(taken)
    refused = computer_only(item, claimed_kind(item, chat_kind, chat))
    if withdrawn and not " ".join(str(summary or "").split()):
        raise ValueError("say why it is called off, in one short sentence (--summary)")
    if refused and not proven and not (status == "stopped" and (item.get("stop_asked")
                                                                or withdrawn)):
        raise ValueError(f"not finished: {refused}")
    if chat and str(item.get("status") or "queued") == "queued" and not item.get("claimed_by") \
            and status != "stopped" and not proven:
        # Read before its claim landed: pinned to the version before the claim, the finish was
        # refused, and the holds the claim made were never freed (a person's computer,
        # 2026-11-09: a hold deleted by hand).
        raise KeyError(f"this folder was read before {work_id!r} was claimed: read work and "
                       "holds into it again, then run this again")
    outcome = str(outcome or "").strip().lower().replace(" ", "_")
    if outcome and outcome not in OUTCOMES:
        raise ValueError(f"--outcome is one of {', '.join(OUTCOMES)}")
    question = " ".join(str(question or "").split())
    if question:
        status = "needs_you"
    if status not in LEAVES:
        raise ValueError(f"a finished item is done, failed or stopped, not {status!r}")
    error = " ".join(str(error or "").split())
    if status == "failed" and not error:
        raise ValueError("say what went wrong, in plain words")
    if status == "needs_you" and not question:
        raise ValueError("ask the person one plain question (--question)")
    summary = " ".join(str(summary or "").split()) or (
        error if status == "failed" else STOPPED_SAID if status == "stopped" else "")
    problem = summary_problem(summary) if status == "done" or (
        status == "failed" and summary != error) else ""
    if not problem and status == "done" and str(item.get("kind") or "") == "search":
        problem = search_unsaved(item, work_id)
        if not problem and drafts_all(item) and not _drafted(db, item.get("drafts") or [])[1]:
            problem = ("its drafts are still being written: finish each one as it is made "
                       "(app.py done --work <its id>), and the search finishes with the last, "
                       "once app.py search-drafts --last has run")
    part_done, n_drafted = None, None
    if not problem and status == "done":
        part_done, n_drafted, problem = short_of_target(item, drafted, short, summary)
    if not problem and status == "done" and reply_defers(reply):
        problem = ("the reply says the answer comes later, so the work would show as finished "
                   "while it still runs: keep it running (python3 tools/app.py pin <dump> --work "
                   f"{work_id} --stage <its next stage> --line \"<what it is doing, in a few "
                   "plain words>\") and finish it with the answer itself")
    if problem:
        raise ValueError(problem)
    args = item.get("args") if isinstance(item.get("args"), dict) else {}
    thread = str(thread or "").strip() or (str(args.get("thread") or "").strip()
                                           if reply else "")
    # Work with no conversation of its own (a change to a draft, asked with its pencil): the
    # answer is kept on the item, and its card shows it where the change would have shown.
    # "Name its thread" refused it, and a plain answer could not be given at all (2026-11-09).
    answer_text = ""
    if str(reply or "").strip() and not thread:
        answer_text = str(reply).strip()[:ANSWER_MAX]
        reply = ""
    at = app_model.stamp(now)
    stops = int(item.get("signin_stops") or 0) + (1 if signin in SIGNINS else 0)
    if status == "needs_you" and signin in SIGNINS and stops > SIGNIN_STOPS_MAX:
        # The same sign-in, a third time: the page answered it by itself from its own reader,
        # which may not be the browser on the computer (a phone, another window), or "I've
        # signed in" was tapped with nothing signed in, and each answer started a chat that met
        # the sign-in page again. Asked once more in words the page never answers by itself
        # (the builder audit, 2026-11-10, CC-11).
        question, signin = SIGNIN_ON_COMPUTER, ""
    if status == "needs_you":
        import app_actions
        kind = clean = None
        if answer:
            clean = app_actions.clean_ask(dict(answer, key=answer.get("key") or "answer",
                                               label=answer.get("label") or ""))
            kind = clean["kind"] if clean else None
        needs = {"question": question[:600], "about": " ".join(str(about or "").split())[:600],
                 "work": work_id, "answer": clean or {"key": "answer", "label": "",
                                                      "kind": "text", "type": "text"}}
        # A sign-in only the person can make (`signin`: "linkedin"): the page signs them in
        # inside the Claude app, in its own reading panel, and sends the work back by itself
        # once it sees them signed in. A text box asking them to "tap Done" sent them to a chat
        # on their computer to find the sign-in (the maintainer, 2026-11-10).
        if signin in SIGNINS:
            needs["signin"] = signin
            # Met by a chat on the person's computer: signed in there, in that chat's own
            # browser, which has the sign-in page open; the card names that chat and never
            # opens LinkedIn beside the page, where a sign-in did not reach it (the maintainer,
            # 2026-11-12), nor the chat's own link, which opens it without its browser (issue
            # 286). Its words and steps are the engine's (computer.signin_in_chat,
            # signin_steps), for the computer's own system.
            sess = item.get("computer_session") if isinstance(item.get("computer_session"),
                                                              dict) else {}
            if str(item.get("to") or "") == "computer" and sess.get("id") \
                    and not sess.get("archived_at"):
                import claude_surfaces
                import computer
                needs["chat"] = str(sess["id"])
                needs["say"] = computer.signin_in_chat(str(sess.get("computer") or ""),
                                                       computer.chat_title(db, str(sess["id"])))
                needs["steps"] = computer.signin_steps(computer.system_seen(db) or
                                                       claude_surfaces.here_system())
        # The choices as pages before 4.10 read them: their words alone.
        fields = asked(question, needs, [c["label"] for c in (clean or {}).get("choices") or []]
                       if kind in ("choice", "yesno") else None, at)
        if stops:
            fields["signin_stops"] = stops
    else:
        fields = dict(ended(item, status, at),
                      result={"summary": summary, "links": [dict(x) for x in links or ()]},
                      error=error or None)
        if withdrawn:
            fields["withdrawn"] = True          # its card says why (the page, workBox)
        # A form's questions answered, as the form asked them: the card that asked says Done
        # once each is on it, and "Finished: putting it on your page" until then.
        said = [" ".join(str(q).split())[:300] for q in answered or () if str(q).strip()]
        if said:
            fields["result"]["questions"] = said
        # A job's draft that ended because the job is not one they can take: its reason, so the
        # page says it and never offers Try again, which drafted a job already ruled out (the
        # maintainer, 2026-11-06).
        if str(left_out or "").strip():
            fields["result"]["left_out"] = " ".join(str(left_out).split())[:300]
        if answer_text:
            fields["result"]["answer"] = answer_text
        # It finished and changed nothing on the page (held, set aside, or not possible): its
        # card says so at once, never "putting the new version on your page" while waiting for
        # a change that will not come (a held change's spinner turned for good, 2026-11-09).
        if outcome:
            fields["result"]["outcome"] = outcome
        # A people run asked for a number: how many of it were drafted, kept as its count, and
        # where it ran out first, part-done with the reason, never plainly done.
        if status == "done" and n_drafted is not None:
            fields["count"] = {"done": n_drafted, "total": network_target(item),
                               "word": DRAFTED}
        if status == "done" and part_done:
            fields["result"]["short"] = part_done
    go = [{"label": str(b["label"]), "to": str(b["to"])} for b in go or ()
          if isinstance(b, dict) and b.get("label") and str(b.get("to") or "").startswith("page:")]
    if go and status == "done":
        fields["result"]["go"] = go
    w = Writes(out_dir)
    mid = ""
    if str(reply or "").strip():
        # One item, one answer: a finish made again from this folder (its first refused, or
        # made again with more) keeps the message it wrote, so the thread never holds two.
        keep_mid = keep_mid or (str(kept_finish(dump_dir, work_id).get("message") or "")
                                if dump_dir else "")
        mid = keep_mid or message_id(now)
        w.add("set", f"talk/{safe_id(thread)}/messages", mid,
              {"from": chat_kind if chat_kind in ("cloud", "computer") else "cloud",
               "text": str(reply).strip(), "at": at, "work": work_id,
               **({"go": go} if go and status == "done" else {})})
    w.add("update", "work", work_id, fields, if_version=doc["version"])
    freed = []
    for lid, lock in sorted((db.get("locks") or {}).items()):
        if str((lock.get("data") or {}).get("work") or "") == work_id and not lock.get("old"):
            w.add("delete", "locks", lid, if_version=lock["version"])
            freed.append(lid)
    queue = [[str(i), dict(f)] for i, f in dict((str(i), f) for i, f in queue or ()).items()]
    for qid, fields_q in queue:
        had = (db.get("work") or {}).get(safe_id(qid))
        w.add("set", "work", safe_id(qid), fields_q,
              if_version=had["version"] if had else None)
    # A draft of a search that drafts what it finds: the search's card counts it, and the
    # last one finishes the search once it has found all it will.
    lead = _search_counted(db, item, work_id, status, now, w)
    got = {"work": work_id, "status": status, "thread": thread or None, "message": mid or None,
           "locks": freed, **({"search": lead} if lead else {}),
           # Each finish's batch a file of its own: two finishes in a row wrote one file, and
           # the first was lost (2026-11-09).
           "batches": w.save("finish-" + body_name(safe_id(work_id)))}
    if dump_dir:
        # The folder as it will be once the finish lands, kept the way every other batch is
        # (keep_landed): the next command over it sees the item finished and its holds gone,
        # and a refused finish is put back whole by `app.py version`, so the same `done` makes
        # it again. Moved on outside that record, the refused finish could never be made again
        # ("already finished"), and the item was one version behind for good (2026-11-09).
        keep_landed(dump_dir, got["batches"])
        _keep_finished(dump_dir, work_id, got, {
            "reply": str(reply or "").strip() if thread else answer_text,
            "go": go, "thread": thread, "message": mid, "whom": list(whom or ()),
            "summary": summary, **({"queue": queue} if queue else {}),
            **({"drafted": n_drafted} if n_drafted is not None else {}),
            **({"short": part_done["why"]} if part_done else {})})
    return got


# How a finish that changed nothing on the page ended (`done --outcome`): its card says it.
OUTCOMES = ("held", "set_aside", "unchanged")
# A written answer to work with no conversation of its own, kept on the item (`result.answer`).
ANSWER_MAX = 4000
FINISHED_HERE = ".finished.json"    # in a dump folder: each finish made here, with its batches


def _keep_finished(dump_dir: str, work_id: str, got: dict, kept: dict | None = None) -> None:
    side = os.path.join(dump_dir, FINISHED_HERE)
    have = _read_json(side)
    have = have if isinstance(have, dict) else {}
    have[safe_id(work_id)] = dict(got, **({_KEPT: kept} if kept else {}))
    try:
        with open(side, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(have, fh, ensure_ascii=False, indent=1)
    except OSError:
        pass


def finished_here(dump_dir: str, work_id: str) -> dict | None:
    """The finish this folder made for `work_id` (what `finish` returned, its batch files
    still there), marked `again`, or None."""
    have = _read_json(os.path.join(dump_dir, FINISHED_HERE))
    got = have.get(safe_id(work_id)) if isinstance(have, dict) else None
    if not isinstance(got, dict) or not got.get("batches") or \
            not all(os.path.isfile(p) for p in got["batches"]):
        return None
    return dict({k: v for k, v in got.items() if k != _KEPT}, again=True)


_KEPT = "_kept"     # in FINISHED_HERE: the answer, buttons, thread and message a finish wrote


def kept_finish(dump_dir: str, work_id: str) -> dict:
    have = _read_json(os.path.join(dump_dir, FINISHED_HERE))
    got = have.get(safe_id(work_id)) if isinstance(have, dict) else None
    kept = got.get(_KEPT) if isinstance(got, dict) else None
    return kept if isinstance(kept, dict) else {}


def _unland(dump_dir: str, batches) -> None:
    """The folder's copy of every record these batches moved on, put back as it was before
    the first of them, and they are no longer taken as landed: a finish made again from the
    read the first was made from. Batches sent after them are left as they are."""
    sent = _sent(dump_dir)
    paths = {os.path.abspath(p) for p in batches or ()}
    mine = [s for s in sent if s.get("batch") in paths]
    done: set = set()
    for got in mine:
        n = str(got.get("n"))
        for key in got.get("records") or []:
            if key in done:
                continue
            done.add(key)
            coll, _, doc_id = key.partition("/")
            kept = _read_json(os.path.join(dump_dir, SENT_DIR, n, coll,
                                           doc_id.replace("~", "@") + ".json"))
            if not isinstance(kept, dict):
                continue
            where = os.path.join(dump_dir, coll)
            names = [os.path.join(where, doc_id.replace("~", "@") + ".json"),
                     os.path.join(where, doc_id + ".json")]
            for p in dict.fromkeys(names):
                if os.path.isfile(p):
                    os.remove(p)
            if not kept.get("none"):
                os.makedirs(where, exist_ok=True)
                with open(names[0], "w", encoding="utf-8", newline="\n") as fh:
                    json.dump(kept.get("file"), fh, ensure_ascii=False, indent=1)
                    fh.write("\n")
    for got in mine:
        shutil.rmtree(os.path.join(dump_dir, SENT_DIR, str(got.get("n"))), ignore_errors=True)
    if mine:
        _keep_sent(dump_dir, [s for s in sent if s not in mine])


def _drafted(db: dict, ids, also: dict | None = None) -> tuple[int, bool]:
    """(how many of these drafts are done, whether every one has finished), `also` being the
    statuses about to be written."""
    work = db.get("work") or {}
    also = also or {}
    states = [also.get(i) or str(((work.get(safe_id(i)) or {}).get("data") or {}).get("status")
                                 or "") for i in ids]
    return sum(1 for s in states if s == "done"), all(s in FINISHED for s in states)


def _search_counted(db: dict, item: dict, work_id: str, status: str, now: dt.datetime,
                    w: "Writes", dump_dir: str = "") -> str:
    """The search a finished draft was drafted for (`for_search`), updated: its count, "x of N
    drafted", and once it has found all it will (`drafts_last`) and every draft has finished,
    the search itself done, saying how many were drafted. Its id, or "" when there is none."""
    import app_model
    sid = str(item.get("for_search") or "")
    sdoc = (db.get("work") or {}).get(safe_id(sid)) if sid else None
    if sdoc is None or str(sdoc["data"].get("status") or "") in FINISHED:
        return ""
    s = dict(sdoc["data"])
    ids = [str(x) for x in s.get("drafts") or []]
    done, over = _drafted(db, ids, {work_id: status})
    total = int((s.get("count") or {}).get("total") or len(ids) or 1)
    at = app_model.stamp(now)
    fields: dict = {"count": {"done": done, "total": total, "word": DRAFTED},
                    "steps": (list(s.get("steps") or []) + [{"at": at, "text": f"{done} of {total} "
                                                                         f"{DRAFTED}."}])[-50:]}
    if s.get("drafts_last") and over:
        fields.update(status="done", finished_at=at, lease_until=None, error=None,
                      result={"summary": drafted_said(done, total, len(ids)), "links": []})
        _free_locks(db, sid, w, dump_dir)
    w.add("update", "work", sid, fields, if_version=sdoc["version"])
    if dump_dir:
        _keep_dump(dump_dir, "work", sid, dict(s, **fields), int(sdoc["version"] or 1) + 1)
    return sid


def drafted_said(done: int, total: int, tried: int) -> str:
    """The one short sentence (SUMMARY_WORDS) a search that drafted what it found ends with."""
    if total == 1:
        return ("Found 1 job that passes every rule, and drafted it." if done else
                "Found 1 job that passes every rule; its card says why it is not drafted.")
    if done == total:
        return f"Found {total} jobs that pass every rule, and drafted all {total}."
    return (f"Found {total} jobs that pass every rule, and drafted {done}; the others say why."
            if tried > done else f"Found {total} jobs that pass every rule, and drafted {done}.")


def search_drafts(db: dict, work_id: str, rows: list[dict], now: dt.datetime, out_dir: str,
                  chat: str = "", left: dict | None = None, last: bool = False,
                  dump_dir: str = "", listed=None) -> dict:
    """A search that drafts what it finds, given the jobs its Found list holds now that pass
    every rule (`rows`, in its order: {round, rank, url, company, title}, the job card's own
    draft args): a draft queued for each, up to the number asked for, claimed with the search
    (`with`, `for_search`) so the search's own chat drafts them together and no other chat takes
    one; a draft whose job has left the list since (`listed`, the links Jobs still holds, to
    draft, drafted or applied for) stopped, saying why where `left` ({link: why}) has it, and the
    next job taken; the search moved to drafting each one, its count "x of N drafted". With
    `last`, the search has found all it will: N is what it found, and it finishes with its last
    draft. A draft whose employer another job is writing for waits in the queue, still counted.
    {work, queued, stopped, drafted, total, batches}. KeyError for an item not in the dump,
    finished or another chat's; ValueError for a search that drafts nothing."""
    import app_model
    from lookup_score import norm
    work = db.get("work") or {}
    doc = work.get(safe_id(work_id))
    if doc is None:
        raise KeyError(f"no work {work_id!r} in the dump; read work again")
    item = dict(doc["data"])
    if str(item.get("status") or "") in FINISHED:
        raise KeyError(f"work {work_id!r} has finished; write nothing more to it")
    other = not_its_claim(item, chat)
    if other:
        raise KeyError(other)
    if not drafts_all(item):
        raise ValueError("this search was not asked to draft what it finds")
    if item.get("stop_asked"):
        return {"work": work_id, "stop_asked": True, "queued": [], "stopped": [], "batches": []}
    at = app_model.stamp(now)
    until = app_model.stamp(now + dt.timedelta(seconds=LEASE_S))
    w = Writes(out_dir)
    left = {norm(str(k)) or str(k): v for k, v in (left or {}).items()}
    have = [str(x) for x in item.get("drafts") or []]
    stopped = []
    listed = None if listed is None else {norm(str(u)) for u in listed} - {None, ""}
    for wid in list(have):
        d = (work.get(safe_id(wid)) or {}).get("data") or {}
        url = norm(str((d.get("args") or {}).get("url") or ""))
        if not url or str(d.get("status") or "") in FINISHED or listed is None or url in listed:
            continue
        # Its job has left Jobs since it was queued: it fails a rule now (an employer judged
        # or turned down since), or the person set it aside. Drafting it is work for nothing.
        why = " ".join(str(left.get(url) or "it is no longer on your Jobs list").split())
        # One short sentence on the card: the reason itself, its rule's name left to the step.
        words = (why if len(why.split()) <= SUMMARY_WORDS - 2 else why.split(": ")[-1])
        words = words.rstrip(".").split()
        said = "Not drafted: " + " ".join(words[:SUMMARY_WORDS - 3]) + (
            "..." if len(words) > SUMMARY_WORDS - 3 else ".")
        fields = {"status": "stopped", "finished_at": at, "lease_until": None,
                  "result": {"summary": said, "links": []}, "error": None,
                  "steps": (list(d.get("steps") or []) + [{"at": at, "text": f"Not drafted: "
                                                                             f"{why}"}])[-50:]}
        w.add("update", "work", wid, fields, if_version=work[safe_id(wid)]["version"])
        _free_locks(db, wid, w, dump_dir)
        if dump_dir:
            _keep_dump(dump_dir, "work", wid, dict(d, **fields),
                       int(work[safe_id(wid)]["version"] or 1) + 1)
        have.remove(wid)
        stopped.append(wid)
    total = draft_total(item)
    held = held_locks(db, now)
    queued = []
    for r in rows:
        if len(have) >= total:
            break
        wid = safe_id(app_model.draft_work_id(r.get("url") or "", r.get("company"), r.get("title")))
        if wid in have:
            continue
        old = work.get(wid)
        if old is not None and str(old["data"].get("status") or "") not in FINISHED:
            continue                    # already on its way, by another job: not this one's
        noun = _noun()
        mine = {"kind": "draft", "args": {k: r.get(k) for k in ("round", "rank", "url", "company",
                                                                "title")}}
        busy = [lk for lk in locks_for(mine) if lk in held and held[lk] != wid]
        d = dict(mine, title=f"{noun[:1].upper() + noun[1:]} and letter: {r.get('company')}, "
                             f"{r.get('title')}",
                 to=str(item.get("to") or "cloud"), answers={}, asked_at=at,
                 asked_from={"work": work_id}, priority=0, for_search=work_id, stage=0,
                 stages=[{"name": s["name"], "est_s": s["est_s"]}
                         for s in progress("draft")["stages"]])
        if busy:
            d["status"] = "queued"
        else:
            d.update(taken({}, chat, str(item.get("claimed_as") or "cloud"), at, until), **{"with": work_id})
            for lock in locks_for(mine):
                lold = (db.get("locks") or {}).get(safe_id(lock))
                w.add("set", "locks", lock, {"work": wid, "chat": chat, "since": at, "until": until},
                      if_version=lold["version"] if lold else None)
                held[lock] = wid
        w.add("set", "work", wid, d, if_version=old["version"] if old else None)
        if dump_dir:
            _keep_dump(dump_dir, "work", wid, d, int(old["version"] or 1) + 1 if old else 1)
        have.append(wid)
        queued.append({"work": wid, **mine["args"], "waits": bool(busy)})
    done, _ = _drafted(db, have)
    n = len(have) if last else max(total, len(have))
    stages = item_stages(item)
    idx = [s["key"] for s in stages].index(SEARCH_DRAFT_STAGE[0])
    line = (f"Found {len(have)} that pass every rule: drafting each one." if last else
            f"Drafting {len(have)} found so far, as the search goes on.")
    fields = {"status": "running", "lease_until": until, "drafts": have,
              "stages": [{"name": s["name"], "est_s": s["est_s"]} for s in stages],
              "count": {"done": done, "total": max(n, 1), "word": DRAFTED},
              "steps": (list(item.get("steps") or []) + [{"at": at, "text": line}])[-50:]}
    if item.get("stage") != idx:
        fields.update(stage=idx, stage_at=at, left_s=None, left_at=None)
    if last:
        fields["drafts_last"] = True
    over = last and (not have or _drafted(db, have)[1])
    if over:
        fields.update(status="done", finished_at=at, lease_until=None, error=None,
                      result={"summary": drafted_said(done, len(have), len(have)) if have else
                              "Found no job that passes every rule, so nothing was drafted.",
                              "links": []})
        _free_locks(db, work_id, w, dump_dir)
    w.add("update", "work", work_id, fields, if_version=doc["version"])
    if dump_dir:
        _keep_dump(dump_dir, "work", work_id, dict(item, **fields), int(doc["version"] or 1) + 1)
    return {"work": work_id, "queued": queued, "stopped": stopped, "drafted": done,
            "total": fields["count"]["total"], "batches": w.save("drafts")}


def _noun() -> str:
    """What the person calls the document (person.json documents.noun), as _job_draft names
    a draft."""
    try:
        import person
        return str(person.get("documents.noun", "resume") or "resume")
    except Exception:  # noqa: BLE001  no profile here: the app's word
        return "resume"


def _free_locks(db: dict, wid: str, w: "Writes", dump_dir: str = "") -> None:
    """Each lock this item holds, deleted and pinned, as finishing it does."""
    for lid, lock in sorted((db.get("locks") or {}).items()):
        if str((lock.get("data") or {}).get("work") or "") == wid and not lock.get("old"):
            w.add("delete", "locks", lid, if_version=lock["version"])
            if dump_dir:
                _drop_from_dump(dump_dir, "locks", lid)


# Kinds the page runs one at a time (templates/app/app.js KIND_CAP_ONE).
ONE_AT_A_TIME = ("search", "update", "network")


def work_id(kind: str, now: dt.datetime) -> str:
    """A new item's id, the way the page makes one: its kind, the time, four random letters."""
    import random
    import string
    return f"{kind}~{now.strftime('%Y%m%dT%H%M')}-" + "".join(
        random.choice(string.ascii_lowercase + string.digits) for _ in range(4))


def queued(kind: str, title: str, args: dict, now: dt.datetime) -> dict:
    """A work item's fields, queued with no one asking, as `ask` writes one: the kind's own
    stages, its usual place to run. What the drafts rerun queues for an application it
    made again and that failed (tools/remake_drafts.py, through tools/app.py view)."""
    import app_model
    if kind not in WORK_KINDS:
        raise ValueError(f"there is no kind of work {kind!r}")
    return {"kind": kind, "title": " ".join(str(title or "").split())[:140],
            "to": "cloud" if WORK_KINDS[kind]["to"] == "cloud" else "either",
            "args": dict(args or {}), "asked_at": app_model.stamp(now),
            "asked_from": {"tab": "chat"}, "priority": 0, "status": "queued",
            "stages": progress(kind)["stages"], "stage": 0, "stage_at": None, "steps": [],
            "claimed_by": None, "claimed_at": None, "stop_asked": False, "attempt": 1}


def ask(db: dict, kind: str, title: str, now: dt.datetime, out_dir: str, args: dict | None = None,
        to: str = "", chat_id: str = "", item_id: str = "", dump_dir: str = "",
        here: bool = False, chat_kind: str = "cloud") -> dict:
    """A new work item, queued from a chat as the page's own Ask would queue it
    (templates/app/app.js createWork): the same fields, the kind's own stages, and, for a
    kind the page runs one at a time, refused while one is going. {work, batches}. Raises
    ValueError, in plain words, for a kind there is none of, no title, or one already going.

    `here`: the chat the person asked does it itself, now (a search, drafts, a prep asked in
    a chat). The item is made claimed by that chat and running at its first stage, marked
    `in_chat`, so the page's work list shows it, its stages and its result like work asked
    on the page; only a busy line showed before, and nobody could see what ran or what was
    done (the maintainer, 4 November). That chat pins it and finishes it (`app.py pin`,
    `app.py done`); no other chat ever starts it again."""
    import app_model
    if kind not in WORK_KINDS:
        raise ValueError(f"there is no kind of work {kind!r}; one of "
                         f"{', '.join(sorted(WORK_KINDS))}")
    title = " ".join(str(title or "").split())
    if not title:
        raise ValueError("say what it is, in a few plain words (--title)")
    if args is not None and not isinstance(args, dict):
        raise ValueError("args is a JSON object, like {\"contact\": \"<contact id>\"}")
    sent = ""
    if kind in READS_ON_COMPUTER and chat_kind != "computer" and to in ("", "cloud", "either"):
        # A networking run asked for in a cloud chat goes to the person's computer when it is
        # known ready, as the page's own Find people sends it (peopleTo): the whole run there,
        # its profiles read in Claude's browser. Asked in a chat it went `to: cloud`, or ran in
        # that cloud chat itself (--here), which can read no profile, and left every note
        # waiting on a read (the maintainer, 2026-11-10).
        import computer
        if computer.networking_there(db, now):
            to, here, sent = "computer", False, "computer"
    to = to or ("cloud" if WORK_KINDS[kind]["to"] == "cloud" else "either")
    if to not in ("cloud", "computer", "either") or (
            to != "either" and to not in WORK_KINDS[kind]["can"]):
        raise ValueError(f"a {kind} runs in " + " or ".join(WORK_KINDS[kind]["can"]))
    # The same work for the computer, still queued or running, is on its way: never a second
    # (issue #255). Judged before "one at a time", which refuses another thing of its kind.
    same = already_asked(db, kind, args, to if not here or chat_kind not in
                         WORK_KINDS[kind]["can"] else chat_kind)
    if same:
        return on_its_way(*same, chat_kind=chat_kind)
    if kind in ONE_AT_A_TIME:
        for d in (db.get("work") or {}).values():
            w = d["data"]
            if w.get("kind") == kind and str(w.get("status") or "") in ("queued",) + ACTIVE:
                raise ValueError(f"one at a time: \"{w.get('title') or kind}\" is still going")
    wid = safe_id(item_id) if item_id else work_id(kind, now)
    if wid in (db.get("work") or {}):
        raise ValueError(f"work {wid!r} is already there")
    fields = {"kind": kind, "title": title[:140], "to": to, "args": dict(args or {}),
              "asked_at": app_model.stamp(now), "asked_from": {"tab": chat_id or "chat"},
              "priority": 0, "status": "queued", "stages": progress(kind)["stages"], "stage": 0,
              "stage_at": None, "steps": [], "claimed_by": None, "claimed_at": None,
              "stop_asked": False, "attempt": 1}
    if here:
        if not chat_id:
            raise ValueError("this chat's id is not known: run it again with --chat <this "
                             "chat's id>")
        held = held_locks(db, now)
        busy = [lk for lk in locks_for(fields) if lk in held]
        if busy:
            other = ((db.get("work") or {}).get(held[busy[0]]) or {}).get("data") or {}
            raise ValueError(f"\"{other.get('title') or 'another job'}\" is running for the "
                             "same thing: wait for it to finish")
        at = app_model.stamp(now)
        fields.update(status="running", claimed_by=chat_id, claimed_at=at, stage_at=at,
                      lease_until=app_model.stamp(now + dt.timedelta(seconds=LEASE_S)),
                      in_chat=True, asked_from={"tab": "chat", "chat": chat_id},
                      to=chat_kind if chat_kind in WORK_KINDS[kind]["can"] else to)
    w = Writes(out_dir)
    w.add("set", "work", wid, fields)
    batches = w.save("ask")
    if dump_dir:
        # As every other batch is kept (keep_landed), so a refused one is put back.
        keep_landed(dump_dir, batches)
    got = {"work": wid, "batches": batches}
    if sent:
        got["sent_to"] = sent
        got["then"] = ("Sent to the person's computer, where the whole run is done in Claude's "
                       "browser: this chat does none of it. Now python3 tools/computer.py "
                       "waiting and route, as the app skill says for work for the computer. "
                       "Tell the person in one line: " + SENT_TO_COMPUTER_SAY)
    return got


# What the person is told when a networking run they asked for in a cloud chat goes to their
# computer instead.
SENT_TO_COMPUTER_SAY = ("Finding people runs on your computer, where Claude reads each "
                        "profile before writing the note. Your page shows how it goes.")
# What the person is told when the same work for their computer is asked for again while it is
# still queued or running (issue #255: the same 12 people were queued twice, once by the page's
# helper and once from the chat on the computer).
ALREADY_SAY = "That's already on its way: “{title}”. Your page shows how it goes."
ALREADY_THEN = ("Nothing new is queued and nothing is done twice: the same work is already {state} "
                "({work}), so this chat does none of it{take}. Tell the person in one line: {say}")
ALREADY_TAKE = (" unless it is handed to this chat: it waits for a chat on the computer, so "
                "python3 tools/app.py next \"$D\" --chat <your id> --kind computer "
                "--computer-only takes it here, as any work waiting there")


def _same_args(args) -> str:
    """`args` as two asks for the same thing write them alike: empty values left out, words in
    any case or spacing, a number or the same number as text, keys in any order."""
    def norm(v):
        if isinstance(v, dict):
            return {str(k): norm(x) for k, x in v.items() if x not in (None, "", [], {})}
        if isinstance(v, (list, tuple)):
            return [norm(x) for x in v]
        if isinstance(v, bool):
            return v
        if isinstance(v, (int, float)):
            return str(v)
        if isinstance(v, str):
            return " ".join(v.split()).casefold()
        return v
    return json.dumps(norm(dict(args or {})), sort_keys=True, ensure_ascii=False)


def already_asked(db: dict, kind: str, args, to: str) -> tuple[str, dict] | None:
    """(id, fields) of the work not finished that new work for the person's computer would
    repeat: the same kind, for the same thing (its args alike, _same_args), queued, claimed,
    running or waiting on the person, whoever asked for it. None where neither is work for the
    computer (computer_only), or nothing matches."""
    mine = {"kind": kind, "to": to, "args": dict(args or {})}
    want = _same_args(args)
    for wid, doc in sorted((db.get("work") or {}).items()):
        d = (doc or {}).get("data") or {}
        if str(d.get("kind") or "") != kind or str(d.get("status") or "queued") in FINISHED:
            continue
        if not (computer_only(mine, "cloud") or computer_only(d, "cloud")):
            continue
        if _same_args(d.get("args") if isinstance(d.get("args"), dict) else {}) == want:
            return wid, d
    return None


def on_its_way(wid: str, item: dict, chat_kind: str = "cloud") -> dict:
    """What `ask` answers for work already on its way: no write, the item it is, and the line
    for the person."""
    status = str(item.get("status") or "queued")
    state = {"queued": "queued", "needs_you": "waiting on the person"}.get(status, "running")
    say = ALREADY_SAY.format(title=" ".join(str(item.get("title") or "your work").split()))
    take = ALREADY_TAKE if status == "queued" and chat_kind == "computer" else ""
    return {"work": wid, "already": True, "status": status, "batches": [], "say": say,
            "then": ALREADY_THEN.format(state=state, work=wid, take=take, say=say)}


# Kinds of work whose finish leaves PDFs the page should hold: they run in a chat of their own,
# which cannot put a file in the page's store (only a chat with the Artifact tool allowed can,
# and a job's chat carries ArtifactData and ArtifactComments alone), so the chat that started
# them uploaded each by hand, or the person tapped "Get my files ready" (the maintainer, 4
# November).
FILES_AFTER = ("draft", "resume_for_contact")


def queue_files(db: dict, apps: list, now: dt.datetime, out_dir: str, dump_dir: str = "",
                chat_id: str = "", part_of: str = "") -> dict | None:
    """One `files` item for every drafted application in `apps` (app_model.files_missing)
    that no files work still going already covers, made as the page's own "Get my files
    ready" makes it (templates/app/app.js askFiles): for the chat that answers the page,
    which can upload, all of them in one piece of work. The page rings for it with the
    person's next tap, like any work no chat was told of. None when nothing is left.

    `part_of`: the work whose finish queued it (a resume made for a contact, a draft). The
    page draws the two as one piece of work, "Making it downloadable" until the file can be
    downloaded, and never this one as an item of its own: the resume said ready and finished
    while "Make the files downloadable" still ran beside it (issue #237)."""
    import app_model
    work = db.get("work") or {}
    covered: set = set()
    for d in work.values():
        x = d.get("data") or {}
        if x.get("kind") != "files" or str(x.get("status") or "queued") not in ("queued",) + ACTIVE:
            continue
        a = x.get("args") if isinstance(x.get("args"), dict) else {}
        covered |= {str(i) for i in a.get("applications") or []}
        if a.get("application"):
            covered.add(str(a["application"]))
    left = [x for x in apps or [] if str(x.get("id") or "") and str(x["id"]) not in covered]
    if not left:
        return None
    wid = safe_id("files~" + str(left[0]["id"]))
    title = "Make the files downloadable: " + (f"{len(left)} applications" if len(left) > 1
                                               else str(left[0].get("company") or "")
                                               or str(left[0].get("what") or "")
                                               or "your application")
    # `applications` even for one: each card finds the work its files wait on by it
    # (templates/app/app.js filesWorkFor), whatever the item's id is spelled as.
    args = {"application": str(left[0]["id"]),
            "applications": [str(x["id"]) for x in left],
            "files": [n for x in left for n in x.get("files") or []],
            "paths": [p for x in left for p in x.get("paths") or []]}
    fields = {"kind": "files", "title": title[:140], "to": "either", "args": args,
              "asked_at": app_model.stamp(now), "asked_from": {"tab": "chat",
                                                               **({"chat": chat_id} if chat_id else {})},
              "priority": 0, "status": "queued", "stages": progress("files")["stages"],
              "stage": 0, "stage_at": None, "steps": [], "claimed_by": None, "claimed_at": None,
              "stop_asked": False, "attempt": 1}
    if part_of:
        fields["part_of"] = safe_id(part_of)
    old = work.get(wid)
    w = Writes(out_dir)
    # One with this id already finished (an earlier upload of the first of them): asked
    # again, pinned to it, as the page's own "redo" does.
    w.add("set", "work", wid, fields, if_version=old["version"] if old else None)
    if dump_dir:
        _keep_dump(dump_dir, "work", wid, fields, int(old["version"] or 1) + 1 if old else 1)
    return {"work": wid, "applications": [str(x["id"]) for x in left], "batches": w.save("files")}


# ------------------------------------------------------------------ keeping the store small

KEEP_DAYS = 60      # what the page shows of the past: its newest 300 actions and 500 receipts
DRAFT_BATCH = 10    # drafts one job takes at most: the workflow's own batch
# Follow-ups one job takes at most: each is drafted in code, so the bound is the finishing
# batch (two writes each, BATCH_MAX a batch).
FOLLOW_UP_BATCH = 20
# Interview preps one job takes at most: the stories, each employer's research and its words
# are gathered once for all of them, and each interview keeps its own prep.
PREP_BATCH = 4
PRUNE_CAP = 150     # deletes a wake sends at most, so one wake never sends a long batch


def prune(db: dict, now: dt.datetime, out_dir: str, keep_days: int = KEEP_DAYS,
          cap: int = PRUNE_CAP) -> list[str]:
    """Batches deleting what is finished and older than `keep_days`: an applied action with
    its receipt, and finished work. A page's store holds at most 25,000 records (db.d.ts:
    "prune old ones"), and nothing deleted them before 4.3 (contract audit, 2026-10-29).
    Nothing still waiting is touched: an action without a receipt stays, and so does work
    that is not finished."""
    cutoff = (now - dt.timedelta(days=keep_days)).strftime("%Y-%m-%dT%H:%M:%S")
    w = Writes(out_dir)
    n = 0
    receipts = db.get("receipts") or {}
    actions = db.get("actions") or {}
    for aid, doc in sorted(receipts.items(), key=lambda kv: str((kv[1].get("data") or {}).get("applied_at") or "")):
        if n >= cap:
            break
        at = str((doc.get("data") or {}).get("applied_at") or "")
        if not at or at[:19] >= cutoff:
            continue
        # A receipt goes only with its action, both or neither: one deleted alone at the cap
        # left its action with no receipt, and it was applied again (engine audit, 2026-11-03).
        pair = 2 if aid in actions else 1
        if n + pair > cap:
            break
        w.add("delete", "receipts", aid, if_version=doc.get("version"))
        n += 1
        if aid in actions:
            w.add("delete", "actions", aid, if_version=actions[aid].get("version"))
            n += 1
    for wid, doc in sorted((db.get("work") or {}).items()):
        if n >= cap:
            break
        d = doc.get("data") or {}
        at = str(d.get("finished_at") or d.get("asked_at") or "")
        if str(d.get("status") or "") in FINISHED and at and at[:19] < cutoff:
            w.add("delete", "work", wid, if_version=doc.get("version"))
            n += 1
    return w.save("prune") if n else []


# What a page update takes off the page's store (`app.py view`, page_upkeep): finished work
# past what the page lists and older than WORK_KEEP_DAYS, heartbeats of chats gone quiet
# BEATS_KEEP_DAYS, at most WORK_PRUNE_CAP deletes an update; and the doorbell kept in line.
WORK_SHOWN = 60          # the page's own work list: its newest 60 by when asked (app.js)
WORK_KEEP_DAYS = 30      # every finished item this long: work_times reads 30 days of them
WORK_PRUNE_CAP = 40      # deletes one page update sends at most, in a batch of its own
BEATS_KEEP_DAYS = 14     # a chat's heartbeat this long after it was last seen


def _add_old_work(db: dict, now: dt.datetime, w: "Writes", keep_days: int, shown: int,
                  cap: int) -> int:
    """The deletes of old finished work (prune_work), added to `w`; how many."""
    work = db.get("work") or {}

    def fields(wid):
        doc = work.get(wid)
        return (doc.get("data") or {}) if isinstance(doc, dict) else {}

    def asked(wid):
        return str(fields(wid).get("asked_at") or "")
    listed = set(sorted(work, key=asked, reverse=True)[:shown])
    cutoff = (now - dt.timedelta(days=keep_days)).strftime("%Y-%m-%dT%H:%M:%S")
    n = 0
    for wid in sorted(work, key=lambda i: (asked(i), i)):
        if n >= cap:
            break
        d = fields(wid)
        version = (work.get(wid) or {}).get("version")
        if wid in listed or str(d.get("status") or "") not in FINISHED or version is None:
            continue
        at = str(d.get("finished_at") or d.get("asked_at") or "")
        args = d.get("args") if isinstance(d.get("args"), dict) else {}
        if not at or at[:19] >= cutoff or str(d.get("kind") or "") == "tweak" \
                or args.get("auto") or wid.startswith("prep~"):
            continue
        whole = fields(safe_id(str(d.get("part_of") or ""))) if d.get("part_of") else {}
        if whole and str(whole.get("status") or "queued") not in FINISHED:
            continue
        w.add("delete", "work", wid, if_version=version)
        n += 1
    return n


def prune_work(db: dict, now: dt.datetime, out_dir: str, keep_days: int = WORK_KEEP_DAYS,
               shown: int = WORK_SHOWN, cap: int = WORK_PRUNE_CAP) -> list[str]:
    """Batches deleting old finished work, oldest first, at most `cap`: done, failed or
    stopped, finished more than `keep_days` ago, and not among the `shown` newest the page
    lists. Never anything still going, nor work whose record says something is asked once
    and must stay asked: a change Claude made to a message (`tweak`, which holds it and counts
    its fixes), work the engine queued by itself (`args.auto`) and an interview's prep (one
    stopped stays stopped), nor a piece of work whose whole is still going (`part_of`). The
    store held 318 work records, 307 of them finished, read again by every whole read (the
    maintainer's copy, 2026-12-09); only a listener's wake took any off (prune), and only past
    60 days."""
    w = Writes(out_dir)
    n = _add_old_work(db, now, w, keep_days, shown, cap)
    return w.save("old-work") if n else []


def _add_old_beats(db: dict, now: dt.datetime, w: "Writes", keep, days: int, cap: int) -> int:
    """The deletes of heartbeats last seen more than `days` ago (page_upkeep), added to `w`."""
    beats = db.get("chats") or {}
    work = db.get("work") or {}
    # A chat that holds work still going keeps its heartbeat whatever its age: the claim is
    # judged by it, and work no chat will take up is ended by its own rule (fail_stranded).
    holding = {safe_id(str((d.get("data") or {}).get("claimed_by") or "")) for d in work.values()
               if isinstance(d, dict) and str((d.get("data") or {}).get("status") or "")
               not in FINISHED}
    # The computer's newest heartbeat is what the page says of the computer, however old.
    newest = max(((str((d.get("data") or {}).get("seen_at") or ""), cid)
                  for cid, d in beats.items() if isinstance(d, dict)
                  and (d.get("data") or {}).get("kind") == "computer"), default=("", ""))[1]
    cutoff = (now - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    kept = {safe_id(str(k)) for k in keep or () if k} | holding | {newest}
    n = 0
    for cid, doc in sorted(beats.items()):
        if n >= cap:
            break
        if not isinstance(doc, dict):
            continue
        d = doc.get("data") if isinstance(doc.get("data"), dict) else {}
        seen = str(d.get("seen_at") or "")
        if cid in kept or not seen or seen[:19] >= cutoff or doc.get("version") is None:
            continue
        w.add("delete", "chats", cid, if_version=doc.get("version"))
        n += 1
    return n


def doorbell_in_line(db: dict) -> dict:
    """The fields that put the page's last ring (meta/doorbell) in line with the page as it
    is, or {}: the chat it names as answering the page (`listener`) is the one that does
    (meta/listen), with no thread, as the page's own next ring starts one once another chat
    answers; and the work it names (`ids`, `rung`) is only work not ended. The maintainer's
    copy, 2026-12-09: the doorbell named a helper retired weeks before while meta/listen named
    the live one, and its ids held a piece of work stopped since November."""
    import app_listen
    bell = ((db.get("meta") or {}).get("doorbell") or {})
    data = bell.get("data") if isinstance(bell, dict) else None
    if not isinstance(data, dict) or bell.get("version") is None:
        return {}
    work = db.get("work") or {}

    def ended(wid) -> bool:
        doc = work.get(safe_id(str(wid)))
        return isinstance(doc, dict) and str((doc.get("data") or {}).get("status") or "") \
            in FINISHED
    out: dict = {}
    live = str(app_listen.record(db)[0].get("chat") or "")
    if live and data.get("listener") and str(data["listener"]) != live:
        out.update(listener=live, thread=None)
    ids = data.get("ids") if isinstance(data.get("ids"), list) else []
    if any(ended(i) for i in ids):
        out["ids"] = [i for i in ids if not ended(i)]
    rung = data.get("rung") if isinstance(data.get("rung"), dict) else {}
    if any(ended(k) for k in rung):
        out["rung"] = {k: v for k, v in rung.items() if not ended(k)}
    return out


def page_upkeep(db: dict, now: dt.datetime, out_dir: str, keep_beats=(),
                cap: int = WORK_PRUNE_CAP) -> list[str]:
    """One batch keeping the page's store small and true, for `app.py view` to send last, in
    a batch of its own so a refusal holds back nothing: old finished work (prune_work), the
    heartbeats of chats gone quiet BEATS_KEEP_DAYS (never `keep_beats`, the live helper's, the
    brief's and the computer's, nor a chat's that holds work still going), and the doorbell
    in line (doorbell_in_line). The maintainer's copy, 2026-12-09: 307 of 318 work records
    finished, 45 of 46 heartbeats older than 14 days, from helpers of October and November."""
    w = Writes(out_dir)
    n = _add_old_work(db, now, w, WORK_KEEP_DAYS, WORK_SHOWN, cap)
    _add_old_beats(db, now, w, keep_beats, BEATS_KEEP_DAYS, max(0, cap - n))
    bell = doorbell_in_line(db)
    if bell:
        w.add("update", "meta", "doorbell", bell,
              if_version=((db.get("meta") or {}).get("doorbell") or {}).get("version"))
    return w.save("upkeep") if w.entries else []
