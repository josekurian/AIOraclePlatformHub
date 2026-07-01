# AIOraclePlatformHub Target Architecture

## Executive Summary

AIOraclePlatformHub is the enterprise middleware hub for Oracle customer AI automation requests. It receives prompts, APIs, events, and application requests from Oracle customers, converts them into governed work orders, coordinates common AI middleware services, executes approved Oracle workflows, and returns final evidence-backed responses.

The hub is not intended to replace the existing engines. It is the cross-engine orchestration layer that connects customer intent to the right security, rules, memory, agent, integration, and data-platform capabilities.

## Architecture Inputs Reviewed

The source diagram, `OraclePlatformHub.jpeg`, shows a customer-facing Oracle Customer Integration Hub that coordinates with:

- `AIAgentFactory`
- `AISecurityEngine`
- `AIRulesEngineO`
- `AIMemoryEngine`
- `AIOICEngine`
- `AIAIDPENgine`
- Oracle SaaS, PaaS, OCI, and on-premise systems

The `AIOraclePlatformHub` directory initially contained only the diagram image. The surrounding projects already contain mature architecture, docs, runtime folders, registries, agents, tests, OpenAPI assets, and governance concepts. The target design therefore treats `AIOraclePlatformHub` as a contract-first orchestration layer above those engines.

## Architecture Goals

- Provide one governed Oracle customer automation entry point.
- Ensure all external requests and responses enter and leave through `AIOraclePlatformHub`; internal engines are never externally addressed.
- Route each request to the right domain engines without duplicating their logic.
- Support prompts, APIs, webhooks, events, schedules, Oracle app UI actions, and external agent calls.
- Enforce tenant isolation, identity, entitlement, policy, security, approval, audit, data residency, and tool governance.
- Run hub-owned internal governance agents to verify and correct boundary, security, and compliance posture before internal engine routing.
- Coordinate AI agents, sub-agents, assistants, MCP servers, OpenAPI tools, OIC integrations, and AIDP data workflows.
- Produce final responses that separate facts, deterministic rule decisions, AI-generated recommendations, tool outputs, approvals, evidence, and unresolved risks.

## Target Logical Architecture

```mermaid
flowchart TB
    subgraph CUSTOMERS["Oracle Customers and Channels"]
        CHAT["Prompt / Chat"]
        API["Customer API"]
        APP["Oracle App UI"]
        EVENT["Event / Scheduler"]
        EXTAGENT["External AI Agent"]
    end

    subgraph HUB["AIOraclePlatformHub"]
        GW["Customer Request Gateway"]
        ID["Identity, Tenant, Entitlement Context"]
        NORM["Prompt Normalizer and Intent Classifier"]
        ORCH["Hub Orchestrator"]
        PLAN["Workflow Planner"]
        STATE["Workflow State and Correlation"]
        APPROVAL["Approval Router"]
        SYNTH["Evidence-backed Response Synthesizer"]
        OBS["Observability, Audit, Metering"]
    end

    subgraph GOVERNANCE["Governance and Control Plane"]
        SECURITY["AISecurityEngine"]
        RULES["AIRulesEngineO"]
        MEMORY["AIMemoryEngine"]
    end

    subgraph FACTORY["Agent and Tool Plane"]
        AGENTFACTORY["AIAgentFactory"]
        AGENTS["AI Agents, Sub-Agents, Assistants"]
        MCP["MCP Servers and Tool Registry"]
        OPENAPI["OpenAPI Tool Registry"]
    end

    subgraph ORACLE["Oracle Execution and Data Plane"]
        OIC["AIOICEngine"]
        AIDP["AIAIDPENgine"]
        SAAS["Oracle Fusion SaaS: ERP, HCM, SCM, EPM, CX"]
        PAAS["Oracle PaaS and OCI Services"]
        ONPREM["Customer On-Prem and External Systems"]
    end

    CHAT --> GW
    API --> GW
    APP --> GW
    EVENT --> GW
    EXTAGENT --> GW

    GW --> ID --> NORM --> ORCH
    ORCH --> PLAN
    ORCH --> STATE
    ORCH --> APPROVAL
    ORCH --> SECURITY
    ORCH --> RULES
    ORCH --> MEMORY
    ORCH --> AGENTFACTORY

    AGENTFACTORY --> AGENTS
    AGENTFACTORY --> MCP
    AGENTFACTORY --> OPENAPI
    AGENTS --> OIC
    AGENTS --> AIDP
    MCP --> OIC
    MCP --> AIDP
    OPENAPI --> OIC
    OPENAPI --> AIDP

    OIC --> SAAS
    OIC --> PAAS
    OIC --> ONPREM
    AIDP --> PAAS
    AIDP --> SAAS

    SECURITY --> OBS
    RULES --> OBS
    MEMORY --> OBS
    AGENTFACTORY --> OBS
    OIC --> OBS
    AIDP --> OBS

    ORCH --> SYNTH
    SYNTH --> GW
```

