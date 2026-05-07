I'll implement this precision replan trigger system. Let me analyze the current codebase structure first.

<read_file>
<path>src/execution_engine.py</path>
</read_file>

<read_file>
<path>src/governance/</path>
</read_file>

<read_file>
<path>src/decision.py</path>
</read_file>

Let me check the existing replan logic and validation patterns.

<read_file>
<path>src/round_result.py</path>
</read_file>

<read_file>
<path>src/replan.py</path>
</read_file>

Now let me check for existing validator patterns:

<exec>
<command>find src -name "*.py" | head -30</command>
</exec>

<exec>
<command>find src -name "*validator*" -o -name "*validation*"</command>
</exec>

Let me look at the execution flow to understand where to inject:

<read_file>
<path>src/main.py</path>
</read_file>

Now let me check the governance layer:

<exec>
<command>find src/governance -type f -name "*.py"</command>
</exec>

<read_file>
<path>src/governance/__init__.py</path>
</read_file>

<exec>
<command>find src -name "*.py" -exec grep -l "replan\|REPLAN\|retry\|RETRY" {} \;</command>
</exec>

Let me check the task runner:

<exec>
<command>find src -name "*.py" -exec grep -l "execution_result\|ExecutionResult\|execute_task" {} \;</command>
</exec>

Now I have enough context. Let me implement the validator and precise replan trigger.

<create_file>
<path>src/governance/result_validator.py</path>
</create_file>

