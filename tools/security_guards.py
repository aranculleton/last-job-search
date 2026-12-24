#!/usr/bin/env python3
"""Supply-chain guards for the template's riskiest surfaces.

Run from anywhere: python tools/security_guards.py

This repo ships pre-approved Claude Code permissions and CLI code that every
fork user executes. These guards make the dangerous changes LOUD, not
impossible: a PR that intentionally needs one of them must update the
allowlists in this file in the same diff, so the change is explicit and
reviewable rather than buried.

Checks:
1. .claude/settings.json — every permissions.allow entry must be in the exact
   allowlist below. Catches permission widening (e.g. Bash(*), Bash(curl:*)),
   which would auto-approve commands on every fork. The same file's `hooks`
   key is held to an allowlist too: a hook runs automatically when its event
   fires, with no prompt, so it is strictly more dangerous than a pre-approved
   permission. Every other key is held to an allowlist as well, failing closed: a
   status line, a key helper, an `env` variable or a project MCP server runs a
   command with no prompt the same way, and so does a wider permission mode.
2. .gitignore — the personal-data ignore rules must all still be present,
   and no un-allowlisted negation (!pattern) may re-include them. Catches
   weakening that would make future users silently commit their tracker,
   profile exports, or application archives. A .gitignore inside a folder holds
   no negation at all.
3. .agents/**/package.json — no npm/bun lifecycle scripts (preinstall,
   install, postinstall, prepare, prepack) and no trustedDependencies.
   Catches code execution smuggled into `bun install`.
4. Nothing committed that is rebuilt on every computer or read as its own by Claude
   Code: compiled Python, a Python environment (.venv/, venv/), .mcp.json, or
   .claude/settings.local.json.

Stdlib only. Exit 0 on success, 1 with a failure list otherwise.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors: list[str] = []

# The exact permission entries the template ships. A PR that adds or changes
# an entry must add it here too - that is the point: the diff shows both.
ALLOWED_PERMISSIONS = {
    "Skill(job-application-assistant)",
    # Reads only, for the weekly builder's hand-over to its next chat (app_bug.py handover):
    # its own chat's id and the tasks bound to it. Making or deleting a chat or a task is
    # never pre-approved here: this file is every person's (approved by the maintainer's
    # notes, 2026-11-19).
    "mcp__claude-code-remote__get_session",
    "mcp__claude-code-remote__list_triggers",
    # Narrowed from the upstream template's blanket Bash(bun run:*), which
    # pre-approved `bun run <any file>`. One entry per shipped portal CLI,
    # matching what each SKILL.md already declares in its allowed-tools.
    # Only the app's own portals are listed. A portal a person builds with
    # /add-portal gets no entry: this file and .claude/settings.json are the
    # app's, and a round reaches the portal through tools/scrape_wide.py, so
    # only /scrape run by hand asks before calling it.
    "Bash(bun run .agents/skills/linkedin-search/cli/src/cli.ts:*)",
    "Bash(bun run .agents/skills/freehire-search/cli/src/cli.ts:*)",
    "Bash(python salary_lookup.py:*)",
    "Bash(python3 salary_lookup.py:*)",
    "Bash(python tools/verify_pdf.py:*)",
    "Bash(python3 tools/verify_pdf.py:*)",
    # No bare pdftotext: it writes to any path and prints any PDF on the computer, and
    # verify_pdf.py already runs it (from ai-job-search, bc2c583).
    # Saving and landing a chat's work, which a person is never asked about (CLAUDE.md,
    # "Talking to the person"): a chat on their computer stopped at the desktop app's
    # approval box for each commit and merge, and the person was asked to merge it
    # (2026-10-22, approved by the maintainer). Narrow on purpose: the push is the one
    # exact command RUNBOOK.md step 4 runs, to their own copy, so no force push, no
    # deleted branch and no other remote is pre-approved; the rest act on their own repo.
    # They apply only once the person has trusted the folder.
    "Bash(git add:*)",
    "Bash(git commit:*)",
    "Bash(git fetch origin:*)",
    "Bash(git merge origin/master:*)",
    "Bash(git push -u origin HEAD)",
    "Bash(gh pr create:*)",
    "Bash(gh pr merge:*)",
    # The builder's merge and label in a cloud chat, where `gh pr` is refused and only
    # `gh api` works: with no rule, Auto stopped every builder's merge for the maintainer's
    # approval (2026-12-24, "ALL BUILDER CHATS SHOULD HAVE RELEVANT PERMS"). The app's own
    # repository only; a person's copy has another name, so it never matches there.
    "Bash(gh api -X PUT repos/aranculleton/last-job-search/pulls/*/merge *)",
    "Bash(gh api -X POST repos/aranculleton/last-job-search/issues/*/labels *)",
    "Bash(gh pr view:*)",
    "Bash(git switch --detach origin/master)",
    "Bash(python3 tools/sync_app.py:*)",
    "Bash(./tools/ci_local.sh:*)",
    # The first command of every chat (CLAUDE.md: "Start every chat with one command"), and
    # the one every job chat and the page's helper runs to read and write the person's page
    # data. Outside Auto, a cloud chat stopped on it with an approval box nobody saw: the
    # first thing a beginner met was an allow card for a raw command, and every job chat
    # stopped there (the stranger audit, X-7, 2026-11-03). It runs the app's own engine on
    # the person's own copy: no push, no merge and no network of its own (its update check is
    # tools/sync_app.py, above). Landing (tools/land.py), installs (tools/setup_env.sh) and
    # publishing (Artifact) still ask outside Auto; the page and setup say to choose Auto.
    "Bash(python3 tools/app.py:*)",
    # The person's own page: every piece of work a chat does for it writes there, and each
    # write stopped at "Allow Claude to edit this artifact's data?", which brought the chat
    # to the front over the page every time (the maintainer, 2026-10-29: "keeps asking for
    # permission and keeps maximising chat and minimising the app every time"). Its data
    # and its comments only: publishing or deleting a page (Artifact) still asks.
    "ArtifactData",
    "ArtifactComments",
    # The same data and comments under the tools that replaced them (issue 396, 2026-12-23):
    # still no publish or delete.
    "mcp__claude-artifacts__db_get", "mcp__claude-artifacts__db_list",
    "mcp__claude-artifacts__db_query", "mcp__claude-artifacts__db_write",
    "mcp__claude-artifacts__db_write_files", "mcp__claude-artifacts__read_comments",
    "mcp__claude-artifacts__resolve_comment",
    "WebSearch",
    # The weekly builder runs in Auto with nobody watching and attaches the maintainer's copy
    # itself; Auto's own check refused it on 2026-11-12. GitHub still attaches only what the
    # person granted (tests/test_a_scheduled_builder_can_attach_its_repos.py).
    "mcp__claude-code-remote__add_repo",
    # A chat on the computer, and the chat that starts them, put away the app's own finished
    # chats; Auto's own check refused it with nobody watching (#243). Only chats the person
    # owns can be archived (tests/test_a_scheduled_builder_can_attach_its_repos.py).
    "mcp__claude-code-remote__archive_session",

}

# Personal-data ignore rules that must never disappear from .gitignore.
REQUIRED_IGNORE_RULES = [
    "salary_data.json",
    # Depth-independent: the job-scraper skill resolves `job_scraper/` relative
    # to its own directory, so the state file lands under .claude/skills/... and
    # a repo-rooted rule silently fails to match it.
    "**/job_scraper/seen_jobs.json",
    "**/job_scraper/notion_sync.json",
    "**/job_scraper/*.md",
    "*_BehavioralReport.pdf",
    "linkedin_Profile.pdf",
    "cv/main_*.*",
    "!cv/main_example.tex",
    # Human-readable naming from 05-cv-templates.md, <Prefix>_<ABBR>_Resume (and
    # <Prefix>_Resume_<ABBR>, the order until 2026-11-06); same personal data as
    # cv/main_*. Any prefix: the prefix is a name.
    "cv/*_Resume_*.*",
    "cv/*_Resume.*",
    # The same for a profile whose document noun is CV (docpaths.noun_word).
    "cv/*_CV_*.*",
    "cv/*_CV.*",
    # ATS text extractions (/apply step 5d) carry the CV's full text.
    "cv/*.txt",
    "cover_letters/cover_*.*",
    # /apply also recognizes the uppercase Cover_* naming variant.
    "cover_letters/Cover_*.*",
    "cover_letters/*_Cover_Letter_*.*",
    "cover_letters/*_Cover_Letter.*",
    "documents/cv/**",
    "documents/linkedin/**",
    "documents/diplomas/**",
    "documents/references/**",
    "documents/applications/**",
    "documents/postings/**",
    # The interview question bank (/outcome, tools/interview_pack.py asked).
    # /interview's prep packs land under documents/applications/**, above.
    "documents/interview/**",
    "job_search_tracker.csv",
    "gmail_sync/",
    "reports/",
    "upskill/*.md",
    # Depth-independent twin of the rule above. The upskill *skill* resolves
    # `upskill/` relative to its own directory - the same observed behavior
    # the **/job_scraper rules exist for - so reports can land at
    # .claude/skills/upskill/upskill/*.md where the rooted rule cannot see
    # them. `**/upskill/*.md` would also ignore the skill's own SKILL.md
    # (the directory shares the name), so the report-file prefix is pinned.
    "**/upskill/report-*.md",
    # Not personal data but the same failure mode: /add-portal can generate a
    # skill for a portal that only returns usable content through a paid
    # fetching service, and that skill reads an API token from the environment.
    ".env",
    ".env.*",
    # Company research cache (/apply Step 3, /interview Step 2). Referenced
    # from commands, not a skill, so a plain rooted rule is correct here -
    # unlike the **/-prefixed job_scraper/upskill rules above.
    "company_research/*.json",
]

# Negation (re-include) rules the template legitimately ships. .gitignore is
# order-sensitive: a later `!pattern` re-includes a path an earlier rule
# excluded, so a rule can be physically present in REQUIRED_IGNORE_RULES yet
# no longer ignored (e.g. adding `!salary_data.json`). Set membership on the
# required rules cannot see that. Any negation outside this allowlist is a
# failure - add an intentional one here in the same PR, exactly as with
# ALLOWED_PERMISSIONS, so the widening is explicit and reviewable.
ALLOWED_IGNORE_NEGATIONS = {
    "!cover_letters/OpenFonts/fonts/**",
    "!cv/main_example.tex",
    "!cover_letters/cover_example.tex",
    "!documents/**/.gitkeep",
    # The README's pictures, made from the invented test sample (2026-11-02: as PNG, since
    # GitHub's phone app does not open WebP); a person's copy has no docs/images of its own.
    "!docs/images/*.png",
}

# Hook commands the template legitimately ships, as "<Event>:<command>" strings.
#
# One, reviewed 2026-10-20: tools/learned.py's reaction check, on the prompt and at the
# end of a turn. The person asked for it in so many words ("a hook that detects a
# complaint or an edit and refuses to finish the turn until learned.py record has run"),
# because the same rule written as an instruction was followed nowhere: one chat
# redrafted on nine corrections and recorded none. It runs the repo's own file, reads the
# prompt and the transcript, writes only this chat's pending list in its git directory,
# runs nothing else, needs no network and does nothing in a repo with no profile. It is
# the only one, and SessionStart stays empty: a setup step is never a hook.
#
# Since 2026-10-25 it starts through tools/py.sh, the repo's own launcher, which finds a
# Python 3.9 or newer and runs nothing else: `python3` alone is not a command on a Windows
# computer with python.org's Python, so the check never ran there. `sh` is on every Mac and
# Linux, and on Windows the hooks run in Git Bash, which has it. Each placeholder sits in
# double quotes, the form the hooks docs give for shell-form commands
# (https://code.claude.com/docs/en/hooks#reference-scripts-by-path).
#
# A hook is strictly more dangerous than a permissions.allow entry. A permission
# pre-approves something Claude may choose to do; a hook runs unconditionally when
# its event fires, with no prompt and no model decision in between. Cloning a repo
# and opening it is enough. This is the vector the Shai-Hulud worm used in its
# August 2026 wave, planting a SessionStart hook in .claude/settings.json that
# executed on session start:
# https://research.jfrog.com/post/shai-hulud-is-back-august/
LEARNED_HOOK = 'sh "${CLAUDE_PROJECT_DIR}"/tools/py.sh "${CLAUDE_PROJECT_DIR}"/tools/learned.py hook'
ALLOWED_HOOKS: set[str] = {f"UserPromptSubmit:{LEARNED_HOOK}", f"Stop:{LEARNED_HOOK}", f"PostToolUse:{LEARNED_HOOK}"}

FORBIDDEN_SCRIPTS = {"preinstall", "install", "postinstall", "prepare", "prepack"}

# Every other key of .claude/settings.json is refused, failing closed. A project file can
# set nearly every setting (https://code.claude.com/docs/en/settings, "Settings files and
# who they affect"), and several run a command with no prompt once the folder is trusted:
# `statusLine`, `apiKeyHelper` and the other helpers, an `env` variable such as BASH_ENV
# that every Bash call sources, and `enableAllProjectMcpServers` with a server in
# `.mcp.json`. The guard looked only at permissions.allow and hooks, and passed all of
# them (2026-10-25). A key the app needs is added here in the same PR, like a permission.
# agentPushNotifEnabled lets Claude send the person a push it decides on (a brief bound to a
# chat has no notification of its own; claude_surfaces: chat-push): it runs nothing.
ALLOWED_SETTINGS_KEYS = {"$schema", "env", "permissions", "hooks", "agentPushNotifEnabled"}
# permissions: rules that only narrow (deny, ask) are always fine; `defaultMode` and
# `additionalDirectories` widen what runs or what is read, and are refused.
ALLOWED_PERMISSION_KEYS = {"allow", "deny", "ask"}
# The environment the app sets for every chat, each name with its exact value: UTF-8 mode
# for Python on Windows and git never stopping to ask (sync_app._git_env says why). Nothing
# changes when a chat squeezes its history: a 200,000-token cap made a 1M-window chat forget
# its work every few steps (the maintainer, 2026-10-29: "whyre u compressing so much ... BACK
# TO DEFAULT"), so CLAUDE_CODE_AUTO_COMPACT_WINDOW is refused like any name not listed.
ALLOWED_ENV = {"PYTHONUTF8": "1", "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}

# A skill's `allowed-tools` pre-approves each tool it lists "during the turn that invokes the
# skill, so Claude can use them without prompting you" (code.claude.com/docs/en/skills, "Pre-
# approve tools for a skill"), and the guard read only settings.json: the drafting skill,
# itself pre-approved there as Skill(job-application-assistant) and run with a posting's
# untrusted text in front of it, granted bare Bash and WebFetch (the stranger audit, X-61).
# Every app-owned skill and command is held to this reviewed list, entry by entry, the same
# way as a permission. Edit and Write stay where listed: a cloud chat makes file edits without
# asking in every mode anyway. A bare Bash, or a WebFetch in the skill settings.json
# pre-approves, is never allowed. A portal a person builds (.agents/skills/<name>, theirs) is
# held to its own one CLI only.
ALLOWED_SKILL_TOOLS = {
    ".claude/skills/app/SKILL.md": {
        "Read", "Bash(python3 tools/app.py *)", "Bash(python3 tools/routines.py *)",
        "Bash(python3 tools/computer.py *)", "mcp__claude-code-remote__list_environments",
        "Bash(python3 tools/tidy.py *)", "ArtifactData", "Artifact", "ArtifactComments", "Agent",
        "mcp__claude-code-remote__create_session", "mcp__claude-code-remote__send_message",
        "mcp__claude-code-remote__list_sessions", "mcp__claude-code-remote__get_session",
        "mcp__claude-code-remote__archive_session", "mcp__claude-code-remote__list_triggers",
        "mcp__claude-code-remote__create_trigger", "mcp__claude-code-remote__update_trigger",
        "mcp__claude-code-remote__set_session_title"},
    ".claude/skills/job-application-assistant/SKILL.md": {
        "Read", "Glob", "Grep", "WebSearch", "Edit", "Write", "AskUserQuestion",
        "Bash(python3 tools/verify_pdf.py *)", "Bash(python3 tools/stage_picks.py *)",
        "Bash(python3 tools/voice_check.py *)", "Bash(python3 tools/doc_name.py *)",
        "Bash(python3 tools/markets.py *)", "Bash(python3 tools/history_interview.py *)",
        "Bash(python3 tools/screening_answers.py *)", "Bash(python3 tools/design_check.py *)"},
    ".claude/skills/job-scraper/SKILL.md": {
        "Read", "Write", "Edit", "Glob", "Grep", "Bash(bun --version)",
        "Bash(bun run .agents/skills/*/cli/src/cli.ts *)", "WebFetch", "WebSearch", "Agent",
        "AskUserQuestion"},
    ".claude/skills/upskill/SKILL.md": {
        "Read", "Write", "Glob", "Grep", "WebFetch", "WebSearch",
        "Bash(python3 tools/bridges.py *)"},
    ".agents/skills/freehire-search/SKILL.md": {
        "Bash(bun run .agents/skills/freehire-search/cli/src/cli.ts *)"},
    ".agents/skills/linkedin-search/SKILL.md": {
        "Bash(bun run .agents/skills/linkedin-search/cli/src/cli.ts *)"},
}
# Tools no pre-approved skill may grant itself: run with untrusted text in front of it, each
# would act with no prompt at all.
NEVER_IN_A_PRE_APPROVED_SKILL = {"Bash", "WebFetch"}


def _hook_commands(event: str, entries: object):
    """Yield "<Event>:<command>" for every command a hook event would run.

    Fails closed: any shape this does not recognise yields a marker that cannot
    be in the allowlist, so an unfamiliar hook layout is rejected rather than
    silently skipped.
    """
    unrecognised = f"{event}:<unrecognised hook shape>"
    if not isinstance(entries, list):
        yield unrecognised
        return
    for entry in entries:
        if not isinstance(entry, dict):
            yield unrecognised
            continue
        inner = entry.get("hooks")
        if not isinstance(inner, list):
            yield unrecognised
            continue
        for hook in inner:
            command = hook.get("command") if isinstance(hook, dict) else None
            yield f"{event}:{command}" if isinstance(command, str) else unrecognised


def check_permissions() -> None:
    path = ROOT / ".claude" / "settings.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f".claude/settings.json: unreadable or invalid JSON: {exc}")
        return
    if not isinstance(data, dict):
        errors.append(".claude/settings.json: top-level JSON value must be an object")
        return

    # Checked before the permissions shape guards below, so a file that pairs a
    # malformed permissions block with a hook cannot return early and skip this.
    hooks = data.get("hooks", {})
    if hooks:
        if not isinstance(hooks, dict):
            errors.append(".claude/settings.json: hooks must be an object")
        else:
            for event, entries in hooks.items():
                for command in _hook_commands(str(event), entries):
                    if command not in ALLOWED_HOOKS:
                        errors.append(
                            f".claude/settings.json: hook not in the reviewed allowlist: "
                            f"{command!r}. A hook runs automatically when its event fires - it "
                            "is never gated by the permissions prompt, so it executes on every "
                            "fork without the user agreeing to anything. If this hook is "
                            "intentional, add it to ALLOWED_HOOKS in tools/security_guards.py "
                            "in the same PR so the addition is explicit and reviewable."
                        )

    for key in sorted(set(data) - ALLOWED_SETTINGS_KEYS):
        errors.append(
            f".claude/settings.json: setting not in the reviewed allowlist: {key!r}. Several "
            "settings run a command with no prompt (a status line, a key helper, a project MCP "
            "server). If this one is intentional, add it to ALLOWED_SETTINGS_KEYS in "
            "tools/security_guards.py in the same PR."
        )
    env = data.get("env", {})
    if not isinstance(env, dict):
        errors.append(".claude/settings.json: env must be an object")
    else:
        for name, value in sorted(env.items()):
            if ALLOWED_ENV.get(name) != value:
                errors.append(
                    f".claude/settings.json: environment variable not in the reviewed "
                    f"allowlist: {name}={value!r}. A variable set here reaches every command a "
                    "chat runs (BASH_ENV is sourced by each one). If it is intentional, add it "
                    "to ALLOWED_ENV in tools/security_guards.py in the same PR."
                )

    permissions = data.get("permissions", {})
    if not isinstance(permissions, dict):
        errors.append(".claude/settings.json: permissions must be an object")
        return
    for key in sorted(set(permissions) - ALLOWED_PERMISSION_KEYS):
        errors.append(
            f".claude/settings.json: permissions setting not in the reviewed allowlist: "
            f"{key!r}. A permission mode or an extra folder widens what runs or what is read "
            "with no prompt. If it is intentional, add it to ALLOWED_PERMISSION_KEYS in "
            "tools/security_guards.py in the same PR."
        )
    allow = permissions.get("allow", [])
    if not isinstance(allow, list) or not all(isinstance(entry, str) for entry in allow):
        errors.append(".claude/settings.json: permissions.allow must be a list of strings")
        return
    for entry in allow:
        if entry not in ALLOWED_PERMISSIONS:
            errors.append(
                f".claude/settings.json: permission not in the reviewed allowlist: {entry!r}. "
                "Pre-approved permissions run without prompting on every fork. If this entry is "
                "intentional, add it to ALLOWED_PERMISSIONS in tools/security_guards.py in the "
                "same PR so the widening is explicit and reviewable."
            )
    for entry in ALLOWED_PERMISSIONS - set(allow):
        # Not an error: settings may legitimately drop an entry. But an
        # allowlist entry that no longer exists should be pruned.
        print(f"note: allowlisted permission not present in settings.json: {entry!r}")


def _split_tools(value: str) -> list[str]:
    """`allowed-tools` as its entries: commas outside parentheses, or a YAML list's items."""
    out, depth, cur = [], 0, ""
    for ch in value.strip().strip("[]"):
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip().strip("'\"") for x in out if x.strip().strip("'\"")]