## Component Responsibilities

### Oracle Customers and Channels

This layer represents all inbound request channels. The same customer request may arrive as a chat prompt, REST API call, Oracle application UI action, scheduled event, webhook, or external AI agent call. The hub must normalize all channels into the same internal request envelope so governance and orchestration behave consistently.

### Customer Request Gateway

The gateway is the hub's front door. It accepts inbound customer requests, validates the request shape, assigns a correlation ID, applies idempotency rules, captures the raw request, and forwards the request to tenant and identity enrichment. It should expose REST, event, webhook, and future MCP-compatible entry points.

### Identity, Tenant, Entitlement Context

This component builds the trusted execution context. It resolves customer ID, user ID, roles, delegated authority, Oracle product entitlements, region, data residency, pod, environment, and allowed action level. Every downstream engine call must receive this context.

### Prompt Normalizer and Intent Classifier

The normalizer converts natural-language prompts and API payloads into a structured work order. It identifies workflow type, Oracle product family, data sensitivity, expected outcome, read/write risk, approval needs, candidate engines, and response contract.

Supported intent classes include:

- `answer_only`
- `agent_plan`
- `agent_create`
- `integration_dry_run`
- `integration_execute`
- `data_workflow`
- `incident_or_risk`

### Hub Orchestrator

The orchestrator is the brain of the hub. It decides call order, manages cross-engine state, handles retries, stops execution on policy denial, waits for approval when required, and routes successful outputs to the response synthesizer.

It should use deterministic workflow state instead of relying only on model conversation state. This makes customer automations auditable, replayable, and recoverable.

### Workflow Planner

The planner converts classified intent into an execution plan. It decides whether the request needs a read-only answer, an agent design, a new agent package, OIC workflow execution, AIDP data workflow, approval, or a combination of those steps.

### Workflow State and Correlation

This component stores request state, engine call state, run IDs, approvals, retries, exceptions, tool outputs, memory IDs, audit IDs, and final response metadata. It enables support for long-running workflows, async execution, dead-letter handling, and audit replay.

### Approval Router

The approval router manages human-in-the-loop state for controlled-write, high-impact, privileged, regulated, or customer-sensitive actions. It does not make security decisions by itself; it coordinates approvals based on decisions from `AISecurityEngine` and policy checks from `AIRulesEngineO`.

### Evidence-backed Response Synthesizer

The response synthesizer creates the final customer-facing response. It combines agent outputs, OIC results, AIDP data outputs, memory context, security decisions, rule decisions, approvals, audit evidence, and next actions. It must clearly separate verified facts from AI-generated recommendations.

### Observability, Audit, Metering

The observability layer emits structured events for every request and engine call. It tracks latency, cost, tool use, policy outcomes, approval state, customer SLA, errors, retries, lineage, and evidence package IDs.

## Common Middleware Services

| Service | Role In Hub | Key Existing Capabilities |
| --- | --- | --- |
| `AIAgentFactory` | Agent and tool plane | Agent contracts, registries, prompt packages, runtime checks, Agent Studio, MCP/OpenAPI tools, evals, topology validation, marketplace, release governance |
| `AISecurityEngine` | Security and GRC control plane | Security supervisor, specialized security agents, MCP security, prompt injection defense, identity/access, privacy, approvals, audit, incident/compliance workflows |
| `AIRulesEngineO` | Deterministic rules and policy | Universal Rule Format catalog, FastAPI routes, guardrail checks, OpenAI report agent, audit runs, policy simulation, security and OpenAI tuning domains |
| `AIMemoryEngine` | Memory and context | Working, episodic, semantic, procedural, organizational memory; hybrid retrieval; context compression; retention rules; audit; scoped sharing |
| `AIOICEngine` | Oracle integration execution | OIC wrapper endpoint, Fusion Apps tools, payroll/HCM automation, RAG, exception remediation, dry-run safety, smoke tests |
| `AIAIDPENgine` | Oracle AI data platform | Workspaces, catalogs, metadata ingestion, medallion pipelines, AI Registry, Agent Hub, MCP Gateway, RAG, SQL tools, MLOps, governance |

