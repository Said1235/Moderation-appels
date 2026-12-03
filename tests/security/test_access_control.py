"""Phase 12 / 5.2: role matrix, immediate caller vs original caller, role lifecycle."""
import pytest
import helpers as H

OWNER_OPS = {
    "publish_policy": lambda w: w.c.publish_policy(H.pj(H.policy(name="Matrix"))),
    "set_appeal_window": lambda w: w.c.set_appeal_window(172800),
    "add_moderator": lambda w: w.c.add_moderator(w.mod2),
    "remove_moderator": lambda w: w.c.remove_moderator(w.mod),
    "transfer_ownership": lambda w: w.c.transfer_ownership(w.other),
}


@pytest.mark.parametrize("op", OWNER_OPS)
@pytest.mark.parametrize("actor", ["mod", "subject", "other", "stranger"])
def test_owner_operations_reject_every_non_owner_role(world, direct_vm, op, actor):
    before = world.c.get_configuration()
    with world.as_(getattr(world, actor)), direct_vm.expect_revert("NOT_OWNER"):
        OWNER_OPS[op](world)
    assert world.c.get_configuration() == before and world.c.is_moderator(world.mod2) is False


@pytest.mark.parametrize("op", OWNER_OPS)
def test_owner_operations_work_for_the_owner(world, op):
    with world.as_(world.owner):
        OWNER_OPS[op](world)


@pytest.mark.parametrize("actor", ["owner", "subject", "other", "stranger", "mod2"])
def test_only_registered_moderators_record_actions(world, direct_vm, actor):
    with direct_vm.expect_revert("NOT_MODERATOR"):
        world.record(who=getattr(world, actor))
    assert world.c.get_configuration()["next_case_id"] == 1


def test_removed_then_readded_moderator_lifecycle(world, direct_vm):
    cid = world.record()
    with world.as_(world.owner):
        world.c.remove_moderator(world.mod)
    with direct_vm.expect_revert("NOT_MODERATOR"):
        world.record()
    world.appeal(cid)                                           # removal does not erase history or block the subject
    with world.as_(world.owner):
        world.c.add_moderator(world.mod)
    assert world.record() == 2


@pytest.mark.parametrize("actor,fn", [
    ("stranger", "resolve"), ("mod", "resolve"), ("subject", "resolve"), ("owner", "resolve"),
    ("stranger", "close"), ("mod", "close"), ("owner", "close"),
])
def test_permissionless_methods_are_open_to_everyone_but_state_gated(world, direct_vm, actor, fn):
    cid = world.record()                                         # not appealed
    if fn == "resolve":
        with direct_vm.expect_revert("NOT_APPEALED"):
            world.resolve(cid, who=getattr(world, actor))
    else:
        with world.as_(getattr(world, actor)), direct_vm.expect_revert("APPEAL_WINDOW_OPEN"):
            world.c.close_unappealed_case(cid)


# ---- immediate caller (sender) vs original submitter (origin)
@pytest.mark.parametrize("op", OWNER_OPS)
def test_authorization_uses_the_immediate_caller_not_the_origin(world, direct_vm, op):
    """A contract (or phishing relay) invoked BY the owner must not inherit the owner's rights: sender != owner -> rejected."""
    world.vm.origin = world.owner
    with world.as_(world.stranger), direct_vm.expect_revert("NOT_OWNER"):
        OWNER_OPS[op](world)


def test_moderator_and_subject_checks_also_use_the_immediate_caller(world, direct_vm):
    world.vm.origin = world.mod
    with world.as_(world.stranger), direct_vm.expect_revert("NOT_MODERATOR"):
        world.c.record_moderation_action(**world.inputs())
    cid = world.record()
    world.vm.origin = world.subject
    with world.as_(world.stranger), direct_vm.expect_revert("NOT_SUBJECT"):
        world.c.submit_appeal(cid, "s", H.NO_EV)


def test_origin_alone_never_grants_ownership_acceptance(world, direct_vm):
    with world.as_(world.owner):
        world.c.transfer_ownership(world.other)
    world.vm.origin = world.other
    with world.as_(world.stranger), direct_vm.expect_revert("NOT_PENDING_OWNER"):
        world.c.accept_ownership()


def test_ownership_transfer_edge_cases(world, direct_vm):
    with world.as_(world.owner):
        world.c.transfer_ownership(world.other)
        world.c.transfer_ownership(world.stranger)                # overwrite pending
    with world.as_(world.other), direct_vm.expect_revert("NOT_PENDING_OWNER"):
        world.c.accept_ownership()
    with world.as_(world.stranger):
        world.c.accept_ownership()
    cfg = world.c.get_configuration()
    assert cfg["owner"] == world.stranger.as_hex
    with world.as_(world.owner), direct_vm.expect_revert("NOT_OWNER"):
        world.c.set_appeal_window(172800)


def test_pending_owner_has_no_powers_before_accepting(world, direct_vm):
    with world.as_(world.owner):
        world.c.transfer_ownership(world.other)
    with world.as_(world.other), direct_vm.expect_revert("NOT_OWNER"):
        world.c.add_moderator(world.mod2)


def test_owner_cannot_rewrite_history_by_policy_or_window_or_moderator_changes(world):
    cid = world.record()
    before = world.case(cid)
    changed = [dict(r) for r in H.RULES]; changed[0]["max_action_rank"] = 1
    with world.as_(world.owner):
        world.c.publish_policy(H.pj(H.policy(changed)))
        world.c.set_appeal_window(86400)
        world.c.remove_moderator(world.mod)
    assert world.case(cid) == before


def test_zero_address_is_never_a_privileged_role(world, direct_vm):
    zero = world.A(0)
    with world.as_(zero), direct_vm.expect_revert("NOT_OWNER"):
        world.c.add_moderator(world.mod2)
    with world.as_(zero), direct_vm.expect_revert("NOT_PENDING_OWNER"):    # pending_owner is the zero address by default
        world.c.accept_ownership()
