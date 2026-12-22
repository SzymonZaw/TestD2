# Safe active diagnosis and observation refinement v0.1

**Status:** executable finite-model research prototype. Probe outcomes and safety certificates are model inputs, not learned or empirically validated guarantees.

## 1. Motivation

A passive diagnosis can leave several fault hypotheses observationally indistinguishable. Rather than guessing, the workflow may request an additional observation: verify a source version, inspect a signed retrieval receipt, or query an independently operated health endpoint. Such a query is useful only if it is safe in every currently compatible world and can split that set.

## 2. Compatible worlds

Given trusted observation (o), let

[
mathcal W(o)={winmathcal W: O(w)=o}.
]

The planner is allowed to use only this compatible set and the declared probe contract. It does not use the hidden actual world or a probability distribution over worlds.

## 3. Probe contract

A probe (q) has:
- a name and non-negative cost (c(q));
- a predicted outcome (g_q(w)) for each modeled world;
- a set (S_q) of worlds in which executing the probe is certified safe.

A probe is eligible only when

[
mathcal W(o)subseteq S_q
]

and (g_q) is defined for every compatible world. Thus a query that is unsafe in even one still-possible world is excluded. Incomplete hypothesis sets yield UNKNOWN because omitted worlds cannot be checked for probe safety.

The outcome partition is

[
Pi_q(o)={{winmathcal W(o):g_q(w)=y}:yin g_q(mathcal W(o))}.
]

A probe is discriminating if its largest partition cell is smaller than the original compatible set. The current deterministic selection rule minimizes

[
left(max_{BinPi_q(o)}|B|, c(q), operatorname{name}(q)ight)
]

lexicographically. This is a minimax worst-case criterion; it assumes no calibrated prior probabilities. It is not necessarily optimal for expected cost or information gain.

## 4. Outcome update

After executing a selected probe, the observed result must be trusted and matched against the modeled outcome map. The compatible set becomes

[
mathcal W(o,y,q)={winmathcal W(o):g_q(w)=y}.
]

An empty result set yields UNKNOWN and flags model misspecification. A single remaining fault set can yield IDENTIFIED only under the existing complete-model contract. The workflow then recomputes robust safe actions over the refined set; it must not infer that a probe result itself makes the next action safe.

## 5. Executable prototype

- `multiagent_ai/active_diagnosis.py`: safe-probe eligibility, minimax partition selection, and outcome refinement.
- `tests/test_active_diagnosis.py`: safe-vs-unsafe probes, best worst-case split, outcome refinement, unmodeled outcomes, untrusted results, incomplete models, and non-discriminating probes.
- `multiagent_ai/hypothesis_set_safety.py`: base finite hypothesis model and robust action intersection.

Run:

```bash
python -m unittest discover -s tests -p 'test_active_diagnosis.py' -v
```

The example has three worlds with the same passive trace and distinct fault hypotheses. A signed-receipt probe predicts a different result in each world and is declared safe in all three. The model then reduces the compatible set to one world after a matching trusted result.

## 6. Important limitations

1. Probe safety is stipulated by the model; this prototype does not derive it from a transition-system invariant.
2. Probe outcome maps are stipulated; no real API, RAG retrieval, source registry, or independent endpoint was queried.
3. The finite hypothesis set may omit actual failure modes. If completeness is not justified, the correct output is UNKNOWN.
4. A source or endpoint described as independent may share a provider, network, cache, credentials, or upstream data. Operational independence needs evidence.
5. The minimax criterion ignores probabilities, latency distributions, monetary cost uncertainty, and probe side effects beyond the supplied safety set.
6. No real LLM/RAG trace, human annotation, or production safety case has been evaluated.

## 7. Falsifiable next experiment

Construct paired scenarios where passive traces are identical but one safe query separates causes and another query is unsafe under one latent world. Vary incomplete probe outcome maps, stale versions, correlated endpoints, query cost, and multiple faults. Compare passive diagnosis, random safe query, cheapest safe query, minimax safe query, and oracle query selection. Measure worst-case remaining hypothesis count, identification coverage, false identification, UNKNOWN rate, query cost, and unsafe probe rate. Keep latent world labels unavailable to the planner.

The meaningful contribution, if supported, would not be “asking another agent.” It would be a formal criterion for selecting *safe, discriminating observations* under partial observability and uncertain dependence, together with guarantees and complexity bounds.
