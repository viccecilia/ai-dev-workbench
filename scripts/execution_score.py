"""Execution result scoring helpers."""

from __future__ import annotations

from typing import Any


RECOVERABLE_ERROR_TYPES = {
    "missing_file",
    "content_mismatch",
    "summary_quality_failed",
}


def evaluate_execution_result(result: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a round execution result into the next control action."""
    status = result.get("status")
    error_type = result.get("error_type")

    if status == "accepted":
        return {
            "success": True,
            "recoverable": False,
            "next_allowed_action": "start_next_ready_round",
        }

    if status == "failed":
        if error_type in RECOVERABLE_ERROR_TYPES:
            return {
                "success": False,
                "recoverable": True,
                "next_allowed_action": "retry_current_round",
            }

        if error_type == "scope_drift":
            return {
                "success": False,
                "recoverable": False,
                "next_allowed_action": "stop_due_to_scope_drift",
            }

    return {
        "success": False,
        "recoverable": False,
        "next_allowed_action": "request_human_decision",
    }
