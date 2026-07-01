from __future__ import annotations

from typing import Any


def application_documentation() -> dict[str, Any]:
    return {
        "overview": {
            "title": "AIOraclePlatformHub Overview",
            "purpose": "AIOraclePlatformHub is a governed orchestration layer for Oracle customer AI automation. It accepts requests from multiple input channels, normalizes them into work orders, applies tenant/security/rules controls, routes to common middleware services, and returns evidence-backed responses.",
            "audiences": ["customer_admin", "platform_operator", "solution_architect", "integration_engineer", "security_reviewer"],
        },
        "use_cases": [
            {
                "name": "Fusion HCM onboarding automation",
                "purpose": "Plan and dry-run employee onboarding workflows across Fusion HCM and OIC.",
                "expected_workflow": "integration_dry_run",
                "products": ["fusion_hcm", "oic"],
                "success_criteria": ["completed status", "OIC dry-run evidence", "rollback instructions", "classified tool outputs"],
            },
            {
                "name": "AIDP governed data answer",
                "purpose": "Use catalog, lineage, RAG, SQL read-only, and MCP authorization to answer data questions.",
                "expected_workflow": "data_workflow",
                "products": ["aidp", "catalog"],
                "success_criteria": ["lineage evidence", "sensitive output classification", "read-only tool usage"],
            },
            {
                "name": "Controlled-write approval",
                "purpose": "Stop write-capable actions before execution and return an approval package.",
                "expected_workflow": "integration_execute",
                "products": ["fusion_hcm", "oic"],
                "success_criteria": ["approval_required status", "pending approval", "no write engine execution"],
            },
            {
                "name": "Policy denial",
                "purpose": "Deny unsafe or policy-violating requests before execution adapters run.",
                "expected_workflow": "incident_or_risk",
                "products": ["fusion_hcm"],
                "success_criteria": ["denied status", "rule/security decision", "error message", "audit event"],
            },
        ],
        "input_channels": [
            {"value": "prompt", "label": "Prompt", "purpose": "Human natural-language request from the web console or assistant."},
            {"value": "rest_api", "label": "REST API", "purpose": "System-to-system request using the HubRequest JSON envelope."},
            {"value": "event", "label": "Event", "purpose": "Queue, event-bus, or scheduled automation work item."},
            {"value": "webhook", "label": "Webhook", "purpose": "External callback normalized into the hub request contract."},
            {"value": "oracle_application_action", "label": "Oracle application action", "purpose": "Action initiated from Fusion or another Oracle application surface."},
            {"value": "mcp_entry", "label": "MCP-compatible entry", "purpose": "Request entering through an MCP gateway or tool-compatible interface."},
        ],
        "request_contract": {
            "required_sections": ["tenant", "actor", "request"],
            "optional_sections": ["data_context", "runtime", "idempotency_key"],
            "fields": {
                "tenant": "Customer, region, environment, product entitlement, and residency context.",
                "actor": "User, role, and delegation context for authorization decisions.",
                "request": "Prompt, input channel, expected outcome, and risk tolerance.",
                "data_context": "Data classification, PII flag, and residency.",
                "runtime": "Sync/async mode, approval mode, dry-run flag, and trace level.",
            },
        },
        "response_contract": {
            "statuses": ["completed", "approval_required", "denied", "failed", "conflict"],
            "sections": {
                "response": "Summary, final answer, next actions, memory context, agent plan, tool outputs, and rollback instructions.",
                "governance": "Security decision, rules decision, approvals, and policy exceptions.",
                "execution": "Workflow ID, workflow type, selected agents, assistants, tools, and engines.",
                "evidence": "Audit IDs, rule run IDs, security case IDs, memory IDs, OIC/AIDP run IDs, lineage IDs, and trace IDs.",
                "errors": "Machine-readable error messages for denial, failure, or idempotency conflict cases.",
            },
        },
        "workflow_types": [
            {"value": "answer_only", "purpose": "Governed answer without execution."},
            {"value": "agent_plan", "purpose": "Plan an agent or workflow without creating production assets."},
            {"value": "agent_create", "purpose": "Create or register an agent, gated by governance controls."},
            {"value": "integration_dry_run", "purpose": "Validate Fusion/OIC actions without committing writes."},
            {"value": "integration_execute", "purpose": "Execute write-capable integration only after approval."},
            {"value": "data_workflow", "purpose": "Run catalog, RAG, SQL read-only, lineage, or MLOps workflows."},
            {"value": "incident_or_risk", "purpose": "Route security, privacy, compliance, incident, or audit reviews."},
        ],
        "api_endpoints": [
            {"method": "GET", "path": "/health", "purpose": "Service health and version."},
            {"method": "POST", "path": "/v1/requests", "purpose": "Submit a governed customer automation request."},
            {"method": "GET", "path": "/v1/workflows", "purpose": "List workflow records."},
            {"method": "GET", "path": "/v1/workflows/{workflow_id}", "purpose": "Fetch one workflow record, optionally scoped by tenant."},
            {"method": "GET", "path": "/v1/catalog", "purpose": "Engines, adapter registry, agents, and tool capability summary."},
            {"method": "GET", "path": "/v1/tools", "purpose": "Search or filter governed tool definitions."},
            {"method": "POST", "path": "/v1/tools/{tool_id}/authorize", "purpose": "Authorize a tool against tenant, data, side-effect, and approval policy."},
            {"method": "GET", "path": "/v1/mcp-servers", "purpose": "List MCP server metadata and namespaces."},
            {"method": "GET", "path": "/v1/frontend/bootstrap", "purpose": "Optimized frontend startup payload."},
            {"method": "GET", "path": "/v1/frontend/operations", "purpose": "Optimized frontend operational refresh payload."},
            {"method": "GET", "path": "/v1/documentation", "purpose": "Structured application and API documentation."},
        ],
        "testing": {
            "frontend": "Use API Test Console and Test all input channels.",
            "automated": "Run python3 -m pytest for mock, governance, frontend, tool/MCP, and workflow tests.",
            "safe_defaults": "Use dry_run=true and risk_tolerance=dry_run for customer demos.",
        },
    }
