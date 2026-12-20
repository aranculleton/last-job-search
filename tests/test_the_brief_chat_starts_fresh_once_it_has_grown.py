"""The brief's chat is replaced by a fresh one of its own once its history has grown.

The brief runs in one chat for good, and its history grew by about 100,000 tokens a day: the
cache does not last overnight, so each morning's run paid for the whole history again, about
$6.8 a run against $1 to $2 in a fresh chat, and the README said $0.82 and "reuses that context
from cache" (audit BT-2, second audit B3). Now the brief, once its message is out, looks at its
own size and, over BRIEF_CHAT_MAX, gives itself a fresh chat of its own (the same calls as a
move), and the README says what a run costs. Invented ids.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import routines  # noqa: E402

CRON = "CRON_TZ=Europe/London 1 8 * * *"


def _write(tmp_path):
    reg = {"setup": "chat_per_briefing", "timezone": "Europe/London", "routines": [
        {"key": "morning_brief", "name": routines.BRIEF_NAME, "trigger_id": "trig_EXAMPLEB",
         "cron": CRON, "prompt_file": routines.BRIEF_FILE, "copy": True,
         "chat": {"session_id": "session_EXAMPLEBRIEFCHAT", "own": True}}]}
    path = tmp_path / "routines.json"
    path.write_text(json.dumps(reg), encoding="utf-8")
    return str(path)


def test_over_the_limit_the_brief_gets_a_fresh_chat(tmp_path, monkeypatch, capsys):
    path = _write(tmp_path)
    monkeypatch.setattr(routines, "load", lambda p=None: json.load(open(path, encoding="utf-8")))
    assert routines.main(["fresh", "--used", str(routines.BRIEF_CHAT_MAX + 1)]) == 0
    out = capsys.readouterr().out
    assert "create_session" in out and "create_trigger" in out and "--own-chat" in out
    assert '"enabled": false' in out
    assert routines.main(["fresh", "--used", str(routines.BRIEF_CHAT_MAX - 1)]) == 0
    assert "create_session" not in capsys.readouterr().out


def test_the_brief_starts_fresh_by_age_as_its_first_step(tmp_path, monkeypatch, capsys):
    """The size check hung on the run calling get_session at its very end, and runs skipped
    it: one brief chat grew to 530,000 tokens and $100 in two weeks (2026-12-06). Now the code
    decides from the chat's age and the step comes first, only when due."""
    import datetime as dt
    import brief
    path = _write(tmp_path)
    reg = json.load(open(path, encoding="utf-8"))
    day = dt.date(2026, 12, 6)
    assert routines.fresh_due(reg, day)                       # no day kept: due once
    reg["routines"][0]["chat"]["since"] = "2026-12-05"
    assert not routines.fresh_due(reg, day)
    reg["routines"][0]["chat"]["since"] = "2026-12-04"
    assert routines.fresh_due(reg, day)
    reg["routines"][0]["off"] = True
    assert not routines.fresh_due(reg, day)
    assert brief.FRESH_LINE.startswith("first") and "fresh --due" in brief.FRESH_LINE
    monkeypatch.setattr(routines, "load", lambda p=None: json.load(open(path, encoding="utf-8")))
    assert routines.main(["fresh", "--due"]) == 0
    out = capsys.readouterr().out
    assert "create_session" in out and '"effort": "medium"' in out and "--own-chat" in out


def test_a_new_brief_chat_is_recorded_with_its_day_and_keeps_it(tmp_path, monkeypatch):
    path = _write(tmp_path)
    monkeypatch.setattr(routines, "person_today", lambda: __import__("datetime").date(2026, 12, 6))
    routines.record("session_EXAMPLENEWBRIEF", "trig_EXAMPLEN", CRON, path=path, own_chat=True)
    chat = json.load(open(path, encoding="utf-8"))["routines"][0]["chat"]
    assert chat["session_id"] == "session_EXAMPLENEWBRIEF" and chat["since"] == "2026-12-06"
    monkeypatch.setattr(routines, "person_today", lambda: __import__("datetime").date(2026, 12, 9))
    routines.record("session_EXAMPLENEWBRIEF", "trig_EXAMPLEN", CRON, path=path, own_chat=True)
    assert json.load(open(path, encoding="utf-8"))["routines"][0]["chat"]["since"] == "2026-12-06"


