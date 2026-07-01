from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .agents import DEFAULT_AGENTS
from .contracts import HubRequest, HubResponse, WorkflowRecord
from .documentation import application_documentation
from .enterprise import (
    agent_marketplace,
    executive_control_tower,
    fusion_applications_dashboard,
    product_family_catalog,
    regional_deployment_patterns,
    template_learning_summary,
)
from .fusion_agentic_apps import MessageHintRouteRequest, message_hint_catalog, route_message_hint
from .orchestrator import WorkflowOrchestrator
from .readiness import production_readiness_report
from .registry import load_adapter_registry
from .supervisor import SupervisorStore
from .tool_registry import authorize_tool, get_tool, list_mcp_servers, list_tools, tool_capability_summary

API_DESCRIPTION = """
AIOraclePlatformHub is a governed Oracle customer AI automation hub.

It accepts customer requests from prompt, REST API, event, webhook, Oracle application action,
and MCP-compatible input channels. Each request is normalized into a governed work order,
checked against tenant/security/rules controls, routed to common middleware services, and
returned with execution, governance, evidence, and response sections.
"""

OPENAPI_TAGS = [
    {"name": "Application", "description": "Frontend dashboard and service health."},
    {"name": "Requests", "description": "Submit governed automation requests and inspect responses."},
    {"name": "Workflows", "description": "Workflow history, tenant-scoped lookup, and execution state."},
    {"name": "Catalog", "description": "Engine, agent, product-family, Fusion, and marketplace metadata."},
    {"name": "Governance", "description": "Readiness, metrics, template learning, and control tower data."},
    {"name": "Supervisor", "description": "Phase 2 AI Supervisor Agent plan, backlog, and run ledger."},
    {"name": "Fusion Agentic Apps", "description": "Oracle Fusion AI Agentic Apps message hints, handler routing, and UI-agent patterns."},
    {"name": "Tools and MCP", "description": "Tool registry, MCP servers, and tool authorization."},
    {"name": "Frontend", "description": "Optimized payloads used by the web application."},
    {"name": "Documentation", "description": "Structured overview, use cases, contracts, endpoints, and testing guidance."},
]

app = FastAPI(
    title="AIOraclePlatformHub API",
    version=__version__,
    description=API_DESCRIPTION,
    openapi_tags=OPENAPI_TAGS,
)
orchestrator = WorkflowOrchestrator()
supervisor_store = SupervisorStore()
STATIC_DIR = Path(__file__).with_name("static")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@lru_cache(maxsize=1)
def static_catalog_payload() -> dict:
    return {
        "engines": sorted(orchestrator.adapters.keys()),
        "adapter_registry": load_adapter_registry(),
        "agents": [agent.model_dump(mode="json") for agent in DEFAULT_AGENTS],
        "tool_capabilities": tool_capability_summary(),
    }


@lru_cache(maxsize=1)
def static_enterprise_payload() -> dict:
    return {
        "health": {"status": "ok", "service": "AIOraclePlatformHub", "version": __version__},
        "customers": {"customers": [customer.model_dump(mode="json") for customer in orchestrator.customer_registry.list()]},
        "catalog": static_catalog_payload(),
        "product_families": {"families": product_family_catalog()},
        "fusion_applications": fusion_applications_dashboard(),
        "agent_marketplace": {"agents": agent_marketplace()},
        "deployment_patterns": {"patterns": regional_deployment_patterns()},
        "mcp_servers": {"servers": [server.model_dump(mode="json") for server in list_mcp_servers()]},
        "supervisor": supervisor_store.plan().model_dump(mode="json"),
        "fusion_agentic_apps": message_hint_catalog(),
    }


def operations_payload() -> dict:
    records = orchestrator.store.list()
    return {
        "metrics": orchestrator.metrics.snapshot(),
        "workflows": records,
        "control_tower": executive_control_tower(records),
        "template_learning": template_learning_summary(records),
    }


@app.get("/", include_in_schema=False)
async def dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", tags=["Application"], summary="Check service health", description="Returns service status, name, and version.")
async def health() -> dict:
    return static_enterprise_payload()["health"]


@app.post(
    "/v1/requests",
    response_model=HubResponse,
    tags=["Requests"],
    summary="Submit a governed automation request",
    description="Accepts a HubRequest from any enabled input channel and returns a governed HubResponse with response, governance, execution, evidence, and errors.",
)
async def create_request(request: HubRequest) -> HubResponse:
    return await orchestrator.handle(request)


@app.get(
    "/v1/workflows/{workflow_id}",
    response_model=WorkflowRecord,
    tags=["Workflows"],
    summary="Fetch workflow by ID",
    description="Returns one workflow record. Pass tenant_id to enforce tenant-scoped lookup.",
)
async def get_workflow(workflow_id: str, tenant_id: str | None = Query(default=None)) -> WorkflowRecord:
    record = orchestrator.store.get_for_tenant(workflow_id, tenant_id) if tenant_id else orchestrator.store.get(workflow_id)
    if not record:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return record


@app.get("/v1/workflows", response_model=list[WorkflowRecord], tags=["Workflows"], summary="List workflows")
async def list_workflows() -> list[WorkflowRecord]:
    return orchestrator.store.list()


