from fastapi.testclient import TestClient

from aioracleplatformhub.api import app


client = TestClient(app)


def test_customer_console_is_served_from_root() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Oracle Hybrid AI Automation Platform for Fusion Applications Dashboard" in response.text
    assert "/static/app.js" in response.text
    assert "Input Channels Enabled" in response.text
    assert "Customer Test Console" in response.text
    assert "Test all input channels" in response.text
    assert "channelModal" in response.text
    assert "Sample request" in response.text
    assert "Sample response" in response.text
    assert "agentic-hints-1" in response.text
    assert "Agentic Apps" in response.text


def test_frontend_assets_reference_all_customer_facing_backend_capabilities() -> None:
    script = client.get("/static/app.js")

    assert script.status_code == 200
    frontend = script.text
    for endpoint in [
        "/health",
        "/v1/requests",
        "/v1/workflows",
        "/v1/catalog",
        "/v1/metrics",
        "/v1/readiness",
        "/v1/customers",
        "/v1/product-families",
        "/v1/fusion-applications",
        "/v1/agent-marketplace",
        "/v1/deployment-patterns",
        "/v1/template-learning",
        "/v1/control-tower",
        "/v1/tools",
        "/v1/mcp-servers",
        "/v1/fusion-agentic-apps/message-hints",
        "/v1/fusion-agentic-apps/message-hints/route",
        "/v1/documentation",
        "/v1/frontend/bootstrap",
        "/v1/frontend/operations",
    ]:
        assert endpoint in frontend


def test_frontend_menu_items_have_page_routes_and_renderers() -> None:
    page = client.get("/")
    script = client.get("/static/app.js")

    assert page.status_code == 200
    assert script.status_code == 200
    html = page.text
    frontend = script.text
    for route in [
        "dashboard",
        "fusion",
        "erp",
        "epm",
        "scm",
        "hcm",
        "cx",
        "common",
        "agentic-apps",
        "agents",
        "workflows",
        "mcp",
        "approvals",
        "observability",
        "testing",
        "documentation",
    ]:
        assert f'data-page="{route}"' in html
        assert route in frontend
    assert "setActivePage" in frontend
    assert "renderDetailPage" in frontend
    assert "window.aiOraclePlatformHub" in frontend
    assert "buildPayloadForChannel" in frontend
    assert "renderChannelTestResults" in frontend
    assert "openChannelModal" in frontend
    assert "closeChannelModal" in frontend
    assert "sampleRequestForChannel" in frontend
    assert "sampleResponseForChannel" in frontend
    assert "runChannelTest" in frontend
    assert "Test channel" in frontend
    assert "closest(\".channel-card[data-channel]\")" in frontend
    assert "dataset.testChannel" in frontend
    assert "renderDocumentation" in frontend


def test_frontend_optimized_bootstrap_and_operations_endpoints() -> None:
    bootstrap = client.get("/v1/frontend/bootstrap")
    operations = client.get("/v1/frontend/operations")

    assert bootstrap.status_code == 200
    assert operations.status_code == 200
    bootstrap_body = bootstrap.json()
    operations_body = operations.json()
    for key in [
        "health",
        "customers",
        "catalog",
        "readiness",
        "product_families",
        "fusion_applications",
        "agent_marketplace",
        "deployment_patterns",
        "mcp_servers",
        "fusion_agentic_apps",
    ]:
        assert key in bootstrap_body
    for key in ["metrics", "workflows", "control_tower", "template_learning"]:
        assert key in operations_body


def test_documentation_endpoint_and_openapi_are_populated() -> None:
    documentation = client.get("/v1/documentation")
    openapi = client.get("/openapi.json")

    assert documentation.status_code == 200
    assert openapi.status_code == 200
    docs = documentation.json()
    schema = openapi.json()
    assert docs["overview"]["title"] == "AIOraclePlatformHub Overview"
    assert len(docs["use_cases"]) >= 4
    assert len(docs["input_channels"]) == 6
    assert "request_contract" in docs
    assert "response_contract" in docs
    assert "/v1/requests" in schema["paths"]
    assert schema["info"]["description"]
    assert any(tag["name"] == "Documentation" for tag in schema["tags"])


def test_customer_console_can_submit_representative_request() -> None:
    payload = {
        "request_id": "oph-ui-channel-test-001",
        "idempotency_key": "oph-ui-channel-test-key-001",
        "tenant": {
            "customer_id": "oracle-customer-001",
            "customer_name": "Example Customer",
            "region": "us",
            "environment": "nonprod",
            "oracle_products": ["fusion_hcm", "oic"],
        },
        "actor": {"user_id": "customer-ui-user", "roles": ["customer_admin"]},
        "request": {
            "prompt": "Automate employee onboarding across Fusion HCM and OIC.",
            "channel": "oracle_application_action",
            "expected_outcome": "workflow_plan_or_execution",
            "risk_tolerance": "dry_run",
        },
        "data_context": {"classification": "confidential", "contains_pii": True, "residency": "us"},
        "runtime": {"response_mode": "sync", "approval_mode": "required_for_write", "dry_run": True, "trace_level": "standard"},
    }

    response = client.post("/v1/requests", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["execution"]["workflow_type"] == "integration_dry_run"
    assert body["response"]["next_actions"]
