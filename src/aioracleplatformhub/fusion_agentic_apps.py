from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


HintLifecycle = Literal["initialization", "interactive"]


class MessageHintDefinition(BaseModel):
    hint: str
    lifecycle: HintLifecycle
    handler: str
    purpose: str
    expected_context: list[str] = Field(default_factory=list)
    response_contract: list[str] = Field(default_factory=list)
    governance_checks: list[str] = Field(default_factory=list)


class MessageHintRouteRequest(BaseModel):
    ora_message_hint: str = Field(alias="OraMessageHint")
    user_input: str | None = None
    screen_context: dict[str, str] = Field(default_factory=dict)
    chat_history: list[str] = Field(default_factory=list)
    lifecycle_state: str = "active"


class MessageHintRoute(BaseModel):
    hint: str
    handler: str
    lifecycle: HintLifecycle
    route_summary: str
    required_context: list[str]
    response_contract: list[str]
    governance_checks: list[str]
    next_actions: list[str]


MESSAGE_HINTS: list[MessageHintDefinition] = [
    MessageHintDefinition(
        hint="InitSubtitle",
        lifecycle="initialization",
        handler="handle_init_subtitle",
        purpose="Provide a concise subtitle for the current Fusion page or guided workflow.",
        expected_context=["page_name", "business_object", "user_role"],
        response_contract=["subtitle"],
        governance_checks=["tenant_context", "role_context"],
    ),
    MessageHintDefinition(
        hint="InitSummary",
        lifecycle="initialization",
        handler="handle_init_summary",
        purpose="Summarize the most important page, object, or transaction context before the user acts.",
        expected_context=["page_name", "business_object", "record_status", "key_metrics"],
        response_contract=["summary", "important_facts"],
        governance_checks=["data_classification", "sensitive_output"],
    ),
    MessageHintDefinition(
        hint="InitDisplay",
        lifecycle="initialization",
        handler="handle_init_display",
        purpose="Select the information components that should be visible when the agent first appears.",
        expected_context=["page_name", "available_components", "user_role", "task_intent"],
        response_contract=["display_components", "visibility_reason"],
        governance_checks=["role_context", "data_minimization"],
    ),
    MessageHintDefinition(
        hint="InitActions",
        lifecycle="initialization",
        handler="handle_init_actions",
        purpose="Recommend safe first actions the user can take from the current page.",
        expected_context=["page_name", "allowed_actions", "business_object", "approval_policy"],
        response_contract=["suggested_actions", "risk_level", "approval_required"],
        governance_checks=["tool_authorization", "approval_policy", "segregation_of_duties"],
    ),
    MessageHintDefinition(
        hint="InitCommunications",
        lifecycle="initialization",
        handler="handle_init_communications",
        purpose="Show important communications, alerts, or updates relevant to the page or transaction.",
        expected_context=["page_name", "business_object", "notification_scope", "user_role"],
        response_contract=["communications", "source_references"],
        governance_checks=["notification_entitlement", "privacy"],
    ),
    MessageHintDefinition(
        hint="Query",
        lifecycle="interactive",
        handler="handle_query",
        purpose="Answer the user's Ask Oracle question using screen context plus full chat history.",
        expected_context=["user_input", "screen_context", "chat_history", "retrieval_context"],
        response_contract=["answer", "supporting_facts", "follow_up_options"],
        governance_checks=["grounding", "prompt_injection_defense", "sensitive_output"],
    ),
    MessageHintDefinition(
        hint="Action",
        lifecycle="interactive",
        handler="handle_action",
        purpose="Respond to a user-selected action by validating intent, policy, and required approvals.",
        expected_context=["selected_action", "business_object", "allowed_actions", "approval_policy"],
        response_contract=["action_plan", "dry_run_result", "approval_required"],
        governance_checks=["tool_authorization", "approval_policy", "audit"],
    ),
    MessageHintDefinition(
        hint="FillParameters",
        lifecycle="interactive",
        handler="handle_fill_parameters",
        purpose="Guide the user to provide missing parameters before a workflow or transaction can proceed.",
        expected_context=["missing_parameters", "business_object", "validation_rules"],
        response_contract=["parameter_prompts", "validation_errors", "completion_state"],
        governance_checks=["input_validation", "data_classification"],
    ),
    MessageHintDefinition(
        hint="SendConfirmation",
        lifecycle="interactive",
        handler="handle_send_confirmation",
        purpose="Confirm a user submission and return traceable status, evidence, and follow-up steps.",
        expected_context=["submission_id", "business_object", "workflow_status", "audit_id"],
        response_contract=["confirmation_message", "status", "evidence_ids"],
        governance_checks=["audit", "non_repudiation"],
    ),
    MessageHintDefinition(
        hint="AdditionalContent",
        lifecycle="interactive",
        handler="handle_additional_content",
        purpose="Provide more detail in side panels, expansions, or contextual drilldowns.",
        expected_context=["requested_panel", "business_object", "retrieval_context", "user_role"],
        response_contract=["content_sections", "citations", "related_actions"],
        governance_checks=["data_minimization", "sensitive_output", "role_context"],
    ),
]


