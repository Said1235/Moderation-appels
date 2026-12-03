# Test plan and traceability

| Layer | Tool | What it proves | What it does NOT prove | Status |
|---|---|---|---|---|
| L0 static | `genvm-lint check --json`; `genvm-lint typecheck --strict` | style/schema/types in desktop Python | that Studio loads the file | run |
| L1 Direct Mode | `pytest tests/direct -v` (genlayer-test 0.30.0 + mock-fidelity fixture) | business logic, validator function, serialization (cloudpickle on), boundaries | real consensus, WASM, sandbox | run: 211 |
| L1b source guards | `tests/direct/test_source_guards.py` | header rule (2 lines + blank), v0.4 API | behaviour | run |
| L2 mutation | `tools/mutation_runner.py` + 45 mutants | quality of the tests | the contract itself | run: 43 killed, 2 equivalent |
| L3 real executor | `tools/real_engine/dump_schema.py`, `moderation_check.py` | real header loader, real storage, sha256 in WASM, real nondet sandbox, validator agree/disagree with real LLM module (fake provider) | live network, fees, real models, multi-validator rotation | run: 24/24 |
| L4 Studio | `gltest tests/integration/ -v -s --network studionet` | network, fees, real consensus | — | **NOT EXECUTED** (file provided) |

## Requirement → implementation → test
| Requirement | Implementation | Test | Status |
|---|---|---|---|
| Zero-arg ctor, deployer owner | `__init__` | test_config::zero_argument…, real: deploy+owner | VERIFIED (Direct + real executor) |
| Unconfigured contract queryable; actions rejected | `policy_configured` gate | test_config::unconfigured… | VERIFIED |
| Strict versioned policy, canonical hash, immutable versions | `_validate_policy`, `publish_policy` | test_config (≈30 cases) | VERIFIED |
| Moderator-only action, caps, exact case ids | `record_moderation_action` | test_cases | VERIFIED |
| Commitments (independent recomputation) | `_action_commitment`, `_appeal_commitment`, `_commit` | test_cases::…independent…, test_resolution::happy_path | VERIFIED |
| Subject-only single appeal, inclusive deadline | `submit_appeal` | test_cases (boundaries ±1 s) | VERIFIED (Direct clock) |
| Permissionless resolution, bundle verified pre-LLM | `resolve_appeal` | test_resolution (11 tamper cases, no-LLM-call assertion) | VERIFIED |
| Validator re-runs LLM, compares all fields | `validator_fn`, `_check_result` | test_consensus, real validator scenarios | VERIFIED (Direct + fake-provider real executor); **NOT VERIFIED with real models/validators** |
| Deterministic outcome matrix | `_derive_outcome` | test_resolution::derive (11) + e2e (8) | VERIFIED |
| Failure never finalizes | post-consensus writes only | test_resolution::unusable (21 replies), llm_provider_failure; real: garbage/verdict | VERIFIED |
| Unappealed ≠ upheld | `close_unappealed_case` | test_cases::close_unappealed | VERIFIED |
| Prompt-injection structure | `_build_prompt` | test_adversarial (10 payloads) | VERIFIED (structure) / NOT VERIFIED (real models) |
| Evidence rules | `_validate_evidence`, namespacing | test_adversarial | VERIFIED |
| Resource bounds | constants + checks | test_adversarial, test_config | VERIFIED (Direct + real executor timings) |
| Ownership two-step | `transfer_ownership`/`accept_ownership` | test_config | VERIFIED |
| Network/fees/consensus on Studio | — | tests/integration | **NOT EXECUTED** |
