# Novelty resolution and post-M11 research plan

> **Current scope (2027-01-01 ET):** The author chose exploratory thesis closure. N1–N5 retired, N6–N8 withheld as definitive novelty claims; original research gates remain applicable if the confirmatory program is reopened. Full-text/implementation review update in [COMPARATOR_FINAL_REVIEW](COMPARATOR_FINAL_REVIEW.md); scope and dispositions in [EXPLORATORY_CLOSEOUT](EXPLORATORY_CLOSEOUT.md).

Decision date: 2027-01-01 ET. Status: prospective research plan, not preregistration or completed systematic review. ATLAS is the internal codename of the empirical case study, distinct from the BIS project. Retain all existing data, negative results and reproducibility artifacts. No research release, production deployment, paid access or live financial operation is authorized by this plan.

## Disposition of claims

| ID | Claim | Status and action |
|---|---|---|
| N1 | First cryptographic proof of solvency | Retired; Provisions (2015), DAPOL+, Xiezhi. Use as prior art. |
| N2 | First confidential financial risk assessment | Retired; Szydlo (FC 2005), Abbe et al. (2012). |
| N3 | First privacy-preserving systemic stress test | Retired; DStress (2017), Hastings et al. (2023). |
| N4 | First TradFi–DeFi contagion analysis | Retired; Federal Reserve's 2024 and 2025 stablecoin research. |
| N5 | First financial use of zero-knowledge proofs | Retired; Szydlo, Provisions, BIS Mandala. |
| N6 | Novel evidence-conditioned financial verification benchmark | Candidate; compare tasks, evidence regimes, ground truth, baselines, metrics, code and licenses against existing benchmarks. |
| N7 | Quantitative analysis of unreliable evidence on verified systemic risk | Candidate; verify directly comparable input-corruption and network-uncertainty studies; evaluate jointly against exact synthetic truth. |
| N8 | Integrated evaluation of verification, reconciliation, abstention and contagion | Candidate; compare existing integrated frameworks and demonstrate incremental value through controlled ablation, or narrow/retire the claim. |

Retiring priority claims does not discard the research methods. Lack of an identified exact match is not proof of novelty. A negative result, replication or well-characterized integration is publishable in principle but is not automatically a novel research contribution.

## Source-grounded refinement

Existing M0 evidence remains authoritative for its original screen. Additional targeted precedents (not counted as new systematic-screen records):

