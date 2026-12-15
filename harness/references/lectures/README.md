# Lecture notes: context for the harness

Summaries of the five lectures that set up the modelling choices, the harness and Assignments 3–5. Written as notes, not transcripts. Source: [aidi-1100.pages.dev](https://aidi-1100.pages.dev/), where each page has the audio and full transcript.

| File | Lecture | Read it when |
|---|---|---|
| [2026-11-10.md](2026-11-10.md) | Stratification, cross-validation, feature selection | Splits, out-of-sample and final train, redundant features, encoding |
| [2026-11-12.md](2026-11-12.md) | Feature selection in depth, framing, metrics | Selection order, stratifying on a feature, thresholds, calibration vs discrimination |
| [2026-11-24.md](2026-11-24.md) | Agentic engineering for your projects | Designing the harness: agents, skills, ICM stages, context window |
| [2026-11-26.md](2026-11-26.md) | Getting ready for Assignments 3 to 5 | Framing the project: user, row, features at prediction time, baseline, metric |
| [2026-12-01.md](2026-12-01.md) | Prompts, actions and the harness | Building the harness and starting A3: glossary, voice, doc keeper, stage layout |

## What the instructor asks for, across all five

- **Build only the harness you need.** Scope is three assignments, not a company. Borrow from other harnesses and credit them.
- **Glossary first.** Align on domain language (`GLOSSARY.md`) before building; grill-with-docs fills it. Keep growing it.
- **Stages follow the process** (understand → design → build → validate), not one stage per assignment. Each stage folder has a context file: inputs, process, outputs, check.
- **Human-driven, not just human-in-the-loop.** The agent drafts; you decide and verify. Make its work easy to verify.
- **Guard the context window.** Sub-agents for research, documents over long chats, hand off near ~60% context, convert PDFs (e.g. the PLUTO data dictionary) to markdown.
- **Features must be rebuildable from an address and a date** at prediction time (A5).
- **Final train on everything** after choosing a model; the out-of-sample set is held out before cross-validation (Nov 10).
- **Find predictive features first, then remove multicollinearity**, with several methods; F (features kept) is an experiment setting (Nov 12).
- **Probability metrics leave the threshold to you:** Brier for calibration, ROC/PR AUC for discrimination (Nov 10, 12).

## How Nov 10 and 12 line up with this project (checked 2026-12-15)
| Point | A3 / A4 did | Status |
|---|---|---|
| Granularity | One row = one labelled sale (A3 Part 2.3) | Matches |
| Stratify on target + key feature | Time-ordered split, no stratifying; share of 1s and PSI checked instead (A3 Part 3.5) | Different, with a reason: random or stratified splits would train on later sales |
| Out-of-sample before CV | Jul–Dec holdout locked before CV, scored once | Matches |
| Final train on everything | Final model fit on Jan–Jun only; Jul–Dec stayed holdout | Open for A5: a production refit on Jan–Dec is a user decision (A5 excludes retraining) |
| Average and spread of folds | Mean Brier per run; spread reported for C4 (std 0.0058) | Partly |
| Predictive first, then multicollinearity | Dropped pairs above 0.85 first, then CatBoost importance + L1 (A3 Part 3.6) | Order reversed from the lecture; worth a "why" if asked |
| Avoid one-hot for high cardinality | CatBoost uses raw ZIP; logistic regression one-hot ZIP (59 values) | Matches for the chosen model |
| Gain / Shapley for impact | SHAP in A4 Part 4.4 | Matches |
| F as an experiment parameter | Fixed at 9; C4 tested one added feature | Not tested |
| Metric first; calibration vs discrimination | Brier primary (calibration), ROC AUC second (A3 Part 3.8) | Matches |
| Threshold left to you | Fixed 0.5; model says "above" for 57.0% vs 53.1% actual (A4 Part 4.3) | A5 returns the probability; threshold unchanged |
| Config file per experiment | `lab/runs/<run>/config.yaml` | Matches |