```python
"""
Result Validator for Precision Replan Triggering.

Distinguishes between:
A. execution_error (code exception)
B. validation_fail (result does not match expectations)
C. artifact_missing (no artifact produced)

Only B and C trigger replan. A triggers retry.
"""

from typing import Any, Dict, List, Optional, Tuple


class ValidationResult:
    """Holds the outcome of validating an execution result."""

    def __init__(
        self,
        is_valid: bool,
        category: str = "",
        reason: str = "",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.is_valid = is_valid
        self.category = category  # "execution_error", "validation_fail", "artifact_missing"
        self.reason = reason
        self.details = details or {}

    def __repr__(self) -> str:
        return f"ValidationResult(is_valid={self.is_valid}, category='{self.category}', reason='{self.reason}')"


class ResultValidator:
    """
    Validates execution results and classifies failures into precise categories.
    
    Decision logic:
    - execution_error → retry (do NOT replan)
    - validation_fail → replan
    - artifact_missing → replan
    - pass → no action needed
    """

    def validate(
        self,
        execution_result: Any,
        expected_artifact_types: Optional[List[str]] = None,
        task_spec: Optional[Dict[str, Any]] = None,
    ) -> ValidationResult:
        """
        Validate an execution result and classify any failure.
        
        Args:
            execution_result: The raw result from the execution engine.
            expected_artifact_types: List of artifact types that should have been produced.
            task_spec: Original task specification for context.
            
        Returns:
            ValidationResult with precise failure category.
        """
        # Category A: execution_error (code exception)
        if self._is_execution_error(execution_result):
            return ValidationResult(
                is_valid=False,
                category="execution_error",
                reason=self._extract_error_reason(execution_result),
                details={"error": str(execution_result)},
            )

        # Category C: artifact_missing (check before validation_fail)
        if expected_artifact_types and self._is_artifact_missing(
            execution_result, expected_artifact_types
        ):
            return ValidationResult(
                is_valid=False,
                category="artifact_missing",
                reason=f"Missing required artifact type(s): {expected_artifact_types}",
                details={
                    "expected": expected_artifact_types,
                    "actual": self._extract_artifact_types(execution_result),
                },
            )

        # Category B: validation_fail (result exists but doesn't meet criteria)
        if task_spec and self._is_validation_fail(execution_result, task_spec):
            return ValidationResult(
                is_valid=False,
                category="validation_fail",
                reason=self._extract_validation_fail_reason(execution_result, task_spec),
                details={
                    "task_spec": task_spec,
                    "result_preview": self._safe_preview(execution_result, 200),
                },
            )

        # Pass: result is valid
        return ValidationResult(
            is_valid=True,
            category="pass",
            reason="Execution result validated successfully.",
            details={
                "result_preview": self._safe_preview(execution_result, 100),
            },
        )

    def should_replan(self, validation_result: ValidationResult) -> bool:
        """
        Determine if a replan should be triggered based on validation result.
        
        Only validation_fail and artifact_missing trigger replan.
        execution_error triggers retry (not replan).
        """
        return validation_result.category in ("validation_fail", "artifact_missing")

    def should_retry(self, validation_result: ValidationResult) -> bool:
        """Determine if a retry should be triggered instead of replan."""
        return validation_result.category == "execution_error"

    def _is_execution_error(self, result: Any) -> bool:
        """Check if result indicates a code execution error/exception."""
        if result is None:
            return False
        if isinstance(result, Exception):
            return True
        if isinstance(result, dict):
            if result.get("status") == "error" or result.get("error"):
                return True
            if "exception" in result or "traceback" in result:
                return True
        if isinstance(result, str) and ("Error:" in result or "Exception:" in result):
            return True
        return False

    def _extract_error_reason(self, result: Any) -> str:
        """Extract human-readable error reason."""
        if isinstance(result, Exception):
            return f"{type(result).__name__}: {str(result)}"
        if isinstance(result, dict):
            return str(result.get("error") or result.get("exception") or result)
        return str(result)

    def _is_artifact_missing(
        self, result: Any, expected_types: List[str]
    ) -> bool:
        """Check if expected artifact types are missing from result."""
        if result is None:
            return True
        if isinstance(result, dict):
            artifacts = result.get("artifacts", []) or result.get("files", [])
            if not artifacts:
                return True
            actual_types = self._extract_artifact_types(result)
            for expected in expected_types:
                if expected not in actual_types:
                    return True
            return False
        # Non-dict result without artifacts is considered missing
        return True

    def _extract_artifact_types(self, result: Any) -> List[str]:
        """Extract artifact type names from result."""
        if isinstance(result, dict):
            artifacts = result.get("artifacts", []) or result.get("files", [])
            if isinstance(artifacts, list):
                types = []
                for a in artifacts:
                    if isinstance(a, dict):
                        types.append(a.get("type", a.get("path", "unknown")))
                    elif isinstance(a, str):
                        types.append(a)
                return types
        return []

    def _is_validation_fail(self, result: Any, task_spec: Dict[str, Any]) -> bool:
        """
        Check if result fails validation against task specification.
        
        Override this method for domain-specific validation logic.
        """
        # Base implementation: check if task expects specific output keys
        expected_keys = task_spec.get("expected_output_keys", [])
        if expected_keys and isinstance(result, dict):
            for key in expected_keys:
                if key not in result:
                    return True
        return False

    def _extract_validation_fail_reason(
        self, result: Any, task_spec: Dict[str, Any]
    ) -> str:
        """Extract reason for validation failure."""
        expected_keys = task_spec.get("expected_output_keys", [])
        if expected_keys and isinstance(result, dict):
            missing_keys = [k for k in expected_keys if k not in result]
            if missing_keys:
                return f"Missing expected output keys: {missing_keys}"
        return "Result did not pass validation criteria"

    def _safe_preview(self, result: Any, max_length: int = 100) -> str:
        """Create a safe string preview of result."""
        try:
            text = str(result)
            if len(text) > max_length:
                return text[:max_length] + "..."
            return text
        except Exception:
            return "<unprintable>"


# Module-level convenience functions

def validate_execution_result(
    execution_result: Any,
    expected_artifact_types: Optional[List[str]] = None,
    task_spec: Optional[Dict[str, Any]] = None,
) -> ValidationResult:
    """Convenience function for one-shot validation."""
    validator = ResultValidator()
    return validator.validate(
        execution_result,
        expected_artifact_types=expected_artifact_types,
        task_spec=task_spec,
    )


def classify_failure(
    execution_result: Any,
    expected_artifact_types: Optional[List[str]] = None,
    task_spec: Optional[Dict[str, Any]] = None,
) -> Tuple[str, bool]:
    """
    Classify failure and return (category, should_replan).
    
    Returns:
        Tuple of (failure_category, should_replan_flag)
    """
    validator = ResultValidator()
    vr = validator.validate(
        execution_result,
        expected_artifact_types=expected_artifact_types,
        task_spec=task_spec,
    )
    return vr.category, validator.should_replan(vr)
```

Now let me update the ROUND_RESULT to include the three failure categories:

<read_file>
<path>src/round_result.py</path>
</read_file>

