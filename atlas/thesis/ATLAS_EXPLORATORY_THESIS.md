# Evidence-Conditioned Financial Verification and Systemic Stress
## ATLAS: An exploratory case study of verifiable high-autonomy systems

**Exploratory thesis, version 1.0 — January 1, 2027 ET**
Research-only manuscript; internal computational validation. ATLAS is an internal codename, not the BIS Project Atlas. No independent scientific validation, peer review, confirmed novelty, production authorization or registered confirmatory experiment.

### Abstract

A mathematically valid financial claim is not necessarily a reliable statement about an institution's economic state. This exploratory study examines that distinction using a reproducible synthetic ledger benchmark, an exact financial constraint engine, signed evidence reconciliation, restricted zero-knowledge aggregate comparisons, and conditional network clearing. Economic truth is held fixed across deliberately incomplete, conflicting and corrupt evidence views. In an overlapping development sweep with 2,048 corrupt evidence views, reconciliation reduced economic false favorable reserve signs from 492 to 20, but increased refusal from 143 to 1,960. A separate earlier pilot (32 seed clusters, 128 matched views) likewise reduced false favorable outputs from five to one while reducing clean directional coverage from 32/32 to 6/32. At a descriptive matched count of 49 directions on 768 exposed development views, reconciled evidence produced nine unsupported conclusions versus 31 for a signed-independent relative-margin comparator, but three economic errors versus one. Conditional network loss bounds also failed when sources shared false population or amount information; authentic signatures did not establish independence. A scoped replay of the authors' LPOR implementation corroborates the distinction between committed-ledger integrity and omitted-obligation detection, without establishing comparative performance. The March 2023 SVB–USDC–DAI case motivates the TradFi–DeFi setting but does not identify a complete exposure network or establish forecasting skill. The findings demonstrate specific mechanisms and tradeoffs, not empirical superiority, universal solvency or first-ever technology. They support a design principle for governed high-autonomy infrastructure: verifiable decisions require explicit evidence scope, appropriate refusal, and a route to challenge.

## 1. Research motivation and question

The author's May 2026 framework, *Toward Verifiable High-Autonomy Systems: Architectural and Governance Frameworks for Trusted Computational Infrastructure*, treats verification as externally checkable evidence for a precisely defined claim under stated assumptions. ATLAS instantiates that distinction in financial analytics. Cryptographic validity, source integrity, financial truth, and governance are different properties.

The central question is: under controlled evidence degradation, when do mathematically verified scoped financial conclusions remain supported, and what does reconciliation cost in usable coverage? A secondary question asks how unresolved liabilities, common-source faults, and uncertain topology affect a conditional systemic-loss interval. The study is exploratory rather than a confirmatory test of a numerical hypothesis. The existing exposed development panel, prior disjoint pilot, fixed adversarial fixtures and historical case are kept separate. No new prospective seed cohort was generated for this closeout.

### Contributions and boundaries

1. A reproducible controlled benchmark with known synthetic journal truth, matched evidence regimes, explicit unsupported-direction labels, and economic-error/coverage reporting.
2. An implemented, internally tested architecture linking exact scoped financial predicates, evidence reconciliation, limited aggregate proofs, receipts and refusal.
3. A comparative exploratory analysis of evidence dependence and modeled loss bounds, including counterexamples where authentic statements can be jointly incorrect. A narrowly scoped external LPOR artifact replay provides a related task-level diagnostic.

These are descriptions of completed research artifacts, not priority claims. Proof of solvency, liability inclusion, confidential risk computation, systemic stress testing, network reconstruction, Byzantine quorums, selective prediction and financial contagion all precede this work. Related papers include explicit limitations of input authenticity and propose authoritative-source corroboration. The exact original-priority claims N6–N8 remain unestablished.

## 2. Related work and evidence boundary

