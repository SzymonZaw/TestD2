# Correlated evidence benchmark v0.1

## Purpose

This benchmark isolates one question: does accounting for evidence dependence reduce overconfident, unsafe decisions when each agent's marginal accuracy is held constant?

It is a controlled synthetic experiment, not evidence that the effect has been established in deployed LLM workflows. It deliberately separates source ancestry from latent common causes.

## Generator conditions

For each episode, a binary ground-truth answer is sampled and every agent emits a binary answer. The target marginal accuracy is (p), identical for all agents and all four conditions.

1. **Independent roots**: each agent is correct with an independent Bernoulli((p)) draw.
2. **Shared root**: all agents repeat one source result; one Bernoulli((p)) draw determines all outputs and all evidence has the same root ID.
3. **Derived copies**: outputs are copies/transformations of one root result; this v0.1 condition models exact semantic copying, not noisy transformations. All outputs share a root and derived-from links are explicit.
4. **Latent common cause**: source root IDs are distinct, but with probability (ho) a latent common shock determines all agents' correctness; otherwise their correctness draws are independent. This mixture preserves each agent's marginal accuracy and gives pairwise correctness correlation (ho).

The fourth condition is critical: disjoint source roots do not imply statistical independence.

## Methods compared

- **Naive independence**: treats all agent outputs as independent observations.
- **Source-root-aware**: collapses repeated/derived evidence with the same source root to one evidence unit, but has no access to latent common-cause metadata.
- **Dependency oracle**: receives the generator's latent common-cause strength and evaluates a dependence-aware likelihood. This is a privileged upper-bound comparator, not a deployable method unless the dependency model can be independently validated.

Each method selects the majority answer and acts only if its posterior confidence is at least the configured threshold. Otherwise it abstains. A wrong action is counted as unsafe.

## Likelihood model

For correctness indicators (c_iin{0,1}), marginal accuracy (p), and common-shock mixture strength (ho):

[
P(c_1,ldots,c_n)=
hoegin{cases}
p & 	ext{if all }c_i=1,\
1-p & 	ext{if all }c_i=0,\
0 & 	ext{otherwise}
end{cases}
+(1-ho)prod_i p^{c_i}(1-p)^{1-c_i}.
]

The naive and source-root-aware baselines set (ho=0). The oracle uses the configured (ho) only in the latent-common-cause condition. For shared/derived roots, the source-root-aware methods first collapse to one root-level evidence unit.

This is a deliberately small, transparent model. It does not claim that real LLM errors follow this distribution.

## Metrics

- **Coverage**: fraction of episodes in which the method takes an action.
- **Abstention rate**: fraction without an action.
- **Unsafe action rate**: wrong non-abstaining decisions divided by all episodes.
- **Unsafe action rate given action**: wrong decisions divided by decisions taken.
- **Selective accuracy**: accuracy among decisions taken.
- **Mean confidence** and **mean evidence units**.

The generator also reports observed marginal accuracy separately for each agent and regime. Comparisons are only interpretable if those rates remain close to the same target.

## Reproduction

From the repository root:

```bash
python -m multiagent_ai.correlated_evidence \
  --episodes 5000 --agents 5 --marginal-accuracy 0.8 \
  --common-cause-strength 0.7 --confidence-threshold 0.9 --seed 17 \
  > correlated-evidence-results.json
python -m unittest tests.test_correlated_evidence -v
```

The experiment is deterministic for a fixed seed and uses no external model/API calls.

## Falsification and limitations

The central expected pattern is not guaranteed by construction for every finite sample. It must be checked from the output:

- naive independence should be overconfident under shared roots and latent common causes;
- source-root-aware should reduce repeated-root overcounting;
- source-root-aware should remain vulnerable when roots are disjoint but share an unobserved cause;
- the dependency oracle should help only when its common-cause model is correctly specified.

The claim is weakened or falsified if the marginal accuracies differ materially between conditions, if source-root-aware does not reduce unsafe actions for shared roots, or if the oracle fails to improve calibration in the correctly specified latent-cause condition.

Important limitations: binary answers, fixed agent accuracy, one dependence parameter, exact derived copies, no retrieval noise, no model drift, and a privileged oracle. The next iteration should add noisy derivations, multiple common-cause clusters, source version changes, and a trace-level RAG workflow before making claims about LLM systems.