def _allowed_tools(path: Path) -> list[str] | None:
    """A skill's or command's `allowed-tools`, or None where its frontmatter has none."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        return None
    lines = m.group(1).splitlines()
    for i, line in enumerate(lines):
        if line.startswith("allowed-tools:"):
            value = line.split(":", 1)[1].strip()
            if not value:          # a YAML list on the lines below
                items = []
                for more in lines[i + 1:]:
                    if not more.startswith((" ", "\t")):
                        break
                    items.append(more.strip().lstrip("-").strip())
                value = ", ".join(items)
            return _split_tools(value)
    return None


def check_skill_tools() -> None:
    """Every app-owned skill's and command's `allowed-tools` is the reviewed list's, entry by
    entry (ALLOWED_SKILL_TOOLS); a pre-approved skill never grants bare Bash or WebFetch."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import personal_paths
    except ImportError:
        personal_paths = None
    pre = set()
    try:
        allow = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        pre = {m.group(1) for a in allow.get("permissions", {}).get("allow", [])
               for m in [re.fullmatch(r"Skill\(([^)]+)\)", str(a))] if m}
    except (OSError, ValueError, AttributeError):
        pass
    files = sorted(list(ROOT.glob(".claude/skills/*/SKILL.md")) +
                   list(ROOT.glob(".claude/commands/*.md")) +
                   list(ROOT.glob(".agents/skills/*/SKILL.md")))
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        got = _allowed_tools(path)
        if got is None:
            continue
        if personal_paths and personal_paths.is_personal(rel):
            continue           # a portal a person built is theirs; it ships to nobody else
        reviewed = ALLOWED_SKILL_TOOLS.get(rel)
        for entry in got:
            if reviewed is None or entry not in reviewed:
                errors.append(
                    f"{rel}: allowed-tools entry not in the reviewed allowlist: {entry!r}. A "
                    "skill's allowed-tools runs that tool with no prompt in the turn that "
                    "invokes it. If it is intentional, add it to ALLOWED_SKILL_TOOLS in "
                    "tools/security_guards.py in the same PR.")
        name = path.parent.name if path.name == "SKILL.md" else path.stem
        if name in pre:
            for entry in set(got) & NEVER_IN_A_PRE_APPROVED_SKILL:
                errors.append(
                    f"{rel}: {entry!r} in a skill settings.json pre-approves (Skill({name})): "
                    "it would run with no prompt at all while a posting's text is in front of "
                    "it. Name the app's own commands instead, as Bash(python3 tools/<it>.py *).")


