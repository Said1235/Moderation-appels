# Threat model

Trust assumptions: the **owner** defines the policy text and moderators (a compromised owner can write a malicious policy or register malicious moderators — it still cannot set a verdict). A **moderator** can open cases against any wallet (griefing; the appeal exists for this). The **appellant** is untrusted. The **resolver** is a relayer. Validators/LLMs are assumed *mostly* honest; correlated model error is possible.

Legend: ✔ mitigated and tested · ◐ partially mitigated · ✖ out of scope / residual risk. Test names are in `tests/direct/`.

## A. Access control
| Attack | Status | Where |
|---|---|---|
| Unauthorized moderator registration / policy / window / ownership | ✔ `NOT_OWNER` | test_config::owner_only_operations |
| Unauthorized moderation action; owner is not implicitly a moderator | ✔ | test_cases::record_authorization |
| Unauthorized appeal, appeal of another wallet's case | ✔ `NOT_SUBJECT` | test_cases::appeal_authorization, cannot_appeal_another_wallets_case |
| Moderator self-appeal / self-action | ✔ `SELF_ACTION`, `NOT_SUBJECT` | same |
| Moderator resolves "their" case | ◐ allowed by design (permissionless); outcome identical for any caller | test_resolution::permissionless |
| Case-id manipulation (0, -1, 10^30, unknown) | ✔ `CASE_NOT_FOUND` | test_resolution::unknown_case |
| Replay of old inputs | ✔ commitments bind case id, subject, moderator; state gates | test_resolution::replayed_bundle |
| Owner forces a verdict | ✔ no such method (ABI pinned by AST test) | test_cases::public_interface_is_pinned |

## B. Case integrity
Replacing content/context/explanation/evidence/rule ids/rank/policy → commitment or policy-hash mismatch before any LLM call ✔ (11 tamper tests). Newer policy during appeal ✔ (version pinned, `POLICY_HASH_MISMATCH`). Resolving twice ✔. Wrong case ✔. Same subject, many cases ✔ (independent records).
✖ **Not claimed:** the contract cannot know that the original content really existed on a platform.

## C. Consensus
Per-field disagreement (finding, reason code, refs, missing/extra/duplicate/unknown rule, invalid reason/ref, extra keys, malformed/unsorted leader result, leader error, leader OK + validator failure and vice-versa, enum-only "verdict" leader) ✔ test_consensus (≈45 cases) and real executor (6 validator scenarios).
◐ Residual: two LLMs agreeing on a wrong answer; strict equality reduces liveness (see CONSENSUS_SPEC §6).

## D. Prompt injection
All user text is JSON-escaped inside one data object, delimited by tag derived from the data hash; U+2028/2029/0085 escaped; fixed instructions; output schema has no verdict key; extra keys invalidate the reply; evidence ids restricted to `[A-Za-z0-9_-]` and namespaced. ✔ structure tested (10 hostile payloads, in all 6 user-controlled fields); real runtime handled hostile multibyte text ✔.
✖ **NOT VERIFIED:** resistance of real models; no mitigation is "complete".

## E. Evidence manipulation
Duplicate content (within manifest: rejected; across manifests: shown, not citable) ✔; duplicate/unknown ids ✔; empty ✔; fabricated source labels/authenticity claims → prompt rule 5 + `EVIDENCE_NOT_AUTHENTICATED` code ◐ (model-dependent); evidence for another rule / contradicting evidence → left to the model ◐.

## F. Resource exhaustion
Byte bounds checked with `len(str)` first, then UTF-8; depth pre-scan O(n) before `json.loads`; duplicate keys, NaN rejected; lone surrogates rejected; item/rule counts bounded; no regex, no HTML parsing; no unbounded loops (all loops ≤ 12 rules, ≤ 5 alleged, ≤ 5 evidence). 300 KB hostile inputs rejected everywhere ✔. Worst legal prompt = 42 634 B (limit 65 536), resolved in 1.8 s on the real executor ✔.
◐ Storage growth: one case record per moderator action (moderators are trusted by the owner). Repeated failed resolutions cost the sender, not the contract; reverted transactions write nothing. Protocol-level limits (calldata, gas) NOT VERIFIED.

## G. Time / lifecycle
Deadline inclusive (`now == deadline` may appeal; close needs `now > deadline`) ✔; window change affects only new cases ✔; policy change mid-appeal ✔; failures never finalize ✔; no timeout path exists ✔; closure with pending appeal rejected ✔.
◐ **Liveness limitation:** if validators never agree, the case stays `APPEAL_SUBMITTED` forever (by design — no auto-verdict).
◐ The timestamp is the transaction's `datetime` (consensus-supplied); its precision/manipulability by the leader is NOT VERIFIED.

## H. Privacy / trust
Calldata and the *results* are public; only the raw text is not stored in state, which is NOT confidentiality. Low-entropy content can be confirmed by guessing against the public commitment ✖. Wallet ≠ platform identity ✖. Compromised owner/moderator: see assumptions ✖. Unauthenticated evidence ✖.
