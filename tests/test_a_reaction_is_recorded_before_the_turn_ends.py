"""A reaction is recorded in code, not remembered: a turn cannot end with one unrecorded.

One chat redrafted nine times on the person's corrections ("rude", "identical in
structure", "too long", "that's not how I found him") and recorded none of them until
asked, because recording them was only an instruction. Now the hook the app ships holds
the turn, drafting refuses while one waits, an edit before sending records itself, and a
new rule says which earlier ones it contradicts. Synthetic transcripts and words only.
"""
from __future__ import annotations

import json
import os
import shutil
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import learned  # noqa: E402
import person  # noqa: E402


@pytest.fixture
def profile(tmp_path, monkeypatch):
    d = tmp_path / "profile"
    shutil.copytree(os.path.join(ROOT, "profile.example"), d)
    monkeypatch.setenv(person.ENV, str(d))
    monkeypatch.setenv("LJS_STATE", str(tmp_path / "state"))
    (tmp_path / "state").mkdir()
    person._modules.clear()
    person._data.clear()
    yield d
    person._modules.clear()
    person._data.clear()


def _line(kind, **kw):
    if kind == "user":
        return {"type": "user", "message": {"role": "user", "content": kw["text"]}}
    if kind == "tool":
        return {"type": "assistant", "message": {"role": "assistant", "stop_reason": "tool_use",
                "content": [{"type": "tool_use", "name": "Bash",
                             "input": {"command": kw["command"]}}]}}
    if kind == "result":
        return {"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "x", "content": "ok"}]}}
    return {"type": "assistant", "message": {"role": "assistant", "stop_reason": "end_turn",
            "content": [{"type": "text", "text": kw.get("text", "Here they are.")}]}}


def _transcript(tmp_path, lines):
    path = tmp_path / "transcript.jsonl"
    path.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
    return str(path)


def _stop(path):
    return learned.hook({"hook_event_name": "Stop", "transcript_path": path,
                         "stop_hook_active": False})


TURN_ONE = [_line("user", text="Draft first notes for the three people we found."),
            _line("tool", command="python3 tools/network/compose.py first-note ..."),
            _line("result"), _line("end")]


def test_a_drafting_turn_cannot_end_with_an_unrecorded_reaction(profile, tmp_path):
    turn = TURN_ONE + [
        _line("user", text="These are all identical in structure and way too formal."),
        _line("tool", command="python3 tools/network/compose.py first-note ..."),
        _line("result")]
    held = _stop(_transcript(tmp_path, turn))
    assert held["decision"] == "block"
    assert "identical in structure" in held["reason"] and "learned.py record" in held["reason"]
    # Drafting again refuses too, while it waits.
    assert "1 reaction(s) from the person not recorded" in learned.refuse_over_pending("compose")
    # Recorded, in their words, and the turn may end.
    learned.record("voice", "These are all identical in structure and way too formal.",
                   "vary the structure note to note; plain, not formal", today="2026-10-20")
    turn += [_line("tool", command="python3 tools/learned.py record --area voice ..."),
             _line("result")]
    assert _stop(_transcript(tmp_path, turn)) == {}
    assert learned.refuse_over_pending("compose") == ""


def test_a_reaction_that_sets_no_rule_is_skipped_with_its_reason(profile, tmp_path):
    got = learned.hook({"hook_event_name": "UserPromptSubmit",
                        "prompt": "that's not how I found him, I searched the team page"})
    assert "learned.py record" in got["hookSpecificOutput"]["additionalContext"]
    assert len(learned.pending()) == 1
    learned.skip("that's not how I found him", "a fact about one contact, fixed on the row")
    assert learned.pending() == []
    assert learned._data()["skipped"][0]["why"].startswith("a fact about one contact")


def test_an_ordinary_instruction_and_an_old_reaction_hold_nothing(profile, tmp_path):
    assert learned.reaction("Move the call to Monday and draft the follow-up.") == ""
    assert learned.reaction("<task-notification>too formal</task-notification>") == ""
    old = [_line("user", text="too formal, all of them"), _line("end")]
    later = old + [_line("user", text="Now find people at the second employer."),
                   _line("tool", command="python3 tools/network/sources.py ..."), _line("result")]
    assert _stop(_transcript(tmp_path, later)) == {}       # last turn's, not this one's


def test_a_turn_is_held_a_few_times_then_let_go_with_a_warning(profile, tmp_path):
    path = _transcript(tmp_path, TURN_ONE + [_line("user", text="this reads like a robot")])
    for _ in range(learned.HOLD_LIMIT):
        assert _stop(path)["decision"] == "block"
    # Shown to the person (X-75, the stranger audit, 2026-11-03): their own words and what to
    # do, in plain words, never a file's name.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from test_a_beginner_is_told_in_plain_words import _plain
    said = _stop(path)["systemMessage"]
    assert "this reads like a robot" in said and "Say it again" in said
    assert "learned.py" not in said and "unrecorded" not in said
    _plain(said)
    assert learned.pending() == []


def test_the_app_itself_is_never_held(tmp_path, monkeypatch):
    monkeypatch.setattr(learned, "_path", lambda: None)
    path = _transcript(tmp_path, TURN_ONE + [_line("user", text="too formal")])
    assert _stop(path) == {}


def test_a_new_rule_names_the_earlier_ones_it_contradicts_with_their_dates(profile):
    learned.record("voice", "never say recently moved", "never \"recently moved\"",
                   never_say=["recently moved"], today="2026-09-16")
    e = learned.record("messages", "open with: I just moved from Lisbon to Leeds",
                       "open with where they moved from and to", today="2026-10-20")
    assert [(n, old["date"]) for n, old, _why in e["conflicts"]] == [(1, "2026-09-16")]
    assert "recently moved" in e["conflicts"][0][2]
    # Once the person chose the new one, the old one is retired and nothing conflicts.
    e2 = learned.record("messages", "keep the move line", "open with the move",
                        replaces=[1], today="2026-10-20")
    assert e2["conflicts"] == []
    assert learned.load()[0]["status"] == "retired"


def test_a_rule_can_outrank_a_check_by_name(profile):
    learned.record("voice", "I'm is fine, I always write I'm", "contractions are fine",
                   overrides=["sentence_starts_with_contraction"], today="2026-10-20")
    assert learned.overrides() == {"sentence_starts_with_contraction"}


def test_an_edit_before_sending_is_recorded_by_itself(profile):
    draft = "Hi Ana, I am a data analyst in Leeds. I would love to hear how your team works."
    sent = "Hi Ana, I'm a data analyst in Leeds. Would love to hear how your team works."
    e = learned.record_edit(draft, sent, where="first note to one contact", today="2026-10-20")
    assert '"am" became "\'m"' not in e["rule"]            # whole words, not letters
    assert "I'm" in e["rule"] and e["sent"] == sent and e["draft"] == draft
    assert learned.record_edit(draft, draft + "  ") is None
    assert e["rule"] in learned.brief("messages")


def test_the_cli_shows_the_rule_back_in_one_line(profile, capsys):
    assert learned.main(["record", "--area", "voice", "--said", "too long, cut it",
                         "--rule", "first notes under 200 characters"]) == 0
    out = capsys.readouterr().out
    assert "From now on, first notes under 200 characters (you said: \"too long, cut it\")" in out


def test_the_turns_own_final_message_already_written_does_not_hide_the_reaction(profile,
                                                                                tmp_path):
    turn = TURN_ONE + [_line("user", text="too long, and identical in structure"),
                       _line("tool", command="python3 tools/network/compose.py ..."),
                       _line("result"), _line("end", text="Redrafted.")]
    assert _stop(_transcript(tmp_path, turn))["decision"] == "block"


def test_a_long_transcript_is_read_from_its_end(profile, tmp_path, monkeypatch):
    monkeypatch.setattr(learned, "TAIL_BLOCK", 512)
    old = [_line("user", text=f"Older prompt {i}, too formal") for i in range(400)]
    turn = old + [_line("end")] + [_line("user", text="Now find people at the second employer.")]
    path = _transcript(tmp_path, turn)
    lines = learned._tail_lines(path)
    assert len(lines) < 10                       # the last finished turn on, not the file
    assert _stop(path) == {}


# ------------------------------------------------------------------ what the audit found

def test_a_contacts_words_pasted_in_are_not_the_persons_reaction():
    for text in ("/reply Juno\nThat sounds like a great fit. I'd prefer a call Tuesday.",
                 "Juno replied: we don't want to move forward, awkward timing",
                 "thank you so much", "Why did you pick that employer?",
                 "show me the weird ones", "I hate to say it, but run the round",
                 "<system-reminder>too formal</system-reminder> run the round",
                 "> too formal, all of them\nThat was their note to me."):
        assert learned.reaction(text) == "", text
    for text in ("I’d rather keep it short", "don’t say that",
                 "Here’s what I sent", "too formal. She replied: fine",
                 "that's awkward", "way too many hedges", "sounds like a bot"):
        assert learned.reaction(text), text


PASTED = (
    # A contact's message pasted whole, with no "replied:" to mark it (2026-11-03): held as
    # the person's reaction, it forced a skip before the reply could be drafted.
    "Juno got back to me on LinkedIn\nThanks for reaching out! Please dont use my work "
    "email, use this one instead.",
    "can you draft a reply?\n\nHi Morgan, thanks for connecting. Don't send me your CV yet, "
    "I'm too busy this week.",
    "Hi Morgan,\n\nHappy to help. Just dont use the careers portal.\n\nBest,\nJuno",
    "Juno Castellan 10:42 AM\nDon't use the referral link, it is broken.",
    "From: Juno Castellan\nSubject: Re: hello\nPlease don't send attachments.",
    "Juno's reply\nNever use my personal number please",
    "the screenshot says: don't use the portal",
)


def test_a_message_someone_else_wrote_pasted_in_is_not_the_persons_reaction(profile):
    for text in PASTED:
        assert learned.reaction(text) == "", text
        assert learned.hook({"hook_event_name": "UserPromptSubmit", "prompt": text}) == {}, text
    assert learned.pending() == []
    assert learned.approval("Hi Morgan, this is perfect, send it over.") == ""
    # The person's own words around a pasted message are still theirs.
    for text in ("Hi Morgan, thanks!\n\nBest,\nJuno\n\nyour last draft was too formal",
                 "Juno replied and I don't like your draft\nmake it shorter",
                 "I replied to her already\nstop suggesting follow-ups to her",
                 "move it to 10:30\ntoo formal though", "Hey, that's too long",
                 "Here's what I sent\nHi Juno, thanks!"):
        assert learned.reaction(text), text
    got = learned.hook({"hook_event_name": "UserPromptSubmit",
                        "prompt": PASTED[1] + "\n\nBest,\nJuno\n\nand stop using 'reach out'"})
    assert "learned.py record" in got["hookSpecificOutput"]["additionalContext"]


def test_an_instruction_naming_a_message_keeps_the_lines_under_it(profile):
    """A short line naming "Juno's message" or "message from" marked every line after it as
    Juno's, and a line opening "Thanks for reaching out" dropped all that followed: the
    person's own rule under it was never read (the release review, 2026-11-03). Lines under
    an intro are theirs only when it ends in ":" or is a label, or the block reads as a
    message (a greeting to the person, or a sign-off with a name)."""
    for text in ("Draft a reply to Juno's message.\nKeep it short and never use exclamation marks.",
                 "Can you answer this message from Juno?\nand stop using 'reach out'",
                 "Thanks for reaching out to them for me.\nThat last note was too formal."):
        assert learned.reaction(text), text
    for text in ("Juno's message:\nPlease never use my work email.",
                 "Draft a reply to Juno's message.\nHi Morgan, please don't use my work email.",
                 "Draft a reply to Juno's message.\nPlease don't use my work email.\n\nBest,\nJuno",
                 "Thanks for reaching out!\nPlease don't use my work email.\n\nBest,\nJuno"):
        assert learned.reaction(text) == "", text


def test_a_reaction_waiting_in_the_chat_never_reaches_a_test(profile, monkeypatch):
    learned.note_reaction("too formal", "too formal")
    assert learned.pending()
    monkeypatch.delenv("LJS_STATE")            # a test of the person's own, run by the sync
    assert learned._reactions_path() is None and learned.pending() == []


def test_a_reaction_recorded_from_python_is_not_put_back_by_the_end_of_the_turn(profile,
                                                                               tmp_path):
    words = "these all open the same way, too samey"
    learned.hook({"hook_event_name": "UserPromptSubmit", "prompt": words})
    learned.record("voice", words, "vary the opener", today="2026-10-20")
    turn = TURN_ONE + [_line("user", text=words),
                       _line("tool", command="python3 -c 'import learned; learned.record(...)'"),
                       _line("result")]
    assert _stop(_transcript(tmp_path, turn)) == {}
    turn[-2] = _line("tool", command="python3 tools/network/compose.py ...")   # unseen
    assert _stop(_transcript(tmp_path, turn)) == {}        # answered stays answered
    learned.hook({"hook_event_name": "UserPromptSubmit", "prompt": words})
    assert len(learned.pending()) == 1                     # said again: a new reaction


def test_an_upgrade_adopting_profile_rules_clears_no_reaction(profile):
    learned.note_reaction("too formal", "too formal")
    learned.record("documents", "a rule in profile/CLAUDE.md", "never write \"relocating\"",
                   never_say=["relocating"], answers=False)
    assert len(learned.pending()) == 1


def test_a_skip_survives_the_next_record(profile):
    learned.skip("that's not how I found him", "a fact about one contact")
    learned.record("voice", "too long", "shorter notes")
    assert learned._data()["skipped"][0]["why"] == "a fact about one contact"


def test_retire_takes_every_number_the_contradiction_names(profile, capsys):
    for n in (1, 2):
        learned.record("voice", f"rule {n}", f"open with line {n}",
                       applied_to=["networking.py OPENER"])
    assert learned.main(["retire", "1", "2"]) == 0
    assert [r["status"] for r in learned.load()] == ["retired", "retired"]


def test_a_rule_that_bans_what_the_profile_bans_agrees_with_it(profile, monkeypatch):
    monkeypatch.setattr(learned, "profile_never_phrases",
                        lambda text=None: [("relocating", "never write relocating")])
    e = learned.record("voice", "stop saying relocating",
                       "never describe the move as relocating")
    assert e["conflicts"] == []
    e = learned.record("voice", "say I'm relocating", "open with: I'm relocating to Leeds")
    assert e["conflicts"]


def test_the_example_person_is_never_held(tmp_path, monkeypatch):
    monkeypatch.setenv(person.ENV, os.path.join(ROOT, "profile.example"))
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    person._modules.clear()
    person._data.clear()
    path = _transcript(tmp_path, TURN_ONE + [_line("user", text="too formal")])
    assert _stop(path) == {}
    person._modules.clear()
    person._data.clear()


def test_a_compaction_summary_and_a_notification_are_not_the_persons_words(profile, tmp_path):
    summary = dict(_line("user", text="Summary: the person said too formal, and rude."),
                   isCompactSummary=True, isVisibleInTranscriptOnly=True)
    note = dict(_line("user", text="the agent says these read like a template"),
                origin={"kind": "task-notification"})
    turn = TURN_ONE + [summary, note, _line("user", text="carry on with the round")]
    assert _stop(_transcript(tmp_path, turn)) == {}


# Audit D12 (2026-11-10): "it needs to be perfect and completely comprehensive" was kept as an
# approval, and "this chat is too long" and "the page is too long to load" as reactions to a
# draft: each forced a turn, a commit and a pull request to clear it. Said of what something
# must be, or of the chat, the page or the app, they are neither; said of what was shown, both
# still count.

@pytest.mark.parametrize("said", [
    "it needs to be perfect and completely comprehensive",
    "hand over to a fresh helper and archive yourself, this chat is too long",
    "the page is too long to load",
    "make it perfect",
])
def test_words_about_the_app_or_a_requirement_are_no_reaction_and_no_approval(said):
    assert learned.reaction(said) == "" and learned.approval(said) == "", said


@pytest.mark.parametrize("said,kind", [
    ("too long, cut it", "reaction"), ("that note is too long", "reaction"),
    ("perfect, sending it now", "approval"), ("this is perfect", "approval"),
    ("almost perfect", "approval"),
    # The review of D12 (2026-11-11): these are reactions to what was shown.
    ("the list is too long, just give me the top 5", "reaction"),
    ("this list is too long", "reaction"),
    ("the page is too long, cut the To do", "reaction"),
    ("So perfect", "approval"),
])
def test_words_about_what_was_shown_still_count(said, kind):
    assert getattr(learned, kind)(said), said


# Short corrections typed one after another about a message the person was shown: none was
# read as a reaction, so nothing made the chat record what they wanted, and it drafted the
# same message four times (the maintainer's copy, 2026-11-27 and 12-01).
@pytest.mark.parametrize("said", [
    "Slightly more polite?",
    "Not sorry for short notice cos I'm sick",
    "Again just a normal msg pls",
    "No exclamation mark but also can u just make it normal",
    "That's very blunt isn't it",
    "tell him I got an offer, less bite than what u said which is far ruder",
    "Stfu and tell him the offer",
    # The page chat's audit of the maintainer's copy, 2026-12-09.
    "make it shorter", "not like that", "that was wrong", "this is shit", "too cheesy",
    "cut the first line", "shorter pls",
])
def test_a_short_correction_of_a_draft_is_a_reaction(said):
    assert learned.reaction(said), said


@pytest.mark.parametrize("said", [
    "Is it normal to follow up after a week?",
    "No thanks, run the round",
    "No, sorry, I meant Tuesday",
    "Be blunt with me, is this any good?",
    "find me more normal companies",
    "I am not sorry I left that job",
    # The review of 4.20.0: ordinary questions and pasted text held as reactions.
    "Can I just apply the normal way through their website?",
    "I want to be normal about salary",
    "It's so cold in London today",
    "Would being too blunt in the interview hurt me?",
    "the commute is far colder",
    "Duties include lecturing to new analysts",
    "No apologies needed, can you find me jobs",
    "Is it wrong to apply to two roles at one employer?",
    "make a list of the jobs I applied to",
    "Is a shorter commute worth less pay?",
])
def test_words_near_those_that_correct_nothing_are_no_reaction(said):
    assert learned.reaction(said) == "", said


# A person's copy, 2026-12: a question about manners, and "make it more" about the search,
# were held as reactions to a draft, and each turn ended only once the chat skipped them.
@pytest.mark.parametrize("said", [
    "Is it rude to follow up twice with a recruiter?",
    "Would it be rude to message the hiring manager directly?",
    "Is it rude?",
    "Would that be rude?",
    "The recruiter was rude to me on the phone",
    "Would it be too pushy to follow up again?",
    "Is it too rude to ask about salary in the first call?",
    "Would it be creepy to message her on a Sunday?",
    "How do I make it more likely they reply?",
    "can you make it more",
    "make it less of a hassle to apply",
])
def test_a_question_about_manners_or_the_search_is_no_reaction(said):
    assert learned.reaction(said) == "", said


@pytest.mark.parametrize("said", [
    "that's rude", "rude", "this is rude, change it", "isn't that a bit rude?", "so rude",
    "sounds creepy", "bit patronising tbh", "make it more upbeat", "make it less stiff",
    "make it a bit more playful", "make it more formal", "way too pushy",
])
def test_a_reaction_to_a_draft_is_still_caught(said):
    assert learned.reaction(said), said


def test_a_probe_of_the_hook_is_cleared_without_touching_the_persons_record(profile):
    """Agents trying the hook out put three fake reactions on a chat's list, and skipping
    them wrote them into the person's learned file, reverted by hand twice (the page chat's
    audit of the maintainer's copy, 2026-12-09)."""
    learned.note_reaction("i hate this draft", "i hate this")
    before = json.dumps(learned._data(), sort_keys=True)
    assert learned.main(["skip", "--said", "i hate this draft", "--why", "a probe",
                         "--not-theirs"]) in (0, None)
    assert learned.pending() == []
    assert json.dumps(learned._data(), sort_keys=True) == before
