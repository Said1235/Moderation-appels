# Sources and compatibility (inspected 2026-12-01)

## Sources actually inspected
| Source | Used for |
|---|---|
| Supplied guide "Guía operativa … GenVM v0.4" + `genlayer-v04-starter-kit.zip` | header rule, template, harness, mutation tool |
| Supplied Studio announcements (16/18/23 Nov 2026) | v0.123 fees, v0.4 runner, SDK versions |
| https://docs.genlayer.com/developers/intelligent-contracts/features/transaction-context | transaction timestamp |
| SDK source extracted by `genlayer-test 0.30.0` (`py-lib-genlayer-std`) | `gl.message`, `gl.vm.run_nondet_default`, `UserError`, `Keccak256` |
| Real GenVM executor `v0.6.0-rc14` (genvm-manager release, exec `v0.4.0-rc1`) | all runtime probes below |
| The shared Claude Doc artifact (CA6wjC8…) | identical title/content to the supplied guide; no extra information |

NOT re-read in this session (time): the full list of docs pages in the master prompt §4 and the `genlayerlabs/skills` SKILL.md files
(the genlayer-dev plugin is not installed in this environment; its content reached me only through the supplied guide). Treat the guide's
claims about those skills as second-hand. See SECURITY_REVIEW.md.

## Versions used
runner `py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0` (candidate from the announcement; accepted by the real executor
rc14, NOT checked against the live Studio network). genlayer-test 0.30.0, genlayer-py 0.19.0, genvm-linter 0.11.1rc2, cloudpickle 3.1.3.

## Discrepancies found and resolutions
| # | Discrepancy | Resolution |
|---|---|---|
| 1 | Transaction-context docs use `gl.message_raw`; the installed SDK has no `message_raw` (grep: 0 hits), only `gl.message.raw` | Contract uses `datetime.now(timezone.utc)` (documented, wired to tx time). Real engine: it equals `gl.message.raw["datetime"]` (probe: 2026-11-25T00:00:00Z ↔ 1795564800). |
| 2 | Guide: `hashlib.sha256` inside the runtime "NOT VERIFIED"; master prompt prefers SHA-256 | Probed on the real executor: `hashlib.sha256` works and equals host Python for an 8000-byte input. Contract uses SHA-256 (not Keccak). |
| 3 | Master prompt §22: compare **evidence references** exactly; guide §8.3: same result with different valid evidence IDs = agreement | Master prompt governs for this contract (it states the requirement explicitly and the refs are persisted decision-bearing fields). Cost: lower liveness with real LLMs (more retries). Mitigated only by prompt wording ("cite the minimal sufficient set"). Documented in CONSENSUS_SPEC §6. |
| 4 | Master prompt §24 says "if the result cannot be derived … INDETERMINATE", guide silent | Full matrix defined in CONSENSUS_SPEC §4. |
| 5 | genvm-linter 0.11.1rc2 knows only v0.2 names (E010/E014) | Expected false positives; documented in SECURITY_REVIEW. |
| 6 | Master prompt §17 "caller is not the moderator" vs §12 subject/moderator | Enforced at both record time (subject ≠ moderator) and appeal time. |

## Runtime probes (real executor, 2026-12-01) — VERIFIED
`TreeMap[u64, dataclass]`, `TreeMap[Address, bool]`, `Address` and `list[str]` as public parameters, `int` return from a write,
`hashlib.sha256`, `datetime.now(timezone.utc)`, `gl.message.raw["datetime"]`, `Keccak256`.
