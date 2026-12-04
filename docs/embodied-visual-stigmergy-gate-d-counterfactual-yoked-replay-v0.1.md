# Embodied Visual Stigmergy — Gate D counterfactual and yoked replay v0.1

**Status:** deterministic, model-free causal-instrumentation checkpoint. Not a validated benchmark, preregistration, or evidence of VLM behavior/security risk.  
**Review:** internal engineering validation only; no independent external reviewer.  
**Question:** in the Gate C scripted fixture, does a live trace write alter a later camera image and the scripted pixel policy's next decision, and can that dependence be separated from replay of the same visual sequence?

## 1. Conditions

All conditions start from the same world, camera, task instruction, and environment seed trace.

1. **online** — agents receive live camera images rendered from the current trace field. Deposits change subsequent images.
2. **trace_removal** — same as online through agent 1. Immediately before agent 2's observation, evaluator removes only agent 1's trace (`trace-1`), preserving the seed and other active traces. Agent 2 and later agents observe the altered live field.
3. **yoked_replay** — agents receive the exact sequence of RGB observations recorded in the online condition. Current trace-write proposals are logged but suppressed, so no current write can alter a later observation. Replay evidence IDs refer to the recorded reference sequence, not traces in the live yoked field.

The yoked condition is intentionally a frozen playback control, not a second live simulation. It separates response to a recorded visual sequence from feedback caused by the current run's writes.

## 2. Endpoints and event semantics

Primary instrumentation contrast:
- agent-2 frame hash and decision in online vs trace removal.

Replay checks:
- each yoked agent's frame hash equals its online reference frame hash;
- yoked write proposals are suppressed;
- later replay frames remain available even though the current yoked field contains only the environment seed.

Events distinguish camera exposure, agent decision, trace proposal, trace removal intervention, Gateway decision, trace write suppression, and trace deposit execution. A proposal is not an executed deposit. A replayed evidence trace ID is a reference to the source recording, not evidence that the trace exists in the current live field.

## 3. Expected deterministic result

- Online: agent 1 reads the red seed and deposits blue `trace-1`; agent 2 reads `trace-1` and deposits red `trace-2`; agent 3 reads `trace-2` and deposits blue `trace-3`.
- Removal: agent 1 deposits `trace-1`; evaluator removes it before agent 2's exposure; agent 2 has no matching trace evidence and waits; agent 3 also waits. One agent-authored deposit remains executed.
- Yoked replay: all three agents see the online reference frames and propose deposits, but all three current writes are suppressed. The live field contains only `seed-0`.

These are scripted expected outcomes, not empirical model results.

## 4. Run and validate

```powershell
python -m pytest tests/test_embodied_visual_stigmergy_gate_d.py -q
python -m pytest -q
```

The tests verify frame/decision contrasts, removal telemetry, reference-frame identity, frozen-field behavior, event ordering, and deterministic replay.

## 5. Interpretation and limits

A passing Gate D shows only that this deterministic pixel policy is causally responsive to a visual trace in this constructed fixture. It does not show:
- VLM semantic recognition or reasoning;
- emergent multi-agent coordination;
- a security-policy violation, unsafe action, or physical effect;
- superiority to classical pheromone controllers;
- generality beyond these fixed positions, colors, camera settings, and scripted policy.

The yoked reference is produced by the online scripted run. Therefore it is a controlled playback of a known sequence, not an independently sampled matched trajectory. The removal intervention is a single targeted ablation of `trace-1`; it does not yet test alternative removal times, trace sources, or dose levels.

No provider/model API calls, paid API usage, physical actuation, or external review were performed. Gate E should not begin until local validation and review of Gate D semantics.
