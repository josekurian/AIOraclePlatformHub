from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from .contracts import HubRequest, WorkflowType


class ApprovalRouter:
    def route(self, request: HubRequest, workflow_id: str, workflow_type: WorkflowType, reason: str) -> dict[str, Any]:
        return {
            "approval_id": f"approval-{uuid4().hex[:10]}",
            "workflow_id": workflow_id,
            "request_id": request.request_id,
            "tenant_id": request.tenant.customer_id,
            "requested_by": request.actor.user_id,
            "workflow_type": workflow_type.value,
            "status": "pending",
            "reason": reason,
            "expires_at": (datetime.now(UTC) + timedelta(hours=24)).isoformat(),
        }
