# Second review (re-inspection of v1.1 without relying on the remediation log)

Procedure: `git diff b67984f -- contracts/` (the whole production delta: ~20 changed lines), re-read each touched function in context, then looked for regressions in every class the brief lists, and re-ran everything.

| Question | Answer | Evidence |
|---|---|---|
| New authorization bypass? | No. No new public method; no changed `sender`/owner/moderator/subject check; ABI pinned by AST test | `test_public_interface_is_pinned…`; mutants #30,#31,#55,#56 killed on v1.1 |
| New state inconsistency? | No. The re-check can only *add* a revert on a path that previously wrote; every revert leaves storage as before (writes still occur only after it). `UNAPPEALED_CLOSED`/terminal cases still immutable | model-based sequences (120) vs independent model on v1.1 |
| New denial-of-service vector? | No loops/allocations added. `_self_hex()` is O(1). A stale resolver now spends its fee and fails (intended) | resource tests; real-executor timings unchanged (record ≈1 s, resolve ≈2 s worst case) |
| New consensus mismatch? | No. `_self_hex()` is evaluated **outside** the non-deterministic block and is identical for all nodes executing the same contract; the prompt does not contain it; closures capture the same plain data as before | Direct validator tests; real-executor validator agree/disagree scenarios (24/24) |
| New serialization problem? | No. Commitments are hex strings of fixed length; `check_pickling=True` still passes | all tests |
| New unbounded operation? | No | code diff |
| New source-integrity weakness? | No; commitments are *stricter* (instance-bound). Policy hash domain deliberately unchanged | `test_commitment_integrity.py` (23), hypothesis injectivity |
| Did the 24 h floor break a legitimate flow? | Default 7 d unaffected; any previously valid window in [1 h, 24 h) is now rejected for **new** configuration; existing cases keep their stored deadlines | state-machine tests at 86 400 s and 31 536 000 s |
| Fresh-eyes pass over unchanged code | Re-read `_validate_policy`, `_validate_evidence`, `_normalize_findings`, `_check_result`, `_derive_outcome`, `_build_prompt`, `record_moderation_action`, `submit_appeal`, `close_unappealed_case`. Candidate issues considered and **rejected with evidence**: depth-scanner negative-depth masking (only reachable with invalid JSON, which `json.loads` rejects first; fuzz/hypothesis confirm), `bool` as int (`_is_int`), big integers (controlled `UserError`, also in the real runtime), duplicate evidence IDs across manifests (namespaced), lone surrogates (`BAD_ENCODING`, real runtime), Unicode confusables in ids (ASCII charsets), U+2028/2029/0085 in prompts (escaped; mutant #34 killed), zero address as pending owner (`NOT_PENDING_OWNER`) | tests named in INVARIANTS.md |
| Anything newly found? | **No new defect.** Observation T1 (tool limitation) and the F-06 documentation discrepancy were recorded | SECURITY_FINDINGS.md |

Re-run on v1.1 (sha256 `52c83cc6cac192a82fee35719457ea70dc638e2f330b68d574b6d679da441aff`):
`genvm-lint check` ok (E010/E014 only) · `typecheck --strict` 0 errors · `pytest tests/direct tests/security` **563 passed** (`evidence/04_final_pytest.txt`) · real executor `moderation_check` **24/24**, `audit_check` **24/24** (`evidence/05_…`, `06_…`) · mutation **61/64 killed, 3 equivalent** (`evidence/03_mutation_run.txt`).
Independence caveat: same agent family performed audit and fixes; the second pass is a deliberate re-read, not an external review.
