# Data, RAG, And Memory Tuning

## Goals

Data and memory tuning must improve grounded answers while preserving tenant isolation, data residency, lineage, and auditability.

## Retrieval Tuning

- Prefer scoped retrieval over broad search.
- Store source IDs, lineage IDs, tenant IDs, and freshness timestamps.
- Separate customer-provided facts, system records, model summaries, and tool outputs.
- Use reranking for high-value enterprise answers.
- Require citations or evidence IDs for operational recommendations.
- Reject retrieved content that violates tenant, residency, or entitlement policy.

## Memory Tuning

Use memory only when it improves workflow continuity or customer outcome quality.

| Memory Type | Use |
| --- | --- |
| Working | Current workflow state and open decisions. |
| Episodic | Prior request outcomes and approval history. |
| Semantic | Stable domain facts and customer configuration summaries. |
| Procedural | Reusable workflow playbooks and rollback patterns. |
| Organizational | Tenant-approved standards, policies, and preferences. |

## Required Assistants

- `context_pack_assistant.v1`
- `retrieval_quality_assistant.v1`
- `lineage_summary_assistant.v1`
- `sql_guardrail_assistant.v1`
- `memory_writeback_assistant.v1`

## Quality Gates

No data/RAG workflow ships without retrieval evals, answer-grounding evals, SQL safety tests, lineage checks, stale-data checks, and tenant-isolation tests.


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
