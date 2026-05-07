from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESPONSE_MD = ROOT / "runtime" / "api_context" / "API_JUDGMENT_RESPONSE.md"
DEFAULT_RESPONSE_JSON = ROOT / "runtime" / "api_context" / "API_JUDGMENT_RESPONSE.json"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "api_context" / "API_JUDGMENT_RESULT.json"
ALLOWED_DECISIONS = {"continue", "retry", "supplement_task", "supplement_round", "stop"}
ALLOWED_RISK_LEVELS = {"low", "medium", "high"}


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def extract_json_text(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("{") and stripped.endswith("}"):
        return stripped
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    if fenced:
        return fenced.group(1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        return text[start : end + 1].strip()
    return stripped


def load_response(response_path: Path) -> tuple[dict[str, Any], str]:
    raw = read_text(response_path)
    if not raw:
        return {}, "empty_response"
    json_text = extract_json_text(raw)
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as exc:
        return {"_raw": raw, "_json_error": str(exc)}, "invalid_json"
    if not isinstance(data, dict):
        return {"value": data}, "invalid_shape"
    return data, "parsed"


def validate_response(data: dict[str, Any], parse_status: str) -> tuple[str, list[str]]:
    errors: list[str] = []
    if parse_status != "parsed":
        errors.append(parse_status)
        return "blocked", errors

    decision = data.get("decision")
    if decision not in ALLOWED_DECISIONS:
        errors.append(f"unknown decision: {decision}")

    risk_level = data.get("risk_level")
    if risk_level not in ALLOWED_RISK_LEVELS:
        errors.append(f"unknown risk_level: {risk_level}")

    confidence = data.get("confidence")
    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
        errors.append("confidence must be a number")
    elif confidence < 0.0 or confidence > 1.0:
        errors.append("confidence must be between 0.0 and 1.0")

    if not isinstance(data.get("required_files", []), list):
        errors.append("required_files must be an array")
    if not isinstance(data.get("forbidden_actions", []), list):
        errors.append("forbidden_actions must be an array")

    return ("accepted" if not errors else "rejected"), errors


def parse_api_judgment_result(
    response_path: str | Path | None = None,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    response_md_path: str | Path = DEFAULT_RESPONSE_MD,
    response_json_path: str | Path = DEFAULT_RESPONSE_JSON,
) -> dict[str, Any]:
    output_path = resolve_workspace_path(output_path)
    if response_path:
        source_path = resolve_workspace_path(response_path)
    else:
        json_path = resolve_workspace_path(response_json_path)
        md_path = resolve_workspace_path(response_md_path)
        source_path = json_path if json_path.exists() else md_path

    data, parse_status = load_response(source_path)
    validation_status, errors = validate_response(data, parse_status)
    result = {
        "status": validation_status,
        "parse_status": parse_status,
        "source_path": str(source_path),
        "decision": data.get("decision") if validation_status == "accepted" else "",
        "reason": data.get("reason", "") if validation_status == "accepted" else "",
        "confidence": data.get("confidence") if validation_status == "accepted" else None,
        "risk_level": data.get("risk_level", "") if validation_status == "accepted" else "",
        "recommended_next_action": data.get("recommended_next_action", "") if validation_status == "accepted" else "",
        "required_files": data.get("required_files", []) if validation_status == "accepted" else [],
        "forbidden_actions": data.get("forbidden_actions", []) if validation_status == "accepted" else [],
        "errors": errors,
        "raw_response": data,
    }
    write_json(output_path, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse and validate an API judgment response.")
    parser.add_argument("--response-path")
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    args = parser.parse_args()

    result = parse_api_judgment_result(response_path=args.response_path, output_path=args.output_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] == "accepted" else 1)


if __name__ == "__main__":
    main()
