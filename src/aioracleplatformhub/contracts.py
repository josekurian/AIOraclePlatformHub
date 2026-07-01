from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator


class RequestStatus(StrEnum):
    COMPLETED = "completed"
    DENIED = "denied"
    APPROVAL_REQUIRED = "approval_required"
    FAILED = "failed"
    CONFLICT = "conflict"


class WorkflowType(StrEnum):
    ANSWER_ONLY = "answer_only"
    AGENT_PLAN = "agent_plan"
    AGENT_CREATE = "agent_create"
    INTEGRATION_DRY_RUN = "integration_dry_run"
    INTEGRATION_EXECUTE = "integration_execute"
    DATA_WORKFLOW = "data_workflow"
    INCIDENT_OR_RISK = "incident_or_risk"


class TenantContext(BaseModel):
    customer_id: str = Field(description="Tenant or customer identifier used for entitlement and workflow isolation.", examples=["oracle-customer-001"])
    customer_name: str | None = Field(default=None, description="Human-readable customer name.", examples=["Example Customer"])
    region: str = Field(default="us", description="Tenant operating region.", examples=["us"])
    environment: Literal["dev", "test", "nonprod", "prod"] = Field(default="nonprod", description="Target customer environment.")
    oracle_products: list[str] = Field(default_factory=list, description="Oracle products in scope for this request.", examples=[["fusion_hcm", "oic"]])


class ActorContext(BaseModel):
    user_id: str = Field(description="User or service principal submitting the request.", examples=["customer-admin-001"])
    roles: list[str] = Field(default_factory=list, description="Actor roles used by policy, security, and approval routing.", examples=[["customer_admin"]])
    delegation_context: dict[str, Any] | None = Field(default=None, description="Optional delegation metadata for acting on behalf of another principal.")


class RequestIntent(BaseModel):
    prompt: str = Field(min_length=1, description="Natural-language or normalized request text.", examples=["Automate employee onboarding across Fusion HCM and OIC."])
    channel: str = Field(default="prompt", description="Input channel such as prompt, rest_api, event, webhook, oracle_application_action, or mcp_entry.")
    expected_outcome: str = Field(default="workflow_plan_or_execution", description="Requested output mode or goal.")
    risk_tolerance: Literal["read_only", "dry_run", "controlled_write", "high_impact"] = Field(default="dry_run", description="Allowed action risk level.")


class DataContext(BaseModel):
    classification: Literal["public", "internal", "confidential", "restricted"] = Field(default="internal", description="Data sensitivity classification.")
    contains_pii: bool = Field(default=False, description="Whether request data or expected tool output contains PII.")
    residency: str = Field(default="us", description="Required data residency boundary.", examples=["us"])


class RuntimeContext(BaseModel):
    response_mode: Literal["sync", "async"] = Field(default="sync", description="Synchronous or asynchronous response mode.")
    approval_mode: Literal["none", "required_for_write", "always"] = Field(default="required_for_write", description="Approval behavior for write-capable and high-impact requests.")
    dry_run: bool = Field(default=True, description="When true, write-capable engines validate without committing writes.")
    trace_level: Literal["minimal", "standard", "debug"] = Field(default="standard", description="Trace detail level for evidence and observability.")


class HubRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: f"oph-{uuid4().hex[:12]}", description="Caller or hub generated request identifier.")
    idempotency_key: str | None = Field(default=None, description="Optional replay key. Defaults to request_id when omitted.")
    tenant: TenantContext = Field(description="Tenant, region, environment, and product entitlement context.")
    actor: ActorContext = Field(description="Submitting user or service principal context.")
    request: RequestIntent = Field(description="Intent, input channel, expected outcome, and risk tolerance.")
    data_context: DataContext = Field(default_factory=DataContext, description="Classification, PII, and residency controls.")
    runtime: RuntimeContext = Field(default_factory=RuntimeContext, description="Response, approval, dry-run, and trace settings.")

    @model_validator(mode="after")
    def default_idempotency_key(self) -> "HubRequest":
        if not self.idempotency_key:
            self.idempotency_key = self.request_id
        return self


class ResponseBody(BaseModel):
    summary: str = Field(description="Short result summary.")
    final_answer: str = Field(description="Customer-facing answer synthesized from governed results.")
    next_actions: list[str] = Field(default_factory=list, description="Recommended next steps.")
    memory_context: list[dict[str, Any]] = Field(default_factory=list, description="Memory context used for synthesis.")
    agent_plan: dict[str, Any] | None = Field(default=None, description="Selected workflow template and agent plan when applicable.")
    tool_outputs: list[dict[str, Any]] = Field(default_factory=list, description="Classified tool outputs with trust and sensitivity labels.")
    rollback_instructions: list[str] = Field(default_factory=list, description="Rollback or reversal instructions for integration paths.")


class GovernanceBlock(BaseModel):
    security_decision: str = Field(default="not_evaluated", description="Security preflight decision.")
    rule_decision: str = Field(default="not_evaluated", description="Deterministic rules decision.")
    boundary_decision: str = Field(default="not_evaluated", description="Hub boundary and direct-engine access decision.")
    internal_agent_verifications: list[dict[str, Any]] = Field(default_factory=list, description="Internal hub governance agent verification results.")
    corrections: list[dict[str, Any]] = Field(default_factory=list, description="Request or execution corrections applied by internal governance agents.")
    approvals: list[dict[str, Any]] = Field(default_factory=list, description="Approval route records when approval is required.")
    policy_exceptions: list[dict[str, Any]] = Field(default_factory=list, description="Policy exception metadata.")


class ExecutionBlock(BaseModel):
    workflow_id: str
    workflow_type: WorkflowType
    agents_used: list[str] = Field(default_factory=list)
    assistants_used: list[str] = Field(default_factory=list)
    tools_used: list[str] = Field(default_factory=list)
    engines_used: list[str] = Field(default_factory=list)


class EvidenceBlock(BaseModel):
    audit_ids: list[str] = Field(default_factory=list)
    rule_run_ids: list[str] = Field(default_factory=list)
    security_case_ids: list[str] = Field(default_factory=list)
    memory_ids: list[str] = Field(default_factory=list)
    oic_run_ids: list[str] = Field(default_factory=list)
    aidp_run_ids: list[str] = Field(default_factory=list)
    lineage_ids: list[str] = Field(default_factory=list)
    trace_ids: list[str] = Field(default_factory=list)


class HubResponse(BaseModel):
    request_id: str
    status: RequestStatus
    response: ResponseBody
    governance: GovernanceBlock
    execution: ExecutionBlock
    evidence: EvidenceBlock
    errors: list[dict[str, Any]] = Field(default_factory=list)


class WorkflowRecord(BaseModel):
    workflow_id: str
    request_id: str
    request_fingerprint: str = ""
    workflow_type: WorkflowType
    status: RequestStatus
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    request: HubRequest
    response: HubResponse | None = None
    events: list[dict[str, Any]] = Field(default_factory=list)
