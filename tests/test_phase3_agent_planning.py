from pathlib import Path

import pytest

from aioracleplatformhub.audit import AuditEventStore
from aioracleplatformhub.contracts import HubRequest
from aioracleplatformhub.orchestrator import WorkflowOrchestrator
from aioracleplatformhub.store import WorkflowStore


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def payload(prompt: str, idempotency_key: str = "phase3-key") -> dict:
    return {
        "request_id": "oph-phase3-001",
        "idempotency_key": idempotency_key,
        "tenant": {
            "customer_id": "oracle-customer-001",
            "customer_name": "Example Customer",
            "region": "us",
            "environment": "nonprod",
            "oracle_products": ["fusion_hcm", "oic"],
        },
        "actor": {"user_id": "user-001", "roles": ["customer_admin"]},
        "request": {
            "prompt": prompt,
            "channel": "prompt",
            "expected_outcome": "workflow_plan_or_execution",
            "risk_tolerance": "dry_run",
        },
        "data_context": {"classification": "confidential", "contains_pii": True, "residency": "us"},
        "runtime": {
            "response_mode": "sync",
            "approval_mode": "required_for_write",
            "dry_run": True,
            "trace_level": "standard",
        },
    }


@pytest.mark.anyio
async def test_customer_prompt_produces_contextual_agent_workflow_plan(tmp_path: Path) -> None:
    store = WorkflowStore(tmp_path / "workflows")
    audit = AuditEventStore(tmp_path / "audit" / "events.jsonl")
    orchestrator = WorkflowOrchestrator(store=store, audit_store=audit)
    request = HubRequest.model_validate(payload("Automate employee onboarding across Fusion HCM and OIC."))

    response = await orchestrator.handle(request)
    body = response.response

    assert response.status == "completed"
    assert response.execution.workflow_type == "integration_dry_run"
    assert "AIMemoryEngine" in response.execution.engines_used
    assert "AIAgentFactory" in response.execution.engines_used
    assert body.memory_context[0]["title"] == "Oracle governed automation guidance"
    assert body.agent_plan is not None
    assert body.agent_plan["template_id"] == "oracle_hcm_onboarding_plan.v1"
    assert "approval_required_for_write" in body.agent_plan["risk_controls"]
    assert "Memory context used" in body.final_answer
    assert "Agent plan" in body.final_answer
    assert any(event["event_type"] == "memory_write" for event in audit.read_all())


@pytest.mark.anyio
async def test_workflow_record_contains_memory_write_event(tmp_path: Path) -> None:
    store = WorkflowStore(tmp_path / "workflows")
    audit = AuditEventStore(tmp_path / "audit" / "events.jsonl")
    orchestrator = WorkflowOrchestrator(store=store, audit_store=audit)
    request = HubRequest.model_validate(payload("Create an agent workflow plan for onboarding.", "phase3-record"))

    response = await orchestrator.handle(request)
    record = store.get(response.execution.workflow_id)

    assert record is not None
    assert any(event.get("operation") == "remember" for event in record.events)
    assert any(memory_id.startswith("memory-write-") for memory_id in response.evidence.memory_ids)
