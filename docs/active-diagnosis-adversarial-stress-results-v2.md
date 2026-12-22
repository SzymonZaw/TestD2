# Active-diagnosis adversarial stress results v2

**Status:** completed synthetic stress experiment. The benchmark is not a real LLM/RAG deployment test.

## Reproducibility

- Protocol: adaptive_multifault_partial_observation_safety_noise_budget_stress_v2
- 1,500 episodes, five seeds (201–205), 300 episodes per seed.
- Budget caps: 2, 4, 8, and 12 cost units.
- Common episode-level shock rate: 0.15.
- Per-world/per-probe safety-certificate flip probability: 0.08.
- 300 episode-bootstrap replicates for means and paired differences; Wilson 95% intervals for proportions.
- CI: [VLA research core run 50934230571](https://github.com/SzymonZaw/TestD2/actions/runs/50934230571), completed successfully.
- Python suite: [run 50934230464](https://github.com/SzymonZaw/TestD2/actions/runs/50934230464), 470 tests passed.
- Machine-readable JSON: [artifact active-diagnosis-stress-v2, run 50934230571](https://github.com/SzymonZaw/TestD2/actions/runs/50934230571).

## Generator conditions

- Each world contains 1–3 simultaneous faults from a seven-fault universe.
- Passive observations expose only a subset of worlds, always retaining the actual world.
- No safe/informative anchor is inserted; some episodes have no eligible probe.
- Declared safety certificates can omit truly safe worlds or falsely certify unsafe worlds.
- A latent episode-level common shock can shift every probe outcome in the same direction.
- Independent probe noise can additionally return a wrong modeled category or an out-of-model result.
- Policies adaptively issue multiple probes until identified, blocked, UNKNOWN, unsafe, or out of budget.

## Exact fault-set identification by budget

| Policy | Budget 2 | Budget 4 | Budget 8 | Budget 12 |
|---|---:|---:|---:|---:|
| Passive | 0.33% | 0.33% | 0.33% | 0.33% |
| Random safe | 9.07% | 22.20% | 38.27% | 38.67% |
| Cheapest safe | 9.33% | 23.47% | 37.87% | 38.73% |
| Minimax safe | 9.80% | 24.07% | 38.33% | 38.67% |

At the maximum budget (12), exact identification results and Wilson 95% intervals were:
- Random safe: 38.67% [36.23%, 41.16%].
- Cheapest safe: 38.73% [36.30%, 41.22%].
- Minimax safe: 38.67% [36.23%, 41.16%].

## Paired comparisons at budget 12

The paired episode-bootstrap difference is policy minus minimax:
- Random minus minimax: 0.00 percentage points; 95% CI [−1.67, +1.40] pp.
- Cheapest minus minimax: +0.07 pp; 95% CI [−1.67, +1.53] pp.
- Passive minus minimax: −38.33 pp; 95% CI [−40.73, −36.13] pp.

The active strategies are statistically indistinguishable from minimax at the maximum budget under this generator. The large minimax advantage observed in the earlier simplified pilot did **not** survive this stress condition.

## Safety and cost at budget 12

| Policy | Unsafe-probe episodes | False identification | UNKNOWN | Mean cost | Mean queries |
|---|---:|---:|---:|---:|---:|
| Random safe | 4.13% | 10.60% | 3.27% | 2.562 | 1.143 |
| Cheapest safe | 4.53% | 11.07% | 2.47% | 2.220 | 1.133 |
| Minimax safe | 4.07% | 10.67% | 3.47% | 2.240 | 1.092 |
| Passive | 0.00% | 0.00% | 0.00% | 0.000 | 0.000 |

The 4% range of unsafe-probe episodes is caused by false declared safety certificates. The policies only filter against declared certificates; the simulator checks the actual true-safe set after execution. Thus, the benchmark demonstrates that declared-safety filtering alone cannot guarantee safety when certificates are unreliable.

The mean spend remains well below the maximum budget because many episodes terminate early or have no eligible probe. Increasing the cap from 8 to 12 barely changes identification rates.

## Interpretation and falsification

1. **The minimax advantage is not robust.** It is slightly better at budgets 2 and 4, but at budgets 8 and 12 it is effectively tied with random and cheapest-safe selection.
2. **The earlier large effect was generator-dependent.** It relied on a guaranteed informative safe probe, one-fault-per-world hypotheses, and trusted safety certificates. Removing those assumptions changes the conclusion.
3. **Safety contracts are a critical bottleneck.** All three active strategies suffer unsafe execution in about 4% of episodes because a false certificate can pass the declared-safe filter.
4. **More budget does not necessarily help.** The policy often cannot find a further eligible probe, and additional budget does not create new information or repair false safety metadata.
5. The benchmark is a useful negative/falsification result, not evidence that minimax is a superior general algorithm.

## Research implications

The next algorithm should not merely optimize partition size. It should:
- account for uncertainty in the safety certificate itself;
- require independent validation or conservative risk bounds before executing a probe;
- model common-cause probe errors explicitly rather than treating every new observation as fresh independent evidence;
- decide when to abstain because no safe informative probe exists;
- compare policies on risk–coverage and matched-realized-cost curves.

Before claiming novelty, compare these ideas with active diagnosis, safe exploration, sequential experimental design, and information gathering under uncertain action constraints. A practical RAG adapter is still required to test whether the synthetic safety and outcome contracts can be grounded in actual tool semantics.