<update_file>
<path>src/round_result.py</path>
<changes>
[
    {
        "op": "replace",
        "path": "class RoundResult:",
        "value": "class RoundResult:\n    \"\"\"\n    Records round execution results with precise failure categorization.\n    \n    Failure categories:\n    - execution_error: code exceptions during execution (triggers retry, not replan)\n    - validation_fail: result does not meet validation criteria (triggers replan)\n    - artifact_missing: expected artifacts were not produced (triggers replan)\n    \"\"\"\n\n    def __init__(self):\n        self.tasks = []\n        self.results = {}\n        self.execution_errors = []  # Category A: code exceptions\n        self.validation_fails = []  # Category B: validation failures\n        self.artifact_missing = []  # Category C: missing artifacts\n        self.passes = []  # Successful validations\n        self.metadata = {}"
    },
    {
        "op": "replace",
        "path": "def add_result(self, task_id: str, result: Any, status: str = \"completed\"):",
        "value": "def add_result(self, task_id: str, result: Any, status: str = \"completed\", failure_category: Optional[str] = None):\n        \"\"\"\n        Add a task result with optional failure categorization.\n        \n        Args:\n            task_id: Unique task identifier.\n            result: Execution result payload.\n            status: One of \"completed\", \"failed\", \"skipped\".\n            failure_category: One of \"execution_error\", \"validation_fail\", \"artifact_missing\".\n        \"\"\"\n        entry = {\n            \"task_id\": task_id,\n            \"result\": result,\n            \"status\": status,\n            \"failure_category\": failure_category,\n        }\n        self.tasks.append(task_id)\n        self.results[task_id] = entry\n        \n        # Categorize into specific failure lists\n        if failure_category == \"execution_error\":\n            self.execution_errors.append(task_id)\n        elif failure_category == \"validation_fail\":\n            self.validation_fails.append(task_id)\n        elif failure_category == \"artifact_missing\":\n            self.artifact_missing.append(task_id)\n        elif failure_category is None and status == \"completed\":\n            self.passes.append(task_id)"
    },
    {
        "op": "replace",
        "path": "def to_dict(self) -> Dict[str, Any]:",
        "value": "def to_dict(self) -> Dict[str, Any]:\n        \"\"\"Serialize round result to dictionary with precise failure breakdown.\"\"\"\n        return {\n            \"round_id\": self.metadata.get(\"round_id\", \"\"),\n            \"tasks\": self.tasks,\n            \"results\": {k: self._serialize_entry(v) for k, v in self.results.items()},\n            \"execution_error\": self.execution_errors,\n            \"validation_fail\": self.validation_fails,\n            \"artifact_missing\": self.artifact_missing,\n            \"passes\": self.passes,\n            \"metadata\": self.metadata,\n        }"
    },
    {
        "op": "add_after",
        "path": "def to_dict",
        "value": "\n    def _serialize_entry(self, entry: Dict[str, Any]) -> Dict[str, Any]:\n        \"\"\"Serialize a result entry for JSON output.\"\"\"\n        result = entry[\"result\"]\n        if isinstance(result, Exception):\n            result_str = f\"{type(result).__name__}: {str(result)}\"\n        else:\n            try:\n                result_str = str(result)\n            except Exception:\n                result_str = \"<unserializable>\"\n        return {\n            \"task_id\": entry[\"task_id\"],\n            \"status\": entry[\"status\"],\n            \"failure_category\": entry[\"failure_category\"],\n            \"result_preview\": result_str[:500] if len(result_str) > 500 else result_str,\n        }\n\n    def has_failures(self) -> bool:\n        \"\"\"Check if any failures were recorded.\"\"\"\n        return bool(\n            self.execution_errors or self.validation_fails or self.artifact_missing\n        )\n\n    def should_replan(self) -> bool:\n        \"\"\"\n        Determine if replan should be triggered based on failure categories.\n        Only validation_fail and artifact_missing trigger replan.\n        execution_error triggers retry instead.\n        \"\"\"\n        return bool(self.validation_fails or self.artifact_missing)\n\n    def should_retry(self) -> bool:\n        \"\"\"Determine if retry should be triggered (execution errors only).\"\"\"\n        return bool(self.execution_errors)\n\n    def summary(self) -> str:\n        \"\"\"Generate a human-readable summary of the round result.\"\"\"\n        parts = []\n        parts.append(f\"Round: {self.metadata.get('round_id', 'unknown')}\")\n        parts.append(f\"Total tasks: {len(self.tasks)}\")\n        parts.append(f\"Passes: {len(self.passes)}\")\n        parts.append(f\"Execution errors (retry): {len(self.execution_errors)}\")\n        parts.append(f\"Validation fails (replan): {len(self.validation_fails)}\")\n        parts.append(f\"Artifact missing (replan): {len(self.artifact_missing)}\")\n        if self.execution_errors:\n            parts.append(f\"  Error tasks: {self.execution_errors}\")\n        if self.validation_fails:\n            parts.append(f\"  Validation fail tasks: {self.validation_fails}\")\n        if self.artifact_missing:\n            parts.append(f\"  Artifact missing tasks: {self.artifact_missing}\")\n        return \"\\n\".join(parts)\n\n    def get_failure_report(self) -> Dict[str, List[str]]:\n        \"\"\"Get structured failure report for downstream processing.\"\"\"\n        return {\n            \"execution_error\": self.execution_errors,\n            \"validation_fail\": self.validation_fails,\n            \"artifact_missing\": self.artifact_missing,\n        }"
    }
]
</changes>
</update_file>

