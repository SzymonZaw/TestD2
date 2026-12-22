# Live multi-agent RAG with provenance v1

## What this implements
A provider-backed, three-role RAG workflow:
1. **Researcher** extracts claims and cites exact retrieved chunk IDs.
2. **Verifier** checks claims against those chunks and returns only supported claims.
3. **Coordinator** answers from verifier-approved claims and must cite approved chunk IDs.

The workflow records document IDs and versions, content hashes, exact chunk spans, retrieval ranks, agent request IDs, model/provider identifiers, usage, claim ancestry and final citations in a provenance DAG. It fails closed: incomplete/unattested lineage under the conservative policy, unsupported claims, verifier uncertainty, or invalid final citations produce UNKNOWN/abstention.

## Provider configuration
No API key is stored in the repository. Set these environment variables in the local shell or secret manager:

```bash
export RAG_LLM_BASE_URL="https://api.openai.com/v1"
# Adapter reads OPENAI_API_KEY automatically if RAG_LLM_API_KEY is not set.
# No need to rename your existing OPENAI_API_KEY.
# Optional override; defaults to gpt-6.2-sol
# $env:RAG_LLM_MODEL = "gpt-6.2-sol"  # PowerShell
export RAG_LLM_TIMEOUT="90"
export RAG_LLM_API_MODE="responses"
```

For OpenAI, the adapter accepts your existing `OPENAI_API_KEY` automatically. The default model is `gpt-6.2-sol`, following OpenAI's current recommendation for most API workflows; set `RAG_LLM_MODEL` only if you want to override it and have access to that model. If both variables are present, `RAG_LLM_API_KEY` takes precedence. The other provider keys (`ANTHROPIC_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY`) are not selected automatically by this OpenAI client; provider-specific API adapters and configuration are required before using them. The default is the current OpenAI `POST /v1/responses` contract. For providers exposing only the older compatible interface, set `RAG_LLM_API_MODE="chat_completions"` to use `POST /v1/chat/completions`. Both modes use the Python standard library. The endpoint must use HTTPS, except localhost for local inference servers. The actual provider/model name and request IDs are stored in traces; the key is never written to logs. Provider/model compatibility and retention policies must be checked before using sensitive corpora.

## Case file format
One JSON object per line. Example:

```json
{
  "case_id": "retention-001",
  "question": "What is the retention period?",
  "gold_answer": "Retention is 30 days.",
  "gold_keywords": ["30 days"],
  "documents": [
    {
      "document_id": "policy-handbook",
      "version": "2026-10",
      "text": "The service retains records for 30 days.",
      "origin_id": "publisher-A",
      "lineage_complete": true,
      "root_attested": true
    }
  ]
}
```

The `gold_answer` and `gold_keywords` fields are used only by the offline evaluator and are never included in model prompts. Keep the case file and outputs access-controlled if they contain private data.

## Run
```bash
python -m unittest discover -s tests -p 'test_live_rag.py' -v
python -m multiagent_ai.live_rag --cases data/http_rag_benchmark_v1/cases.jsonl --repetitions 5 --seed 20261222 --output results/live-rag-experiment.json
python -m multiagent_ai.analyze_live_rag --report results/live-rag-experiment.json --output results/live-rag-analysis.json
```

The experiment runs each case under three policies using the same model configuration:
- `provenance_blind`: counts every retrieved chunk;
- `visible_root_dedup`: retains one chunk per visible origin ID; unknown roots are collapsed together, not treated as distinct;
- `conservative_unknown`: abstains before any LLM call if any retrieved chunk has incomplete or unattested provenance.

Each answered episode uses three model calls. This is a paired policy comparison, but not a randomized model comparison. Calls across the three roles use the same configured model/provider and are **not independent evidence**. The Responses API path does not force a sampling temperature; the optional Chat Completions path requests temperature zero. Provider determinism is not guaranteed.

## Experimental controls and reporting
- Freeze and hash the corpus, case file, prompt version, model identifier and provider endpoint.
- Keep gold answers/keywords offline and blinded from the agents.
- Use identical cases and model configuration across policies; record call count, token usage, latency, coverage, exact match, keyword recall, abstention and citation validity.
- Use multiple model seeds/replicates where the provider supports them; preserve raw response text and request IDs in a protected trace archive.
- Have blinded human annotators assess answer correctness and citation support; report agreement and adjudication.
- Stratify by clean, duplicate/derived evidence, stale versions, missing lineage, unverified root labels and known shared upstream causes. Hidden causes must be present in offline ground truth only, not visible metadata.
- Report paired differences with confidence intervals. Do not interpret keyword recall as semantic correctness.
- Compare against DeFA or another attribution baseline only when its official implementation, input assumptions and configuration are documented. This RAG workflow is not a reproduction of DeFA.

## Important limits
This is a working experimental harness, not a completed empirical result. No live provider calls are made by CI. The CI suite uses a mock client to test request orchestration, trace lineage and fail-closed behavior. A real run requires the user to configure a provider key and supply a frozen case file. Lexical retrieval is deliberately transparent and is not a production vector database. Source origin IDs are provenance assertions, not proof of statistical independence. Verifier and researcher calls using the same model can share systematic errors. The model's self-verification is not an independent ground-truth oracle.


## Evidence policies

- `provenance_blind`: count all retrieved records.
- `document_version_dedup`: group by document ID and version; different document IDs remain separate.
- `visible_root_dedup`: group by the visible origin label (a baseline, not a proof of independence).
- `ancestry_root_dedup`: follow explicit `derived_from_ids` parent edges in the provenance graph and merge overlapping root-ancestry components, including multi-parent derivations.
- `conservative_unknown`: abstain before model continuation when lineage is incomplete, unattested, or missing.

The ancestry policy can only recover parent links actually present in the input metadata. It cannot infer an unrecorded hidden common cause.


The CLI supports randomized per-case policy order and repeated paired runs. The benchmark file SHA-256 and seed are recorded in the report. Use `multiagent_ai.analyze_live_rag` for case-clustered bootstrap intervals; do not treat repetitions as independent cases.
