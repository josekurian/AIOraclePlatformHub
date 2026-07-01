from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from pydantic import BaseModel, Field

from .agents import DEFAULT_AGENTS
from .contracts import HubRequest, WorkflowRecord
from .templates import DEFAULT_WORKFLOW_TEMPLATES


class CustomerProfile(BaseModel):
    customer_id: str
    display_name: str
    region: str
    data_residency: str
    environments: list[str] = Field(default_factory=list)
    oracle_products: list[str] = Field(default_factory=list)
    entitlements: list[str] = Field(default_factory=list)


DEFAULT_CUSTOMERS = [
    CustomerProfile(
        customer_id="oracle-customer-001",
        display_name="Example Customer",
        region="us",
        data_residency="us",
        environments=["nonprod", "prod"],
        oracle_products=["fusion_hcm", "oic", "aidp", "catalog"],
        entitlements=["answer_only", "agent_plan", "agent_create", "integration_dry_run", "integration_execute", "data_workflow", "incident_or_risk"],
    ),
    CustomerProfile(
        customer_id="tenant-a",
        display_name="Tenant A",
        region="us",
        data_residency="us",
        environments=["nonprod"],
        oracle_products=["fusion_hcm", "oic"],
        entitlements=["answer_only", "agent_plan", "integration_dry_run"],
    ),
]


class CustomerRegistry:
    def __init__(self, customers: list[CustomerProfile] | None = None) -> None:
        self._customers = {customer.customer_id: customer for customer in customers or DEFAULT_CUSTOMERS}

    def get(self, customer_id: str) -> CustomerProfile | None:
        return self._customers.get(customer_id)

    def list(self) -> list[CustomerProfile]:
        return sorted(self._customers.values(), key=lambda customer: customer.customer_id)

    def validate_request(self, request: HubRequest, workflow_type: str) -> list[str]:
        customer = self.get(request.tenant.customer_id)
        if not customer:
            return []
        errors: list[str] = []
        if request.tenant.environment not in customer.environments:
            errors.append("Tenant environment is not entitled.")
        if request.data_context.residency != customer.data_residency:
            errors.append("Data residency does not match tenant registry.")
        if workflow_type not in customer.entitlements:
            errors.append("Workflow type is not entitled for this tenant.")
        missing_products = set(request.tenant.oracle_products) - set(customer.oracle_products)
        if missing_products:
            errors.append(f"Tenant is not entitled for products: {', '.join(sorted(missing_products))}.")
        return errors


def regional_deployment_patterns() -> list[dict[str, Any]]:
    return [
        {"region": "us", "data_residency": "us", "active_active": False, "audit_partition": "us-central"},
        {"region": "eu", "data_residency": "eu", "active_active": False, "audit_partition": "eu-central"},
        {"region": "global", "data_residency": "customer_selected", "active_active": True, "audit_partition": "regional"},
    ]


def product_family_catalog() -> list[dict[str, Any]]:
    return [
        {
            "family": "Fusion Applications",
            "products": ["fusion_hcm", "fusion_erp", "fusion_scm"],
            "templates": [template.model_dump(mode="json") for template in DEFAULT_WORKFLOW_TEMPLATES if "fusion_hcm" in template.oracle_products],
        },
        {
            "family": "Oracle Integration",
            "products": ["oic"],
            "templates": [template.model_dump(mode="json") for template in DEFAULT_WORKFLOW_TEMPLATES if "oic" in template.oracle_products],
        },
        {
            "family": "Oracle AI Data Platform",
            "products": ["aidp", "catalog", "rag"],
            "templates": [template.model_dump(mode="json") for template in DEFAULT_WORKFLOW_TEMPLATES if "aidp" in template.oracle_products],
        },
    ]


