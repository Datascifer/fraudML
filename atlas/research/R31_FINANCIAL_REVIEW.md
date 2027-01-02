# R3.1b — Financial and mathematical internal review (2027-01-01 ET)

## Claim and model boundaries

Reserve coverage is a scoped eligible, haircut-adjusted, unencumbered resource comparison against modeled obligations at an epoch; it is not balance-sheet equity, legal solvency, resolution viability, regulatory capital, liquidity coverage or payment timing. Equality is favorable under the encoded exact-cent predicate; materiality is not calibrated. Distinguish stock coverage from terminal/prefix cash-flow constraints. No external attestor proves the institution's complete liabilities or the enforceability, priority, valuation and availability of assets. Contract ceilings are truthful by synthetic construction in the honest scenario; a signature cannot establish a universally valid ceiling. Rejecting contradictions is necessary but insufficient to establish truth.

For known fixed nominal liability matrix W, positive outside obligations o, nonnegative external resources x, p is the modeled greatest clearing payment vector with proportional limited-liability payments. Positive outside debts ensure the transpose internal-payment matrix has maximum column sum below one, establishing contraction for the fixed system, not for all financial networks. Outside shortfall S=sum(o)-outside_paid lies between max(0,sum(o)-sum(x)) and sum(o): summed node budget inequalities cancel internal payments, so outside_paid <= sum(x); nonnegative outside payments imply upper bound. Use exact rational arithmetic and consistent units; payment timing, seniority, default costs, rehypothecation, netting, currencies, fire-sales and endogenous market dynamics are not modeled. R5 finite topology lattice is not the continuous feasible set, and an upper envelope is not a forecast. R5.10 counterworlds and R5.12 authorized exact-witness tests are development evidence, not independent economic validation.

## Reference-policy sensitivity: executed

R1 whole-role reference excludes an entire role on a corrupt record. This may penalize methods that correctly salvage good observed rows. Add a separate retrospective partial reference, never a deployment method. Source context, availability, role and boolean completeness must match. Invalid/duplicate identifiers exclude that role. Truthful custody rows contribute only their observed eligible amounts to a lower bound; an upper requires declared complete, exactly truthful population. Truthful registry observations count only when their observed cap entry exactly matches the oracle's contract cap. If the submitted cap inventory is complete and all caps match, add the **submitted caps**, not hidden amounts, for unresolved observations. Otherwise upper remains unknown. Missing rows are not reconstructed from truth. The original reference remains primary in prior analyses. The partial version relies on an oracle to adjudicate truthful rows and complete cap population, unrealistic as an operational verifier; its admissibility flags mean some row-level evidence is usable, not that an entire source is certified.

For every case enforce interval nesting and truth enclosure: lower_whole <= lower_partial <= truth <= upper_partial <= upper_whole (unknown upper interpreted as infinity). Accordingly, if whole reference supports a direction, partial reference must support it too; fixed-output economic-error counts are invariant, unsupported output counts cannot increase. Predictions are produced before either label is computed; same 64 exposed clusters, four strata and three regimes, 768 matched views, no fresh root. Results reproduced by:
```sh
cd atlas
PYTHONPATH=src python -m atlas_assurance.r31_review
```

| Method | Directional / 768 | Economic errors (both) | Unsupported whole | Unsupported partial | Supported whole -> partial |
|---|---:|---:|---:|---:|---:|
| Signed issuer | 450 | 63 | 371 | 346 | 79 -> 104 |
| Signed independent | 392 | 55 | 235 | 188 | 157 -> 204 |
| Signed reconciled | 49 | 3 | 9 | 6 | 40 -> 43 |

Trusted reference supports 157/256, missing 0/256, both unchanged; corrupt intervals changed 256/256 and directional support rises 0 -> 47/256 (25 adverse, 22 favorable). Total support 157 -> 204. This does not change economic truth, and does not establish independent source fidelity or show superiority at matched coverage. The reference-policy dependence itself is a material result: under a less exclusionary reference the independent comparator retains much more supported coverage than reconciliation. The whole reference and partial sensitivity share the same oracle, not external adjudicators. All counts are observations under an artificial design, not population rates.

## Review gate

Independent accounting/financial risk specialist must adjudicate eligibility, encumbrance, liabilities and cap attainability, bounds, threshold/materiality, completeness and missingness. Mathematical reviewer must check monotonicity assumptions, exact-witness uniqueness, graph failure-cover condition, identification and topology coverage, and whether both reference policies are sufficiently defensible. Do not select the reference or alter operational gating on this viewed result. Require prospective prespecification and separately reported sensitivity.
