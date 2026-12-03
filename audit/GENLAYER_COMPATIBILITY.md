# GenLayer compatibility report (verified 2026-12-02)

## Official pages actually fetched in this audit
| URL | Used for |
|---|---|
| https://docs.genlayer.com/developers/intelligent-contracts/equivalence-principle | validator independence, `Return`/`UserError`/`VMError` handling, secure-validator rules |
| https://docs.genlayer.com/developers/intelligent-contracts/features/error-handling | error classes, consensus error patterns |
| https://docs.genlayer.com/developers/intelligent-contracts/security-and-best-practices/prompt-injection | restrict inputs/outputs, human-in-the-loop |
| https://docs.genlayer.com/developers/intelligent-contracts/features/transaction-context (previous turn) | `gl.message_raw` vs SDK |
**Not re-fetched in this audit** (listed in the brief; covered only through the installed SDK source/behaviour and the earlier session): non-determinism, calling-llms, storage, web access (N/A: contract has no web access), tooling-setup, testing.

## What the official page requires, and how the contract complies
1. *"A validator that only checks JSON shape, enum, confidence range or non-empty summary is not performing consensus."* → `validator_fn` re-runs the LLM (`_assess`) and compares every persisted field. Verified by 17 malformed-leader cases + mutants #0–#5 (`MUTANT_TEST_REPORT.md`).
2. *"Always check `isinstance(result, gl.vm.Return)` before `.calldata`."* → first line of `validator_fn`; mutant "validator agrees with an errored leader" killed.
3. *"If the validator throws unhandled, it counts as Disagree"* (`run_nondet_unsafe`). The contract uses the **sandboxed** `run_nondet_default` (v0.4 name). Real executor: provider HTTP 5xx in the validator ⇒ `INTERNAL_ERROR`, `disagreed=None` — **not an agreement** (audit_check, 2 scenarios).
4. *"Undetermined transactions do not modify contract state."* → all writes occur after `run_nondet_default`; F-02 adds a post-consensus re-read.

## Discrepancies and resolutions
| # | Documentation says | Installed SDK / runtime | Resolution |
|---|---|---|---|
| D1 | Examples use `gl.vm.run_nondet_unsafe` (unsandboxed), `run_nondet` = sandboxed | v0.4: `run_nondet_default` = sandboxed, `run_nondet` = unsandboxed (guide §5; SDK source) | Contract uses `run_nondet_default`. Verified in the real executor (leader+validator). Docs page is written in v0.2 vocabulary |
| D2 | Transaction-context docs: `gl.message_raw` | SDK has `gl.message.raw` / `gl.message.contract_address`; no `message_raw` | Contract uses `datetime.now(timezone.utc)` and `gl.message.*` |
| D3 | Error-handling page: for **LLM errors, disagree to force leader rotation** | Contract: leader FAILED(`LLM_UNUSABLE`/`LLM_ERROR`) is **agreed** iff the validator observes the same category (guide §7.3.7); consensus on failure ⇒ transaction reverts, nothing written | Safe (no state change either way) but less retry-friendly than rotation; recorded as **INFO F-06**, deliberately kept |
| D4 | Docs use `e.message` for `UserError` | v0.4: `UserError(data)`/`.data`; contract never reads it | N/A |
| D5 | Docs: "consider human review for critical operations" | Contract has none (spec forbids forced/timeout verdicts) | INFO F-11 |

## Installed behaviour verified in this audit
`origin` can differ from `sender` (Direct Mode `vm.origin`, real harness `origin_address`) and the contract authorizes by `gl.message.sender_address` only (tests + real executor). Direct Mode **cannot** re-address a deployed contract or interleave transactions (limitations recorded in TEST_COVERAGE). Provider HTTP 500/429 in the real LLM module aborts the transaction with `INTERNAL_ERROR` (uncatchable) — consistent with the supplied guide. `hashlib.sha256` and `datetime.now()` work in the real runtime (earlier session).

## Commands verified against the installed tooling
`genvm-lint check … --json`, `genvm-lint typecheck … --strict`, `pytest …`, real-engine scripts. **Not verified:** any `genlayer` CLI command (CLI not installed), `gltest` integration against a live node.
## Cannot be verified here
Live Studio behaviour of v1.0 (user-reported only), fees, validator rotation, transaction ordering/concurrency semantics (relevant to F-02), tx-timestamp trust (F-10).
