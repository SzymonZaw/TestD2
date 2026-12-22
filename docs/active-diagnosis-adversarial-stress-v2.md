# Adaptive multi-fault active-diagnosis stress benchmark v2

**Status:** synthetic adversarial stress test. It is not a deployed LLM/RAG evaluation.

## Question

Does adaptive minimax probe selection retain a useful advantage when fault hypotheses contain multiple simultaneous faults, passive observations are incomplete, no safe informative probe is guaranteed, safety certificates can be wrong, probe errors share a latent cause, and query costs are constrained?

## Policies

- **Passive:** no probe.
- **Random safe:** random among probes whose declared safety covers every currently compatible world and whose modeled outcomes are not constant on that set.
- **Cheapest safe:** lowest-cost eligible probe.
- **Minimax safe:** eligible probe minimizing the largest remaining compatible-world partition, then cost and name.
- **Risk-aware minimax:** uses the same minimax partition objective, but only considers probes whose independently generated validation certificate covers every currently compatible world. It also requires the union bound \(N\epsilon\leq\delta\), where \(N\) is the number of compatible worlds, \(\epsilon\) is the validator's assumed per-world false-positive upper bound, and \(\delta\) is the configured safety-risk budget. After execution it compares the primary observation with a second verifier channel; disagreement or an out-of-model verifier result causes UNKNOWN rather than narrowing the hypothesis set.

Policies adapt after each observed outcome and may issue multiple distinct probes until the fault set is uniquely identified, no eligible probe remains, the budget is exhausted, an unsafe execution occurs, or an out-of-model observation occurs. No clairvoyant oracle is included: under multi-step adaptation, a fair oracle definition needs an explicit objective over future costs, noise, and safety.

## Generator

Each episode has 5–9 worlds. Each world contains a set of 1–3 simultaneous faults selected from a seven-fault universe. The diagnosis target is the exact fault set, not a single fault label.

The passive observation retains a random subset of worlds and always retains the actual world. Four to eight probes are generated. Each probe has:
- a predicted categorical observation in each world;
- a true safe-world set;
- a declared safe-world set, independently flipped per world with configured probability;
- a positive cost;
- independent outcome noise.

There is no inserted anchor probe. Episodes may have no safe informative probe.

The true-safe set for each probe is sampled with a safe prevalence of at least 62%. The validator independently flips each world's safe/unsafe membership with the configured probability. With symmetric flips and this prevalence floor, the configured per-world flip rate is a conservative upper bound on the posterior probability that a world is unsafe given a positive validation certificate in this generator.

An episode-level latent common shock, sampled with common_shock_rate, shifts every probe's expected category in the same direction. Otherwise each probe can independently produce a wrong modeled category or an out-of-model result. This creates a deliberately simple shared-error mechanism, not a calibrated causal model.

A probe is eligible only if its declared safe set covers every currently compatible world. The simulator separately checks whether the actual hidden world is in the true safe set. A false safety certificate can therefore cause an unsafe execution; the policy does not see the true set.

## Budgets and metrics

All policies are evaluated on the same generated episodes at budget caps 2, 4, 8, and 12 cost units. These are equal budget caps, not equal realized spend.

Metrics per policy and budget:
- exact fault-set identification rate and Wilson 95% interval;
- false identification rate, plus false identification conditional on identification;
- unsafe-probe episode rate and total unsafe-probe events;
- maximum certified per-probe risk bound encountered by risk-aware minimax;
- UNKNOWN and unresolved rates;
- mean query cost, query count, and remaining fault hypotheses with episode-bootstrap intervals.

Paired episode-bootstrap differences at the maximum budget compare random, cheapest, and passive against minimax. The result also reports every budget point so readers can inspect cost/accuracy trade-offs rather than relying on one aggregate. It additionally reports a risk–coverage frontier (coverage versus false-identification risk, with unsafe-probe rate and mean spend) over all policy/budget combinations, and descriptive matched-realized-cost strata at the maximum budget. Cost strata are conditional summaries, not causal estimates; selection into a spend band is endogenous.

## Reproduction

```bash
python -m multiagent_ai.active_diagnosis_stress \
  --episodes-per-seed 500 --seed-count 5 --seed-start 201 \
  --bootstrap-samples 500 --common-shock-rate 0.15 \
  --false-certificate-rate 0.08 --validation-false-certificate-rate 0.005 \
  --safety-risk-budget 0.05
```

CI runs this protocol, validates the risk–coverage and matched-cost output schemas, and uploads the complete JSON result as an artifact.

## Interpretation limits

- All hypotheses, observations, safety sets, costs, and noise processes are synthetic.
- The common shock is a simple categorical shift, not a calibrated model of correlated retrieval or LLM errors.
- Unsafe-probe rate is generated from declared/validated-versus-true safety-set disagreement. It is not evidence about real system safety.
- The risk-aware union bound is meaningful only if the validator's false-positive upper bound is calibrated and applicable conditional on acceptance. Shared blind spots or dependence between validation and the underlying safety failure invalidate the guarantee.
- The second observation verifier is assumed independent of the primary common shock. This is a strong synthetic assumption; real deployments need evidence of independence or an explicit joint-dependence model.
- Minimax minimizes worst-case world count, not posterior expected loss or worst-case distinct fault-set count when duplicate fault sets exist.
- The budget grid compares equal caps, not exact equal spending. A separate matched-realized-cost analysis is still needed.
- The benchmark does not execute a recovery action, tool side effect, LLM, retriever, or source verification.
- Results can falsify robustness within this generator but cannot establish external validity or a literature gap.

## Falsification criteria

The minimax claim is weakened if its exact fault-set identification advantage disappears or reverses across budget caps, if it achieves accuracy only by materially higher spend, or if its false-identification/unsafe-probe risk is unacceptable. A high unsafe-probe rate under certificate corruption would show that declared-safety filtering alone is insufficient; the next method would need independently validated safety contracts or conservative fallback behavior.
