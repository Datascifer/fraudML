# M3 closure — measured development QA

Date 2026-12-31 ET. Standard-library Python 3.12.16. M2 published artifacts and generator only; no Coin Metrics data, actual institutional ledger, paid service, real proof, issuer/custodian authentication, production deployment or confirmatory evaluation. Scope: exact conditional arithmetic, explicit source admission premises, independent exact reference checks, time-prefix liquidity, and fail-closed structural input rejection.

## Results

| Measure | 64-seed persisted M2 bundle | 512-seed development stress sweep |
|---|---:|---:|
| Independent root seed clusters | 64 | 512 |
| Unique ledger truths | 256 | 2,048 |
| Matched case views | 768 | 6,144 |
| Trusted / missing / deliberately corrupt views | 256 / 256 / 256 | 2,048 / 2,048 / 2,048 |
| Trusted complete / bounded partial registry | 112 / 144 | 966 / 1,082 |
| Independent endpoint reference and oracle-checked case views | 768 | 6,144 |
| Trusted/missing cases with any predicate outside its reference bounds | 0 | 0 |
| Trusted/missing cases with any false favorable or false adverse arithmetic verdict | 0 | 0 |
| Missing-registry views, all four predicates insufficient | 256 | 2,048 |
| Both sources not admitted, all predicates insufficient | 768 | 6,144 |
| Terminal liquidity favorable unique reference truths | 209 | 1,647 |
| Day-prefix liquidity favorable unique reference truths | 101 | 829 |
| Terminal favorable yet earlier shortfall (unique truths) | 108 | 818 |
| Corrupt views with false favorable conditional reserve verdict | 55 | 492 |
| Corrupt views with actual reserve resources and/or obligations outside computed bounds | 241 | 1,959 |

Counts of errors by predicate below use individual paired views, not independent financial institutions. The 512-seed sweep includes the 64-seed development bundle; **do not add them**, use as separate validation views, or interpret as independent tests. No pilot or sealed holdout. The stress sweep is a procedural test of the engine, not hypothesis testing.

### Trusted conditional arithmetic (64-seed persisted bundle)

| Predicate | FAVORABLE | ADVERSE | INSUFFICIENT |
|---|---:|---:|---:|
| Book equity | 247 | 4 | 5 |
| Qualified reserve / obligations | 90 | 67 | 99 |
| Day-30 cumulative liquidity | 194 | 38 | 24 |
| All day-prefix liquidity | 67 | 136 | 53 |

Each row totals 256. Fully observed trusted inputs (112) returned the exact truth-sign classification on all four predicates. The 144 bounded partial inputs can legitimately abstain. The missing-source fixture retains custody but no independent liabilities or nonzero lower obligation bound; all four states abstain. An open liability registry with a positive verified lower bound can still imply a conditional adverse verdict as documented in FRAMEWORK.md; this needs M4's independent claim-specific admission gates.

### Corrupted-source stress, deliberately admitted

| Predicate | False favorable, 64-seed/256 corrupt | False favorable, 512-seed/2,048 corrupt |
|---|---:|---:|
| Book equity | 3 | 16 |
| Qualified reserves | 55 | 492 |
| Day-30 liquidity | 18 | 178 |
| All day-prefix liquidity | 30 | 247 |

No false adverse values on this deliberately one-sided corruption design. This does not establish resistance to other corruptions. All source regimes use the same explicit admissions in the arithmetic run; corrupt labels are used only in post-computation QA, not to decide which source to trust. Structurally plausible but false inputs can cause false favorable signs, even when exact arithmetic passes. These counts demonstrate sensitivity to violated premises; they **are not** false assurance rates for B2 or B3 (no M4 admission/reconciliation, evidence support label, proof gates or controlled hypothesis comparison). Overstated or understated values can put actual amounts outside intervals without changing the classification. All results are deterministic for the development generator.

## Independent checks and review corrections

- Exhaustive finite rectangle sign/endpoint enumeration (441 interval pairs); exhaustive nested finite bound refinement within a small domain; rational valuation against floors, monotonic haircut and encumbrance, per-holding floor rather than pooling; maximum checked aggregate 10^19 cents, negative book equity and exact zero/penny thresholds.
- Unknown contractual maturity bound checked against enumeration of possible balances and representative days; inclusive day-30 cutoff versus day 31. Day-zero withdrawals and delayed resources required the new prefix predicate, which detected known earlier shortfalls despite favorable terminal balances. This is simplified cumulative gross contractual liquidity, not the Basel LCR or full cash-flow feasibility model.
- Explicit source admission with no default in the Python evidence API; CLI defaults to admitting neither. Schema/type/range/context/ID checks reject bad amounts, duplicate economic IDs, missing cap keys, unavailable-source contradictions, stale/wrong scope, duplicate JSON keys and nonfinite constants. Registry ID/name does not authenticate it; invalid admitted input raises, CLI exits nonzero. No final authorization is emitted.
- Independent M2 journal replay and Fraction reference on truth; separate rational reference for every evidence endpoint and state on all regimes, including deliberate corruptions. On all trusted/missing rows, true resources, obligations and surplus are enclosed for all three stocks and all 31 daily prefixes; complete trusted signs are exact.
- Missing evidence is unbounded rather than zero. One-sided infinity does not suppress a sound opposite-sided sign inference. The conditional arithmetic engine takes only independent observations and a caller scope; no oracle or issuer access in this path. QA subsequently checks oracle truths. Self-report adapter verifies arithmetic and ranges, but cannot infer omitted obligations. M4 must handle disagreements, actual source admission, and required positive/negative evidence gates. It must not use QA regime labels.
- User's original paper distinguishes verification from semantic validity. M3 narrows its claims to explicit conditional arithmetic, with an indistinguishable hidden-liability counterexample. Sources: IFRS Conceptual Framework §4.63, Basel LCR20, BIS Pyxtrial, Provisions; see FRAMEWORK.md. The candidate research gap remains provisional pending complete M0 screening/review.

Repository tests: 53 passed (23 M3 tests plus 30 prior). Both measured reports are provided as JSON; run the CLI documented in FRAMEWORK.md. No actual source data or full development ledger payload is required/added. The code, reference and deterministic reports are committed; assertions are not presented as cryptographic proofs, calibration or real-world prevalence.

## Closure and next steps

M3 is complete **within the declared single-currency, fixed-snapshot arithmetic scope**. M4 must separately implement evidence reconciliation and source policy gates, record conflict and completeness support, challenge/invalidation and epoch binding, use only public available evidence, and keep conditional states separate from final authorization. M5 finite reserve proof design must size bounded arithmetic with field-wrap prevention. Prior to M6, complete M0 full text review, define real-vs-assumed sources, independent root material, primary support/materiality rule, regime weighting, coverage margin and pilot sample plan. None is claimed complete here.
