import unittest

from multiagent_ai.benchmark import (evaluate_episodes, generate_episodes, run_benchmark,
                                     _decode, _derive_reiter_conflicts, TRACE_KNOWN_COMPONENTS)
from multiagent_ai.baselines import (model_based_diagnose, trace_first_failure_diagnose,
                                     reiter_minimal_hitting_set_diagnose,
                                     pinpoint_request_correlation_diagnose,
                                     pinpoint_batch_diagnose, gde_select_discriminating_measurement)
from multiagent_ai.diagnosis import FaultHypothesis, Observation


class ProvenanceBenchmarkTests(unittest.TestCase):
    def test_generator_is_seed_reproducible_and_keeps_truth_separate(self):
        first = generate_episodes(episodes_per_scenario=2, seed=9)
        self.assertEqual(first, generate_episodes(episodes_per_scenario=2, seed=9))
        self.assertIn("truth_cause", first[0])
        self.assertNotIn("truth_cause", first[0]["observations"][0])

    def test_same_source_echo_is_unsupported_identification_not_exact_cause_error(self):
        report = run_benchmark(episodes_per_scenario=2, seed=17)
        naive = report["per_scenario"]["M2"]["no_provenance"]
        aware = report["per_scenario"]["M2"]["provenance_aware"]
        self.assertEqual(naive["false_attribution_rate_per_episode"], 0.0)
        self.assertEqual(naive["unsupported_identification_rate"], 1.0)
        self.assertEqual(aware["unsupported_identification_rate"], 0.0)
        self.assertEqual(aware["unknown_rate"], 1.0)
        pinpoint = report["per_scenario"]["M2"]["pinpoint_correlation"]
        self.assertEqual(pinpoint["unsupported_identification_rate"], 0.0)
        self.assertEqual(pinpoint["identification_coverage"], 0.0)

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

    def test_request_trace_bundle_is_reproducible_and_contains_no_truth_field(self):
        first = generate_episodes(episodes_per_scenario=2, seed=41)
        second = generate_episodes(episodes_per_scenario=2, seed=41)
        self.assertEqual(first, second)
        for record in first:
            self.assertTrue(record["request_traces"])
            self.assertEqual(len(record["request_traces"]), len(record["observations"]))
            for observation, trace in zip(record["observations"], record["request_traces"]):
                self.assertNotIn("truth_cause", trace)
                self.assertEqual(trace["request_id"], observation["evidence_id"])
                self.assertEqual(trace["outcome"], observation["value"])
                self.assertEqual(trace["failed"], observation["value"] != "ok")
                self.assertIn("components", trace)

    def test_reiter_conflicts_are_derived_from_observations_and_model(self):
        expected = {
            "M1": ("IDENTIFIED", ("shared_source_fault",)),
            "M3": ("IDENTIFIED", ("agent_a_transform_fault",)),
            "M4": ("AMBIGUOUS", ("communication_fault", "partial_source_fault")),
            "M5": ("AMBIGUOUS", ("agent_a_transform_fault", "shared_source_fault")),
            "M6": ("UNKNOWN", ()),
            "M7": ("IDENTIFIED", ("no_fault",)),
        }
        records = {row["scenario_id"]: row for row in generate_episodes(episodes_per_scenario=1, seed=17)}
        for scenario_id, (status, causes) in expected.items():
            observations, hypotheses = _decode(records[scenario_id])
            conflicts, components = _derive_reiter_conflicts(observations, hypotheses)
            diagnosis = reiter_minimal_hitting_set_diagnose(conflicts, components)
            self.assertEqual(diagnosis.status, status)
            self.assertEqual(set(diagnosis.candidate_causes), set(causes))

    def test_pinpoint_batch_uses_only_request_spans_and_outcomes(self):
        requests = [
            {"request_id": "f1", "failed": True, "components": ["faulty", "common"]},
            {"request_id": "f2", "failed": True, "components": ["faulty", "common"]},
            {"request_id": "s1", "failed": False, "components": ["common"]},
            {"request_id": "s2", "failed": False, "components": ["common"]},
        ]
        result = pinpoint_batch_diagnose(requests, known_components=["faulty", "common"])
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.candidate_causes, ("faulty",))

    def test_pinpoint_batch_preserves_ambiguity_and_unknown_boundaries(self):
        ambiguous = pinpoint_batch_diagnose([
            {"request_id": "f1", "failed": True, "components": ["fault_a", "fault_b"]},
            {"request_id": "f2", "failed": True, "components": ["fault_a", "fault_b"]},
            {"request_id": "s1", "failed": False, "components": []},
            {"request_id": "s2", "failed": False, "components": []},
        ], known_components=["fault_a", "fault_b"])
        self.assertEqual(ambiguous.status, "AMBIGUOUS")
        unknown = pinpoint_batch_diagnose([
            {"request_id": "f1", "failed": True, "components": ["unmodeled"]},
            {"request_id": "s1", "failed": False, "components": []},
        ], known_components=["fault_a"])
        self.assertEqual(unknown.status, "UNKNOWN")

    def test_all_baselines_receive_same_episode_bundle_and_pinpoint_respects_scenario_limits(self):
        records = {row["scenario_id"]: row for row in generate_episodes(episodes_per_scenario=2, seed=17)}
        for scenario_id, status in {
            "M1": "UNKNOWN", "M2": "UNKNOWN", "M3": "IDENTIFIED", "M4": "AMBIGUOUS",
            "M5": "UNKNOWN", "M6": "UNKNOWN", "M7": "IDENTIFIED",
        }.items():
            diagnosis = pinpoint_batch_diagnose(
                records[scenario_id]["request_traces"],
                known_components=TRACE_KNOWN_COMPONENTS,
            )
            self.assertEqual(diagnosis.status, status)
        report = run_benchmark(episodes_per_scenario=2, seed=17)
        self.assertEqual(report["paired_bootstrap"]["replicates"], 2000)
        self.assertIn("per_method_intervals", report["paired_bootstrap"])
        self.assertIn("paired_differences_vs_provenance_aware", report["paired_bootstrap"])

    def test_report_contains_reproducible_paired_bootstrap(self):
        first = run_benchmark(episodes_per_scenario=3, seed=17)["paired_bootstrap"]
        second = run_benchmark(episodes_per_scenario=3, seed=17)["paired_bootstrap"]
        self.assertEqual(first, second)
        self.assertEqual(first["replicates"], 2000)
        self.assertIn("false_attribution_rate_no_provenance_minus_provenance_aware",
                      first["differences"])
        self.assertIn("pinpoint_correlation", first["per_method_intervals"])
        self.assertIn("unsupported_identification_rate", first["per_method_intervals"]["provenance_aware"])
        self.assertIn("reiter_mbd", first["paired_differences_vs_provenance_aware"])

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

    def test_gde_measurement_selection_maximizes_hypothesis_partition(self):
        hypotheses = [
            FaultHypothesis("cause_a", {"x": "bad", "y": "left", "z": "same"}),
            FaultHypothesis("cause_b", {"x": "bad", "y": "right", "z": "same"}),
            FaultHypothesis("cause_c", {"x": "bad", "y": "right", "z": "same"}),
        ]
        self.assertEqual(
            gde_select_discriminating_measurement(
                hypotheses, ["cause_a", "cause_b", "cause_c"], observed_channels=["x"]),
            "y",
        )
        self.assertIsNone(gde_select_discriminating_measurement(
            hypotheses, ["cause_a"], observed_channels=["x"]))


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
