# Notes for the next builder

Written at the release of 4.22.0 (2026-12-20) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

4.22.0: a full audit's 15 findings and 19 problems the maintainer's own chats reported, fixed.

## Not tested at this release
- Saves moving master by a plain push: tried on a local repo and a probe branch only; a
  protected master's fallback to a pull request was tested with fakes.
- The brief's move out of a too-deep chat needs a chat the person opens (a scheduled task
  cannot start a top-level chat with the tools it needs, probed 2026-12-20).
- "Unpushed commits" after a detached save is the cloud's own Stop hook, not the app's.
- Interview packs leading with a newer outcome record were built without real records.