def message_hint_catalog() -> dict:
    by_lifecycle: dict[str, list[dict]] = {"initialization": [], "interactive": []}
    for hint in MESSAGE_HINTS:
        by_lifecycle[hint.lifecycle].append(hint.model_dump(mode="json"))
    return {
        "title": "Fusion AI Agentic Apps Message Hints",
        "routing_signal": "$context.$app.$OraMessageHint",
        "architecture_pattern": "Use one governed agent workflow with a switch on OraMessageHint and focused handlers for each supported hint.",
        "best_practices": [
            "Keep one agent workflow and branch by message hint instead of creating separate agents per UI element.",
            "Treat InitDisplay and InitActions as critical because they shape what users see first and what they can do next.",
            "For Query hints, include both the user's input and full chat history to support coherent follow-up answers.",
            "Route write-capable actions through tool authorization, approval, audit, and dry-run controls.",
            "Keep handlers aligned to the supported hint list and add new hints through the catalog rather than ad hoc code paths.",
        ],
        "hints": by_lifecycle,
    }


def route_message_hint(request: MessageHintRouteRequest) -> MessageHintRoute:
    requested = request.ora_message_hint.strip()
    hint = next((item for item in MESSAGE_HINTS if item.hint.lower() == requested.lower()), None)
    if not hint:
        supported = ", ".join(item.hint for item in MESSAGE_HINTS)
        return MessageHintRoute(
            hint=requested,
            handler="handle_unsupported_hint",
            lifecycle="interactive",
            route_summary=f"Unsupported message hint. Supported hints are: {supported}.",
            required_context=["OraMessageHint"],
            response_contract=["error", "supported_hints"],
            governance_checks=["audit"],
            next_actions=["Register the hint in the catalog before enabling it in production."],
        )

    next_actions = [
        f"Route to {hint.handler}.",
        "Attach tenant, user role, screen context, and data classification before handler execution.",
        "Capture handler result in workflow evidence for audit and troubleshooting.",
    ]
    if hint.hint == "Query":
        next_actions.insert(1, "Include user input and full chat history for coherent Ask Oracle follow-ups.")
    if "approval_policy" in hint.expected_context:
        next_actions.append("Evaluate approval and segregation-of-duties policy before any write-capable operation.")

    return MessageHintRoute(
        hint=hint.hint,
        handler=hint.handler,
        lifecycle=hint.lifecycle,
        route_summary=f"{hint.hint} is a {hint.lifecycle} hint routed to {hint.handler}. {hint.purpose}",
        required_context=hint.expected_context,
        response_contract=hint.response_contract,
        governance_checks=hint.governance_checks,
        next_actions=next_actions,
    )
