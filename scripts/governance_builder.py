from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOV_DIR = ROOT / "runtime" / "governance"

RULES = {
    "PERMANENT_RULES.md": """# PERMANENT_RULES

- Do not scan full repo unless explicitly required.
- Do not rewrite unrelated modules.
- Prefer local patch over architecture rewrite.
- Preserve working systems.
- Minimize blast radius.
- Do not modify database unless explicitly required.
- Do not modify UI unless explicitly required.
""",
    "BLUEPRINT_RULES.md": """# BLUEPRINT_RULES

Current Phase: R006

Focus:
- Queue
- Governance
- Automation

Avoid:
- UI redesign
- New execution engines
- Product expansion
- Architecture rewrite
""",
    "ROUND_RULES.md": """# ROUND_RULES

Current Round: R006 Governance Layer

Allowed:
- Build governance files
- Inject governance into prompts

Forbidden:
- Modify queue engine
- Modify execution engine
- Modify context brain
- Scan full repo
""",
    "TEMP_RULES.md": """# TEMP_RULES

Active Patch:
R006-005 Governance Injection

Rules:
- Only patch prompt injection.
- Do not create new architecture.
- Do not touch unrelated files.
""",
}


def main() -> int:
    GOV_DIR.mkdir(parents=True, exist_ok=True)

    for filename, content in RULES.items():
        path = GOV_DIR / filename
        path.write_text(content, encoding="utf-8")
        print(f"Generated: {path.relative_to(ROOT)}")

    print("Governance files ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())