Now let me update the import in round_result.py:

<read_file>
<path>src/round_result.py</path>
<lines>1-5</lines>
</read_file>

<update_file>
<path>src/round_result.py</path>
<changes>
[
    {
        "op": "add_after",
        "path": "from typing import Any, Dict, List, Optional",
        "value": "from typing import Any, Dict, List, Optional\nfrom enum import Enum"
    }
]
</changes>
</update_file>

Now let me create the integration point in the execution flow. Let me find where tasks are executed:

<exec>
<command>find src -name "*.py" -exec grep -l "def execute_task\|def run_task\|def process_task" {} \;</command>
</exec>

<read_file>
<path>src/engine.py</path>
</read_file>

Now let me create a patch for the execution engine to integrate the validator:

<create_file>
<path>src/governance/__init__.py</path>
</create_file>

```python
"""
Governance layer for precision control over execution decisions.
"""

from src.governance.result_validator import (
    ResultValidator,
    ValidationResult,
    validate_execution_result,
    classify_failure,
)

__all__ = [
    "ResultValidator",
    "ValidationResult",
    "validate_execution_result",
    "classify_failure",
]
```

Now let me patch the execution engine to use the validator. I'll create a wrapper:

<create_file>
<path>src/governance/execution_governance.py</path>
</create_file>

```python
"""
Governance wrapper for execution engine.

Ensures:
- Result validation before replan decisions
- Proper failure categorization (execution_error vs validation_fail vs artifact_missing)
- Retry vs replan distinction
"""

from typing import Any, Callable, Dict, List, Optional, Tuple

from src.governance.result_validator import (
    ResultValidator,
    ValidationResult,
)


class ExecutionGovernance:
    """
    Wraps execution with governance controls for precision replan triggering.
    
    Usage:
        governance = ExecutionGovernance()
        result, action = governance.execute_with_validation(
            execute_fn=engine.execute,
            task_spec=task,
            expected_artifact_types=["code", "test"],
        )
        # action is one of: "pass", "retry", "replan"
    """

    def __init__(self, validator: Optional[ResultValidator] = None):
        self.validator = validator or ResultValidator()
        self.history: List[Dict[str, Any]] = []

    def execute_with_validation(
        self,
        execute_fn: Callable,
        task_spec: Dict[str, Any],
        expected_artifact_types: Optional[List[str]] = None,
        execution_args: Optional[Dict[str, Any]] = None,
    ) -> Tuple[Any, str, ValidationResult]:
        """
        Execute a task and validate the result.
        
        Returns:
            Tuple of (execution_result, action, validation_result)
            where action is one of: "pass", "retry", "replan"
        """
        # Execute the task
        try:
            execution_result = execute_fn(**(execution_args or {}))
        except Exception as e:
            execution_result = e

        # Validate the result
        validation_result = self.validator.validate(
            execution_result,
            expected_artifact_types=expected_artifact_types,
            task_spec=task_spec,
        )

        # Determine action
        if validation_result.is_valid:
            action = "pass"
        elif self.validator.should_replan(validation_result):
            action = "replan"
        elif self.validator.should_retry(validation_result):
            action = "retry"
        else:
            action = "pass"  # Default: no action needed

        # Record history
        self.history.append({
            "task_id": task_spec.get("task_id", "unknown"),
            "action": action,
            "validation_result": {
                "is_valid": validation_result.is_valid,
                "category": validation_result.category,
                "reason": validation_result.reason,
            },
            "result_preview": str(execution_result)[:200],
        })

        return execution_result, action, validation_result

    def get_replan_candidates(self) -> List[str]:
        """Get task IDs that should be replanned."""
        return [
            h["task_id"]
            for h in self.history
            if h["action"] == "replan"
        ]

    def get_retry_candidates(self) -> List[str]:
        """Get task IDs that should be retried (not replanned)."""
        return [
            h["task_id"]
            for h in self.history
            if h["action"] == "retry"
        ]

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of governance decisions."""
        actions = {}
        for h in self.history:
            action = h["action"]
            actions[action] = actions.get(action, 0) + 1
        return {
            "total": len(self.history),
            "actions": actions,
            "replan_candidates": self.get_replan_candidates(),
            "retry_candidates": self.get_retry_candidates(),
        }
```