def test_the_readme_says_what_a_run_costs():
    readme = " ".join(open(os.path.join(ROOT, "automation", "README.md"),
                           encoding="utf-8").read().split())
    cost = readme.split("## Cost", 1)[1]
    assert "reuses that context from cache" not in cost
    assert "$6.8" in cost and "fresh chat" in cost


def test_never_near_the_limit_of_how_deep_chats_go_and_always_before_the_landing(
        tmp_path, monkeypatch, capsys):
    """Each fresh brief chat is started by the last, one level deeper, and past the platform's
    limit the brief could neither start a fresh chat nor the page's fresh helper; and the step
    came after the landing, so the registry it changed might never be saved (review of
    fix/helpers, item 9)."""
    path = _write(tmp_path)
    monkeypatch.setattr(routines, "load", lambda p=None: json.load(open(path, encoding="utf-8")))
    over = str(routines.BRIEF_CHAT_MAX + 1)
    assert routines.main(["fresh", "--used", over, "--lineage", "6/8"]) == 0
    assert "create_session" not in capsys.readouterr().out
    assert routines.main(["fresh", "--used", over, "--lineage", "2/8"]) == 0
    assert "create_session" in capsys.readouterr().out


def test_the_brief_chat_it_left_is_put_away_at_the_next_tidy_up_not_two_days_on():
    """Moved to a fresh chat, the old brief chat stayed in the list for two more days under
    the same name, so two "morning brief" chats showed (issue #244). Once the brief's task
    fires in its new chat, the next tidy-up puts the old one away; still running, it waits."""
    import datetime as dt
    import tidy
    repo, helper = "example-owner/my-job-search", "session_EXAMPLEPAGEHELPER"
    new, old = "session_EXAMPLENEWBRIEF", "session_EXAMPLEOLDBRIEF"
    reg = {"setup": "chat_per_briefing", "timezone": "Europe/London", "routines": [
        {"key": "morning_brief", "name": routines.BRIEF_NAME, "trigger_id": "trig_EXAMPLENEW",
         "cron": CRON, "prompt_file": routines.BRIEF_FILE, "copy": True,
         "chat": {"session_id": new, "own": True}}]}
    prompt = routines.with_copy(routines.stub(reg, "morning_brief"), repo)
    triggers = [{"id": "trig_EXAMPLENEW", "session": new, "enabled": True, "prompt": prompt},
                {"id": "trig_EXAMPLEOLD", "session": old, "enabled": False, "prompt": prompt}]

    def chat(sid, **more):
        return dict({"id": sid, "title": routines.BRIEF_NAME, "updated_at": "2026-11-10T08:00:00Z",
                     "created_at": "2026-11-01T08:00:00Z", "origin": "claude_code_mcp_seed"}, **more)

    def plan(old_status=None):
        chats = [chat(helper, title="Job search: page helper"), chat(new), chat(old)]
        info = {c["id"]: {"id": c["id"], "session_context": {"sources": [{"git_repository": {
            "url": f"https://github.com/{repo}"}}]}} for c in chats}
        if old_status:
            info[old]["status"] = old_status
        return tidy.plan(chats, triggers, info, reg, {"chat": helper, "helper": True}, helper,
                         repo, dt.date(2026, 11, 10), set(), set(), set(),
                         now=dt.datetime(2026, 11, 10, 16, 0, tzinfo=dt.timezone.utc))

    got = plan()
    gone = {a["id"]: a["why"] for a in got["archive"]}
    assert old in gone and "fresh chat" in gone[old]
    assert new not in gone and helper not in gone
    assert old not in {a["id"] for a in plan("running")["archive"]}


def test_the_next_run_puts_away_the_brief_chat_it_left(tmp_path, monkeypatch, capsys):
    """Moved to a fresh chat, the old brief chat was left to the daily tidy-up, whose branch
    check could not say in the brief's own run whether its work was on master, so two old
    brief chats stayed in the person's list (2026-12-09). Now the move records the chat it
    left, and the next run archives it as a step of its own."""
    import brief
    path = _write(tmp_path)
    monkeypatch.setattr(routines, "load", lambda p=None: json.load(open(path, encoding="utf-8")))
    monkeypatch.setattr(routines, "_path", lambda p: path)
    routines.record("session_EXAMPLENEWBRIEF", "trig_EXAMPLEN", CRON, path=path, own_chat=True)
    reg = routines.load()
    assert reg["brief_left"] == ["session_EXAMPLEBRIEFCHAT"]
    line = brief.left_line(reg)
    assert "archive_session" in line and "session_EXAMPLEBRIEFCHAT" in line
    assert "session_EXAMPLENEWBRIEF" not in line
    # The same chat recorded again leaves nothing behind.
    routines.record("session_EXAMPLENEWBRIEF", "trig_EXAMPLEN", CRON, path=path, own_chat=True)
    assert routines.load()["brief_left"] == ["session_EXAMPLEBRIEFCHAT"]
    import tidy
    monkeypatch.setattr(tidy, "_record", lambda ids, titles, day: None)
    assert routines.main(["left-done", "session_EXAMPLEBRIEFCHAT"]) == 0
    reg = routines.load()
    assert "brief_left" not in reg and brief.left_line(reg) == ""


