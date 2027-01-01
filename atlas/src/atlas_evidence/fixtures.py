"""Public deterministic development signing fixture. NEVER use these keys for actual security."""
import hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from atlas_bench.model import canonical
from .signing import ROLES, GATE, ENCODING, make_statement


def keys_for_development():
    return {role:Ed25519PrivateKey.from_private_bytes(hashlib.sha256(
        canonical(["ATLAS-PUBLIC-DEVELOPMENT-KEY-NEVER-PRODUCTION",role])).digest()) for role in ROLES}


def fixture_policy(context, keys):
    return {"gate":GATE,"encoding":ENCODING,"context":context,"evaluation_tick":102,
            "max_age_ticks":5,"keys":{r:k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
                                     for r,k in keys.items()}}


def sign_public(public, keys):
    # Same source keys/policy for all regimes. The corruption/ground truth
    # label is not available to this function; corrupt payloads sign normally.
    policy = fixture_policy(public["expected_context"],keys)
    statements = {r:make_statement(r,p,policy,keys[r]) for r,p in
                  [("issuer",public["issuer"]),("custody",public["independent"]["custody"]),
                   ("registry",public["independent"]["registry"])]}
    return statements, policy
