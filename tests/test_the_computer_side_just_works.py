"""The computer side: work that needs a LinkedIn read is done on the person's own computer,
in the best place there is, and no cloud chat takes it and closes it unread.

On 2026-11-09 a "find 10 people" run sat queued with the person at their computer, a cloud
chat claimed a rewrite that needed a profile and closed it with "Can't read LinkedIn from
here", `app.py next` placed the computer's run as a background agent with no browser, the
computer's chat obeyed an old memory over the person's setting, a zsh loop of fifty fixes
"failed", and its own report of the run's time and steps was wrong. Each is pinned here, with
invented people and computers only (tests/app_state.py).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "network"))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import pytest  # noqa: E402

import app_model  # noqa: E402
import computer  # noqa: E402
import page_db  # noqa: E402
from test_a_tick_on_the_page_is_applied_once import NOW, Search, _db, _w  # noqa: E402

T = app_model.parse_time(NOW)


def _beat(age_s=60, **facts):
    f = dict(browser="shown", linkedin="in", cookies="on", read="ok", version="9.9.9", task=True)
    f.update(facts)
    data = computer.beat_fields("Studio Laptop", T - dt.timedelta(seconds=age_s), **f)
    return {computer.beat_id("Studio Laptop"): {"data": data, "version": 3}}


BRIDGE = {"environments": [
    {"environment_id": "env_cloud", "name": "Default", "kind": "anthropic_cloud", "state": "active"},
    {"environment_id": "env_bridge1", "name": "Studio Laptop:Documents:ab12",
     "description": "Bridge environment (Studio Laptop)", "kind": "bridge", "state": "active"}]}


# ------------------------------------------------------------------ 2.2: routing


def test_a_cloud_chat_never_claims_finishes_or_fails_work_for_the_computer(tmp_path):
    item = _w("network", "Harbourline Bank", to="computer")
    db = _db(("network~people", item))
    assert page_db.next_item(db, "cloud", T) is None
    assert page_db.next_item(db, "computer", T)["work"] == "network~people"
    chosen = {"work": "network~people", "version": 1, "locks": []}
    with pytest.raises(ValueError, match="needs the person's computer"):
        page_db.claim(db, chosen, "cloud-1", "cloud", T, str(tmp_path / "c"))
    assert page_db.claim(db, chosen, "mac-1", "computer", T, str(tmp_path / "m"))
    running = _db(("network~people", dict(item, status="running", claimed_by="mac-1")))
    for status, err in (("done", ""), ("failed", "Can't read LinkedIn from here")):
        with pytest.raises(ValueError, match="needs the person's computer"):
            page_db.finish(running, "network~people", T, str(tmp_path / status), status=status,
                           error=err, summary="Ten people found and drafted.", chat_kind="cloud",
                           chat="mac-1")
    # Their own Stop is the one way a cloud chat ends it.
    stopped = _db(("network~people", dict(item, status="running", claimed_by="mac-1",
                                          stop_asked=True)))
    assert page_db.finish(stopped, "network~people", T, str(tmp_path / "s"), status="stopped",
                          chat_kind="cloud", chat="mac-1")["status"] == "stopped"
    # Work for anywhere is untouched.
    assert page_db.next_item(_db(("d1", _w("draft", "Kestrel Mutual"))), "cloud", T)


def test_the_computer_chat_does_computer_work_itself_never_as_an_agent_with_no_browser(tmp_path):
    s = Search(str(tmp_path))
    s.put("work", "network~people", _w("network", "Harbourline Bank", to="computer",
                                       title="People at the employers you want"), version=4)
    s.put("work", "draft~kestrel", _w("draft", "Kestrel Mutual"), version=2)
    got = json.loads(s.run("next", s.dump, "--chat", "mac-1", "--kind", "computer",
                           "--computer-only", "--now", NOW))
    assert got["work"] == "network~people" and got["run"] == "here"
    assert "agent" not in got and "create_session" not in got
    steps = "\n".join(got["steps"])
    assert "--kind computer --computer-only" in steps and "--kind cloud" not in steps
    assert "send_message" not in steps
    # The cloud chat is never offered it, and takes the draft instead.
    cloud = json.loads(s.run("next", s.dump, "--chat", "cloud-1", "--kind", "cloud", "--now", NOW))
    assert cloud["work"] == "draft~kestrel"


# ------------------------------------------------------------------ 2.3: the fallback chain


def test_the_chain_picks_the_best_place_there_is_in_order():
    db = _db(("network~people", _w("network", "Harbourline Bank", to="computer",
                                   title="People at Harbourline Bank")))
    tools = ["create_session", "request_computer_folder", "mcp__remote-devices__Claude_Browser__navigate"]
    # 1. A chat working on the computer takes it.
    live = dict(db, chats={"mac-1": {"data": {"kind": "computer", "seen_at": NOW}, "version": 1}})
    assert computer.route(live, T, envs=BRIDGE, tools=tools)["route"] == "computer chat"
    # 2. A cloud chat starts a chat on the computer: in Auto, named, with a whole prompt.
    got = computer.route(db, T, envs=BRIDGE, tools=tools, url="https://claude.ai/artifact/x",
                         copy="github.com/example-owner/my-job-search")
    assert got["route"] == "computer session"
    call = got["call"]
    assert call["environment_id"] == "env_bridge1" and call["permission_mode"] == "auto"
    # The app's name, then the job: no computer's name, the same on any system (issue #289).
    assert call["title"] == "Last Job Search · People at Harbourline Bank"
    assert "network~people" in call["prompt"] and "Never message another chat" in call["prompt"]
    assert "send_message" not in call["prompt"]
    assert "confirm_repository_trust" in got["then"] and "computer.py started" in got["then"]
    # Said up front, in plain words, that it runs in a chat there, which Claude looks after: never
    # that they can delete it (issue #278).
    assert got["line"] == "This runs in a chat on your Studio Laptop, which Claude looks after."
    # 3. With no way to start one, the computer's scheduled task takes it.
    with_task = dict(db, chats=_beat(age_s=600))
    assert computer.route(with_task, T, envs={"environments": []}, tools=[])["route"] == "computer task"
    # 4. A folder the computer offers.
    folders = {"folders": [{"environment_id": "env_f", "computer_name": "Studio Laptop",
                            "folder": "search", "online": True}]}
    assert computer.route(db, T, envs=[], folders=folders,
                          tools=["request_computer_folder"])["route"] == "computer folder"
    # 5. A cloud chat lent the computer's browser does it itself.
    assert computer.route(db, T, envs=[], tools=["enable__mcp__remote-devices__Claude_Browser"]
                          )["route"] == "linked browser"
    # 6. Nothing: one line, at most one action, and the paste.
    last = computer.route(db, T, envs=[], tools=[], works_on="computer")
    assert last["route"] == "paste" and last["paste"] and last["line"]
    assert last["action"] is None or set(last["action"]) >= {"label", "steps"}


def test_a_chat_already_started_is_not_started_twice_and_is_archived_when_over(tmp_path):
    db = _db(("network~people", _w("network", "Harbourline Bank", to="computer")))
    batches = computer.started(db, "network~people", "session_x1", "env_bridge1", "Studio Laptop",
                               T, str(tmp_path))
    entry = json.load(open(batches[0], encoding="utf-8"))[0]
    sess = json.load(open(entry["file_path"], encoding="utf-8")) if entry.get("file_path") else entry["data"]
    db["work"]["network~people"]["data"].update(computer_session=sess["computer_session"])
    # Its card says where it runs, as its newest step and kept on the record while it runs.
    said = "This runs in a chat on your Studio Laptop, which Claude looks after."
    assert sess["steps"][-1]["text"] == said and sess["computer_session"]["say"] == said
    # A computer with no name is "your computer", never "your your computer".
    assert computer.runs_there("") == "This runs in a chat on your computer, which Claude looks after."
    assert computer.waiting(db, T)["started"] == {"network~people": "session_x1"}
    assert computer.route(db, T, envs=BRIDGE, tools=["create_session"])["route"] == "none"
    db["work"]["network~people"]["data"]["status"] = "done"
    assert computer.waiting(db, T)["finished"] == [{"work": "network~people", "session": "session_x1"}]


# ------------------------------------------------------------------ 2.4: the heartbeat


@pytest.mark.parametrize("age,facts,envs,want", [
    (60, {}, BRIDGE, "ready"),
    (60, {"linkedin": "out"}, BRIDGE, "signed_out"),
    (60, {"cookies": "off"}, BRIDGE, "forgets"),
    (60, {"read": "stopped"}, BRIDGE, "paused"),
    # Decided 2026-11-12 (the maintainer's Mac): never "off" on an old check-in alone, only
    # where a list of the person's computers shows none of theirs on.
    (5 * 3600, {}, None, "checking"),
    (5 * 3600, {}, {"environments": [dict(BRIDGE["environments"][1], state="inactive")]}, "off"),
    (5 * 3600, {}, {"environments": []}, "no_bridge"),
    (8 * 86400, {}, None, "gone"),
])
def test_the_page_shows_the_computer_in_one_line(age, facts, envs, want):
    db = dict(_db(), chats=_beat(age_s=age, **facts))
    st = computer.state(db, T, envs=envs)
    assert st["state"] == want and st["line"] == computer.SAY[want]
    assert st["computer"] == "Studio Laptop"
    assert not st["card"]                       # nothing waits: no card
    if st["action"]:
        assert st["action"]["steps"] and all(s[:1].isdigit() for s in st["action"]["steps"])


def test_the_card_names_what_waits_and_puts_its_one_step_on_its_face():
    """The screen review (2026-11-09): the card said "Waiting for your computer: LinkedIn is
    signed out in Claude's browser on your computer: sign in there once." (two colons, "your
    computer" twice, never what waited) over one button, Done."""
    work = ("network~people", _w("network", "Harbourline Bank", to="computer",
                                 title="People at Harbourline Bank",
                                 asked="2026-10-25T17:00:00Z"))
    st = computer.state(dict(_db(work), chats=_beat(linkedin="out")), T, envs=BRIDGE)
    card = computer.card(st)
    assert card["body"] == ("“People at Harbourline Bank” waits until you sign in to "
                            "LinkedIn once in Claude's browser, in the Claude app on your "
                            "computer. The steps are below.")
    assert card["body"].count(":") == 0 and card["body"].count("your computer") <= 1
    # No LinkedIn link on it: one opened beside the page did not reach the chat on the Mac
    # (decided 2026-11-12).
    assert "browser" not in card
    assert [o["label"] for o in card["options"]] == ["Done"]
    # Off: Claude being open again is seen by itself, so there is nothing to confirm.
    asleep = {"environments": [dict(BRIDGE["environments"][1], state="inactive")]}
    off = computer.state(dict(_db(work), chats=_beat(age_s=5 * 3600)), T, envs=asleep)
    assert off["state"] == "off"
    card = computer.card(off)
    assert card["body"].startswith("“People at Harbourline Bank” waits until Claude is open")
    assert card["options"] == [] and "browser" not in card
    two = dict(_db(work, ("network~more", _w("network", "Fernhill Freight", to="computer",
                                              title="People at Fernhill Freight",
                                              asked="2026-10-25T17:30:00Z"))),
               chats=_beat(linkedin="out"))
    assert computer.card(computer.state(two, T, envs=BRIDGE))["body"].startswith(
        "“People at Harbourline Bank” and 1 more wait until")
    for key, said in computer.WAITING_SAY.items():
        assert said.count(".") == 2 and ":" not in said, key


