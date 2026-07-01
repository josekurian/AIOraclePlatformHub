from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .contracts import HubRequest


SideEffect = Literal["none", "read", "dry_run", "write", "admin"]
TrustBoundary = Literal["trusted", "external", "mcp"]


class ToolDefinition(BaseModel):
    tool_id: str
    namespace: str
    display_name: str
    owned_by: str
    description: str
    use_when: str
    required_inputs: list[str] = Field(default_factory=list)
    output_classification: list[str] = Field(default_factory=list)
    side_effect: SideEffect = "read"
    approval_required: bool = False
    idempotent: bool = True
    retry_safe: bool = True
    trust_boundary: TrustBoundary = "trusted"
    mcp_server_id: str | None = None
    common_error_modes: list[str] = Field(default_factory=list)


class McpServerDefinition(BaseModel):
    server_id: str
    display_name: str
    owned_by: str
    status: Literal["available", "planned", "external"] = "available"
    transport: Literal["in_process_mock", "remote_mcp", "http_gateway"] = "in_process_mock"
    namespaces: list[str] = Field(default_factory=list)
    capabilities: list[str] = Field(default_factory=list)
    auth_policy: str = "tenant_context_required"
    output_trust: Literal["trusted", "untrusted_until_classified"] = "untrusted_until_classified"


DEFAULT_MCP_SERVERS = [
    McpServerDefinition(
        server_id="hub-governance-mcp.v1",
        display_name="Hub Governance MCP",
        owned_by="AIOraclePlatformHub",
        namespaces=["hub", "approval", "observability"],
        capabilities=["workflow routing", "approval routing", "evidence collection", "trace lookup"],
        output_trust="trusted",
    ),
    McpServerDefinition(
        server_id="oracle-security-mcp.v1",
        display_name="Oracle Security MCP",
        owned_by="AISecurityEngine",
        namespaces=["security"],
        capabilities=["request evaluation", "tool evaluation", "audit finalization"],
        output_trust="trusted",
    ),
    McpServerDefinition(
        server_id="oracle-rules-mcp.v1",
        display_name="Oracle Rules MCP",
        owned_by="AIRulesEngineO",
        namespaces=["rules"],
        capabilities=["deterministic policy evaluation", "guardrail simulation"],
        output_trust="trusted",
    ),
    McpServerDefinition(
        server_id="oracle-agent-factory-mcp.v1",
        display_name="Oracle Agent Factory MCP",
        owned_by="AIAgentFactory",
        namespaces=["agent_factory"],
        capabilities=["agent planning", "tool import", "runtime graph execution"],
    ),
    McpServerDefinition(
        server_id="oracle-oic-mcp.v1",
        display_name="Oracle Integration MCP",
        owned_by="AIOICEngine",
        namespaces=["oic", "fusion_hcm", "fusion_erp", "fusion_scm"],
        capabilities=["integration discovery", "payload validation", "Fusion read and dry-run actions"],
    ),
    McpServerDefinition(
        server_id="oracle-aidp-mcp.v1",
        display_name="Oracle AI Data Platform MCP",
        owned_by="AIAIDPENgine",
        namespaces=["aidp"],
        capabilities=["catalog search", "lineage", "RAG", "read-only SQL", "MLOps status"],
    ),
]


