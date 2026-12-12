# VLA team research code alignment v0.1

**Status:** first executable synthetic baseline scaffold.  
**Governing scope:** [doctoral charter v1.0](doctoral-charter-fixed-v1.0.md).

## Implemented

The new `vla_team/` package provides a seeded, model-free Monte Carlo scaffold:

- controlled per-robot Bernoulli perception-error injection;
- fixed marginal error probability with a tunable exchangeable pairwise-correlation parameter;
- independent conditional detector alarms;
- coarse nominal/local/common/ambiguous alarm-pattern classification;
- diagnosis confusion metrics and unsafe-state misses;
- binary team baselines: OR alarm, majority vote and disagreement;
- conservative response labels for monitored continuation, local alarm verification, team safe-stop and restricted independent verification;
- a CLI with JSON output.

Run:

```bash
python -m vla_team.cli --episodes 10000 --robots 3 --marginal-error 0.2 --correlation 0.6 --seed 7
python -m unittest discover -s tests -p "test_vla_team_research.py" -v
```

## Statistical and safety limitations

The fault generator uses a mixture: with probability `rho`, all robots share one Bernoulli(p) draw; otherwise each robot draws independently from Bernoulli(p). This preserves each marginal error probability `p` and gives pairwise correlation `rho` for non-degenerate `p`. It is a transparent stress model, not a fitted model of real VLA errors.

"Common" means all monitored binary flags are positive; it does not prove a shared causal root. "Ambiguous" denotes a mixed multi-robot pattern. No source attribution is claimed. A single alarm nominates a member for independent verification; it does not authorize isolation. Response modes are policy labels, not actuator commands, a safety case or physical validation.

## Not implemented yet

- real VLA backbones, observation/action datasets and timestamped failure labels;
- natural/common-cause dependence estimation and matched-marginal benchmark construction;
- calibrated individual detectors and complete fair OR/majority/disagreement calibration protocols;
- formal diagnosability/identifiability analysis beyond coarse pattern classes;
- closed-loop multi-robot world dynamics and communication constraints;
- validated safe reconfiguration, runtime assurance and hardware evaluation.

This is an initial synthetic scaffold for parts of Z2–Z5. It does not complete those tasks or establish a research gap.

The existing Sentinel/IPI and visual-stigmergy modules remain separate historical projects. They are not dependencies of this package and are not represented as implementations of this dissertation. The local SAFE/VLA-Tug work remains outside this repository.
