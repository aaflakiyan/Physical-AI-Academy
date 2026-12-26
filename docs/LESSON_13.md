# Lab 13 — Multi-agent Physical AI: LLMs, VLMs and grounded action

[← Lab 12](LESSON_12.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 14 →](LESSON_14.md)

> **Fast path:** Grounded multi-agent robotics. Run `physical-ai-agentic --source fixture --out results/agentic_lab13.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Accepted and rejected proposals; distinguish fixture from external LLM/VLM. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**45–70 minutes · prerequisites:** Labs 01, 08 and 10.

![Agent orchestration and safety gates](../physical_ai_lab/web/agentic-architecture.svg)

## Why this lab

A language model may correctly understand an instruction but still be wrong about the target pose, coordinate frame, reachability or robot capability. A VLM can describe a scene but is not itself a robot controller. This experiment separates **planner → critic → safety gate → MuJoCo executor** so the robot acts only on approved, measured goals.

The default **fixture planner is deterministic** and works without model weights. You can attach an actual LLM through a compatible chat-completions API; optionally pass a genuine image to a multimodal endpoint. The Academy must not claim model inference until the provider responds and the exact model/revision is recorded.

## Try it first — no model download

```bash
pip install -e ".[dev]"
physical-ai-agentic --source fixture --goal reach_target --out results/agentic_lab13.json
pytest -q tests/test_agentic_robot.py tests/test_agentic_robot_mujoco.py
```

Inspect the JSON: the *task planner* proposes a goal; the *critic* compares proposed coordinates against the existing robot task; the *safety agent* rejects unsupported frames and unknown tasks; only the existing bounded joint-position controller acts on MuJoCo. Then test the malformed proposal in the included tests. A refusal is a meaningful success of the safety boundary.

## Connect a real language model

Choose an explicit OpenAI-compatible chat-completions URL and a model that actually supports that API. For example, with a locally running compatible server, run:

```bash
physical-ai-agentic --source external --endpoint http://127.0.0.1:8001/v1/chat/completions --model YOUR_RUNNING_MODEL --goal reach_target --out results/llm_lab13.json
```

The argument **YOUR_RUNNING_MODEL** must be replaced by the model identifier served by *your own* endpoint; it is not a built-in dummy model. Set `ACADEMY_MODEL_API_KEY` if the provider requires authentication. HTTPS is required for non-local endpoints. The response must contain exactly `schema`, `goal`, `reason` and `target_xy_m`; unsupported motor commands are rejected. Actual weights and compatible provider setup are the learner's responsibility. The output records the requested model identifier and whether an image was supplied; this is not proof the provider served the claimed checkpoint revision.

For a VLM, pass an actual JPEG/PNG image with the optional `--image` flag to a provider that supports image parts in OpenAI-compatible messages. This is **not an Academy renderer** and is not proof of visual grounding accuracy; any proposed target is checked against the simulator's known task before executing.

## Where to go next

- [Qwen3-VL official repository](https://github.com/QwenLM/Qwen3-VL): perception, spatial questions and visual grounding.
- [NVIDIA Cosmos Reason2](https://github.com/nvidia-cosmos/cosmos-reason2): physical reasoning VLM.
- [NVIDIA Cosmos 3 reasoning cookbook](https://github.com/NVIDIA/cosmos/blob/main/cookbooks/cosmos3/reasoner/README.md): a newer generation that can be served separately.
- [Embodied Agents ROS 2 framework](https://github.com/automatika-robotics/embodied-agents): reference ecosystem for LLM/VLM plus robot runtimes.
- [LangGraph](https://github.com/langchain-ai/langgraph): workflow orchestration; optional research exercise, not required by this teaching baseline.

## Challenge

Try an incorrect target, stale robot state or an out-of-range action. Can the verifier stop an apparently convincing model answer? Record accepted proposals, rejected proposals, final tip error, model identity and time taken. **Model output never bypasses the action validator.**

**Boundary:** a four-role workflow is implemented; pretrained multi-agent LLM/VLM inference is opt-in and not yet tested here end to end. No real hardware or autonomous high-stakes operation is authorised.

In the browser `/lab13`, select **Wrong target** or **Stop** and run. Both produce a zero-length motion trace; the wrong target must be denied, whereas the requested stop is approved without movement. The committee also rejects a substituted goal even when its coordinates match. Inspect the report rather than interpreting a refusal as a simulator error.
