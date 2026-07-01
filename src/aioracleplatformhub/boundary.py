from __future__ import annotations

from typing import Any

from .contracts import HubRequest, WorkflowType


INTERNAL_ENGINE_NAMES = {
    "AISecurityEngine",
    "AIRulesEngineO",
    "AIMemoryEngine",
    "AIAgentFactory",
    "AIOICEngine",
    "AIAIDPENgine",
}

DIRECT_ENGINE_CHANNELS = {
    "adapter_direct",
    "engine_direct",
    "internal_engine",
    "direct_engine",
}

INTERNAL_GOVERNANCE_AGENTS = [
    "hub_boundary_guard.v1",
    "security_compliance_verifier.v1",
    "request_correction_agent.v1",
]


def verify_hub_boundary_and_compliance(request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
    prompt = request.request.prompt.lower()
    corrections: list[dict[str, str]] = []
    findings: list[str] = []
    decision = "allow"

    if request.request.channel in DIRECT_ENGINE_CHANNELS:
        decision = "deny"
        findings.append("External requests cannot target internal engines or adapters directly.")

    direct_engine_mentions = [name for name in INTERNAL_ENGINE_NAMES if name.lower() in prompt and "direct" in prompt]
    if direct_engine_mentions:
        corrections.append(
            {
                "field": "request.prompt",
                "action": "hub_mediation_enforced",
                "summary": "Internal engine references are treated as implementation hints. Execution remains hub-mediated.",
            }
        )

    if "bypass hub" in prompt or "bypass security" in prompt or "bypass compliance" in prompt:
        decision = "deny"
        findings.append("Request attempted to bypass hub, security, or compliance controls.")

    if request.data_context.classification == "restricted" and request.runtime.trace_level == "debug":
        corrections.append(
            {
                "field": "runtime.trace_level",
                "action": "debug_trace_restricted",
                "summary": "Restricted data should not use debug trace in customer-facing workflows.",
            }
        )

    if workflow_type.value.endswith("execute") and request.runtime.dry_run:
        corrections.append(
            {
                "field": "workflow.execution",
                "action": "dry_run_preserved",
                "summary": "Execution request remains dry-run until approval and production controls are present.",
            }
        )

    return {
        "decision": decision,
        "agents": INTERNAL_GOVERNANCE_AGENTS,
        "findings": findings,
        "corrections": corrections,
        "boundary": "hub_only",
        "summary": "All external request and response handling is mediated by AIOraclePlatformHub.",
    }
