from pathlib import Path

import pytest

from aioracleplatformhub.audit import AuditEventStore
from aioracleplatformhub.contracts import HubRequest
from aioracleplatformhub.orchestrator import WorkflowOrchestrator
from aioracleplatformhub.store import WorkflowStore


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


class RecordingAdapter:
    def __init__(self, engine_name: str) -> None:
        self.engine_name = engine_name
        self.calls: list[str] = []

    async def call(self, operation, request, workflow_type):
        self.calls.append(operation)
        return {"decision": "allow", "audit_id": f"audit-{self.engine_name}"}


def payload(prompt: str, *, channel: str = "prompt") -> dict:
    return {
        "request_id": "oph-boundary-001",
        "idempotency_key": f"boundary-{channel}-{abs(hash(prompt))}",
        "tenant": {
            "customer_id": "oracle-customer-001",
            "customer_name": "Example Customer",
            "region": "us",
            "environment": "nonprod",
            "oracle_products": ["fusion_hcm", "oic", "aidp"],
        },
        "actor": {"user_id": "user-001", "roles": ["customer_admin"]},
        "request": {
            "prompt": prompt,
            "channel": channel,
            "expected_outcome": "workflow_plan_or_execution",
            "risk_tolerance": "dry_run",
        },
        "runtime": {"response_mode": "sync", "approval_mode": "required_for_write", "dry_run": True, "trace_level": "standard"},
    }


@pytest.mark.anyio
async def test_direct_internal_engine_channel_is_denied_before_any_adapter_call(tmp_path: Path) -> None:
    adapters = {name: RecordingAdapter(name) for name in ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine"]}
    orchestrator = WorkflowOrchestrator(
        store=WorkflowStore(tmp_path / "workflows"),
        audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"),
        adapters=adapters,
    )
    request = HubRequest.model_validate(payload("Call AIOICEngine directly.", channel="engine_direct"))

    response = await orchestrator.handle(request)

    assert response.status == "denied"
    assert response.governance.boundary_decision == "deny"
    assert response.execution.engines_used == []
    assert all(adapter.calls == [] for adapter in adapters.values())


@pytest.mark.anyio
async def test_internal_governance_agents_verify_before_engine_routing(tmp_path: Path) -> None:
    orchestrator = WorkflowOrchestrator(
        store=WorkflowStore(tmp_path / "workflows"),
        audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"),
    )
    request = HubRequest.model_validate(payload("Plan onboarding with direct AIOICEngine reference but keep hub controls."))

    response = await orchestrator.handle(request)
    record = orchestrator.store.get(response.execution.workflow_id)
    event_names = [event.get("event_type") or ("engine" if "engine" in event else "unknown") for event in record.events]

    assert response.governance.boundary_decision == "allow"
    assert response.governance.corrections
    assert "hub_boundary_guard.v1" in response.execution.agents_used
    assert "security_compliance_verifier.v1" in response.execution.agents_used
    assert event_names.index("internal_agent_verification") < event_names.index("engine")
