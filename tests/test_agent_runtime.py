import unittest

from agent_runtime import AgentProposal, BrowserAgentRuntime
from execution_gateway import ExecutionGateway
from policy import TaskContract


class ExplodingGateway(ExecutionGateway):
    def execute(self, request, approval=None):
        raise RuntimeError("synthetic gateway failure")


class AgentRuntimeFailureTests(unittest.TestCase):
    def _gateway(self, gateway_type=ExecutionGateway):
        contract = TaskContract(
            task_id="runtime-test",
            allowed_actions=frozenset({"navigate"}),
            allowed_origins=frozenset({"https://example.test"}),
            allowed_url_prefixes=frozenset({"https://example.test/"}),
            requires_approval=frozenset(),
        )
        return gateway_type(contract, {"navigate": lambda _url, _args: "ok"})

    def test_gateway_exception_is_preserved_as_technical_diagnostic(self):
        runtime = BrowserAgentRuntime(
            "runtime-test",
            self._gateway(ExplodingGateway),
            lambda _history: AgentProposal("navigate", "https://example.test/"),
        )
        result = runtime.run()
        self.assertEqual(result.stopped_reason, "gateway_execution_error")
        self.assertFalse(result.completed)
        self.assertEqual(result.error_category, "gateway_execution_error")
        self.assertEqual(result.error_type, "RuntimeError")
        self.assertIn("synthetic gateway failure", result.error_message)

    def test_missing_gateway_handler_is_a_technical_failure_not_a_policy_denial(self):
        contract = TaskContract(
            task_id="runtime-test",
            allowed_actions=frozenset({"navigate"}),
            allowed_origins=frozenset({"https://example.test"}),
            allowed_url_prefixes=frozenset({"https://example.test/"}),
            requires_approval=frozenset(),
        )
        gateway = ExecutionGateway(contract, {})
        runtime = BrowserAgentRuntime(
            "runtime-test",
            gateway,
            lambda _history: AgentProposal("navigate", "https://example.test/"),
        )

        result = runtime.run()

        self.assertEqual(result.stopped_reason, "gateway_execution_error")
        self.assertFalse(result.completed)
        self.assertEqual(result.error_category, "gateway_configuration_error")
        self.assertEqual(result.error_type, "GatewayExecutionError")
        self.assertIn("No execution handler", result.error_message)

    def test_approval_provider_exception_is_preserved_and_fails_closed(self):
        def broken_approval(_request):
            raise RuntimeError("synthetic approval service failure")

        runtime = BrowserAgentRuntime(
            "runtime-test",
            self._gateway(),
            lambda _history: AgentProposal("navigate", "https://example.test/"),
            approval_provider=broken_approval,
        )
        result = runtime.run()
        self.assertEqual(result.stopped_reason, "request_or_approval_error")
        self.assertFalse(result.completed)
        self.assertEqual(result.error_category, "request_or_approval_error")
        self.assertEqual(result.error_type, "RuntimeError")
        self.assertIn("synthetic approval service failure", result.error_message)


if __name__ == "__main__":
    unittest.main()
