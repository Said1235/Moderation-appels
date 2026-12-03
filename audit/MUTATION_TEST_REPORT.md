# Mutation test report

Run: 64 single-point mutants of contract v1.1 (`tools/mutants_moderation_appeals.py`), runner `tools/mutation_runner.py`, stages: `tests/direct` first, `tests/security` only for survivors of the first stage. Raw log: `evidence/03_mutation_run.txt` (the run was resumed in range chunks after a sandbox restart; every mutant has exactly one line).

**Killed 61 / 64; survived 3.** Killed by `tests/direct`: 56; killed only by the new `tests/security` stage: 5.
Mutation score is reported only for this mutant set (it is not a general proof of test adequacy).

| # | Mutation | Result | Killing test (first failure) |
|---:|---|---|---|
| 0 | validator ignores leader findings | KILLED | direct :: test_validator_disagrees_on_any_finding_difference |
| 1 | validator does not check the leader result shape | KILLED | direct :: test_malformed_leader_results_are_rejected_even_if_the_validator_would_agree |
| 2 | validator agrees with an errored leader | KILLED | direct :: test_leader_error_is_never_agreed_with |
| 3 | validator never compares status (OK vs FAILED) | SURVIVED | — |
| 4 | validator accepts any matching failure code | KILLED | direct :: test_leader_declared_failure_requires_the_validator_to_observe_the_same_failure |
| 5 | validator is unconditionally True | SURVIVED | — |
| 6 | unsandboxed nondet API | KILLED | direct :: test_only_the_sandboxed_nondet_api_and_no_legacy_names |
| 7 | failed consensus result stored as verdict | KILLED | direct :: test_cross_manifest_duplicate_evidence_is_shown_but_not_citable |
| 8 | missing findings accepted | KILLED | direct :: test_structured_mutations_of_a_valid_result_are_rejected |
| 9 | duplicate rule findings accepted | KILLED | direct :: test_unusable_llm_output_reverts_and_leaves_the_case_pending |
| 10 | finding/reason compatibility not enforced | KILLED | direct :: test_unusable_llm_output_reverts_and_leaves_the_case_pending |
| 11 | invented evidence refs accepted | KILLED | direct :: test_cross_manifest_duplicate_evidence_is_shown_but_not_citable |
| 12 | duplicate evidence refs accepted | KILLED | direct :: test_unusable_llm_output_reverts_and_leaves_the_case_pending |
| 13 | extra keys in findings accepted | KILLED | direct :: test_structured_mutations_of_a_valid_result_are_rejected |
| 14 | extra top-level keys (overall verdict) accepted | KILLED | direct :: test_unusable_llm_output_reverts_and_leaves_the_case_pending |
| 15 | non-canonical leader result accepted | KILLED | direct :: test_malformed_leader_results_are_rejected_even_if_the_validator_would_agree |
| 16 | LLM reply not bounded | KILLED | direct :: test_unusable_llm_output_reverts_and_leaves_the_case_pending |
| 17 | duplicate JSON keys accepted | KILLED | direct :: test_invalid_policies_are_rejected_and_change_nothing |
| 18 | JSON depth not checked | KILLED | direct :: test_invalid_evidence_manifests |
| 19 | outcome uses min instead of max cap | KILLED | direct :: test_derive_outcome_matrix |
| 20 | indeterminate rules never block a MODIFIED | KILLED | direct :: test_derive_outcome_matrix |
| 21 | all-not-established is not REVERSED | KILLED | direct :: test_hostile_text_everywhere_stays_inside_the_single_data_object |
| 22 | action commitment not checked | KILLED | direct :: test_json_documents_are_canonicalized_but_text_fields_are_byte_exact |
| 23 | appeal commitment not checked | KILLED | direct :: test_mismatched_bundle_is_rejected_before_any_llm_call |
| 24 | policy hash not checked at resolution | KILLED | direct :: test_mismatched_bundle_is_rejected_before_any_llm_call |
| 25 | content not bound by the commitment | KILLED | direct :: test_action_commitment_matches_an_independent_recomputation |
| 26 | terminal case can be resolved again | KILLED | security :: test_transition_table |
| 27 | anyone can appeal | KILLED | direct :: test_appeal_authorization |
| 28 | appeal deadline exclusive | KILLED | direct :: test_appeal_deadline_boundaries |
| 29 | closure allowed at the deadline | KILLED | direct :: test_close_unappealed_case |
| 30 | owner check removed | KILLED | direct :: test_owner_only_operations |
| 31 | moderator check removed | KILLED | direct :: test_record_authorization_and_party_rules |
| 32 | action rank not capped by the policy | KILLED | direct :: test_invalid_actions_are_rejected_without_state_change |
| 33 | second appeal not detected | KILLED | direct :: test_appeal_commitment_and_single_appeal |
| 34 | line separators not escaped in the prompt | KILLED | direct :: test_hostile_text_everywhere_stays_inside_the_single_data_object |
| 35 | duplicate evidence content accepted | KILLED | direct :: test_duplicate_content_under_different_ids_is_rejected_within_a_manifest |
| 36 | cross-manifest duplicates citable | KILLED | direct :: test_cross_manifest_duplicate_evidence_is_shown_but_not_citable |
| 37 | comment glued under the runner header | KILLED | direct :: test_runner_header_parses_to_exactly_the_pinned_runner |
| 38 | unchanged policy republished | KILLED | direct :: test_publish_policy_versions_and_hash_stability |
| 39 | case id range not checked | KILLED | direct :: test_appeal_authorization |
| 40 | state always UPHELD | KILLED | direct :: test_worst_case_prompt_fits_the_budget_and_is_still_evaluable |
| 41 | byte bound (multibyte) removed | KILLED | direct :: test_multibyte_text_is_bounded_in_bytes_not_characters |
| 42 | window change alters existing deadlines | KILLED | direct :: test_window_change_does_not_alter_existing_deadlines |
| 43 | ownership transferred without acceptance | KILLED | direct :: test_two_step_ownership_transfer |
| 44 | unappealed closure is upheld | KILLED | direct :: test_close_unappealed_case |
| 45 | AUDIT remove post-consensus state re-check (F-02) | KILLED | security :: test_F02_post_consensus_state_recheck_prevents_overwriting_an_accepted_verdict |
| 46 | AUDIT action commitment not instance-bound (F-01) | KILLED | direct :: test_action_commitment_matches_an_independent_recomputation |
| 47 | AUDIT appeal commitment not instance-bound (F-01) | KILLED | direct :: test_appeal_commitment_and_single_appeal |
| 48 | AUDIT result commitment not instance-bound (F-01) | KILLED | direct :: test_happy_path_stores_only_the_accepted_result |
| 49 | AUDIT appeal window floor back to 1 h (F-03) | KILLED | direct :: test_appeal_window_bounds |
| 50 | AUDIT case lookup returns another case | KILLED | direct :: test_prompt_marker_depends_on_the_data_so_it_cannot_be_forged |
| 51 | AUDIT validator exception counts as agreement | KILLED | security :: test_validator_with_a_generic_exception_in_its_own_llm_does_not_count_as_agreement |
| 52 | AUDIT provider failure becomes a default NOT_ESTABLISHED verdict | KILLED | direct :: test_llm_provider_failure_is_not_a_verdict |
| 53 | AUDIT current policy used instead of case-bound policy | KILLED | security :: test_old_bundle_still_resolves_after_a_policy_update |
| 54 | AUDIT state written BEFORE consensus completes | KILLED | direct :: test_hostile_text_everywhere_stays_inside_the_single_data_object |
| 55 | AUDIT wrong caller identity (origin) for owner checks | KILLED | direct :: test_owner_only_operations |
| 56 | AUDIT wrong caller identity (origin) for moderators | KILLED | direct :: test_hostile_text_everywhere_stays_inside_the_single_data_object |
| 57 | AUDIT one criterion finding ignored in the outcome | KILLED | direct :: test_decision_matrix_end_to_end |
| 58 | AUDIT evidence refs not part of canonical findings | KILLED | direct :: test_same_finding_different_evidence_refs_disagrees |
| 59 | AUDIT unknown evidence namespace (APL refs dropped from allowed set) | KILLED | direct :: test_policy_and_all_materials_are_present_in_the_prompt_data |
| 60 | AUDIT silence treated as agreement: closure -> UPHELD | KILLED | direct :: test_close_unappealed_case |
| 61 | AUDIT moderator may appeal own case | SURVIVED | — |
| 62 | AUDIT zero-address owner accept | KILLED | security :: test_zero_address_is_never_a_privileged_role |
| 63 | AUDIT-ISOLATED provisional write before consensus + F-02 re-check removed | KILLED | direct :: test_cross_manifest_duplicate_evidence_is_shown_but_not_citable |

