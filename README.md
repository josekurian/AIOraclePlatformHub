# AIOraclePlatformHub

AIOraclePlatformHub is the proposed enterprise middleware hub for Oracle customer AI automation requests. It receives customer prompts, normalizes them into governed work orders, coordinates specialist engines, and returns evidence-backed final responses.

The current project started from the hand-drawn architecture in `OraclePlatformHub.jpeg`. This repository now defines the target architecture for turning that concept into a runnable hub that coordinates:

- `AIAgentFactory` for agent, workflow, MCP, tool, and prompt-package creation.
- `AISecurityEngine` for security supervision, identity, approval, risk, audit, and runtime controls.
- `AIRulesEngineO` for deterministic rule evaluation, policy simulation, and rule-governed recommendations.
- `AIMemoryEngine` for customer, workflow, semantic, procedural, and enterprise memory.
- `AIOICEngine` for Oracle Integration Cloud and Fusion application actions.
- `AIAIDPENgine` for Oracle AI Data Platform, catalog, Agent Hub, MCP Gateway, RAG, SQL, MLOps, and data workflows.

## Architecture Documents

- [Target Architecture](docs/target-architecture.md)
- [Service Contracts](docs/service-contracts.md)
- [Implementation Roadmap](docs/implementation-roadmap.md)
- [Optimization Library](docs/optimization/README.md)

## Phase 6 Runtime Baseline

The repository now includes a runnable FastAPI baseline under `src/aioracleplatformhub`:

- Typed common request and response envelopes.
- Deterministic request classification.
- Mock adapters for all six common middleware services and engines.
- Built-in workspace agent, AI agent, and AI assistant catalog entries.
- Local file-backed workflow state with idempotency handling.
- JSONL audit events for workflow starts, engine calls, replay, and completion.
- Adapter registry metadata in `config/adapter-registry.json`.
- Governance preflight with policy-denial stop conditions.
- Approval-required state that blocks write-capable engines until approval exists.
- Idempotency conflict detection for reused keys with different request payloads.
- AIMemoryEngine context retrieval and workflow outcome writeback for completed planning paths.
- AIAgentFactory governed planning output with Oracle workflow templates.
- Response synthesis that separates memory context, agent plan, governance controls, and next actions.
- AIOICEngine dry-run and mock execution evidence with rollback instructions.
- AIAIDPENgine catalog, RAG, SQL, Agent Hub, and MCP Gateway mock paths.
- Tool output classification for read, sensitive, external, trusted, and untrusted outputs.
- Local event bus and dead-letter queue JSONL files.
- Bounded adapter retries with trace IDs and in-process metrics.
- Production-readiness report covering security, privacy, audit, latency, failure handling, tenant isolation, and rollback.
- Multi-customer registry with tenant entitlement, product, environment, and data-residency checks.
- Oracle product-family workflow catalog and agent marketplace draft listings.
- Regional deployment patterns, aggregate-only template learning, and executive control tower.
- Customer-facing dashboard at `/` for request testing, readiness, catalog, metrics, enterprise views, workflow history, MCP servers, and tool registry search.
- Governed MCP and tool registry covering hub, security, rules, memory, agent factory, OIC, Fusion HCM, Fusion ERP, Fusion SCM, AIDP, approval, and observability namespaces.
- Tool metadata for side effects, approval requirements, output classification, idempotency, retry safety, MCP server ownership, and common error modes.
- Tool authorization endpoint for write gating, dry-run planning, approval routing, and sensitive-output residency checks.
- Endpoints for `/health`, `/`, `/v1/requests`, `/v1/workflows`, `/v1/workflows/{workflow_id}`, `/v1/catalog`, `/v1/metrics`, `/v1/readiness`, `/v1/customers`, `/v1/product-families`, `/v1/agent-marketplace`, `/v1/deployment-patterns`, `/v1/template-learning`, `/v1/control-tower`, `/v1/tools`, `/v1/tools/{tool_id}`, `/v1/tools/{tool_id}/authorize`, and `/v1/mcp-servers`.

Run locally:

```bash
python3 -m pip install -e ".[dev]"
python3 -m uvicorn aioracleplatformhub.api:app --reload
```

Run with PostgreSQL-backed persistence:

```bash
python3 -m pip install -e ".[dev,postgres]"
export AIORACLE_POSTGRES_DSN="postgresql://user:password@localhost:5432/aioracleplatformhub"
python3 -m uvicorn aioracleplatformhub.api:app --reload
```

When `AIORACLE_POSTGRES_DSN` or `DATABASE_URL` is set, workflow state, idempotency keys,
audit events, event bus records, and dead-letter records are stored in PostgreSQL. The app
creates the required tables on startup by default; set `AIORACLE_POSTGRES_INIT_SCHEMA=false`
when schema migration is managed externally.

Run tests:

```bash
python3 -m pytest
```

## Core Design Principle

AIOraclePlatformHub should not become another copy of the individual engines. It should be the control and routing layer that applies identity, policy, memory, orchestration, and response synthesis while each engine remains the source of truth for its own domain.

## Optimization Expansion

The optimization library expands the hub with guidance for latest OpenAI model strategy, Responses API usage, Agents SDK adoption, skills, MCP, tool search, prompt/schema tuning, evals, tracing, cost and latency controls, governance, and Oracle enterprise workflow expansion.

Start with:

- [AI Advancement Strategy](docs/optimization/01-ai-advancement-strategy.md)
- [OpenAI Model And API Optimization](docs/optimization/02-openai-model-and-api-optimization.md)
- [Agent Architecture And Skills](docs/optimization/03-agent-architecture-and-skills.md)
- [Implementation Backlog](docs/optimization/10-implementation-backlog.md)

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
