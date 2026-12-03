# Consensus specification

## 1. Verified inputs (deterministic, before the nondeterministic block)
`resolve_appeal` recomputes: policy canonical hash == case.policy_hash (== policy_hash_by_version[v]); action commitment; appeal commitment. Any mismatch reverts
(`POLICY_HASH_MISMATCH`, `ACTION_COMMITMENT_MISMATCH`, `APPEAL_COMMITMENT_MISMATCH`) before an LLM is ever called. The prompt is built only from verified material.

## 2. Leader function (`_assess`)
Builds nothing new: it receives the prompt (plain str), rule IDs (list) and allowed evidence refs (list) captured by value. Calls `gl.nondet.exec_prompt` (text mode),
bounds the reply, strips ``` fences, parses JSON (no duplicate keys, no NaN, size-bounded), validates STRICTLY, canonicalizes, returns
`{"status":"OK","findings":[…]}` or `{"status":"FAILED","code":"LLM_ERROR"|"LLM_UNUSABLE"}`. No storage access, no writes.

## 3. Validator function
1. `isinstance(leaders, gl.vm.Return)` else disagree.
2. Re-validate the leader's calldata with the SAME strict validator (`_check_result`) → malformed ⇒ disagree. Validators never trust the leader.
3. Run its OWN `_assess` (independent LLM call on the same prompt).
4. FAILED/FAILED with the same code ⇒ agree (tx later reverts, state untouched). OK/FAILED mixes ⇒ disagree.
5. OK/OK ⇒ canonical findings compared with `==` (rule_id, finding, reason_code, sorted evidence_refs, completeness) AND derived outcome+rank compared.

## 4. Strict result schema
`{"findings":[{"rule_id","finding","reason_code","evidence_refs"}…]}`; no other keys at any level (no verdict key). Findings cover EXACTLY the alleged rule set: no missing, no extra,
no duplicate. `finding ∈ {VIOLATION_ESTABLISHED, VIOLATION_NOT_ESTABLISHED, INDETERMINATE}`. Reason codes are a closed vocabulary and must be compatible with the finding:
| finding | allowed reason codes |
|---|---|
| VIOLATION_ESTABLISHED | DIRECT_TEXT_MATCH, CONTEXTUAL_MEANING |
| VIOLATION_NOT_ESTABLISHED | NO_POLICY_MATCH, QUOTATION_OR_REPORTING, SATIRE_OR_PARODY, EXCEPTION_APPLIES, CONTEXTUAL_MEANING, IRRELEVANT_EVIDENCE |
| INDETERMINATE | INSUFFICIENT_CONTEXT, AMBIGUOUS_POLICY, CONFLICTING_EVIDENCE, EVIDENCE_NOT_AUTHENTICATED |
`evidence_refs`: list of unique strings, ≤5, each ∈ allowed refs (`MOD:<id>` / `APL:<id>`; cross-manifest duplicates of other items are not citable). Inconsistent finding/reason pairs are rejected (a self-contradicting result is never stored).

## 5. Deterministic outcome (a = original rank, cap(r)=max_action_rank, E/N/I = established/not/indeterminate rule sets)
1. E=∅, I=∅ → ACTION_REVERSED (rank 0).
2. E=∅, I≠∅ → INDETERMINATE.
3. E≠∅: p = max cap(E). If a ≤ p → ACTION_UPHELD (rank a) — even if some rules are indeterminate, the established ones alone justify the action.
4. E≠∅, a > p: q = max cap(E∪I). If I=∅ or q = p → ACTION_MODIFIED, rank p. Otherwise (an indeterminate rule could raise the supported rank) → INDETERMINATE.
No finding on one rule can override another; the outcome is a pure function of findings + stored caps + stored rank.

## 6. Why equality, and its cost
All persisted fields are compared exactly (master prompt §22/§23). Consequence: with real LLMs, validators may disagree on borderline evidence refs/reason codes → transaction not accepted → retry. We chose
rigor over liveness; nothing is finalized on disagreement. Cited-ref ordering is the only normalization (sorted). This deliberately differs from the supplied guide's looser rule for evidence IDs (see SOURCES §3).

## 7. After consensus
Result is re-validated deterministically, outcome derived, THEN state is written (findings JSON, outcome, rank, result commitment, timestamp, state). FAILED consensus ⇒ `UserError [LLM_ERROR]` ⇒ revert. Nothing provisional is ever written.

## 8. Known limits
Agreement of LLMs ≠ truth; correlated model errors, prompt injection resistance of real models, and multi-validator rotation are NOT VERIFIED here (no live network).
