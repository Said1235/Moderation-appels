# Implementation review (v1.0 read-only pass, then v1.1 delta)

Method: line-by-line read of every function on the security path against INVARIANTS.md, then adversarial tests for each doubt (SECURITY_FINDINGS.md). Lines refer to v1.0 (`b67984f`) unless stated.

| Area | Verdict | Notes |
|---|---|---|
| Authorization (`_only_owner`, moderator, subject, pending owner) | Sound | All use `gl.message.sender_address`; zero-address handling correct (`accept_ownership` rejects the default zero pending owner). Origin never used (mutant proves tests would catch it) |
| Input validation | Sound | Cheap `len()` check before encoding; strict schemas; `_is_int` excludes `bool`; depth scan before `json.loads`; duplicate keys / NaN rejected; lone surrogates → `BAD_ENCODING`. Fuzz/hypothesis: validators raise only `UserError` |
| Policy versioning | Sound | version map append-only; `POLICY_UNCHANGED` prevents silent duplicates |
| Commitments | **F-01** | domain-separated, length-prefixed, but not bound to the contract instance (fixed) |
| State machine | Sound (model-checked) | 120 random 40-step sequences vs an independent model: no divergence; all 4 verdict states + every error class reached |
| `resolve_appeal` ordering | **F-02** | all checks and writes were correct *given sequential execution*; no re-read after the non-deterministic block (fixed) |
| Outcome derivation | Sound | equals a completion-consistency oracle on 400 hypothesis examples; no precedence list shared between code and oracle |
| Time handling | Sound | `datetime.now(timezone.utc)` only; inclusive deadline; closure strictly after; resolution has no deadline (spec) |
| Window floor | **F-03** | 1 h floor allowed the owner to defeat appeals for new cases (hardened to 24 h) |
| Error classification | Sound | `_fail` (`[EXPECTED]`), `_fail_llm` (`[LLM_ERROR]`); no bare `Exception` raised |
| Dead/unused code | none relevant | `_zero_address()` allocates a new Address per call (cosmetic) |

Observations that are **not** defects: `INDETERMINATE` is terminal (documented); owner may also be a moderator (documented); policy must be re-sent on each action (calldata cost, INFO F-09); `APPEAL_INDETERMINATE` is returned with `final_rank = -1` in the view.
v1.1 delta (3 edits + domain bump): `MIN_APPEAL_WINDOW`, `_self_hex()` binding in three commitments (`MA2/*`), one post-consensus `if case.state != S_APPEALED` check. Reviewed again in SECOND_REVIEW.md.
