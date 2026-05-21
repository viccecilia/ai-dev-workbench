# Test Output

Planned validation:

- `python -B -m scripts.failure_containment_system --self-test`
- `python -B -m scripts.failure_containment_system --round-id ROUND-R070`
- `python -B -m scripts.codex_scope_scanner --round-id ROUND-R070`
- `python -m compileall .`
- `pytest`

Initial containment validation passed before full verification: self-test passed; real R070 run passed with containment_level=isolate and block_new_rounds=true.
