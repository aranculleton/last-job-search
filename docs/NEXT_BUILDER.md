# Notes for the next builder

Written at the release of 4.20.0 (2026-12-10) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

Most of 4.20.0 came from the app's own chats: their histories, and audits of the maintainer's copy.

## Not tested at this release
- No real stranger's cloud copy was set up: the classifier refused creating a repository.
  rehearse_sync --fresh passed from v4.19.1 and v4.10.1; v4.0.0 and v3.13.0 cannot be
  rehearsed by it (no `app.py page --out-dir` or `start` then), not a known update failure.
- The desktop app's page tools (mcp__claude-artifacts__db_*) are recognised but no hook covers
  them: .claude/settings.json's PostToolUse matcher is the maintainer's to widen.
- Maintainer's copy: one own test (a missing sponsorship statement raises) is out of line with
  the wider "no" reading; the own-tests improvement brings it in line by itself.