def fusion_applications_dashboard() -> dict[str, Any]:
    applications = [
        {
            "code": "ERP",
            "name": "Enterprise Resource Planning",
            "modules": 23,
            "accent": "blue",
            "description": "Finance, project, risk, procurement-adjacent financial operations, accounting, compliance, and enterprise controls.",
        },
        {
            "code": "EPM",
            "name": "Enterprise Performance Management",
            "modules": 7,
            "accent": "violet",
            "description": "Planning, budgeting, consolidation, reconciliation, profitability, narrative reporting, tax reporting, and enterprise data governance.",
        },
        {
            "code": "SCM",
            "name": "Supply Chain Management",
            "modules": 24,
            "accent": "teal",
            "description": "Planning, procurement, product lifecycle, inventory, manufacturing, order management, logistics, quality, and maintenance.",
        },
        {
            "code": "HCM",
            "name": "Human Capital Management",
            "modules": 35,
            "accent": "red",
            "description": "Core HR, payroll, benefits, talent, recruiting, learning, time, absence, workforce structures, employee experience, and analytics.",
        },
        {
            "code": "CX",
            "name": "Customer Experience",
            "modules": 20,
            "accent": "orange",
            "description": "Sales, service, marketing, commerce, CPQ, customer data, loyalty, and customer 360 automation.",
        },
        {
            "code": "Common",
            "name": "Common Fusion Platform Services",
            "modules": 10,
            "accent": "slate",
            "description": "Shared security, analytics, integrations, reporting, approvals, scheduled processes, agent studio, and observability foundations.",
        },
    ]
    features = [
        {"name": "Core OIC AI Automation Engine", "description": "Base OIC REST wrapper, AI tool invocation, retry, fault remediation, and governance.", "area": "oic"},
        {"name": "Knowledge + RAG", "description": "Knowledge retrieval, semantic RAG query, KG search, and policy-grounded answers.", "area": "knowledge"},
        {"name": "AIRulesEngineO", "description": "Rules evaluation engine for deterministic business policies and guardrails.", "area": "governance"},
        {"name": "AIAgentFactory", "description": "Agent creation, registration, execution, and evaluation factory.", "area": "agents"},
        {"name": "AIMemoryEngine", "description": "Memory query/upsert layer for reusable process, exception, and agent context.", "area": "memory"},
        {"name": "HCM Extension", "description": "Full HCM coverage including core HR, payroll, benefits, talent, recruiting, learning, time, absence, security, reporting.", "area": "hcm"},
        {"name": "Payroll + Benefits Recipes", "description": "10 payroll and 5 benefits hub recipes with prompts, RAG, policies, tests, and mock execution.", "area": "hcm"},
        {"name": "Payroll Workspace Agent", "description": "HCM extracts, Fast Formula, BIP, troubleshooting, audit, release, and executive summary automation.", "area": "hcm"},
        {"name": "Payroll Build Accelerator", "description": "Metadata harvesting, DBI catalog, formula packaging, extract XML validation, transform, reconcile, retry.", "area": "accelerator"},
        {"name": "HCM Extract / Fast Formula / BIP Integration Factory", "description": "Payroll/Benefits inbound/outbound integration projects, packages, blueprints, and mock testing.", "area": "factory"},
        {"name": "Large Enterprise HCM OIC Template Library", "description": "29 jar integration blueprint archives and 10 jar package blueprint archives for enterprise HCM/OIC patterns.", "area": "templates"},
        {"name": "Observability + Root Cause", "description": "Run traces, exceptions, root cause analysis, audit, retries, and dashboards.", "area": "observability"},
        {"name": "Approvals + Governance", "description": "Human-in-the-loop approvals, policy decisions, audit events, and security guardrails.", "area": "governance"},
    ]
    return {
        "title": "Oracle Hybrid AI Automation Platform for Fusion Applications Dashboard",
        "subtitle": "Oracle Fusion Applications, common middleware services, AI agents, AI workflows, MCP tools, and governed customer automation in one frontend.",
        "summary": {
            "fusion_applications": len(applications),
            "module_areas": sum(application["modules"] for application in applications),
            "module_ai_agents": 119,
            "module_ai_workflows": 119,
            "existing_core_apis_preserved": 33,
        },
        "applications": applications,
        "features": features,
    }


def agent_marketplace() -> list[dict[str, Any]]:
    listings = []
    for agent in DEFAULT_AGENTS:
        listing = agent.model_dump(mode="json")
        listing["marketplace_status"] = "draft"
        listing["release_gates"] = ["security_review", "rules_eval", "tenant_isolation_test"]
        listings.append(listing)
    return listings


def template_learning_summary(records: list[WorkflowRecord]) -> dict[str, Any]:
    template_counts: Counter[str] = Counter()
    workflow_counts: Counter[str] = Counter()
    for record in records:
        workflow_counts[record.workflow_type.value] += 1
        plan = record.response.response.agent_plan if record.response and record.response.response.agent_plan else None
        if plan:
            template_counts[plan["template_id"]] += 1
    return {
        "privacy_mode": "aggregate_only",
        "customer_data_included": False,
        "template_usage": dict(sorted(template_counts.items())),
        "workflow_usage": dict(sorted(workflow_counts.items())),
    }


def executive_control_tower(records: list[WorkflowRecord]) -> dict[str, Any]:
    by_customer: dict[str, Counter[str]] = defaultdict(Counter)
    by_region: Counter[str] = Counter()
    for record in records:
        by_customer[record.request.tenant.customer_id][record.status.value] += 1
        by_region[record.request.tenant.region] += 1
    return {
        "portfolio_status_by_customer": {customer: dict(counts) for customer, counts in sorted(by_customer.items())},
        "regional_activity": dict(sorted(by_region.items())),
        "template_learning": template_learning_summary(records),
    }
