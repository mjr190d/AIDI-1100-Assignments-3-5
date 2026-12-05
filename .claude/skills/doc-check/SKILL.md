---
name: doc-check
description: Keep the docs current at the end of a stage. Use when a stage's Check says "Run doc-check", before a commit, or when the user types /doc-check.
---

# Doc check

Written for this project, after the doc keeper in Bipin's Dec 1 lecture. Run it once per stage, not after every edit.

1. Run `uv run python harness/checks/a3_check.py --links`. Fix every broken link it lists.
2. `AGENTS.md`: are **Current focus** and **Current stage** still right? Does each route still point at real stage files?
3. `GLOSSARY.md`: add any term the stage settled; remove any the user dropped. Terms only, no decisions.
4. The stage's `CONTEXT.md`: if the work went differently from its Process, update the contract so the next session follows what really happened.
5. Report in 3 bullets or fewer: what you changed, and anything that needs the user.

Quote numbers from their source files, never from memory: a fresh session in the walk test misquoted the drift results.

Don't rewrite submission files (`A3.md`, …): those are the user's words.
