# M2 closure — measured development QA

Completed 2026-12-31 ET, Python 3.12.16. Scope: synthetic benchmark, independent procedural oracle, data card, example, reproducibility and noncommercial optional market blend. No actual financial decisions, proof-generation experiments, pilot or confirmatory trials.

| Metric | Measured result |
|---|---:|
| Development source seed clusters | 64 |
| Stratum-specific unique ledger truths | 256 |
| Matched case views | 768 |
| Unique double-entry journal entries | 1,536 |
| Unique debit/credit posting lines | 6,400 |
| Unique asset / obligation records | 1,536 / 2,048 |
| Primary stratum counts | 192 each |
| Evidence regime counts | 256 each |
| Trusted complete / bounded partial | 112 / 144 |
| Missing registry / corrupt sources | 256 / 256 |
| Intentional shared issuer/source omissions | 5 |
| Reference economic coverage favorable / adverse | 152 / 104 unique ledgers |
| Positive book equity with reserve shortfall | 96 unique ledgers |
| Exact boundary / one cent above / one cent below | 51 / 54 / 48 unique ledgers |
| Development semantic stress sweep | 512 seeds, 6,144 case views, all validated |
| Unit tests | 30 passed, including 7 preserved M1 tests |
| Full 64-seed generation repeated | All 4 artifact files byte-identical |
| Market blend (separate, noncommercial) | 4,061 observed + 8,122 synthetic = 12,183 rows |
| Market blend repeat | Byte-identical output, exact rational validation |
| Source hash/byte length verification | Pass |

Development manifest and structural report: `development-64-manifest.json`, `development-64-validation.json`. Full files generated locally: 4,658,922 bytes inputs and 7,394,055 bytes oracle. The example is 12 cases (one seed); it is intentionally development-only. The 512-seed sweep includes the original 64 seeds; it is a stress run, not a separate holdout or independent empirical sample.

## Review changes during M2

- Replaced a potentially ambiguous "issuer-aligned" label with actual shared omission: only a corrupted registry that hides a liability the issuer also omits receives the collusion annotation. Other omissions are independent failures. Validation rejects a false shared-omission label.
- Added independent Fraction arithmetic, strict journal replay, event-role validation, contract cap checks after every posting, per-pair identity checks, and fail-on-duplicate/digest/size/canonical-schema checks. A row altered and even rehashed in the manifest is rejected by semantic checks if its reference arithmetic is incorrect. Integrity hashes are not cryptographic proofs of underlying financial truth.
- No explicit attack labels are visible in the input schema; nested fields are validated. Seed/stratum labels stored in a separate oracle. This does NOT seal future experiments against a researcher who can regenerate development data. Stage-specific secret root material and precommitments remain M6 tasks.
- Coin Metrics license verified; user explicitly confirmed research-only intent and requested two synthetic rows per real observation. Implemented a separated optional market-context pipeline, independently checked, with research acknowledgement and a Git-checkout guard. Reacquired hashes exactly matched M1. Original data and derived market records not committed.
- No external calibration of the primary synthetic accounting benchmark, despite preliminary M0's suggestion. Synthetic boundary scenarios intentionally oversampled, and closing assets/obligations are stylized, not population-based. Market context scenarios are also declared parametric, not empirical forecasts.
- Primary outcomes, B2/B3, evidence-policy gates, and ZK/MPC remain unimplemented or unmeasured. M3 implements the exact policy constraint/reference engine. M4 tests source reconciliation. M6 freezes materiality, seed partition plan, weighting, sample size and confirmatory evaluation. Before M6, complete outstanding full-text review and strengthen real-world scenario justification.

M2 complete for development fixtures and structural integrity within the documented scope. No conclusion about H1, risk prediction, cryptographic soundness, or actual financial solvency.
