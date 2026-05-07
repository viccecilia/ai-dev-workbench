from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib import error, request


ROOT = Path(__file__).resolve().parents[1]
ENGINE_CONFIG_PATH = ROOT / "config" / "execution_engine_config.json"
DEFAULT_LOG_PATH = ROOT / "runtime" / "api_context" / "API_SMOKE_TEST_LOG.json"
ALLOWED_ENGINES = {"openai_api", "deepseek_api"}
SMOKE_PROMPT = "Return OK if you can respond."


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def engine_config(engine: str, config_path: str | Path = ENGINE_CONFIG_PATH) -> dict[str, Any]:
    config = read_json(Path(config_path))
    engines = config.get("engines") if isinstance(config.get("engines"), dict) else {}
    item = engines.get(engine)
    return item if isinstance(item, dict) else {}


def append_log(entry: dict[str, Any], log_path: str | Path = DEFAULT_LOG_PATH) -> dict[str, Any]:
    log_path = Path(log_path)
    existing = read_json(log_path)
    entries = existing.get("entries") if isinstance(existing.get("entries"), list) else []
    entries.append(entry)
    payload = {"entries": entries[-100:]}
    write_json(log_path, payload)
    return {"log_path": str(log_path), "entries_count": len(payload["entries"])}


def classify_exception(exc: Exception) -> str:
    if isinstance(exc, TimeoutError):
        return "timeout"
    if isinstance(exc, error.URLError):
        reason = str(getattr(exc, "reason", exc)).lower()
        if "timed out" in reason or "timeout" in reason:
            return "timeout"
        return "connection_error"
    return "connection_error"


def build_result(
    engine: str,
    status: str,
    error_type: str = "",
    message: str = "",
    response_text: str = "",
    latency_ms: int = 0,
) -> dict[str, Any]:
    return {
        "engine": engine,
        "status": status,
        "error_type": error_type,
        "message": message,
        "response_text": response_text,
        "latency_ms": latency_ms,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }


def run_smoke_test(
    engine: str,
    config_path: str | Path = ENGINE_CONFIG_PATH,
    log_path: str | Path = DEFAULT_LOG_PATH,
    timeout: int = 20,
    max_tokens: int = 20,
) -> dict[str, Any]:
    started = time.perf_counter()
    if engine not in ALLOWED_ENGINES:
        result = build_result(
            engine,
            status="blocked",
            error_type="unsupported_engine",
            message="API smoke test only supports openai_api and deepseek_api.",
        )
        result["log"] = append_log(result, log_path)
        return result

    cfg = engine_config(engine, config_path)
    api_key_env = str(cfg.get("api_key_env") or "")
    api_key = os.environ.get(api_key_env)
    if not api_key:
        result = build_result(
            engine,
            status="blocked",
            error_type="no_api_key",
            message=f"Missing environment variable: {api_key_env}",
        )
        result["log"] = append_log(result, log_path)
        return result

    base_url = str(cfg.get("base_url") or "").rstrip("/")
    model = str(cfg.get("model") or "")
    if not base_url or not model:
        result = build_result(
            engine,
            status="blocked",
            error_type="invalid_config",
            message="Engine base_url or model is missing.",
        )
        result["log"] = append_log(result, log_path)
        return result

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": SMOKE_PROMPT}],
    }
    if engine == "openai_api":
        payload["max_completion_tokens"] = max_tokens
    else:
        payload["max_tokens"] = max_tokens
        payload["temperature"] = 0
    req = request.Request(
        url=f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        latency_ms = int((time.perf_counter() - started) * 1000)
        data = json.loads(raw)
        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            response_text = ""
        else:
            first = choices[0] if isinstance(choices[0], dict) else {}
            message = first.get("message") if isinstance(first.get("message"), dict) else {}
            response_text = str(message.get("content", "")).strip()
        if not response_text:
            result = build_result(engine, "error", "invalid_response", "API response did not contain message content.", "", latency_ms)
        else:
            result = build_result(engine, "ok", "", "API smoke test returned a response.", response_text, latency_ms)
    except TimeoutError as exc:
        latency_ms = int((time.perf_counter() - started) * 1000)
        result = build_result(engine, "error", "timeout", str(exc), "", latency_ms)
    except error.HTTPError as exc:
        latency_ms = int((time.perf_counter() - started) * 1000)
        body = exc.read().decode("utf-8", errors="replace")
        result = build_result(engine, "error", "connection_error", f"HTTPError {exc.code}: {body}", "", latency_ms)
    except Exception as exc:
        latency_ms = int((time.perf_counter() - started) * 1000)
        result = build_result(engine, "error", classify_exception(exc), str(exc), "", latency_ms)

    result["log"] = append_log(result, log_path)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a minimal read-only API smoke test.")
    parser.add_argument("--engine", required=True, choices=sorted(ALLOWED_ENGINES))
    parser.add_argument("--config-path", default=str(ENGINE_CONFIG_PATH))
    parser.add_argument("--log-path", default=str(DEFAULT_LOG_PATH))
    parser.add_argument("--timeout", type=int, default=20)
    parser.add_argument("--max-tokens", type=int, default=20)
    args = parser.parse_args()

    result = run_smoke_test(
        engine=args.engine,
        config_path=args.config_path,
        log_path=args.log_path,
        timeout=args.timeout,
        max_tokens=args.max_tokens,
    )
    print(json.dumps(result, ensure_ascii=True, indent=2))
    raise SystemExit(0 if result["status"] == "ok" else 1)


if __name__ == "__main__":
    main()
