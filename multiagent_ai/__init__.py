"""Experimental multi-agent LLM research infrastructure (provider calls are opt-in)."""
from .contracts import AgentMessage, AgentResponse, Diagnosis, PolicyDecision, ProvenanceNode\nfrom .diagnosis import FaultHypothesis, Observation, diagnose
from .providers import ProviderConfig, build_provider
from .safety import SafetySupervisor
from .trace import HashChainedJSONLTrace

__all__ = [
    "AgentMessage", "AgentResponse", "Diagnosis", "PolicyDecision",
    "ProvenanceNode", "ProviderConfig", "build_provider",\n    "FaultHypothesis", "Observation", "diagnose",
    "SafetySupervisor", "HashChainedJSONLTrace",
]
