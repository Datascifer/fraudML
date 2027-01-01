# M6 pilot and M7 engineering results — confirmatory gate HOLD

The M5 proof implementation and M6 32-cluster pilot plan (root SHA-256, selected regime, measures) were committed locally before the pilot was run; the remote commit c377245 has the same verified tree. No claim of external preregistration timestamp: remote publication happened while/after sampling. Pilot root is disclosed in the results after the run. Seed derivation uses a 256-bit root plus domain-separated hash and places every pilot ID above 2^256, disjoint from M2 development seeds 0..9999. Existing M2 development bundle validator rejects pilot unless explicitly opted in for individual cases, and confirmatory generation is not implemented. The root is for reproducibility, not a secret holdout. One view per stratum per cluster, cyclic regime assignment by index+stratum number, both modes see the same public case. Reserve predicate remains primary target. The oracle is used only after proof decisions to label economic false favorable/adverse signs. No common independent unsupported-label/materiality criterion yet frozen. Signed aggregate adapter and identical proof limited to comparison; this is **not** the originally proposed full-input proof-backed B2/B3.

## Measured exploratory development and disjoint pilot

| Mode | Development (32 already public seed clusters, 128 views) | Pilot (32 new clusters, 128 views) |
|---|---:|---:|
| Self-report favorable/adverse/insufficient | 56 / 22 / 50 | 50 / 23 / 55 |
| Reconciled favorable/adverse/insufficient | 4 / 3 / 121 | 4 / 4 / 120 |
| Economic false favorable, self-report | 11 | 5 |
| Economic false favorable, reconciled | 1 | 1 |
| Economic false adverse, each mode | 0 | 0 |
| Clean directional coverage, self-report | 32/32 | 32/32 |
| Clean directional coverage, reconciled | 6/32 | 6/32 |
| Verified directional proofs (both modes) | 85 | 81 |

Neither result is H1; the pilot is an independent-seed planning sample, not the confirmatory test. Clean controls include missing/corrupt source regimes by design; do not post hoc exclude them to pass coverage. Both sample coverage deltas are -81.25 percentage points, far outside the illustrative -10 pp noninferiority bound. Correctly abstaining on untrustworthy evidence is valuable but does not establish useful coverage relative to the baseline. In pilot, 1 of 4 reconciled favorable signs is economically false. Do not optimize retroactively on pilot and report it as verification.

## M5 measured proof workload

Timed real proof generation and verification (perf_counter wall time, no warmup or isolated CPU claim; process RSS not proof-only). Pilot self-report 73 proofs: median generation 88.95 ms, verification 97.31 ms; reconciled 8: 91.18 / 97.43 ms. Across pilot and development, canonical proof envelopes about 65.4 KB, 166 proofs accepted, with randomized commitments. Pilot process maximum RSS 21,888 KiB (all Python process, not per-proof allocation). Raw timing/size distributions summarized in JSON; mode timing not a statistically controlled overhead comparison because counts and states differ. Invalid witness, out-of-range, tamper, noncanonical scalar/point, changed scope and signer, and mismatched range proof tested. Full committed financial-row mapping remains deferred (trusted adapter). The verifier receives public bindings and signed aggregate commitments, no openings. This is a proof in the limited aggregate claim sense, not a SNARK. No security audit.

## Sample-size planning (illustrative only)

Cluster mean paired difference in *economic false favorable* rate pilot -0.03125, SD 0.08400. Using normal approximation for illustrative anticipated absolute effect 0.03, alpha=.025 one sided, power=.8: ceil(((1.96+0.842)*.08400/.03)^2)=62 clusters. This is for the economic-only endpoint, not H1 or joint gate. Pilot clean paired coverage mean -0.8125, SD .39656. A hypothetical true delta of zero and -0.10 margin would require about 124 independent clusters at the same approximate levels; at observed mean no sample size achieves coverage noninferiority to -0.10. Must justify effect, use simulation/paired cluster bootstrap validation, account for joint gate and independent unsupported labels before confirmation. The two normal approximations are planning sensitivities, not fixed sample sizes. No statistical confidence claims from these development/pilot outcomes.

## Decision and recommended protocol repair

M6 pilot complete, preregistration **not closed**. M7 confirmatory **not run**. The following gates must close before generating a distinct confirmatory root:

1. Complete M0 retained full text, bounded database searches, version adjudication and independent second reader. Novelty remains a bounded candidate; Pyxtrial and proof-of-liabilities precedents preclude general novelty claims.
2. Decide whether the thesis primary assertion is the aggregate-input comparison with trusted mapping or the full ledger-value statement. If full statement, implement and independently audit record-level commitment, exact floor/eligibility/encumbrance and cap linkage. Matched baselines must prove the same assertion.
3. Freeze a common, implementation-independent economic and unsupported assurance label. Candidate: exact oracle truth sign plus contextual validity and claim-specific enclosure truth (actual resource >= claimed lower, actual obligations <= claimed upper for favorable); identify incomplete authority/coverage using common source reference, not whether B3 artifact exists. Prespecify materiality and classify uncertainty support separately from economic falsity. Independent expert adjudication needed before freezing; neither measured run tests that label.
4. Resolve extremely low clean all-regime coverage. Preserve existing pilot as design evidence, investigate direction-specific/claim-local gates or additional independent coverage sources on development only. Any new primary design must be justified prospectively and use a new pilot root. Do not weaken threshold or remove regimes merely to obtain favorable results. Keep adverse conditional signals and report escalation coverage separately. If both endpoints cannot be met, report H1 unsupported under the intended design.
5. Then precommit disjoint stage root, immutable code/parameters, case weights, power jointly for both endpoints, fixed sample size and analysis. Holdout access outside developer workflow; do not inspect until frozen.

M7 engineering comparator complete as exploratory only. No proof that M4 improves the prespecified unsupported favorable rate at useful coverage. No real financial decision, forecast or legal solvency conclusion.

### Structural coverage incompatibility (post-pilot review, not a changed endpoint)

For clean issuers, the self-report adapter is point-valued and directionally classifies all valid statements; missing-registry cases necessarily abstain under the M4 mandatory-source gate. If m of n clean cases have missing registry, directional reconciled coverage is at most (n−m)/n even if every other case is determinate, hence C_reconciled−C_self ≤ −m/n. The planned balanced three-regime design has 11 missing clean views among these 32 roots (clean stratum index 3, cyclic assignment), so maximum possible clean coverage is 21/32 = 65.625%, delta ≤ −34.375 pp. As n increases the planned missing proportion tends to one-third; the original −10 pp clean noninferiority target cannot be attained under this mandatory-source gate, even if all other conflict problems are solved. The actual 6/32 is lower still because some trusted cases have bounds straddling zero and signed corrupt evidence may disagree. Merely increasing power cannot fix a logically incompatible criterion.

This is a **protocol design error** found in the review, not grounds to report H1 as supported or silently drop hard cases. Before a fresh pilot, consider preregistering two distinct operational endpoints: directional coverage among prospectively established, available and independently trustworthy evidence (with same clean issuers and matched scope), and appropriate abstention/escalation on missing, conflicting or unbounded evidence, under common reference labels. Keep all-regime error/coverage and original pilot comparison visible; explicitly distinguish the revised estimand from original RQ1 coverage criterion. Alternatively retain the original estimand and conclude the current M4 design cannot meet it. An independent reviewer must justify new coverage margins before sampling; neither amendment nor a confirmatory design is finalized in this release.