[Provisions (Dagher et al., 2015)](https://doi.org/10.1145/2810103.2813674), [LPOR (Kim et al., 2026)](https://arxiv.org/abs/2606.08211), [Notus (Xin et al., 2024)](https://www.usenix.org/system/files/usenixsecurity24-xin.pdf) and [PPoL (Mohamed & Karame, 2026)](https://arxiv.org/abs/2603.12990) address various aspects of solvency/liability statements, user inclusion, dynamic updates or provider–user collusion. These claims and trust models are not interchangeable with reserve-direction predictions. The LPOR public ledger exposes tokenized liability records rather than proving a private institutional inventory.

[Szydlo (2005)](https://doi.org/10.1007/11507840_16), [Abbe, Khandani & Lo (2012)](https://doi.org/10.1257/aer.102.3.65), [DStress (Papadimitriou et al., 2017)](https://haeberlen.cis.upenn.edu/papers/dstress-eurosys2017.pdf) and [Hastings, Hemenway Falk & Tsoukalas (2023)](https://doi.org/10.1287/mnsc.2022.4582) supply private financial risk computations. The latter authors' 2020 manuscript explicitly distinguishes secure computation from truthful inputs. [Zbudila et al. (2026)](https://opencryptology.org/2026/2879.pdf) study confidential portfolio analysis and repair and propose external authentication of holdings as future work in §3.2, Remark 1. The latter preprint addresses overlapping portfolios and modeled fire-sale risk, not the debt-clearing/evidence-selectivity task here.

[Eisenberg & Noe (2001)](https://doi.org/10.1287/mnsc.47.2.236.9835) establish proportional financial clearing. Network reconstruction and uncertainty methods are prior art. [El-Yaniv & Wiener (2010)](https://jmlr.org/papers/v11/el-yaniv10a.html) and [FinAbstain (Torres et al., 2026, preprint)](https://arxiv.org/abs/2607.24875) provide relevant selective prediction methods; the latter explicitly labels its results simulated. BIS [Pyxtrial](https://www.bis.org/project/pyxtrial), [Mandala](https://www.bis.org/project/mandala) and [Project Atlas](https://www.bis.org/project/atlas) motivate data verification, compliance and cross-market research; this thesis does not represent those projects.

The original review screened 120 DOI records and later targeted related studies and artifacts. This is not a completed systematic review or a patent search. The author-repository LPOR full text, ResearchGate FinAbstain v1 text and a public Zbudila preprint copy were located in the closeout. Full publisher-version equivalence and independent extraction remain unverified. Exact source and version/access records are in [COMPARATOR_FINAL_REVIEW](../research/COMPARATOR_FINAL_REVIEW.md), [R32_LITERATURE_ADJUDICATION](../research/R32_LITERATURE_ADJUDICATION.md), [R0_ADJUDICATION](../research/R0_ADJUDICATION.md) and [REVIEW](../research/REVIEW.md). No comparative efficacy inferred from abstracts or author reports.

## 3. Data and scope

| Component | Scope and provenance | Role |
|---|---|---|
| Benchmark | 64 development seed clusters, four ledger strata and three matched evidence regimes; 256 unique economic ledgers, 768 views, 6,400 balanced postings | Control financial truth while perturbing evidence |
| Stress sweep | 512 seeds, 6,144 views; overlaps development | Implementation checks; not an independent study |
| Earlier pilot | 32 disjoint seed clusters, 128 views, locally committed seed namespace | Feasibility diagnostic, not confirmation |
| Banking data | FDIC and FFIEC 2019–2024 quarterly reports | Public aggregate context and reconciliation QA |
| Ethereum | March 6–17, 2023, 48 scoped Parquet objects, exact ERC-20 log decoding | Event context and numeric-integrity example |
| Market sidecar | Coin Metrics observed asset-days and separate 2x synthetic augmentation | Noncommercial context only, not additional market observations |
| LPOR | Exact public code commit plus five fixed toy-ledger cases | Related liability-inclusion diagnostic; not a shared prediction benchmark |

The scoped original M1 acquisition recorded 111 payloads, 15.22 GB and source hashes. Matching 117,860 FDIC/FFIEC institution-quarter records agreed on specified assets, liabilities and bank equity; agreement of derived reports is not independent truth. Exact ERC-20 recovery identified 153,050 non-identical floating-to-integer round trips among 1,548,473 scoped events (9.88%). This is schema-specific data quality rather than a general blockchain error rate. Raw third-party files are not bundled. The original temporary acquisition is no longer present; manifests and scripts support authorized reacquisition subject to continuing terms/access. Noncommercial Coin Metrics payloads and derived restricted values are excluded from Git. DefiLlama excluded from core scope. See [DATASETS](../DATASETS.md), [VALIDATION](../reports/VALIDATION.md) and [DATA_CARD](../benchmark/DATA_CARD.md).

## 4. Mathematical and technical methods

### 4.1 Scoped accounting constraints

All benchmark monetary values use exact integer cents. Double-entry balances satisfy debit/credit equality. Book equity, eligible unencumbered reserves, terminal liquidity and daily liquidity prefixes are separate predicates. With eligible reserve R and scoped liabilities L, interval endpoints give R−L in [R_lo−L_hi, R_hi−L_lo]. Direction favorable requires finite L_hi and R_lo≥L_hi; adverse requires finite R_hi and R_hi<L_lo; otherwise the known evidence cannot settle the comparison. An unobserved liability without an independently supported population cap has no finite upper bound. Equality is favorable only for the stated coverage predicate, not proof of economic solvency.

Conditional intervals depend on source fidelity, accounting scope, time, eligibility and model assumptions. A signer can attest a false statement. If two economic states produce exactly the same admitted evidence but opposite truth directions, any deterministic function of that evidence is identical in both worlds. It cannot be correct in both if forced to decide. Refusal or additional assumptions/evidence are necessary. This elementary identification argument is not a new impossibility theorem for all financial systems.

### 4.2 Evidence and cryptographic layer

The research implementation pins source role keys and policy/context, authenticates messages using Ed25519, compares exact scoped record IDs and compatible fields, and records discrepancies, missingness, caps and refusal. A signed receipt binds the checked statement and a local witness supports replay and challenge. These controls are development prototypes, not real institutional onboarding, independent testimony or legal remedy.

The Ristretto255 aggregate comparison uses A=aG+rH and B=bG+sH; for favorable a≥b, prove nonnegative bit-range openings for A, B and A−B; for adverse a<b, use B−A−G to enforce strict integer shortfall. Schnorr OR proofs on weighted bit commitments and Fiat–Shamir bind the limited comparison. A later opt-in v2 additionally proves complement ranges for the fixed cap, correcting the v1 public range/cap distinction. This uses established cryptographic techniques and stated assumptions, not a novel primitive or externally proved security theorem. The signed adapter maps rows to aggregates; authorized-reader replay checks rows and endpoints with opening access. Public proofs do not prove complete private valuation, aggregation or external source truth. See [M5](../experiments/M5_PROOF.md) and [v2 specification](../research/R32_PROOF_SPEC.md).

### 4.3 Measurement

For each view, distinguish a directional output, unsupported direction relative to the provisional method-independent ex-post reference, an economically incorrect direction relative to synthetic ledger truth, and abstention. A supported-direction count is not accuracy on all views; an unsupported but economically correct result is possible. Report denominators for every comparison, including conditional error given a direction and missed support. Reference labels use known source fidelity but do not fill missing financial records from hidden truth; this oracle is a development evaluation aid, not a deployable feature. The row-level salvage reference is a separate exposed-panel sensitivity.

The seed cluster is the independent generating unit, not each replayed evidence view. Development counts and post hoc matched coverage are descriptive. No p-values, confidence intervals asserting prospective population effects, chosen confirmatory sample size, or formal hypothesis rejection. The archived R3 design proposes calibration-only matching and a joint unsupported/supported/clean-utility gate for a future study; its exact hypothetical probabilities are not estimates from observed data.

### 4.4 Conditional financial network

Let pbar_i be total nominal debt, x_i nonnegative external resources, and Pi the relative internal liabilities matrix. Solve p=min(pbar,x+Pi^T p) componentwise in the restricted proportional clearing model. Positive outside exposure gives strict internal row-sum bound and contraction for the studied fixed model; exact rational solver and finite default-set checks validate small scenarios. Outside unpaid obligations, not summed interbank shortfalls, measure the scoped loss. Box bounds and stipulated feasible topology sets produce conditional loss extrema or enclosing bounds; aggregate caps can also constrain feasible claims. Unknown outside claims can make true loss upper unbounded. Finite candidate topologies, caps and oracle truth are synthetic model assumptions. A signed false cap or concealed shared source can exclude the latent world; exact numerical optimization then cannot repair the premise. No confidential full clearing computation, real network reconstruction or crisis prediction.

## 5. Exploratory results

| Study | Comparison, explicitly scoped | Result |
|---|---|---|
| M4 development sweep | 2,048 deliberately corrupt views, arithmetic vs reconciliation | False favorable reserve signs 492 → 20; insufficient 143 → 1,960 |
| M6 earlier pilot | 128 matched views, 32 clusters | False favorable 5 → 1; clean directional coverage 32/32 → 6/32 |
| M6 conditional favorable errors | Same pilot; denominators differ | 5/50 self-report vs 1/4 reconciled; no superiority inference |
| R2 matched descriptive rank | Same 49 directions per method, 768 exposed views | Unsupported: ranked issuer 37, signed-independent 31, strict reconciled 9 |
| R2 economic errors | Same equal-count evaluation | Signed-independent 1 vs strict reconciled 3 |
| R2 abstention | Strict reconciled on 768 views | 719 abstentions and 117 missed reference-supported directions |
| M8 clearing | 72 stipulated equal-margin ring/dense pairs | 18 showed different outside losses; exact 144-case solver checks |
| R5 one-node-in-context | 1,024 corrupt views, fixed modeled topology | 824 independent interval truth misses vs 30 each strict/role-local |
| R5 cap/lineage limitations | Reused synthetic network contexts | Honest cap bounds may recover finite upper limits; shared wrong values/caps still produce economically invalid results |
| LPOR external artifact | Five fixed toy cases; actual pinned source | Complete ledger passes; omission with recomputed consistent root passes auditor but omitted user's inclusion fails; malformed-row control illustrates implementation-level validation gap |

The pilot's coverage drop is 81.25 percentage points. Eleven of its 32 clean views have a mandatory missing-source condition, so under the original gate even perfect behavior could produce at most 21/32 clean directions, a 34.375 percentage-point deficit versus self-report. The initial −10 pp margin was structurally infeasible. It has not been relaxed or retroactively relabeled; the pilot provides a negative feasibility result. Equally, fewer erroneous favorable outputs alone cannot establish improved accuracy when the gate suppresses most directions. This thesis reports both observations, not a winning policy.

R5 development analyses use overlapping scenarios with known synthetic truth. The scope and corruption, dependency, topology and cap diagnostics are documented at [R5 methods](../research/R5_INTEGRATED_METHODS.md), [R5 record linkage](../research/R5_RECORD_LINKAGE_METHODS.md) and [review packet](../research/R5_REVIEW_PACKET.md). R31 source-reference sensitivity, v2 cap correction, and hypothetical 3-gate statistical planning are archived in their own reports. No evidence that actual market loss is bounded this way without valid input constraints.

The [LPOR replay](../experiments/LPOR_ARTIFACT_REPLAY.json) uses code at exact recorded commit, not a reconstructed competitor. Its core result is compatible with LPOR's participation-based model. The malformed-row fixture exercises the actual Python auditor and UUID-presence functions outside the honest tokenizer; this is not a finding about a live exchange, complete security protocol or library release beyond that pin. Five participation formula values reproduced to rational-reference tolerance. Neither LPOR nor PPoL solves the ATLAS reserve-direction task in an identical setting; no head-to-head ranking.

## 6. Historical motivation: TradFi–DeFi, March 2023

[Circle's March 12, 2023 statement](https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes) reported approximately USD 3.3 billion of USDC reserves at SVB following its closure. The subsequent joint government deposit-protection announcement changed the anticipated access to those funds. Federal Reserve retrospective work already documents cross-market stablecoin contagion and DAI's PSM linkage ([2025 Fed note](https://www.federalreserve.gov/econres/notes/feds-notes/in-the-shadow-of-bank-run-lessons-from-the-silicon-valley-bank-failure-and-its-impact-on-stablecoins-20251217.html)). This demonstrates why scope and time matter, not that ATLAS predicted the event. The M9 reaggregation of the original event-count summaries and separately reacquired market hashes provides historical context. The stylized coupled/no-link scenarios stipulate hypothetical impairments; their payment distributions differ while aggregate shortfall is equal in selected configurations. No actual bilateral bank or PSM inventory, temporary-access valuation path, counterfactual policy estimate or causal estimate is claimed. See [historical methods](../experiments/M9_HISTORY.md).

## 7. Implications for the parent architecture

| Layer | Instantiation in ATLAS | What is still unverified |
|---|---|---|
| A1 Data integrity | Canonical inputs, signed role statements, context and evidence scope | Actual source completeness, independence, economic truth |
| A2 Inference | Exact interval and proportional-clearing computations | Real-world validity of valuation and topology |
| A3 Policy control | Formal admission/refusal checks and capped comparison profile | Approved institutional policy and practical safety margins |
| A4 Artifact | Signed receipts and restricted aggregate comparison proof | Private end-to-end records-to-risk proof; external crypto audit |
| A5 Audit/monitoring | Reproducible receipts, local witness, manifests | Distributed witnessing, long-term availability and governance |
| A6 Human escalation | Insufficient/conflict status and explicit no-execution authority | Actual reviewer availability, institutional remedy |
| A7 Governance | Replay and local challenge/supersession design | Legal accountability, disclosure rights and actual cross-institution process |

This is a bounded empirical implementation of the parent's distinction among claim types. Mathematical validity and financial reliability must be recorded separately. A missing or false premise is an evidence problem, not a numerical rounding problem. Governance remains crucial where the artifact is valid but a person disputes the data or rules.

## 8. Limitations, threats to validity, and recommended future study

The generator deliberately enriches errors and near-threshold cases; synthetic prevalence is not market prevalence. The developmental panels overlap, the reference has access to modeled truth, and source selection is conditional on stipulated scope. The earlier pilot's utility target failed. Method comparisons are descriptive and some coverage matching is post hoc. Missing or wrong evidence may be mutually consistent, even with cryptographically distinct keys. Topology and cap assumptions are not learned real exposures. Local reproduction is by the same research operator and software environment. A limited proof is not a security certification. The source-limited review and implementation comparator do not establish originality. Limited paper access, version identity and licensing are recorded; no third-party restricted payload is distributed.

A separate, prospectively authorized confirmatory program could obtain independent reviewers, lock the reference and decision rule, independently justify margins, calibrate on disjoint partitions, estimate power on approved pilot data, preregister, generate a fresh sealed confirmation root, and evaluate network propagation and external replication. Those tasks are deliberately **deferred**, not declared passed. No deployment, commercialization or investment recommendation.

## 9. Conclusion

ATLAS shows, within reproducible synthetic cases, that financial computation can be exact while the evidentiary premises remain unreliable. Reconciliation can reduce unsupported claims but may sacrifice useful coverage and cannot resolve hidden shared faults without extra information. The earlier negative pilot, incomplete-evidence counterexamples and contrasting matched economic-error counts are retained. The exploratory thesis therefore offers a specific empirical case study and failure analysis, not a verified universal method for predicting insolvency or systemic crises.

The research prototype and exploratory manuscript are complete for the authorized internal scope. Academic submission, independent validation, publication acceptance, novelty certification, and formal prospective confirmation are different milestones and have not occurred.

## Reproduction and source map

- [Research closeout](../research/EXPLORATORY_CLOSEOUT.md), [full research manuscript and longitudinal methods record](../manuscript/ATLAS_MANUSCRIPT.md), [status ledger](../STATUS.md).
- [Data validation](../reports/VALIDATION.md), [benchmark](../benchmark/DATA_CARD.md), [financial constraints](../constraints/FRAMEWORK.md), [evidence controls](../evidence/RECONCILIATION.md).
- [Pilot and design](../experiments/M6_M7_DESIGN_REVIEW.md), [comparisons](../research/R2_COMPARATIVE_METHODS.md), [R3 design](../research/R32_PROSPECTIVE_DESIGN.md), [network review](../research/R5_REVIEW_PACKET.md).
- [Source and artifact review](../research/COMPARATOR_FINAL_REVIEW.md), [LPOR replay](../experiments/lpor_artifact_replay.py). External source acquisition is optional and separately pinned. No code or raw external payload is embedded.
- All historical measurement artifacts and negative findings remain unchanged. Use exact commit anchors for immutable older manifests; the closeout manifest verifies the new snapshot. The parent May 2026 manuscript was supplied by the author and is not redistributed here.
