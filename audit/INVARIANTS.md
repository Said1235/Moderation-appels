# Formal invariants (I1–I24) — contract v1.1

Notation: `C[i]` = case i; `S(C)` = state. "Positive/Negative" tests are in `tests/direct` (d/) or `tests/security` (s/). Status = holds in all executed layers (Direct, model-based sequences, real executor where noted).

| # | Statement | Code | Positive test | Negative / adversarial test | Holds |
|---|---|---|---|---|---|
| I1 | Only `owner` changes owner-protected state (policy, moderators, window, pending owner) | `_only_owner` | s/access_control::owner_operations_work_for_the_owner | s/…::owner_operations_reject_every_non_owner_role (5 ops × 4 roles); origin variant | ✔ |
| I2 | A case never receives two accepted verdicts | `resolve_appeal` state gate + F-02 re-check | d/resolution::happy_path | s/failure_and_finalization::second_accepted_verdict_can_never_overwrite_the_first; s/audit_findings::F02 (simulated interleaving) | ✔ (v1.1; **v1.0 violated under interleaving**, F-02) |
| I3 | A case with a terminal state cannot be appealed again | `submit_appeal` | d/cases::appeal_commitment_and_single_appeal | s/state_machine::transition_table (appeal × 6 states) | ✔ |
| I4 | `resolve_appeal` only from `APPEAL_SUBMITTED` | state gates | d/resolution | s/state_machine::transition_table; failure tests (`NOT_APPEALED`, `INVALID_STATE`) | ✔ |
| I5 | `submit_appeal` only while `now ≤ appeal_deadline` | `submit_appeal` | d/cases::appeal_deadline_boundaries (−1,0) | same (+1, +1 day); real executor deadline+1 | ✔ (Direct + real) |
| I6 | Resolution uses exactly the policy bound to the case | `policy_hash != case.policy_hash`, `policy_hash_by_version` | s/recovery_bundle::old_bundle_still_resolves_after_a_policy_update | s/…::the_current_policy_cannot_be_substituted…; mutant "current policy used" | ✔ |
| I7 | Changing policy/window/moderators never alters existing cases | immutable case fields | s/access_control::owner_cannot_rewrite_history… | d/cases::policy_update_never_alters_existing_cases; window test | ✔ |
| I8 | Resolution with altered original evidence is impossible | action commitment recomputation | d/resolution::happy_path | d/resolution::mismatched_bundle… (11) ; s/recovery_bundle (23 variants) | ✔ |
| I9 | A substituted item cannot keep a valid-looking identifier | ids inside canonical evidence | – | s/recovery_bundle: renamed/extra/dropped/swapped evidence | ✔ |
| I10 | A missing/malformed finding never becomes a favourable one | `_normalize_findings` returns None → unusable | d/resolution::unusable_llm_output… (21) | s/consensus_adversarial (25+ shapes); s/properties fuzz | ✔ |
| I11 | Overall outcome is a pure function of the full accepted findings | `_derive_outcome` | s/properties::outcome_function_equals_the_completion_oracle | mutant "one criterion ignored" | ✔ |
| I12 | Failed/undetermined consensus yields no verdict | writes after consensus | – | s/failure_and_finalization (10 failure classes ×3 retries); real executor provider 5xx/429/empty/garbage | ✔ |
| I13 | A failed adjudication leaves storage unchanged | same | – | `full_state` equality incl. bystander case | ✔ (see test-quality note T1) |
| I14 | Duplicate transactions create no duplicate logical action | state gates | s/state_machine::repeated_calls… | idempotency tests; model-based sequences | ✔ |
| I15 | Case identity is the contract counter, never inferred from wallet history | `next_case_id` | s/state_machine::case_identity_exact_lookup… | ids 0,6,−1,2^70 → `CASE_NOT_FOUND` | ✔ |
| I16 | `get_case(i)` returns exactly case i | `_get_case` | same | mutant "case lookup returns another case" | ✔ |
| I17 | Unauthorized addresses cannot change policy | I1 | – | I1 tests | ✔ |
| I18 | Existing cases keep their policy snapshot (version+hash) | `policy_version`, `policy_hash` stored | d/cases::record_returns_exact_ids… | I7 tests | ✔ |
| I19 | No user-controlled field overrides contract decision rules | fixed prompt head; closed vocabularies; no verdict key | s/prompt_injection::instruction_text_is_byte_identical… (12 payloads × all channels) | s/…::model_cannot_redefine_policy_case_or_findings_set | ✔ structurally; **model resistance NOT VERIFIED** |
| I20 | Omitted/duplicated/reordered/substituted input fields cannot be exploited | strict schemas, length-prefixed commitments | s/commitment_integrity::encoding_is_unambiguous… | s/properties::commitment_encoding_is_injective_on_field_lists (hypothesis) | ✔ |
| I21 | Commitments are bound to the contract instance (v1.1) | `_self_hex()` in MA2 commitments | s/commitment_integrity::…bound_to_this_contract_instance | real executor: two instances → different commitments | ✔ (v1.0 ✗, F-01) |
| I22 | Authority = immediate caller (`sender`), never `origin` | `gl.message.sender_address` | s/access_control (origin tests) | real executor sender/origin scenarios; mutants "origin" ×2 | ✔ |
| I23 | `UNAPPEALED_CLOSED` never carries a verdict | `close_unappealed_case` | d/cases::close_unappealed_case | model-based: no outcome on closed | ✔ |
| I24 | Every accepted submission is evaluable (prompt ≤ 64 KiB) | bounds + `_fail("PROMPT_TOO_LARGE")` | d/adversarial::worst_case_prompt… (42 634 B) | real executor worst case 5 rules / 10+ KB evidence | ✔ |
