> **Superseded for v1.1 by `audit/` (see `audit/FINAL_SECURITY_AUDIT.md`).** This document describes the v1.0 self-review and is kept for history.

# Security review — ModerationAppeals

**Important limitation of this review:** it was performed by the same agent that wrote the code, in a separate read-only pass plus extra
adversarial probes (fuzzing, mutation testing, real-executor scenarios). No independent subagent or human reviewer was available. Treat it as a
self-audit; an external audit is recommended before real use.

## 1. Scope
`contracts/moderation_appeals.py` (sha256 `d1665545a767d61748e0b45cba5c3de164be11b14265ea87c181c44e2b7286cc`), tests, tools, docs.
## 2. Official sources used
See `SOURCES_AND_COMPATIBILITY.md`. **Not read in this session:** the genlayerlabs/skills SKILL.md files and most of the docs pages listed in the task (their content reached me only second-hand through the supplied guide); the transaction-context page and the installed SDK source were read.
## 3. Runner and SDK versions
runner `py-genlayer:kzybg95x…j0` (accepted by executor rc14; not checked against live networks) · genlayer-test 0.30.0 · genlayer-py 0.19.0 · genvm-linter 0.11.1rc2 · cloudpickle 3.1.3 · Python 3.12.3.

## 4–6. Findings (architecture, consensus, security)
Format: severity · issue · status. No defect was found in the *finished contract* by the review pass; the items below are design hazards identified before/while coding and the evidence that they are closed.

| # | Sev. | Hazard | Resolution / evidence |
|---|---|---|---|
| F1 | High | Evidence ids chosen independently by moderator and appellant could collide and make a case unresolvable (appellant-controlled DoS) | Namespaced refs `MOD:`/`APL:`; `test_same_evidence_ids_in_both_manifests…` |
| F2 | High | Validator trusting leader shape / only the enum | `_check_result` re-validates the leader result; 17 malformed-leader cases + leader-error + FAILED cases; mutants 0–5 |
| F3 | High | Result could be written before consensus or after a failure | All writes after `run_nondet_default`; tests assert unchanged `get_case` after 21 bad replies, provider error; real-executor garbage/verdict scenarios |
| F4 | Med | JSON `\ud800` yields a str that cannot be UTF-8 encoded → uncontrolled exception | `_enc` → `BAD_ENCODING`; test_config + test_adversarial |
| F5 | Med | Out-of-range / huge / bool case ids hitting `TreeMap` | `_get_case` bound check; test unknown_case; mutant 41 |
| F6 | Med | Cross-manifest duplicate evidence counted as corroboration | `duplicate_of`, not citable; test |
| F7 | Med | Prompt injection via line separators / forged delimiter | single JSON data object, hash-derived tag, U+2028/9/85 escaped; 10 payloads; mutant 34 |
| F8 | Med | Contradictory finding/reason pairs (e.g. ESTABLISHED + NO_POLICY_MATCH) stored | closed compatibility table; test |
| F9 | Low | Oversized prompt after accepted submissions | measured worst case 42 634 B ≤ 65 536; asserted; real executor 1.8 s |
| F10 | Low | Indeterminate rules could silently raise/lower the supported rank | explicit matrix (§5 of CONSENSUS_SPEC), 19 tests |

## 7. Tests executed (this session)
| Check | Result |
|---|---|
| `genvm-lint check` | `validate.ok = true`, 16 methods, 0 ctor params. Warnings: E010 (`_assess`), E014 (`Case`) — **known false positives**: linter 0.11.1rc2 only knows v0.2 names (`run_nondet*`, `allow_storage`), the real executor loads and runs the same code |
| `genvm-lint typecheck --strict` | 0 errors, 0 warnings (≈250 strictness *notes* about unparameterized `dict` public return types; not silenced) |
| `pytest tests/direct` | **215 passed** (config 41, cases 33, resolution 59, consensus ≈50, adversarial ≈35, fuzz 4, source guards) |
| Mutation (45 single-point mutants; run with 209 tests, later +6 tests) | **43 killed, 2 survived**: #3 "validator never compares status" and #5 "validator unconditionally True at the last line" are **equivalent** (OK-vs-FAILED mismatch and unequal outcomes are already impossible once findings compare equal / `theirs[1] != mine[1]`); kept as defense in depth |
| Real GenVM executor rc14, fake LLM provider | schema loads (deploy+`#get-schema` RETURN); **24/24** scenarios: zero-arg deploy, owner, access control, record/appeal/resolve as leader, validator agree/disagree (identical, fenced, different findings, same-outcome-different-findings, garbage, verdict-only), failures leave `APPEAL_SUBMITTED`, tamper rejection pre-LLM, double resolution, hostile Unicode, worst-case sizes (record 1.0 s, appeal 0.9 s, resolve 1.8 s). One earlier first-run resolve took 94 s while a CPU-heavy mutation run was active and the executor was cold; not reproduced (6.5 s). |

## 8. Not executed
- **Studio / Studio Next / Bradbury deployment, fees (`estimate_transaction_fees`), `gltest tests/integration`** — file provided, never run. No claim of "works on Studio".
- Real LLMs, real multi-validator consensus, leader rotation, `Undetermined` transactions, validator/leader *timeouts* (Direct Mode cannot emulate; the real-executor harness only scripts a fake provider).
- Protocol limits (calldata size, memory, gas) and per-network runner acceptance.
- `genvm-lint` full validation against the *current* linter for v0.4 (linter is outdated).
## 9. Known limitations
Liveness (strict equality; a case may stay pending); correlated model error; prompt-injection resistance of real models unknown; commitments not confidential; wallet identity only; unauthenticated evidence; owner trust; unbounded case storage by moderators; the policy must be re-sent with each action/resolution (calldata cost); `APPEAL_INDETERMINATE` is terminal (no second appeal in v1); datetime precision is whatever the transaction provides.
## 10. Remaining risks
R1 real-network behaviour of `datetime.now()`, fees and `run_nondet_default` rotation unverified · R2 evidence-ref strictness may make real adjudication frequently fail to reach agreement (tunable only by relaxing the spec — a conscious design decision documented in SOURCES §3) · R3 an owner who writes an adversarial policy steers the LLM · R4 runner hash may change.
## 11. Final acceptance decision
| Gate | Decision |
|---|---|
| A Official-source verification | **Partially met** — SDK/API facts verified on the real executor; some official pages and skill files not re-read (see §2) |
| B Requirements & architecture | Met |
| C Implementation | Met (locally verified) |
| D Consensus | Met on Direct Mode and real executor with scripted LLMs; **NOT VERIFIED with real models/validators** |
| E Testing & security | Met except network/integration tests (**NOT EXECUTED**) and independent review (**self-review only**) |
| F Final audit | This document |

**Decision: ACCEPTED as a locally verified release candidate; NOT accepted as "production verified".** Blockers before production: run L4 integration on a fee-charging Studio, confirm the runner hash on the target network, obtain an independent review.
Labels: VERIFIED = Direct/real-executor evidence above · TESTED but not on real consensus = all validator behaviour · NOT TESTED = §8 · KNOWN LIMITATION = §9 · BLOCKER = §11.
