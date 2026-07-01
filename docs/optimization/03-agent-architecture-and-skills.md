# Agent Architecture And Skills

## Agent Layers

The hub should use four agent layers.

| Layer | Responsibility |
| --- | --- |
| Workspace agents | Coordinate tenant-scoped workspaces, workflow state, and enterprise context. |
| Specialist AI agents | Plan and execute specific Oracle product workflows. |
| AI assistants | Help with bounded sub-tasks such as governance summaries, integration triage, or data explanations. |
| Skills | Reusable workflow instructions, examples, scripts, and domain playbooks. |

## Always Expand Agents And Workflows

Every feature, optimization, and tuning pass must check whether the project needs more AI agents, required sub-agents, AI assistants, skills, or AI workflows. Add them whenever a new capability needs domain ownership, tool ownership, approval ownership, customer-facing synthesis, or repeatable execution.

Required rule:

- A new Oracle domain capability requires a specialist AI agent.
- A new multi-step customer outcome requires an AI workflow template.
- A new bounded repeated task requires an AI assistant or sub-agent.
- A new high-risk action requires a governance, approval, rollback, and audit sub-agent path.
- A new data or integration surface requires a retrieval, tool, lineage, and security assistant path.
- A new agent or workflow must include evals, traces, prompt package updates, and ownership metadata before release.

## Recommended Agents

| Agent | Type | Purpose |
| --- | --- | --- |
| `workspace_orchestrator.v2` | Workspace agent | Own request-to-workflow coordination. |
| `oracle_hcm_agent.v1` | Specialist | Fusion HCM employee, payroll, and onboarding automations. |
| `oracle_oic_agent.v1` | Specialist | OIC integration discovery, dry-run, execution, and rollback. |
| `oracle_aidp_agent.v1` | Specialist | Catalog, RAG, SQL, Agent Hub, MCP Gateway, MLOps. |
| `security_governance_agent.v1` | Specialist | Risk, privacy, approval, audit, incident workflows. |
| `rules_policy_agent.v1` | Assistant | Explains deterministic rules decisions. |
| `memory_context_agent.v1` | Assistant | Builds scoped context packs and memory writebacks. |
| `customer_success_agent.v1` | Assistant | Produces customer-facing next actions and readiness summaries. |

## Expansion-Ready Agent Families

Add these families as the platform grows:

| Family | Required Agents | Required Sub-Agents / Assistants |
| --- | --- | --- |
| Fusion ERP | `oracle_erp_agent.v1` | invoice triage, supplier risk, journal approval, close checklist, audit evidence assistants |
| Fusion SCM | `oracle_scm_agent.v1` | order exception, inventory planning, procurement, shipment risk assistants |
| Fusion EPM | `oracle_epm_agent.v1` | forecast variance, consolidation, planning, narrative reporting assistants |
| Fusion CX | `oracle_cx_agent.v1` | account health, service escalation, renewal risk, customer response assistants |
| OCI | `oracle_oci_agent.v1` | tenancy cost, workload readiness, policy review, incident response assistants |
| Data and RAG | `oracle_data_governance_agent.v1` | catalog, lineage, retrieval, SQL guardrail, data-quality assistants |
| Workflow Operations | `workflow_ops_agent.v1` | SLA monitor, retry planner, dead-letter replay, rollback coordinator assistants |

## Handoff Design

Use handoffs only when ownership changes. Prefer specialist-as-tool when the workspace orchestrator should keep control of the final answer.

| Scenario | Pattern |
| --- | --- |
| OIC lookup inside a larger plan | Specialist as tool |
| Security incident investigation | Handoff to security agent |
| Data lineage request | Handoff to AIDP agent |
| Final executive summary | Assistant as tool |

## Skill Bundles

Create versioned skills for repeatable playbooks:

```text
skills/
  oracle-hcm-onboarding/
    SKILL.md
    examples/
    contracts/
  oracle-oic-dry-run/
    SKILL.md
    rollback-checklists/
  aidp-governed-rag/
    SKILL.md
    lineage-rubrics/
  governance-approval-package/
    SKILL.md
    templates/
```

Each skill should define:

- when to use it
- required context
- tools needed
- approval boundaries
- output schema
- eval cases
- rollback or escalation notes

## Agent Definition Quality Bar

Every agent must specify:

- purpose
- non-goals
- model policy
- tools
- side effects
- approvals
- memory access scope
- expected output schema
- eval suite
- release gates

## OpenAI Alignment

OpenAI Agents SDK guidance recommends the SDK when orchestration, tool execution, approvals, guardrails, handoffs, tracing, and state are application-owned. This project fits that profile. The current FastAPI orchestrator can remain the hub API while an Agents SDK runtime becomes the implementation behind `AIAgentFactoryAdapter`.
