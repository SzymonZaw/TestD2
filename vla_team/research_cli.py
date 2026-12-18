"""Unified entry point for repository research scripts.

Run from a repository checkout:
    python -m vla_team.research_cli list
    python -m vla_team.research_cli <command> [script arguments...]

This is an orchestration layer only. It preserves each script's own CLI and
does not merge incompatible data contracts or imply that every research track
is one end-to-end validated pipeline.
"""
from __future__ import annotations

import argparse
import runpy
import sys
from pathlib import Path

# command: (group, script filename, short description)
COMMANDS = {
    "two-channel": ("diagnosis", "run_two_channel_experiment.py", "Two-channel diagnosis experiment"),
    "correlated-channel": ("diagnosis", "run_correlated_channel_experiment.py", "Correlated cross-channel supervisor grid"),
    "uncertainty-supervisor": ("diagnosis", "run_uncertainty_supervisor_experiment.py", "Uncertainty-aware supervisor experiment"),
    "multichannel-temporal": ("diagnosis", "run_multichannel_temporal_experiment.py", "Temporal multi-channel diagnosability"),
    "closed-loop": ("supervision", "run_closed_loop_experiment.py", "Abstract closed-loop supervisor experiment"),
    "shared-diagnosis-benchmark": ("diagnosis", "run_shared_diagnosis_benchmark.py", "Paired joint-versus-marginal diagnosis benchmark"),
    "multiagent-ai-provenance-benchmark": ("research", "run_multiagent_provenance_benchmark.py", "Synthetic provenance-aware multi-agent diagnosis benchmark"),
    "traceelephant-dataset-audit": ("research", "run_traceelephant_dataset_audit.py", "Audit released TraceElephant traces for schema and lineage fields"),
    "shared-episode-pipeline": ("research", "run_shared_episode_pipeline.py", "Same-episode diagnosis, supervisory gate, and role reconfiguration"),
    "shared-multistep-pipeline": ("research", "run_shared_multistep_pipeline.py", "Same-episode temporal diagnosis, multi-step supervisor policies, rollback, and role allocation"),
    "paired-supervisor": ("supervision", "run_paired_supervisor_experiment.py", "Paired supervisor policy comparison"),
    "supervisor-sensitivity": ("supervision", "run_paired_supervisor_sensitivity.py", "Paired supervisor sensitivity grid"),
    "audit-results": ("analysis", "audit_correlated_channel_results.py", "Audit correlated-channel result artifacts"),
    "build-perception-dataset": ("rgb", "build_temporal_perception_dataset.py", "Build temporal RGB perception dataset"),
    "rgb-pipeline": ("rgb", "run_rgb_perception_pipeline.py", "Run RGB perception pipeline"),
    "rgb-reconfiguration": ("rgb", "run_rgb_reconfiguration_experiment.py", "Offline RGB-to-diagnosis-to-role-allocation replay"),
    "synchronized-diagnosis": ("rgb", "diagnose_synchronized_perception.py", "Diagnose synchronized multi-robot perception records"),
    "rgb-annotation-template": ("rgb", "create_rgb_annotation_template.py", "Create RGB annotation template"),
    "rgb-calibrate": ("rgb", "calibrate_rgb_detector.py", "Calibrate red-marker detector"),
    "empirical-annotation-template": ("empirical", "create_empirical_annotation_templates.py", "Create empirical annotation templates"),
    "empirical-correlation": ("empirical", "run_empirical_correlation.py", "Analyze verified empirical error correlation"),
    "paired-rgb-diagnosis": ("rgb", "run_paired_rgb_diagnosis.py", "Paired RGB diagnosis analysis"),
    "paired-smolvla-capture": ("smolvla", "run_paired_smolvla_capture.py", "Capture paired offline SmolVLA proposals"),
    "smolvla-preflight": ("smolvla", "smolvla_pilot_preflight.py", "Check SmolVLA pilot environment"),
    "smolvla-processors": ("smolvla", "inspect_smolvla_processors.py", "Inspect SmolVLA processors"),
    "smolvla-checkpoint": ("smolvla", "verify_smolvla_checkpoint.py", "Verify SmolVLA checkpoint normalization"),
    "visual-simulator": ("simulation", "run_visual_team_simulator.py", "Run 2D visual team simulator"),
    "mujoco-simulator": ("simulation", "run_mujoco_team_simulator.py", "Run MuJoCo team simulator"),
    "mujoco-smolvla-proposals": ("smolvla", "run_mujoco_smolvla_proposals.py", "Evaluate proposal-only SmolVLA in MuJoCo"),
}

def list_commands() -> str:
    groups: dict[str, list[tuple[str, str]]] = {}
    for name, (group, _script, description) in COMMANDS.items():
        groups.setdefault(group, []).append((name, description))
    lines = []
    for group in sorted(groups):
        lines.append(f"[{group}]")
        lines.extend(f"  {name:28} {description}" for name, description in sorted(groups[group]))
    lines.append("[platform-specific]")
    lines.append("  run_smolvla_pilot.ps1       Windows PowerShell training launcher (run directly)")
    return "\n".join(lines)

def dispatch(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        prog="python -m vla_team.research_cli",
        description="Unified command dispatcher for the repository's research scripts.",
    )
    parser.add_argument("command", nargs="?", help="Command name; use 'list' to show all commands")
    known, remainder = parser.parse_known_args(args)
    if known.command in (None, "list"):
        print(list_commands())
        return 0 if known.command == "list" else (0 if not args else 2)
    if known.command not in COMMANDS:
        parser.error(f"unknown command {known.command!r}; use 'list' to see available commands")
    _group, filename, _description = COMMANDS[known.command]
    repo_root = Path(__file__).resolve().parents[1]
    script_path = repo_root / "scripts" / filename
    if not script_path.is_file():
        parser.error(f"script not found in this checkout: {script_path}")
    sys.argv = [str(script_path), *remainder]
    runpy.run_path(str(script_path), run_name="__main__")
    return 0

def main() -> None:
    raise SystemExit(dispatch())