def test_settings_row_never_says_tap_done_where_there_is_no_done(tmp_path, monkeypatch):
    import person
    s = Search(str(tmp_path))
    monkeypatch.setenv(person.ENV, s.profile)
    monkeypatch.setenv(person.STATE_ENV, s.state)
    person._modules.clear()
    person._data.clear()
    work = ("network~people", _w("network", "Harbourline Bank", to="computer",
                                 asked="2026-10-25T17:00:00Z"))
    st = computer.state(dict(_db(work), chats=_beat(linkedin="out")), T, envs=BRIDGE)
    assert any("tap Done" in s for s in st["action"]["steps"])      # the card's own steps
    model, _ = app_model.build(T.date(), T, only=("where",), computer=st)
    steps = model["where"]["computer"]["steps"]
    assert steps and not any("Done" in s for s in steps), steps
    person._modules.clear()
    person._data.clear()


def test_one_card_only_while_computer_work_waits_and_the_person_is_needed():
    work = ("network~people", _w("network", "Harbourline Bank", to="computer",
                                 asked="2026-10-25T17:00:00Z"))
    signed_out = dict(_db(work), chats=_beat(linkedin="out"))
    st = computer.state(signed_out, T, envs=BRIDGE)
    assert st["card"] and computer.card(st)["steps"]
    assert computer.card(st)["id"] == "q-setup-computer"
    ready = dict(_db(work), chats=_beat())
    assert not computer.state(ready, T, envs=BRIDGE)["card"]
    # Just asked: the chain gets its ten minutes before anyone is bothered.
    fresh = ("network~people", _w("network", "Harbourline Bank", to="computer", asked=NOW))
    assert not computer.state(dict(_db(fresh), chats=_beat(linkedin="out")), T)["card"]


