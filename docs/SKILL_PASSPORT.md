> **Scope notice (new curriculum):** This older Passport checks saved results named lab13/lab14 from the archived industry labs. It is retained for reproducibility. The active Labs 13–15 now cover multi-agent robotics, teleoperation and XR. Use their new CLI commands and measured JSON instead.

# The Robot Skill Passport — evidence-first Physical AI learning

This route gives learners a concrete investigation for each advanced concept. It is **not** an independently authenticated certificate, verification of real-robot safety or evaluation of pretrained models.

## The method

Predict the outcome, run the baseline, deliberately test a failure, inspect real measurements, explain the discrepancy, and rerun the experiment. The point is to build independent judgement rather than merely completing tutorials.

## Five linked challenges

| Lab | Run | Required evidence |
|---|---|---|
| 07 — Learn | `physical-ai-rl --episodes 800 --eval-episodes 24 --out results/lab07.json` | At least 75% held-out success and 20 percentage points above random |
| 11 — Predict | `physical-ai-world-model --out results/lab11.json` | Actual held-out numerical prediction and lower final error than hold |
| 12 — Reason | `physical-ai-reasoning --out results/lab12.json` | Measured inspect-and-sort outcomes, not merely a rule-based plan |
| 13 — Track | `physical-ai-industry --out results/lab13.json` | Matched reactive/predictive trajectories with finite errors |
| 14 — Place | `physical-ai-conveyor --out results/lab14.json` | Measured nominal grasp/delivery success and two correctly failing negative controls |

## Practical execution

```bash
python -m pip install -e ".[dev]"
physical-ai-rl --episodes 800 --eval-episodes 24 --out results/lab07.json
physical-ai-world-model --out results/lab11.json
physical-ai-reasoning --out results/lab12.json
physical-ai-industry --out results/lab13.json
physical-ai-conveyor --out results/lab14.json
physical-ai-passport --results-dir results --out results/skill_passport.json
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Open `http://localhost:8000/passport` and select the five saved files. The file names must be exact. Add `--strict` to the CLI to require all reference gates. Missing or invalid files are not silently treated as passes.

## What the passport does and does not show

The report includes a cryptographic content fingerprint and explicit scope labels. **Fingerprints do not prove where results came from.** No uploaded JSON file can establish that a human mastered a topic, that a real robot is safe, or that a pretrained checkpoint actually ran.

The Lab 11 world model is numerical state dynamics, not DreamZero. Lab 12 is transparent task rules, not a reasoning LLM. Lab 13 tracks a kinematic marker; Lab 14 moves a free object through a simplified force-driven infeed, not a production conveyor cell.

## Make it genuinely useful

For each lab, write a 150-word experiment note with: hypothesis, action change, baseline, actual metric, falsification check and one limitation. Keep failure traces as well as successes.

Then extend the task to a different embodiment, sensor or industry. Check original model and dataset sources in the [model explorer](MODELS_HANDS_ON.md) and [reasoning/world-action references](REASONING_AND_WAM.md).