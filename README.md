# ModerationAppeals — GenLayer Intelligent Contract (GenVM v0.4) — v1.1 (post-audit)

> **Security audit:** see [`audit/FINAL_SECURITY_AUDIT.md`](audit/FINAL_SECURITY_AUDIT.md). v1.1 fixes three Low findings of v1.0 (instance-bound commitments `MA2`, post-consensus state re-check, 24 h appeal-window floor). Assessment: *conditionally acceptable*; Studio-mode consensus verification and an independent review are still outstanding.

A standalone contract that gives an online community a transparent, evidence-based **appeal** mechanism for moderation actions
(warning, content removal, temporary/permanent suspension). Contract only: no frontend, backend, token or external service.

**Central question:** *was the original action justified under the exact policy version and evidence committed when it was issued?*
Outcomes: `ACTION_UPHELD`, `ACTION_REVERSED`, `ACTION_MODIFIED` (with a deterministic recommended rank), `INDETERMINATE` (never equal to "upheld").

## Why GenLayer
Judging whether text violates a natural-language rule needs interpretation, not byte-exact computation. GenLayer validators each run the
adjudication independently; the contract stores a result only if their **complete structured findings** match (Optimistic Democracy + custom leader/validator equivalence).

## How it works
1. **Deploy with zero constructor arguments.** The deployer becomes `owner`. The contract is valid but *unconfigured*: actions are rejected until a policy exists.
2. Owner: `add_moderator`, `publish_policy` (strict JSON, canonical SHA-256, immutable versions), optional `set_appeal_window` (default 7 days, 24 h – 365 d, applies to new cases only).
3. Moderator: `record_moderation_action(...)` → returns the exact **case id**. Stores only commitments (SHA-256, domain-separated, length-prefixed) to the policy, content, context, explanation, evidence, rule ids, rank, subject and moderator. The action's rank may not exceed the highest cap of the alleged rules.
4. Subject only: `submit_appeal(case_id, statement, evidence_json)` until the deadline (inclusive). One appeal per case.
5. **Anyone**: `resolve_appeal(case_id, <recovery bundle>)`. The contract recomputes every commitment **before any LLM call**, then:
   - *Leader*: fixed internal prompt → strict JSON of per-rule findings (`rule_id`, `finding`, `reason_code`, `evidence_refs`).
   - *Validators*: validate the leader's result themselves, run **their own** LLM call on the same prompt, and agree only if the canonical findings (and the derived outcome) are identical. They never agree to a leader error or malformed result.
   - *After consensus*: the contract re-validates, **derives the outcome deterministically** from findings + policy caps (matrix in `docs/CONSENSUS_SPEC.md` §5) and only then writes state.
6. Nobody appeals → anyone may `close_unappealed_case` after the deadline → `UNAPPEALED_CLOSED` (**no verdict; silence is not agreement**).

If the LLM fails, output is malformed, validators disagree, or the bundle mismatches: the transaction reverts, the case stays `APPEAL_SUBMITTED`, nothing provisional is stored, and anyone can retry. There is no timeout that decides a case, and no owner method that sets a verdict.

## State machine
`ACTION_RECORDED → APPEAL_SUBMITTED → {ACTION_UPHELD | ACTION_REVERSED | ACTION_MODIFIED | APPEAL_INDETERMINATE}`; `ACTION_RECORDED → UNAPPEALED_CLOSED`. Full table: `docs/STATE_MACHINE.md`.

## Public interface
| Method | Who | Notes |
|---|---|---|
| `publish_policy(policy_json: str) -> int` | owner | returns the new version |
| `set_appeal_window(seconds: int)`, `add_moderator(address)`, `remove_moderator(address)`, `transfer_ownership(new_owner)` | owner | |
| `accept_ownership()` | pending owner | two-step transfer |
| `record_moderation_action(subject: Address, action_rank: int, policy_json: str, rule_ids: list[str], content: str, context: str, reason_code: str, explanation: str, evidence_json: str) -> int` | moderator | returns case id |
| `submit_appeal(case_id: int, appeal_statement: str, appeal_evidence_json: str)` | subject | |
| `resolve_appeal(case_id: int, policy_json: str, content: str, context: str, explanation: str, moderator_evidence_json: str, appeal_statement: str, appeal_evidence_json: str)` | anyone | recovery bundle |
| `close_unappealed_case(case_id: int)` | anyone | after deadline |
| views: `get_case`, `get_current_policy_metadata`, `get_policy_hash(version)`, `is_moderator(address)`, `get_configuration`, `get_limits` | anyone | |