def test_a_person_with_no_computer_is_shown_nothing_about_one(monkeypatch):
    """A career changer with no laptop, who said they work on their phone, is never shown a
    computer row or card; someone who said they have one, and has not set it up, is."""
    import app
    db = _db(("d1", _w("draft", "Kestrel Mutual")))
    monkeypatch.setattr(computer, "_works_on", lambda: "phone")
    assert app.computer_seen(db, T) is None
    monkeypatch.setattr(computer, "_works_on", lambda: "")
    assert app.computer_seen(db, T) is None
    monkeypatch.setattr(computer, "_works_on", lambda: "computer")
    monkeypatch.setattr(computer, "_ready_said", lambda: False)
    assert app.computer_seen(db, T)["state"] == "not_set_up"
    # Set up and tested, and not heard from on this page yet: never told to set it up.
    monkeypatch.setattr(computer, "_ready_said", lambda: True)
    assert app.computer_seen(db, T) is None
    # Work sent to the computer by someone with no computer said: told plainly, never hidden.
    sent = _db(("n1", _w("network", "Harbourline Bank", to="computer")))
    monkeypatch.setattr(computer, "_works_on", lambda: "phone")
    assert app.computer_seen(sent, T)["state"] == "no_computer"


def test_the_page_draws_the_engines_line_and_card(tmp_path, monkeypatch):
    """Settings' row and the To do card come from the engine, worked out once (DESIGN.md)."""
    import person
    s = Search(str(tmp_path))
    monkeypatch.setenv(person.ENV, s.profile)
    monkeypatch.setenv(person.STATE_ENV, s.state)
    person._modules.clear()
    person._data.clear()
    work = ("network~people", _w("network", "Harbourline Bank", to="computer",
                                 asked="2026-10-25T17:00:00Z"))
    st = computer.state(dict(_db(work), chats=_beat(linkedin="out")), T, envs=BRIDGE)
    model, _ = app_model.build(T.date(), T, only=("needs_you", "where"), computer=st)
    row = model["where"]["computer"]
    assert row["state"] == "signed_out" and row["say"] == computer.SAY["signed_out"]
    assert row["steps"] and row["action"] == "Sign in once"
    cards = [c for c in model["needs_you"] if c["id"] == "q-setup-computer"]
    assert len(cards) == 1 and cards[0]["steps"] and cards[0]["link"]
    ready = computer.state(dict(_db(work), chats=_beat()), T, envs=BRIDGE)
    model, _ = app_model.build(T.date(), T, only=("needs_you", "where"), computer=ready)
    assert model["where"]["computer"]["state"] == "ready"
    assert not [c for c in model["needs_you"] if c["id"] == "q-setup-computer"]
    person._modules.clear()
    person._data.clear()


def test_the_heartbeat_is_measured_never_guessed():
    with pytest.raises(ValueError):
        computer.beat_fields("Studio Laptop", T, browser="probably")
    f = computer.beat_fields("Studio Laptop:Documents:ab12", T, browser="hidden",
                             linkedin="in", cookies="unknown", read="none", task=False, version="1")
    assert f["computer"] == "Studio Laptop" and f["watching"] is False
    assert f["last_read"] is None and f["keep_cookies"] == "unknown"


def test_a_bridge_names_its_computer():
    assert computer.bridges(BRIDGE) == [{"id": "env_bridge1", "computer": "Studio Laptop",
                                         "folder": "Documents"}]
    asleep = {"environments": [dict(BRIDGE["environments"][1], state="inactive")]}
    assert computer.bridges(asleep) == []


# ------------------------------------------------------------------ 2.6: the daily check


def test_the_daily_check_names_what_is_broken_and_the_way_back():
    work = ("network~people", _w("network", "Harbourline Bank", to="computer",
                                 asked="2026-10-25T17:00:00Z"))
    lines = computer.check(dict(_db(work), chats=_beat(linkedin="out")), T, envs=BRIDGE)
    assert lines and "signed out" in lines[0]
    gone = computer.check(dict(_db(), chats=_beat(age_s=9 * 86400)), T, envs=None)
    assert any("remote-control-settings" in ln for ln in gone)
    # The person is told once a week while it lasts, never every morning: only Claude was
    # told, and the person heard nothing for days (the maintainer's copy, 2026-12-08). A week
    # from the day it was last said, never a fixed weekday (the review of 4.20.0).
    said = [ln for ln in gone if ln == computer.GONE_SAY_LINE]
    assert said == [computer.GONE_SAY_LINE]                       # never said yet: today
    import pytest as _pt
    mp = _pt.MonkeyPatch()
    try:
        mp.setattr(computer, "gone_said", lambda: (T - dt.timedelta(days=3)).isoformat())
        again = computer.check(dict(_db(), chats=_beat(age_s=9 * 86400)), T, envs=None)
        assert computer.GONE_SAY_LINE not in again                # said three days ago
        mp.setattr(computer, "gone_said", lambda: (T - dt.timedelta(days=7)).isoformat())
        again = computer.check(dict(_db(), chats=_beat(age_s=9 * 86400)), T, envs=None)
        assert computer.GONE_SAY_LINE in again                    # a week on: said again
    finally:
        mp.undo()
    no_task = computer.check(dict(_db(), chats=_beat(task=False)), T, envs=BRIDGE)
    # No hourly task is asked for: it cost a Claude run an hour for what the cloud already
    # starts on the computer when work waits (the maintainer, 2026-11-09).
    assert not any(computer.TASK_NAME in ln or "scheduled task" in ln for ln in no_task)
    behind = computer.check(dict(_db(), chats=_beat(version="1.0.0")), T, envs=BRIDGE,
                            version="9.9.9")
    assert any("older version" in ln for ln in behind)
    assert computer.check(dict(_db(), chats=_beat()), T, envs=BRIDGE, version="9.9.9") == []


