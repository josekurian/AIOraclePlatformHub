from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from aioracleplatformhub.api import app
from aioracleplatformhub.audit import AuditEventStore
from aioracleplatformhub.contracts import HubRequest
from aioracleplatformhub.enterprise import CustomerRegistry, product_family_catalog, template_learning_summary
from aioracleplatformhub.orchestrator import WorkflowOrchestrator
from aioracleplatformhub.store import WorkflowStore


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def payload(
    prompt: str,
    *,
    idempotency_key: str = "phase6-key",
    customer_id: str = "oracle-customer-001",
    products: list[str] | None = None,
    residency: str = "us",
) -> dict:
    return {
        "request_id": "oph-phase6-001",
        "idempotency_key": idempotency_key,
        "tenant": {
            "customer_id": customer_id,
            "customer_name": "Example Customer",
            "region": "us",
            "environment": "nonprod",
            "oracle_products": products or ["fusion_hcm", "oic"],
        },
        "actor": {"user_id": "user-001", "roles": ["customer_admin"]},
        "request": {
            "prompt": prompt,
            "channel": "prompt",
            "expected_outcome": "workflow_plan_or_execution",
            "risk_tolerance": "dry_run",
        },
        "data_context": {"classification": "confidential", "contains_pii": True, "residency": residency},
        "runtime": {"response_mode": "sync", "approval_mode": "required_for_write", "dry_run": True, "trace_level": "standard"},
    }


@pytest.mark.anyio
async def test_customer_registry_denies_residency_or_product_mismatch(tmp_path: Path) -> None:
    orchestrator = WorkflowOrchestrator(store=WorkflowStore(tmp_path / "workflows"), audit_store=AuditEventStore(tmp_path / "audit.jsonl"))
    request = HubRequest.model_validate(
        payload(
            "Automate employee onboarding across Fusion HCM and OIC.",
            products=["fusion_hcm", "oic", "not_entitled_product"],
            residency="eu",
        )
    )

    response = await orchestrator.handle(request)

    assert response.status == "denied"
    assert response.execution.workflow_id == "not_created"
    assert any("Data residency" in error["message"] for error in response.errors)
    assert any("not_entitled_product" in error["message"] for error in response.errors)


@pytest.mark.anyio
async def test_template_learning_is_aggregate_only_without_customer_data(tmp_path: Path) -> None:
    store = WorkflowStore(tmp_path / "workflows")
    orchestrator = WorkflowOrchestrator(store=store, audit_store=AuditEventStore(tmp_path / "audit.jsonl"))
    request = HubRequest.model_validate(payload("Automate employee onboarding across Fusion HCM and OIC."))

    await orchestrator.handle(request)
    learning = template_learning_summary(store.list())

    assert learning["privacy_mode"] == "aggregate_only"
    assert learning["customer_data_included"] is False
    assert learning["template_usage"]["oracle_hcm_onboarding_plan.v1"] == 1
    assert "oracle-customer-001" not in str(learning)


def test_product_family_catalog_and_customer_registry() -> None:
    registry = CustomerRegistry()
    families = product_family_catalog()

    assert registry.get("oracle-customer-001") is not None
    assert any(family["family"] == "Oracle AI Data Platform" for family in families)
    assert any(family["templates"] for family in families)


def test_phase6_api_endpoints() -> None:
    client = TestClient(app)

    endpoints = [
        "/v1/customers",
        "/v1/product-families",
        "/v1/fusion-applications",
        "/v1/agent-marketplace",
        "/v1/deployment-patterns",
        "/v1/template-learning",
        "/v1/control-tower",
    ]

    for endpoint in endpoints:
        response = client.get(endpoint)
        assert response.status_code == 200

    marketplace = client.get("/v1/agent-marketplace").json()
    assert marketplace["agents"][0]["marketplace_status"] == "draft"
    fusion = client.get("/v1/fusion-applications").json()
    assert fusion["summary"]["fusion_applications"] == 6
    assert fusion["summary"]["module_areas"] == 119
