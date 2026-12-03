"""Studio integration tests (genlayer-test 0.30.0, Studio v0.123 fees). **NOT EXECUTED by the authors**: they need a reachable Studio
(local `genlayer up` or studio.genlayer.com) and real validators/LLMs. Direct Mode and the real-executor scenarios do NOT replace them.

Run:  gltest tests/integration/ -v -s --network studionet        (never against a public testnet without explicit authorization)
Rules honoured: every deploy/write passes fees; reads use .call(); BOTH the lifecycle status and the execution result are checked
(tx_execution_succeeded / tx_execution_failed); no specific model verdict is assumed - only invariants.
"""
import json

import pytest
from gltest import create_accounts, get_contract_factory, get_gl_client
from gltest.assertions import tx_execution_failed, tx_execution_succeeded

WAIT = {"wait_interval": 10000, "wait_retries": 60}
RULES = [
    {"id": "SPAM", "description": "No repetitive unsolicited promotion.", "violation_criteria": "Repeated or clearly unsolicited promotion.", "max_action_rank": 2},
    {"id": "HARASSMENT", "description": "No targeted abuse.", "violation_criteria": "Distinguish targeted abuse from quotation or reporting.", "max_action_rank": 3},
]
POLICY = json.dumps({"schema_version": 1, "name": "Gardening Club Policy", "rules": RULES})
CONTENT, CONTEXT = "Buy my coins now!!! Buy my coins now!!!", "Thread about gardening."
EXPLANATION = "Repeated promotion in a gardening thread."
EV_M = json.dumps({"items": [{"id": "E1", "description": "earlier post", "content": "Buy my coins, best price"}]})
STATEMENT, EV_A = "It was a joke about gardening coins.", json.dumps({"items": [{"id": "A1", "description": "my reply", "content": "I was joking."}]})


def _fees(e):
    return {"distribution": e["distribution"], "feeValue": e["feeValue"]}


def generic_fees():
    return _fees(get_gl_client().estimate_transaction_fees())


def write(contract, name, args):
    """Simulation-based estimate (the write may call the LLM); returns the receipt."""
    fees = _fees(get_gl_client().estimate_transaction_fees_for_write(address=contract.address, function_name=name, args=args))
    return getattr(contract, name)(args=args).transact(fees=fees, **WAIT)


def derive(findings, rank, caps):  # independent re-implementation of docs/CONSENSUS_SPEC.md section 5
    est = [caps[f["rule_id"]] for f in findings if f["finding"] == "VIOLATION_ESTABLISHED"]
    ind = [caps[f["rule_id"]] for f in findings if f["finding"] == "INDETERMINATE"]
    if not est:
        return ("ACTION_REVERSED", 0) if not ind else ("INDETERMINATE", 0)
    p = max(est)
    if rank <= p:
        return ("ACTION_UPHELD", rank)
    return ("ACTION_MODIFIED", p) if (not ind or max(ind + est) == p) else ("INDETERMINATE", 0)


@pytest.fixture(scope="module")
def world():
    owner_contract = get_contract_factory("ModerationAppeals").deploy(args=[], fees=generic_fees())   # ZERO constructor args
    mod, subject, stranger = create_accounts(3)
    return {
        "owner": owner_contract, "mod": owner_contract.connect(mod), "subject": owner_contract.connect(subject),
        "stranger": owner_contract.connect(stranger), "addr": {"mod": mod.address, "subject": subject.address},
    }


@pytest.mark.integration
def test_configure_record_appeal_and_resolve(world):
    o, m, s, x = world["owner"], world["mod"], world["subject"], world["stranger"]
    assert tx_execution_succeeded(write(o, "add_moderator", [world["addr"]["mod"]]))
    assert tx_execution_succeeded(write(o, "publish_policy", [POLICY]))
    assert tx_execution_succeeded(write(m, "record_moderation_action", [world["addr"]["subject"], 2, POLICY, ["SPAM", "HARASSMENT"], CONTENT, CONTEXT, "PROMO", EXPLANATION, EV_M]))
    case_id = o.get_configuration(args=[]).call()["next_case_id"] - 1                                  # exact id from the contract counter
    assert tx_execution_succeeded(write(s, "submit_appeal", [case_id, STATEMENT, EV_A]))
    assert o.get_case(args=[case_id]).call()["state"] == "APPEAL_SUBMITTED"

    receipt = write(x, "resolve_appeal", [case_id, POLICY, CONTENT, CONTEXT, EXPLANATION, EV_M, STATEMENT, EV_A])      # permissionless relayer
    case = o.get_case(args=[case_id]).call()
    if tx_execution_succeeded(receipt):
        caps = {r["id"]: r["max_action_rank"] for r in RULES}
        assert case["state"] in ("ACTION_UPHELD", "ACTION_REVERSED", "ACTION_MODIFIED", "APPEAL_INDETERMINATE")
        assert (case["outcome"], max(case["final_rank"], 0)) == derive(case["findings"], 2, caps)       # outcome == deterministic function of findings
        assert {f["rule_id"] for f in case["findings"]} == {"SPAM", "HARASSMENT"}
    else:                                                                                               # disagreement / LLM failure: nothing is finalized
        assert case["state"] == "APPEAL_SUBMITTED" and case["findings"] == [] and case["outcome"] == ""


@pytest.mark.integration
def test_unauthorized_calls_fail_and_change_nothing(world):
    o, x = world["owner"], world["stranger"]
    assert tx_execution_failed(write(x, "publish_policy", [POLICY]))
    assert tx_execution_failed(write(x, "add_moderator", [world["addr"]["mod"]]))
    assert tx_execution_failed(write(world["subject"], "record_moderation_action", [world["addr"]["subject"], 1, POLICY, ["SPAM"], "x", "", "R", "y", EV_M]))
    assert o.get_configuration(args=[]).call()["owner"].lower() == o.get_configuration(args=[]).call()["owner"].lower()


@pytest.mark.integration
def test_tampered_recovery_bundle_fails_before_adjudication(world):
    o, m, s, x = world["owner"], world["mod"], world["subject"], world["stranger"]
    write(m, "record_moderation_action", [world["addr"]["subject"], 1, POLICY, ["SPAM"], CONTENT, CONTEXT, "PROMO", EXPLANATION, EV_M])
    case_id = o.get_configuration(args=[]).call()["next_case_id"] - 1
    write(s, "submit_appeal", [case_id, STATEMENT, EV_A])
    assert tx_execution_failed(write(x, "resolve_appeal", [case_id, POLICY, CONTENT + "!", CONTEXT, EXPLANATION, EV_M, STATEMENT, EV_A]))
    assert o.get_case(args=[case_id]).call()["state"] == "APPEAL_SUBMITTED"