# ------------------------------------------------------------------ 2.8: memory, shells, pace


def test_an_old_chat_memory_never_outranks_the_persons_setting(tmp_path):
    home = tmp_path / "home"
    copy = tmp_path / "Documents" / "search"
    copy.mkdir(parents=True)
    # The chat on the computer was started in the shared folder, above the copy.
    proj = re.sub(r"[^A-Za-z0-9]", "-", str(tmp_path / "Documents"))
    mem = home / ".claude" / "projects" / proj / "memory"
    mem.mkdir(parents=True)
    (mem / "feedback_updates.md").write_text(
        "---\ntype: feedback\n---\nOnly update the app when I say so; never take updates "
        "by themselves.\n", encoding="utf-8")
    (mem / "user_role.md").write_text("A nurse in Vancouver looking for clinic roles.\n",
                                      encoding="utf-8")
    os.environ.pop("CLAUDE_CONFIG_DIR", None)
    got = computer.memory_conflicts(str(copy), home=str(home),
                                    settings={"profile/person.json app_updates": "auto"})
    assert [(os.path.basename(c["file"]), c["memory_says"], c["setting_says"]) for c in got] == [
        ("feedback_updates.md", "when_asked", "auto")]
    agree = computer.memory_conflicts(str(copy), home=str(home),
                                      settings={"profile/person.json app_updates": "when_asked"})
    assert agree == []


def test_a_memory_note_is_never_judged_against_a_setting_the_person_never_wrote(tmp_path, monkeypatch):
    # A computer's copy without app_updates in person.json read as "auto", and the note saying
    # updates come when they say, their own choice, was removed (the maintainer's Mac,
    # 2026-11-11). Only a setting they wrote is compared with.
    import person
    home = tmp_path / "home"
    copy = tmp_path / "Documents" / "search"
    copy.mkdir(parents=True)
    proj = re.sub(r"[^A-Za-z0-9]", "-", str(tmp_path / "Documents"))
    mem = home / ".claude" / "projects" / proj / "memory"
    mem.mkdir(parents=True)
    (mem / "feedback_updates.md").write_text("Only update when I say.\n", encoding="utf-8")
    os.environ.pop("CLAUDE_CONFIG_DIR", None)
    monkeypatch.setattr(person, "get", lambda key, default=None: default)
    assert computer.memory_conflicts(str(copy), home=str(home)) == []
    monkeypatch.setattr(person, "get", lambda key, default=None: "auto" if key == "app_updates" else default)
    assert [c["memory_says"] for c in computer.memory_conflicts(str(copy), home=str(home))] == ["when_asked"]


def test_every_command_the_app_prints_runs_the_same_in_zsh_and_bash():
    assert computer.shell_problems('for kv in "a 1" "b 2"; do set -- $kv; echo "$1"; done')
    assert computer.shell_problems("for w in $list; do echo $w; done")
    assert computer.shell_problems("bash -c 'set -- $kv'") == []
    assert computer.shell_problems('for kv in "a 1"; do k="${kv%% *}"; done') == []
    found = []
    for base in ("tools", ".claude", "automation"):
        for dp, dns, fns in os.walk(os.path.join(ROOT, base)):
            dns[:] = [d for d in dns if d != "worktrees"]   # a helper's own copy, never the app's
            if "openroles" in dp:
                continue
            for f in fns:
                # Shell scripts name bash themselves (their first line); only what a chat is
                # told to run, in a tool's words or the instructions, is held to both shells.
                if not f.endswith((".py", ".md")) or f == "computer.py":
                    continue
                with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as fh:
                    for n, line in enumerate(fh, 1):
                        if computer.shell_problems(line):
                            found.append(f"{os.path.relpath(os.path.join(dp, f), ROOT)}:{n}")
    assert found == [], found
    prompt = computer.session_prompt("network~people", "People", "https://claude.ai/artifact/x",
                                     "github.com/example-owner/my-job-search")
    assert computer.shell_problems(prompt) == []


def test_the_pace_rule_is_one_sentence_and_a_chat_says_only_what_it_does():
    import pace
    assert "no wait" in pace.PACE_RULE and "at a time" in pace.PACE_RULE
    said = pace.say(10)
    assert "10 LinkedIn pages" in said and not re.search(r"\d+\s*(?:to|-)\s*\d+\s*s", said)
    assert "PACE_RULE" in computer.session_prompt("w", "t", "u", "c")


# ------------------------------------------------------------------ 2.9: measured


def _line(t, content=None, usage=None, **kw):
    msg = {"content": content or []}
    if usage:
        msg["usage"] = usage
    return json.dumps(dict(timestamp=t, message=msg, **kw))


def test_a_runs_cost_counts_its_own_turns_and_each_message_once(tmp_path):
    """Audit CS-2 (a computer, 2026-11-10): "Took 2 min ... about $23.49". The cost counted
    the whole transcript, never only since the work's claim, and Claude Code writes one line
    for each block of a message, each carrying the same usage, so a turn counted several
    times."""
    f = tmp_path / "s.jsonl"
    big = {"input_tokens": 5000, "output_tokens": 9000, "cache_read_input_tokens": 900000,
           "cache_creation_input_tokens": 50000}
    one = {"input_tokens": 1000, "output_tokens": 2000, "cache_read_input_tokens": 100000,
           "cache_creation_input_tokens": 0}
    msg = {"id": "msg_turn", "content": [], "usage": one}
    lines = [_line("2026-10-25T16:00:00Z", usage=big),                  # an earlier job's turn
             *(json.dumps({"timestamp": "2026-10-25T17:0%d:00Z" % i, "message": dict(msg)})
               for i in range(3))]                                       # one turn, three blocks
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    u = computer.measure(str(f), since="2026-10-25T16:30:00Z")
    assert u["tokens"] == {"input": 1000, "cache_write": 0, "cache_read": 100000,
                           "output": 2000}, u["tokens"]


