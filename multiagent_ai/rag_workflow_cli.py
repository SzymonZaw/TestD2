"""Run a small, deterministic instrumented RAG example and emit JSON."""
from __future__ import annotations

import json

from .rag_workflow import InstrumentedRAGWorkflow, SourceDocument


def main() -> None:
    docs = [
        SourceDocument("handbook", "v1", "The retention period is 30 days. "
                       "Exports are available in JSON format.", "publisher-A"),
        SourceDocument("release-notes", "latest", "The retention period is 14 days. "
                       "Exports are available in CSV format.", "publisher-B"),
    ]
    result = InstrumentedRAGWorkflow().run(
        "What is the retention period and export format?", docs,
        fault="derived_copy")
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
