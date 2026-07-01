# Product And User Experience Tuning

## Customer Response Standards

Customer-facing responses must be short, evidence-backed, and operationally useful. They must separate:

- verified facts
- deterministic policy decisions
- AI-generated recommendations
- tool outputs
- approval state
- unresolved risks
- next actions

## Operator Experience

Operational screens and summaries should prioritize:

- current workflow state
- blocked approvals
- risk level
- affected tenant and product family
- tool calls and evidence
- retry and rollback actions
- cost and latency indicators

## Required Assistants

- `customer_success_agent.v1`
- `evidence_synthesizer_assistant.v1`
- `approval_package_assistant.v1`
- `executive_summary_assistant.v1`
- `operator_triage_assistant.v1`

## UX Tuning Checks

Run checks for:

- answer clarity
- missing evidence
- excessive length
- unclear approval request
- ambiguous next action
- hidden risk
- inaccessible dashboard state
- inconsistent workflow names