def test_a_run_is_measured_from_its_own_transcript(tmp_path, monkeypatch):
    f = tmp_path / "s.jsonl"
    use = lambda name, **inp: {"type": "tool_use", "name": name, "input": inp}  # noqa: E731
    lines = [
        _line("2026-10-25T17:00:00Z", [use("Bash", command="python3 tools/app.py pin \"$D\" --work w --stage find")]),
        _line("2026-10-25T17:02:00Z", [use("WebSearch", query="x")]),
        _line("2026-10-25T17:05:00Z", [use("Bash", command="python3 tools/app.py pin \"$D\" --work w --stage read")]),
        _line("2026-10-25T17:06:00Z", [use("mcp__Claude_Browser__navigate", url="https://www.linkedin.com/in/example-person/")]),
        _line("2026-10-25T17:07:00Z", [use("mcp__Claude_Browser__navigate", url="https://www.linkedin.com/in/example-person/details/experience/")]),
        _line("2026-10-25T17:08:00Z", [use("mcp__Claude_Browser__navigate", url="https://www.linkedin.com/search/results/people/?keywords=x")]),
        _line("2026-10-25T17:12:00Z", usage={"input_tokens": 1000, "output_tokens": 2000,
                                             "cache_read_input_tokens": 100000,
                                             "cache_creation_input_tokens": 0}),
    ]
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    u = computer.measure(str(f))
    assert u["wall_s"] == 12 * 60 and u["calls"] == 6
    assert u["tools"]["Bash"] == 2 and u["web_searches"] == 1
    assert u["pages"] == {"profile": 1, "experience": 1, "people search": 1}
    assert u["linkedin_pages"] == 3
    assert u["stages"] == {"find": 300, "read": 420}
    assert u["tokens"]["output"] == 2000 and u["est_usd"] > 0
    assert computer.usage_line(u).startswith("Took 12 min: 6 steps, 3 LinkedIn pages")
    # Kept, and the brief's trend reads it.
    state = tmp_path / "state"
    (state / "documents").mkdir(parents=True)
    monkeypatch.setenv("LJS_STATE", str(state))
    computer.record_run("w", "network", u, T)
    line = computer.trend(T.date())
    assert line.startswith("Your computer did 1 LinkedIn run this week: about 12 min")
    # Where the time went, from the stages (2026-11-10).
    assert "5 min searching and 7 min reading profiles" in line


def test_a_network_run_with_no_pin_is_split_by_its_own_steps(tmp_path):
    f = tmp_path / "s.jsonl"
    use = lambda name, **inp: {"type": "tool_use", "name": name, "input": inp}  # noqa: E731
    lines = [
        _line("2026-11-10T19:00:00Z", [use("Bash", command="python3 tools/network/candidates.py search \"Wrenfield Labs\"")]),
        _line("2026-11-10T19:01:00Z", [use("mcp__Claude_Browser__navigate", url="https://www.linkedin.com/search/results/people/?keywords=x")]),
        _line("2026-11-10T19:04:00Z", [use("Bash", command="python3 tools/network/candidates.py check found.json --want 5")]),
        _line("2026-11-10T19:06:00Z", [use("mcp__Claude_Browser__navigate", url="https://www.linkedin.com/in/example-person/")]),
        _line("2026-11-10T19:15:00Z", [use("Bash", command="python3 tools/network/reading.py drafts notes.json")]),
        _line("2026-11-10T19:18:00Z", [use("Bash", command="python3 tools/network/inmail_pick.py pick a b")]),
        _line("2026-11-10T19:19:00Z", []),
    ]
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    u = computer.measure(str(f))
    assert u["stages"] == {"find": 360, "read": 540, "write": 180, "check": 60}


# ------------------------------------------------------------------ 2.7, B21: the chats it makes


def test_the_chats_it_starts_are_known_as_the_apps_by_their_name():
    import tidy
    title = computer.session_title("People at Harbourline Bank", "Studio Laptop:Documents:ab12")
    assert title == "Last Job Search · People at Harbourline Bank"
    assert tidy.APP_TITLE.match(title)
    assert not tidy.APP_TITLE.match("Holiday plans · Studio Laptop")


# ------------------------------------------------------------------ B20, B22: scheduled tasks


TRIGGERS = {"triggers": [
    {"id": "trig_brief", "name": "Job search: morning brief", "persistent_session_id": "session_helper",
     "cron_expression": "CRON_TZ=America/Vancouver 38 7 * * *", "enabled": True, "prompt": "brief"},
    {"id": "trig_other", "name": "Job search: first brief", "persistent_session_id": "session_other",
     "run_once_at": "2026-10-26T09:00:00Z", "enabled": True},
    {"id": "trig_off", "name": "Old task", "persistent_session_id": "session_helper", "enabled": False}]}


def test_computer_access_is_never_approved_where_a_scheduled_task_fires():
    """Approving computer access ties the chat to the person's devices for good, and a brief
    bound to it then failed with access denied (2026-11-09): each task is moved first to a
    chat of its own with the copy attached, with no connectors field (the brief needs none, and some organisations refuse the field), the old one turned off."""
    moves = computer.trust_check("session_helper", TRIGGERS)
    # A chat of its own, made with the copy as its source, takes the task: a fresh chat a run
    # has no copy attached and failed on its first run (a person's copy, 2026-11-10).
    assert len(moves) == 2 and moves[0].startswith("first, once: create_session ")
    home = json.loads(moves[0].split("create_session ", 1)[1].split("; its id", 1)[0])
    assert "source_url" in home
    moves = moves[1:]
    assert moves[0].startswith("move trig_brief: create_trigger ")
    call = json.loads(moves[0].split("create_trigger ", 1)[1].split(", then update_trigger")[0])
    assert "create_new_session_on_fire" not in call and "connectors" not in call
    assert call["cron_expression"].startswith("CRON_TZ=") and call["persistent_session_id"] == "<home>"
    assert '"enabled": false' in moves[0] and "--setup routines_screen" not in moves[0]
    # The brief's own chat, recorded as made for it alone, so the daily tidy-up keeps it so.
    import routines
    assert home["title"] == routines.BRIEF_CHAT_TITLE and "--own-chat" in moves[0]
    assert "--session <home>" in moves[0]
    assert computer.trust_check("session_fresh", TRIGGERS) == [
        "trust: ok, no scheduled task fires into this chat"]
    # The daily check spots a task bound to the chat that approved it.
    lines = computer.check(_db(), T, triggers=TRIGGERS, locked="session_helper")
    assert any("morning brief" in ln and "trust-check" in ln for ln in lines)
    assert computer.check(_db(), T, triggers=TRIGGERS, locked="") == []
    got = computer.route(_db(("n1", _w("network", to="computer"))), T, envs=BRIDGE,
                         tools=["create_session"])
    assert "trust-check" in got["then"] and got["then"].index("trust-check") < \
        got["then"].index("confirm_repository_trust")


