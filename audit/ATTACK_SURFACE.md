# Attack surface (every externally callable entry point)

State read/written abbreviations: OWN owner · PEND pending_owner · MODS moderators · POL policy fields · WIN window · NEXT next_case_id · CASES cases.

| Method | Caller | Writes | Preconditions | Inputs validated | Non-det | Errors (all `[EXPECTED]` unless noted) |
|---|---|---|---|---|---|---|
| `publish_policy(policy_json)` | owner | POL, version map | policy differs from current | size ≤8192 B, JSON depth ≤4, no dup keys/NaN, strict schema, ids, ranks, UTF-8 encodable | – | NOT_OWNER, BAD_POLICY_*, BAD_RULE_*, DUPLICATE_RULE_ID, BAD_ACTION_RANK, BAD_ENCODING, POLICY_UNCHANGED |
| `set_appeal_window(seconds)` | owner | WIN (new cases only) | 86400 ≤ s ≤ 31 536 000 (v1.1) | int, not bool | – | NOT_OWNER, BAD_APPEAL_WINDOW |
| `add_moderator(a)` / `remove_moderator(a)` | owner | MODS | non-zero / present | Address | – | NOT_OWNER, ZERO_ADDRESS, ALREADY_MODERATOR, NOT_MODERATOR |
| `transfer_ownership(a)` | owner | PEND | a ≠ zero | Address | – | NOT_OWNER, ZERO_ADDRESS |
| `accept_ownership()` | pending owner | OWN, PEND | pending set & caller==pending | – | – | NOT_PENDING_OWNER |
| `record_moderation_action(subject, rank, policy_json, rule_ids, content, context, reason_code, explanation, evidence_json)` | moderator | CASES, NEXT | policy configured; subject ≠ 0, ≠ sender; policy hash == current; rules exist; rank ≤ max cap | all sizes in bytes, charsets, counts, evidence schema, duplicate content, UTF-8 | – | NOT_MODERATOR, POLICY_NOT_CONFIGURED, ZERO_ADDRESS, SELF_ACTION, BAD_*, UNKNOWN_RULE_ID, DUPLICATE_*, ACTION_EXCEEDS_POLICY, POLICY_HASH_MISMATCH, EVIDENCE_TOO_LARGE |
| `submit_appeal(case_id, statement, evidence_json)` | subject only | case.appeal_commitment/state/appealed_at | state ACTION_RECORDED, now ≤ deadline | statement ≤2000 B, evidence schema | – | CASE_NOT_FOUND, NOT_SUBJECT, APPEAL_ALREADY_SUBMITTED, INVALID_STATE, APPEAL_WINDOW_CLOSED, BAD_* |
| `resolve_appeal(case_id, policy, content, context, explanation, mod_evidence, statement, appeal_evidence)` | **anyone** | case.* (verdict) **after** consensus | state APPEAL_SUBMITTED; every commitment recomputed | all bundle fields re-validated | **leader/validator LLM** | CASE_NOT_FOUND, NOT_APPEALED, INVALID_STATE, *_MISMATCH, PROMPT_TOO_LARGE, `[LLM_ERROR]` LLM_UNUSABLE/LLM_ERROR/RESULT_INVALID; fatal provider failures surface as `INTERNAL_ERROR` |
| `close_unappealed_case(case_id)` | anyone | case.state/resolved_at | state RECORDED, now > deadline | – | – | CASE_NOT_FOUND, INVALID_STATE, APPEAL_WINDOW_OPEN |
| views `get_case`, `get_current_policy_metadata`, `get_policy_hash`, `is_moderator`, `get_configuration`, `get_limits` | anyone | – | – | ids range-checked | – | CASE_NOT_FOUND, POLICY_VERSION_NOT_FOUND |

Private helpers on the security path: `_validate_policy`, `_validate_evidence`, `_commit`, `_action_commitment`, `_appeal_commitment`, `_build_prompt`, `_assess`, `_normalize_findings`, `_check_result`, `_derive_outcome`, `_get_case`, `_only_owner`, `_self_hex`.
Externally controlled inputs: every parameter above; transaction timestamp; LLM output; (indirectly) validator behaviour. There is **no** web access, cross-contract call, value transfer, event emission or `__receive__`.
Pinned by `tests/direct/test_cases.py::test_public_interface_is_pinned…` (AST): no other callable name exists.
