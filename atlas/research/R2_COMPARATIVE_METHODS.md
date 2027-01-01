# R2 development comparative benchmark and authorized-reader proof linkage
Date: 2027-01-01 ET. Research only; R2 development implementation, not proof-system/security audit, not full private row-to-aggregate proof, not confirmatory.

## Proof boundary and implementation

M5 public proof is a signed Ristretto255 Pedersen commitment comparison with noninteractive Schnorr OR bit proofs for both committed endpoints and difference (64 bits each). The signing adapter is trusted to select and aggregate the correct signed records. The public proof verifies a direction over committed values and binds expected scope, policy, input digest, mode and predicate; it does not prove correct transformation of rows or actual source truth. The prover enforces the M3 MAX_TOTAL domain while the public range verifier proves only the broader 64-bit range. Do not claim the tighter domain is publicly enforced by the existing proof. No stronger cryptographic primitive is claimed.

R2 adds `prove_with_openings` (public proof plus separately returned private blinders; existing `prove` interface preserved) and `atlas_proofs.audit.audit_link`. An authorized recipient with the complete signed statements, expected pinned policy, selected mode, and private blinders replays signed issuer arithmetic or signed reconciliation gate, recomputes exact selected endpoints at the M3 domain, checks the original public proof against the recomputed binding, then verifies both commitment equations C_left = left*G + r*H and C_right = right*G + s*H. This makes the linkage inspectable by a recipient with all records, not a publicly verifiable private record circuit. Replay uses the existing gate, not a separately formalized or independently validated algorithm. The auditor needs authentic scope and records and does not prove that a source's coverage assertions are true. Blinders are not public and must not be logged or shipped casually; revealing them weakens hiding, and signed statements disclose record contents to the auditor. There is no secure transfer, authorization infrastructure, selective disclosure, independent auditor deployment, confidential computing, formal crypto audit, or public proof of aggregation.

The synthetic counterexample test gives a trusted signing adapter a direction-preserving but different pair of aggregates; the public proof verifies, while the authorized audit rejects the opening mismatch. Tests also reject altered blinders, noncanonical scalar, replay into a different policy/input, incorrect mode, and forged issuer signature. A valid proof of an incorrect input statement is not a proof forgery. This distinguishes statement security from aggregation linkage, not a novel vulnerability or generalized security theorem. Public fixture keys are deterministic and have no real security value.

## Comparators

All 64 public development seeds, 4 strata, 3 matched regimes = 768 views of 256 ledgers. Same records and pinned fixture keys across variants. Evaluate outputs before hidden truth enters evaluation; R1 reference labels economic error and unsupported direction post hoc. Same case and reference for each comparison. No pilot or holdout accessed.
- Unsigned issuer: same strict issuer arithmetic/schema, no signature check.
- Signed issuer: signed scope/issuer arithmetic.
- Observed-registry participation proxy 25/100: nested deterministic hash rank of signed registry-observed obligations, check issuer inclusion and exact rows; block on conflict, otherwise issuer direction (even with no participation). Unavailable registry yields no observed participation; malformed registry fails closed. Floor(percent*observed count/100) after issuer eligibility. Not actual creditor auditing, Merkle inclusion, LPOR implementation, or proof of liability completeness; correlated source failures can evade it.
- Signed independent: same M3 reserve arithmetic on authenticated independent source claims without issuer cross-reconciliation; accepts declared coverage/caps as conditional premises.
- Signed reconciled: existing M4 gate with matched records, no proof.
- Proof issuer / proof reconciled: same exact endpoints with M5 public proof as an additional gate.
- Audited proof issuer / audited proof reconciled: same proof, checked via authorized audit replay and exact commitments. Public observer cannot perform full audit without records and blinders.

Under correctly generated proofs and authentic fixture signatures, the paired public proof outputs must match their signed-only comparators, and auditable variants must match those proof variants. Integrity challenges separate from semantic evidence defects; baseline fixture has intentionally signed corrupt records and does not measure forgery prevalence. Compare both full and joint-directional subsets (explicitly post-selection) with denominators. Timings measured locally for the proof steps; audit time includes proof verification and replay, not an incremental time to add again to verification. No source signing, data generation, network/hardware transport, or full pipeline measured by these timers. Structural JSON proof bytes include commitment/signature/binding and range proof; private blinder bundle bytes exclude signed records and policy (not total audit package). Proof randomness not stored; timings nondeterministic.

## Equal-coverage sensitivity

