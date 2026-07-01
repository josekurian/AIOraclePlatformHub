from __future__ import annotations

from pydantic import BaseModel, Field

from .contracts import WorkflowType


class AgentDefinition(BaseModel):
    agent_id: str
    display_name: str
    kind: str
    owned_by: str
    supported_workflows: list[WorkflowType]
    default_tools: list[str] = Field(default_factory=list)
    assistants: list[str] = Field(default_factory=list)


DEFAULT_AGENTS: list[AgentDefinition] = [
    AgentDefinition(
        agent_id="workspace_orchestrator.v1",
        display_name="Workspace Orchestrator",
        kind="workspace_agent",
        owned_by="AIOraclePlatformHub",
        supported_workflows=list(WorkflowType),
        default_tools=["hub.workflow.route", "hub.evidence.collect"],
        assistants=["governance_assistant.v1", "integration_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="oracle_integration_planner.v1",
        display_name="Oracle Integration Planner",
        kind="ai_agent",
        owned_by="AIAgentFactory",
        supported_workflows=[WorkflowType.AGENT_PLAN, WorkflowType.INTEGRATION_DRY_RUN, WorkflowType.INTEGRATION_EXECUTE],
        default_tools=["oic.integration.lookup", "fusion_hcm.read_worker", "fusion_apps.dry_run"],
        assistants=["integration_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="aidp_data_workflow_agent.v1",
        display_name="AIDP Data Workflow Agent",
        kind="ai_agent",
        owned_by="AIAIDPENgine",
        supported_workflows=[WorkflowType.DATA_WORKFLOW, WorkflowType.ANSWER_ONLY],
        default_tools=["aidp.catalog.search", "aidp.rag.query", "aidp.sql.read"],
        assistants=["data_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="security_risk_assistant.v1",
        display_name="Security Risk Assistant",
        kind="ai_assistant",
        owned_by="AISecurityEngine",
        supported_workflows=[WorkflowType.INCIDENT_OR_RISK, WorkflowType.AGENT_CREATE, WorkflowType.INTEGRATION_EXECUTE],
        default_tools=["security.case.open", "security.audit.finalize"],
        assistants=["governance_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="hub_boundary_guard.v1",
        display_name="Hub Boundary Guard",
        kind="internal_governance_agent",
        owned_by="AIOraclePlatformHub",
        supported_workflows=list(WorkflowType),
        default_tools=["hub.boundary.verify", "hub.request.correct"],
        assistants=["governance_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="security_compliance_verifier.v1",
        display_name="Security and Compliance Verifier",
        kind="internal_governance_agent",
        owned_by="AIOraclePlatformHub",
        supported_workflows=list(WorkflowType),
        default_tools=["hub.compliance.verify", "hub.evidence.collect"],
        assistants=["governance_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="request_correction_agent.v1",
        display_name="Request Correction Agent",
        kind="internal_governance_agent",
        owned_by="AIOraclePlatformHub",
        supported_workflows=list(WorkflowType),
        default_tools=["hub.request.normalize", "hub.policy.explain"],
        assistants=["governance_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="phase2_ai_supervisor.v1",
        display_name="Phase 2 AI Supervisor Agent",
        kind="supervisor_agent",
        owned_by="AIOraclePlatformHub",
        supported_workflows=list(WorkflowType),
        default_tools=[
            "hub.supervisor.plan",
            "hub.backlog.assign",
            "hub.evidence.collect",
            "hub.release_gate.evaluate",
        ],
        assistants=["governance_assistant.v1", "integration_assistant.v1", "data_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="code_quality_agent.v1",
        display_name="Code Quality Agent",
        kind="phase2_specialist_agent",
        owned_by="AIOraclePlatformHub",
        supported_workflows=[WorkflowType.AGENT_PLAN, WorkflowType.INCIDENT_OR_RISK],
        default_tools=["hub.defect.triage", "hub.tests.run", "hub.regression.evaluate"],
        assistants=["governance_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="data_synchronization_agent.v1",
        display_name="EBS/Fusion Data Synchronization Agent",
        kind="phase2_specialist_agent",
        owned_by="AIOraclePlatformHub",
        supported_workflows=[WorkflowType.DATA_WORKFLOW, WorkflowType.INTEGRATION_DRY_RUN],
        default_tools=["aidp.lineage.trace", "oic.integration.lookup", "fusion_apps.dry_run"],
        assistants=["integration_assistant.v1", "data_assistant.v1"],
    ),
    AgentDefinition(
        agent_id="production_monitoring_agent.v1",
        display_name="Production Monitoring Agent",
        kind="phase2_specialist_agent",
        owned_by="AIOraclePlatformHub",
        supported_workflows=[WorkflowType.INCIDENT_OR_RISK, WorkflowType.ANSWER_ONLY],
        default_tools=["observability.metrics.read", "observability.incident.open", "hub.evidence.collect"],
        assistants=["governance_assistant.v1"],
    ),
]


def select_agents(workflow_type: WorkflowType) -> list[AgentDefinition]:
    return [agent for agent in DEFAULT_AGENTS if workflow_type in agent.supported_workflows]