Errors: `UserError("[EXPECTED] CODE")` (e.g. `NOT_OWNER`, `NOT_SUBJECT`, `APPEAL_WINDOW_CLOSED`, `ACTION_COMMITMENT_MISMATCH`, `POLICY_HASH_MISMATCH`, `INVALID_STATE`) and `[LLM_ERROR] LLM_UNUSABLE|LLM_ERROR|RESULT_INVALID`.
Ranks: 1 Warning · 2 Content removal · 3 Temporary suspension · 4 Permanent suspension.
Policy schema: `{"schema_version":1,"name":…,"rules":[{"id":"[A-Z][A-Z0-9_]{0,31}","description":…,"violation_criteria":…,"max_action_rank":1..4}]}`; evidence: `{"items":[{"id":"[A-Za-z0-9_-]{1,32}","description":…,"content":…}]}`. No unknown fields anywhere. Limits: `get_limits()` / `docs/REQUIREMENTS.md`.
Equivalence of JSON: whitespace, key order and rule/evidence order are *not* significant (canonical form); text fields are byte-exact.

## What is public / not guaranteed
- **Calldata and results are public.** Hashes keep raw text out of contract *state* only; they are not confidentiality, and low-entropy text can be confirmed by guessing.
- Evidence and screenshots are **not authenticated**; they are submitted material, and the model is told to treat authenticity claims as unverified. No URLs are fetched.
- A wallet address is the only identity; it proves nothing about a social-network account. No platform enforcement, no legal judgment, no guarantee a model is right.
- The owner writes the policy and registers moderators; a compromised owner or malicious moderator is outside the contract's protection (they still cannot force a verdict).
- Strict equality of every finding/reason/evidence-ref trades **liveness for rigor**: real validators may disagree on borderline cases and a case can stay pending until a retry succeeds.

## Run
```bash
python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt
export GENVM_VERSION=v0.6.0-rc14                       # avoids the GitHub API rate limit
genvm-lint check contracts/moderation_appeals.py --json   # E010/E014 are known false positives of linter 0.11.1rc2 (see docs/SECURITY_REVIEW.md)
genvm-lint typecheck contracts/moderation_appeals.py --strict
pytest tests/direct tests/security -v                   # 563 tests (215 functional + 348 security)
python tools/mutation_runner.py contracts/moderation_appeals.py tools/mutants_moderation_appeals.py
# real GenVM executor (needs ~0.5 GB, git, curl):
tools/real_engine/setup_real_engine.sh v0.6.0-rc14 && source .real-engine/env.sh
python tools/real_engine/services.py up --llm && python tools/real_engine/dump_schema.py contracts/moderation_appeals.py \
  && python tools/real_engine/moderation_check.py; python tools/real_engine/services.py down
```

## Deploy (not performed by the authors)
Requires `genlayer` CLI ≥ 0.40.0 (fees!). Zero constructor arguments:
```bash
npm install -g genlayer@latest && genlayer network set studionet && genlayer account create --name dev1
FEES="$(genlayer estimate-fees --json 2>/dev/null)"; echo "$FEES"            # must be JSON
genlayer deploy --contract contracts/moderation_appeals.py --fees "$FEES"
genlayer receipt <txHash> --stdout --stderr        # ACCEPTED/FINALIZED alone does NOT prove the constructor ran
genlayer schema <address>                           # expect 16 methods
```
Each write needs fees; for `resolve_appeal` estimate by simulation: `genlayer estimate-fees <address> resolve_appeal --args … --json`.
Verify before use that the runner hash in the header is still the one the target network accepts; `sha256sum contracts/moderation_appeals.py` must match the delivered file.
Studio integration tests (`gltest tests/integration -v -s --network studionet`) are provided but were **not executed**.

## Verified network / runner
Real executor `v0.6.0-rc14` (local), runner `py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`. **Not verified on Studio, Studio Next or Bradbury.**