## Hub-owned Versus Engine-owned Boundaries

| Area | Hub Owns | Engine Owns |
| --- | --- | --- |
| Request intake | Customer gateway, common envelope, correlation | None |
| Identity context | Tenant context propagation | External IAM provider integration details may remain with security platform |
| Policy | Calling and enforcing decisions | Rule catalogs and security policies |
| Agents | Routing to AgentFactory | Agent specs, prompt packages, lifecycle, evals |
| Memory | When to retrieve/store workflow memory | Memory storage, retrieval, lifecycle, access decisions |
| OIC actions | Orchestration and approval gate | Integration wrappers, Fusion tools, action execution |
| AIDP workflows | Routing and response synthesis | Catalog, RAG, SQL, Agent Hub, MLOps workflows |
| Final answer | Customer response and evidence summary | Domain-specific outputs and evidence |

## Primary Runtime Sequence

```mermaid
sequenceDiagram
    participant C as Customer
    participant H as AIOraclePlatformHub
    participant S as AISecurityEngine
    participant R as AIRulesEngineO
    participant M as AIMemoryEngine
    participant F as AIAgentFactory
    participant O as AIOICEngine
    participant D as AIAIDPENgine

    C->>H: Submit prompt or API request
    H->>H: Normalize request, tenant, intent, risk, and response contract
    H->>S: Pre-flight identity, data, tool, and approval evaluation
    S-->>H: Allow, deny, or require approval
    H->>R: Evaluate policy, domain rules, and optimization rules
    R-->>H: Deterministic findings and recommendations
    H->>M: Retrieve customer, workflow, semantic, and procedural context
    M-->>H: Budgeted memory context cards
    H->>F: Select or create agent workflow
    F-->>H: Agent plan, tools, MCP servers, prompts, and runtime checks
    alt Integration action needed
        H->>O: Run governed Oracle integration workflow
        O-->>H: Action result, evidence, and exceptions
    end
    alt Data platform workflow needed
        H->>D: Run catalog, RAG, SQL, MLOps, or Agent Hub workflow
        D-->>H: Data output, lineage, and evidence
    end
    H->>S: Post-run security and audit finalization
    H->>M: Store workflow memory and outcomes
    H->>H: Synthesize final answer with evidence and next actions
    H-->>C: Final governed response
```

## Sequence: Customer Prompt To Agent Plan

```mermaid
sequenceDiagram
    participant C as Customer
    participant H as AIOraclePlatformHub
    participant S as AISecurityEngine
    participant R as AIRulesEngineO
    participant M as AIMemoryEngine
    participant F as AIAgentFactory

    C->>H: "Create an AI agent for supplier onboarding"
    H->>H: Classify as agent_plan or agent_create
    H->>S: Check actor, tenant, data class, and tool exposure
    S-->>H: Planning allowed, write actions require approval
    H->>R: Evaluate agent design rules and security tuning rules
    R-->>H: Required controls, findings, and readiness gaps
    H->>M: Retrieve previous supplier onboarding patterns
    M-->>H: Context cards and procedural memory
    H->>F: Generate Agent Studio plan
    F-->>H: Agent spec, tools, MCP needs, prompts, evals, release gates
    H->>H: Build final architecture and implementation plan
    H-->>C: Governed agent plan with controls and next steps
```

## Sequence: Governed OIC Execution

```mermaid
sequenceDiagram
    participant C as Customer
    participant H as AIOraclePlatformHub
    participant S as AISecurityEngine
    participant R as AIRulesEngineO
    participant F as AIAgentFactory
    participant O as AIOICEngine
    participant SaaS as Oracle Fusion SaaS

    C->>H: Request controlled Fusion automation
    H->>H: Classify as integration_execute
    H->>S: Evaluate write risk, identity, and approval policy
    S-->>H: Approval required
    H->>R: Evaluate deterministic business and safety rules
    R-->>H: Passed with required controls
    H->>F: Select certified OIC-capable agent and tools
    F-->>H: Agent runtime package and authorized tool list
    H->>S: Record approval decision
    S-->>H: Approved
    H->>O: Execute OIC workflow with correlation ID and dry_run=false
    O->>SaaS: Execute approved Fusion API or integration
    SaaS-->>O: Business result
    O-->>H: Run result, exception details, evidence
    H->>H: Synthesize customer response and audit summary
    H-->>C: Completion result with evidence and rollback guidance
```

