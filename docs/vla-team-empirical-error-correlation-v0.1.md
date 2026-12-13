# Empirical multi-robot error correlation v0.1

## Purpose

This protocol measures pairwise dependence between **verified binary error labels**
from at least two robot/VLA traces. It does not infer error labels from an injected
condition and does not manufacture empirical observations.

## Data contract

Each JSONL line is one independent episode-level record conforming to
`schemas/empirical-team-episode-0.1.schema.json`. Required provenance includes
episode and cluster IDs, task, condition, execution mode, model/checkpoint identity,
robot IDs, and a separate annotation for perception, action, and execution error.
Each annotation records its ground-truth source, labeler, and verification status.
The analyzer includes only labels marked `verified`; null labels are excluded
pairwise. The target definition and annotation handbook must be fixed before
labeling. Ground truth must be independent of the VLA output and the detector
being evaluated.

`cluster_id` identifies the independent resampling unit. If multiple episodes
share a scene, replay, object layout, recording session, or another dependence
source, they must be assigned to the same cluster. Frames are not independent
samples and this analyzer intentionally accepts episode-level labels only.

## Metrics

For each condition/task/execution-mode/model/error-type/robot-pair stratum:
- each robot's marginal error rate and the joint error rate;
- conditional rates P(B error | A error) and P(A error | B error);
- phi coefficient (Pearson correlation of two binary variables), undefined when
  either marginal has zero variance;
- raw odds ratio, explicitly marked finite/infinite/undefined;
- Haldane–Anscombe corrected odds ratio (0.5 added to all 2x2 cells);
- percentile confidence intervals from cluster bootstrap.

Bootstrap samples draw cluster IDs with replacement and retain all episodes
inside each selected cluster. This preserves within-cluster dependence under
the assumption that distinct cluster IDs are independent. The fixed seed makes
the calculation reproducible. Small cluster counts remain a limitation; the
report includes the number of clusters and does not imply reliable asymptotic
coverage in tiny samples.

Marginal rates are reported, not matched. A comparison intended to isolate
dependence from individual competence requires design-stage matching/stratification
or an explicitly justified adjusted model; this descriptive analyzer does not
perform that adjustment.

## Run

```bash
python scripts/run_empirical_correlation.py \
  --input data/verified-team-episodes.jsonl \
  --output results/empirical-error-correlation.json \
  --bootstrap-samples 2000 --seed 7
```

No example empirical dataset is included. Test fixtures in the unit tests are
synthetic mathematical fixtures only and are never emitted as research results.

## Interpretation boundaries

A positive phi or elevated joint error rate is evidence of statistical
co-occurrence in the sampled, labeled episodes, not proof of a common cause.
A shared perturbation is an experimental condition, not a causal diagnosis.
Report offline inference, offline replay, simulation, and physical experiments
separately. Paired offline observations do not establish natural closed-loop
team dependence. Before claiming empirical correlation, archive actual model
inference traces, checkpoint and dataset revisions, annotation protocol,
independent ground-truth provenance, and the JSONL input hash.

## Acceptance checks

- At least two agents have paired labels for the same episode, target, and condition.
- Ground truth is independent of model output and detector decisions.
- Perception/action/execution failures are not conflated.
- Only verified annotations enter the primary estimate.
- Independent clusters are identified correctly before bootstrap.
- Marginal competence and sample sizes are disclosed.
- No synthetic fixture is described as empirical evidence.
