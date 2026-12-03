# Security findings

Evidence classes: **CONFIRMED** (reproduced by test/execution) · **HIGH-CONFIDENCE** · **POTENTIAL** · **NOT APPLICABLE** · **NOT VERIFIED**.
Line references: v1.0 = commit `b67984f`; v1.1 = current tree. No CRITICAL or HIGH finding was confirmed. Severity is not inflated: where reachability depends on protocol behaviour that cannot be tested here, both the as-found and the conditional severity are stated.

## Summary
| ID | Title | Severity | Class | Consensus-related | GenVM-specific | Status |
|---|---|---|---|---|---|---|
| F-01 | Commitments not bound to the contract instance | LOW | CONFIRMED | no | partly (`gl.message.contract_address`) | FIXED v1.1 |
| F-02 | No state re-check after consensus (stale result could overwrite an accepted verdict) | LOW as found (**HIGH if the protocol can interleave txs on one contract**) | CONFIRMED in simulated interleaving; reachability NOT VERIFIED | yes | yes | FIXED v1.1 |
| F-03 | Owner could shrink the appeal window to 1 h for new cases | LOW | CONFIRMED | no | no | MITIGATED v1.1 (24 h floor); owner trust remains |
| F-04 | Adversarial text can make an appeal unresolvable (liveness) | MEDIUM | POTENTIAL (model-dependent; shown only with a simulated model) | yes | no | OPEN — accepted residual risk, no escape hatch by specification |
| F-05 | Exact equality of evidence refs lowers liveness with real LLMs | INFO | HIGH-CONFIDENCE | yes | no | By design (spec) |
| F-06 | Agreement on identical LLM failures vs official advice to disagree (rotation) | INFO | CONFIRMED (behaviour) | yes | yes | Kept; documented |
| F-07 | Authority = immediate caller; owner = deployer's `sender` (factory/contract-wallet deployments) | INFO | CONFIRMED (behaviour) | no | yes | Documented |
| F-08 | Unbounded growth of cases/policy versions | INFO | HIGH-CONFIDENCE | no | no | Documented (moderator/owner-gated) |
| F-09 | Policy re-sent in calldata on every action/resolution | INFO | CONFIRMED | no | no | Documented |
| F-10 | Transaction timestamp trust (who can bias `datetime`) | INFO | NOT VERIFIED | no | yes | Documented |
| F-11 | No human-in-the-loop path (official docs suggest one for critical decisions) | INFO | CONFIRMED (absent) | no | no | By specification |
| F-12 | Commitments/public calldata are not confidential | INFO | CONFIRMED | no | no | Documented |
| T1 | Test-tool limitation: Direct Mode does not roll back storage after `UserError`; cannot re-address a contract or interleave txs | INFO (test quality) | CONFIRMED | – | – | Documented; compensated |

