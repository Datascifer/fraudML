# R3.2a — Capped aggregate proof profile v2 (experimental)

Date: 2027-01-01 ET. Status: internal implementation and validation only. No security certification, deployment, default migration, independent sign-off, R3 pilot, or R4 confirmation.

## Problem and scope

The v1 public proof accepts precisely a 64-bit nonnegative range and a comparison. The financial engine restricts both aggregates to a strictly smaller cap C = 10^19 cents (synthetic engineering cap, **not** a regulatory or economic limit). The R3.1 negative control demonstrated a valid v1 comparison above C. This document specifies a new opt-in profile, `atlas-ristretto-capped-range-v2`, keeping v1 code, callers, results and frozen historical packages unchanged. The v2 public verifier claims that the *committed* amounts are within the fixed numeric domain and satisfy the directional inequality. It does not prove obligations complete, amount provenance correct, financial solvency, liquidity over time, or disclosure/valuation compliance.

## Mathematical statement

Let q be the Ristretto255 group order (RFC 9496), G its base point and H the v1 domain-derived independent generator. The unknown-discrete-log relation between G and H is a commitment binding assumption; the implementation checks group encoding but cannot prove that assumption. Pedersen commitments are A = aG + rH, B = bG + sH, with fresh uniformly sampled r,s modulo q. Let L = 2^64, C = 10^19, q > 2L. Statement expected by the caller: six flat digest/context fields (scope, policy, input, mode, predicate and direction), fixed version/cap, attestor public key obtained out of band. Signed proof statement contains A,B plus version, cap and binding; no private values or blinders serialized publicly.

Prove knowledge of 64-bit nonnegative openings for five commitments:

| Commitment | Integer witness | Blind modulo q |
|---|---|---|
| A | a | r |
| B | b | s |
| A-B (favorable) / B-A-G (adverse) | a-b / b-a-1 | r-s / s-r |
| CG-A | C-a | -r |
| CG-B | C-b | -s |

Each range proof uses the existing 64-bit OR of Schnorr statements per bit, weighted by 2^i, with bit commitments summing to its target. All five commitments are derived by the verifier from the two signed commitments and fixed C, never accepted as independently supplied targets. Every witness is in [0,L-1]. Conditional on knowledge soundness and commitment binding, extracted openings imply a,b nonnegative and at most C: a+u ≡ C mod q with a,u in [0,L-1], whose sum lies in [0,2L-2] < q; hence equality over integers. Same for b. For favorable difference, a = b+d mod q, and b+d < q; hence a >= b. For adverse, b = a+d+1 mod q with a+d+1 < q; hence b > a. Conversely, any a,b in [0,C] satisfying direction has nonnegative difference and complements <= C < L and an honest witness. Tie is FAVORABLE only. Proof of the arithmetic implication is not a formal reduction proving the custom protocol secure.

## Encoding and verification profile

- Version: `atlas-ristretto-capped-range-v2`; signature domain `atlas-m5-capped-aggregate-attestation-v2` distinct from v1. Cap fixed in code and signed body, fail if engine cap changes; a changed cap requires another reviewed profile.
- Proof exactly {statement, ranges}; statement exactly {body, signature}; body exactly {version, cap_cents, binding, left, right}. Canonical hex, canonical group/scalar widths. Five ranges in fixed order; each 64 rows with point and four scalar hex strings. Uses existing canonical JSON integer encoding, not RFC 8785. Interop needs a separate encoding/vector review; JavaScript number parsing is unsafe at this cap.
- Existing range subroutine hashes the v1 primitive version, SHA-256 digest of the complete v2 signed statement, part identifier (v2:left, v2:right, v2:difference, v2:left-complement, v2:right-complement), index and bit/OR commitment points. The v2 signature domain, signed version/cap, binding and distinct part labels separate the statement and subproofs from v1; no claim of independent proof-system design.
- Verify expected binding, exact schema, fixed cap/version, canonical encodings, pinned signature key, all five ranges (including target sum); reject missing, reordered, malformed or unrelated subproofs. No verifier-selected cap from the artifact and no automatic version fallback. Valid v1 is intentionally rejected by v2 and vice versa.
- Authorized v2 reserve path: replay existing M3/M4 selection; independently recompute endpoint openings. Authorized v2 network path: existing source/ID/graph admission, exact clearing witness recomputation, signed receipt and bound threshold/ceil(loss) arithmetic; compare private openings. Receipt itself retains its existing profile and does not promise v2; select the v2 verifier explicitly. Unknown/invalid evidence still abstains or rejects, not favorable.
- Public v2 proves only the capped inequality. The caller must authenticate the expected key, policy and binding and enforce the protocol choice out of band. Private auditor sees actual rows, opening blinders and clearing witness; not a private record-to-aggregate proof. No access-control, replay-cache or actual institution authorization infrastructure added. A proof can be replayed in exactly the same expected context; freshness comes from policy/epoch checks in the authorized path, not the public range proof.
- No actual financial data, no fresh experimental root, no change in numerical evidence threshold, and no production key. Public fixture keys are intentionally insecure. Random proof blinders are not retained; reproducibility means deterministic outcomes and sizes, not identical randomized proof bytes.

