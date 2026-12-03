# Audit scope

| Item | Value |
|---|---|
| Audited artifact | `contracts/moderation_appeals.py` — **v1.0 (as delivered)** sha256 `d1665545a767d61748e0b45cba5c3de164be11b14265ea87c181c44e2b7286cc`, Git `b67984f` (BASELINE). Remediated **v1.1** sha256 `52c83cc6cac192a82fee35719457ea70dc638e2f330b68d574b6d679da441aff` |
| Repository | No Git history existed. `git init` was run by the auditor to freeze the baseline (`b67984f`); audit tests added in `cc36a9a` with **production code untouched**; remediation committed afterwards (see `git log`) |
| Working tree at start | clean (the repository was produced in this same engagement; no third-party uncommitted changes existed) |
| Deployment evidence | The user reports (not independently verifiable from this environment) that **v1.0 deployed successfully on Studio**. No tx hash/receipt was provided. v1.0 remains deployed unless redeployed; v1.1 changes commitment encoding (`MA1`→`MA2`) so existing v1.0 cases cannot be migrated |
| In scope | The contract, its direct/security tests, the real-executor harness (`tools/real_engine/*`), documentation (`docs/`) |
| Out of scope / excluded | GenLayer protocol, validators, model providers, the genlayer-test emulator internals, Studio infrastructure, key management, front ends (none exist) |

## Environment (recorded 2026-12-02, UTC)
Python 3.12.3 · genlayer-test 0.30.0 · genlayer-py 0.19.0 · genvm-linter 0.11.1rc2 · cloudpickle 3.1.3 · pytest 9.2.0 · hypothesis 6.170.27 · pycryptodome 3.24.1 · Node v22.23.5 · GenVM executor `v0.6.0-rc14` (local, `GENVM_VERSION`) · runner `py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`.
**Not available:** GenLayer CLI (`genlayer: not found`), a reachable Studio/Studio Next/Bradbury (sandbox egress restricted), real LLM providers.

## Baseline results (before any change)
`genvm-lint check`: ok, 16 methods, warnings E010/E014 (known false positives, see GENLAYER_COMPATIBILITY) · `typecheck --strict`: 0 errors · `pytest tests/direct`: 215 passed · real executor scenarios: 24/24. Raw output: `evidence/01_baseline_pre_remediation.txt`.

## Method
Read-only review → adversarial test authoring against the **unchanged** baseline → freeze evidence → remediate → second review → mutation → real-executor regression. Separate evidence classes are never merged (see TEST_COVERAGE.md).
**Independence caveat:** the auditor is the same agent family/session that wrote the contract; this is a self-audit with adversarial tooling, not an independent third-party audit.