See R2_COVERAGE_BASELINES.json. Reconciled accepts 49/768; retain exactly 49 of each broader signed comparator's directions using fixed 32 salt values and deterministic public case ID hash rank, selecting without access to labels. Compare also a simple label-blind exact rational ranking by abs(left-right)/max(1,left+right) of direction-establishing endpoints (case ID tie-break). Target chosen after observing reconciled coverage in this development corpus; not a prospectively calibrated comparator nor uncertainty score evaluation. Repeated salts not independent samples or confidence intervals. Joint-directional paired subset has different selection and does not equate all-case coverage.

| Method (all 768 views) | Directions | Economic errors | Unsupported directions | Supported directions |
|---|---:|---:|---:|---:|
| Signed issuer | 450 | 63 | 371 | 79 |
| Signed independent | 392 | 55 | 235 | 157 |
| Signed reconciled | 49 | 3 | 9 | 40 |

At global matched 49 directions, hash-thinned issuer median unsupported 40 (35–46), independent median 30 (24–37). These descriptive ranges are extrema across fixed salts. Margin-ranked issuer has 3 economic errors, 37 unsupported, 12 supported; ranked independent has 1 economic error, 31 unsupported, 18 supported; reconciled 3 economic errors, 9 unsupported, 40 supported. Reconciliation has substantially fewer unsupported directions than both controls here, **not** universally better economic-error count. R1 whole-role exclusion is conservative and oracle-assisted; coverage tradeoffs depend on this provisional definition. 719/768 abstentions for reconciled, including 117 missed supported directions (of 157). Do not claim practical viability, calibrated confidence, statistical superiority, or new proof mechanism. Risk/coverage needs prospective evaluation with separately frozen score thresholds.

## Reproduction and open gates

    PYTHONPATH=atlas/src python -m atlas_assurance.comparators --seeds 64 --timings
    PYTHONPATH=atlas/src python -m atlas_assurance.coverage_baselines
    python -m unittest discover -s atlas/tests -q

R0 source adjudication and R1 independence review remain open. R2 still needs independent code/proof review, external comparator access/replication decision, sensitivity of whole-source exclusion, leakage/privacy threat assessment and stronger prospective coverage baselines. R3 design memo only; no fresh pilot, preregistration or confirmatory root.

## Measured full comparator and proof run

R2_DEVELOPMENT_RESULTS.json contains all metrics, same underlying cases as the independently executed signed-only coverage run (all three leading count vectors exactly matched).

| Comparison path | Directional | Economic errors | Unsupported |
|---|---:|---:|---:|
| Unsigned / signed issuer / proof issuer / audited proof issuer (each) | 450 | 63 | 371 |
| Participation proxy 25% | 434 | 56 | 359 |
| Participation proxy 100% | 353 | 43 | 293 |
| Signed independent | 392 | 55 | 235 |
| Signed reconciled / proof reconciled / audited proof reconciled (each) | 49 | 3 | 9 |

Proxy checked 405 and 2,184 observed rows across eligible views respectively, not unique creditors. Clean trusted controls: signed issuer 64/64 directions, 24 unsupported but zero economic error; signed independent and reconciled each 40/64 directions, all 40 supported (24 reference-insufficient cases). For proof issuer vs reconciled, joint-directional 49/768, no disagreement in direction and both have 3 economic errors and 9 unsupported on that subset. The improvement is selection, not a different sign on jointly accepted cases. Proof versus signed-only state changes 0/768 for both modes; public proof versus auditor-linked state changes 0/768. All 450 issuer and 49 reconciled generated proofs passed both checks under honest adapter operation; no production or adversarial security claims.

| Local proof step | Issuer (n=450) median | Reconciled (n=49) median |
|---|---:|---:|
| Generate | 115.39 ms | 107.65 ms |
| Public verify | 125.06 ms | 128.47 ms |
| Authorized audit including verify and replay | 127.67 ms | 124.25 ms |
| Serialized public proof | 65,388 bytes | 65,387 bytes |

Serialized private blinder bundle 162 bytes each; full auditor package not measured. Recorded in this environment Python 3.12.16, libsodium 1.0.18, Linux x86_64, reported AMD EPYC 9V74 CPU. Shared host and concurrent test/coverage workloads; timings observational, not controlled performance comparison. Audit/verify timing variation (including audit sometimes shorter than verify) is measurement noise/context, not evidence that replay is faster. Original study proof format unchanged. No proof randomness, raw records, private openings or source data committed.
