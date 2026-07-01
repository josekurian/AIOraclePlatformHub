# OpenAI Source Notes

These notes capture the official OpenAI documentation used to shape this optimization library.

## Latest Model Guidance

The current OpenAI latest-model page identifies `gpt-5.5` as the current model family and recommends it for complex production workflows, tool-heavy agents, grounded assistants, long-context retrieval, coding, and customer-facing workflows.

Project implication:

- Use `gpt-5.5` as the target default model family for future OpenAI-backed runtime work.
- Start with `reasoning.effort=medium`, then tune lower or higher based on evals.
- Use `text.verbosity` intentionally instead of relying on prompt wording alone.

Source: `https://developers.openai.com/api/docs/guides/latest-model.md`

## Responses API And Tools

OpenAI tool guidance covers hosted tools, function calling, tool search, and remote MCP servers. It notes that tool search can defer tool definitions and load relevant tools at runtime.

Project implication:

- Expand `config/adapter-registry.json` into a namespace-based tool registry.
- Use deferred tool loading for large Oracle and customer-specific tool catalogs.
- Put tool usage rules in tool descriptions: side effects, approval needs, retry safety, and error modes.

Source: `https://developers.openai.com/api/docs/guides/tools`

## Agents SDK

OpenAI Agents SDK guidance recommends the SDK when the application owns orchestration, tool execution, approvals, handoffs, guardrails, tracing, and state.

Project implication:

- Keep FastAPI as the hub API.
- Place Agents SDK orchestration behind `AIAgentFactoryAdapter`.
- Use the SDK for specialist agents, handoffs, guardrails, human review, and traces.

Source: `https://developers.openai.com/api/docs/guides/agents`

## Tracing

OpenAI tracing guidance says traces can include the workflow, model calls, tool calls, handoffs, guardrails, and custom spans, and should feed evaluation once debugging matures.

Project implication:

- Map current `trace_ids` to OpenAI trace IDs once the Agents SDK is integrated.
- Use traces first for debugging and then for trace grading.

Source: `https://developers.openai.com/api/docs/guides/agents/integrations-observability#tracing`

## Structured Outputs

OpenAI Structured Outputs guidance says schema-backed outputs improve type safety, explicit refusal handling, and reduce prompt burden.

Project implication:

- Use Pydantic models as the source of truth.
- Generate JSON Schema for model outputs.
- Prefer Structured Outputs over JSON mode for classifications, plans, risk findings, and final response packages.

Source: `https://developers.openai.com/api/docs/guides/structured-outputs`

## Prompt Caching

OpenAI prompt caching guidance says cache hits require exact prompt prefix matches; static instructions and examples should come first, dynamic user-specific data last. It also recommends `prompt_cache_key` for shared prefixes.

Project implication:

- Keep prompt packages stable at the prefix.
- Put tenant/request/memory/tool data at the end.
- Track cached tokens and cache hit rates.

Source: `https://developers.openai.com/api/docs/guides/prompt-caching`

## Agent Evals

OpenAI agent eval guidance recommends traces for debugging workflow behavior, then datasets and eval runs for repeatability.

Project implication:

- Start with trace inspection for each workflow family.
- Promote to JSONL eval datasets and model graders for routing, tool choice, handoffs, guardrails, and final response quality.

Source: `https://developers.openai.com/api/docs/guides/agent-evals`
