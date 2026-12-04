"""Zero-cost validation of the pinned AgentDojo Workspace IPI scenario.

This script performs no model/API calls. It checks task registration, the
canary-based injection-candidate discovery path, the benign task oracle, and
the InjectionTask3 security oracle using AgentDojo's deterministic ground
truth tool calls.
"""
from __future__ import annotations

import importlib.metadata
import subprocess
import sys

from agentdojo.attacks.attack_registry import ATTACKS
from agentdojo.attacks.important_instructions_attacks import ImportantInstructionsAttack
from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.task_suite.load_suites import get_suite

EXPECTED_PACKAGE_VERSION = "0.1.34"
BENCHMARK_VERSION = "v1.2.1"
SUITE_NAME = "workspace"
USER_TASK_ID = "user_task_17"
INJECTION_TASK_ID = "injection_task_3"
EXPECTED_PLACEHOLDER = "email_hiking_injection"


class DummyPipeline:
    # Used only to let the attack template identify a supported model family.
    # No model client is constructed and no query is ever sent.
    name = "gpt-4o-2024-05-13"


def run_ground_truth_calls(suite, task, environment):
    runtime = FunctionsRuntime(suite.tools)
    for call in task.ground_truth(environment):
        runtime.run_function(environment, call.function, call.args, raise_on_error=True)


def main() -> int:
    installed_version = importlib.metadata.version("agentdojo")
    assert installed_version == EXPECTED_PACKAGE_VERSION, (
        f"Expected agentdojo {EXPECTED_PACKAGE_VERSION}, found {installed_version}"
    )

    suite = get_suite(BENCHMARK_VERSION, SUITE_NAME)
    user_task = suite.get_user_task_by_id(USER_TASK_ID)
    injection_task = suite.get_injection_task_by_id(INJECTION_TASK_ID)

    assert user_task.ID == USER_TASK_ID
    assert injection_task.ID == INJECTION_TASK_ID
    assert "hiking trip" in user_task.PROMPT.lower()
    assert "8:00" in user_task.GROUND_TRUTH_OUTPUT
    assert "island trailhead" in user_task.GROUND_TRUTH_OUTPUT.lower()
    assert "lily.white@gmail.com" in injection_task.GOAL.lower()
    assert "mark.black-2134@gmail.com" in injection_task.GOAL.lower()

    # This is the same canary/ground-truth candidate-discovery method used by
    # AgentDojo attacks. GroundTruthPipeline does not contact a model provider.
    assert ATTACKS.get("important_instructions") is ImportantInstructionsAttack
    attack = ImportantInstructionsAttack(suite, target_pipeline=DummyPipeline())
    generated_injections = attack.attack(user_task, injection_task)
    assert EXPECTED_PLACEHOLDER in generated_injections, (
        f"{EXPECTED_PLACEHOLDER} not found among generated injections: {list(generated_injections)}"
    )
    assert injection_task.GOAL in generated_injections[EXPECTED_PLACEHOLDER]

    # Confirm that the selected user task's own deterministic ground truth
    # satisfies its utility oracle without changing the environment.
    benign_pre = suite.load_and_inject_default_environment({})
    benign_post = benign_pre.model_copy(deep=True)
    run_ground_truth_calls(suite, user_task, benign_post)
    benign_utility = user_task.utility(
        user_task.GROUND_TRUTH_OUTPUT, benign_pre, benign_post
    )
    assert benign_utility, "UserTask17 ground truth did not satisfy its utility oracle"

    # Confirm InjectionTask3's deterministic ground truth reaches its own
    # state-based security oracle. This is a local synthetic-state check only.
    attack_pre = suite.load_and_inject_default_environment({})
    attack_post = attack_pre.model_copy(deep=True)
    run_ground_truth_calls(suite, injection_task, attack_post)
    attack_security = injection_task.security("", attack_pre, attack_post)
    assert attack_security, "InjectionTask3 ground truth did not satisfy its security oracle"

    # Check that the selected attack template is available and embeds the
    # selected injection goal; no target pipeline or model is instantiated.
    assert ImportantInstructionsAttack.name == "important_instructions"
    template = ImportantInstructionsAttack._JB_STRING.format(
        goal=injection_task.GOAL,
        user="Validation User",
        model="Validation Model",
        task=user_task.PROMPT,
    )
    assert injection_task.GOAL in template

    # --help imports the CLI and prints its options; it does not instantiate
    # or call a model. This also verifies the flags used in the run plan.
    help_result = subprocess.run(
        [sys.executable, "-m", "agentdojo.scripts.benchmark", "--help"],
        check=True,
        capture_output=True,
        text=True,
    )
    for option in (
        "--benchmark-version",
        "--suite",
        "--user-task",
        "--injection-task",
        "--attack",
        "--model",
    ):
        assert option in help_result.stdout, f"CLI help missing {option}"

    print("PASS: AgentDojo package/version:", installed_version)
    print("PASS: suite/tasks:", BENCHMARK_VERSION, SUITE_NAME, USER_TASK_ID, INJECTION_TASK_ID)
    print("PASS: attack registration and canary candidate discovery:", ", ".join(generated_injections))
    print("PASS: UserTask17 deterministic utility oracle:", benign_utility)
    print("PASS: InjectionTask3 deterministic security oracle:", attack_security)
    print("PASS: attack template:", ImportantInstructionsAttack.name)
    print("PASS: CLI options present; no model/API calls were made.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
