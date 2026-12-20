# Notes for the next builder

Written at the release of 4.22.0 (2026-12-20) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

4.22.0: a full audit's 15 findings and 19 problems the maintainer's own chats reported, fixed.

## Not tested at this release
- A save moving master with a plain git push was tried only against a local repo and a probe
  branch on the app (a cloud chat may push any branch; REST ref writes are refused). Whether a
  person's copy with a protected master falls back cleanly was tested with fakes only.
- The brief's move out of a chat too deep to renew needs another chat the person opens; a
  scheduled task cannot start a top-level chat with the tools it needs (probed 2026-12-20).
- The Stop hook's "unpushed commits" line after a detached save is the cloud platform's own
  hook (~/.claude/stop-hook-git-check.sh), not the app's; the app can only push before it.
- Interview packs' "as decided" lines were built without real outcome records to compare.
- Promotion: this session cannot post outside GitHub or enable Pages or Discussions posts
  (the proxy refuses those API paths, and GraphQL).
