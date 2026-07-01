from __future__ import annotations

from typing import Any

from .orchestrator import REQUIRED_ENGINES, WorkflowOrchestrator
from .tool_registry import tool_capability_summary


READINESS_CONTROLS = {
    "hub_boundary": "External requests and responses are mediated by AIOraclePlatformHub; internal engines are adapter-only.",
    "security": "Security preflight runs before write-capable engines.",
    "internal_agent_verification": "Hub-owned internal governance agents verify and correct boundary, security, and compliance posture before engine routing.",
    "privacy": "Tenant, residency, PII, and tool-output sensitivity are carried in envelopes.",
    "audit": "Workflow, engine, approval, replay, and memory decisions emit audit evidence.",
    "latency": "Request latency metrics are collected in-process for local dashboards.",
    "failure_handling": "Adapter failures are retried and routed to the dead-letter queue.",
    "tenant_isolation": "Idempotency and workflow lookup are scoped to tenant request context.",
    "rollback": "OIC dry-run and execution responses include rollback instructions.",
    "tool_registry": "MCP servers, tool namespaces, side effects, approval needs, and output classifications are registered.",
}


def production_readiness_report(orchestrator: WorkflowOrchestrator) -> dict[str, Any]:
    configured_engines = set(orchestrator.adapters)
    required_engines = {engine for engines in REQUIRED_ENGINES.values() for engine in engines}
    missing_engines = sorted(required_engines - configured_engines)
    controls = {name: {"status": "ready", "summary": summary} for name, summary in READINESS_CONTROLS.items()}
    if missing_engines:
        controls["failure_handling"] = {
            "status": "blocked",
            "summary": f"Missing adapter registrations: {', '.join(missing_engines)}.",
        }

    tool_summary = tool_capability_summary()
    if tool_summary["mcp_server_count"] == 0 or tool_summary["tool_count"] == 0:
        controls["tool_registry"] = {
            "status": "blocked",
            "summary": "No MCP servers or tools are registered.",
        }

    return {
        "status": "ready" if not missing_engines else "blocked",
        "phase": "phase_7_tool_mcp_expansion",
        "controls": controls,
        "tool_capabilities": tool_summary,
        "metrics": orchestrator.metrics.snapshot(),
        "event_counts": {
            "event_bus": len(orchestrator.event_bus.read_all()),
            "dead_letter_queue": len(orchestrator.dead_letter_queue.read_all()),
        },
    }
