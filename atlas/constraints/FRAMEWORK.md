# M3 — exact financial constraint engine v0.1

Development research only. The four arithmetic predicates are **conditional** on explicitly admitted source premises, not a proof of source authenticity or a financial decision. M4 owns evidence reconciliation, authorization gates, escalations and receipts; M5 owns cryptographic verification.

## Scope and source facts

- IFRS Foundation, *Conceptual Framework for Financial Reporting*, section 4.63 (2021 edition), defines equity as the residual after liabilities are deducted from assets. This motivates the book-equity identity, not an assertion that this synthetic model conforms to IFRS recognition, measurement or reporting rules. [Official text](https://www.ifrs.org/content/dam/ifrs/publications/pdf-standards/english/2021/issued/part-a/conceptual-framework-for-financial-reporting.pdf#page=37).
- Basel Committee, [Basel Framework LCR20](https://www.bis.org/committees/bcbs/basel-framework/standard/lcr/20/inforce/2019-12-15/published/2022-12-08), §§20.1–20.4: the LCR is based on high-quality liquid assets and specified stressed net cash outflows over 30 days. ATLAS instead models a simplified qualified asset stock and gross contractual amounts payable by a day. It is **not** the LCR, capital adequacy, an IFRS balance sheet, a regulatory test, or a determination of legal insolvency.
- BIS Innovation Hub and Bank of England, [Project Pyxtrial (2024)](https://www.bis.org/publications/project-pyxtrial-monitoring-backing-stablecoins), already examine stablecoin backing via asset/liability collection and analytics. Dagher, Bünz, Bonneau, Clark and Boneh, [Provisions (2015)](https://eprint.iacr.org/2015/1008.pdf), demonstrate private proofs of exchange solvency. Neither reserve comparisons nor privacy-preserving financial proofs are novel claims of ATLAS. M0's conditional research gap remains provisional: measure the additional contribution and limitations of reconciled obligation evidence versus equally proof-checked self-report in a controlled comparison. No exhaustive search conclusion or test of H1 is made here.

Sources inspected 2026-12-31 ET; use the specific paragraphs and editions above. The bound argument below is derived directly, not attributed as a claimed novel theorem.

## Fixed-point state

The M2 policy is an illustrative USD-cent, one-entity, epoch-100, 30-day snapshot. Let asset i have nonnegative book cents b_i, encumbered cents e_i in [0,b_i], haircut h_i in [0,10000] basis points, eligibility z_i in {0,1}, and availability day tau_i. Liability j has nonnegative amount l_j and due day d_j. Redemptions are due at day zero; other contractual amounts use their stated day. IDs are unique within their populations; disjoint across asset/liability populations. Economic uniqueness of different IDs, ownership, assigned encumbrance, valid caps, valuation and eligibility are **assumptions**. Separate claims of valuation or fair value are not made.

Define

- Book asset A = sum_i b_i; total in-scope liabilities L = sum_j l_j; book equity E = A - L (negative permitted).
- Qualified asset r_i = z_i floor((b_i-e_i)(10000-h_i)/10000); R = sum_i r_i.
- Available qualified resources Q(d) = sum_{tau_i <= d} r_i, and cumulative contractual obligations D(d) = sum_{d_j <= d} l_j.

Three stock surpluses are E, R-L, Q(30)-D(30). Zero satisfies a nonnegative threshold; no division or zero-denominator ambiguity. R <= A and Q(d) <= R for valid point values; D(d) <= L. R-L >= 0 implies E >= 0, not conversely. The liquidity predicate is not implied by either one in general. No new inflows, liability renewal, sales costs beyond haircut, asset depletion beyond cumulative due amounts, contingent facilities, runoffs, market feedback, foreign currency conversion or intraday ordering are represented. All r_i are assumed independently realizable by the stated day, without double counting or cross-restrictions. Same-day availability is treated as available before due amounts. The synthetic benchmark's closing equity is independently checked via M2 journal replay. The issuer adapter checks only the snapshot identity and supplied ranges, not the underlying journal or completeness.

## Bounds and classification

For X representing A, R, or Q(d), let X be in [Xlo, Xhi]. For corresponding Y representing L or D(d), let Y be in [Ylo, Yhi]. Lower bounds are nonnegative integer cents, upper bounds integer or +infinity. An open or unadmitted asset population gives an unbounded upper; the sum of valid admitted asset records gives a lower. No unknown asset value is silently made available.

Let registry J be the listed liability IDs, O a subset with observed amounts, and C_j the valid upper cap for each listed contract. The admitted observations are exact given source premises. Set Llo = sum_{j in O} l_j. When the registry asserts complete population **and that assertion is admitted as true**, Lhi = Llo + sum over j in J minus O of C_j. Otherwise Lhi = +infinity; known caps cannot bound unlisted obligations. The known listed-but-unobserved cap total is included as a diagnostic even when the global upper is unbounded. Missing registry gives [0,+infinity], not [0,0]. The due-date lower Dlo(d) sums observed amounts with due day <= d. Missing listed dates may all be due immediately or after the horizon; Dhi(d) = Dlo(d) + sum of missing caps for a complete registry, otherwise +infinity. Zero balance or zero cap is allowed. When admitted sources have invalid types, duplicates, inconsistent context or amounts above caps, the input is rejected; there is no arithmetic authorization. Unadmitted sources contribute no records. An unavailable source may not claim completeness or include observations.

**Enclosure lemma.** For any admissible (X,Y), Xlo <= X <= Xhi and Ylo <= Y <= Yhi imply S = X-Y satisfies Slo = Xlo - Yhi <= S <= Xhi - Ylo = Shi. Interpret a missing upper as infinity; Slo may be -infinity and Shi may be +infinity. Therefore:

- FAVORABLE iff Slo >= 0;
- ADVERSE iff Shi < 0;
- INSUFFICIENT otherwise.

Proof follows by subtracting the appropriate extremal inequalities; if both finite endpoint pairs are attainable independently, the enclosure is exact and these verdicts are the strongest sign decisions possible from the rectangular intervals. With correlated or coupled quantities the enclosure remains sound but may be wide; INSUFFICIENT need not mean both outcomes have feasible joint realizations. The same condition with unbounded endpoints can still determine the sign on the opposite finite side (e.g. exact X=99, Y=[100,+infinity] establishes a shortfall), but only conditional on valid lower/upper premises. M4 independently determines if the direction-specific evidence gates permit a claim. Unknown complete liability coverage cannot yield a favorable finite-resource verdict, but may not preclude an adverse verdict if known obligations already exceed a justified upper resource bound. Interval refinement that contains the true state cannot reverse a previously definite sign conclusion. None/null is used for infinity, never a large sentinel, NaN or floating point.

## Cumulative day-prefix liquidity (new secondary predicate)

The terminal test can miss a day-0 funding gap subsequently offset by late asset availability. For d in {0,...,30}, require Q(d)-D(d) >= 0. Resources and demands are cumulative, so this tracks whether each due-day prefix can be funded without future resources (subject to the simplified realizability assumptions). FAVORABLE if every prefix's lower surplus is nonnegative; ADVERSE if any prefix's upper surplus is negative; otherwise INSUFFICIENT. These sufficient conditions are sound by the enclosure lemma applied to each day and universal/existential quantification. The adverse rule may be conservative when multiple uncertain dates are jointly constrained; no claim of full temporal feasibility optimization. At complete point-valued evidence the predicate is exact for the stylized daily schedule. This is a pre-pilot secondary engineering predicate and does not replace primary RQ1 reserve coverage, change the primary hypothesis or add a confirmatory outcome.

## Arithmetic domain and future circuit

In this implementation at most 10,000 submitted asset and 10,000 submitted liability/registry records (an open population may be larger), each amount/cap <= 10^15 cents, haircut <= 10,000 and day <= 3650. Integer-only inputs; bools are not ints for validation. Finite aggregate magnitude <= 10^19 cents, so signed surplus fits 65 signed bits; product (b-e)(10000-h) <= 10^19, which fits 64 unsigned bits. These are checked input/aggregate domain bounds, not regulatory limits. Python uses unbounded integers; no unchecked fixed-width intermediates, signed wrap, floating point or ratios. Circuit implementation must range-check all values and sums, verify q*10000 + remainder = product and 0 <= remainder < 10000, prove comparisons and ensure circuit field size/gadget ranges exclude wraparound; signed encodings and validity flags for unbounded values require explicit constraints. A finite field size alone does not establish integer semantics. JSON numbers are exact only with an arbitrary-precision-aware consumer; do not parse these values into binary64 JavaScript numbers. M5 should initially target the finite reserve predicate, not all predicates or source authentication inside the circuit.

## Interface and boundaries

`atlas_constraints.engine.compare` is pure interval arithmetic; `evaluate_evidence(independent, expected_context, admission=Admission(...))` computes bounds using only registry/custodian observations, validates shape, scope, IDs and range, and ignores all data of an unadmitted source. The caller provides the expected scope and explicit independent admissions; neither source names nor declared completeness authenticate evidence. In QA the M2 expected context is used as a fixture anchor, not externally signed. `evaluate_issuer` provides a self-reported point-arithmetic comparator without taking an issuer row as independent evidence. Both return `authorization=NOT_EVALUATED_M4`; favorable/adverse are conditional arithmetic states only. No actual credentials, signatures, proof verification or decision gating implemented. A corrupted record can be structurally valid. Admitting corrupted sources deliberately in QA tests the dependency, not M4 attack detection.

Example from `atlas/` with the M2 public fixture:
```sh
python -c 'import json; p=json.loads(open("benchmark/example/inputs.jsonl").readline()); json.dump(p,open("/tmp/atlas-case.json","w")); json.dump(p["expected_context"],open("/tmp/atlas-context.json","w"))'
PYTHONPATH=src python -m atlas_constraints evaluate --input /tmp/atlas-case.json --expected-context /tmp/atlas-context.json --assume-custody --assume-registry
PYTHONPATH=src python -m atlas_constraints evaluate --input /tmp/atlas-case.json --expected-context /tmp/atlas-context.json
PYTHONPATH=src python -m atlas_constraints qa --bundle /outside/repo/atlas-dev
PYTHONPATH=src python -m atlas_constraints qa --seeds 512
python -m unittest discover -s tests -v
```
(The extraction above is a synthetic example, not an authentication mechanism. Do not use temporary publicly readable paths for private financial records.) CLI rejects duplicate JSON keys/nonfinite constants and malformed admitted data. No network or third-party data required. Market sidecar remains noncommercial and separate.

## Threat model and non-identifiability

Two possible states may have identical submitted observations: in one assets 100, observed debts 90, no hidden debts; in another assets 100, observed debts 90, hidden debts 20. An engine given identical evidence cannot distinguish them, although the true reserve predicates differ. This includes colluding issuer/registry omission. Exact arithmetic and later correct proofs do not repair false assumptions. M4 must separate arithmetic from source admission and support decisions, including conflict and uncertainty handling; unresolved duplicate economic IDs, false issuer/authority declarations, missing source coverage and asset encumbrance may remain fundamentally unidentifiable. No zero error promise for corrupted sources.