---
## F-01 — Commitments not bound to the contract instance (LOW, CONFIRMED, FIXED)
- **Affected:** v1.0 `_action_commitment` (L347–), `_appeal_commitment` (L378), result commitment (L818–825); methods `record_moderation_action`, `submit_appeal`, `resolve_appeal`.
- **Root cause:** commitment inputs contained case id, subject, moderator, policy hash… but nothing identifying *this* deployment.
- **Preconditions/attacker:** two instances with the same owner/moderator/subject/policy/content and the same case number (e.g. two communities run by the same operators, or a redeploy).
- **Reproduction:** `tests/security/test_commitment_integrity.py::test_commitments_are_bound_to_this_contract_instance` (baseline: identical commitments, `AssertionError: AUDIT: commitments are identical across contract instances`). Real-executor proof after the fix: `audit_check.py` "two real instances … DIFFERENT action commitments".
- **Observed / expected:** identical on both instances / different per instance.
- **Impact:** commitments and recovery bundles are interchangeable across instances; because *identical inputs yield identical decisions*, practical harm is limited to cross-instance confusion/replay of evidence and weaker domain separation.
- **Invariant:** I21. **Remediation:** include `gl.message.contract_address.as_hex` in the three commitments; bump domains `MA1`→`MA2` (L347–, L380, L553 `_self_hex`). **Regression:** the test above (+ mutants #46–#48 killed). **Verification:** Direct 563/563; real executor ✔.

## F-02 — No state re-check after the non-deterministic block (LOW as found; conditional HIGH; FIXED)
- **Affected:** v1.0 `resolve_appeal` L806–827 (`run_nondet_default` … `case.state = STATE_BY_OUTCOME[outcome]`). Fixed at L816.
- **Root cause:** the state gate (`case.state == APPEAL_SUBMITTED`) ran *before* consensus; the writes after it assumed it still held.
- **Preconditions:** another transaction for the same case commits a verdict while this one is in consensus. Whether GenLayer can execute two transactions of one contract in that interleaving could **not** be verified here (no live network, Direct Mode cannot interleave). If it cannot, the finding is defence-in-depth (LOW); if it can, a stale result overwrites an accepted verdict (HIGH).
- **Reproduction (simulated interleaving by wrapping `run_nondet_default`):** `tests/security/test_audit_findings.py::test_F02_…` — baseline: `AssertionError: a stale consensus result overwrote an accepted verdict (ACTION_REVERSED over ACTION_UPHELD)`.
- **Expected:** the stale attempt fails with `INVALID_STATE`; the first verdict stays. **Invariant:** I2.
- **Remediation:** re-read `case.state` after consensus and revert if it is not `APPEAL_SUBMITTED`. **Regression:** F-02 test; mutant #45 killed; mutant #63 (both defences removed) killed by the retry test. **Verification:** ✔ Direct; the proxy re-read semantics are what makes the fix effective (shown by the test passing).

## F-03 — 1-hour appeal-window floor (LOW, CONFIRMED, MITIGATED)
- **Affected:** v1.0 `MIN_APPEAL_WINDOW = 3600` (L22), `set_appeal_window` (L604).
- **Impact:** a compromised/malicious owner can set 1 h and then have moderators record actions that are practically unappealable; existing cases are unaffected (I7).
- **Reproduction:** `test_F03_…` (baseline: `Expected revert BAD_APPEAL_WINDOW, but call succeeded`). **Remediation:** floor 86 400 s (24 h); `get_limits().min_appeal_window` reports it. **Residual:** the owner still controls the window within [24 h, 365 d] — a trust assumption, not a bug. *The spec did not define a floor; this is a parameter decision flagged for the project owner.*

## F-04 — Adversarial text can make an appeal unresolvable (MEDIUM, POTENTIAL, OPEN)
- **Mechanism:** a party that controls free text in the case (the **moderator** in `explanation`/evidence, or the appellant) writes content that makes the model break the required output schema. Every resolution attempt then yields `LLM_UNUSABLE` and reverts; the case stays `APPEAL_SUBMITTED`. The *moderator* variant harms the appellant (the appeal never concludes while the action stands de facto).
- **Demonstration:** `test_F04_…` with a **simulated susceptible model** (5 consecutive failures, state intact). Real-model susceptibility: **NOT VERIFIED**.
- **Why not fixed:** the specification forbids timeouts or owner-forced verdicts; any escape hatch would create exactly the forced-verdict power the design excludes. Mitigations in place: bounded text, constant instruction head, strict schema (integrity is never lost). Recommended operational mitigations: monitor pending cases; allow the community to re-record the action under new evidence; consider a governed "withdraw action" feature in a future version (new functionality, out of audit scope).

## F-05…F-12 (informational) — see summary table
- **F-05** (`validator_fn` compares `evidence_refs` exactly; master spec §22): real validators may disagree on borderline citations → retries. Deliberate.
- **F-06** (`validator_fn` L800 branch; official error-handling page recommends disagreeing on LLM errors to force rotation): consensus on a shared failure reverts the tx instead of rotating the leader. No integrity effect (no write either way); liveness only; retry by any caller.
- **F-07** owner/moderator/subject are `sender_address` values; a factory contract that deploys the contract becomes owner; a contract wallet that is not the stored subject cannot appeal. Verified: origin never grants rights (Direct + real executor).
- **F-08/F-09** `cases` and policy versions grow with use; `policy_json` (≤ 8 KiB) accompanies each action and resolution.
- **F-10** `datetime.now()` is the transaction timestamp supplied by consensus; its precision/bias model was not examined.
- **F-11** official docs recommend human review for critical decisions; this contract has none by specification.
- **F-12** all material is public calldata; commitments allow offline confirmation of guessed low-entropy text.
- **T1** see MUTATION_TEST_REPORT.md: Direct Mode keeps writes made before a revert; our tests therefore forbid pre-failure writes (stricter than the protocol) but do not demonstrate protocol rollback.

## Not applicable (explained)
Score/threshold/tolerance/bucket attacks (no numeric fields); web/URL/source provenance, HTML/regex parsing, redirected or changing sources (no web access, no regex); cross-contract calls/messages, value transfers, events, `__receive__` (none exist); upgrade paths (none).