# ------------------------------------------------------------------ the release review, 2026-11-09


def _entries(batches):
    out = []
    for b in batches:
        with open(b, encoding="utf-8") as fh:
            out += json.load(fh)
    return out


def _body(entry):
    if entry.get("data") is not None:
        return entry["data"]
    with open(entry["file_path"], encoding="utf-8") as fh:
        return json.load(fh)


def test_computer_work_whose_chat_died_waits_again_and_is_never_stuck_running(tmp_path):
    """A LinkedIn read claimed by a computer chat that then died: its claim lapses, and it is
    waiting work again, so a new chat on the computer is started for it, the scheduled task
    sees it, and a computer chat takes it again; stopped twice, it is failed in plain words."""
    died = _w("network", "Harbourline Bank", to="computer", status="running",
              claimed_by="mac-1", claimed_at="2026-10-25T16:00:00Z",
              lease_until="2026-10-25T16:30:00Z", attempt=1)
    db = _db(("network~people", died))
    assert computer.waiting(db, T)["queued"] == ["network~people"]
    assert computer.route(db, T, envs=BRIDGE, tools=["create_session"])["route"] == \
        "computer session"
    assert page_db.next_item(db, "cloud", T) is None
    again = page_db.next_item(db, "computer", T, to_only="computer")
    assert again["work"] == "network~people" and again["again"] == 2
    # Still held by its chat: running, not waiting.
    live = _db(("network~people", dict(died, lease_until="2026-10-25T18:30:00Z")))
    assert computer.waiting(live, T)["queued"] == []
    # Stopped a second time: failed, in plain words, never left running.
    twice = _db(("network~people", dict(died, attempt=2)))
    assert computer.waiting(twice, T)["queued"] == []
    assert page_db.stranded(twice, T) == ["network~people"]
    assert page_db.fail_stranded(twice, T, str(tmp_path / "s"))["ended"] == ["network~people"]


def test_done_on_the_computers_card_is_applied(tmp_path):
    """The computer's To do card is built where a tap is checked, so its Done lands."""
    s = Search(str(tmp_path))
    item = _w("network", "Harbourline Bank", to="computer", asked="2026-10-25T17:00:00Z")
    beat = _beat(linkedin="out")
    db = dict(_db(("network~people", item)), chats=beat)
    rev = computer.card(computer.state(db, T))["rev"]
    s.put("work", "network~people", item, version=1)
    for did, doc in beat.items():
        s.put("chats", did, doc["data"], version=doc["version"])
    aid = s.act("setup.done", "q-setup-computer", rev=rev)
    s.apply()
    got = s.receipt(aid)
    assert got["result"] == "ok", got
    assert "no longer on the page" not in got["note"]


def test_a_chat_lent_the_computers_browser_finishes_what_it_claimed_and_is_not_its_chat(tmp_path):
    """A cloud chat lent the computer's browser claims as a computer chat: its steps carry
    `--kind computer`, its finish is believed without it for the chat that claimed, and its
    heartbeat never says a chat on the computer is listening."""
    s = Search(str(tmp_path))
    s.put("work", "network~people", _w("network", "Harbourline Bank", to="computer",
                                       title="People at Harbourline Bank"), version=4)
    # Its read took the heartbeats (none there yet), so the claim writes its own.
    os.makedirs(os.path.join(s.dump, "beats"), exist_ok=True)
    got = json.loads(s.run("next", s.dump, "--chat", "cloud-7", "--kind", "computer",
                           "--computer-only", "--lent", "--now", NOW,
                           "--claim-out", os.path.join(s.dump, "claim")))
    steps = "\n".join(got["steps"])
    assert re.search(r"app\.py done with --work network~people --chat cloud-7 --kind computer",
                     steps), steps
    assert "--chat cloud-7 --kind computer --stopped" in steps
    entries = _entries(got["batches"])
    body = _body(next(e for e in entries if e["collection"] in ("chats", "beats")))
    assert body["kind"] == "computer" and body["watching"] is False
    assert _body(next(e for e in entries if e["collection"] == "work"))["claimed_as"] == "computer"
    # Its heartbeat is not a chat on the computer: the chain still starts one there.
    db = _db(("n2", _w("network", "Larkspur Retail", to="computer")),
             chats={"cloud-7": {"data": dict(body, seen_at=NOW), "version": 1}})
    assert computer.route(db, T, envs=BRIDGE, tools=["create_session"])["route"] == \
        "computer session"
    # Its finish, run as the cloud chat it is, is believed for the chat that claimed it alone.
    running = _db(("network~people", _w("network", "Harbourline Bank", to="computer",
                                        status="running", claimed_by="cloud-7",
                                        claimed_as="computer", claimed_at=NOW)))
    assert page_db.finish(running, "network~people", T, str(tmp_path / "f"), chat_kind="cloud",
                          chat="cloud-7", summary="Ten people found and drafted.")
    with pytest.raises((ValueError, KeyError)):
        page_db.finish(running, "network~people", T, str(tmp_path / "g"), chat_kind="cloud",
                       chat="cloud-8", summary="Ten people found and drafted.")
    # The chat the app started on the computer for its work is a chat there, but one that does
    # that work and nothing else: never counted as listening either. Counted so, `route` said
    # "Your computer's chat takes it" for twenty minutes after it had stopped (the builder
    # audit, 2026-11-10, CC-16); its own heartbeat says it is a computer chat.
    s.put("work", "n3", _w("network", "Fernhill Freight", to="computer"), version=1)
    own = json.loads(s.run("next", s.dump, "--chat", "mac-1", "--kind", "computer",
                           "--computer-only", "--now", NOW,
                           "--claim-out", os.path.join(s.dump, "claim2")))
    own_beat = _body(next(e for e in _entries(own["batches"]) if e["collection"] in ("chats", "beats")))
    assert own_beat["kind"] == "computer" and own_beat.get("watching") is False
    folders = {"folders": [{"environment_id": "env_f", "computer_name": "Studio Laptop",
                            "folder": "search", "online": True}]}
    for route_, tools in (("linked browser", ["enable__mcp__remote-devices__Claude_Browser"]),
                          ("computer folder", ["request_computer_folder"])):
        r = computer.route(_db(("n4", _w("network", "Kestrel Mutual", to="computer"))), T,
                           envs=[], folders=folders, tools=tools)
        assert r["route"] == route_ and "--lent" in r["then"] and "--kind computer" in r["then"]


