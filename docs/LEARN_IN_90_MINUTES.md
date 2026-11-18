# The shortest useful Physical AI learning route

The goal is **maximum understanding per minute**, not pretending that ten modules produce engineering mastery in an afternoon. This route starts with a diagnostic and gives each learner only the prerequisites needed for their next runnable experiment.

## Before you start (5 minutes)

1. Open [interactive knowledge checks](/practice) using the running Academy server; the questions are also accessible in the browser without MuJoCo.
2. For each topic: answer **before** opening the lesson, record what you missed, and go directly to that experiment.
3. Confirm that a MuJoCo-backed benchmark actually ran before claiming physics success. All ten experiments have CLI commands in the knowledge-check page.

## 90-minute orientation — the highest-yield path

| Time | Topic | Do | What you must be able to explain |
| --- | --- | --- | --- |
| 0–10 min | Mental model | Read [cheat sheet](CHEAT_SHEET.md), sketch observation → policy → action → physics → feedback | State vs observation; metres vs radians |
| 10–25 min | Lab 01: control | Run the reacher, change gain, observe error | What feedback and a Jacobian do |
| 25–40 min | Lab 03: planning | Compare direct path and collision-checked A* | Why a collision-free tip is insufficient |
| 40–55 min | Lab 05: grasping | Compare a successful lift with a missed-object control | Why contacts + measured lift matter |
| 55–70 min | Lab 07: learning | Inspect trained, random and classical baselines | Why held-out success matters |
| 70–85 min | Labs 08–10: model integration | Reject a wrong-unit action; inspect incompatible checkpoint features | Why a 7D VLA cannot be mapped into 2D joint controls by slicing |
| 85–90 min | Retrieval | Re-answer missed checks without notes and write one misconception corrected | What is known and what still requires testing |

*This is a conceptual orientation, not time sufficient for every benchmark to complete on all machines. Model downloads and simulator installation are excluded.*

## Builder route — ten deliberately short, evidence-driven labs

For **each** lab follow the same order: (1) predict one failure; (2) run the unmodified reference; (3) change exactly one variable; (4) compare JSON metrics or direct simulator states; (5) write a two-sentence explanation; (6) answer both [knowledge checks](/practice). Do not repeat foundational video lectures for concepts you already understand.

| Lab | Essential prerequisite | Observable evidence | If your result fails |
| --- | --- | --- | --- |
| 01 | Coordinates and feedback | Error curve and target tolerance | Check command units and gain |
| 02 | Camera image vs world frame | Detection error and controller error | Check calibration and occlusion |
| 03 | Links and joint limits | Contact count and tip error | Inspect swept link geometry |
| 04 | Demonstration pairs | Student-vs-teacher closed-loop error | Check distribution shift |
| 05 | Force and friction | Object elevation and contact persistence | Compare negative controls |
| 06 | State/action timestamps | Replayed trajectory discrepancy | Validate action timing |
| 07 | Markov state and reward | Held-out success versus baselines | Check seed separation |
| 08 | Frames, units and clock | Rejected invalid action, unchanged state | Inspect the contract |
| 09 | Policy serving | HTTP vs direct inference outcomes | Pin checkpoint and seeds |
| 10 | Embodiment compatibility | Two-joint rollout and feature audit | Check action meanings and normalisation |

## One-command feedback on your real results

After Labs 07, 09 and 10 have produced their benchmark JSON files, run:

```bash
physical-ai-assess --results-dir results --out results/learning_feedback.json
```

This explains which benchmarks met their task-specific reference thresholds, were missing, or contained invalid evidence. Add `--strict` to require all three to pass. This **does not** evaluate a pretrained VLA, real-robot safety, or domain generalisation.

## When you can move on

A topic is understood when you can **predict the failure**, demonstrate it under a single change, reproduce the baseline result, and explain its limitations. A multiple-choice score is a diagnostic, **not** a completion certificate.

## For research-focused students

Do Labs 04, 06, 07 and 08 in depth; repeat experiments across unseen seeds, record uncertainty and failure rates, and read [the pretrained VLA selection protocol](PRETRAINED_VLA_SELECTION.md). A genuinely pretrained SmolVLA result is **not yet** part of the Academy's verified experiments.

## Reference material

Prefer the exact [official documentation list](CURATED_RESOURCES.md) for API-sensitive details. For the learning portal start at `http://localhost:8000/learn`, then proceed to `http://localhost:8000/practice`.
