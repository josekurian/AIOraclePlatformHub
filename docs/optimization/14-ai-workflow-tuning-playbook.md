# AI Workflow Tuning Playbook

## Workflow Types

Support these workflow types as first-class templates:

- request classification
- answer-only grounded response
- agent planning
- agent creation
- assistant creation
- integration discovery
- integration dry-run
- integration execution
- data workflow
- approval package
- rollback package
- incident and risk triage
- customer readiness summary
- optimization review

## Tuning Dimensions

| Dimension | Tuning Method |
| --- | --- |
| Accuracy | Add eval cases, schemas, and examples for the workflow family. |
| Safety | Add security, approval, rollback, and tenant-isolation checks. |
| Speed | Tune model routing, prompt caching, tool loading, and batching. |
| Cost | Use smaller reasoning effort, cached prefixes, and tool search. |
| Reliability | Add idempotency, retries, circuit breakers, and replay. |
| Explainability | Require evidence IDs, deterministic decisions, and unresolved risks. |

## Workflow Decomposition

Break large outcomes into stable stages:

1. Normalize request.
2. Resolve tenant and entitlement context.
3. Classify intent and risk.
4. Build context pack.
5. Select agents, sub-agents, assistants, tools, and workflows.
6. Run dry-run or read-only checks.
7. Request approval for controlled writes.
8. Execute approved steps.
9. Validate outputs and rollback readiness.
10. Synthesize final evidence-backed response.
11. Emit traces, metrics, eval candidates, and memory updates.

## Promotion Rule

A workflow template can be promoted only when it has passing evals, representative traces, clear rollback behavior, tenant isolation checks, and dashboards for cost, latency, failure rate, approval rate, and customer outcome quality.