def test_a_brief_too_deep_to_renew_is_moved_by_another_chat_once(tmp_path, monkeypatch, capsys):
    """At 8/8 `fresh --due` said "not now (too deep)" every morning, so the brief's chat grew
    for good, about 250,000 tokens read again each run (a person's brief, 2026-12). A chat a
    scheduled task starts on its own has no tool to start another (checked 2026-12-20), so the
    one way to a shallow chat is a chat begun elsewhere. Now the depth is kept, the brief stops
    asking, and the next other chat moves it: never the brief's own chat or the page's helper,
    the old task turned off and the old chat put away, and the new chat never loops."""
    import profile_upgrades
    path = _write(tmp_path)
    monkeypatch.setattr(routines, "_path", lambda p=None: path)
    monkeypatch.setattr(routines, "load", lambda p=None: json.load(open(path, encoding="utf-8")))
    monkeypatch.setattr(routines, "_repo", lambda: "example-owner/example-copy")
    assert routines.fresh_due(routines.load())
    assert routines.main(["fresh", "--due", "--lineage", "8/8"]) == 0
    assert "create_session" not in capsys.readouterr().out
    reg = routines.load()
    assert reg["routines"][0]["chat"]["deep"] == "8/8"
    # Asked once: the brief's next mornings spend no call on it.
    assert not routines.fresh_due(reg)
    # Never from the brief's own chat or the page's helper.
    assert routines.deep_move(reg, "session_EXAMPLEBRIEFCHAT") == []
    assert routines.deep_move(reg, "session_EXAMPLEHELPER", "session_EXAMPLEHELPER") == []
    calls = routines.deep_move(reg, "session_EXAMPLEPERSONS", "session_EXAMPLEHELPER")
    tools = [c.get("tool") or c.get("run", "").split()[2] for c in calls]
    assert tools == ["create_session", "create_trigger", "record", "update_trigger"]
    assert calls[-1]["args"] == {"trigger_id": "trig_EXAMPLEB", "enabled": False}
    monkeypatch.setenv("LJS_CHAT", "session_EXAMPLEPERSONS")
    assert routines.main(["deep-move"]) == 0
    assert "deep-move 1: create_session" in capsys.readouterr().out
    monkeypatch.setattr(profile_upgrades, "_brief_too_deep", profile_upgrades._brief_too_deep)
    assert profile_upgrades._brief_too_deep()
    monkeypatch.setenv("LJS_CHAT", "session_EXAMPLEBRIEFCHAT")
    assert profile_upgrades._brief_too_deep() == ""
    # The record of the new chat drops `deep` and puts the old chat away: no loop, no pile-up.
    routines.record("session_EXAMPLENEWBRIEF", "trig_EXAMPLEC", CRON, path=path, own_chat=True)
    reg = routines.load()
    assert "deep" not in reg["routines"][0]["chat"]
    assert reg["brief_left"] == ["session_EXAMPLEBRIEFCHAT"]
    assert not routines.fresh_due(reg) and routines.deep_move(reg, "session_EXAMPLEPERSONS") == []


def test_the_move_by_age_keeps_room_below_how_deep_chats_go(tmp_path, monkeypatch, capsys):
    """The step by age dropped the depth check: each fresh chat a level deeper every second
    day, until every run spent refused calls and the brief could no longer start the page's
    fresh helper (the review of 4.20.0)."""
    import brief
    path = _write(tmp_path)
    monkeypatch.setattr(routines, "_path", lambda p=None: path)
    monkeypatch.setattr(routines, "load", lambda p=None: json.load(open(path, encoding="utf-8")))
    assert "get_session" in brief.FRESH_LINE and "--lineage" in brief.FRESH_LINE
    assert routines.main(["fresh", "--due", "--lineage", "6/8"]) == 0
    out = capsys.readouterr().out
    assert "create_session" not in out and "too deep" in out
    path = _write(tmp_path)                 # a chat with room, not the one kept as too deep
    assert routines.main(["fresh", "--due", "--lineage", "2/8"]) == 0
    assert "create_session" in capsys.readouterr().out