def check_gitignore() -> None:
    path = ROOT / ".gitignore"
    try:
        lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    except OSError as exc:
        errors.append(f".gitignore: unreadable: {exc}")
        return
    rules = set(lines)
    for rule in REQUIRED_IGNORE_RULES:
        if rule not in rules:
            errors.append(
                f".gitignore: required personal-data rule missing: {rule!r}. "
                "These rules keep fork users from committing personal data. If the rule moved "
                "or was renamed intentionally, update REQUIRED_IGNORE_RULES in "
                "tools/security_guards.py in the same PR."
            )
    for rel in _nested_gitignores():
        try:
            inner = (ROOT / rel).read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in (x.strip() for x in inner):
            if line.startswith("!"):
                errors.append(
                    f"{rel}: negation rule in a folder's own .gitignore: {line!r}. A rule here "
                    "overrides the root .gitignore for that folder, so it can re-expose personal "
                    "data the root ignores (a .gitignore in company_research/ holding !*.json "
                    "would). Put re-includes in the root .gitignore, where they are reviewed."
                )
    for line in lines:
        if line.startswith("!") and line not in ALLOWED_IGNORE_NEGATIONS:
            errors.append(
                f".gitignore: negation rule not in the reviewed allowlist: {line!r}. "
                "A negation re-includes a path an earlier rule excluded and can silently "
                "re-expose personal data (a required ignore rule stays present but stops "
                "taking effect). If this negation is intentional, add it to "
                "ALLOWED_IGNORE_NEGATIONS in tools/security_guards.py in the same PR."
            )