- Szydlo (2005), [Risk Assurance for Hedge Funds Using Zero Knowledge Proofs](https://doi.org/10.1007/11507840_16), FC 2005, pp. 156–171. Publisher abstract establishes confidential portfolio risk assertions, including hypothetical scenarios.
- Abbe, Khandani and Lo (2012), [Privacy-Preserving Methods for Sharing Financial Risk Exposures](https://doi.org/10.1257/aer.102.3.65).
- Dagher et al. (2015), [Provisions](https://doi.org/10.1145/2810103.2813674).
- Papadimitriou, Narayan and Haeberlen (2017), [DStress](https://haeberlen.cis.upenn.edu/papers/dstress-eurosys2017.pdf). Distributed confidential graph analysis applied to systemic risk; distinguish differential privacy from ZK and MPC.
- Hastings, Hemenway Falk and Tsoukalas (2023), [Privacy-Preserving Network Analytics](https://doi.org/10.1287/mnsc.2022.4582), [author manuscript](https://open.bu.edu/bitstream/2144/46155/2/ppna-1.pdf), §6.3 explicitly identifies incorrect input truthfulness as an unresolved limitation. It proposes bilateral consistency checks as a possible extension; do not claim invention of this idea. Maliciously secure MPC is not evidence that financial input statements describe the real world.
- BIS [Project Atlas](https://www.bis.org/project/atlas) (2023) and [Pyxtrial](https://www.bis.org/project/pyxtrial) (2024) overlap with data vetting and stablecoin reserve monitoring respectively; [Mandala](https://www.bis.org/project/mandala) overlaps with privacy-preserving policy proofs. BIS Atlas is a separate project; public renaming should be checked and approved before publication. Use descriptive paper title, not a new unverified brand.
- El-Yaniv and Wiener (2010), [On the Foundations of Noise-free Selective Classification](https://jmlr.org/papers/v11/el-yaniv10a.html); Geifman and El-Yaniv (2019), [SelectiveNet](https://proceedings.mlr.press/v97/geifman19a.html). Risk–coverage and abstention are established concepts, not a new algorithm here.
- Federal Reserve (2025), [In the Shadow of Bank Runs](https://www.federalreserve.gov/econres/notes/feds-notes/in-the-shadow-of-bank-run-lessons-from-the-silicon-valley-bank-failure-and-its-impact-on-stablecoins-20251217.html), already analyzes SVB–USDC–DAI links, validating motivation but not forecasting or new causal evidence.
- PCAOB Office of the Investor Advocate (2023), [PoR advisory](https://pcaobus.org/resources/information-for-investors/investor-advisories/investor-advisory-exercise-caution-with-third-party-verification-proof-of-reserve-reports), notes limitations of PoR reports; not a board rule and not a substitute for legal interpretation.
- Zbudila et al. (2026), [Privacy-Preserving Systemic Portfolio Analysis and Repair](https://eprint.iacr.org/2026/2879), preprint; abstract indexed by [IACR mirror](https://eprint.iacr.asia/2026/2879) and [COSIC](https://cosicdatabase.esat.kuleuven.be/). Direct primary archive retrieval failed in competitive review; full text adjudication pending.
- Commercial documentation: [FNA](https://fna.fi/products/ilo/payment-systems/), [MSCI RiskMetrics](https://www.msci.com/data-and-analytics/risk-management-solutions/riskmetrics-riskmanager), [Chainlink PoR](https://chain.link/proof-of-reserve), [Chaos Labs Aave methodology](https://chaoslabs.xyz/resources/chaos_aave_risk_param_methodology.pdf), [Summa](https://summa.gitbook.io/summa). Public capability descriptions are not independent audits and absence of documentation is not proof of absence.

## Revised question

How do incomplete, conflicting or adversarial financial disclosures affect the reliability of cryptographically checked financial constraints and associated systemic stress assessments, and under what conditions can independent evidence reconciliation reduce erroneous or unsupported assurance without unacceptable coverage loss?

## Closure roadmap (post-M11 gates, not additive claims of completion)

| Gate | Work / acceptance evidence | Dependencies |
|---|---|---|
| R0 — novelty adjudication | Finish retained full-text extraction, supplement Crossref with ACM DL / IEEE Xplore / EconLit or RePEc / SSRN / IACR and arXiv plus backward/forward citation chaining. Record exact query, filters, date, retrieval, duplicates, full-text access, exclusions and independent second reviewer disagreements. Search evidence-conditioned benchmarks, secure stress testing, PoL omissions, source reconciliation, adversarial inputs, selective assurance, and cross-market contagion. Update N6–N8 comparison with closest work and scope of claims. | Existing M0, public source access and external reviewer |
| R1 — common evidence reference | Specify scoped truth, material omission rules, source independence, confidence/coverage regime by external evidence reference before running methods. Preserve unknown bounds and ambiguous labels. Add conflict/missing/collusion and indistinguishability tests. | R0 input definitions; M2–M4 |
| R2 — proof and benchmark | Build or narrow row-to-aggregate proof linkage, bind source roots, semantics, timing and policy. Benchmark arithmetic-only, signed, self-report proof, reconciled proof and matched coverage baselines; stronger prior-art methods where feasible. Evaluate reproducibility and leakage, not just proof size. | R1, M5 |
| R3 — prospective design and fresh pilot | Precommit a new disjoint pilot root; use clean reliable-evidence directional coverage and separate appropriate abstention on unavailable/conflicting sources. Report all-regime coverage and false/unsupported outcomes; sample-size/power justification accounting for paired clusters and joint gates. Never reuse earlier pilot as confirmation. | R0–R2 |
| R4 — confirmatory experiment | Independent preregistration and frozen code, labels, margins, weighting, decision rule and holdout commitment before generation/inspection; report all hypotheses and failures. | R3 plus independent review |
| R5 — propagate evidence uncertainty | Couple the reconciled input intervals/feasible network sets to exact clearing, evaluate outside shortfall error and bound coverage/width against hidden network truth; compare identical topologies and matched scenario perturbations to clean reference, self-report, and reconciliation with/without proofs. For unbounded uncertainty do not invent a finite upper bound; no calibration claim without identified data. Historical replication only when authorized source access exists. | R1–R4, M8–M9 |
| R6 — external reproduction and manuscript | Independently reproduce permitted artifacts, verify limitations and licensing, close or reclassify each N6–N8 claim against literature and experimental outcomes. Record a defensible negative finding if hypotheses fail. Complete thesis draft review; no production or publication claim. | R0–R5, M10–M11 |

### Candidate-specific decision criteria

N6: demonstrate added benchmark capability compared to nearest published artifacts (e.g. same hidden economic truth across matched evidence views, common support labels, omitted obligations, independent corroboration and reproducible abstention metrics), with versioned dataset card and leakage checks. If equivalent work exists, position as replication/extension.
N7: independently perturb evidence quality while holding economic truth and structural scenario fixed. Evaluate paired false/unsupported assurance, decision coverage, outside shortfall point error or identified interval coverage/width; separate evidence quality, model misspecification and topology uncertainty. No real crisis prediction or empirical frequency claim.
N8: compare matched methods, isolate reconciliation, proof, abstention policy and network uncertainty components; require a meaningful incremental measurement, failure analysis or formally characterized boundary. Do not imply proof of clearing or private network computation until implemented and validated.

### Preserve the negative pilot and statistical gate

Original pilot: 32 independent seed clusters, 128 views per method; false favorable counts 5 vs 1, favorable counts 50 vs 4, directional counts 73 vs 8, clean directional coverage 32/32 vs 6/32. Economic false proportion conditional on favorable was 5/50 vs 1/4; descriptive only and very sparse. The original -10 percentage-point clean coverage margin is structurally unattainable for the pilot's 11 mandatory missing-source cases (maximum 21/32), and the old pilot does not establish comparative accuracy. No confirmatory root exists. Do not reinterpret the observed pilot as a preregistered test, relax a threshold after seeing the pilot without documenting and independently registering a prospective amendment, or silently drop missing-source cases. Exact endpoints, labels, margins and sample size remain unregistered pending R0–R3. No confirmatory experiment now.

### R0/R1 progress, 2027-01-01 ET

[R0 expanded review](R0_ADJUDICATION.md) documents direct overlap from LPOR, Xiezhi, private network analytics, network reconstruction/robust risk, strategic reporting and financial abstention. N6–N8 remain narrowed/unresolved; five priority claims stay retired. [R1 development reference](R1_REFERENCE.md) implements oracle-assisted common support without use of evaluated method or hidden balance imputation; 768 development views, no new pilot. R0/R1 closure still requires independent review, expanded source access and prospective freeze; no R4 authorization.

### R2 development progress and R3 draft, 2027-01-01 ET

[R2 comparator and authorized linkage](R2_COMPARATIVE_METHODS.md) adds transparent authorized-reader checking of the committed aggregate endpoints, not a private row-level circuit, with ten matched variants on the 768 public development views. Equal-count descriptive comparisons (fixed hash thinning and relative margin ranking) narrow the inference: reconciled has 9 unsupported of 49 versus 37 and 31 for ranked issuer and independent, but ranked independent has 1 economic error vs reconciliation's 3. Full and joint-directional outcomes show selection, not different direction, and large abstention remains. The inclusion participation proxy is explicitly not a reproduction of LPOR. Neither novel claim nor confirmation established. [R3 draft](R3_DESIGN_DRAFT.md) proposes independent review, cluster-aware estimands and prospective power/gates; no root, margins or sample size frozen. R2 external review/full private proof remain open; R0/R1 gates unchanged.

### R3 development and protocol review, 2027-01-01 ET
R3 fixed-cutoff diagnostics are in R3_PROTOCOL_REVIEW.md. Target-independent evaluation coverage, cluster-resampled sensitivity and hypothetical power planning now reproducible. The 10% priority ranking adds 2 supported directions versus strict gate at the cost of 8 additional unsupported; 20% priority not uniformly better than margin baseline. Earlier results preserved. No prospective optimization or superiority claim, no new pilot or confirmation. R0–R2 independent gates open; R3 pilot HOLD. Consolidated draft PR #1 targets main; R3 is a separately stacked draft without merge.

### R5 exploratory development, 2027-01-01 ET (formal gate not met)
R5_DEVELOPMENT_METHODS.md introduces conditional outside-loss corners under fixed nominal topology and rectangular resource/outside claim bounds, preserving genuinely unbounded loss. One uncertain focal node, three stipulated anchors, two topologies/two shocks; 3,072 views on reused development ledgers, no new pilot. Role-local retention improves finite upper count without extra observed truth misses, but aligned omissions survive. 824/1024 corrupt signed-independent intervals miss; strict and role-local each miss 30; ex-post reference contains all by construction/test. Prior robust network risk and clearing literature directly overlap; this is narrowed conditional evidence perturbation exploration, not proof of N7/N8 or formal R5 completion. R0–R4 gates unchanged.

### R5 multi-node preparation, 2027-01-01 ET (formal gate remains open)

R5_MULTINODE_METHODS.md holds financial truth and fixed nominal structure constant across up to four simultaneous evidence failures, with 3,840 descriptive known-topology views on reused ledgers. Four-corrupt signed independent intervals miss 352/384 mixed and 85/96 clean views; conservative unknown bounds avoid misses while losing utility. Mixed issuer-context bottleneck prevents any finite strict/role-local upper even for trusted independent sources. Illustrative threshold identifies unsupported low-loss conclusions (58 false at-most in 178 mixed four-corrupt at-most directions; these are economic false directions, not the primary R1 support label). Gandy–Veraart and robust network models establish incomplete-network risk analysis as prior art. Candidate N7/N8 narrower evidence-assurance and usability question remains open; no general novelty proof. N6 unchanged. No fresh pilot/registration/confirmation.

### R5 coupled caps preparation, 2027-01-01 ET (formal gate open)

R5_CAPS_METHODS.md extends fixed nominal W with disjoint/group cap feasible set, exact coordinate and total maxima, conditional outer shortfall bound and testable witness gap. Honest auxiliary synthetic caps recover finite role-local bounds in all 3,840 matched views; wrong signed caps demonstrate exact computation over incorrect feasible sets. Threshold utility largely unchanged. Integrated financial evidence monitoring and incomplete-network risk quantification predate ATLAS; no priority claim. N7/N8 conditional evidence-versus-accuracy question narrowed, not established; N6 unchanged. No fresh root or formal gate closure.

R5.5–R5.6 preparatory: source/domain quorum and ID anchor mitigate known shared-source omission but cannot identify hidden shared lineage or wrong amounts. N6–N8 unresolved. See R5_DOMAINS_METHODS.md.

R5.7–R5.8: topology-set sensitivity and conditional numerical gap quantified, neither new mechanism nor established novelty. N6–N8 stay open.

R5.9 integrated controlled development: same latent economics across provenance/scope failures, conditional stress bounds, refusal and finite topology candidates; separate real aggregate proof diagnostic. This is candidate evidence supporting N6–N8 research relevance, NOT adjudication of originality or proof of general methods superiority. Hidden common-source value failure and coverage trade-offs preserved; no prospective inference.

R5.10–R5.11: partial identification and shared-source hitting sets are precedented concepts; financial evidence-conditioned illustration strengthens N7/N8's testability, not originality.

R5.12–R5.13: authorized clearing witness/aggregate-proof linkage on synthetic signed rows with retained counterexample; existing clearing/signatures/proof machinery, no new primitive or established priority.

R5.14 reviewer package consolidates N6–N8 candidate evidence and limitations. None adjudicated definitively original; independent literature and empirical review remains open.

R3.1a internal adjudication: N6–N8 unresolved; Malkhi–Reiter failure-aware quorum systems and selective classification further constrain novelty, as do LPOR, FinAbstain and confidential network analytics (see R31_LITERATURE_REVIEW.md for access boundaries). The partial reference result tests evaluation sensitivity, not priority. No first-ever or absence claim. Obtain independent second review and close full-text/access gaps.

R3.2b targeted prior art: LPOR author reference artifact and author/institution-reported publication, PPoL provider-user collusion/permissioned update and authenticated sum (arXiv v1 sections inspected; published-version access unresolved), Notus dynamic liabilities and PPNA author version sec. 6.3 input-truth limitation further narrow candidate N6–N8. FinAbstain primary full text remains inaccessible, source/index summary and simulated results only. No first-ever claims, partner protocol execution or novelty adjudication. See R32_LITERATURE_ADJUDICATION.md; exact analytic detection-dependence sensitivity and prospective IUT design preparation are not novel statistical techniques or empirical confirmation.
