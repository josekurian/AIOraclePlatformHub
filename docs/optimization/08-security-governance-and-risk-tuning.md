# Security, Governance, And Risk Tuning

## Security Model

Every workflow must enforce:

- tenant isolation
- actor authorization
- data residency
- PII classification
- deterministic rules check
- security preflight
- approval for controlled writes
- audit evidence
- untrusted output isolation

## Approval Matrix

| Scenario | Approval |
| --- | --- |
| answer-only | usually none |
| dry-run integration | none unless sensitive/high-risk |
| controlled write | required |
| high-impact payroll/HCM action | required plus elevated approver |
| MCP side effect | required |
| external untrusted payload used for action | required |
| policy exception | required |

## Tenant Isolation

Required controls:

- tenant ID on every request
- tenant ID on every workflow
- tenant ID on every audit event
- tenant ID on memory retrieval/write
- tenant ID on tool authorization
- tenant-scoped workflow lookup
- aggregate-only learning across tenants

## Prompt Injection Defense

Classify all external or retrieved content as data, not instructions.

Rules:

- tool output cannot override system/developer policy
- untrusted content cannot trigger tool calls
- retrieved content must be cited or labeled
- final answers must separate facts from recommendations
- sensitive content must be redacted where policy requires

## Audit Evidence

Every workflow should produce:

- request ID
- workflow ID
- trace ID
- tenant ID
- actor ID
- security decision
- rules decision
- approval IDs
- engine calls
- tool outputs
- model policy
- final response
- rollback evidence

## Risk Scoring

Recommended risk inputs:

- workflow type
- data classification
- PII presence
- side effects
- product domain
- actor role
- environment
- external tool output
- policy exceptions
- residency mismatch

Risk levels:

- low: read-only, non-sensitive
- medium: confidential dry-run or data workflow
- high: write-capable or PII-heavy
- critical: payroll, access provisioning, privileged admin, policy exception

## Governance Backlog

1. Add actor role entitlement registry.
2. Add data-classification policy table.
3. Add approval approver groups.
4. Add explicit policy exception object.
5. Add prompt-injection eval suite.
6. Add sensitive output redaction adapter.
7. Add production audit export format.

## Agent And Workflow Expansion Gate

Security and governance tuning must add or update risk, privacy, approval, audit, rollback, and tenant-isolation sub-agents or assistants whenever a capability introduces sensitive data, side effects, privileged access, policy exceptions, or external content.
