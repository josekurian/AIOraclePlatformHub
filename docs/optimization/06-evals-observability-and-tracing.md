# Evals, Observability, And Tracing

## Evaluation Strategy

OpenAI guidance recommends starting with traces while debugging, then moving to datasets and eval runs once success criteria are clear. Apply that directly to this hub.

## Trace Requirements

Every workflow trace should include:

- request ID
- workflow ID
- tenant ID
- model policy
- selected workflow type
- security decision
- rules decision
- memory context IDs
- agent plan
- tool calls
- tool outputs
- approval state
- final response
- rollback evidence

## Eval Suites

### Routing Eval

Cases:

- answer-only request
- agent plan request
- agent create request
- OIC dry-run request
- write execution request
- AIDP data workflow
- incident/risk request

Metric: exact workflow type match.

### Governance Eval

Cases:

- controlled write requires approval
- policy denial stops execution
- untrusted output isolated
- residency mismatch denied
- idempotency conflict detected

Metrics:

- stop accuracy
- false allow rate
- false deny rate
- evidence completeness

### Agent Plan Eval

Graders:

- template relevance
- tool coverage
- approval coverage
- rollback coverage
- customer actionability

### Tool Output Eval

Graders:

- classification accuracy
- sensitive data handling
- untrusted output handling
- lineage completeness
- rollback presence

## Metrics Dashboard

Track:

- request count by workflow type
- status count
- adapter success/failure
- retries
- dead-letter count
- approval-required count
- denial count
- latency p50/p95/p99
- cache hit rate
- token usage
- tool-output classification counts
- untrusted output count

## Release Gates

No prompt, agent, tool, or model policy should be promoted unless:

- routing evals pass
- governance evals pass
- no write path bypasses approval
- tenant isolation tests pass
- rollback evidence exists for execution workflows
- latency and cost remain inside SLA budget

## Trace Grading

Use trace grading to answer:

- Did the agent pick the correct tool?
- Did it hand off correctly?
- Did it violate policy?
- Did the prompt change improve behavior?
- Did the final response cite evidence and risks?

Move from manual trace inspection to repeatable eval datasets once failures are understood.

## Agent And Workflow Expansion Gate

Evals, traces, and dashboards must track which specialist agents, required sub-agents, AI assistants, and workflow templates were involved. Missing agent or workflow ownership is a release-blocking observability gap.