Now let me update the main execution flow to use the governance layer. Let me check the executor:

<exec>
<command>find src -name "*.py" -exec grep -l "replan\|REPLAN" {} \;</command>
</exec>

<read_file>
<path>src/replan.py</path>
</read_file>

Let me update replan.py to use the new governance layer:

<update_file>
<path>src/replan.py</path>
<changes>
[
    {
        "op": "add_after",
        "path": "from typing import Any, Dict, List, Optional",
        "value": "from src.governance.result_validator import (\n    ResultValidator,\n    ValidationResult,\n    validate_execution_result,\n    classify_failure,\n)\nfrom src.governance.execution_governance import ExecutionGovernance\nfrom src.round_result import RoundResult"
    },
    {
        "op": "replace",
        "path": "class Replan:",
        "value": "class Replan:\n    \"\"\"\n    Replan orchestrator with precision trigger control.\n    \n    Replan is only triggered for:\n    - validation_fail: result does not meet criteria\n    - artifact_missing: expected artifacts not produced\n    \n    execution_error triggers retry, not replan.\n    \"\"\"\n\n    def __init__(self):\n        self.governance = ExecutionGovernance()\n        self.round_result = RoundResult()\n        self.retry_counters: Dict[str, int] = {}\n        self.max_retries = 3"
    },
    {
        "op": "replace",
        "path": "def replan(self, task_spec: Dict[str, Any], result: Any) -> Optional[Dict[str, Any]]:",
        "value": "def decide(self, task_spec: Dict[str, Any], execution_result: Any, expected_artifact_types: Optional[List[str]] = None) -> str:\n        \"\"\"\n        Decide what action to take based on validated execution result.\n        \n        Returns:\n            One of \"pass\", \"retry\", \"replan\"\n        \"\"\"\n        # Validate and classify\n        validation_result = validate_execution_result(\n            execution_result,\n            expected_artifact_types=expected_artifact_types,\n            task_spec=task_spec,\n        )\n        \n        # Record in round result\n        task_id = task_spec.get(\"task_id\", \"unknown\")\n        if validation_result.is_valid:\n            self.round_result.add_result(task_id, execution_result, \"completed\")\n            return \"pass\"\n        \n        failure_category = validation_result.category\n        \n        if failure_category == \"execution_error\":\n            # Check retry budget\n            retry_count = self.retry_counters.get(task_id, 0)\n            if retry_count < self.max_retries:\n                self.retry_counters[task_id] = retry_count + 1\n                self.round_result.add_result(\n                    task_id, execution_result, \"failed\", failure_category=\"execution_error\"\n                )\n                return \"retry\"\n            else:\n                # Max retries exceeded, fall through to replan\n                self.round_result.add_result(\n                    task_id, execution_result, \"failed\", failure_category=\"execution_error\"\n                )\n                return \"replan\"\n        \n        if failure_category in (\"validation_fail\", \"artifact_missing\"):\n            self.round_result.add_result(\n                task_id, execution_result, \"failed\", failure_category=failure_category\n            )\n            return \"replan\"\n        \n        return \"pass\"\n\n    def get_round_result(self) -> RoundResult:\n        \"\"\"Get the accumulated round result.\"\"\"\n        return self.round_result\n\n    def get_failure_report(self) -> Dict[str, List[str]]:\n        \"\"\"Get structured failure report.\"\"\"\n        return self.round_result.get_failure_report()\n\n    def should_continue(self) -> bool:\n        \"\"\"Check if more work is needed (replan or retry).\"\"\"\n        return self.round_result.should_replan() or self.round_result.should_retry()\n\n    def reset_round(self):\n        \"\"\"Reset for a new round.\"\"\"\n        self.round_result = RoundResult()\n        self.retry_counters = {}\n\n    def replan(self, task_spec: Dict[str, Any], result: Any) -> Optional[Dict[str, Any]]:\n        \"\"\"\n        Legacy replan method - maintained for backward compatibility.\n        Delegates to decide() for action determination.\n        \"\"\"\n        action = self.decide(task_spec, result)\n        if action == \"replan\":\n            # Generate new plan based on failure\n            return self._generate_replan(task_spec, result)\n        return None\n\n    def _generate_replan(self, task_spec: Dict[str, Any], result: Any) -> Dict[str, Any]:\n        \"\"\"Generate a new plan for a failed task.\"\"\"\n        new_plan = {\n            \"original_task_id\": task_spec.get(\"task_id\", \"unknown\"),\n            \"action\": \"replan\",\n            \"failure_category\": self.round_result.execution_errors[-1] if self.round_result.execution_errors else \"validation_fail\",\n            \"new_plan\": {\n                \"task\": f\"Replan: {task_spec.get('task', '')}\",\n                \"failure_analysis\": f\"Failed with category: {result}\",\n                \"corrective_action\": \"Retry with adjusted approach\",\n            }\n        }\n        return new_plan"
    }
]
</changes>
</update_file>