## Sequence: AIDP Data Platform Workflow

```mermaid
sequenceDiagram
    participant C as Customer
    participant H as AIOraclePlatformHub
    participant S as AISecurityEngine
    participant R as AIRulesEngineO
    participant D as AIAIDPENgine
    participant M as AIMemoryEngine

    C->>H: Ask for governed data insight or RAG answer
    H->>H: Classify as data_workflow
    H->>S: Evaluate data classification and access scope
    S-->>H: Read allowed within tenant boundary
    H->>R: Check data, AI, and response policy rules
    R-->>H: Deterministic rule findings
    H->>D: Query catalog, RAG, SQL, or Agent Hub workflow
    D-->>H: Data answer, lineage, catalog evidence
    H->>M: Store useful workflow summary and retrieve related memory
    M-->>H: Related customer context
    H-->>C: Final answer with data lineage and limitations
```

## Sequence: Policy Denial

```mermaid
sequenceDiagram
    participant C as Customer
    participant H as AIOraclePlatformHub
    participant S as AISecurityEngine
    participant R as AIRulesEngineO

    C->>H: Submit high-risk request
    H->>H: Normalize and classify risk
    H->>S: Evaluate identity, tool, data, and runtime risk
    S-->>H: Deny due to policy violation
    H->>R: Evaluate deterministic rule explanation
    R-->>H: Rule IDs, violated controls, safer alternatives
    H->>H: Stop execution and create audit event
    H-->>C: Denial response with reason and safe next options
```

## Data And Evidence Flow

```mermaid
flowchart LR
    RAW["Raw Customer Request"] --> ENV["Common Request Envelope"]
    ENV --> PRE["Security and Rule Preflight"]
    PRE --> CTX["Memory and Data Context"]
    CTX --> PLAN["Agent or Workflow Plan"]
    PLAN --> EXEC["OIC / AIDP / Agent Execution"]
    EXEC --> EVID["Evidence Records"]
    EVID --> SYN["Final Response Synthesis"]
    SYN --> STORE["Memory, Audit, Metrics, Lineage"]
```

## Security And Governance Model

Every request should pass through the following governance gates:

1. Identity and tenant validation.
2. Entitlement validation for Oracle product and environment.
3. Data classification and residency check.
4. Prompt injection and untrusted content screening.
5. Tool and MCP risk scoring.
6. Deterministic rule evaluation.
7. Approval routing for controlled-write and high-impact actions.
8. Execution monitoring.
9. Post-run audit and memory capture.
10. Final response evidence check.

## Request Type Routing Matrix

| Request Type | Security | Rules | Memory | AgentFactory | OIC | AIDP |
| --- | --- | --- | --- | --- | --- | --- |
| `answer_only` | Required | Required | Required | Optional | No | Optional |
| `agent_plan` | Required | Required | Required | Required | No | Optional |
| `agent_create` | Required | Required | Required | Required | Optional | Optional |
| `integration_dry_run` | Required | Required | Required | Required | Required | Optional |
| `integration_execute` | Required | Required | Required | Required | Required | Optional |
| `data_workflow` | Required | Required | Optional | Optional | Optional | Required |
| `incident_or_risk` | Required | Required | Required | Optional | Optional | Optional |

## Common Request Envelope

```json
{
  "request_id": "oph-2026-000001",
  "idempotency_key": "customer-supplied-or-generated-key",
  "tenant": {
    "customer_id": "oracle-customer-001",
    "customer_name": "Example Customer",
    "region": "us",
    "environment": "nonprod",
    "oracle_products": ["fusion_hcm", "oic", "oci", "aidp"]
  },
  "actor": {
    "user_id": "user-001",
    "roles": ["customer_admin"],
    "delegation_context": null
  },
  "request": {
    "prompt": "Automate employee onboarding across HCM and IT access.",
    "channel": "prompt",
    "expected_outcome": "workflow_plan_or_execution",
    "risk_tolerance": "controlled_write"
  },
  "data_context": {
    "classification": "confidential",
    "contains_pii": true,
    "residency": "us"
  },
  "runtime": {
    "response_mode": "sync",
    "approval_mode": "required_for_write",
    "dry_run": true,
    "trace_level": "standard"
  }
}
```

## Common Response Envelope

