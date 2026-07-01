# Cost, Latency, And Scale Tuning

## Optimization Levers

| Lever | Effect |
| --- | --- |
| Prompt caching | Lower latency and input-token cost for repeated long prefixes. |
| Reasoning effort routing | Lower cost by using high reasoning only where evals justify it. |
| Tool search | Lower token usage by loading only relevant tools. |
| Structured outputs | Fewer retries and parser failures. |
| Batching | Lower overhead for bulk catalog/risk jobs. |
| Async workflows | Better user experience for long-running operations. |
| Regional deployment | Lower latency and better data residency alignment. |

## Prompt Cache Design

Static prefix:

- hub mission
- governance rules
- output schema
- stable examples
- tool namespace descriptions

Dynamic suffix:

- tenant
- actor
- user prompt
- memory context
- tool outputs

Target cache keys:

```text
oph:v1:classification
oph:v1:agent-plan
oph:v1:oic-dry-run
oph:v1:aidp-data-workflow
oph:v1:risk
```

## Latency Budgets

| Workflow | Target |
| --- | --- |
| `/health` | < 50 ms |
| request classification | < 500 ms |
| answer-only | < 3 sec |
| agent plan | < 8 sec |
| integration dry-run | < 15 sec |
| data workflow | < 20 sec |
| incident/risk | async if > 20 sec |

## Model Routing

Do not use the strongest configuration for every task.

| Task | Reasoning | Verbosity |
| --- | --- | --- |
| classify | low | low |
| route tools | low | low |
| synthesize final | medium | medium |
| generate agent plan | medium | medium |
| investigate risk | high | medium |
| batch summarize | low | low |

## Retry Policy

Use bounded retries:

- read-only tool: 2-3 attempts
- idempotent write dry-run: 2 attempts
- non-idempotent write: no automatic retry without idempotency key
- model call: retry transient transport errors only

## Scale Architecture

Production target:

- API service
- workflow worker pool
- durable workflow DB
- event bus
- dead-letter queue
- object store for evidence
- metrics/tracing backend
- regional deployment partitions

## Cost Governance

Add per-tenant budgets:

- daily token budget
- monthly spend budget
- max reasoning effort
- max concurrent workflows
- max tool calls per workflow
- approval escalation when budget exceeded

## Agent And Workflow Expansion Gate

Cost, latency, and scale tuning must identify whether a workflow needs a dedicated specialist agent, sub-agent, assistant, or workflow template to reduce prompt size, tool load, retries, latency, or operational risk.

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
