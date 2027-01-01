# R1 independent common support reference — development draft v0.1

**Status: implemented and tested on existing development fixtures only; independent review and freeze pending.** This is an *ex-post oracle-assisted evaluation*, not a verifier, evidence admission algorithm or proof. Do not import it from an operational path. It deliberately has greater information than any evaluated method.

## Target and decision rules

Scope is eligible reserves vs included contractual obligations at the fixed synthetic context, not equity, legal insolvency, or liquidity. All values are integer USD cents. For an eligible asset with book value B, encumbrance E and haircut h basis points, compute floor((B-E)(10000-h)/10000); ineligible assets contribute zero. The independent reference uses rational arithmetic, not the constraint engine. Truth sign is favorable iff total reserve >= total liabilities. Exact equality is favorable and a one-cent deficit adverse; no practical materiality threshold is registered.

Adjudicate custody and contract registry against the ex-post synthetic truth separately: role, availability, context, unique identifiers, exact record fidelity, exact authorized caps and complete roster declaration. Exclude the whole role when any of these conditions fails. A source with an honest incomplete roster can contribute only a lower bound. A faithfully reported complete custody roster yields exact reserve; otherwise upper reserve is unbounded. A faithful complete liability roster yields lower liability from observed balances and upper liability from observed balances plus authorized contractual caps of unobserved entries. Without a complete roster, liability upper is unbounded. A missing/excluded source contributes [0,+infinity]. This assumes nonnegative balances and the synthetic roster/cap model. Truth checks exclude a faulty role; they never insert unobserved oracle amounts. This conservative choice is **not** an inference from signatures, nor the only possible reference policy.

For intervals R=[rlo,rhi], L=[llo,lhi]: favorable iff rlo >= finite lhi; adverse iff finite rhi < llo; otherwise insufficient. Given R,L contain truth, both directional rules are sound by inequalities. Finite endpoints are not necessary for every sign: lower reserve can prove favorable when liability upper finite; lower liability can prove adverse when reserve upper finite. An issuer assertion, proof, method identity or output cannot change the common reference. Changing independent evidence may change it. Collusion and identical submitted views remain indistinguishable to live evaluators; the oracle comparison assumes controlled known truth, not real-world source omniscience.

For any candidate directional verdict: economic false means sign disagrees with truth; unsupported means verdict differs from common support (including insufficient); composite is union, not sum. Abstention is separate, appropriate when common support is insufficient. Compare matched decision coverage and all-regime risks; do not tune coverage against pilot/holdout. Directional mistakes are a subset of unsupported under this reference by construction, not empirical discovery. Proof correctness remains a separate endpoint; this module does not authenticate signatures or verify a proof.

## Development QA

Run from root:

    PYTHONPATH=atlas/src python -m atlas_assurance.reference
    python -m unittest discover -s atlas/tests -p test_assurance_reference.py -v

See R1_DEVELOPMENT_QA.json for reproducible counts. 64 known development seeds x 4 strata x 3 matched evidence regimes = 768 views of 256 ledgers. All three regimes share 152 favorable and 104 adverse truth signs. Trusted: 90 favorable, 67 adverse, 99 insufficient. Missing and corrupt: each 256 insufficient. Custody/registry admissibility respectively 256/256 trusted, 256/0 missing, 179/77 corrupt. Reference directional errors zero by construction/checked invariant. 157/768 (20.44%) reference directional coverage; within trusted 157/256 (61.33%). These outcomes describe the reference under the chosen generator/design, not the decision accuracy of ATLAS or evidence defect prevalence. No new pilot or holdout, no method comparison, no formal generalization to real networks.

## Open R1 criteria

- Independently review role exclusion, scope completeness assumptions and common labels; consider partial salvage policy and explicit disagreement/indistinguishability stress fixtures; no real-world truth access assumed.
- Broaden to liquidity/prefix and network uncertainty only with distinct claim-specific reference. Define realistic materiality and scoring with independent input.
- Preserve old study files and disjoint pilot; freeze prospective rules only after R0 full-text adjudication and external review.
- Existing deterministic development generator and source hashes are not secrecy or authentication. Module expects validated synthetic truth, does not constitute schema/adversarial security validation.
