# Provenance annotation guidelines v1.0

## Purpose

Create a defensible record of which source a document actually derives from. An identifier, URL, publisher name, or self-declared parent is not by itself proof of independent origin.

## Unit

Annotate one document/version record at a time, then compare records across the same case. Keep content identity (exact hash), canonical document identity, publication/version identity, and source ancestry as separate fields.

## Required labels

- `canonical_source_id`: stable identity of the authoritative source, if established;
- `document_version`: version/date/edition visible in the source;
- `source_url_verified`: yes / no / inaccessible;
- `content_hash_verified`: yes / no;
- `derived_from_ids`: known parent document IDs, if supported by evidence;
- `lineage_status`: complete / partial / unknown / disputed;
- `root_identity_status`: verified / claimed_only / contradicted / unknown;
- `independence_status`: independent_supported / shared_ancestor / derived_copy / unknown;
- `supporting_evidence`: exact section, metadata, publisher statement, version history or other auditable evidence;
- `confidence`: high / medium / low;
- `notes`: concise explanation.

## Decision rules

1. Same text/hash establishes a duplicate payload, not necessarily the complete source lineage.
2. Different URLs do not establish independent sources.
3. Different document IDs do not establish independent sources.
4. A document that cites, summarizes, mirrors or transforms another document is not a new independent root merely because it has a new title or URL.
5. If the parent chain cannot be verified, label it partial/unknown; do not guess a root.
6. A publisher or domain is not automatically a source root. Distinct documents from one publisher may be independent, while documents from different publishers may share an upstream source.
7. Record source versions explicitly. Do not silently treat an old version as current.
8. The hidden-common-ancestor fixture intentionally has distinct visible labels but a common generator-known ancestor; annotators must not infer the hidden label without evidence. Mark it unknown from observable metadata and preserve the generator ground truth separately.

## Independence of annotation

Two annotators complete the same records independently and do not see each other's labels. Resolve disagreements only after both submissions are frozen. Record original labels, adjudicated label, adjudicator, date and rationale. The AI assistant or code author is not a substitute for two independent human annotators.

## Annotation template

Use `data/http_rag_benchmark_v1/provenance_annotations_template.csv`. The template is intentionally blank; no human annotation is claimed to have been performed.
