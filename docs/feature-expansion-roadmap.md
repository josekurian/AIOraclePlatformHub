# AIOraclePlatformHub Feature Expansion Roadmap

This roadmap turns the phase 0-6 baseline and optimization library into the next implementation sequence.

## Expansion Wave 1: OpenAI Runtime Foundation

- Add model policy registry.
- Add OpenAI Responses adapter interface.
- Add structured output schemas from Pydantic contracts.
- Add prompt package folders.
- Add prompt cache key tracking.
- Add token, reasoning, cache, and latency metrics.

## Expansion Wave 2: Agent Runtime

- Add Agents SDK runtime behind `AIAgentFactoryAdapter`.
- Add workspace orchestrator agent v2.
- Add OIC, HCM, AIDP, security, rules, and memory specialist agents.
- Add skill bundle directories for Oracle playbooks.
- Add trace mapping to OpenAI traces.

## Expansion Wave 3: Tool And MCP Layer

- Expand adapter registry into a tool namespace registry.
- Add tool side-effect metadata.
- Add tool authorization decisions.
- Add MCP gateway registry.
- Add tool-search/deferred-loading strategy.
- Add untrusted output tests for each tool namespace.

## Expansion Wave 4: Evaluation System

- Add JSONL eval datasets.
- Add model graders for routing, governance, tool choice, and response quality.
- Add trace grading workflow.
- Add prompt optimization workflow.
- Add CI gates for eval regression.

## Expansion Wave 5: Oracle Workflow Depth

- Add Fusion HCM onboarding, payroll, and transfer templates.
- Add Fusion ERP invoice, supplier, journal, and close templates.
- Add OIC mock server and replay store.
- Add AIDP lineage and read-only SQL mocks.
- Add approval console APIs.

## Expansion Wave 6: Production Scale

- Replace local JSON files with durable database tables.
- Add worker queue and event bus backend.
- Add dead-letter replay tooling.
- Add OpenTelemetry export.
- Add per-tenant budgets and SLA dashboards.
- Add regional deployment configs.

## Expansion Wave 7: Enterprise Control Tower

- Add portfolio ROI metrics.
- Add automation savings estimates.
- Add risk heatmaps.
- Add agent marketplace publication workflow.
- Add template-learning promotion workflow.
- Add customer success readiness reports.
