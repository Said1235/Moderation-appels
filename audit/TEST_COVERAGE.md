# Test coverage (evidence classes are never merged)

| Layer | What ran | Result | Proves | Does **not** prove |
|---|---|---|---|---|
| Static | `genvm-lint check` (v1.0 and v1.1) | `ok`, 16 methods; warnings E010 (L461) and E014 (L109) = known false positives of linter 0.11.1rc2 (v0.2 names) | schema/style on desktop Python | that Studio loads the file |
| Static | `genvm-lint typecheck --strict` | 0 errors, 0 warnings (≈250 strictness notes about un-parameterised `dict`) | type sanity | – |
| Direct Mode — functional | `tests/direct` = **215** tests (adversarial 37, cases 33, config 41, consensus 36, fuzz 4, resolution 59, source guards 5) | 215 passed | business logic with a mocked LLM | consensus, WASM, rollback (T1) |
| Direct Mode — security | `tests/security` = **348** tests (access control 49, audit findings 3, commitments 23, consensus-adversarial 39, failure/finalization 15, prompt injection 16, properties 7, recovery bundle 27, resource 21, state machine 27, stateful sequences 121) | 348 passed on v1.1 (baseline v1.0: 3 failed = F-01, F-02, F-03 reproducers; 559 passed) | adversarial behaviour of the contract and of the **real `validator_fn`** (via `run_validator`) | real validators, real models |
| Mocked-validator tests | `run_validator(leader_result/leader_error)` against divergent leader/validator pairs (≈80 cases) | pass | validator logic is not "enum-only" | independent real validators |
| Property-based | hypothesis 6.170.27: outcome vs independent completion oracle (400 ex.), commitment injectivity, canonicalisation invariance, validator totality over arbitrary text/JSON | pass | functional properties | – |
| Model-based | 120 random 40-step sequences vs an independent reference model (seeds 0–119); coverage assertion: every operation succeeds ≥3× and fails ≥3×, ≥1 case in each of UPHELD/REVERSED/INDETERMINATE, 12 error classes seen | pass | state machine / authorization / deadline / idempotency | – |
| Fuzz | 20 000 random leader results, 3 000 structured mutations, 3 000 arbitrary LLM texts | no exception, only canonical shapes accepted | parser totality | – |
| Mutation | 64 mutants | **61 killed, 3 equivalent survivors** (MUTATION_TEST_REPORT.md) | test sensitivity (for this mutant set) | contract correctness |
| **Real GenVM executor** rc14, fake LLM provider | `moderation_check.py` **24/24**, `audit_check.py` **24/24** on v1.1 (v1.0: 24/24 and 23/23 before the F-01 scenario existed) | pass | real header loader, real storage, sha256 in WASM, real sandbox, provider HTTP failures, validator agree/disagree, sender≠origin, tx-time boundaries, hostile input, two real instances | live network, fees, real models, multi-validator rotation |
| **Studio Mode / real consensus** | `tests/integration/test_moderation_appeals_studio.py` exists | **NOT EXECUTED** | – | everything network-level |
| User-reported | v1.0 deployed on Studio (no tx hash/receipt supplied) | **NOT VERIFIED by auditor** | – | – |

## Known limits of the tooling (T1…)
- Direct Mode keeps writes made before a `UserError` (no rollback) ⇒ our "unchanged after failure" tests are stricter than the protocol; protocol rollback itself is **not** demonstrated by them.
- Direct Mode cannot deploy two instances or re-address a contract (`gl.message.contract_address` is fixed at deployment) ⇒ F-01 is covered by a wiring test (patched `_self_hex`) **and** by a real-executor test with two addresses.
- Direct Mode cannot interleave two transactions ⇒ F-02 uses a wrapped `run_nondet_default` to *simulate* the interleaving.
- The fake LLM provider returns scripted text; it cannot reveal model behaviour. Prompt-injection results are **structural** only.
- One CPU / no live network: no timing or load statistics beyond the single-run figures above.
