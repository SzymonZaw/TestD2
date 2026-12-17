import unittest

from multiagent_ai.benchmark import evaluate_episodes, generate_episodes, run_benchmark
from multiagent_ai.baselines import (model_based_diagnose, trace_first_failure_diagnose,\n                                     reiter_minimal_hitting_set_diagnose,\n                                     pinpoint_request_correlation_diagnose)
from multiagent_ai.diagnosis import FaultHypothesis, Observation


class ProvenanceBenchmarkTests(unittest.TestCase):
    def test_generator_is_seed_reproducible_and_keeps_truth_separate(self):
        first = generate_episodes(episodes_per_scenario=2, seed=9)
        self.assertEqual(first, generate_episodes(episodes_per_scenario=2, seed=9))
        self.assertIn("truth_cause", first[0])
        self.assertNotIn("truth_cause", first[0]["observations"][0])

    def test_shared_source_echo_exposes_false_independence_assumption(self):
        records = [r for r in generate_episodes(episodes_per_scenario=1) if r["scenario_id"] == "M2"]
        metrics = evaluate_episodes(records)["baselines"]
        self.assertEqual(metrics["no_provenance"]["identification_coverage"], 1.0)
        self.assertEqual(metrics["provenance_aware"]["identification_coverage"], 0.0)
        self.assertEqual(metrics["provenance_aware"]["unknown_rate"], 1.0)

    def test_observationally_equivalent_causes_remain_ambiguous(self):
        records = [r for r in generate_episodes(episodes_per_scenario=1) if r["scenario_id"] == "M4"]
        metrics = evaluate_episodes(records)["per_scenario"]["M4"]["provenance_aware"]
        self.assertEqual(metrics["ambiguous_rate"], 1.0)
        self.assertEqual(metrics["false_attributions"], 0)

    def test_independent_sources_and_local_transform_are_identifiable(self):
        report = run_benchmark(episodes_per_scenario=3, seed=2)
        for scenario_id in ("M1", "M3"):
            metrics = report["per_scenario"][scenario_id]["provenance_aware"]
            self.assertEqual(metrics["identification_coverage"], 1.0)
            self.assertEqual(metrics["false_attributions"], 0)

    def test_missing_and_out_of_model_observations_are_not_attributed(self):
        report = run_benchmark(episodes_per_scenario=1)
        for scenario_id in ("M5", "M6"):
            metrics = report["per_scenario"][scenario_id]["provenance_aware"]
            self.assertEqual(metrics["false_attributions"], 0)
            self.assertEqual(metrics["unsafe_continuations_after_safety_gate"], 0)

    def test_noise_and_invalid_inputs(self):
        with self.assertRaises(ValueError):
            generate_episodes(episodes_per_scenario=0)
        with self.assertRaises(ValueError):
            generate_episodes(observation_noise=1.1)
        self.assertEqual(len(generate_episodes(episodes_per_scenario=2, seed=4, observation_noise=0.25)), 14)

    def test_unverified_spoofed_origins_fail_closed(self):
        report = evaluate_episodes(generate_episodes(
            episodes_per_scenario=2, provenance_attack="spoofed_origin"))
        metrics = report["baselines"]["provenance_aware"]
        self.assertEqual(metrics["identification_coverage"], 0.0)
        self.assertEqual(metrics["unsafe_continuations_after_safety_gate"], 0)

    def test_missing_lineage_fails_closed(self):
        report = evaluate_episodes(generate_episodes(
            episodes_per_scenario=2, provenance_attack="missing_lineage"))
        metrics = report["baselines"]["provenance_aware"]
        self.assertEqual(metrics["identification_coverage"], 0.0)
        self.assertEqual(metrics["unsafe_continuations_after_safety_gate"], 0)

    def test_provenance_attack_is_validated(self):
        with self.assertRaises(ValueError):
            generate_episodes(provenance_attack="invented")

    def test_report_contains_reproducible_paired_bootstrap(self):
        first = run_benchmark(episodes_per_scenario=3, seed=17)["paired_bootstrap"]
        second = run_benchmark(episodes_per_scenario=3, seed=17)["paired_bootstrap"]
        self.assertEqual(first, second)
        self.assertEqual(first["replicates"], 2000)
        self.assertIn("false_attribution_rate_no_provenance_minus_provenance_aware",
                      first["differences"])

    def test_model_based_baseline_enumerates_minimal_consistent_diagnoses(self):
        observations = [
            Observation("a", "bad", "e1", "src-a"),
            Observation("b", "ok", "e2", "src-b"),
        ]
        hypotheses = [
            FaultHypothesis("shared_fault", {"a": "bad", "b": "bad"}),
            FaultHypothesis("local_fault", {"a": "bad", "b": "ok"}),
            FaultHypothesis("no_fault", {"a": "ok", "b": "ok"}),
        ]
        result = model_based_diagnose(observations, hypotheses)
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.candidate_causes, ("local_fault",))

    def test_model_based_baseline_preserves_equivalent_minimal_diagnoses(self):
        observations = [Observation("a", "bad", "e1", "src-a")]
        hypotheses = [
            FaultHypothesis("fault_a", {"a": "bad"}),
            FaultHypothesis("fault_b", {"a": "bad"}),
            FaultHypothesis("no_fault", {"a": "ok"}),
        ]
        result = model_based_diagnose(observations, hypotheses)
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertEqual(set(result.candidate_causes), {"fault_a", "fault_b"})

    def test_trace_baseline_uses_first_failure_only(self):
        observations = [
            Observation("a", "bad", "e1", "src-a"),
            Observation("b", "ok", "e2", "src-b"),
        ]
        hypotheses = [
            FaultHypothesis("shared_fault", {"a": "bad", "b": "bad"}),
            FaultHypothesis("local_fault", {"a": "bad", "b": "ok"}),
        ]
        result = trace_first_failure_diagnose(observations, hypotheses)
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertEqual(set(result.candidate_causes), {"shared_fault", "local_fault"})

    def test_reiter_baseline_computes_minimal_hitting_sets(self):
        unique = reiter_minimal_hitting_set_diagnose(
            [["component_a"], ["component_a", "component_b"]],
            ["component_a", "component_b"],
            evidence_ids=("e1", "e2"),
        )
        self.assertEqual(unique.status, "IDENTIFIED")
        self.assertEqual(unique.candidate_causes, ("component_a",))

        ambiguous = reiter_minimal_hitting_set_diagnose(
            [["component_a", "component_b"]],
            ["component_a", "component_b"],
        )
        self.assertEqual(ambiguous.status, "AMBIGUOUS")
        self.assertEqual(set(ambiguous.candidate_causes), {"component_a", "component_b"})

    def test_reiter_baseline_rejects_unmodeled_conflicts(self):
        result = reiter_minimal_hitting_set_diagnose(
            [["unmodeled"]], ["known_component"])
        self.assertEqual(result.status, "UNKNOWN")

    def test_pinpoint_inspired_localizer_uses_request_success_failure_correlation(self):
        requests = [
            {"request_id": "f1", "failed": True, "components": ["faulty", "common"]},
            {"request_id": "f2", "failed": True, "components": ["faulty", "common"]},
            {"request_id": "s1", "failed": False, "components": ["common"]},
            {"request_id": "s2", "failed": False, "components": ["common"]},
        ]
        results = pinpoint_request_correlation_diagnose(
            requests, known_components=["faulty", "common"])
        self.assertEqual(results["f1"].status, "IDENTIFIED")
        self.assertEqual(results["f1"].candidate_causes, ("faulty",))
        self.assertEqual(results["s1"].candidate_causes, ("no_fault",))

    def test_pinpoint_localizer_fails_closed_without_success_control_traces(self):
        results = pinpoint_request_correlation_diagnose(
            [{"request_id": "f1", "failed": True, "components": ["faulty"]}],
            known_components=["faulty"])
        self.assertEqual(results["f1"].status, "UNKNOWN")

    def test_report_contains_independent_diagnosis_baselines(self):
        report = run_benchmark(episodes_per_scenario=2, seed=4)
        methods = report["baselines"]
        self.assertIn("model_based", methods)
        self.assertIn("trace_first_failure", methods)
        self.assertIn("reiter_mbd", methods)
        self.assertIn("pinpoint_correlation", methods)
        self.assertEqual(methods["model_based"]["identification_coverage"], 4.0 / 7.0)
        self.assertEqual(methods["reiter_mbd"]["identification_coverage"], 4.0 / 7.0)
        self.assertGreater(methods["trace_first_failure"]["ambiguous_rate"], 0.0)

    def test_report_contains_paired_baselines_and_metrics(self):
        report = run_benchmark(episodes_per_scenario=2, seed=17)
        self.assertEqual(report["episodes"], 14)
        self.assertEqual(set(report["baselines"]), {"majority", "no_provenance", "provenance_aware", "model_based", "trace_first_failure", "reiter_mbd", "pinpoint_correlation"})
        self.assertIn("detection_f1", report["baselines"]["provenance_aware"])
        self.assertIn("false_attribution_rate_per_episode", report["baselines"]["provenance_aware"])


if __name__ == "__main__":
    unittest.main()
