from __future__ import annotations

from .contracts import HubRequest, WorkflowType


WRITE_TERMS = ("execute", "create", "update", "delete", "provision", "approve", "submit", "post")
INTEGRATION_TERMS = ("oic", "fusion", "hcm", "erp", "payroll", "integration", "oracle app")
DATA_TERMS = ("catalog", "rag", "sql", "lakehouse", "mlops", "aidp", "data workflow")
RISK_TERMS = ("incident", "risk", "security", "privacy", "audit", "compliance")
AGENT_TERMS = ("agent", "assistant", "workflow plan", "automate", "planner")


def classify_request(request: HubRequest) -> WorkflowType:
    prompt_text = request.request.prompt.lower()
    text = " ".join(
        [
            request.request.prompt,
            request.request.expected_outcome,
            " ".join(request.tenant.oracle_products),
        ]
    ).lower()

    if any(term in text for term in RISK_TERMS):
        return WorkflowType.INCIDENT_OR_RISK
    if "create agent" in prompt_text or "build agent" in prompt_text:
        return WorkflowType.AGENT_CREATE
    if "workflow plan" in prompt_text or any(term in prompt_text for term in ("agent", "assistant", "planner")):
        return WorkflowType.AGENT_PLAN
    if any(term in text for term in INTEGRATION_TERMS):
        if request.runtime.dry_run:
            return WorkflowType.INTEGRATION_DRY_RUN
        if any(term in text for term in WRITE_TERMS):
            return WorkflowType.INTEGRATION_EXECUTE
    if any(term in text for term in DATA_TERMS):
        return WorkflowType.DATA_WORKFLOW
    if any(term in text for term in AGENT_TERMS):
        return WorkflowType.AGENT_PLAN
    return WorkflowType.ANSWER_ONLY
