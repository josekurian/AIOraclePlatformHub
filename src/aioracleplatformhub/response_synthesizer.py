from __future__ import annotations

from .contracts import RequestStatus, WorkflowRecord


def synthesize_final_answer(record: WorkflowRecord, results: dict, status: RequestStatus, error: str | None = None) -> str:
    if error:
        return error

    memory = results.get("AIMemoryEngine", {})
    agent_plan = results.get("AIAgentFactory", {}).get("workflow_plan")
    context_titles = [item["title"] for item in memory.get("context_pack", [])]

    parts = [
        f"Workflow type: {record.workflow_type.value}.",
        f"Governance: security={results.get('AISecurityEngine', {}).get('decision', 'not_evaluated')}, rules={results.get('AIRulesEngineO', {}).get('decision', 'not_evaluated')}.",
    ]
    if context_titles:
        parts.append(f"Memory context used: {', '.join(context_titles)}.")
    if agent_plan:
        parts.append(
            f"Agent plan: {agent_plan['template_id']} with {len(agent_plan['stages'])} stages and controls {', '.join(agent_plan['risk_controls'])}."
        )
    tool_outputs = results.get("_tool_outputs", [])
    if tool_outputs:
        untrusted = [output["tool"] for output in tool_outputs if output.get("trust") == "untrusted"]
        parts.append(f"Tool outputs classified: {len(tool_outputs)}.")
        if untrusted:
            parts.append(f"Untrusted outputs isolated from final facts: {', '.join(untrusted)}.")
    if status == RequestStatus.APPROVAL_REQUIRED:
        parts.append("Execution is paused until approval is completed.")
    return " ".join(parts)
