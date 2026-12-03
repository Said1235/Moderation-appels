# Remediation log

Rules followed: baseline frozen first (`b67984f`, evidence `evidence/01_baseline_pre_remediation.txt`); reproducers committed before any production change (`cc36a9a`); one commit for production changes (`8b6aee1`); no check weakened; each change linked to a finding and a regression test.

| # | Finding | Change (v1.0 → v1.1) | Regression test(s) | Result |
|---|---|---|---|---|
| R1 | F-01 | `_action_commitment`, `_appeal_commitment`, result commitment take `_self_hex()` (= `gl.message.contract_address.as_hex`) as first part; domains `MA1/{action,appeal,result}` → `MA2/*`; policy hash domain `MA1/policy` intentionally unchanged (instance-independent) | `test_commitments_are_bound_to_this_contract_instance`; updated independent recomputations (`H.commit("MA2/…", [world.addr, …])`); real executor "two real instances" | ✔ 563 pass; real ✔; mutants #46–#48 killed |
| R2 | F-02 | after `run_nondet_default`: `if case.state != S_APPEALED: _fail("INVALID_STATE")` before any use of the result | `test_F02_post_consensus_state_recheck_prevents_overwriting_an_accepted_verdict` | ✔; mutant #45 killed |
| R3 | F-03 | `MIN_APPEAL_WINDOW` 3600 → 86400 | `test_F03_…`, `test_appeal_window_bounds` (86399/86400), model-based reference updated, mutant #49 | ✔ |
| R4 | – | header comment `v1.1 (post-audit)` | – | cosmetic |

Test-suite changes: new `tests/security/*` (348 tests), `tools/real_engine/audit_check.py`, extended mutation runner/mutants, fake provider modes (`http500`, `http429`, `empty`, `spam_not`, `r_not`). Existing tests were **not** deleted or weakened; A small number of expectations were updated mechanically (new domain string `MA2`, the contract-address part of the independent recomputations, the 24 h floor in window tests and the reference model).
**Compatibility notice:** v1.1 produces different commitments (`MA2`) and a different window floor. A v1.0 deployment (the one the user reported deployed) keeps v1.0 behaviour; its cases cannot be migrated. Redeploying v1.1 is required to obtain F-01…F-03 fixes. No fix was applied to F-04…F-12 (see SECURITY_FINDINGS.md for why).
Commands to reproduce: `git log`, `pytest tests/direct tests/security`, `genvm-lint check/typecheck`, `tools/real_engine/{moderation,audit}_check.py`, `MUT_STAGES='tests/direct;tests/security' python tools/mutation_runner.py …`.
