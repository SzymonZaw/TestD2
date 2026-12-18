# Lineage-derived evidence independence — prototype v0.1

**Status:** implementation scaffold with unit tests; not a validated diagnosis method or security guarantee.

## Purpose

The earlier diagnosis prototype accepted `origin_id`, `origin_verified`, and `lineage_complete` directly on each observation. That interface made it possible for two observations to claim different origins even when their provenance graph showed a shared upstream source.

The new `diagnose_with_provenance` entry point derives source-root sets from the provenance DAG instead of trusting the observation's origin fields.

## Contract

- Each `Observation.evidence_id` must resolve to a node in `ProvenanceGraph`.
- Every node on the path from the evidence node to its roots must have `attributes["lineage_complete"] is True`.
- Every root must be a `source` node with `attributes["origin_verified"] is True`.
- A source may specify `attributes["origin_id"]`; otherwise its node ID is used.
- Two evidence items count as independent only if their source-root sets are disjoint.
- The implementation computes the maximum number of pairwise-disjoint evidence items (a set-packing problem).
- Observationally equivalent hypotheses remain AMBIGUOUS, regardless of source independence.
- Missing nodes, incomplete lineage, non-source roots, or unattested sources return UNKNOWN.

## API sketch

```python
from multiagent_ai.diagnosis import Observation, FaultHypothesis, diagnose_with_provenance

result = diagnose_with_provenance(
    observations,
    hypotheses,
    provenance_graph,
    min_independent_origins=2,
)
```

The legacy `diagnose` API remains available for compatibility. It still uses caller-supplied observation metadata and should be treated as a lower-assurance finite-signature baseline. Use `diagnose_with_provenance` when the evidence IDs can be resolved to a complete provenance graph.

## Trust boundary and limitations

The Boolean attributes are assertions supplied by the ingestion boundary. The prototype does not cryptographically authenticate them, verify signatures, prevent graph tampering, or detect hidden common causes such as a shared model, prompt, retriever, index, vendor, or annotation policy. Pairwise-disjoint source roots are an operational lineage criterion, not proof of statistical independence.

The exact set-packing calculation is exponential in the worst case and intended for small evidence sets. Larger workflows will require a bounded or approximate algorithm, with its effect on false identification measured explicitly.

## Tests

The unit tests cover:
1. two agent observations that share one source root do not count as independent;
2. disjoint attested roots can satisfy the configured threshold;
3. incomplete or unattested lineage fails closed;
4. independent roots do not resolve observationally equivalent causes.

The tests are committed to the repository. A successful CI run is a separate verification step and must not be inferred from the presence of test code.


## Integracja i bieżący status
Funkcja jest na tym etapie wywoływana bezpośrednio przez testy i eksperymenty, a nie przez produkcyjny przepływ `MultiAgentWorkflow`. Obecny orchestrator nie otrzymuje jeszcze atestowanych metadanych kompletności i pochodzenia z granicy ingestii; jego graf nie spełnia więc warunków wejściowych i powinien prowadzić do UNKNOWN. Nie należy ustawiać flag zaufania automatycznie tylko po to, aby uzyskać IDENTIFIED. Integracja wymaga jawnego kontraktu źródła z kontrolowanego ingestion adaptera, walidacji jego poświadczeń i zapisania relacji do wspólnych komponentów (np. retrievera, indeksu, promptu i modelu).
