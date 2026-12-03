# Architecture

Single file `contracts/moderation_appeals.py`, one `gl.contract.Contract` subclass, v0.4 header (2 lines + blank line, comments after).

## Storage
| Field | Type | Notes |
|---|---|---|
| owner, pending_owner | Address | zero address = none |
| moderators | TreeMap[Address,bool] | |
| policy_configured | bool; current_policy_version u32; current_policy_hash str | |
| policy_hash_by_version | TreeMap[u32,str] | append-only |
| appeal_window_seconds | u64 | default 604800 |
| next_case_id | u64 | starts 1, +1 per case |
| cases | TreeMap[u64, Case] | `@gl.storage.allow @dataclass` |
Case: case_id, subject, moderator, policy_version, policy_hash, action_rank, rule_ids (sorted, comma-joined; IDs are [A-Z0-9_] so unambiguous), reason_code, action_commitment, created_at, appeal_deadline,
state, appeal_commitment, appealed_at, findings_json (canonical), outcome, final_rank, resolved_at, resolver, result_commitment.
Flat strings/ints only: no nested collections, no unbounded iteration, no list-all view.

## Commitments
SHA-256 over a domain-separated, length-prefixed (8-byte big-endian) UTF-8 encoding: `H(domain, part1, part2, …)`. Exact submitted text for content/context/explanation/statement;
canonical JSON (sorted keys, compact, UTF-8, items sorted by id) for policy and evidence. Whitespace/key-order/rule-order of JSON documents are NOT significant (documented); text fields are byte-exact.
Lone-surrogate strings are rejected (cannot be UTF-8 encoded).

## Evidence namespacing
Moderator items are cited as `MOD:<id>`, appeal items as `APL:<id>`, so independently chosen IDs can never collide or block resolution. Identical content (whitespace-collapsed) within a manifest is rejected; an appeal item duplicating a moderator item is shown but marked `duplicate_of` and not citable.

## Prompt
Trusted instructions first; ONE JSON object holds all untrusted data, delimited by markers derived from the SHA-256 of that JSON (attacker cannot predict/contain them). U+2028/2029/0085 escaped.

## Public interface
Writes: publish_policy(policy_json:str)->int · set_appeal_window(seconds:int) · add_moderator(address:Address) · remove_moderator(address:Address) · transfer_ownership(new_owner:Address) · accept_ownership() ·
record_moderation_action(subject:Address, action_rank:int, policy_json:str, rule_ids:list[str], content:str, context:str, reason_code:str, explanation:str, evidence_json:str)->int ·
submit_appeal(case_id:int, appeal_statement:str, appeal_evidence_json:str) · resolve_appeal(case_id:int, policy_json, content, context, explanation, moderator_evidence_json, appeal_statement, appeal_evidence_json) · close_unappealed_case(case_id:int).
Views: get_case(case_id) · get_current_policy_metadata() · get_policy_hash(version) · is_moderator(address) · get_configuration() · get_limits().
Error codes: `UserError("[EXPECTED] CODE")` for rules, `[LLM_ERROR]` for unusable/failed consensus.

## Design review answers (pre-code checklist, master prompt §44)
1 transitions exhaustive (table) · 2 moderator cannot edit a case (no update method; state-gated) · 3 appellant only stores a commitment, original evidence is fixed by hash · 4 case pins policy version+hash ·
5 exact case ids · 6 resolve is keyed by case id and recomputes that case's commitments · 7 validators re-run the LLM · 8 outcome derived from per-rule findings, no overall verdict accepted ·
9 coverage enforced · 10 refs validated against allowed set · 11 LLM failure ⇒ revert · 12 revert ⇒ no partial state (all writes after consensus) · 13 silence ⇒ UNAPPEALED_CLOSED ·
14 deadline fixed at creation · 15 no force-verdict method · 16 second appeal rejected · 17 byte bounds first · 18 no deploy data · 19 no backend needed · 20 APIs probed on real executor.