DEFAULT_TOOLS = [
    ToolDefinition(
        tool_id="hub.workflow.route",
        namespace="hub",
        display_name="Route workflow",
        owned_by="AIOraclePlatformHub",
        description="Classifies and routes a normalized customer work order.",
        use_when="Every request entering the hub.",
        required_inputs=["tenant", "actor", "request", "runtime"],
        output_classification=["read"],
        side_effect="none",
        mcp_server_id="hub-governance-mcp.v1",
    ),
    ToolDefinition(
        tool_id="hub.evidence.collect",
        namespace="hub",
        display_name="Collect evidence",
        owned_by="AIOraclePlatformHub",
        description="Collects trace IDs, audit IDs, run IDs, lineage IDs, and rollback evidence.",
        use_when="Before synthesizing a customer-facing response.",
        required_inputs=["workflow_id", "engine_results"],
        output_classification=["read"],
        side_effect="read",
        mcp_server_id="hub-governance-mcp.v1",
    ),
    ToolDefinition(
        tool_id="approval.route",
        namespace="approval",
        display_name="Route approval",
        owned_by="AISecurityEngine",
        description="Routes controlled-write and high-impact actions to the right approval queue.",
        use_when="A workflow is write-capable, high-impact, or configured for mandatory approval.",
        required_inputs=["workflow_id", "tenant", "actor", "risk_tolerance"],
        output_classification=["sensitive"],
        side_effect="write",
        approval_required=True,
        retry_safe=False,
        mcp_server_id="hub-governance-mcp.v1",
    ),
    ToolDefinition(
        tool_id="security.evaluate_request",
        namespace="security",
        display_name="Evaluate request",
        owned_by="AISecurityEngine",
        description="Evaluates the request for policy denial, approval requirements, and risk.",
        use_when="Before any downstream engine or tool call.",
        required_inputs=["tenant", "actor", "request", "data_context"],
        output_classification=["sensitive"],
        side_effect="read",
        mcp_server_id="oracle-security-mcp.v1",
    ),
    ToolDefinition(
        tool_id="security.evaluate_tool",
        namespace="security",
        display_name="Evaluate tool",
        owned_by="AISecurityEngine",
        description="Authorizes a candidate tool call using tenant, actor, data, and side-effect metadata.",
        use_when="Before loading or executing MCP and OpenAPI tools.",
        required_inputs=["tool_id", "tenant", "actor", "side_effect"],
        output_classification=["sensitive"],
        side_effect="read",
        mcp_server_id="oracle-security-mcp.v1",
    ),
    ToolDefinition(
        tool_id="rules.guardrails.check",
        namespace="rules",
        display_name="Check guardrails",
        owned_by="AIRulesEngineO",
        description="Applies deterministic enterprise rules and guardrails to a work order.",
        use_when="After security preflight and before execution.",
        required_inputs=["workflow_type", "tenant", "request"],
        output_classification=["read"],
        side_effect="read",
        mcp_server_id="oracle-rules-mcp.v1",
    ),
    ToolDefinition(
        tool_id="memory.retrieve_context",
        namespace="memory",
        display_name="Retrieve memory context",
        owned_by="AIMemoryEngine",
        description="Retrieves tenant-scoped semantic and procedural context.",
        use_when="A request needs prior context, templates, or customer-specific history.",
        required_inputs=["tenant", "prompt", "classification"],
        output_classification=["sensitive"],
        side_effect="read",
        mcp_server_id=None,
    ),
    ToolDefinition(
        tool_id="memory.remember",
        namespace="memory",
        display_name="Remember outcome",
        owned_by="AIMemoryEngine",
        description="Stores reusable workflow outcome summaries and planning context.",
        use_when="After a governed workflow completes.",
        required_inputs=["workflow_id", "tenant", "response_summary"],
        output_classification=["sensitive"],
        side_effect="write",
        approval_required=False,
        mcp_server_id=None,
    ),
    ToolDefinition(
        tool_id="agent_factory.agent_studio_plan",
        namespace="agent_factory",
        display_name="Agent Studio plan",
        owned_by="AIAgentFactory",
        description="Builds a governed agent, assistant, prompt package, and workflow plan.",
        use_when="The request asks for an agent, assistant, automation plan, or reusable workflow.",
        required_inputs=["workflow_type", "tenant", "request"],
        output_classification=["read"],
        side_effect="dry_run",
        mcp_server_id="oracle-agent-factory-mcp.v1",
    ),
    ToolDefinition(
        tool_id="agent_factory.authorize_mcp_tool",
        namespace="agent_factory",
        display_name="Authorize MCP tool",
        owned_by="AIAgentFactory",
        description="Checks MCP server and tool metadata before adding a tool to an agent runtime.",
        use_when="An agent plan proposes external or remote MCP tools.",
        required_inputs=["agent_id", "mcp_server_id", "tool_id"],
        output_classification=["sensitive"],
        side_effect="read",
        mcp_server_id="oracle-agent-factory-mcp.v1",
    ),
    ToolDefinition(
        tool_id="oic.integration.lookup",
        namespace="oic",
        display_name="Lookup integration",
        owned_by="AIOICEngine",
        description="Finds candidate OIC integrations, schedules, and connection metadata.",
        use_when="A workflow needs Oracle Integration Cloud routing or validation.",
        required_inputs=["tenant", "oracle_products", "prompt"],
        output_classification=["read"],
        side_effect="read",
        mcp_server_id="oracle-oic-mcp.v1",
    ),
    ToolDefinition(
        tool_id="oic.run.dry_run",
        namespace="oic",
        display_name="OIC dry run",
        owned_by="AIOICEngine",
        description="Validates an OIC action payload without committing writes.",
        use_when="Before any Fusion or OIC write execution.",
        required_inputs=["workflow_id", "payload", "tenant"],
        output_classification=["external"],
        side_effect="dry_run",
        mcp_server_id="oracle-oic-mcp.v1",
    ),
    ToolDefinition(
        tool_id="oic.run.execute",
        namespace="oic",
        display_name="OIC execute",
        owned_by="AIOICEngine",
        description="Executes an approved OIC workflow and returns rollback evidence.",
        use_when="Only after approval and idempotency checks pass.",
        required_inputs=["workflow_id", "approval_id", "payload", "idempotency_key"],
        output_classification=["write", "sensitive"],
        side_effect="write",
        approval_required=True,
        retry_safe=False,
        mcp_server_id="oracle-oic-mcp.v1",
    ),
    ToolDefinition(
        tool_id="fusion_hcm.worker.read",
        namespace="fusion_hcm",
        display_name="Read worker",
        owned_by="AIOICEngine",
        description="Reads worker profile and assignment data through governed Fusion HCM access.",
        use_when="HCM workflows need worker context.",
        required_inputs=["tenant", "worker_reference"],
        output_classification=["sensitive"],
        side_effect="read",
        mcp_server_id="oracle-oic-mcp.v1",
    ),
    ToolDefinition(
        tool_id="fusion_erp.invoice.validate",
        namespace="fusion_erp",
        display_name="Validate invoice",
        owned_by="AIOICEngine",
        description="Validates ERP invoice payloads and supplier context without posting.",
        use_when="ERP invoice automation needs preflight validation.",
        required_inputs=["tenant", "invoice_payload"],
        output_classification=["sensitive"],
        side_effect="dry_run",
        mcp_server_id="oracle-oic-mcp.v1",
    ),
    ToolDefinition(
        tool_id="fusion_scm.order.check",
        namespace="fusion_scm",
        display_name="Check order",
        owned_by="AIOICEngine",
        description="Checks SCM order and fulfillment status for automation planning.",
        use_when="SCM workflows need fulfillment state before action.",
        required_inputs=["tenant", "order_reference"],
        output_classification=["read"],
        side_effect="read",
        mcp_server_id="oracle-oic-mcp.v1",
    ),
    ToolDefinition(
        tool_id="aidp.catalog.search",
        namespace="aidp",
        display_name="Search catalog",
        owned_by="AIAIDPENgine",
        description="Searches governed AIDP catalog assets and metadata.",
        use_when="A data workflow needs dataset discovery.",
        required_inputs=["tenant", "query", "residency"],
        output_classification=["read"],
        side_effect="read",
        mcp_server_id="oracle-aidp-mcp.v1",
    ),
    ToolDefinition(
        tool_id="aidp.lineage.retrieve",
        namespace="aidp",
        display_name="Retrieve lineage",
        owned_by="AIAIDPENgine",
        description="Retrieves lineage evidence for catalog assets.",
        use_when="A response needs data provenance or impact analysis.",
        required_inputs=["asset_id", "tenant"],
        output_classification=["read"],
        side_effect="read",
        mcp_server_id="oracle-aidp-mcp.v1",
    ),
    ToolDefinition(
        tool_id="aidp.rag.query",
        namespace="aidp",
        display_name="Query governed RAG",
        owned_by="AIAIDPENgine",
        description="Retrieves grounded context through governed RAG.",
        use_when="A workflow needs a grounded data answer.",
        required_inputs=["tenant", "query", "classification"],
        output_classification=["sensitive"],
        side_effect="read",
        trust_boundary="mcp",
        mcp_server_id="oracle-aidp-mcp.v1",
    ),
    ToolDefinition(
        tool_id="aidp.sql.read",
        namespace="aidp",
        display_name="Read SQL",
        owned_by="AIAIDPENgine",
        description="Runs read-only SQL with residency and sensitivity controls.",
        use_when="A data workflow needs structured query results.",
        required_inputs=["tenant", "sql", "residency"],
        output_classification=["sensitive"],
        side_effect="read",
        mcp_server_id="oracle-aidp-mcp.v1",
        common_error_modes=["non_readonly_sql", "residency_mismatch", "missing_lineage"],
    ),
    ToolDefinition(
        tool_id="aidp.mlops.status",
        namespace="aidp",
        display_name="MLOps status",
        owned_by="AIAIDPENgine",
        description="Reads model, pipeline, and deployment health from MLOps workflows.",
        use_when="A customer asks for model or pipeline operational status.",
        required_inputs=["tenant", "model_or_pipeline_id"],
        output_classification=["read"],
        side_effect="read",
        mcp_server_id="oracle-aidp-mcp.v1",
    ),
    ToolDefinition(
        tool_id="observability.trace.lookup",
        namespace="observability",
        display_name="Lookup trace",
        owned_by="AIOraclePlatformHub",
        description="Retrieves workflow trace and tool-call span metadata.",
        use_when="Customer support or testing needs explainability evidence.",
        required_inputs=["trace_id", "tenant"],
        output_classification=["sensitive"],
        side_effect="read",
        mcp_server_id="hub-governance-mcp.v1",
    ),
]


