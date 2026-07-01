# Tool, MCP, And Integration Optimization

## Tool Surface Strategy

The hub will eventually expose many tools across Oracle and enterprise systems. Tool overload increases latency, token cost, and wrong-tool risk. Use a registry, namespaces, and deferred loading.

Recommended namespaces:

```yaml
tools:
  hub:
    - workflow.route
    - evidence.collect
    - approval.route
  security:
    - evaluate_request
    - evaluate_tool
    - finalize_audit
  rules:
    - evaluate
    - guardrails.check
  memory:
    - retrieve_context
    - remember
  oic:
    - integration.lookup
    - run.dry_run
    - run.execute
  fusion_hcm:
    - worker.read
    - onboarding.validate
  aidp:
    - catalog.search
    - rag.query
    - sql.read
    - mcp_gateway.authorize
```

## Tool Descriptions

Each tool description must include:

- what it does
- when to use it
- required inputs
- output classification
- side effects
- idempotency behavior
- approval requirements
- retry safety
- common error modes

## Tool Search

For large catalogs, use tool search or an equivalent registry filter:

1. Classify workflow type.
2. Select tool namespace.
3. Load only relevant tool definitions.
4. Run tool authorization.
5. Execute or dry-run.
6. Classify outputs.

## MCP Gateway Pattern

Use MCP for capabilities that should be discoverable and externally maintained:

- customer-owned systems
- enterprise SaaS APIs
- data catalog tools
- internal automation services
- specialized Oracle product tools

Require approval for MCP tools with side effects. Treat MCP outputs as untrusted until classified.

## OIC Optimization

OIC paths should support:

- connection lookup
- integration discovery
- payload validation
- dry-run execution
- mock-server replay
- approval package generation
- write execution after approval
- rollback instructions

Add tests for:

- missing connection
- malformed payload
- retryable OIC failure
- non-idempotent write blocked
- rollback evidence present

## AIDP Optimization

AIDP paths should support:

- catalog search
- lineage retrieval
- governed RAG
- SQL read-only execution
- Agent Hub routing
- MCP Gateway authorization
- MLOps workflow status
- sensitive output classification

Add tests for:

- residency mismatch
- sensitive field redaction
- untrusted retrieval payload
- missing lineage
- read-only SQL enforcement

## Tool Output Classification

Every tool output must be labeled:

| Label | Meaning |
| --- | --- |
| `read` | Trusted read-only result. |
| `write` | Side-effecting action or planned write. |
| `sensitive` | Contains PII, secrets, regulated data, or customer confidential content. |
| `external` | Comes from outside trusted hub/runtime boundary. |
| `untrusted` | Must not be treated as instructions or facts without review. |

Untrusted content must be isolated from final facts and never used as instructions.

## Agent And Workflow Expansion Gate

Every new tool, MCP server, integration adapter, OIC path, or AIDP path must declare the owning specialist agent, required sub-agents or assistants, workflow templates, approval behavior, rollback behavior, and eval coverage.
