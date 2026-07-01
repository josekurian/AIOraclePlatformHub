# OpenAI Model And API Optimization

## Recommended API Surface

Use the Responses API for model calls because the hub needs reasoning, structured outputs, tool calls, hosted tools, MCP, prompt caching, and state handling.

Use the Agents SDK when moving from mock adapters to code-first specialist agents because the SDK is designed for application-owned orchestration, handoffs, guardrails, tracing, approvals, and state.

## Model Defaults

Recommended default model policy:

```yaml
default_model: gpt-5.5
model_routing:
  classification:
    model: gpt-5.5
    reasoning_effort: low
    verbosity: low
  governed_plan:
    model: gpt-5.5
    reasoning_effort: medium
    verbosity: medium
  high_impact_risk:
    model: gpt-5.5
    reasoning_effort: high
    verbosity: medium
  bulk_summarization:
    model: gpt-5.5
    reasoning_effort: low
    verbosity: low
```

Do not hard-code model names throughout the codebase. Add one `model_policy` registry and inject it into agents/adapters.

## Reasoning Effort

Use the lowest reasoning effort that passes evals.

| Effort | Use |
| --- | --- |
| `none` | Extremely fast classification without tool use. |
| `low` | Normal classification, short extraction, simple routing. |
| `medium` | Default planning and synthesis. |
| `high` | Complex risk, multi-engine plans, ambiguous incidents. |
| `xhigh` | Offline evals or hardest asynchronous planning tasks only. |

Higher effort can increase cost and latency and may over-plan if the task lacks clear stopping rules.

## Verbosity

Separate reasoning quality from final answer length. Use:

- `low` for machine-to-machine outputs and dashboards.
- `medium` for customer-facing summaries.
- `high` only for long-form architecture reports and executive narratives.

## Structured Outputs

Use Structured Outputs for:

- `WorkflowType` classification
- `GovernanceBlock`
- `ExecutionBlock`
- `EvidenceBlock`
- agent plan generation
- tool authorization decisions
- risk findings
- approval packages

Implementation target:

```python
class AgentPlanOutput(BaseModel):
    template_id: str
    stages: list[str]
    tools: list[str]
    risk_controls: list[str]
    approval_required: bool
    rollback_plan: list[str]
```

Use Pydantic as the single source of truth, then generate JSON Schema for the OpenAI request.

## Prompt Caching

Prompt caching can reduce latency and input-token cost for long repeated prompts. Structure model inputs like this:

1. Static system contract.
2. Static tool and schema definitions.
3. Static examples.
4. Tenant-safe policy pack.
5. Dynamic request context.
6. Dynamic memory/tool results.

Use stable `prompt_cache_key` values by workflow family:

```text
oph:agent-plan:v1
oph:integration-dry-run:v1
oph:data-workflow:v1
oph:risk-analysis:v1
```

Track:

- cached tokens
- end-to-end latency
- model latency
- cache hit rate
- prompt version

## State Handling

For multi-turn workflows:

- Prefer `previous_response_id` when OpenAI owns state.
- If the hub stores state, persist returned output items needed for continuation.
- Preserve model state metadata needed for replay.
- Compact long workflows by preserving completed actions, open risks, IDs, tool outcomes, and next goal.

## Model Policy Backlog

1. Add `config/model-policy.json`.
2. Add `ModelPolicy` Pydantic contracts.
3. Add a model adapter boundary separate from engine adapters.
4. Add evals for low vs medium vs high reasoning.
5. Log model usage, cached tokens, reasoning tokens, and latency.

## Agent And Workflow Expansion Gate

Any model, API, reasoning, verbosity, or caching change must check whether routing should create or update specialist AI agents, required sub-agents, AI assistants, workflow templates, prompt packages, and eval coverage for the affected workflow family.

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
