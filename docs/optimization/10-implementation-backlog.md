# Implementation Backlog

## P0: Model And Prompt Runtime

- Add `config/model-policy.json`.
- Add model policy Pydantic contracts.
- Add OpenAI Responses adapter behind an interface.
- Add structured output schemas for classification and agent plans.
- Add prompt package directory structure.
- Add prompt cache key strategy.

## P1: Agent Runtime

- Add Agents SDK runtime behind `AIAgentFactoryAdapter`.
- Add specialist agents for OIC, HCM, AIDP, security, rules, and memory.
- Add specialist agents for ERP, SCM, EPM, CX, OCI, data governance, workflow operations, and customer success as product coverage expands.
- Add required sub-agents and AI assistants for each specialist agent.
- Add a mandatory agent/workflow expansion review to every optimization and tuning change.
- Add skill bundle directories.
- Add handoff vs specialist-as-tool policy.
- Add trace IDs linked to OpenAI trace IDs.

## P2: Tool And MCP Registry

- Expand adapter registry into a tool namespace registry.
- Add tool side-effect metadata.
- Add tool authorization checks.
- Add MCP gateway metadata.
- Add deferred tool loading/tool search policy.

## P3: Evals

- Add `evals/` directory with JSONL datasets.
- Add routing evals.
- Add governance evals.
- Add agent-plan evals.
- Add tool-output classification evals.
- Add regression command to CI.

## P4: Oracle Workflow Depth

- Add Fusion HCM templates.
- Add Fusion ERP templates.
- Add Fusion SCM templates.
- Add Fusion EPM templates.
- Add Fusion CX templates.
- Add OCI operations templates.
- Add OIC mock server.
- Add AIDP lineage mock server.
- Add rollback package contract.
- Add read-only SQL enforcement tests.
- Add workflow templates for agent creation, assistant creation, workflow promotion, approval package generation, and rollback rehearsal.

## P5: Production Infrastructure

- Replace JSON workflow store with durable DB.
- Add worker queue.
- Add event bus backend.
- Add dead-letter replay tooling.
- Add OpenTelemetry tracing.
- Add SLA/cost dashboard export.
- Add approval console API.

## P6: Enterprise Scale

- Add customer entitlement admin API.
- Add regional deployment configuration.
- Add marketplace publication workflow.
- Add template-learning promotion workflow.
- Add cross-customer aggregate analytics with privacy tests.

## Acceptance Criteria

No item is complete unless:

- tests are added
- contracts are updated
- docs are updated
- relevant AI agents, required sub-agents, AI assistants, workflows, and skills are added or explicitly marked not applicable
- governance behavior is preserved
- tenant isolation is verified
- failure behavior is explicit
