# Requirements traceability

Specification sources: S1 = original ModerationAppeals master prompt (this engagement); S2 = this audit brief §3.1 (checklist of intended features). Where S2 lists something S1 does not specify, it is marked *Unspecified* rather than assumed.

| Requirement | Source | Implementation | Tests | Result |
|---|---|---|---|---|
| One community per instance | S1 §8 | single owner/policy/cases | structural | Implemented and verified (by design) |
| Zero-argument constructor; deployer = owner | S1 §9 | `__init__` | d/config::zero_argument…; real executor | Implemented and verified (user also reports Studio deploy of v1.0) |
| Policy configured after deploy; versioned; immutable versions | S1 §10 | `publish_policy`, `policy_hash_by_version` | d/config (≈35) | Implemented and verified |
| Existing cases keep policy version | S1 §10 | case.policy_version/hash | I6, I7 | Implemented and verified |
| Moderator management | S1 §33 | add/remove | d/config; s/access_control | Implemented and verified |
| Action registration with commitments | S1 §12–14 | `record_moderation_action` | d/cases | Implemented and verified |
| Appeal submission & deadline | S1 §17 | `submit_appeal` | boundaries ±1 s | Implemented and verified (Direct + real) |
| Permissionless adjudication | S1 §18 | `resolve_appeal` | d/resolution; s/state_machine | Implemented and verified |
| Recovery bundle; commitments recomputed | S1 §15 | `resolve_appeal` | s/recovery_bundle | Implemented and verified |
| Criterion-level findings; deterministic overall | S1 §22–25 | `_normalize_findings`, `_derive_outcome` | oracle property, 19 matrix tests | Implemented and verified |
| Closure of unappealed cases (no verdict) | S1 §19 | `close_unappealed_case` | I23 | Implemented and verified |
| No verdict/mutation when consensus undetermined | S1 §30 | writes after consensus + F-02 | I12, I13 | Implemented and verified (Direct + real fake-provider); **live undetermined tx NOT VERIFIED** |
| Exact case lookup | S1 §32 | counter ids | I15/I16 | Implemented and verified |
| Duplicate adjudication protection | S1 §18 | state gate + F-02 | I2 | Implemented and verified in v1.1; **gap in v1.0 (F-02)** |
| Authorization on every write | S1 §33 | see ATTACK_SURFACE | I1, I22 | Implemented and verified |
| Commitments bound to instance | S2 §6.3 ("replayed against another instance") | MA2 | I21 | **Missing in v1.0 → fixed v1.1** |
| Appeal window floor | *Unspecified* in S1 (default 7 d only) | v1.0: 1 h; v1.1: 24 h | F-03 test | Unspecified → hardened; flagged as a parameter decision |
| Appeal resolution within a time limit | S1 forbids timeout verdicts | none | – | Contradiction with S2 §5.4 ("adjudication after the permitted time") resolved in favour of S1: resolution has **no** time limit (test `resolution_has_no_time_limit…`) |
| Scores / thresholds / buckets | S2 §4.3 | none exist (closed vocabulary) | `no_numeric_score_tolerance_exists…` | NOT APPLICABLE |
| Web evidence / URL provenance / corroboration | S2 §7.2–7.3 | none (text-only manifests) | – | NOT APPLICABLE (S1 forbids fetching) |
| HTML parsing / regex | S2 §9 | none | source guard greps (no `re`) | NOT APPLICABLE |
| Evidence "independence" | S2 §7.2 | duplicate content rejected/not citable; authenticity never inferred | d/adversarial | Implemented; independence of *sources* undefined (text-only) |
