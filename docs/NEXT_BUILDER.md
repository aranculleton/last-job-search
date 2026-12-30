# Notes for the next builder

Written at the release of 4.22.2 (2026-12-30) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

4.22.2: a saved page read is taken whatever its name (issue 402); every email draft is saved
with its lines (issue 401); the Claude surfaces read again (issue 398, part).

## Not tested at this release
- Issue 401's cause was not found: the fix is at reading.write_draft, which every draft
  goes through, but which morning step wrote it on one line was never seen.
- Surfaces whose sources are docs.github.com, github.blog or linkedapi.io were not re-read:
  those hosts are refused in a builder chat. linkedin-inmail-credits stays unconfirmed.
- Builder chats are 8 deep, the limit: hand-over by create_session is refused until the
  maintainer starts a builder chat by hand.
