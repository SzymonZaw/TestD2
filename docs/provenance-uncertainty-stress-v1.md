# Adversarial provenance uncertainty stress benchmark v1

## Purpose
Test whether ancestry-root deduplication remains reliable when the provenance graph is incomplete, contains false root identities, or hides a common ancestor. This is a synthetic falsification experiment, not a live RAG evaluation.

## Design
- Four conditions: missing lineage edge, false root identity, hidden shared ancestor, and mixed missing/false metadata.
- Three policies: provenance-blind record voting; visible-root deduplication; conservative policy that returns UNKNOWN if any lineage is missing or unverified.
- Each episode contains two correct source-origin records and one erroneous source-origin record amplified into four copies. The same episode is evaluated by all policies (paired design).
- Hidden answer labels and true source ancestry are not exposed to the policy functions.
- The hidden-common-ancestor condition gives two distinct visible source roots a silent common upstream cause that flips both answers; it is deliberately unmarked in observable metadata and tests an information limit, not a detector that can use an oracle flag.
- Wilson 95% intervals are reported for exact-answer accuracy. Coverage and false identification conditional on identification are reported separately.

## Interpretation rules fixed before execution
1. A missing parent edge is not a new independent root.
2. An unverified root label is not accepted as a trustworthy source identity.
3. Distinct visible roots do not establish statistical independence.
4. An unmarked hidden common cause is not identifiable from the visible provenance graph alone; no policy may claim to detect it without additional evidence.
5. UNKNOWN/abstention must be reported with coverage; zero errors at zero coverage is not success.

## Limitations
All documents, errors and lineage are generated synthetically. Explicit missing/unverified flags make conservative abstention possible in two conditions; silent real-world provenance corruption may not provide such flags. The experiment measures answer selection only, not fault attribution, safety certification, or recovery. It does not establish a research gap or real-world effectiveness.