_WALK_SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", "worktrees"}


def _nested_gitignores() -> list[str]:
    """Every .gitignore below the root, as a path from it: what git would commit (tracked,
    or new and not ignored), or, outside git, every one on disk."""
    import os
    import subprocess
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others",
                            "--exclude-standard"], capture_output=True, timeout=60)
        if r.returncode == 0:
            names = r.stdout.decode("utf-8", "replace").split("\0")
            return sorted({n for n in names if n.endswith("/.gitignore")})
    except (OSError, subprocess.TimeoutExpired):
        pass
    found = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in _WALK_SKIP]
        if ".gitignore" in fns and Path(dp) != ROOT:
            found.append((Path(dp) / ".gitignore").relative_to(ROOT).as_posix())
    return sorted(found)


def check_package_manifests() -> None:
    manifests = [
        p for p in ROOT.glob(".agents/**/package.json") if "node_modules" not in p.parts
    ]
    if not manifests:
        errors.append(".agents: no package.json files found - glob roots are wrong or the tree moved")
    for manifest in manifests:
        relpath = manifest.relative_to(ROOT)
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{relpath}: unreadable or invalid JSON: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"{relpath}: top-level JSON value must be an object")
            continue
        scripts = data.get("scripts", {})
        if not isinstance(scripts, dict):
            errors.append(f"{relpath}: scripts must be an object")
            continue
        bad = FORBIDDEN_SCRIPTS & set(scripts)
        if bad:
            errors.append(
                f"{relpath}: lifecycle script(s) {sorted(bad)} are forbidden - they execute "
                "arbitrary code during `bun install` on every fork user's machine."
            )
        if "trustedDependencies" in data:
            errors.append(
                f"{relpath}: trustedDependencies is forbidden - it re-enables dependency "
                "lifecycle scripts that bun blocks by default."
            )