```json
{
  "request_id": "oph-2026-000001",
  "status": "completed",
  "response": {
    "summary": "The onboarding automation was planned in dry-run mode.",
    "final_answer": "Detailed customer-facing answer.",
    "next_actions": ["Approve controlled-write execution", "Validate target OIC connections"]
  },
  "governance": {
    "security_decision": "approval_required",
    "rule_decision": "passed_with_warnings",
    "approvals": [],
    "policy_exceptions": []
  },
  "execution": {
    "workflow_id": "workflow-001",
    "agents_used": ["hcm_onboarding_agent.v1"],
    "tools_used": ["oic.integration.lookup", "fusion_hcm.read_worker"],
    "engines_used": ["AISecurityEngine", "AIRulesEngineO", "AIMemoryEngine", "AIAgentFactory", "AIOICEngine"]
  },
  "evidence": {
    "audit_ids": ["audit-001"],
    "rule_run_ids": ["rule-run-001"],
    "security_case_ids": ["sec-case-001"],
    "memory_ids": ["memory-001"],
    "oic_run_ids": [],
    "aidp_run_ids": []
  },
  "errors": []
}
```

## Deployment View

```mermaid
flowchart TB
    subgraph EDGE["Customer and Enterprise Edge"]
        UI["Oracle App UI / Chat / API Clients"]
        IAM["SSO / IAM / Customer Identity"]
    end

    subgraph HUBRUN["AIOraclePlatformHub Runtime"]
        APIH["Hub API"]
        WORKER["Workflow Workers"]
        STORE["Workflow Store"]
        AUDIT["Audit Event Store"]
        DLQ["Dead Letter Queue"]
    end

    subgraph SERVICES["Common Middleware Services"]
        SEC["AISecurityEngine API"]
        RULE["AIRulesEngineO API"]
        MEM["AIMemoryEngine API"]
        FACT["AIAgentFactory Runtime/API"]
        OIC["AIOICEngine API"]
        AIDP["AIAIDPENgine API"]
    end

    UI --> APIH
    IAM --> APIH
    APIH --> WORKER
    WORKER --> STORE
    WORKER --> AUDIT
    WORKER --> DLQ
    WORKER --> SEC
    WORKER --> RULE
    WORKER --> MEM
    WORKER --> FACT
    WORKER --> OIC
    WORKER --> AIDP
```

## Recommended Implementation Modules

| Module | Purpose |
| --- | --- |
| `hub_api` | REST and event entry points, request validation, health, workflow lookup |
| `hub_contracts` | Pydantic models for request, response, workflow, engine calls, evidence |
| `tenant_context` | Customer, region, product, pod, entitlement, data residency context |
| `intent_classifier` | Deterministic and AI-assisted routing classification |
| `workflow_orchestrator` | Execution plan state machine, retries, stop conditions |
| `engine_adapters` | Typed adapters for Security, Rules, Memory, AgentFactory, OIC, AIDP |
| `approval_router` | Approval state, callbacks, expiration, escalation |
| `response_synthesizer` | Final answer construction with evidence and risk separation |
| `observability` | Audit, metrics, traces, cost, lineage, SLA events |
| `tests` | Contract, routing, policy-denial, dry-run, and integration tests |

## Non-functional Requirements

| Requirement | Target Behavior |
| --- | --- |
| Tenant isolation | No request, memory, tool, audit, or agent context crosses customer boundaries without explicit approved sharing. |
| Idempotency | Every write-capable request uses an idempotency key and replay-safe workflow state. |
| Auditability | Every engine call records request ID, actor, tenant, decision, output summary, and evidence reference. |
| Explainability | Final answers include rule decisions, security decisions, data lineage, and unresolved risks. |
| Reliability | Retries are bounded, non-idempotent writes are protected, failed events go to a dead-letter queue. |
| Security | Write actions require policy checks, tool authorization, prompt-injection controls, and approval where required. |
| Extensibility | New Oracle engines, MCP servers, tools, and agents are added through adapter contracts and registry metadata. |

## Recommended First Build

The first runnable version should implement:

- `/health`
- `/v1/requests`
- `/v1/workflows/{workflow_id}`
- Request and response envelope models.
- Mock adapters for all six engines.
- Real read-only adapter for `AIRulesEngineO` or `AIMemoryEngine` first.
- End-to-end dry-run path for `agent_plan`.
- Policy-denial test path.
- Word/Markdown architecture documentation published from this source file.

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
