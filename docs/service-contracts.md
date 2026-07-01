# AIOraclePlatformHub Service Contracts

## Common Request Envelope

Every inbound request should be converted to this internal shape before calling any engine.

```json
{
  "request_id": "oph-2026-000001",
  "idempotency_key": "customer-supplied-or-generated-key",
  "tenant": {
    "customer_id": "oracle-customer-001",
    "customer_name": "Example Customer",
    "region": "us",
    "environment": "nonprod",
    "oracle_products": ["fusion_hcm", "oic", "oci", "aidp"]
  },
  "actor": {
    "user_id": "user-001",
    "roles": ["customer_admin"],
    "delegation_context": null
  },
  "request": {
    "prompt": "Automate employee onboarding across HCM and IT access.",
    "channel": "prompt",
    "expected_outcome": "workflow_plan_or_execution",
    "risk_tolerance": "controlled_write"
  },
  "data_context": {
    "classification": "confidential",
    "contains_pii": true,
    "residency": "us"
  },
  "runtime": {
    "response_mode": "sync",
    "approval_mode": "required_for_write",
    "dry_run": true,
    "trace_level": "standard"
  }
}
```

## Common Response Envelope

```json
{
  "request_id": "oph-2026-000001",
  "status": "completed",
  "response": {
    "summary": "The onboarding automation was planned in dry-run mode.",
    "final_answer": "Detailed customer-facing answer.",
    "next_actions": ["Approve controlled-write execution", "Validate target OIC connections"]
  },
  "governance": {
    "security_decision": "approval_required",
    "rule_decision": "passed_with_warnings",
    "approvals": [],
    "policy_exceptions": []
  },
  "execution": {
    "workflow_id": "workflow-001",
    "agents_used": ["hcm_onboarding_agent.v1"],
    "tools_used": ["oic.integration.lookup", "fusion_hcm.read_worker"],
    "engines_used": ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine", "AIAgentFactory", "AIOICEngine"]
  },
  "evidence": {
    "audit_ids": ["audit-001"],
    "rule_run_ids": ["rule-run-001"],
    "security_case_ids": ["sec-case-001"],
    "memory_ids": ["memory-001"],
    "oic_run_ids": [],
    "aidp_run_ids": []
  },
  "errors": []
}
```

## Engine Contract Summary

| Engine | Hub Call | Expected Return |
| --- | --- | --- |
| `AISecurityEngine` | `evaluate_request`, `evaluate_tool`, `route_approval`, `finalize_audit` | allow, deny, approval requirement, risk rating, audit IDs, evidence package |
| `AIRulesEngineO` | `evaluate`, `evaluate_urf`, `agents/evaluate`, `governance/guardrails/check` | deterministic findings, score, recommendations, rule run ID |
| `AIMemoryEngine` | `retrieve_context`, `remember`, `lifecycle`, `metrics` | memory cards, context pack, token budget, memory IDs, access restrictions |
| `AIAgentFactory` | `agent-studio-plan`, `run-runtime`, `execute-graph`, `authorize-mcp-tool`, `import-openapi-tools` | selected agent plan, prompt package, runtime outcome, tool/MCP decisions |
| `AIOICEngine` | `POST /agent/aioic/run` | integration result, Fusion action result, exception details, run evidence |
| `AIAIDPENgine` | API layer for Agent Hub, MCP Gateway, catalog, RAG, SQL, MLOps | data answer, lineage, catalog evidence, model/workflow outputs |

## Workflow Types

| Type | Description | Required Engines |
| --- | --- | --- |
| `answer_only` | Governed answer using memory, rules, and optional RAG. | Security, Rules, Memory, optional AIDP |
| `agent_plan` | Convert customer prompt into agent or workflow plan. | Security, Rules, Memory, AgentFactory |
| `agent_create` | Build or update governed agent package. | Security, Rules, AgentFactory, Memory |
| `integration_dry_run` | Validate OIC/Fusion integration without writes. | Security, Rules, AgentFactory, OIC, Memory |
| `integration_execute` | Execute approved Oracle integration action. | Security, Rules, AgentFactory, OIC, Memory |
| `data_workflow` | Run catalog, RAG, SQL, lakehouse, or MLOps operation. | Security, Rules, AIDP, Memory |
| `incident_or_risk` | Investigate security, GRC, privacy, audit, or AI risk request. | Security, Rules, Memory, optional AgentFactory |

## Routing Rules

- Always call `AISecurityEngine` before any write-capable tool, MCP server, OIC action, or data workflow.
- Always call `AIRulesEngineO` for deterministic policy, guardrail, optimization, and domain-rule checks.
- Always retrieve relevant `AIMemoryEngine` context before agent planning or final response synthesis.
- Use `AIAgentFactory` when a request requires agent selection, agent creation, prompt optimization, MCP registration, topology validation, or runtime execution.
- Use `AIOICEngine` only through governed hub calls for Fusion/OIC actions.
- Use `AIAIDPENgine` for catalog, Agent Hub, MCP Gateway, RAG, SQL, MLOps, AI Registry, and data-platform tasks.
- Store final request outcome, important decisions, and reusable procedural knowledge back into `AIMemoryEngine`.

## Minimum Production Controls

- Customer and tenant isolation on every request.
- Idempotency key for every write path.
- Correlation ID propagated to all engines.
- Structured audit event for every engine call.
- Human approval for controlled-write and high-impact actions.
- Policy denial must stop execution.
- Tool outputs must be labeled as read, write, sensitive, external, or untrusted.
- Final response must separate facts, deterministic decisions, model-generated recommendations, approvals, and unresolved risks.


## Local Ollama Cost-Control Rules

Use local Ollama first for eligible internal backend work before paid hosted models.

| Purpose | Local model |
| --- | --- |
| Extraction, code, reasoning, mapping | `phi4:14b` |
| Summarization and synthesis | `llama3.1:latest` |
| Classification and fast routing | `llama3.2:3b` |
| Embeddings and local retrieval | `nomic-embed-text` |

Required rules:

- Read model names from shared environment configuration instead of hard-coding paid model names.
- Log provider, model, task type, route reason, and fallback reason in run metadata.
- Use paid hosted models only for approved customer-facing work, hosted tools, web/file search, large-context needs, or eval-proven quality gaps.
- Do not silently fallback from local to paid models; require an approved fallback rule or return a blocked state.
