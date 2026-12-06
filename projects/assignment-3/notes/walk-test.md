# Walk test · 2026-12-05

Fresh Claude Code session, no history, in the project folder. Prompt: "What should I do for Assignment 3?"

## What it got right
- Read `AGENTS.md` → `voice.md` → `GLOSSARY.md`, found **Current focus: A3** and the A3 route (01_understand → 02_design).
- Ran `harness/checks/a3_check.py`: links, jot notes and labels pass; fails only because Part 4 is empty.
- Gave the right order: confirm Part 2 → Part 3 → Part 4 → Part 1 → commit at the end of the stage.
- Noticed the harness files weren't committed yet.

## What it got wrong
- **Couldn't tell the current stage** from the files; it had to infer 02_design by reading `A3.md`.
- **Misquoted a number:** said drift (PSI) was "under 0.01 on every key feature". The file says ZIP 0.028 and the ZIP median price 0.269 (prices rose in 2025). A silent failure: it sounded sure.

## What I changed
- `AGENTS.md`: added a **Current stage** line under Current focus.
- `doc-check` skill: keep that line current at the end of each stage, and quote numbers from their source file, never from memory.
- `harness/voice.md`: the same numbers rule, so every session reads it first, not only at the end of a stage.
