# Requirements — ModerationAppeals

Scope: ONE standalone Intelligent Contract for ONE community. No frontend/backend/token. Zero-argument constructor.

## Functional
- R1 Owner = deployer (`gl.message.sender_address` at deploy). Owner configures moderators, policy versions, appeal window; two-step ownership transfer.
- R2 Structured JSON policy, strict schema, canonical form, SHA-256 commitment, immutable versions (`policy_hash_by_version`).
- R3 Moderator records an action: subject, rank 1..4, exact current policy doc, 1..5 alleged rule IDs, content, context, reason code, explanation, evidence manifest. Returns exact case ID (monotonic counter starting at 1).
- R4 Action commitment binds case id, subject, moderator, policy hash, rank, rule IDs, content, context, reason code, explanation, canonical moderator evidence. Raw material is NOT stored.
- R5 Only the subject appeals, once, until `appeal_deadline` inclusive (fixed at creation). Appeal commitment binds statement + canonical appeal evidence + action commitment.
- R6 Anyone may call `resolve_appeal` with the full recovery bundle. The contract recomputes every commitment BEFORE any LLM call.
- R7 Leader proposes per-rule findings; validators independently re-run the adjudication and compare ALL decision-bearing fields exactly. Outcome is derived deterministically.
- R8 Failure (LLM, malformed, disagreement, mismatch) never changes state. Case stays `APPEAL_SUBMITTED`.
- R9 Unappealed cases: permissionless `close_unappealed_case` after the deadline → `UNAPPEALED_CLOSED` (no verdict, never "upheld").
- R10 Outcomes: ACTION_UPHELD, ACTION_REVERSED, ACTION_MODIFIED (+recommended rank), INDETERMINATE.

## Non-goals / not claimed
No identity authentication beyond wallet address; no evidence authentication; no privacy (calldata is public); no platform enforcement; no legal judgment; no model correctness guarantee; no URL fetching.

## Bounds (all in one constants block in the contract; see `get_limits`)
policy 8192 B, 12 rules, rule id 32, name 100, description 400, criteria 600; alleged rules ≤5; content 3000, context 3000, explanation 1000, appeal statement 2000;
evidence ≤5 items/manifest, id 32, description 200, content 1000, total 4000 B/manifest; JSON depth ≤4; LLM reply ≤8192 B; prompt ≤ 64 KiB (checked; measured worst case below).
Appeal window 86400 s (24 h, audit F-03) … 365 d, default 604800 s.

## Action ranks
1 Warning · 2 Content removal · 3 Temporary suspension · 4 Permanent suspension (0 "no action" is not recordable). A rule's `max_action_rank` ∈ 1..4. At record time `action_rank ≤ max(max_action_rank of alleged rules)` (else `ACTION_EXCEEDS_POLICY`).
