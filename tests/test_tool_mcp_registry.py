from fastapi.testclient import TestClient

from aioracleplatformhub.api import app


client = TestClient(app)


def authorization_payload(*, dry_run: bool = True, residency: str = "us", region: str = "us") -> dict:
    return {
        "request_id": "oph-tool-auth-001",
        "idempotency_key": "oph-tool-auth-key-001",
        "tenant": {
            "customer_id": "oracle-customer-001",
            "customer_name": "Example Customer",
            "region": region,
            "environment": "nonprod",
            "oracle_products": ["fusion_hcm", "oic", "aidp", "catalog"],
        },
        "actor": {"user_id": "user-001", "roles": ["customer_admin"]},
        "request": {
            "prompt": "Execute a Fusion HCM payroll integration update with OIC.",
            "channel": "test",
            "expected_outcome": "workflow_plan_or_execution",
            "risk_tolerance": "controlled_write",
        },
        "data_context": {"classification": "confidential", "contains_pii": True, "residency": residency},
        "runtime": {"response_mode": "sync", "approval_mode": "required_for_write", "dry_run": dry_run, "trace_level": "standard"},
    }


def test_tool_registry_exposes_common_middleware_namespaces() -> None:
    response = client.get("/v1/tools")

    assert response.status_code == 200
    tools = response.json()["tools"]
    namespaces = {tool["namespace"] for tool in tools}
    assert {"hub", "security", "rules", "memory", "agent_factory", "oic", "fusion_hcm", "fusion_erp", "fusion_scm", "aidp"}.issubset(namespaces)
    assert any(tool["mcp_server_id"] for tool in tools)
    assert any(tool["approval_required"] for tool in tools)


def test_tool_search_and_detail_support_deferred_loading() -> None:
    search = client.get("/v1/tools", params={"namespace": "aidp", "q": "sql"})

    assert search.status_code == 200
    tools = search.json()["tools"]
    assert [tool["tool_id"] for tool in tools] == ["aidp.sql.read"]

    detail = client.get("/v1/tools/aidp.sql.read")
    assert detail.status_code == 200
    assert "non_readonly_sql" in detail.json()["common_error_modes"]


def test_mcp_servers_expose_common_middleware_capabilities() -> None:
    response = client.get("/v1/mcp-servers")

    assert response.status_code == 200
    servers = response.json()["servers"]
    assert any(server["server_id"] == "oracle-oic-mcp.v1" for server in servers)
    assert any("aidp" in server["namespaces"] for server in servers)
    assert all(server["auth_policy"] == "tenant_context_required" for server in servers)


def test_write_tool_authorization_blocks_execution_without_approval() -> None:
    response = client.post("/v1/tools/oic.run.execute/authorize", json=authorization_payload(dry_run=False))

    assert response.status_code == 200
    body = response.json()
    assert body["decision"] == "approval_required"
    assert body["approval_required"] is True


def test_sensitive_tool_authorization_denies_residency_mismatch() -> None:
    response = client.post("/v1/tools/aidp.sql.read/authorize", json=authorization_payload(residency="eu", region="us"))

    assert response.status_code == 200
    body = response.json()
    assert body["decision"] == "deny"
    assert any("residency" in reason for reason in body["reasons"])


def test_readiness_and_catalog_include_tool_mcp_capabilities() -> None:
    readiness = client.get("/v1/readiness").json()
    catalog = client.get("/v1/catalog").json()

    assert readiness["phase"] == "phase_7_tool_mcp_expansion"
    assert readiness["controls"]["tool_registry"]["status"] == "ready"
    assert readiness["tool_capabilities"]["mcp_server_count"] >= 6
    assert catalog["tool_capabilities"]["namespace_count"] >= 10
