# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import datetime
from pathlib import Path


def write_flow_report(base_dir: str | Path, result: dict) -> str:
    base = Path(base_dir)
    out_dir = base / "exports" / "test_reports"
    out_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    flow_code = str(result.get("flow_code") or "FLOW-UNKNOWN").strip()
    file_path = out_dir / f"{flow_code}-{ts}.md"

    steps = result.get("steps") or []
    lines = [
        f"# {flow_code} {result.get('flow_name', '')}".strip(),
        "",
        f"- 时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 测试订单：{result.get('order_code', '-')}",
        f"- 结果：{'PASS' if result.get('success') else 'FAIL'}",
        "",
        "## 步骤结果",
    ]

    if not steps:
        lines.append("- 无步骤信息")
    else:
        for i, step in enumerate(steps, start=1):
            icon = "✅" if step.get("ok") else "❌"
            name = step.get("name") or f"step_{i}"
            detail = step.get("detail") or ""
            lines.append(f"{i}. {name} {icon} - {detail}")

    lines.extend(
        [
            "",
            "## 总结",
            str(result.get("summary") or "-"),
            "",
            "## 下一步建议",
            str(result.get("next_action") or "-"),
            "",
            "## 附加信息",
            f"- artifacts: {result.get('artifacts') or {}}",
            "",
        ]
    )

    file_path.write_text("\n".join(lines), encoding="utf-8")
    return str(file_path)