@pytest.mark.parametrize("place, seen, want", [
    ({"works_on": "computer"}, {}, False),                              # said, never set up
    ({"works_on": "both", "computer_ready": "2026-10-20"}, {}, True),   # set up and tested
    ({"works_on": "computer"}, {"seen_at": "2026-10-25T17:30:00Z"}, True),   # seen lately
    ({"works_on": "computer"}, {"seen_at": "2026-10-20T17:30:00Z"}, False),  # long gone
    ({"works_on": "phone", "computer_ready": "2026-10-20"}, {}, False),
])
def test_find_people_goes_to_the_computer_only_once_it_is_known_ready(place, seen, want):
    """Sent to a computer nobody can start a chat on, a "Find people" waited for good: the
    engine says whether the computer is ready (person.computer), and the page follows it."""
    assert computer.reads_there(place, seen, T) is want


def test_the_page_follows_the_engine_on_where_find_people_goes():
    import inspect
    with open(os.path.join(ROOT, "templates", "app", "app.js"), encoding="utf-8") as fh:
        js = fh.read()
    assert 'function peopleTo() { return person().computer ? "computer" : "either"; }' in js
    assert "reads_there" in inspect.getsource(app_model._person)


def test_the_apps_hook_keeps_each_reads_versions_so_no_step_is_asked():
    """The app's settings run its hook after a read of the page's database (PostToolUse on
    ArtifactData, the maintainer's own edit of 2026-11-09), so no read asks for `app.py
    versions`; a copy without it is asked, and the step is there for it."""
    assert page_db.hook_keeps_versions(cloud=True) is True
    # A job's own chat, started now, runs it: no step (E-6). A read into a folder the hook did
    # not mark still asks: a chat started before the hook was added runs without it, and
    # pinned every write to a stale number when told the hook did it (2026-11-10).
    assert page_db.after_read("$D", fresh_chat=True, cloud=True) == ""
    assert "app.py versions" in page_db.after_read("$D")
    # In the desktop app the page's database has other names, which the app's matcher does not
    # name yet: there the step is asked for (the maintainer's computer chat, 2026-12-09).
    assert page_db.hook_keeps_versions(cloud=False) is False
    assert "app.py versions" in page_db.after_read("$D", fresh_chat=True, cloud=False)


# ------------------------------------------------------------------ on the page

PAGE = r"""(() => { const t = (e) => e ? e.textContent.replace(/\s+/g, ' ').trim() : null;
  const groups = [...document.querySelectorAll('section.set-group')];
  const li = groups.find((g) => /^LinkedIn/.test(t(g.querySelector('h3')) || ''));
  const row = document.querySelector('[data-k="info-sum:computer"]');
  const where = document.querySelector('[data-k="info-sum:where"]');
  return {inLinkedIn: !!(li && row && li.contains(row)), row: t(row), where: t(where),
    inWhere: !!document.querySelector('details.set-advanced [data-where="computer"]'),
    steps: [...document.querySelectorAll('[data-where="computer"] li')].map(t)}; })()"""
CARD = r"""(() => { const c = document.querySelector('[data-item="q-setup-computer"]'); if (!c) return null;
  return {body: c.querySelector('.body').textContent, pills: [...c.querySelectorAll('.card-actions > button, .card-actions > a')]
    .map((b) => [b.textContent.replace(/\s+/g, ' ').trim(), b.classList.contains('primary') || b.classList.contains('next')])}; })()"""


@pytest.fixture(scope="module")
def run():
    import test_the_page_journeys as journeys
    yield from journeys.browser()


