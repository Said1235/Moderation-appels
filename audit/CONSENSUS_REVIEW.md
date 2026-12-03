# Consensus review

## Non-deterministic blocks (exhaustive: there is exactly one)
`resolve_appeal` → `gl.vm.run_nondet_default(leader_fn, validator_fn)` (sandboxed variant). No `strict_eq`, `prompt_comparative`, `prompt_non_comparative`, web access, or other custom equivalence helper exists (source guard test greps for legacy/unsandboxed names).

| Aspect | Leader | Validator |
|---|---|---|
| Inputs (captured by value, plain data) | `prompt` (str), `rule_ids`, `allowed_refs` | same + `action_rank`, `caps` |
| Source material | none beyond the prompt (verified bundle: policy, content, context, explanation, both evidence manifests, statement) | identical prompt |
| Policy criteria | in the prompt data (`policy` object) | same |
| Output | `{"status":"OK","findings":[…canonical…]}` or `{"status":"FAILED","code":"LLM_ERROR"|"LLM_UNUSABLE"}` | boolean |
| Fields independently produced | all | all (own LLM call), then compared |
| Fields compared | – | status; for OK: **every** persisted field (rule_id, finding, reason_code, sorted evidence_refs, completeness) and derived `(outcome, rank)`; for FAILED: the code |
| Fields ignored | – | none. (No prose is requested; extra keys invalidate the reply) |
| Error behaviour | `NondetException` → FAILED/LLM_ERROR; other VM faults propagate (leader error) | non-`Return` leader ⇒ `False`; leader shape invalid ⇒ `False`; own failure vs good leader ⇒ `False`; unexpected exceptions are caught by the sandbox and compared to the leader's error |
| State mutations after consensus | re-read state (F-02) → `_check_result` → `_derive_outcome` → writes | – |

## Decision-bearing fields
Persisted authoritative fields: `findings_json` (per-rule finding, reason code, evidence refs), `outcome`, `final_rank`, `state`, `result_commitment`, `resolved_at`, `resolver`. Of these, only the first three groups come from the model; **outcome, rank, state and commitment are derived deterministically** from the accepted findings. All model-originated fields are compared exactly. There is no score, confidence, threshold, bucket or free-text field (master-brief rows on scores/tolerances: NOT APPLICABLE; guarded by a source test).

## Matrix results (tests/security/test_consensus_adversarial.py, tests/direct/test_consensus.py, real executor)
Same overall outcome / different criterion finding → disagree ✔ · missing/extra/duplicate/unknown criterion → disagree ✔ · reordered findings or refs from validator's own LLM → agree (canonical sort) ✔ · different refs (4 directions) → disagree ✔ · different reason code → disagree ✔ · MET→NOT_MET / →INDETERMINATE / NOT_MET→INDETERMINATE → disagree ✔ · null, empty, whitespace, bool-as-str, int-as-str, unicode-confusable ids, duplicate JSON keys, top-level array/null/HTML/huge/deeply nested → validator FAILED ⇒ disagree ✔ · leader result with extra keys (`case_id`, `policy_hash`, `outcome`, `explanation`, `confidence`) or unsorted → rejected ✔ · leader error / `UserError` / VM error → never agreed ✔ · validator throws (RuntimeError, ValueError, KeyError, NondetException) → never agreement ✔ · leader FAILED + validator success → disagree ✔ (real executor ✔) · both FAILED same category → agree on failure ⇒ transaction reverts, state untouched ✔ · different category → disagree ✔ · real provider 5xx/429 in validator → `INTERNAL_ERROR`, not agreement ✔ · empty/garbage validator reply vs good leader → `disagreed=0` ✔.
Source/case/policy binding ("same verdict, different case/policy/source"): the result schema has no such fields and the validator derives its prompt from the same verified closure, so substitution is impossible by construction; the *instance* and *case id* are inside every commitment that gates entry (F-01).

## Validator independence
The validator never uses the leader's findings as input to its own decision: it runs `_assess(prompt…)` itself and compares. Leader data is used only for comparison after structural re-validation. Satisfies the official rule quoted in GENLAYER_COMPATIBILITY.md.

## Residuals
(1) Correlated model error/injection that fools both LLMs identically is undetectable (`test_both_llms_agreeing_on_an_injected_wrong_answer…` documents it). (2) Strict equality of evidence refs lowers liveness (F-05). (3) F-06: failure-agreement vs rotation. (4) Real multi-validator consensus, rotation and `Undetermined` transactions: **NOT VERIFIED** (no live network).
