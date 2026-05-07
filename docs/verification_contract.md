# Verification Contract

The local action verification layer derives checks from `ACTION_PACKAGE.json`. Verification must not rely on hard-coded marker-only behavior.

Schema path:

```text
runtime/verification/verification_schema.json
```

## Required Behavior

Verification is required for every local action.

If an `action_type` has no strategy in `verification_schema.json`, verification must fail.

## Strategies

`write_file`

- Strategy: `target_text_equals_content`
- Target file exists
- Target content equals `action.content`

`append_file`

- Strategy: `target_text_contains_content`
- Target file exists
- Target content contains `action.content`

`copy_file`

- Strategy: `target_content_equals_source_content`
- Source file exists
- Target file exists
- Target content equals source content

`update_json_value`

- Strategy: `json_path_value_equals_action_value`
- Target file exists
- Target JSON is valid
- JSON key path value equals `action.value`

## Unsupported Actions

Unsupported action types must fail verification with a clear reason. Verification must never silently pass an action without a strategy.
