# Prompt And Schema Tuning

## Outcome-First Prompting

Use concise prompts that define:

- expected outcome
- success criteria
- allowed side effects
- approval boundaries
- evidence requirements
- output schema
- stopping conditions

Avoid long procedural scripts unless the order is mandatory. Let the model choose the path when policy permits.

## Prompt Package Structure

```text
prompt_packages/
  integration_dry_run.v1/
    system.md
    developer.md
    output_schema.json
    examples.jsonl
    eval_cases.jsonl
  data_workflow.v1/
  incident_or_risk.v1/
```

Recommended prompt order:

1. Stable hub contract.
2. Stable governance policy.
3. Stable schema.
4. Stable examples.
5. Dynamic tenant context.
6. Dynamic user request.
7. Dynamic memory and tool outputs.

This order improves prompt caching because stable prefixes stay identical across requests.

## Schema-First Contracts

Prefer schema enforcement over prompt wording.

Use Pydantic models for:

- intent classification
- agent plan
- approval package
- tool authorization
- final response
- risk finding
- rollback package

Then export schemas for OpenAI Structured Outputs.

## Tuning Rubrics

### Intent Classification

Pass criteria:

- correct `workflow_type`
- correct write/dry-run distinction
- correct data workflow vs OIC workflow
- correct incident/risk detection
- no cross-tenant assumptions

### Agent Plan

Pass criteria:

- uses correct Oracle product template
- includes selected agents and tools
- identifies approvals and rollback
- includes memory context used
- distinguishes facts from recommendations

### Final Response

Pass criteria:

- concise customer-facing summary
- deterministic decisions separated from model recommendations
- evidence IDs included
- unresolved risks explicit
- no untrusted tool output treated as fact

## Prompt Optimization Loop

1. Collect representative prompts and outcomes.
2. Add model graders for routing, relevance, coverage, governance, and style.
3. Add human review for high-risk examples.
4. Optimize prompts only after failure modes are understood.
5. Compare old vs new prompts on a held-out eval set.
6. Promote prompt package only if quality improves without governance regression.

## Anti-Patterns

- Encoding JSON schema only in prose.
- Mixing tenant-specific data into reusable prompt examples.
- Adding the current date globally when the model already knows UTC date.
- Raising reasoning effort to fix unclear prompts.
- Loading all tools into every prompt.
- Letting untrusted external output enter final facts.

## Agent And Workflow Expansion Gate

Prompt and schema tuning must include the affected agents, required sub-agents, AI assistants, workflow templates, skills, and eval cases. Do not tune a prompt for a new capability without registering the capability as a versioned agent or workflow asset.
