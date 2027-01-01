"""Local, signed append-only witness model, not distributed consensus.

Replay validation uses the pinned verifier, reviewer and witness keys.
A retained checkpoint detects truncation/divergence from the retained prefix.
No claim of preventing a split view without shared checkpoints.
"""
from copy import deepcopy
from atlas_bench.model import digest
from atlas_constraints.engine import fields, require
from .signing import sign, verify, validate_policy, hex_bytes
from .reconcile import verify_receipt

GENESIS = "0"*64
REASONS = {"SOURCE_DISPUTE", "CORRECTED_EVIDENCE", "POLICY_REVIEW", "OTHER_REVIEW"}


def review_request(action, target, replacement, reason, policy, reviewer_key):
    require(action in ("CHALLENGE", "SUPERSEDE"), "unknown review action")
    require(reason in REASONS, "unknown review reason")
    return sign("review", {"action":action,"target":target,"replacement":replacement,
                            "reason":reason,"policy":digest(policy)}, reviewer_key)


def check_review(request, action, target, replacement, policy):
    b = verify("review", request, policy["keys"]["reviewer"])
    fields(b, {"action","target","replacement","reason","policy"})
    require(b["action"]==action and b["target"]==target and b["replacement"]==replacement and
            b["policy"]==digest(policy) and b["reason"] in REASONS, "review request mismatch")


def verify_log(events, policy, checkpoint=None):
    validate_policy(policy)
    require(type(events) is list, "events must be list")
    head = GENESIS
    active = None
    active_state = None
    receipts = {}
    history = {}
    checkpoints = [GENESIS]
    for i,event in enumerate(events,1):
        b = verify("witness-event",event,policy["keys"]["witness"])
        fields(b, {"seq","prev","policy","action","receipt","review"})
        require(type(b["seq"]) is int and b["seq"]==i and b["prev"]==head and
                b["policy"]==digest(policy), "log sequence/link/policy mismatch")
        action = b["action"]
        if action == "PUBLISH":
            require(active is None and b["review"] is None, "duplicate/conflicting publication")
            verify_receipt(b["receipt"],policy)
            active = digest(b["receipt"])
            receipts[active] = b["receipt"]
            active_state = "ACTIVE"
        elif action == "CHALLENGE":
            require(active is not None and active_state=="ACTIVE" and b["receipt"] is None, "no active receipt to challenge")
            check_review(b["review"],action,active,None,policy)
            active_state = "CHALLENGED"
        elif action == "SUPERSEDE":
            require(active is not None and active_state=="CHALLENGED", "supersession requires challenge")
            new = verify_receipt(b["receipt"],policy)
            replacement = digest(b["receipt"])
            require(replacement not in receipts and
                    new["input_commitment"]!=receipts[active]["body"]["input_commitment"], "replacement must bind new evidence")
            check_review(b["review"],action,active,replacement,policy)
            history[active] = "SUPERSEDED"
            active = replacement
            receipts[active] = b["receipt"]
            active_state = "ACTIVE"
        else:
            raise ValueError("unknown witness action")
        head = digest(event)
        checkpoints.append(head)
    if checkpoint is not None:
        fields(checkpoint,{"count","head"})
        count=checkpoint["count"]
        require(type(count) is int and 0<=count<=len(events), "checkpoint truncation/count error")
        hex_bytes(checkpoint["head"],32)
        require(checkpoints[count]==checkpoint["head"], "checkpoint divergence")
    return {"count":len(events),"head":head,"active":active,"active_state":active_state,
            "history":history,"effective_status":"SUSPENDED_REVIEW" if active_state=="CHALLENGED" else
                "RESEARCH_RECEIPT_ACTIVE" if active_state=="ACTIVE" else "EMPTY"}


def append_event(events, policy, witness_key, action, *, receipt=None, review=None):
    state = verify_log(events,policy)
    candidate = sign("witness-event", {"seq":state["count"]+1,"prev":state["head"],
        "policy":digest(policy),"action":action,"receipt":deepcopy(receipt),"review":deepcopy(review)}, witness_key)
    proposed = events+[candidate]
    verify_log(proposed,policy)
    return proposed


def checkpoint(events, policy):
    state = verify_log(events,policy)
    return {"head":state["head"],"count":state["count"]}