## Prior art / source checks

Primary references (accessed 2027-01-01 ET, official/author sources):
1. [RFC 9496, The ristretto255 and decaf448 Groups, sec. 4](https://www.rfc-editor.org/rfc/rfc9496.html) (2023): prime-order group, canonical encoding and stated q. Supports group model; not a review of ATLAS.
2. [RFC 8032, Edwards-Curve Digital Signature Algorithm](https://www.rfc-editor.org/info/rfc8032/) (2017): Ed25519 signature primitive, not an economic attestation standard.
3. [Cramer, Damgård, Schoenmakers, Proofs of Partial Knowledge and Simplified Design of Witness Hiding Protocols](https://ir.cwi.nl/pub/1456/) (CRYPTO 1994): prior art for proof composition; author PDF abstract independently located. Does not establish this Fiat–Shamir transcript's security.
4. [Bünz et al., Bulletproofs: Short Proofs for Confidential Transactions and More](https://web.stanford.edu/~buenz/pubs/bulletproofs.pdf) (IEEE S&P 2018): efficient committed-value range proofs predate ATLAS. Abstract checked; standard range-proof design is not a novelty claim. Benchmark reviewed library alternatives before a production-oriented migration, not part of this research implementation.

## Reproduction and negative controls

From atlas directory, with established requirements and libsodium installed:
```sh
PYTHONPATH=src python -m atlas_proofs.r32_development > /tmp/r32-replay.json
cmp research/R32_PROOF_VALIDATION.json /tmp/r32-replay.json
PYTHONPATH=src python -m unittest discover -s tests -p test_r32_policy_v2.py -v
PYTHONPATH=src python -m unittest discover -s tests -v
```

Fixed cases include zero/cap equality, one-cent adverse, both extreme differences, left/right cap+1 and uint64 maximum, wrong direction, wrong signer/binding, malformed scalar/point/count, swapped/missing/substituted complements, signed cap/profile substitutions, cross-version refusal, genuine public but unlinked endpoints, prior reserve abstention, exact fractional clearing and hidden shared-fault control. Above-cap signed candidates have valid first three ranges but invalid complement range(s); verify rejection. The negative controls do not prove security in general. v1 still validates original claims; no v1 code or historical output rewritten. A 72-case scalar arithmetic boundary grid independently checks the residue/inequality equivalence for chosen endpoint/direction combinations. The mathematical interval argument covers the whole domain under its assumptions, not just the grid.

Validation JSON contains 57 expected-outcome checks (true includes expected normal-prover exceptions, false includes verifier rejection). No data keys or openings serialized. At fixed comparison 2 vs 1, canonical public JSON length: v1 65,388 bytes, v2 108,568 bytes (5 vs 3 bit-ranges; 43,180 additional bytes, about 66.0% increase). This is encoded JSON size, not compressed wire cost or production throughput. No speed/latency claim made.

## Blocking before any stronger public claim

Independent cryptographer reviews generator derivation, computational binding, random oracle/Fiat–Shamir composition, OR range knowledge soundness, no-wrap argument, point/scalar encoding, domain/key/policy binding, transcript and proof malleability, zero-knowledge leakage (including repeated commitments), entropy and side channels, malformed resource costs, downgrade and deployment version pinning. Re-run independently; review sources, vectors and implementation. The v2 cap mismatch is remediated in the prototype, **not independently verified or default-enabled**. No decision may claim population completeness or real solvency merely because a proof verifies. Prefer established, independently audited primitives/protocol implementations for any commercial system.
