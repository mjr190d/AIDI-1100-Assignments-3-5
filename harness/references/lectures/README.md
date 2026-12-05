# Lecture notes: context for the harness

Summaries of the three lectures that set up the harness and Assignments 3–5. Written as notes, not transcripts. Source: [aidi-1100.pages.dev](https://aidi-1100.pages.dev/), where each page has the audio and full transcript.

| File | Lecture | Read it when |
|---|---|---|
| [2026-11-24.md](2026-11-24.md) | Agentic engineering for your projects | Designing the harness: agents, skills, ICM stages, context window |
| [2026-11-26.md](2026-11-26.md) | Getting ready for Assignments 3 to 5 | Framing the project: user, row, features at prediction time, baseline, metric |
| [2026-12-01.md](2026-12-01.md) | Prompts, actions and the harness | Building the harness and starting A3: glossary, voice, doc keeper, stage layout |

## What the instructor asks for, across all three

- **Build only the harness you need.** Scope is three assignments, not a company. Borrow from other harnesses and credit them.
- **Glossary first.** Align on domain language (`GLOSSARY.md`) before building; grill-with-docs fills it. Keep growing it.
- **Stages follow the process** (understand → design → build → validate), not one stage per assignment. Each stage folder has a context file: inputs, process, outputs, check.
- **Human-driven, not just human-in-the-loop.** The agent drafts; you decide and verify. Make its work easy to verify.
- **Guard the context window.** Sub-agents for research, documents over long chats, hand off near ~60% context, convert PDFs (e.g. the PLUTO data dictionary) to markdown.
- **Features must be rebuildable from an address and a date** at prediction time (A5).
