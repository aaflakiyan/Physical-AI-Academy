# Lab 12 — Transparent task reasoning, from goal to measured robot outcome

[← Lab 11](LESSON_11.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 13 →](LESSON_13.md)

> **Fast path:** Verified task reasoning. Run `physical-ai-reasoning --task inspect_then_sort --out results/lab12.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Whether measured task outcomes justify each symbolic state update. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**What you will learn:** how high-level robot instructions become a sequence of subtasks, how preconditions protect against invalid plans, and why a claimed outcome must be checked against measured simulator state. This is a **rule-based symbolic planner**, not G0.5, Fast-ThinkAct or an LLM.

![Grounded symbolic task ordering and measured preconditions](../physical_ai_lab/web/reasoning-flow.svg)

## One-hour practical route

1. **Understand (5 min).** An inspection station sits at -0.18 m and a sorting station at +0.18 m. The one-axis carriage must visit inspection before sorting. This is a deliberately simplified, transparent task, not physical object manipulation.
2. **Plan (10 min).** Compile `inspect_then_sort` into `inspect -> sort`. The `sort` stage requires the predicate `inspected=True`. The planner refuses `sort_only` unless inspection is already recorded in the supplied initial facts.
3. **Act (10 min).** Reset a real MuJoCo rail once, update only its target between stages, and command validated discrete rail steps. The low-level policy is a hand-written proportional controller.
4. **Verify (10 min).** Update `inspected` or `sorted` only when MuJoCo reports a settled target success. Inspect per-stage actions, positions, actual error and any early termination.
5. **Compare (10 min).** Request `sort_only` without prior inspection. Confirm the planner rejects it *before constructing a simulator*. Try with a permitted initial state and compare traces.
6. **Extend (15 min).** Add a new station and explicit predicates; discuss a recovery action when the low-level controller fails, rather than fabricating success.

## Run

```bash
python -m pip install -e '.[dev]'
physical-ai-reasoning --task inspect_then_sort --seed 42 --episodes 5 --out results/lab12.json
python -m pytest -q tests/test_task_reasoning.py tests/test_task_reasoning_mujoco.py
```

The task supports a small fixed instruction vocabulary: `inspect_then_sort`, `inspect_only`, or `sort_only` with pre-authorised predicates. Arbitrary natural-language instructions are intentionally rejected. Rules do not constitute machine-learned reasoning; the lesson establishes auditable interfaces and causal evidence before any pretrained reasoning model is connected.

## Move towards real reasoning models

See [G0.5 actual weights and LeRobot integration](https://huggingface.co/OpenGalaxea/G05) and [official LeRobot G0.5 documentation](https://github.com/huggingface/lerobot/blob/main/docs/source/policy_g05_README.md). For efficient latent planning see [Fast-ThinkAct](https://jasper0314-huang.github.io/fast-thinkact/). These are research references and **their pretrained inference is not yet integrated in the Academy**.

## Test your understanding

- Why must planning preconditions be checked before actuation?
- Why can a language model's statement 'inspection complete' not substitute for measured sensor state?
- Why is a task-ordering rule different from a trained reasoning model?
- What model, embodiment, dataset, action and evaluation details are needed before claiming genuine pretrained task reasoning?
