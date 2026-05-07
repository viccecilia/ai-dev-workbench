import unittest

from scripts.execution_score import evaluate_execution_result


class ExecutionScoreTests(unittest.TestCase):
    def test_accepted_starts_next_ready_round(self):
        result = evaluate_execution_result({"status": "accepted"})

        self.assertEqual(
            result,
            {
                "success": True,
                "recoverable": False,
                "next_allowed_action": "start_next_ready_round",
            },
        )

    def test_failed_missing_file_retries_current_round(self):
        result = evaluate_execution_result(
            {"status": "failed", "error_type": "missing_file"}
        )

        self.assertEqual(result["success"], False)
        self.assertEqual(result["recoverable"], True)
        self.assertEqual(result["next_allowed_action"], "retry_current_round")

    def test_failed_summary_quality_retries_current_round(self):
        result = evaluate_execution_result(
            {"status": "failed", "error_type": "summary_quality_failed"}
        )

        self.assertEqual(result["success"], False)
        self.assertEqual(result["recoverable"], True)
        self.assertEqual(result["next_allowed_action"], "retry_current_round")

    def test_failed_scope_drift_stops_due_to_scope_drift(self):
        result = evaluate_execution_result(
            {"status": "failed", "error_type": "scope_drift"}
        )

        self.assertEqual(result["success"], False)
        self.assertEqual(result["recoverable"], False)
        self.assertEqual(
            result["next_allowed_action"], "stop_due_to_scope_drift"
        )

    def test_blocked_requests_human_decision(self):
        result = evaluate_execution_result({"status": "blocked"})

        self.assertEqual(result["success"], False)
        self.assertEqual(result["recoverable"], False)
        self.assertEqual(
            result["next_allowed_action"], "request_human_decision"
        )

    def test_unknown_status_requests_human_decision(self):
        result = evaluate_execution_result({"status": "unknown"})

        self.assertEqual(result["success"], False)
        self.assertEqual(result["recoverable"], False)
        self.assertEqual(
            result["next_allowed_action"], "request_human_decision"
        )


if __name__ == "__main__":
    unittest.main()
