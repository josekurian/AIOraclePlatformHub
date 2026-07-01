from __future__ import annotations

from time import perf_counter
from typing import Any
from uuid import uuid4

from .adapters import EngineAdapter, default_adapters
from .approval import ApprovalRouter
from .boundary import verify_hub_boundary_and_compliance
from .classifier import classify_request
from .contracts import (
    EvidenceBlock,
    ExecutionBlock,
    GovernanceBlock,
    HubRequest,
    HubResponse,
    RequestStatus,
    ResponseBody,
    WorkflowRecord,
    WorkflowType,
)
from .enterprise import CustomerRegistry
from .metrics import MetricsCollector
from .response_synthesizer import synthesize_final_answer
from .storage import build_storage_from_env
from .store import IdempotencyConflictError
from .tool_outputs import contains_untrusted_output, normalize_tool_outputs


REQUIRED_ENGINES: dict[WorkflowType, list[str]] = {
    WorkflowType.ANSWER_ONLY: ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine"],
    WorkflowType.AGENT_PLAN: ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine", "AIAgentFactory"],
    WorkflowType.AGENT_CREATE: ["AISecurityEngine", "AIRulesEngineO", "AIAgentFactory", "AIMemoryEngine"],
    WorkflowType.INTEGRATION_DRY_RUN: ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine", "AIAgentFactory", "AIOICEngine"],
    WorkflowType.INTEGRATION_EXECUTE: ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine", "AIAgentFactory", "AIOICEngine"],
    WorkflowType.DATA_WORKFLOW: ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine", "AIAIDPENgine"],
    WorkflowType.INCIDENT_OR_RISK: ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine", "AIAgentFactory"],
}

PREFLIGHT_ENGINES = ["AISecurityEngine", "AIRulesEngineO"]
WRITE_GATED_WORKFLOWS = {
    WorkflowType.AGENT_CREATE,
    WorkflowType.INTEGRATION_EXECUTE,
    WorkflowType.DATA_WORKFLOW,
}


