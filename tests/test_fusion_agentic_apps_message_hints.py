from fastapi.testclient import TestClient

from aioracleplatformhub.api import app
from aioracleplatformhub.fusion_agentic_apps import MessageHintRouteRequest, message_hint_catalog, route_message_hint


client = TestClient(app)


def test_message_hint_catalog_groups_initialization_and_interactive_hints() -> None:
    catalog = message_hint_catalog()

    assert catalog["routing_signal"] == "$context.$app.$OraMessageHint"
    assert "InitSubtitle" in [hint["hint"] for hint in catalog["hints"]["initialization"]]
    assert "Query" in [hint["hint"] for hint in catalog["hints"]["interactive"]]
    assert len(catalog["hints"]["initialization"]) == 5
    assert len(catalog["hints"]["interactive"]) == 5
    assert any("one agent workflow" in practice for practice in catalog["best_practices"])


def test_query_message_hint_route_requires_chat_history_and_grounding() -> None:
    route = route_message_hint(
        MessageHintRouteRequest.model_validate(
            {
                "OraMessageHint": "Query",
                "user_input": "Why is this supplier invoice blocked?",
                "screen_context": {"page_name": "Payables Invoice"},
                "chat_history": ["Show invoice status."],
            }
        )
    )

    assert route.handler == "handle_query"
    assert route.lifecycle == "interactive"
    assert "chat_history" in route.required_context
    assert "grounding" in route.governance_checks
    assert any("full chat history" in action for action in route.next_actions)


def test_unsupported_message_hint_returns_registration_guidance() -> None:
    route = route_message_hint(MessageHintRouteRequest.model_validate({"OraMessageHint": "UnknownHint"}))

    assert route.handler == "handle_unsupported_hint"
    assert "Unsupported message hint" in route.route_summary
    assert route.next_actions == ["Register the hint in the catalog before enabling it in production."]


def test_message_hint_api_endpoints() -> None:
    catalog = client.get("/v1/fusion-agentic-apps/message-hints")
    route = client.post(
        "/v1/fusion-agentic-apps/message-hints/route",
        json={"OraMessageHint": "InitActions", "screen_context": {"page_name": "Person Management"}},
    )

    assert catalog.status_code == 200
    assert route.status_code == 200
    assert route.json()["handler"] == "handle_init_actions"
    assert "approval_policy" in route.json()["required_context"]
    assert "Fusion AI Agentic Apps Message Hints" == catalog.json()["title"]