@app.get("/v1/catalog", tags=["Catalog"], summary="Get engine, agent, adapter, and tool capability catalog")
async def catalog() -> dict:
    return static_catalog_payload()


@app.get("/v1/metrics", tags=["Governance"], summary="Get runtime metrics")
async def metrics() -> dict:
    return orchestrator.metrics.snapshot()


@app.get("/v1/readiness", tags=["Governance"], summary="Get production readiness report")
async def readiness() -> dict:
    return production_readiness_report(orchestrator)


@app.get("/v1/customers", tags=["Catalog"], summary="List configured customer profiles")
async def customers() -> dict:
    return static_enterprise_payload()["customers"]


@app.get("/v1/product-families", tags=["Catalog"], summary="List Oracle product family metadata")
async def product_families() -> dict:
    return static_enterprise_payload()["product_families"]


@app.get("/v1/fusion-applications", tags=["Catalog"], summary="Get Fusion Applications dashboard metadata")
async def fusion_applications() -> dict:
    return static_enterprise_payload()["fusion_applications"]


@app.get("/v1/agent-marketplace", tags=["Catalog"], summary="List draft agent marketplace entries")
async def marketplace() -> dict:
    return static_enterprise_payload()["agent_marketplace"]


@app.get("/v1/deployment-patterns", tags=["Catalog"], summary="List regional deployment patterns")
async def deployment_patterns() -> dict:
    return static_enterprise_payload()["deployment_patterns"]


@app.get("/v1/template-learning", tags=["Governance"], summary="Get aggregate-only template learning summary")
async def template_learning() -> dict:
    return operations_payload()["template_learning"]


@app.get("/v1/control-tower", tags=["Governance"], summary="Get executive control tower summary")
async def control_tower() -> dict:
    return operations_payload()["control_tower"]


@app.get("/v1/supervisor/plan", tags=["Supervisor"], summary="Get Phase 2 AI Supervisor plan")
async def supervisor_plan() -> dict:
    return supervisor_store.plan().model_dump(mode="json")


@app.get("/v1/supervisor/backlog", tags=["Supervisor"], summary="List Supervisor Agent backlog tasks")
async def supervisor_backlog(status: str | None = Query(default=None)) -> dict:
    return {"tasks": [task.model_dump(mode="json") for task in supervisor_store.tasks(status=status)]}


@app.post("/v1/supervisor/runs", tags=["Supervisor"], summary="Create a Supervisor Agent run")
async def create_supervisor_run(payload: dict) -> dict:
    objective = payload.get("objective")
    if not objective:
        raise HTTPException(status_code=400, detail="objective is required")
    try:
        run = supervisor_store.create_run(objective=objective, task_ids=payload.get("task_ids"))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return run.model_dump(mode="json")


@app.get("/v1/supervisor/runs", tags=["Supervisor"], summary="List Supervisor Agent runs")
async def supervisor_runs() -> dict:
    return {"runs": [run.model_dump(mode="json") for run in supervisor_store.runs()]}


@app.get("/v1/fusion-agentic-apps/message-hints", tags=["Fusion Agentic Apps"], summary="Get Fusion AI Agentic Apps message hint catalog")
async def fusion_agentic_message_hints() -> dict:
    return message_hint_catalog()


@app.post("/v1/fusion-agentic-apps/message-hints/route", tags=["Fusion Agentic Apps"], summary="Route a Fusion AI Agentic Apps message hint")
async def fusion_agentic_message_hint_route(request: MessageHintRouteRequest) -> dict:
    return route_message_hint(request).model_dump(mode="json")


@app.get("/v1/tools", tags=["Tools and MCP"], summary="Search or filter governed tools")
async def tools(namespace: str | None = Query(default=None), q: str | None = Query(default=None)) -> dict:
    return {"tools": [tool.model_dump(mode="json") for tool in list_tools(namespace=namespace, query=q)]}


@app.get("/v1/tools/{tool_id}", tags=["Tools and MCP"], summary="Get one tool definition")
async def tool_detail(tool_id: str) -> dict:
    tool = get_tool(tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    return tool.model_dump(mode="json")


@app.post(
    "/v1/tools/{tool_id}/authorize",
    tags=["Tools and MCP"],
    summary="Authorize a tool for a request",
    description="Evaluates side effects, approval requirements, output classification, and residency for a candidate tool call.",
)
async def authorize_tool_endpoint(tool_id: str, request: HubRequest) -> dict:
    tool = get_tool(tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    return authorize_tool(tool, request)


@app.get("/v1/mcp-servers", tags=["Tools and MCP"], summary="List MCP server metadata")
async def mcp_servers() -> dict:
    return static_enterprise_payload()["mcp_servers"]


@app.get("/v1/frontend/bootstrap", tags=["Frontend"], summary="Get optimized frontend bootstrap payload")
async def frontend_bootstrap() -> dict:
    payload = static_enterprise_payload()
    return {**payload, "readiness": production_readiness_report(orchestrator)}


@app.get("/v1/frontend/operations", tags=["Frontend"], summary="Get optimized frontend operational payload")
async def frontend_operations() -> dict:
    return operations_payload()


@app.get("/v1/documentation", tags=["Documentation"], summary="Get structured application documentation")
async def documentation() -> dict:
    return application_documentation()