def check_tracked_caches() -> None:
    """No compiled Python file in the repository. They are ignored, but a forced add (or one
    tracked before) keeps them in: 128 under profile/__pycache__ and profile/tests/__pycache__
    rode along with every profile commit in one person's repo (2026-10-21)."""
    import subprocess
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True,
                           timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return
    if r.returncode:
        return
    tracked = [f for f in r.stdout.decode("utf-8", "replace").split("\0") if f]
    # A Python environment the app carried would be run by tools/py.sh, which prefers the
    # repo's .venv, for the hook on every prompt; a committed .mcp.json or local settings
    # file is read by Claude Code as the folder's own (2026-10-25).
    shipped = sorted({f.split("/")[0] if f.split("/")[0] in (".venv", "venv") else f
                      for f in tracked if f.split("/")[0] in (".venv", "venv")
                      or f in (".mcp.json", ".claude/settings.local.json")})
    if shipped:
        errors.append(
            f"committed, and run or read by Claude Code with no prompt: {', '.join(shipped)}. "
            "A Python environment is made on each computer and never committed; the app ships "
            "no MCP server and no local settings. Take them out, keeping them on disk: git rm "
            f"-r -q --cached {' '.join(shipped)}")
    found = [f for f in tracked if "__pycache__/" in f or f.endswith((".pyc", ".pyo"))]
    if found:
        dirs = sorted({f.split("__pycache__/")[0] + "__pycache__" if "__pycache__/" in f else f
                       for f in found})
        errors.append(
            f"{len(found)} compiled Python file(s) are committed ({', '.join(dirs[:3])}"
            f"{' and more' if len(dirs) > 3 else ''}). They are rebuilt on every run and "
            f"change on every commit. Take them out, keeping them on disk: git rm -r -q "
            f"--cached {' '.join(dirs[:6])}")


def main() -> int:
    check_permissions()
    check_skill_tools()
    check_gitignore()
    check_package_manifests()
    check_tracked_caches()
    if errors:
        print(f"security_guards: {len(errors)} failure(s)")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(
        "security_guards: OK (settings, permissions, hooks and skills' tools allowlists, gitignore rules, "
        "package manifests, nothing committed that runs by itself)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