def list_tools(namespace: str | None = None, query: str | None = None) -> list[ToolDefinition]:
    tools = DEFAULT_TOOLS
    if namespace:
        tools = [tool for tool in tools if tool.namespace == namespace]
    if query:
        needle = query.lower()
        tools = [
            tool
            for tool in tools
            if needle in " ".join([tool.tool_id, tool.display_name, tool.description, tool.use_when, tool.namespace]).lower()
        ]
    return sorted(tools, key=lambda tool: tool.tool_id)


def list_mcp_servers() -> list[McpServerDefinition]:
    return sorted(DEFAULT_MCP_SERVERS, key=lambda server: server.server_id)


def get_tool(tool_id: str) -> ToolDefinition | None:
    return next((tool for tool in DEFAULT_TOOLS if tool.tool_id == tool_id), None)


def authorize_tool(tool: ToolDefinition, request: HubRequest) -> dict:
    reasons: list[str] = []
    decision = "allow"
    if tool.approval_required or tool.side_effect in {"write", "admin"}:
        if request.runtime.dry_run:
            decision = "dry_run_only"
            reasons.append("Write-capable tool can only be planned during dry-run mode.")
        elif request.runtime.approval_mode in {"required_for_write", "always"}:
            decision = "approval_required"
            reasons.append("Write-capable tool requires approval before execution.")
    if tool.output_classification and "sensitive" in tool.output_classification and request.data_context.residency != request.tenant.region:
        decision = "deny"
        reasons.append("Sensitive tool output residency must match tenant region.")
    return {
        "tool_id": tool.tool_id,
        "decision": decision,
        "reasons": reasons,
        "side_effect": tool.side_effect,
        "approval_required": tool.approval_required,
        "output_classification": tool.output_classification,
        "mcp_server_id": tool.mcp_server_id,
    }


def tool_capability_summary() -> dict:
    tools = list_tools()
    namespaces = sorted({tool.namespace for tool in tools})
    write_capable = [tool.tool_id for tool in tools if tool.side_effect in {"write", "admin"} or tool.approval_required]
    mcp_backed = [tool.tool_id for tool in tools if tool.mcp_server_id]
    return {
        "tool_count": len(tools),
        "namespace_count": len(namespaces),
        "namespaces": namespaces,
        "mcp_server_count": len(DEFAULT_MCP_SERVERS),
        "mcp_backed_tool_count": len(mcp_backed),
        "write_capable_tools": write_capable,
    }