def test_the_page_draws_the_computer_once_under_linkedin_and_its_card_with_its_step(
        run, tmp_path, monkeypatch):
    """The screen review (2026-11-09): the card had only Done on its face; Settings put the
    computer under Advanced > Where Claude works, its summary saying Ready over a sign-in
    needed, and its last step said "tap Done" where there was none."""
    import app_page
    import person
    import test_the_page_journeys as journeys
    s = Search(str(tmp_path / "copy"))
    monkeypatch.setenv(person.ENV, s.profile)
    monkeypatch.setenv(person.STATE_ENV, s.state)
    person._modules.clear()
    person._data.clear()
    work = ("network~people", _w("network", "Harbourline Bank", to="computer",
                                 title="People at Harbourline Bank",
                                 asked="2026-10-25T17:00:00Z"))
    st = computer.state(dict(_db(work), chats=_beat(linkedin="out")), T, envs=BRIDGE)
    built, _ = app_model.build(T.date(), T, only=("needs_you", "where"), computer=st)
    person._modules.clear()
    person._data.clear()
    m = journeys._sample()
    m["where"] = dict(m["where"], computer=built["where"]["computer"])
    m["needs_you"] = [c for c in built["needs_you"] if c["id"] == "q-setup-computer"] + \
        list(m.get("needs_you") or [])
    path = os.path.join(str(tmp_path), "page.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(app_page.standalone(app_page.render(m)))
    got = run("engine", html=path, viewport=journeys.WIDE, steps=[
        {"hash": "settings", "open": "info-sum:computer", "eval": PAGE},
        {"hash": "todo", "eval": CARD}], seed={}, fake={"canSend": "available"}, clock=NOW)
    assert not got["errors"], got["errors"]
    page, card = got["after"][0]["eval"], got["after"][1]["eval"]
    assert page["inLinkedIn"] and not page["inWhere"], page
    assert page["row"] == "Claude on your computerSign in once", page
    assert page["steps"] and not any("Done" in x for x in page["steps"]), page
    assert card and card["body"].startswith("“People at Harbourline Bank” waits"), card
    # No LinkedIn link on its face (decided 2026-11-12): Done, with the steps under it.
    assert card["pills"][:1] == [["Done", True]], card


def test_the_computer_is_found_however_the_list_of_places_arrives():
    """list_environments' answer handed over wrapped read as no computer, and work for the
    computer waited while the Mac was on (a person's copy, 2026-11-10)."""
    e = {"environment_id": "env_x", "name": "Mac:Documents:1a2b",
         "description": "Bridge environment (Mac)", "state": "active", "kind": "bridge"}
    for shape in ({"environments": [e]}, {"ccr": {"environments": [e]}}, {"data": [e]}, [e],
                  {"ccr": {"data": [e]}}):
        got = computer.bridges(shape)
        assert [b["id"] for b in got] == ["env_x"] and got[0]["computer"] == "Mac", shape


def test_the_route_asks_for_the_list_of_computers_before_calling_one_off():
    """Judged by the Mac's last check-in alone, a Mac that was on and listed read as off, and
    the work waited (a person's copy, 2026-11-10): with no list given, the chat is told to ask
    for it first."""
    db = _db()
    got = computer.route(db, T, envs=None, tools=["create_session"])
    if got["route"] != "none":
        assert got["route"] == "ask" and "list_environments" in got["then"], got


# ------------------------------------------------------------------ 2.10: the evening of 11-10


def test_an_old_memory_note_is_removed_once_and_said_in_one_plain_line(tmp_path):
    """The start step on a computer met an old note ("updates only when he says so") that
    disagreed with the person's setting, reported it and left it, so every chat there met it
    again (2026-11-10). It is removed now, only the note, and one plain line says so."""
    home = tmp_path / "home"
    copy = tmp_path / "Documents" / "search"
    copy.mkdir(parents=True)
    proj = re.sub(r"[^A-Za-z0-9]", "-", str(copy))
    mem = home / ".claude" / "projects" / proj / "memory"
    mem.mkdir(parents=True)
    (mem / "feedback_updates.md").write_text(
        "---\nname: updates\ntype: feedback\n---\nOnly update the app when I say so; never "
        "take updates by themselves.\n", encoding="utf-8")
    (mem / "habits.md").write_text(
        "# Habits\n\nA nurse in Vancouver, applying to clinics.\n\nOnly update the app when I "
        "say so.\n\nPrefers short messages.\n", encoding="utf-8")
    (mem / "MEMORY.md").write_text("- [Updates](feedback_updates.md): when to update\n"
                                   "- [Habits](habits.md): how they work\n", encoding="utf-8")
    os.environ.pop("CLAUDE_CONFIG_DIR", None)
    setting = {"profile/person.json app_updates": "auto"}
    got = computer.memory_conflicts(str(copy), home=str(home), settings=setting)
    assert sorted(os.path.basename(c["file"]) for c in got) == ["feedback_updates.md", "habits.md"]
    removed, left = computer.memory_remove(got)
    assert len(removed) == 2 and left == []
    assert not (mem / "feedback_updates.md").exists()
    assert (mem / "MEMORY.md").read_text(encoding="utf-8") == "- [Habits](habits.md): how they work\n"
    habits = (mem / "habits.md").read_text(encoding="utf-8")
    assert "Only update" not in habits and "nurse in Vancouver" in habits and "short messages" in habits
    line = computer.memory_said(removed, left)
    assert "I removed an old note on this computer that said updates come only when you say" in line
    assert "Leave the note" not in line
    # Once: nothing disagrees any more, so nothing is said again.
    assert computer.memory_conflicts(str(copy), home=str(home), settings=setting) == []


def test_a_note_that_cannot_be_removed_is_said_once_with_how_to_remove_it(tmp_path):
    c = {"file": str(tmp_path / "gone" / "note.md"), "setting": "profile/person.json app_updates",
         "memory_says": "when_asked", "setting_says": "auto"}
    removed, left = computer.memory_remove([c])                # no such file: cannot be written
    assert removed == [] and left == [c]
    line = computer.memory_said(removed, left)
    assert "Tell the person once" in line and "/memory" in line
    assert "say nothing" in computer.memory_said(removed, left, told_before=True)


def test_the_computer_chat_puts_away_the_apps_earlier_chats_by_name():
    """The clean-up on a Mac found nothing (2026-11-10): the earlier chat, the setup one, was
    deleted by hand, and its name, made by the desktop app from the line pasted into it, was not
    the app's either. Invented titles."""
    listing = json.dumps([
        {"title": "Job search · Find 10 people at Larkspur · Studio Laptop", "status": "idle"},
        {"title": "Job search · Rewrite a note · Studio Laptop", "status": "running"},
        {"title": "Open my job search on this computer", "status": "idle"},
        {"title": "Open job search on this Mac", "status": "idle"},
        {"title": "Job search tips for nurses", "status": "idle"},
        {"title": "Holiday plans", "status": "idle"},
    ])
    names = [r["title"] for r in computer.archivable(listing, set_up=True)]
    # The setup chat only by its exact title, the first words pasted into it: a pattern also
    # took a chat the person had named (review of fix/helpers, item 7).
    assert names == ["Job search · Find 10 people at Larkspur · Studio Laptop",
                     "Open my job search on this computer"]
    # Before the computer is set up, its setup chat is still at work.
    assert [r["title"] for r in computer.archivable(listing, set_up=False)] == [names[0]]
    # Titles alone say nothing of a chat's state, so none is put away (audit HC-2: a chat
    # waiting on the person was archived from a list with no states).
    assert computer.archivable("- Job search · A · B\n- Holiday plans\n", True) == []
    title = computer.session_title("Find people", "Studio Laptop")
    assert computer.archivable([{"title": title, "status": "idle"}],
                               set_up=False)[0]["title"] == title
    prompt = computer.session_prompt("w~1", "t", "https://claude.ai/artifact/x", "c")
    assert "computer.py archivable" in prompt and "cannot list them, skip it" in prompt


def test_a_computer_chat_draws_the_page_first_saves_in_the_background_and_says_nothing_of_it():
    """A computer chat held the page for its save's three minutes and more, and its last
    message told the person about a pull request and a merge (2026-11-10)."""
    import app
    steps = "\n".join(app.job_steps({"work": "network~1", "kind": "network", "stages": []},
                                    "local-1", "https://claude.ai/artifact/x", session=True,
                                    chat_kind="computer", computer_only=True))
    view, save = steps.find("tools/app.py view"), steps.find("tools/land.py --detach")
    assert 0 < view < save, steps
    assert "Save and land your work on master" not in steps
    assert "never say anything about saving, pull requests or merging" in steps
    prompt = computer.session_prompt("w~1", "t", "https://claude.ai/artifact/x", "c")
    assert "nothing about saving, pull requests, merging" in prompt
