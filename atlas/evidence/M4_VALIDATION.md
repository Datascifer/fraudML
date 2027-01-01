# M4 measured development QA

2027-01-01 ET. Python 3.12.16, cryptography 50.0.0. 73 tests passed (20 M4 + 53 prior); independent RFC 8032 vector, signed payload alteration, wrong key/role, shared key policy, stale/future/overlong/bool ticks, scope, absence/outage, cap/identity/record mismatches, one-sided bounded/open coverage, collusion, replay and witness governance tested. The receipt replay recomputes the exact evidence evaluation using the same implementation (separate oracle truth is used for QA, not a separately authored reconciliation implementation); no proprietary financial inputs or actual institutional keys.

| Measure | 64-seed persisted bundle | 512-seed stress sweep |
|---|---:|---:|
| Independent seed clusters | 64 | 512 |
| Unique modeled ledgers | 256 | 2,048 |
| Matched views | 768 | 6,144 |
| Receipts signed, verified and replayed | 768 | 6,144 |
| Canonical signed receipt bytes (min–max, excluding source payloads) | 1,016–1,312 | 1,016–1,312 |
| Missing-source views abstaining on all four claims | 256 | 2,048 |
| False directional verdicts, trusted/missing (all four) | 0 | 0 |
| Corrupt views with detected reconciliation conflicts | 140 | 1,128 |
| Trusted views with detected reconciliation conflicts | 83 | 694 |
| Corrupt reserve false favorable, post-admission arithmetic alone | 55 | 492 |
| Corrupt reserve false favorable, after gate | 3 | 20 |
| Corrupt reserve insufficient, after gate | 247 | 1,960 |

Same development roots and overlapping sweep as M3; counts not independent samples; no pilot/confirmatory data. All source regimes signed with the same role keys, including corrupt sources. Source authenticity against configured keys is distinct from semantic truth. No hiding/zero-knowledge proof, latency benchmark or H1 calculation. The two reports record state, conflicts, reason counts, receipt size and false-direction labels by regime, reserve stratum, corruption mode, and post-admission arithmetic. Conflict counts are overlapping record-level differences and unique cases as labeled, not counts of fraudulent institutions. The source regime label is used only after receipt generation to assess oracle truth.

## Reserve coverage, 512-seed engineering comparison

| Regime or stage | Favorable | Adverse | Insufficient | False favorable |
|---|---:|---:|---:|---:|
| Trusted arithmetic only | 827 | 504 | 717 | 0 |
| Trusted gated | 228 | 105 | 1,715 | 0 |
| Missing gated | 0 | 0 | 2,048 | 0 |
| Corrupt arithmetic only | 1,700 | 205 | 143 | 492 |
| Corrupt gated | 76 | 12 | 1,960 | 20 |

Corrupt reserve false favorable declined 492 to 20, but the same gate reduces trusted directional coverage from 1,331/2,048 to 333/2,048 (all strata, including malicious issuer reports). On the 512 trusted clean-control views, 227 favorable, 104 adverse, 181 insufficient (331/512 directional). Do not equate all-strata coverage decline with clean-control coverage or admission accuracy. This is a protective but conservative gate: many adverse or favorable independent-source arithmetic signals are withheld because the issuer is invalid or disagrees. Escalation must preserve those conditional signals for investigation, not discard them. No confirmatory: neither the post-admission arithmetic comparator nor M4 is B2/B3, which requires genuinely proof-backed matched configurations and a prespecified unsupported/materiality label plus coverage gate.

The remaining 20 false favorable reserve classifications under corrupt admission include 13 among 42 deliberately aligned issuer/registry omissions, and 7 among concealed encumbrance corruptions. Signed issuer and source assertions can both be structurally valid and agree while false. This is the critical observed limitation: 20 of 76 favorable corrupt verdicts are economically false in this synthetic stress design; the number unsupported under the common external reference has not been classified yet. No false adverse in the one-sided corruption design; not a guarantee under other corruption modes.

## Review and modifications

- Implement actual Ed25519 signatures, pinned separate role keys, context and policy hash/time binding; no key accepted from source records. Public deterministic test keys cannot establish actual authenticity.
- Strict issuer and independent schema/record checks using M3, then deterministic matching. Known IDs must appear; complete population demands exact set equality; compare all observable fields and independently listed caps. Do not infer unknown balances from issuer reports. Reconcile available pairs even with other outage; any unresolved conflict freezes all final states. Directional gates require valid source coverage; arithmetic exposed separately.
- Signed receipt carries decision and verification commitments, no raw amounts or IDs; real independent computation requires source statements and trusted policy. Tests demonstrate a valid signature over an incorrect hash is rejected by recomputation.
- Signed local linear event chain tests authorized challenge, suspension, new evidence and review for supersession, replay and rollback/split-view detection against an independently retained checkpoint. Local reference only; no durable network witness or global historical policy transition. No financial execution.
- Exact integer canonical profile, not RFC 8785. Standard signature implementation, known test vector and domain separation; no novel cryptography. M5 prove finite reserve arithmetic over commitments; M6 still needs exhaustive review, source authority/support criteria, holdout root material, weights, statistical power and coverage noninferiority plan.

M4 complete **within its synthetic source, fixed-snapshot and local governance reference scope**. No proof that independent claims are true or source populations complete; no regulatory certificate, real collateral verification, live authorization or distributed witness guarantee.
