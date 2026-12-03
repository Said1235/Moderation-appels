# Audit threat model (adversary-centric; complements docs/THREAT_MODEL.md)

| Adversary | Capabilities assumed | Goal | Controls (evidence) | Residual |
|---|---|---|---|---|
| Malicious appellant | any wallet; chooses statement + evidence; can call `resolve_appeal` | get an unjustified reversal; block resolution | commitments fix original material; closed output vocabulary; duplicate content not citable; instruction text constant (12 payloads × all channels) | model may be persuaded by content (NOT VERIFIED); can attempt F-04 liveness attack against *their own* appeal only |
| Malicious moderator | registered address; chooses content/explanation/evidence for the original action | keep an unjust action; make appeals unresolvable | rank ≤ policy cap; moderator cannot appeal/alter/resolve-differently (resolution is caller-independent); no update method | **F-04 (POTENTIAL, MEDIUM)**: adversarial moderator text can make the model break the output contract so every resolution fails (integrity kept, liveness lost) |
| Malicious/compromised owner | owner key | neutralize appeals, rewrite outcomes, brick the contract | cannot set verdicts (ABI pinned); cannot alter existing cases (I7); window floor 24 h (F-03); ownership 2-step | can write an adversarial policy for new cases, register malicious moderators, set a 365-day... or 24 h window for new cases; owner = deployer's `sender` (F-07) |
| Malicious leader | proposes any `gl.vm.Result` | force a verdict/failure | validator re-validates shape, re-runs LLM, compares all fields; leader FAILED accepted only if validator observes same category | colluding majority is a protocol-level assumption |
| Malicious/faulty validator | wrong or throwing answers | force acceptance | exception ≠ agreement (Direct + real executor); `Return` check | protocol majority assumption |
| Network observer | reads calldata/state | learn texts | none (public by design) | commitments confirm guessed low-entropy text |
| Relayer/front-runner | orders/duplicates txs | double resolution, stale overwrite | state gates; **F-02 re-check (v1.1)**; idempotency tests | interleaving semantics NOT VERIFIED |
| Cross-instance replayer | owns another instance with identical actors/inputs | reuse commitments/bundles | **MA2 instance-bound commitments (F-01)** | none known |
| Resource attacker | oversized/pathological input, many failing calls | DoS, storage growth | byte caps before encoding, depth scan, bounded loops, failures write nothing | per-moderator case growth (INFO F-08); protocol limits NOT VERIFIED |

Trust boundaries: (1) calldata → contract (all validated); (2) contract → LLM (prompt = constant head + one JSON data object); (3) LLM → contract (strict parser; closed vocabulary); (4) leader → validators (re-validation + independent re-run); (5) consensus result → storage (re-check state, re-derive outcome, then write).