class WorkflowOrchestrator:
    def __init__(
        self,
        store: Any | None = None,
        adapters: dict[str, EngineAdapter] | None = None,
        audit_store: Any | None = None,
        approval_router: ApprovalRouter | None = None,
        event_bus: Any | None = None,
        dead_letter_queue: Any | None = None,
        metrics: MetricsCollector | None = None,
        customer_registry: CustomerRegistry | None = None,
        max_adapter_attempts: int = 2,
    ) -> None:
        storage = None
        if not store or not audit_store or not event_bus or not dead_letter_queue:
            storage = build_storage_from_env()
        self.store = store or storage.workflow_store
        self.adapters = adapters or default_adapters()
        self.audit_store = audit_store or storage.audit_store
        self.approval_router = approval_router or ApprovalRouter()
        self.event_bus = event_bus or storage.event_bus
        self.dead_letter_queue = dead_letter_queue or storage.dead_letter_queue
        self.metrics = metrics or MetricsCollector()
        self.customer_registry = customer_registry or CustomerRegistry()
        self.max_adapter_attempts = max_adapter_attempts

    async def handle(self, request: HubRequest) -> HubResponse:
        started_at = perf_counter()
        trace_id = f"trace-{uuid4().hex[:12]}"
        self.metrics.increment("requests.total")
        workflow_type = classify_request(request)
        entitlement_errors = self.customer_registry.validate_request(request, workflow_type.value)
        if entitlement_errors:
            return self._build_entitlement_denial(request, workflow_type, entitlement_errors, trace_id, started_at)
        try:
            record = self.store.create(request, workflow_type)
        except IdempotencyConflictError as exc:
            return self._build_conflict_response(request, workflow_type, exc.workflow_id)

        if record.response:
            self.audit_store.append(
                {
                    "request_id": request.request_id,
                    "workflow_id": record.workflow_id,
                    "event_type": "idempotent_replay",
                    "tenant_id": request.tenant.customer_id,
                    "trace_id": trace_id,
                }
            )
            self.metrics.increment("requests.replayed")
            self.metrics.observe_latency(started_at)
            return record.response

        self.event_bus.append(
            "workflow_started",
            {
                "request_id": request.request_id,
                "workflow_id": record.workflow_id,
                "workflow_type": workflow_type.value,
                "tenant_id": request.tenant.customer_id,
                "trace_id": trace_id,
            },
        )
        self.audit_store.append(
            {
                "request_id": request.request_id,
                "workflow_id": record.workflow_id,
                "event_type": "workflow_started",
                "workflow_type": workflow_type.value,
                "tenant_id": request.tenant.customer_id,
                "trace_id": trace_id,
            }
        )
        results = {}
        internal_verification = verify_hub_boundary_and_compliance(request, workflow_type)
        results["_internal_verification"] = internal_verification
        self.store.append_event(
            record.workflow_id,
            {"event_type": "internal_agent_verification", "internal_agent_verification": internal_verification},
        )
        self.audit_store.append(
            {
                "request_id": request.request_id,
                "workflow_id": record.workflow_id,
                "event_type": "internal_agent_verification",
                "decision": internal_verification["decision"],
                "agents": internal_verification["agents"],
                "corrections": internal_verification["corrections"],
                "tenant_id": request.tenant.customer_id,
                "trace_id": trace_id,
            }
        )
        if internal_verification["decision"] == "deny":
            return self._finish_denied(record, results, "Hub boundary or compliance verification denied this request.", trace_id, started_at)

        for engine_name in REQUIRED_ENGINES[workflow_type]:
            try:
                result = await self._call_adapter(engine_name, "phase5_run", request, workflow_type, record.workflow_id, trace_id)
            except Exception as exc:
                return self._finish_failed(record, results, engine_name, exc, trace_id, started_at)
            results[engine_name] = result
            self.store.append_event(record.workflow_id, {"engine": engine_name, "result": result})
            self.audit_store.append(
                {
                    "request_id": request.request_id,
                    "workflow_id": record.workflow_id,
                    "event_type": "engine_call",
                    "engine": engine_name,
                    "decision": result.get("decision"),
                    "tenant_id": request.tenant.customer_id,
                    "trace_id": trace_id,
                }
            )

            if engine_name == "AISecurityEngine" and result["decision"] == "deny":
                return self._finish_denied(record, results, "Security policy denied this request.", trace_id, started_at)
            if engine_name == "AIRulesEngineO" and result["decision"] == "deny":
                return self._finish_denied(record, results, "Rules policy denied this request.", trace_id, started_at)
            if engine_name in PREFLIGHT_ENGINES and engine_name != PREFLIGHT_ENGINES[-1]:
                continue
            if engine_name == PREFLIGHT_ENGINES[-1] and self._requires_approval(request, workflow_type, results):
                return self._finish_approval_required(record, results, trace_id, started_at)

        security_decision = results["AISecurityEngine"]["decision"]
        status = RequestStatus.APPROVAL_REQUIRED if security_decision == "approval_required" else RequestStatus.COMPLETED
        if status == RequestStatus.COMPLETED and "AIMemoryEngine" in results:
            await self._remember_workflow_outcome(record, results, trace_id)
        response = self._build_response(record, results, status, trace_id=trace_id)
        self.store.complete(record.workflow_id, status, response)
        self.event_bus.append(
            "workflow_finished",
            {
                "request_id": request.request_id,
                "workflow_id": record.workflow_id,
                "status": status.value,
                "tenant_id": request.tenant.customer_id,
                "trace_id": trace_id,
            },
        )
        self.audit_store.append(
            {
                "request_id": request.request_id,
                "workflow_id": record.workflow_id,
                "event_type": "workflow_finished",
                "status": status.value,
                "tenant_id": request.tenant.customer_id,
                "trace_id": trace_id,
            }
        )
        self.metrics.increment(f"requests.{status.value}")
        self.metrics.observe_latency(started_at)
        return response

    async def _call_adapter(
        self,
        engine_name: str,
        operation: str,
        request: HubRequest,
        workflow_type: WorkflowType,
        workflow_id: str,
        trace_id: str,
    ) -> dict:
        last_error: Exception | None = None
        for attempt in range(1, self.max_adapter_attempts + 1):
            try:
                result = await self.adapters[engine_name].call(operation, request, workflow_type)
                self.metrics.increment(f"adapter.{engine_name}.success")
                self.event_bus.append(
                    "engine_call_succeeded",
                    {
                        "workflow_id": workflow_id,
                        "request_id": request.request_id,
                        "engine": engine_name,
                        "attempt": attempt,
                        "trace_id": trace_id,
                    },
                )
                return result
            except Exception as exc:
                last_error = exc
                self.metrics.increment(f"adapter.{engine_name}.failure")
                self.event_bus.append(
                    "engine_call_failed",
                    {
                        "workflow_id": workflow_id,
                        "request_id": request.request_id,
                        "engine": engine_name,
                        "attempt": attempt,
                        "error": str(exc),
                        "trace_id": trace_id,
                    },
                )
        assert last_error is not None
        raise last_error

    async def _remember_workflow_outcome(self, record: WorkflowRecord, results: dict, trace_id: str) -> None:
        result = await self._call_adapter("AIMemoryEngine", "remember", record.request, record.workflow_type, record.workflow_id, trace_id)
        results["AIMemoryEngine"].setdefault("memory_ids", []).extend(result.get("memory_ids", []))
        self.store.append_event(record.workflow_id, {"engine": "AIMemoryEngine", "operation": "remember", "result": result})
        self.audit_store.append(
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "event_type": "memory_write",
                "engine": "AIMemoryEngine",
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            }
        )

    def _requires_approval(self, request: HubRequest, workflow_type: WorkflowType, results: dict) -> bool:
        if request.runtime.approval_mode == "always":
            return True
        if results.get("AISecurityEngine", {}).get("decision") == "approval_required":
            return True
        if request.runtime.approval_mode == "required_for_write":
            if workflow_type in WRITE_GATED_WORKFLOWS and not request.runtime.dry_run:
                return True
            return request.request.risk_tolerance in {"controlled_write", "high_impact"} and not request.runtime.dry_run
        return False

    def _finish_approval_required(self, record: WorkflowRecord, results: dict, trace_id: str, started_at: float) -> HubResponse:
        approval = self.approval_router.route(
            record.request,
            record.workflow_id,
            record.workflow_type,
            "Controlled-write or high-impact workflow requires approval before write-capable engines run.",
        )
        self.store.append_event(record.workflow_id, {"approval": approval})
        self.audit_store.append(
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "event_type": "approval_routed",
                "approval_id": approval["approval_id"],
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            }
        )
        response = self._build_response(record, results, RequestStatus.APPROVAL_REQUIRED, approvals=[approval], trace_id=trace_id)
        self.store.complete(record.workflow_id, RequestStatus.APPROVAL_REQUIRED, response)
        self.event_bus.append(
            "workflow_finished",
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "status": RequestStatus.APPROVAL_REQUIRED.value,
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            },
        )
        self.audit_store.append(
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "event_type": "workflow_finished",
                "status": RequestStatus.APPROVAL_REQUIRED.value,
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            }
        )
        self.metrics.increment("requests.approval_required")
        self.metrics.observe_latency(started_at)
        return response

    def _finish_denied(self, record: WorkflowRecord, results: dict, message: str, trace_id: str, started_at: float) -> HubResponse:
        response = self._build_response(record, results, RequestStatus.DENIED, error=message, trace_id=trace_id)
        self.store.complete(record.workflow_id, RequestStatus.DENIED, response)
        self.event_bus.append(
            "workflow_finished",
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "status": RequestStatus.DENIED.value,
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            },
        )
        self.audit_store.append(
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "event_type": "workflow_finished",
                "status": RequestStatus.DENIED.value,
                "error": message,
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            }
        )
        self.metrics.increment("requests.denied")
        self.metrics.observe_latency(started_at)
        return response

    def _finish_failed(
        self,
        record: WorkflowRecord,
        results: dict,
        engine_name: str,
        exc: Exception,
        trace_id: str,
        started_at: float,
    ) -> HubResponse:
        message = f"{engine_name} failed after bounded retries."
        self.dead_letter_queue.append(
            "engine_call_dead_lettered",
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "engine": engine_name,
                "error": str(exc),
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            },
        )
        response = self._build_response(record, results, RequestStatus.FAILED, error=message, trace_id=trace_id)
        self.store.complete(record.workflow_id, RequestStatus.FAILED, response)
        self.event_bus.append(
            "workflow_finished",
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "status": RequestStatus.FAILED.value,
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            },
        )
        self.audit_store.append(
            {
                "request_id": record.request_id,
                "workflow_id": record.workflow_id,
                "event_type": "workflow_finished",
                "status": RequestStatus.FAILED.value,
                "error": message,
                "tenant_id": record.request.tenant.customer_id,
                "trace_id": trace_id,
            }
        )
        self.metrics.increment("requests.failed")
        self.metrics.observe_latency(started_at)
        return response

    def _build_response(
        self,
        record: WorkflowRecord,
        results: dict,
        status: RequestStatus,
        error: str | None = None,
        approvals: list[dict] | None = None,
        trace_id: str | None = None,
    ) -> HubResponse:
        agent_result = results.get("AIAgentFactory", {})
        agents = agent_result.get("agents", [])
        internal_verification = results.get("_internal_verification", {})
        internal_agents = internal_verification.get("agents", [])
        memory_context = results.get("AIMemoryEngine", {}).get("context_pack", [])
        agent_plan = agent_result.get("workflow_plan")
        tool_outputs = normalize_tool_outputs(results)
        results["_tool_outputs"] = tool_outputs
        engine_results = [result for engine, result in results.items() if not engine.startswith("_")]
        tools = set(agent_result.get("tools", []))
        if "AIOICEngine" in results:
            tools.update(results["AIOICEngine"].get("tools", []))
        if "AIAIDPENgine" in results:
            tools.update(results["AIAIDPENgine"].get("tools", []))

        engines_used = [engine for engine in results if not engine.startswith("_")]
        evidence = EvidenceBlock(
            audit_ids=[v["audit_id"] for v in engine_results if "audit_id" in v],
            rule_run_ids=[v["rule_run_id"] for v in engine_results if "rule_run_id" in v],
            security_case_ids=[v["security_case_id"] for v in engine_results if "security_case_id" in v],
            memory_ids=[memory_id for v in engine_results for memory_id in v.get("memory_ids", [])],
            oic_run_ids=[v["oic_run_id"] for v in engine_results if "oic_run_id" in v],
            aidp_run_ids=[v["aidp_run_id"] for v in engine_results if "aidp_run_id" in v],
            lineage_ids=[v["lineage_id"] for v in engine_results if "lineage_id" in v],
            trace_ids=[trace_id] if trace_id else [],
        )
        next_actions = ["Register real engine endpoints in the adapter registry when ready."]
        if agent_plan:
            next_actions = [*agent_plan.get("next_actions", []), *next_actions]
        if status == RequestStatus.APPROVAL_REQUIRED:
            next_actions.insert(0, "Route controlled-write approval before execution.")
        if contains_untrusted_output(tool_outputs):
            next_actions.insert(0, "Review isolated untrusted tool output before using it as fact.")
        if error:
            next_actions = ["Revise the request to satisfy security and policy controls."]
        rollback_instructions = [
            instruction
            for result in engine_results
            for instruction in result.get("rollback_instructions", [])
        ]

        return HubResponse(
            request_id=record.request_id,
            status=status,
            response=ResponseBody(
                summary=f"{record.workflow_type.value} completed through phase 6 enterprise scale.",
                final_answer=synthesize_final_answer(record, results, status, error),
                next_actions=next_actions,
                memory_context=memory_context,
                agent_plan=agent_plan,
                tool_outputs=tool_outputs,
                rollback_instructions=rollback_instructions,
            ),
            governance=GovernanceBlock(
                security_decision=results.get("AISecurityEngine", {}).get("decision", "not_evaluated"),
                rule_decision=results.get("AIRulesEngineO", {}).get("decision", "not_evaluated"),
                boundary_decision=internal_verification.get("decision", "not_evaluated"),
                internal_agent_verifications=[internal_verification] if internal_verification else [],
                corrections=internal_verification.get("corrections", []),
                approvals=approvals or [],
            ),
            execution=ExecutionBlock(
                workflow_id=record.workflow_id,
                workflow_type=record.workflow_type,
                agents_used=[*internal_agents, *[agent["agent_id"] for agent in agents]],
                assistants_used=agent_result.get("assistants", []),
                tools_used=sorted(tools),
                engines_used=engines_used,
            ),
            evidence=evidence,
            errors=[{"message": error}] if error else [],
        )

    def _build_conflict_response(
        self,
        request: HubRequest,
        workflow_type: WorkflowType,
        existing_workflow_id: str,
    ) -> HubResponse:
        self.audit_store.append(
            {
                "request_id": request.request_id,
                "workflow_id": existing_workflow_id,
                "event_type": "idempotency_conflict",
                "tenant_id": request.tenant.customer_id,
            }
        )
        return HubResponse(
            request_id=request.request_id,
            status=RequestStatus.CONFLICT,
            response=ResponseBody(
                summary="Idempotency conflict detected.",
                final_answer="The supplied idempotency key is already associated with a different request payload.",
                next_actions=["Use a new idempotency key or replay the original request payload."],
            ),
            governance=GovernanceBlock(),
            execution=ExecutionBlock(
                workflow_id=existing_workflow_id,
                workflow_type=workflow_type,
            ),
            evidence=EvidenceBlock(),
            errors=[{"message": "Idempotency key already belongs to a different request."}],
        )

    def _build_entitlement_denial(
        self,
        request: HubRequest,
        workflow_type: WorkflowType,
        entitlement_errors: list[str],
        trace_id: str,
        started_at: float,
    ) -> HubResponse:
        self.metrics.increment("requests.denied")
        self.metrics.observe_latency(started_at)
        self.audit_store.append(
            {
                "request_id": request.request_id,
                "workflow_id": "not_created",
                "event_type": "entitlement_denied",
                "tenant_id": request.tenant.customer_id,
                "trace_id": trace_id,
                "errors": entitlement_errors,
            }
        )
        return HubResponse(
            request_id=request.request_id,
            status=RequestStatus.DENIED,
            response=ResponseBody(
                summary="Tenant entitlement denied.",
                final_answer="The request does not match the tenant registry, entitlement, or residency controls.",
                next_actions=["Review customer registry entitlements before retrying."],
            ),
            governance=GovernanceBlock(security_decision="deny", rule_decision="not_evaluated"),
            execution=ExecutionBlock(workflow_id="not_created", workflow_type=workflow_type),
            evidence=EvidenceBlock(trace_ids=[trace_id]),
            errors=[{"message": error} for error in entitlement_errors],
        )
