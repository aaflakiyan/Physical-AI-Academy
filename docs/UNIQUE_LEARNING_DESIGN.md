# Distinctive learning design — teach Physical AI through evidence

The Academy combines a short visual explanation, an actual runnable simulation, and a counterexample. This is the intended pattern for every new lesson.

![Evidence-first practical learning loop](../physical_ai_lab/web/passport-learning-loop.svg)

## How a 50-minute lesson should work

| Stage | Learner action | Required teaching artefact |
| --- | --- | --- |
| Predict · 5 min | State a hypothesis, coordinate frame, units, and one failure case | One diagram showing the physical mechanism |
| Inspect · 5 min | Read the actual model/action interface and starting assumptions | Direct links to real source code, checkpoint or dataset |
| Run · 10 min | Execute the baseline in the real available simulator | One-command reproducible CLI and saved JSON evidence |
| Break · 10 min | Try a genuine negative control or altered sensor/model condition | Paired results with a clear safety boundary |
| Explain · 10 min | Compare claims with observed contact, motion, latency or error | A concise conceptual quiz with feedback |
| Repeat · 10 min | Change one variable and save the new evaluation | An evidence report and links to further investigations |

The [Robot Skill Passport](SKILL_PASSPORT.md) currently checks five applied experiments, and the [Visual Atlas](../physical_ai_lab/web/visuals.html) provides diagrams. The intent is to extend this approach to the rest of the modules without making learners spend time on decorative content unrelated to the actual physics.

## What makes this technically distinctive

- Every new model should have a **compatibility card**: original checkpoint, model revision, embodiment, image inputs, state dimensions, action frame/units, processor, control frequency and simulation prerequisites.
- Every applied demonstration should have a **causal negative control**: deliberately remove the required contact or task precondition and verify that the result fails.
- Every plotted trace must be **derived from measured simulator output**, not a polished approximation.
- Every success metric must have a **named evaluation scope**: toy rail, planar arm, fixed gripper, visually sensed manipulation, compatible pretrained model or real robot. No automatic promotion between scopes.
- Every chapter should finish with one practical engineering extension relevant to manufacturing, recycling, healthcare, agriculture or construction, while identifying what is still unimplemented.

A complete advanced course will still require actual pretrained reasoning and world-action foundation model inference and reproducible results in their compatible robot environments. These are not implemented just by linking the project page.


## New agentic and XR pathway

After foundational Labs 01–12, use [Lab 13](LESSON_13.md) to explain **planner → critic → safety gate → MuJoCo**, then [Lab 14](LESSON_14.md) for human deadman/clutch control and [Lab 15](LESSON_15.md) for recorded OpenXR-style pose mapping. [Cosmos 3](COSMOS_AND_MODERN_MODELS.md) and modern VLM/VLA models are separately verified advanced modules, not preinstalled toy weights.
