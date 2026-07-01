from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from aioracleplatformhub.adapters import EngineAdapter, default_adapters
from aioracleplatformhub.api import app
from aioracleplatformhub.audit import AuditEventStore
from aioracleplatformhub.contracts import HubRequest, WorkflowType
from aioracleplatformhub.events import DeadLetterQueue, EventBus
from aioracleplatformhub.metrics import MetricsCollector
from aioracleplatformhub.orchestrator import WorkflowOrchestrator
from aioracleplatformhub.readiness import production_readiness_report
from aioracleplatformhub.store import WorkflowStore


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def payload(prompt: str, *, idempotency_key: str = "phase5-key", tenant_id: str = "oracle-customer-001") -> dict:
    return {
        "request_id": "oph-phase5-001",
        "idempotency_key": idempotency_key,
        "tenant": {
            "customer_id": tenant_id,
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


class FailingAdapter:
    engine_name = "AIMemoryEngine"

    async def call(self, operation: str, request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
        raise RuntimeError("memory service unavailable")


@pytest.mark.anyio
async def test_adapter_failure_is_retried_and_dead_lettered(tmp_path: Path) -> None:
    adapters: dict[str, EngineAdapter] = default_adapters()
    adapters["AIMemoryEngine"] = FailingAdapter()
    event_bus = EventBus(tmp_path / "events" / "bus.jsonl")
    dead_letters = DeadLetterQueue(tmp_path / "events" / "dead-letter.jsonl")
    orchestrator = WorkflowOrchestrator(
        store=WorkflowStore(tmp_path / "workflows"),
        audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"),
        adapters=adapters,
        event_bus=event_bus,
        dead_letter_queue=dead_letters,
        metrics=MetricsCollector(),
        max_adapter_attempts=2,
    )

    response = await orchestrator.handle(HubRequest.model_validate(payload("Create an agent workflow plan.")))

    assert response.status == "failed"
    assert response.evidence.trace_ids
    assert len([event for event in event_bus.read_all() if event["event_type"] == "engine_call_failed"]) == 2
    assert dead_letters.read_all()[0]["engine"] == "AIMemoryEngine"
    assert orchestrator.metrics.snapshot()["counters"]["requests.failed"] == 1


@pytest.mark.anyio
async def test_successful_request_emits_trace_metrics_and_event_bus(tmp_path: Path) -> None:
    event_bus = EventBus(tmp_path / "events" / "bus.jsonl")
    orchestrator = WorkflowOrchestrator(
        store=WorkflowStore(tmp_path / "workflows"),
        audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"),
        event_bus=event_bus,
        dead_letter_queue=DeadLetterQueue(tmp_path / "events" / "dead-letter.jsonl"),
        metrics=MetricsCollector(),
    )

    response = await orchestrator.handle(
        HubRequest.model_validate(payload("Automate employee onboarding across Fusion HCM and OIC."))
    )
    metrics = orchestrator.metrics.snapshot()

    assert response.status == "completed"
    assert response.evidence.trace_ids[0].startswith("trace-")
    assert metrics["counters"]["requests.completed"] == 1
    assert metrics["latency"]["count"] == 1
    assert not hasattr(orchestrator.metrics, "latencies_ms")
    assert any(event["event_type"] == "workflow_finished" for event in event_bus.read_all())


@pytest.mark.anyio
async def test_tenant_scoped_workflow_lookup_blocks_cross_tenant_access(tmp_path: Path) -> None:
    store = WorkflowStore(tmp_path / "workflows")
    orchestrator = WorkflowOrchestrator(store=store, audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"))
    response = await orchestrator.handle(
        HubRequest.model_validate(payload("Automate employee onboarding across Fusion HCM and OIC.", tenant_id="tenant-a"))
    )

    assert store.get_for_tenant(response.execution.workflow_id, "tenant-a") is not None
    assert store.get_for_tenant(response.execution.workflow_id, "tenant-b") is None


def test_readiness_report_covers_required_phase5_controls(tmp_path: Path) -> None:
    orchestrator = WorkflowOrchestrator(
        store=WorkflowStore(tmp_path / "workflows"),
        audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"),
        event_bus=EventBus(tmp_path / "events" / "bus.jsonl"),
        dead_letter_queue=DeadLetterQueue(tmp_path / "events" / "dead-letter.jsonl"),
        metrics=MetricsCollector(),
    )

    report = production_readiness_report(orchestrator)

    assert report["status"] == "ready"
    assert set(report["controls"]) >= {
        "hub_boundary",
        "security",
        "internal_agent_verification",
        "privacy",
        "audit",
        "latency",
        "failure_handling",
        "tenant_isolation",
        "rollback",
        "tool_registry",
    }
    assert report["tool_capabilities"]["tool_count"] >= 20


@pytest.mark.anyio
async def test_workflow_listing_uses_stable_cached_order(tmp_path: Path) -> None:
    store = WorkflowStore(tmp_path / "workflows")
    orchestrator = WorkflowOrchestrator(store=store, audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"))

    first = await orchestrator.handle(
        HubRequest.model_validate(payload("Automate employee onboarding across Fusion HCM and OIC.", idempotency_key="cache-1"))
    )
    second = await orchestrator.handle(
        HubRequest.model_validate(payload("Create an agent workflow plan.", idempotency_key="cache-2"))
    )

    first_listing = store.list()
    second_listing = store.list()

    assert [record.workflow_id for record in first_listing] == [second.execution.workflow_id, first.execution.workflow_id]
    assert [record.workflow_id for record in second_listing] == [record.workflow_id for record in first_listing]
    assert first_listing is not second_listing


def test_api_exposes_metrics_and_readiness() -> None:
    client = TestClient(app)

    metrics = client.get("/v1/metrics")
    readiness = client.get("/v1/readiness")

    assert metrics.status_code == 200
    assert readiness.status_code == 200
    assert readiness.json()["phase"] == "phase_7_tool_mcp_expansion"


@pytest.mark.anyio
async def test_all_default_adapters_satisfy_contract() -> None:
    request = HubRequest.model_validate(
        payload("Automate employee onboarding across Fusion HCM and OIC.", idempotency_key="adapter-contract")
    )

    for engine_name, adapter in default_adapters().items():
        result = await adapter.call("contract_test", request, WorkflowType.INTEGRATION_DRY_RUN)
        assert isinstance(result, dict)
        assert result
        if engine_name in {"AISecurityEngine", "AIRulesEngineO"}:
            assert "decision" in result