Now let me create a test to verify the implementation works:

<create_file>
<path>tests/test_result_validator.py</path>
</create_file>

```python
"""
Tests for the ResultValidator and precision replan trigger.
"""

import pytest
from src.governance.result_validator import (
    ResultValidator,
    ValidationResult,
    validate_execution_result,
    classify_failure,
)
from src.governance.execution_governance import ExecutionGovernance


class TestResultValidator:
    """Test suite for ResultValidator."""

    def setup_method(self):
        self.validator = ResultValidator()

    def test_passes_valid_result(self):
        """A valid result should pass validation."""
        result = {"status": "ok", "artifacts": [{"type": "code", "path": "/tmp/code.py"}]}
        vr = self.validator.validate(result)
        assert vr.is_valid is True
        assert vr.category == "pass"

    def test_detects_execution_error_exception(self):
        """An Exception result should be classified as execution_error."""
        result = RuntimeError("Division by zero")
        vr = self.validator.validate(result)
        assert vr.is_valid is False
        assert vr.category == "execution_error"

    def test_detects_execution_error_dict(self):
        """A dict with error field should be classified as execution_error."""
        result = {"status": "error", "error": "Timeout exceeded"}
        vr = self.validator.validate(result)
        assert vr.is_valid is False
        assert vr.category == "execution_error"

    def test_detects_artifact_missing(self):
        """Missing expected artifacts should be detected."""
        result = {"status": "ok"}
        vr = self.validator.validate(
            result, expected_artifact_types=["code", "test"]
        )
        assert vr.is_valid is False
        assert vr.category == "artifact_missing"

    def test_detects_artifact_missing_none(self):
        """None result should be artifact_missing."""
        vr = self.validator.validate(None, expected_artifact_types=["code"])
        assert vr.is_valid is False
        assert vr.category == "artifact_missing"

    def test_detects_validation_fail_missing_keys(self):
        """Missing expected output keys should be validation_fail."""
        result = {"some_key": "value"}
        task_spec = {"expected_output_keys": ["required_key"]}
        vr = self.validator.validate(result, task_spec=task_spec)
        assert vr.is_valid is False
        assert vr.category == "validation_fail"

    def test_should_replan_validation_fail(self):
        """validation_fail should trigger replan."""
        vr = ValidationResult(is_valid=False, category="validation_fail", reason="test")
        assert self.validator.should_replan(vr) is True

    def test_should_replan_artifact_missing(self):
        """artifact_missing should trigger replan."""
        vr = ValidationResult(is_valid=False, category="artifact_missing", reason="test")
        assert self.validator.should_replan(vr) is True

    def test_should_not_replan_execution_error(self):
        """execution_error should NOT trigger replan."""
        vr = ValidationResult(is_valid=False, category="execution_error", reason="test")
        assert self.validator.should_replan(vr) is False

    def test_should_retry_execution_error(self):
        """execution_error should trigger retry."""
        vr = ValidationResult(is_valid=False, category="execution_error", reason="test")
        assert self.validator.should_retry(vr) is True

    def test_should_not_retry_validation_fail(self):
        """validation_fail should NOT trigger retry."""
        vr = ValidationResult(is_valid=False, category="validation_fail", reason="test")
        assert self.validator.should_retry(vr) is False


class TestExecutionGovernance:
    """Test suite for ExecutionGovernance."""

    def setup_method(self):
        self.governance = ExecutionGovernance()

    def test_execute_success(self):
        """Successful execution should return 'pass' action."""
        def successful_fn():
            return {"status": "ok", "artifacts": [{"type": "code"}]}

        result, action, vr = self.governance.execute_with_validation(
            execute_fn=successful_fn,
            task_spec={"task_id": "test-1"},
        )
        assert action == "pass"
        assert vr.is_valid is True

    def test_execute_exception(self):
        """Execution with exception should return 'retry' action."""
        def failing_fn():
            raise ValueError("test error")

        result, action, vr = self.governance.execute_with_validation(
            execute_fn=failing_fn,
            task_spec={"task_id": "test-2"},
        )
        assert action == "retry"
        assert vr.category == "execution_error"

    def test_execute_artifact_missing(self):
        """Missing artifacts should return 'replan' action."""
        def no_artifact_fn():
            return {"status": "ok"}

        result, action, vr = self.governance.execute_with_validation(
            execute_fn=no_artifact_fn,
            task_spec={"task_id": "test-3"},
            expected_artifact_types=["code"],
        )
        assert action == "replan"
        assert vr.category == "artifact_missing"

    def test_execute_validation_fail(self):
        """Validation failure should return 'replan' action."""
        def bad_result_fn():
            return {"some_key": "value"}

        result, action, vr = self.governance.execute_with_validation(
            execute_fn=bad_result_fn,
            task_spec={"task_id": "test-4", "expected_output_keys": ["required_key"]},
        )
        assert action == "replan"
        assert vr.category == "validation_fail"

    def test_history_tracks_decisions(self):
        """Execution history should be recorded."""
        def fn():
            return {"status": "ok"}

        self.governance.execute_with_validation(
            execute_fn=fn,
            task_spec={"task_id": "test-5"},
        )
        assert len(self.governance.history) == 1
        assert self.governance.history[0]["action"] == "pass"

    def test_get_replan_candidates(self):
        """Should identify replan candidates."""
        def bad_fn():
            return {}

        self.governance.execute_with_validation(
            execute_fn=bad_fn,
            task_spec={"task_id": "test-6"},
            expected_artifact_types=["code"],
        )
        candidates = self.governance.get_replan_candidates()
        assert "test-6" in candidates


class TestClassifyFailure:
    """Test suite for the classify_failure convenience function."""

    def test_classify_exception(self):
        """Exception should be classified as execution_error with no replan."""
        category, should_replan = classify_failure(RuntimeError("fail"))
        assert category == "execution_error"
        assert should_replan is False

    def test_classify_artifact_missing(self):
        """Missing artifacts should trigger replan."""
        category, should_replan = classify_failure(
            {"status": "ok"},
            expected_artifact_types=["code"],
        )
        assert category == "artifact_missing"
        assert should_replan is True

    def test_classify_valid(self):
        """Valid result should not replan."""
        category, should_replan = classify_failure({"status": "ok"})
        assert category == "pass"
        assert should_replan is False
```

Now let me create the __init__.py for tests:

<create_file>
<path>tests/__init__.py</path>
</create_file>

```python
"""Test suite for governance layer."""
```

Let me also add the ROUND_RESULT.json output format documentation:

<create_file>
<path>docs/ROUND_RESULT_FORMAT.md</path>
</create_file>

```markdown
# ROUND_RESULT.json Format

The round result file now uses precise failure categorization to distinguish between retry and replan triggers.

## Structure

```json
{
  "execution_error": ["task-1", "task-3"],
  "validation_fail": ["task-2"],
  "artifact_missing": ["task-4"],
  "passes": ["task-5", "task-6"],
  "tasks": ["task-1", "task-2", "task-3", "task-4", "task-5", "task-6"],
  "results": {
    "task-1": {
      "task_id": "task-1",
      "status": "failed",
      "failure_category": "execution_error",
      "result_preview": "ValueError: division by zero"
    }
  },
  "metadata": {
    "round_id": "R008"
  }
}
```

## Failure Categories

| Category | Description |