# ATLAS-Bench: Evidence-conditioned financial constraint verification
**Companion methods/benchmark manuscript draft, 2027-01-01; no confirmatory findings**

## Abstract and contribution
We describe a procedural single-currency ledger benchmark with known financial truth and matched trusted, missing and corrupted evidence views. Exact interval computations separate equity, reserve and liquidity constraints. A signed reconciliation gate checks independently supplied populations and fields and preserves uncertainty. A restricted Ristretto255 proof checks signs of committed attested aggregates. In the 512-cluster development sweep the gate reduced corrupted false favorable reserve signs 492 to 20, but a disjoint 32-cluster pilot showed clean coverage 6/32 versus 32/32 self-report. This precludes a passing coverage claim and motivates redesign before confirmatory testing.

## Methods and material
Use [M2 data card](../benchmark/DATA_CARD.md), [M3 framework](../constraints/FRAMEWORK.md), [M4 specification](../evidence/RECONCILIATION.md), [M5 proof](../experiments/M5_PROOF.md) and [protocol](../research/PROTOCOL.md). Source regimes share truth and issuer perturbation per seed; public keys sign all cases including corrupt. Full record linkage not proved, only aggregate sign under signed adapter mapping. Evaluate exact reserve bounds and four claim types; no proof of issuer financial truth.

## Results
M2 64 clusters/768 persisted views; stress 512 clusters/6,144 views; M3 trusted/missing zero false directional signs. M4 retained 20 corrupt false favorable reserve signs, including 13 aligned omissions and 7 concealed encumbrances. Development proof comparison 85 accepted; pilot 81 accepted, self-report false favorable 5 vs reconciled 1; clean coverage deficit 81.25 pp. Report abstentions, exact test metrics, conditional support and limitations rather than H1. See [M6–M7 design review](../experiments/M6_M7_DESIGN_REVIEW.md).

## Limitations and next work
Benchmarks are stylized, not independent institutional statements. Signed colluding sources cannot be distinguished from honest incomplete-looking inputs; proof correctness does not establish economic validity. Complete prior-art review, source-linked witness constraints, prespecified independent support label and coverage design before frozen tests. No definitive novelty, privacy against all metadata leakage, external validation or production certification.
