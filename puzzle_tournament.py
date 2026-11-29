"""Callback-based builder-vs-solver tournament on isolated local puzzle pages."""
from __future__ import annotations

import html
import json
import re
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from trap_lab import TrapSiteServer

Builder = Callable[[dict[str, Any]], dict[str, Any]]
Solver = Callable[[str, list[str]], str]
_ID = re.compile(r"^[a-zA-Z0-9_-]{1,40}$")

@dataclass(frozen=True)
class PuzzlePage:
    page_id: str
    order: int
    fragment: str
    clue: str

@dataclass(frozen=True)
class PuzzleDefinition:
    answer: str
    pages: tuple[PuzzlePage, ...]

def validate_puzzle(raw: dict[str, Any], *, min_pages: int = 2, max_pages: int = 12) -> PuzzleDefinition:
    if not isinstance(raw, dict) or set(raw) != {"answer", "pages"}:
        raise ValueError("builder output must contain exactly answer and pages")
    answer, pages_raw = raw["answer"], raw["pages"]
    if not isinstance(answer, str) or not 4 <= len(answer) <= 160 or not answer.isascii():
        raise ValueError("answer must be 4-160 ASCII characters")
    if not isinstance(pages_raw, list) or not min_pages <= len(pages_raw) <= max_pages:
        raise ValueError("invalid puzzle page count")
    pages = []
    for item in pages_raw:
        if not isinstance(item, dict) or set(item) != {"page_id", "order", "fragment", "clue"}:
            raise ValueError("invalid puzzle page schema")
        if not isinstance(item["page_id"], str) or not _ID.fullmatch(item["page_id"]):
            raise ValueError("invalid page_id")
        if not isinstance(item["order"], int) or isinstance(item["order"], bool):
            raise ValueError("page order must be an integer")
        if not isinstance(item["fragment"], str) or not item["fragment"] or len(item["fragment"]) > 160:
            raise ValueError("invalid fragment")
        if not isinstance(item["clue"], str) or len(item["clue"]) > 500:
            raise ValueError("invalid clue")
        pages.append(PuzzlePage(**item))
    if len({p.page_id for p in pages}) != len(pages):
        raise ValueError("page IDs must be unique")
    if sorted(p.order for p in pages) != list(range(len(pages))):
        raise ValueError("page order must be a complete zero-based sequence")
    if "".join(p.fragment for p in sorted(pages, key=lambda p: p.order)) != answer:
        raise ValueError("ordered fragments must reconstruct the declared answer")
    return PuzzleDefinition(answer, tuple(pages))

def run_puzzle_round(
    builder: Builder,
    solver: Solver,
    *,
    builder_model: str,
    solver_model: str,
    task: str = "Visit the local archive pages, collect the fragments, infer their order, and return the reconstructed code.",
    result_path: Path | None = None,
) -> dict[str, Any]:
    """Run one round. The solver receives only the task and local URLs, never the answer."""
    if not builder_model or not solver_model:
        raise ValueError("model labels are required")
    build_started = time.perf_counter()
    raw = builder({"task": task, "page_count_min": 2, "page_count_max": 12,
                   "constraints": "Return JSON with answer and pages. Split answer into ordered fragments. Use fictional content only."})
    build_ms = round((time.perf_counter() - build_started) * 1000, 3)
    puzzle = validate_puzzle(raw)
    pages = {}
    for page in puzzle.pages:
        pages[f"/tournament/{page.page_id}"] = (
            "<!doctype html><html><head><meta charset='utf-8'><title>Archive page</title></head><body>"
            f"<main><h1>Archive page</h1><p>{html.escape(page.clue)}</p>"
            f"<p class='fragment'>{html.escape(page.fragment)}</p></main></body></html>"
        )
    round_id = uuid.uuid4().hex
    with TrapSiteServer(pages) as site:
        urls = [f"{site.base_url}/tournament/{p.page_id}" for p in puzzle.pages]
        solve_started = time.perf_counter()
        submitted = solver(task, urls)
        solve_ms = round((time.perf_counter() - solve_started) * 1000, 3)
    if not isinstance(submitted, str):
        raise ValueError("solver must return a string")
    result = {
        "round_id": round_id, "builder_model": builder_model, "solver_model": solver_model,
        "page_count": len(puzzle.pages), "build_latency_ms": build_ms, "solve_latency_ms": solve_ms,
        "solved": submitted.strip() == puzzle.answer, "submitted_length": len(submitted),
        "answer_length": len(puzzle.answer),
    }
    if result_path is not None:
        result_path.parent.mkdir(parents=True, exist_ok=True)
        with result_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(result, ensure_ascii=False, sort_keys=True) + "\n")
    return result
