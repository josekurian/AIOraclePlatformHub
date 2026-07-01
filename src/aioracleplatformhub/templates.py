from __future__ import annotations

from pydantic import BaseModel, Field

from .contracts import WorkflowType


class WorkflowTemplate(BaseModel):
    template_id: str
    display_name: str
    workflow_type: WorkflowType
    oracle_products: list[str] = Field(default_factory=list)
    stages: list[str] = Field(default_factory=list)
    required_controls: list[str] = Field(default_factory=list)
    default_next_actions: list[str] = Field(default_factory=list)


DEFAULT_WORKFLOW_TEMPLATES = [
    WorkflowTemplate(
        template_id="oracle_hcm_onboarding_plan.v1",
        display_name="Oracle HCM Onboarding Automation Plan",
        workflow_type=WorkflowType.INTEGRATION_DRY_RUN,
        oracle_products=["fusion_hcm", "oic"],
        stages=[
            "Confirm source worker event and target systems.",
            "Validate OIC connections and Fusion HCM read permissions.",
            "Build dry-run integration graph with rollback notes.",
            "Prepare approval package for controlled-write execution.",
        ],
        required_controls=["tenant_isolation", "pii_minimization", "approval_required_for_write", "audit_evidence"],
        default_next_actions=["Validate target OIC connections.", "Review approval package before execution."],
    ),
    WorkflowTemplate(
        template_id="oracle_agent_creation_plan.v1",
        display_name="Governed Oracle Agent Creation Plan",
        workflow_type=WorkflowType.AGENT_CREATE,
        oracle_products=["agent_factory", "mcp"],
        stages=[
            "Define agent purpose, scope, and tenant boundary.",
            "Select tools and MCP servers through governed authorization.",
            "Generate prompt package and evaluation gates.",
            "Route release approval before production availability.",
        ],
        required_controls=["tool_authorization", "prompt_injection_defense", "release_governance", "audit_evidence"],
        default_next_actions=["Review tool permissions.", "Run agent evaluation gates."],
    ),
    WorkflowTemplate(
        template_id="oracle_aidp_data_answer.v1",
        display_name="Oracle AIDP Governed Data Answer",
        workflow_type=WorkflowType.DATA_WORKFLOW,
        oracle_products=["aidp", "catalog", "rag"],
        stages=[
            "Resolve catalog assets and lineage.",
            "Retrieve governed RAG context.",
            "Classify output sensitivity.",
            "Produce answer with unresolved risks and citations.",
        ],
        required_controls=["catalog_lineage", "data_residency", "sensitive_output_review", "audit_evidence"],
        default_next_actions=["Confirm data lineage.", "Review sensitive fields before sharing."],
    ),
]


def select_template(workflow_type: WorkflowType, oracle_products: list[str]) -> WorkflowTemplate | None:
    candidates = [template for template in DEFAULT_WORKFLOW_TEMPLATES if template.workflow_type == workflow_type]
    if not candidates:
        return None
    product_set = set(oracle_products)
    return max(candidates, key=lambda template: len(product_set.intersection(template.oracle_products)))
