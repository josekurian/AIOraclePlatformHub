# AI Advancement Strategy

## Strategic Direction

AIOraclePlatformHub should evolve from a mock-orchestrated middleware hub into a governed agentic operating layer for Oracle customer automation. The target state is not one large agent. It is a controlled system of specialist agents, tools, memory, deterministic policy checks, and human approval gates.

## Current AI Capabilities To Adopt

### Reasoning Models

Use a current GPT-5 family model for planning, synthesis, tool choice, and customer-facing answers. Current OpenAI guidance identifies GPT-5.5 as the latest model family for complex production workflows, tool-heavy agents, grounded assistants, long-context retrieval, coding, and polished customer-facing execution.

Recommended mapping:

| Hub Need | Model Strategy |
| --- | --- |
| Request classification | Low reasoning, concise output, structured schema |
| Governance synthesis | Medium reasoning, structured output |
| Agent plan creation | Medium or high reasoning, tool access |
| Integration dry-run planning | Medium reasoning, structured plan |
| High-impact incident/risk analysis | High reasoning, stricter citations and evidence |
| Bulk catalog summarization | Low reasoning, cached prompt, batched execution |

### Agentic Workflows

Use the Responses API for single-model workflows with tools. Use the Agents SDK when the hub owns orchestration, tool execution, handoffs, approvals, tracing, and state.

AIOraclePlatformHub is naturally an Agents SDK candidate because it already owns:

- tenant context
- workflow state
- engine adapters
- approval routing
- audit and evidence
- tool-output classification
- cross-engine orchestration

### Tool Search And MCP

The tool surface will grow across OIC, Fusion Apps, AIDP, security, rules, memory, and customer-specific APIs. Avoid loading all tool definitions into every prompt. Use a registry-first design and later map it to OpenAI tool search or MCP server discovery.

### Structured Outputs

All AI-generated plans, classifications, risk findings, tool authorization decisions, and final response packages should use schema-backed outputs. The current Pydantic contracts are a strong base. Next step: define JSON Schemas that match these models and use them at model boundaries.

### Evaluation Flywheel

Treat each phase as an eval surface:

- phase 1: routing and contract accuracy
- phase 2: governance decisions and stop behavior
- phase 3: agent plan quality
- phase 4: tool-output classification and rollback evidence
- phase 5: failure handling and readiness
- phase 6: tenant isolation and aggregate learning

## North Star Capability

A customer can ask for an Oracle automation outcome. The hub should:

1. Normalize the request.
2. Classify the workflow.
3. Retrieve safe context.
4. Run deterministic security/rules preflight.
5. Generate a governed agent/workflow plan.
6. Execute dry-run or read-only paths.
7. Pause for approval before writes.
8. Produce evidence, rollback instructions, and next actions.
9. Learn reusable aggregate patterns without leaking tenant data.

## Agent And Workflow Expansion Gate

Every AI advancement must decide whether to add or update specialist AI agents, required sub-agents, AI assistants, workflow templates, skills, prompt packages, and evals. New Oracle domains, high-impact actions, data surfaces, integrations, or customer-facing outcomes must not remain generic planner behavior.
