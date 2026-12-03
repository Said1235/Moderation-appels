# GenVM runtime, storage and serialization review (v1.1)

| Topic | Finding | Evidence |
|---|---|---|
| Persistent fields | All declared at class level: `Address`, `bool`, `u32`, `u64`, `str`, `TreeMap[Address,bool]`, `TreeMap[u32,str]`, `TreeMap[u64,Case]`. No raw `dict`/`list`/`int` in storage; no `DynArray`; no nested collections | real executor loads schema (16 methods, ctor 0 params); `genvm-lint` validate ok |
| `@gl.storage.allow` dataclass `Case` | 20 fields, no defaults, all storage-compatible types; every construction passes all fields | real executor: record/appeal/resolve/close round-trips; Direct Mode |
| Sized ints | assigned as plain ints (`u8/u32/u64` are annotations only); ranks 0–4, versions < 2^32, timestamps ≈2^31 → no overflow path | window max 365 d; `case_id` bounded by counter |
| Keys | `u64` and `u32` integer keys and `Address` keys verified in the real runtime (probe, earlier session) | probe + scenarios |
| Storage inside nondet blocks | none. `leader_fn`/`validator_fn` capture only plain data (`str`, `list[str]`, `int`, `dict[str,int]`) built *before* the block; no `self`, no proxies, no `gl.storage.copy_to_memory` | source guards; `check_pickling=True` in all Direct tests; real executor sandbox ran leader and validator |
| Pickling/serialization | module-level helpers are pickled by reference, closures by value; leader result round-trips through calldata (`test_nondet_functions_are_picklable_and_the_leader_result_is_calldata_safe`); return values (nested dict/list) decoded in the real engine | tests + real executor |
| Storage aliasing | `case` is a storage proxy held across the non-deterministic block. v1.0 wrote through it without re-reading state (F-02). The F-02 test shows the proxy reflects state written by another call, so the v1.1 re-check reads fresh data | `test_F02…` passes only because of read-through |
| Uninitialised/default values | constructor sets every scalar explicitly; `TreeMap`s start empty; `.get(key, default)` used for moderators and version map; case ids range-checked before indexing (`TreeMap[u64]` indexing with an out-of-range int is never reached) | `test_resolving_an_unknown_case_fails`, `test_unconfigured_contract_is_queryable…` |
| Non-deterministic APIs | only `gl.nondet.exec_prompt` inside the block; `gl.vm.run_nondet_default` (sandboxed v0.4 variant); no web, no nested nondet, no storage write, no message emission | source guard test; mutant #6 (unsandboxed name) killed |
| Result types | `isinstance(leaders, gl.vm.Return)` before `.calldata`; `UserError`/`VMError` leaders ⇒ `False` | tests + mutant #2 |
| Errors | `UserError("[EXPECTED] …")`/`("[LLM_ERROR] …")` only; no bare `Exception`; provider HTTP 5xx/429 surfaces as uncatchable `INTERNAL_ERROR` (real executor) | audit_check |
| Calldata types | `Address`, `list[str]`, `int`, `str` parameters and `dict` returns verified in the real executor | scenarios |
| Time | only `datetime.now(timezone.utc)`; equals the transaction timestamp supplied by the host (real harness: message `transaction_timestamp`) | audit_check boundaries (deadline, deadline+1) |
| Header | 2 lines + blank line before any comment; no BOM/CRLF; one `Contract` subclass; undecorated constructor | `test_source_guards.py` (5) + mutant #37 |
| Resource use (real executor) | worst-case record ≈1 s, appeal ≈1 s, resolve ≈2 s (5 rules, 2×5 evidence, all-quote text, 42.6 KB prompt) | moderation_check |
| Limits not verifiable here | protocol calldata/memory/gas ceilings; behaviour on the live network | NOT VERIFIED |