def test_the_chat_it_left_is_never_this_one_a_live_tasks_or_the_pages(tmp_path, monkeypatch):
    """Archived with none of the tidy-up's guards: a move whose last step was refused left the
    old task firing in the old chat, whose run would archive itself; a trusted chat's other
    tasks stay where they were (the review of 4.20.0)."""
    import app_listen
    import brief
    import place
    left = ["session_EXAMPLEOLDBRIEF", "session_EXAMPLEHERE", "session_EXAMPLEPAGE",
            "session_EXAMPLEROUND", "session_EXAMPLETRUSTED"]
    reg = {"routines": [
        {"key": "morning_brief", "chat": {"session_id": "session_EXAMPLENEWBRIEF", "own": True}},
        {"key": "job_round", "chat": {"session_id": "session_EXAMPLEROUND"}}], "brief_left": left}
    monkeypatch.setattr(app_listen, "this_chat", lambda given="": "session_EXAMPLEHERE")
    monkeypatch.setattr(app_listen, "seen", lambda: {"listener": {"chat": "session_EXAMPLEPAGE"}})
    monkeypatch.setattr(place, "place_record",
                        lambda: {"computer_trusted_chat": "session_EXAMPLETRUSTED"})
    line = brief.left_line(reg)
    assert "session_EXAMPLEOLDBRIEF" in line
    for kept in left[1:]:
        assert kept not in line, kept


def test_a_brief_on_the_persons_morning_east_of_utc_is_not_late(tmp_path, monkeypatch):
    """The guard compared the person's day with the container's UTC day: a brief at 07:41 in
    Sydney is 20:41 UTC the day before, so its own day was read as noon, and every morning owed
    a look at the scheduled tasks (the review of 4.20.0)."""
    import datetime as dt
    path = _write(tmp_path)
    reg = json.load(open(path, encoding="utf-8"))
    reg["timezone"] = "Australia/Sydney"
    reg["routines"][0]["cron"] = "CRON_TZ=Australia/Sydney 56 7 * * *"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(reg, fh)
    monkeypatch.setattr(routines, "person_today", lambda: dt.date(2026, 12, 10))
    seen = []
    monkeypatch.setattr(routines, "overdue", lambda reg, now=None, *a, **k: seen.append(now) or "")
    routines.heal(path, today="2026-12-10")
    # The person's own day: read on the real clock (None), never as noon.
    assert seen == [None], seen
    routines.heal(path, today="2026-12-01")
    assert seen[-1] == dt.datetime(2026, 12, 1, 12, tzinfo=dt.timezone.utc)


def test_two_chats_adding_to_the_tidy_record_the_same_day_keep_both():
    """The brief now adds the chats it moved out of to profile/tidy.json, as the chat that
    answers the page does: kept whole as one side's, the other's entry was lost and its chat
    could be archived again (the review of 4.20.0)."""
    import merge_state
    base = json.dumps({"archived": [{"id": "session_EXAMPLEA", "title": "a", "on": "2026-12-08"}]})
    ours = json.dumps({"archived": [{"id": "session_EXAMPLEA", "title": "a", "on": "2026-12-08"},
                                    {"id": "session_EXAMPLEB", "title": "b", "on": "2026-12-09"}]})
    theirs = json.dumps({"archived": [{"id": "session_EXAMPLEA", "title": "a", "on": "2026-12-08"},
                                      {"id": "session_EXAMPLEC", "title": "c", "on": "2026-12-09"}]})
    text, asked = merge_state.merge(base, ours, theirs, "profile/tidy.json")
    assert asked == []
    assert [a["id"] for a in json.loads(text)["archived"]] == [
        "session_EXAMPLEA", "session_EXAMPLEB", "session_EXAMPLEC"]


def test_an_effort_refused_is_dropped_alone_never_the_auto_mode():
    """Read as "any other reason", a refused effort had the brief's new chat made without its
    permission_mode, and its scheduled runs would stop at a prompt (the review of 4.20.0)."""
    import app_listen
    said = " ".join(app_listen.MODE_REFUSED.split())
    assert "refused because of its effort, make it again without effort and nothing else" in said
    assert said.index("without effort") < said.index("without permission_mode")
