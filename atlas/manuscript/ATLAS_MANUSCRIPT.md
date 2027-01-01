# Evidence-Conditioned Solvency Verification and Systemic Financial Stress
## ATLAS: An empirical case study of verifiable high-autonomy systems

**Working manuscript v0.2 — data QA added, methods in development, no confirmatory results**

### Abstract (provisional)

Autonomous financial workflows are increasingly capable of producing risk assessments and operational decisions from confidential sources. Yet a mathematically valid assertion over committed inputs does not establish the completeness or accuracy of financial obligations. This study investigates a bounded approach to independently verifiable financial constraints by combining obligation-scope reconciliation, conservative bounds on unobserved liabilities, execution-context commitments, and selected privacy-preserving proofs. We propose a controlled synthetic ledger benchmark with independently known truth, complemented by retrospective TradFi–DeFi evidence from the March 2023 SVB–USDC–DAI episode. The primary planned outcome is the paired difference in unsupported favorable assurance at useful decision coverage. Secondary analyses isolate the costs of cryptographic artifacts and model sensitivity to incompletely observed financial networks. The study tests whether explicit evidence gates add measurable assurance beyond proof of self-reported computation. No empirical outcome, novelty of cryptographic primitives, actual institutional solvency, or predictive accuracy is asserted at this stage.

### 1. Introduction

The motivating framework (author's May 2026 working draft, *Toward Verifiable High-Autonomy Systems: Architectural and Governance Frameworks for Trusted Computational Infrastructure*) defines external verification as evidence for a specific claim under explicit assumptions. ATLAS operationalizes that architecture in finance. Calculation integrity, source integrity, population completeness and economic validity have distinct assurance requirements. A verifier can validate an arithmetic statement without knowing that an institution omitted a material obligation. This motivates a policy boundary which allows an insufficient-evidence outcome rather than allowing computation success to stand in for financial truth.

### 2. Related work

Proof-of-solvency, proof-of-liabilities systems and private network analytics predate this study. Provisions supplies privacy-preserving exchange solvency; Generalized Proof of Liabilities and Xiezhi advance private verification and aggregation. Hastings et al. apply secure multiparty computation to systemic network analytics. BIS Project Pyxtrial demonstrates supervision of stablecoin asset/liability backing and cross-source checks; Mandala applies privacy-enhanced compliance proofs. Recent work examines stablecoin transparency, arbitrage and run dynamics, dynamic proof of assets and confidential portfolio repair. Federal Reserve studies already analyze SVB-linked contagion across USDC and DAI. See research/REVIEW.md for the evidence matrix and references. The narrower candidate contribution is controlled comparative testing of evidence-conditioned assurance, not invention of these mechanisms or first analysis of the crisis.

### 3. Methods

See research/PROTOCOL.md for the frozen design, mathematical bounds, assumptions, hypothesis, baseline and statistical plan. Empirical data windows cover U.S. bank-level quarterly aggregates and Treasury yields in 2019–2024; entity-level SEC disclosures, Circle's report snapshots and historical token evidence (March 6–17, 2023). Public observations do not identify full bilateral exposures or private institutional liabilities. Accounting and liquidity claims are scoped separately. Hidden-truth ledger simulations evaluate assurance errors; the actual event describes observable constraints and limits of extrapolation. All source payloads are segregated from the public code repository. Review the acquisition and validation reports for measured coverage and licensing.

### 4. Implementation

Planned architecture implements A1–A7: authenticated inputs, deterministic accounting and network state, controls, evidence receipts, witnessed log, escalation and role-specific governance. Cryptographic components, proof statement and independent reference solver will be specified and measured at M3–M5. No proof claims are made for the acquisition software.

### 5. Data acquisition and quality (measured, not hypothesis results)

On December 31, 2026, the revised public dataset scope was acquired and verified: 111 source payloads, 15.22 GB in total, including all 48 Ethereum Parquet objects and 48 quarterly bank datasets. The 2019–2024 FDIC and FFIEC panels contained 118,268 and 117,863 source records respectively. Matching 117,860 institution-quarter records by certificate and quarter gave identical reported assets, liabilities and bank equity, whereas including noncontrolling interests changes the equity definition. This is cross-source agreement, not independent validation of banks' underlying financial truth.

The initial Ethereum transfer schema stores amounts as doubles. The corrected pipeline decodes the exact ERC-20 unsigned integer values from event logs and normalizes ABI-padded addresses. Of 1,548,473 scoped events, 153,050 (9.88%) had non-identical roundtrip integer amounts from the floating representation. Matched events covered 1,009,623 distinct per-day transaction keys and all 11 cross-day block links. This data-quality finding supports precise financial arithmetic and the need for provenance-aware preprocessing. It does not test whether ATLAS improves solvency assurance or whether the underlying public ETL is complete. All 12 scoped dates passed the defined checks after address normalization. The full acquisition and validation record is maintained in reports/VALIDATION.md, with the source inventory and reproducible scripts. DefiLlama was excluded from core analysis after reviewing its restrictions; Coin Metrics is restricted to non-commercial use.

### 6. Confirmatory results (not yet available)

Pending M6 preregistration and M7–M9 execution. Reserve tables for paired false/unsupported favorable rates and decision coverage, stress tests by regime, latency distribution, proof bytes and memory, ablation, observed-versus-scenario event timeline, forward sensitivity and reconstruction uncertainty. Dataset QA is reported separately and must not be presented as hypothesis evidence.

### 7. Discussion and limitations

No proof validates all liabilities without trusted scope and complete or bounded external observations. An unknown reserve quality or missing liability population remains epistemically unknown. A synthetic benchmark validates behavior conditional on generated mechanisms, not prevalence of fraud in the financial sector. The historical event is retrospective; public disclosures and transactions cannot identify full underlying network exposures, intraday reserve balances or the effects of an unobserved counterfactual. A single event cannot establish forecasting skill. Later studies would require independently reviewed real institutional inputs, appropriate authorization, multi-event out-of-sample evaluation and independent reproduction.

### 8. Governance, reproduction and conclusion

Source integrity, receipt reproducibility, permissions, policy versions, appeal and escalation are explicit design obligations. Research and implementation remain non-production. No financial decision or compliance conclusion follows from this draft. Conclusion and verified bibliography will be finalized only after experiment results and full-text audit.
