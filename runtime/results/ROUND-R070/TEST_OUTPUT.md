# Test Output

- `python -B -m scripts.failure_containment_system --self-test`: PASS
- `python -B -m scripts.failure_containment_system --round-id ROUND-R070`: PASS, containment_level=isolate, block_new_rounds=true
- `python -B -m scripts.codex_scope_scanner --round-id ROUND-R070`: PASS
- `python -m compileall .`: PASS
- `pytest`: PASS, 407 passed in 167.82s
