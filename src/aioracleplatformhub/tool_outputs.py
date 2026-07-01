from __future__ import annotations

from typing import Any


def normalize_tool_outputs(results: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    outputs: list[dict[str, Any]] = []
    for engine_name, result in results.items():
        for output in result.get("tool_outputs", []):
            outputs.append(
                {
                    "engine": engine_name,
                    "tool": output["tool"],
                    "classification": output.get("classification", "read"),
                    "trust": output.get("trust", "trusted"),
                    "sensitive": output.get("sensitive", False),
                    "summary": output.get("summary", ""),
                    "evidence_id": output.get("evidence_id"),
                }
            )
    return outputs


def contains_untrusted_output(tool_outputs: list[dict[str, Any]]) -> bool:
    return any(output.get("trust") == "untrusted" for output in tool_outputs)
