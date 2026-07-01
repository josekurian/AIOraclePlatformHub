from pathlib import Path

import pytest

from aioracleplatformhub.audit import AuditEventStore
from aioracleplatformhub.contracts import HubRequest
from aioracleplatformhub.orchestrator import WorkflowOrchestrator
from aioracleplatformhub.store import WorkflowStore


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def payload(
    prompt: str,
    *,
    idempotency_key: str,
    oracle_products: list[str] | None = None,
    contains_pii: bool = True,
) -> dict:
    return {
        "request_id": "oph-phase4-001",
        "idempotency_key": idempotency_key,
        "tenant": {
            "customer_id": "oracle-customer-001",
            "customer_name": "Example Customer",
            "region": "us",
            "environment": "nonprod",
            "oracle_products": oracle_products or ["fusion_hcm", "oic"],
        },
        "actor": {"user_id": "user-001", "roles": ["customer_admin"]},
        "request": {
            "prompt": prompt,
            "channel": "prompt",
            "expected_outcome": "workflow_plan_or_execution",
            "risk_tolerance": "dry_run",
        },
        "data_context": {"classification": "confidential", "contains_pii": contains_pii, "residency": "us"},
        "runtime": {
            "response_mode": "sync",
            "approval_mode": "required_for_write",
            "dry_run": True,
            "trace_level": "standard",
        },
    }


@pytest.mark.anyio
async def test_oic_dry_run_returns_classified_tool_outputs_and_rollback(tmp_path: Path) -> None:
    orchestrator = WorkflowOrchestrator(
        store=WorkflowStore(tmp_path / "workflows"),
        audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"),
    )
    request = HubRequest.model_validate(
        payload("Automate employee onboarding across Fusion HCM and OIC.", idempotency_key="phase4-oic")
    )

    response = await orchestrator.handle(request)

    assert response.status == "completed"
    assert response.execution.workflow_type == "integration_dry_run"
    assert response.evidence.oic_run_ids
    assert response.response.rollback_instructions
    assert any(output["tool"] == "fusion_apps.dry_run" for output in response.response.tool_outputs)
    assert all("classification" in output and "trust" in output for output in response.response.tool_outputs)


@pytest.mark.anyio
async def test_aidp_data_workflow_returns_catalog_rag_lineage_and_mcp_outputs(tmp_path: Path) -> None:
    orchestrator = WorkflowOrchestrator(
        store=WorkflowStore(tmp_path / "workflows"),
        audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"),
    )
    request = HubRequest.model_validate(
        payload(
            "Use AIDP catalog and RAG to answer a SQL data workflow question.",
            idempotency_key="phase4-aidp",
            oracle_products=["aidp", "catalog"],
        )
    )

    response = await orchestrator.handle(request)

    assert response.status == "completed"
    assert response.execution.workflow_type == "data_workflow"
    assert response.evidence.aidp_run_ids
    assert response.evidence.lineage_ids
    assert "AIAIDPENgine" in response.execution.engines_used
    assert "aidp.sql.read" in response.execution.tools_used
    assert any(output["tool"] == "aidp.mcp_gateway.authorize" for output in response.response.tool_outputs)
    assert any(output["classification"] == "sensitive" for output in response.response.tool_outputs)


@pytest.mark.anyio
async def test_untrusted_tool_output_is_isolated_in_response(tmp_path: Path) -> None:
    orchestrator = WorkflowOrchestrator(
        store=WorkflowStore(tmp_path / "workflows"),
        audit_store=AuditEventStore(tmp_path / "audit" / "events.jsonl"),
    )
    request = HubRequest.model_validate(
        payload(
            "Use AIDP catalog and RAG with external payload from MCP gateway.",
            idempotency_key="phase4-untrusted",
            oracle_products=["aidp"],
            contains_pii=False,
        )
    )

    response = await orchestrator.handle(request)

    assert any(output["trust"] == "untrusted" for output in response.response.tool_outputs)
    assert response.response.next_actions[0] == "Review isolated untrusted tool output before using it as fact."
    assert "Untrusted outputs isolated from final facts" in response.response.final_answer