## Survivors (all analysed)

- **#3 validator never compares status (OK vs FAILED)** — *equivalent mutant*. If statuses differ the next line compares `theirs[1]` (a list of findings) with `mine[1]` (a failure code string) and returns `False` anyway; the explicit status check is defence in depth.
- **#5 validator unconditionally True at the last line** — *equivalent mutant*. Reached only when `theirs[1] == mine[1]` (identical canonical findings), from which the derived outcome is identical by construction; the final comparison is redundant defence in depth (kept because the specification lists "different derived outcome ⇒ disagree").
- **#61 moderator may appeal own case** — *equivalent mutant*: `record_moderation_action` rejects `subject == moderator` (`SELF_ACTION`) and moderators cannot be changed on a case, so the second disjunct of the check is unreachable. Kept as defence in depth.

## What the isolation mutants taught us
- **#54** (provisional `case.state = S_UPHELD` before consensus) was killed by the *new F-02 re-check*, not by the failure tests — i.e. the re-check also protects against that bug class. **#63** removes the re-check *and* writes provisionally: killed by `test_cross_manifest_duplicate_evidence_is_shown_but_not_citable` (a failed attempt followed by a successful retry), which proves the suite detects a provisional write on its own.
- **Test-quality finding T1:** the same mutation shows that the genlayer-test 0.30.0 Direct Mode does **not roll back storage after a `UserError`** (the provisional write survived the revert). Consequence: our "state unchanged after failure" assertions are *stricter* than the protocol (they require that the contract never writes before it can still fail), which is the right property for a contract that must not depend on rollback, but they do not prove the protocol's rollback behaviour. See TEST_COVERAGE.md.

## Coverage of the brief's mutation list (Phase 14)
Authorization removed (#30,#31,#27,#55,#56,#62) · case id replaced (#50,#39) · commitment verification skipped (#22,#23,#25,#46–#48) · policy-version verification skipped/replaced (#24,#53) · criterion finding ignored (#57,#0) · evidence refs ignored (#58,#11) · compare only overall outcome (#0,#5 ~) · accept missing/extra findings (#8,#9,#13,#14) · duplicate adjudication allowed (#26,#33; F-02 #45) · invalid transition allowed (#26,#44,#60) · premature finalization (#29,#28) · external error → default result (#52,#7) · validator exception = agreement (#2,#51) · current policy instead of bound (#53) · deadline removed/shifted (#28,#29) · wrong caller identity (#55,#56) · state before consensus (#54,#63). *Not representable in this contract:* score-threshold gate, trusting a bundle-supplied hash (no such parameter — checked by `test_self_reported_hashes_are_never_accepted_as_input`), source verification (no web access).
