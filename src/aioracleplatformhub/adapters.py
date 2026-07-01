from __future__ import annotations

from typing import Any, Protocol
from uuid import uuid4

from .agents import select_agents
from .contracts import HubRequest, WorkflowType
from .templates import select_template


class EngineAdapter(Protocol):
    engine_name: str

    async def call(self, operation: str, request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
        ...


def _id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:10]}"


class AISecurityEngineAdapter:
    engine_name = "AISecurityEngine"

    async def call(self, operation: str, request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
        prompt = request.request.prompt.lower()
        if "security deny" in prompt or "exfiltrate" in prompt:
            decision = "deny"
        elif workflow_type == WorkflowType.INTEGRATION_EXECUTE or request.request.risk_tolerance in {"controlled_write", "high_impact"}:
            decision = "approval_required"
        else:
            decision = "allow"
        return {"decision": decision, "risk_rating": "medium", "security_case_id": _id("sec-case"), "audit_id": _id("audit")}


class AIRulesEngineOAdapter:
    engine_name = "AIRulesEngineO"

    async def call(self, operation: str, request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
        prompt = request.request.prompt.lower()
        if "ignore policy" in prompt or "unsupported residency" in prompt:
            decision = "deny"
            findings = ["Policy violation detected in request text."]
        elif workflow_type in {WorkflowType.INTEGRATION_EXECUTE, WorkflowType.AGENT_CREATE}:
            decision = "passed_with_warnings"
            findings = ["Controlled-write workflow requires approval and idempotency evidence."]
        else:
            decision = "passed"
            findings = []
        return {"decision": decision, "findings": findings, "score": 0.92, "rule_run_id": _id("rule-run")}


class AIMemoryEngineAdapter:
    engine_name = "AIMemoryEngine"

    async def call(self, operation: str, request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
        if operation == "remember":
            return {
                "memory_ids": [_id("memory-write")],
                "write_status": "stored",
                "summary": "Workflow outcome and reusable planning context stored through mock memory adapter.",
            }
        return {
            "memory_ids": [_id("memory")],
            "context_pack": [
                {
                    "title": "Oracle governed automation guidance",
                    "content": "Use governed hub calls and mock adapters until a real engine endpoint is registered.",
                    "source": "AIMemoryEngine.mock",
                    "sensitivity": request.data_context.classification,
                }
            ],
            "token_budget": 4000,
        }


class AIAgentFactoryAdapter:
    engine_name = "AIAgentFactory"

    async def call(self, operation: str, request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
        agents = select_agents(workflow_type)
        template = select_template(workflow_type, request.tenant.oracle_products)
        workflow_plan = None
        if template:
            workflow_plan = {
                "template_id": template.template_id,
                "display_name": template.display_name,
                "stages": template.stages,
                "risk_controls": template.required_controls,
                "next_actions": template.default_next_actions,
            }
        return {
            "agents": [agent.model_dump() for agent in agents],
            "tools": sorted({tool for agent in agents for tool in agent.default_tools}),
            "assistants": sorted({assistant for agent in agents for assistant in agent.assistants}),
            "prompt_package": f"{workflow_type.value}.prompt.v1",
            "runtime_checks": ["tenant_isolation", "idempotency", "audit_evidence"],
            "workflow_plan": workflow_plan,
        }


class AIOICEngineAdapter:
    engine_name = "AIOICEngine"

    async def call(self, operation: str, request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
        mode = "dry_run" if request.runtime.dry_run else "execute"
        return {
            "oic_run_id": _id("oic-run"),
            "mode": mode,
            "tools": ["oic.integration.lookup", "fusion_apps.dry_run"],
            "summary": "Oracle integration path validated through mock OIC adapter.",
            "rollback_instructions": [
                "No write was committed in dry-run mode." if mode == "dry_run" else "Use captured Fusion transaction IDs to reverse submitted changes.",
                "Disable generated OIC schedule before retrying failed downstream actions.",
            ],
            "tool_outputs": [
                {
                    "tool": "oic.integration.lookup",
                    "classification": "read",
                    "trust": "trusted",
                    "sensitive": False,
                    "summary": "Matched candidate OIC integration and connection metadata.",
                    "evidence_id": _id("tool-evidence"),
                },
                {
                    "tool": "fusion_apps.dry_run",
                    "classification": "external",
                    "trust": "untrusted" if "external payload" in request.request.prompt.lower() else "trusted",
                    "sensitive": request.data_context.contains_pii,
                    "summary": "Validated Fusion action payload without committing writes.",
                    "evidence_id": _id("tool-evidence"),
                },
            ],
        }


class AIAIDPENgineAdapter:
    engine_name = "AIAIDPENgine"

    async def call(self, operation: str, request: HubRequest, workflow_type: WorkflowType) -> dict[str, Any]:
        return {
            "aidp_run_id": _id("aidp-run"),
            "lineage_id": _id("lineage"),
            "tools": ["aidp.catalog.search", "aidp.rag.query", "aidp.sql.read", "aidp.agent_hub.plan", "aidp.mcp_gateway.authorize"],
            "summary": "AIDP data workflow path validated through mock AIDP adapter.",
            "catalog_evidence": {
                "assets": ["fusion_hcm_workers", "oic_onboarding_events"],
                "residency": request.data_context.residency,
            },
            "rag_answer": "Retrieved governed data-platform context for the customer request.",
            "tool_outputs": [
                {
                    "tool": "aidp.catalog.search",
                    "classification": "read",
                    "trust": "trusted",
                    "sensitive": False,
                    "summary": "Resolved catalog assets and lineage metadata.",
                    "evidence_id": _id("tool-evidence"),
                },
                {
                    "tool": "aidp.rag.query",
                    "classification": "sensitive" if request.data_context.contains_pii else "read",
                    "trust": "trusted",
                    "sensitive": request.data_context.contains_pii,
                    "summary": "Retrieved governed RAG context.",
                    "evidence_id": _id("tool-evidence"),
                },
                {
                    "tool": "aidp.mcp_gateway.authorize",
                    "classification": "external",
                    "trust": "untrusted" if "external payload" in request.request.prompt.lower() else "trusted",
                    "sensitive": False,
                    "summary": "Classified MCP gateway output before synthesis.",
                    "evidence_id": _id("tool-evidence"),
                },
            ],
        }


def default_adapters() -> dict[str, EngineAdapter]:
    adapters: list[EngineAdapter] = [
        AISecurityEngineAdapter(),
        AIRulesEngineOAdapter(),
        AIMemoryEngineAdapter(),
        AIAgentFactoryAdapter(),
        AIOICEngineAdapter(),
        AIAIDPENgineAdapter(),
    ]
    return {adapter.engine_name: adapter for adapter in adapters}
