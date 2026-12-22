import unittest
from multiagent_ai.hypothesis_set_safety import example_model
from multiagent_ai.active_diagnosis import (
    Probe, example_probes, plan_safe_probe, resolve_probe_outcome
)

OBS=("answer=42","trace=partial")

class ActiveDiagnosisTests(unittest.TestCase):
    def test_selects_safe_probe_with_best_worst_case_partition(self):
        plan=plan_safe_probe(example_model(),OBS,example_probes())
        self.assertEqual(plan.status,"PROBE_AVAILABLE")
        self.assertEqual(plan.probe_name,"inspect_signed_retrieval_receipts")
        self.assertEqual(plan.worst_case_remaining,1)

    def test_excludes_probe_not_safe_in_every_compatible_world(self):
        probes=(Probe("unsafe",(
            ("independent-source-errors","a"),
            ("latent-shared-provider","b"),
            ("shared-source-version","c"),
        ),frozenset({"independent-source-errors","shared-source-version"}),0.1),)
        plan=plan_safe_probe(example_model(),OBS,probes)
        self.assertEqual(plan.status,"NO_SAFE_DISCRIMINATING_PROBE")

    def test_probe_outcome_refines_ambiguous_fault_set(self):
        probe=example_probes()[2]
        result=resolve_probe_outcome(example_model(),OBS,probe,"receipt-provider")
        self.assertEqual(result["status"],"IDENTIFIED")
        self.assertEqual(result["worlds"],("latent-shared-provider",))
        self.assertEqual(result["possible_fault_sets"],(("provider_fault",),))

    def test_unmodeled_probe_outcome_returns_unknown(self):
        result=resolve_probe_outcome(example_model(),OBS,example_probes()[2],"unexpected")
        self.assertEqual(result["status"],"UNKNOWN")

    def test_untrusted_probe_result_returns_unknown(self):
        result=resolve_probe_outcome(example_model(),OBS,example_probes()[2],"receipt-provider",trusted=False)
        self.assertEqual(result["status"],"UNKNOWN")

    def test_incomplete_model_cannot_certify_active_probe(self):
        model=example_model(complete=False)
        plan=plan_safe_probe(model,OBS,example_probes())
        self.assertEqual(plan.status,"UNKNOWN")

    def test_non_discriminating_probe_is_not_selected(self):
        model=example_model()
        ids=frozenset({"independent-source-errors","latent-shared-provider","shared-source-version"})
        probe=Probe("repeat_same_read",tuple((x,"same") for x in ids),ids,0.01)
        self.assertEqual(plan_safe_probe(model,OBS,(probe,)).status,"NO_SAFE_DISCRIMINATING_PROBE")

if __name__=="__main__": unittest.main()
