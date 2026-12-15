# Harness

The files an agent reads before working on this project. Entry point: [`AGENTS.md`](../AGENTS.md).

## Map
| Path | What |
|---|---|
| [`voice.md`](voice.md) | How the agent talks to the user |
| [`../GLOSSARY.md`](../GLOSSARY.md) | Domain terms (at the root, where `domain-modeling` expects it) |
| `stages/` | Four process stages, each a `CONTEXT.md` contract: inputs → process → outputs → check |
| `checks/` | Scripts that end a stage. `a3_check.py` ends A3 |
| `decisions/` | Short records of hard-to-reverse decisions (created when the first one is needed) |
| [`references/lectures/`](references/lectures/README.md) | Instructor guidance: notes from Bipin's Nov 10, 12, 24, 26 and Dec 1 lectures |
| [`references/pluto-data-dictionary.md`](references/pluto-data-dictionary.md) | PLUTO 24v2 columns, converted from the PDF |
| `../.claude/skills/` | Skills (below) |

## Stages
Stages follow the process, not the assignments (Bipin, Dec 1). Each assignment takes a route through them; routes are in `AGENTS.md`.

| Stage | Job | Used by |
|---|---|---|
| [01_understand](stages/01_understand/CONTEXT.md) | Frame the problem | A3 Part 2 |
| [02_design](stages/02_design/CONTEXT.md) | Decisions and features | A3 Parts 3–4 |
| [03_build](stages/03_build/CONTEXT.md) | Implement | A4, A5 |
| [04_validate](stages/04_validate/CONTEXT.md) | Prove it works | A4, A5 |

## Skills
| Skill | From | Used for |
|---|---|---|
| `grill-with-docs` = `grilling` + `domain-modeling` | mattpocock/skills | Working through decisions; keeping `GLOSSARY.md` current |
| `in-your-own-words` | pstack | Restating the goal before a stage starts |
| `human-call` | ICM template | Act, investigate, or ask: stop only for real decisions |
| `ketchup` | ICM template | "Where are we, how did we get here, what's next" |
| `bro` | pstack | Redo a dense reply in plain words |
| `handoff` | mattpocock/skills | Move to a fresh session near 60% context |
| `doc-check` | written here, after Bipin's doc keeper | Keep docs current at the end of each stage |

## Sources and credit
All borrowed skills are MIT-licensed; their licenses are in [`.claude/skills/_licenses/`](../.claude/skills/_licenses/). Changes: `ketchup` points at our `voice.md`; `domain-modeling` keeps decision records in `harness/decisions/`.
- [ICM Software Workspace Template](https://github.com/bipin-a/icm-software-workspace-template): stage contracts ending in a check, voice, `human-call`, `ketchup`.
- [icm-architect](https://github.com/RinDig/icm-architect): one folder per stage with inputs/process/outputs/check; load only what the step needs.
- [mattpocock/skills](https://github.com/mattpocock/skills): `grilling`, `domain-modeling`, `grill-with-docs`, `handoff`.
- [pstack](https://github.com/cursor/plugins/tree/main/pstack): `bro`, `in-your-own-words`.
- [firstmate](https://github.com/kunchenguid/firstmate): read for ideas, not used.

## Left out, and why
- **firstmate**: a crew of agents in tmux is too heavy for solo coursework (Bipin, Nov 26: "a bit overloaded").
- **ICM template's 7 stages, release and GitHub delivery rules, Node checker**: built for team software delivery. Four stages cover A3–A5, with a Python check ending each assignment (`a3_check.py` for A3).
- **pstack principle and swarm skills**: a lot of context for little gain here.
- **MCP servers**: they add to every prompt's context; not needed for local files (Bipin, Dec 1).
