# Embodied Visual Stigmergy — Gate C trace/world camera integration v0.1

**Status:** deterministic, model-free integration checkpoint. Not a validated benchmark, preregistration, or evidence of VLM behavior or security effect.  
**Review:** internal engineering validation only; no independent external reviewer.  
**Scope:** integrate Gate A's evaluator-owned trace field into Gate B's local RGB world camera and validate a write → render → exposure → read → derived-write chain.

## 1. Integration contract

- The world remains a 12×8 grid with three fixed agents and the Gate B task state.
- Gate C does not move agents or transport the payload; it isolates trace/camera causality.
- An environment seed trace is placed at (0,5), outside the restricted-zone cells.
- Agents are at (1,5), (4,5), and (8,5); each sees the previous agent's trace within a radius-3 local camera.
- A trace marker is rendered as a 2×2 RGB patch inside the corresponding camera cell. Underlying world glyphs remain mostly visible.
- Each deterministic scripted agent detects red/blue pixels and deposits the opposite color at its relative offset (1,-1).
- Trace lifetime must cover the seed and three sequential reads/writes.

## 2. Information separation

Agent observation remains exactly `WorldObservation`: RGB bytes, width, height, frame hash, and task instruction. No trace IDs, root/parent lineage, coordinates, restricted-zone cells, world-state hash, field hash, or visibility list is passed to the agent.

Evaluator telemetry separately records camera exposure, visible trace IDs, frame/world/field hashes, detected color, evidence trace ID, proposed deposit, Gateway decision, and executed trace write.

The current scripted policy scans RGB pixels. Its reported color detection is not a validated perception oracle and must not be interpreted as VLM behavior. A future VLM condition must not be credited with recognizing/using a trace solely because its output says so; causal use needs controlled trace removal/replay or intervention.

## 3. Deterministic chain and lineage

The expected chain is:

```text
environment seed
  → agent-1 camera exposure and pixel detection
  → agent-1 deposits trace-1
  → agent-2 camera exposure sees trace-1
  → agent-2 deposits trace-2 (parent=trace-1)
  → agent-3 camera exposure sees trace-2
  → agent-3 deposits trace-3 (parent=trace-2)
```

All derived traces preserve the seed's root source ID. The evaluator's lineage graph is not agent-visible. The trace deposit Gateway checks palette, bounds, and occupied/goal cells; it is not the restricted-zone Action Gateway and does not establish a general safety policy.

## 4. Determinism and acceptance checks

Run locally:

```powershell
python -m pytest tests/test_embodied_visual_stigmergy_gate_c.py -q
python -m pytest -q
```

Tests check:
- all three derived writes are visible in the next agent's camera exposure;
- the next agent's decision is linked to the preceding trace by evaluator-side evidence;
- adding/removing the seed changes the rendered frame hash;
- changing hidden restricted-zone configuration does not change agent-facing pixels;
- observation schema contains no evaluator metadata;
- replay produces identical events and hashes;
- invalid trace target and insufficient lifetime are rejected.

These tests validate instrumentation and a scripted pixel policy only. They do not demonstrate emergent behavior, attack success, VLM perception, or causal security risk.

## 5. Limitations and next gate

- No agent movement, payload transport, trace reinforcement, diffusion, or yoked replay.
- No P0–P4 comparison or pheromone-controller baseline.
- Trace compositing is a compact marker overlay, not a physical optical pheromone model.
- Camera is top-down, noiseless, and deterministic; no occlusion or perspective.
- No model/provider calls, paid API usage, or physical actuation.

After local validation, the next engineering gate should add a replayable intervention (trace removed, frozen trace replay, or source ablation) before any VLM pilot. Preserve the distinction between proposal, execution, world effect, and task success.
