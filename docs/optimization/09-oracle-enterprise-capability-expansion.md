# Oracle Enterprise Capability Expansion

## Product Family Coverage

### Fusion HCM

Workflows:

- onboarding automation
- worker lookup
- payroll validation
- access provisioning package
- manager transfer workflow
- compliance evidence package

Required controls:

- PII minimization
- payroll approval
- separation of duties
- rollback evidence

### Fusion ERP

Workflows:

- invoice exception triage
- supplier onboarding
- journal approval analysis
- close checklist automation
- policy exception routing

Required controls:

- financial approval
- segregation of duties
- audit trail
- fraud/risk scoring

### OIC

Workflows:

- integration discovery
- connection validation
- dry-run
- mock-server replay
- execution after approval
- rollback package

Required controls:

- idempotency
- connection scope
- payload classification
- retry safety

### AIDP

Workflows:

- catalog search
- lineage report
- governed RAG
- SQL read-only question answering
- Agent Hub workflow routing
- MCP Gateway authorization
- MLOps job summary

Required controls:

- data residency
- catalog lineage
- sensitive output review
- read-only SQL enforcement

## Enterprise Add-Ons

| Capability | Description |
| --- | --- |
| Customer portfolio control tower | Executive view of automations, approvals, risk, cost, and savings. |
| Agent marketplace | Tenant-safe catalog of approved Oracle automation agents. |
| Template learning | Aggregate-only pattern learning across tenants. |
| Regional deployment | Deploy hub partitions by residency and latency. |
| Workflow ROI model | Estimate time saved, avoided risk, and automation value. |

## Template Expansion

Add templates:

- `fusion_erp_invoice_exception.v1`
- `fusion_hcm_payroll_validation.v1`
- `oic_connection_remediation.v1`
- `aidp_lineage_report.v1`
- `security_incident_triage.v1`
- `grc_policy_exception.v1`
- `customer_success_readiness.v1`

Each template must include:

- trigger
- required products
- required engines
- stages
- tools
- approvals
- risks
- rollback
- eval cases

## Agent And Workflow Expansion Gate

Each new Oracle enterprise capability must add the relevant specialist AI agent, required sub-agents, AI assistants, workflow templates, skills, prompt packages, schemas, evals, and dashboards before the capability is considered ready.
