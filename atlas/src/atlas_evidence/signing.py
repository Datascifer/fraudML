"""Domain-bound Ed25519 statements. Policy is supplied out of band.

The Python canonical encoding is the M2 exact-integer profile, not RFC 8785.
No source automatically becomes trusted because it supplies a public key.
"""
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from atlas_bench.model import canonical, digest
from atlas_constraints.engine import fields, integer, require, validate_context

ROLES = ("issuer", "custody", "registry", "verifier", "witness", "reviewer")
SOURCES = ROLES[:3]
GATE = "atlas-m4-gate-v1"
ENCODING = "atlas-canonical-json-int-v1"


def hex_bytes(value, length):
    require(type(value) is str and len(value) == length*2 and
            all(c in "0123456789abcdef" for c in value), "invalid canonical hex")
    return bytes.fromhex(value)


def validate_policy(policy):
    fields(policy, {"gate", "encoding", "context", "evaluation_tick", "max_age_ticks", "keys"})
    require(policy["gate"] == GATE and policy["encoding"] == ENCODING, "unsupported gate/encoding")
    ctx = policy["context"]
    validate_context(ctx, ctx)
    now = integer(policy["evaluation_tick"], ctx["epoch"], 10**9)
    age = integer(policy["max_age_ticks"], 1, 3650)
    require(now-ctx["epoch"] <= age, "stale expected epoch")
    keys = policy["keys"]
    fields(keys, set(ROLES))
    for k in keys.values():
        hex_bytes(k, 32)
    require(len(set(keys.values())) == len(ROLES), "source/authority keys must differ")
    return policy


def _message(domain, body):
    return canonical(["atlas-m4-ed25519-v1", domain, body])


def sign(domain, body, private_key):
    # Copy via canonical roundtrip unnecessary: callers must never mutate
    # a signed body; mutation is detected by verify.
    return {"body": body, "signature": private_key.sign(_message(domain, body)).hex()}


def verify(domain, signed, public_hex):
    fields(signed, {"body", "signature"})
    try:
        Ed25519PublicKey.from_public_bytes(hex_bytes(public_hex, 32)).verify(
            hex_bytes(signed["signature"], 64), _message(domain, signed["body"]))
    except InvalidSignature as exc:
        raise ValueError("invalid signature") from exc
    return signed["body"]


def make_statement(role, payload, policy, key, *, issued_tick=None, expires_tick=None):
    validate_policy(policy)
    require(role in SOURCES, "not a source role")
    epoch = policy["context"]["epoch"]
    issue = epoch if issued_tick is None else issued_tick
    expiry = epoch+policy["max_age_ticks"] if expires_tick is None else expires_tick
    body = {"role":role, "policy":digest(policy), "scope":digest(policy["context"]),
            "issued_tick":issue, "expires_tick":expiry, "payload":payload}
    return sign("source", body, key)


def verify_statement(role, statement, policy):
    require(role in SOURCES, "not a source role")
    body = verify("source", statement, policy["keys"][role])
    fields(body, {"role", "policy", "scope", "issued_tick", "expires_tick", "payload"})
    require(body["role"] == role and body["policy"] == digest(policy) and
            body["scope"] == digest(policy["context"]), "source role/policy/scope mismatch")
    epoch = policy["context"]["epoch"]
    now = policy["evaluation_tick"]
    issue = integer(body["issued_tick"], epoch, now)
    expiry = integer(body["expires_tick"], issue, 10**9)
    require(now <= expiry <= epoch+policy["max_age_ticks"], "expired or overlong statement")
    payload = body["payload"]
    require(type(payload) is dict and "context" in payload, "invalid source payload")
    validate_context(policy["context"], payload["context"])
    return payload
