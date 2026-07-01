# AIOraclePlatformHub Implementation Roadmap

## Phase 0: Architecture And Contracts

Deliverables:

- Create hub repository baseline.
- Preserve source diagram as architecture input.
- Define common request and response envelopes.
- Define engine service contracts.
- Create first target architecture and roadmap.

Status: started in this repository.

## Phase 1: Hub Skeleton

Deliverables:

- API service with `/health`, `/v1/requests`, `/v1/workflows/{id}`, and `/v1/catalog`.
- Request normalization and intent classification.
- Local file-backed workflow state.
- Engine adapter interfaces with mock adapters.
- End-to-end dry-run test for `answer_only` and `agent_plan`.
- Hub-only boundary enforcement so no outside request can call internal engines directly.
- Internal governance agents for boundary, security/compliance verification, and request correction before adapter routing.

Recommended stack:

- Python FastAPI for API.
- Pydantic for request and response contracts.
- JSONL for local audit events.
- YAML or JSON for adapter registry.

## Phase 2: Governance Preflight

Deliverables:

- Integrate `AISecurityEngine` preflight checks.
- Integrate `AIRulesEngineO` deterministic evaluation and guardrail checks.
- Add approval-required state.
- Add idempotency and request replay protection.
- Add policy-denied execution stop.

Success criteria:

- Write-capable actions cannot run without security and rule decisions.
- Every decision emits correlation-aware audit evidence.
- Internal engines remain behind the hub adapter layer; customer request and response traffic is never routed directly to engines.

## Phase 3: Context And Agent Planning

Deliverables:

- Integrate `AIMemoryEngine` retrieval and workflow memory writes.
- Integrate `AIAgentFactory` Agent Studio planning and governed runtime.
- Create first Oracle automation workflow templates.
- Support customer prompt to agent plan to response synthesis.

Success criteria:

- Customer prompt can produce a governed agent/workflow plan with selected tools, memory context, risk controls, and next actions.

## Phase 4: Oracle Execution Plane

Deliverables:

- Integrate `AIOICEngine` dry-run and mock-server execution first.
- Integrate `AIAIDPENgine` catalog, RAG, Agent Hub, and MCP Gateway paths.
- Add workflow branching for OIC action versus AIDP data workflow.
- Add tool output classification and untrusted-content handling.

Success criteria:

- Hub can execute read-only and dry-run Oracle workflows across OIC and AIDP with evidence and rollback instructions.

## Phase 5: Production Hardening

Deliverables:

- Durable workflow store.
- Event bus and dead-letter queue.
- Distributed tracing.
- SLA, cost, and reliability dashboards.
- Tenant isolation tests.
- Approval console integration.
- Contract tests for every engine adapter.

Success criteria:

- Production-readiness report covers security, privacy, audit, latency, failure handling, tenant isolation, and rollback.

## Phase 6: Enterprise Scale

Deliverables:

- Multi-customer registry and entitlement model.
- Oracle product family workflow catalog.
- Agent marketplace integration.
- Regional deployment patterns.
- Cross-customer template learning without data leakage.
- Executive control tower for customer automation portfolios.

Success criteria:

- Hub supports reusable Oracle customer automation patterns while keeping each customer isolated by identity, tenant, memory, audit, and data residency controls.
