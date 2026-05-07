# Verification Plan

The verification generator must derive checks from `ACTION_PACKAGE.json` and `verification_schema.json`.

Required checks:

- `write_file` + `append_file` leave `test008_a.txt` content as `AB`
- `copy_file` leaves `test008_b.txt` equal to `test008_a.txt`
- `update_json_value` leaves `test008.json.status` equal to `ok`
- `RESULT.json files_changed` includes all changed files
- Gate passes only after independent verification
