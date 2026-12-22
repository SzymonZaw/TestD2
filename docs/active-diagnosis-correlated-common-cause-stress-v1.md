# Correlated validator and verifier common-cause stress experiment v1

**Status:** factorial synthetic stress experiment. It does not execute a real LLM/RAG workflow.

## Research question

Can a provenance-aware active diagnosis policy remain safe when both (a) the safety validator and (b) the second observation channel share latent failure causes with the underlying system?

The previous risk-aware pilot assumed:
- validator false positives were independent across worlds/probes and bounded by a nominal rate;
- the second observation channel did not share the primary channel's episode-level common shock.

This experiment deliberately violates both assumptions.

## Generator

Each episode inherits the multi-fault, partially observable world and adaptive probe generator from `active_diagnosis_stress.py`.

### Shared validator blind spot

With probability `validator_common_shock_rate`, a latent episode-level validator failure occurs. During that episode, every probe's validation certificate marks every world safe, including unsafe worlds. This is intentionally severe: it represents a common blind spot, shared upstream evidence, or a systematic validator defect.

Outside the shared shock, each world's safety membership is independently flipped at the nominal validation false-certificate rate.

The nominal `risk_aware_minimax` policy still trusts only the nominal per-world rate and applies (N\epsilon\leq\delta). It does not know the shared-shock rate.

### Correlated second observation channel

The primary observation is affected by an episode-level common shock with probability `primary_common_shock_rate`. Conditional on that primary shock, the verifier shares the same corruption with probability `verifier_common_cause_rate`. If it shares the cause, it repeats the primary corrupted observation, so agreement no longer proves independent confirmation.

If it does not share the cause, the verifier produces the expected outcome subject to its own probe-specific verification noise. This models a second channel that may be independent sometimes and share a common upstream failure at other times.

## Policies

- **Minimax safe:** selects a declared-safe probe with the smallest worst-case remaining world partition.
- **Risk-aware minimax:** requires a separate validation certificate and uses the nominal independent per-world false-positive rate; it cross-checks primary and verifier observations but does not model shared causes.
- **Correlation-aware minimax:** uses the same minimax query objective but is given conservative upper bounds for the validator and verifier common-cause rates. It requires the combined bound to fit within the risk budget:
  [
  B = q_v + N(m+1)\epsilon_v
      + q_p q_{pv} + (m+1)\epsilon_{verify} \leq \delta,
  ]
  where (q_v) is the validator common-shock bound, (N) the current compatible-world count, (m) the number of already executed probes, (\epsilon_v) the nominal validator error bound, (q_p) the primary common-shock bound, (q_{pv}) the verifier coupling bound, and (\epsilon_{verify}) the current probe's verifier-noise rate.

The first term conservatively counts the shared validator blind-spot event once. The second term union-bounds residual validator errors over candidate worlds and probes. The third term bounds the joint primary/verifier common-cause event. The final term union-bounds residual verifier noise over probes.

This is a deliberately conservative synthetic gate. It is not a theorem about arbitrary adaptive systems: it is only valid if the supplied upper bounds apply to the actual deployment distribution and the event decomposition is sound.

## Factorial sweep

The CI experiment evaluates all 20 cells:
- validator common-shock rate: 0%, 1%, 3%, 5%;
- verifier coupling rate: 0%, 25%, 50%, 75%, 100%;
- primary common-shock rate: 15%;
- nominal independent validator flip rate: 0.5%;
- safety-risk budget: 5%;
- 600 paired episodes per cell (three seeds, 200 episodes each);
- cost cap: 12 units.

The sweep reports, for minimax, nominal risk-aware, and correlation-aware policies:
- exact fault-set identification;
- false identification, including conditional false-identification risk;
- unsafe-probe episode rate;
- UNKNOWN rate and identification coverage;
- mean query cost;
- observed common-shock frequencies;
- maximum combined risk envelope and episodes exceeding the configured budget;
- paired bootstrap differences between correlation-aware and nominal risk-aware policies.

## Falsification criteria

The correlation-aware policy is not useful if:
- it continues to act in cells where the supplied common-cause bounds exceed the risk budget;
- its observed unsafe-probe or false-identification rates exceed its claimed model-based envelope;
- it abstains in nearly all low-dependence cells without a meaningful reduction in unsafe actions;
- its advantage disappears under repeated seeds or under modest misspecification of the common-cause upper bounds.

## Limits

- The validator common shock is deliberately extreme and episode-wide.
- The verifier copies the primary observation under the shared-cause event; real channels may share only part of their evidence or failure process.
- The correlation-aware policy is told the true generator rates. Real systems must estimate or conservatively bound these quantities from held-out data; tool names or nominally separate models do not establish independence.
- No live retrieval, LLM inference, tool side effect, or recovery action is executed.
- Results can expose weaknesses in this generator but cannot establish a real-world guarantee or a research novelty claim.
