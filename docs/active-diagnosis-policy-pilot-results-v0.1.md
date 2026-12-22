# Active-diagnosis policy pilot results v0.1

**Status:** completed synthetic Monte Carlo pilot; not a real LLM/RAG evaluation.

## Reproducibility

- Protocol: `paired_safe_active_diagnosis_policy_comparison_v1`
- 5,000 paired episodes; 1,000 episodes for each seed 101–105.
- 4–8 observationally indistinguishable worlds per episode.
- 5–9 candidate probes plus a fully safe informative anchor.
- Probe-specific outcome noise; noise can produce another modeled category or an out-of-model result.
- 1,000 episode-bootstrap replicates for mean metrics and paired policy differences; Wilson 95% intervals for proportions.
- CI workflow: [run 50933637109](https://github.com/SzymonZaw/TestD2/actions/runs/50933637109).
- Machine-readable result: [artifact active-diagnosis-benchmark, run 50933637109](https://github.com/SzymonZaw/TestD2/actions/runs/50933637109).

## Main results

| Policy | Correct unique diagnosis / task completion | Identification rate | False identification | UNKNOWN | Mean query cost | Mean remaining hypotheses or unresolved |
|---|---:|---:|---:|---:|---:|---:|
| Passive | 0.00% | 0.00% | 0.00% | 0.00% | 0.000 | 5.970 |
| Random safe | 28.46% | 30.98% | 2.52% | 1.36% | 4.360 | 2.470 |
| Cheapest safe | 18.52% | 20.96% | 2.44% | 1.64% | 1.532 | 2.667 |
| Minimax safe | 94.72% | 98.92% | 4.20% | 1.08% | 5.381 | 1.052 |
| Clairvoyant expected-success oracle | 95.46% | 98.76% | 3.30% | 1.00% | 5.176 | 1.053 |

Correct-identification Wilson 95% intervals:
- Random safe: 27.23%–29.73%.
- Cheapest safe: 17.47%–19.62%.
- Minimax safe: 94.07%–95.31%.
- Clairvoyant oracle: 94.85%–96.00%.

The mean remaining-hypotheses column conservatively counts an out-of-model observation as unresolved at the original candidate-set size. Conditional on a modeled outcome, mean remaining hypotheses were: random 2.423; cheapest 2.612; minimax 1.000; oracle 1.004; passive 5.970.

## Paired comparisons

The minimax policy's correct-identification rate exceeded:
- random safe by 66.26 percentage points (paired bootstrap 95% CI for random minus minimax: −67.60 to −64.92 pp);
- cheapest safe by 76.20 pp (95% CI: −77.36 to −75.00 pp);
- passive by 94.72 pp (95% CI: −95.32 to −94.08 pp).

The clairvoyant expected-success oracle exceeded minimax by 0.74 pp in this finite sample (paired bootstrap 95% CI: +0.38 to +1.12 pp). The oracle uses the hidden actual world and probe-noise model, so it is not deployable. It is an upper bound on expected one-step correct-identification probability over the same eligible safe-probe set.

Across the five individual seeds, minimax correct-identification rates were 94.6%, 94.7%, 95.3%, 94.3%, and 94.7%. Oracle rates were 95.5%, 95.7%, 95.7%, 95.2%, and 95.2%.

## Interpretation

1. In this generator, minimizing the worst-case remaining partition substantially outperformed random and cheapest-safe query selection on correct unique diagnosis.
2. Cheapest-safe had the lowest cost (1.532 units) but much lower correct-identification rate (18.52%). This is a visible accuracy-cost trade-off, not evidence that the cheapest policy is generally inferior in real workflows.
3. Minimax and oracle both used a query in every episode. Their mean costs were 5.381 and 5.176 units respectively. The experiment did not enforce a fixed total query budget or match policies at equal cost.
4. Minimax had a higher unconditional false-identification rate (4.20%) than random (2.52%) and cheapest (2.44%), because it identified far more cases. Conditional on making a unique diagnosis, false identification was 4.25% for minimax, 8.13% for random, 11.64% for cheapest, and 3.34% for the oracle. Both unconditional and conditional rates matter.
5. The observed unsafe-probe rate was 0 by construction: the candidate filter only permits probes whose supplied safety certificate covers every modeled world. This does not validate the safety certificates or establish real-world probe safety.
6. The oracle's slight observed advantage is consistent with its privileged knowledge. The result is a synthetic finite-sample estimate, not a proof of minimax optimality.

## What this pilot does not establish

- No live LLM, RAG retriever, source registry, or external tool was queried.
- Probe outcome models, noise probabilities, and safety certificates are synthetic.
- The generator has unique fault labels per world and a guaranteed informative safe probe; real workflows can have omitted causes, multi-fault combinations, unreliable attestations, or no safe informative query.
- Recovery execution and end-to-end task completion were not simulated; task completion here means correct unique fault identification only.
- The benchmark does not compare policies at matched query cost, matched coverage, or fixed budgets.
- These results do not confirm a research gap or novelty claim.

## Next falsification step

Extend the generator with multiple simultaneous faults, partial observability, no-informative-probe episodes, false safety certificates, correlated probe errors, adaptive multi-query sequences, and explicit cost budgets. Add matched-cost and risk-coverage curves. Then build an instrumented RAG workflow adapter and validate probe contracts against actual tool semantics before making claims about LLM-based multi-agent systems.
