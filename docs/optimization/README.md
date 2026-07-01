# AIOraclePlatformHub Optimization Library

This folder expands the phase 0-6 implementation into an enterprise optimization plan for AI, agent, integration, governance, and platform operations.

Source basis:

- OpenAI latest model guidance: GPT-5.5 is the current recommended model family for complex production workflows, tool-heavy agents, grounded assistants, long-context retrieval, and customer-facing workflows.
- OpenAI Responses API guidance: use Responses for reasoning, tool use, stateful workflows, hosted tools, structured outputs, prompt caching, and tool search.
- OpenAI Agents SDK guidance: use the SDK when the application owns orchestration, tool execution, handoffs, approvals, tracing, guardrails, and state.
- OpenAI evaluation guidance: start with traces for debugging, then move to repeatable datasets and eval runs.

## Files

| File | Purpose |
| --- | --- |
| `01-ai-advancement-strategy.md` | Current AI capability strategy and how it maps to this hub. |
| `02-openai-model-and-api-optimization.md` | Model, Responses API, reasoning, verbosity, structured outputs, and caching guidance. |
| `03-agent-architecture-and-skills.md` | Agent, assistant, skill, MCP, handoff, and workspace-agent design. |
| `04-prompt-and-schema-tuning.md` | Outcome-first prompt patterns, schema contracts, and prompt package tuning. |
| `05-tool-mcp-and-integration-optimization.md` | Tool catalog, tool search, MCP, OIC, AIDP, and safety optimization. |
| `06-evals-observability-and-tracing.md` | Eval flywheel, trace grading, dashboards, metrics, and regression gates. |
| `07-cost-latency-and-scale-tuning.md` | Caching, batching, model routing, token budgets, retries, and regional scaling. |
| `08-security-governance-and-risk-tuning.md` | Security, privacy, approval, audit, tenant isolation, and untrusted output controls. |
| `09-oracle-enterprise-capability-expansion.md` | Oracle product-family workflows and enterprise expansion roadmap. |
| `10-implementation-backlog.md` | Prioritized backlog to turn these optimizations into code. |
| `11-openai-sources.md` | OpenAI source notes used by the optimization library. |
| `12-agent-and-workflow-expansion-requirements.md` | Mandatory rule for continuously adding AI agents, sub-agents, assistants, and workflows. |
| `13-sub-agent-and-assistant-catalog.md` | Required sub-agent and AI assistant catalog by platform domain. |
| `14-ai-workflow-tuning-playbook.md` | Workflow lifecycle, decomposition, orchestration, and promotion tuning. |
| `15-data-rag-and-memory-tuning.md` | Retrieval, grounding, lineage, memory, and context-window optimization. |
| `16-performance-reliability-and-resilience-tuning.md` | Latency, throughput, retries, fallbacks, and failure-mode tuning. |
| `17-product-and-user-experience-tuning.md` | Customer-facing answer, approval, dashboard, and operator UX tuning. |
| `18-deployment-release-and-continuous-optimization.md` | Release, deployment, canary, rollback, and continuous optimization controls. |

## Operating Principle

Keep `AIOraclePlatformHub` as the governance and orchestration layer. Do not copy engine internals into the hub. Add new features through contracts, registries, adapters, policies, and tests.

## Mandatory Expansion Requirement

Every optimization, tuning, roadmap, and implementation change must evaluate whether the platform needs additional:

- AI agents
- required sub-agents
- AI assistants
- AI workflows
- workflow templates
- skills and prompt packages
- tools, MCP servers, and integration adapters
- evals, traces, dashboards, and governance checks

If a new capability touches an Oracle product family, tenant workflow, security boundary, integration path, data workflow, approval path, or customer-facing answer, the implementation must add or update the relevant agent definitions and workflow templates instead of leaving the capability as an undocumented ad hoc behavior.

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
