# Sub-Agent And Assistant Catalog

## Catalog Purpose

This catalog defines the required AI sub-agents and assistants that support the main specialist agents. Keep this file current as new platform areas are added.

## Required Platform Assistants

| Assistant | Purpose |
| --- | --- |
| `intent_classifier_assistant.v1` | Converts prompts, APIs, events, and UI actions into workflow intent. |
| `context_pack_assistant.v1` | Builds tenant-safe memory, policy, data, and workflow context packs. |
| `evidence_synthesizer_assistant.v1` | Produces evidence-backed final responses. |
| `approval_package_assistant.v1` | Creates approval summaries with risks, scope, and rollback notes. |
| `rollback_planner_assistant.v1` | Builds rollback and compensation packages. |
| `eval_case_builder_assistant.v1` | Converts failures and new scenarios into eval cases. |
| `cost_latency_tuning_assistant.v1` | Reviews token use, cache hits, model routing, and latency. |
| `tenant_isolation_assistant.v1` | Checks cross-tenant leakage risk and residency constraints. |

## Required Oracle Domain Sub-Agents

| Domain | Sub-Agents / Assistants |
| --- | --- |
| HCM | onboarding, payroll validation, worker lookup, access provisioning, compliance evidence |
| ERP | invoice exception, supplier onboarding, journal approval, close checklist, fraud risk |
| SCM | procurement exception, order orchestration, inventory exception, shipment risk, supplier performance |
| EPM | forecast variance, consolidation, planning cycle, narrative reporting, financial control |
| CX | account health, service escalation, renewal risk, knowledge response, case classification |
| OIC | integration discovery, connection validation, dry-run, execution, rollback, replay |
| AIDP | catalog search, lineage, governed RAG, SQL guardrail, MLOps summary, data-quality review |
| OCI | cost optimization, identity policy review, workload readiness, incident triage, compliance posture |
| Security/GRC | risk triage, privacy review, approval routing, audit evidence, incident response |

## Registration Requirements

Each sub-agent or assistant must be registered with:

- stable ID and version
- parent specialist agent
- allowed workflow types
- tool permissions
- memory scope
- output schema
- approval requirements
- eval suite
- trace tags

