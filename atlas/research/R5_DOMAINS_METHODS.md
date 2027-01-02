# R5.5–R5.6: population completeness and common-source failure (development)

2027-01-01 ET. Exploratory, reused 64 exposed seeds, no new pilot, no external review or independent field data. This jointly tests the distinction between signer identity, declared upstream failure domain, record population scope and true economic values.

## Prior art and scope

[FSB third-party risk toolkit (2023)](https://www.fsb.org/2023/12/final-report-on-enhancing-third-party-risk-management-and-oversight-a-toolkit-for-financial-institutions-and-financial-authorities/) explicitly treats systemic third-party dependencies; [W3C PROV-DM (2013)](https://www.w3.org/TR/prov-dm/) describes provenance and derivation; [PCAOB Office of Investor Advocate (2023)](https://pcaobus.org/news-events/news-releases/news-release-detail/investor-advisory-exercise-caution-with-third-party-verification-proof-of-reserve-reports) cautions that proof-of-reserve reports may not address liabilities. The last is staff advice, not a Board rule. These motivate the bounded study, not a novelty claim or legal requirement. Existing privacy-preserving network analytics, reconciliation and cryptographic origin claims already overlap; N6–N8 remain unresolved.

## Design

Each synthetic four-node network has three separately pinned Ed25519 signers a1/a2/b1; a1 and a2 share declared upstream domain A, b1 domain B. A separate declared domain P signs the ordered population of (node index, obligation ID) records only. The exact signed cap inventory contains each (node index, obligation ID, original contract ceiling). Scope/policy digest binds expected ordered M2 contexts, claim, tick/expiry, pinned key and declared upstream domain. Reject altered, duplicate, reordered, cross-network, unknown-role or wrong-domain records; keys are public deterministic tests, not live authorization. All lists are canonical, bounded, and must represent each node. Only matching complete inventory statements count; no row imputation or aggregation of duplicate records. Compare:

- signer quorum: >=2 distinct authenticated signers with identical records;
- domain quorum: >=2 distinct declared upstream domains with identical records;
- anchored signers and anchored domains: respective quorum plus exact ID population equality to authenticated P manifest.

When a quorum or anchor is unavailable, the optional cap is not used (explicit uncapped output). Invalid input, population mismatch or infeasible admitted cap yields unavailable. No silent finite cap. Matching source roots or records do not establish statistical independence: truly independent honest sources can agree. The declared domain map is pinned, not verified from underlying dependencies. At most one faulty declared domain plus at least one truly faithful agreeing domain suffices for truthful matching records **only** under accurate topology of source dependencies and faithful coverage by honest sources. Anchor covers IDs only, not validity/amounts, and cannot establish obligations outside its population. All sources simulated from the same origination fixture; joint failures are assignments, not probabilities.

Ten patterns: honest; A omits largest contractual ceiling ID at every node; A halves all ceiling amounts; A outage; B outage; B omission; hidden shared omission and understatement across A/B despite distinct declared domains; shared omission also infects P; P outage. The largest ceiling is selected from cap source, not truth. No adversarial prevalence or causal independence estimated. Use the four pre-existing evidence patterns all-trusted, one missing, four missing, four corrupt, fixed ring/dense and three shocks. 64 mixed networks (1536 matched base views), 16 overlapping clean networks (384), ten failure scenarios and four methods, 76,800 repeated method/view evaluations, not independent samples. Evaluate economic outputs using role-local inputs unchanged, singleton caps exact projected box because additive global cap redundant. Both panels retain actual truth fixed across source patterns, compare exact clearing to exhaustive default-set reference. No private proof of population or clearing.

## Results

All honest cases admit; 64 mixed/16 clean. In A omission, signer quorum admits 64/16 incomplete inventories, only 8/3 respective aggregate cap vectors contain modeled debt. Domain quorum admits none; anchor+signers detects population mismatch; anchored domains cannot obtain quorum. A understatement, signer quorum and anchor+signers admit 64/16 (every ID present, zero cap vectors contain true debt), domain methods do not. B outage: signer/anchored signer admit all truthful duplicates, domain methods give no cap; losing coverage is necessary under the declared quorum assumption. B omission: signer quorum retains honest A, domain quorum abstains. A outage all policies lack quorum.

Hidden common A/B omission: both quorum-only methods admit incomplete scope, honest anchor rejects all. Hidden shared amount understatement passes all four methods with exact IDs but false cap totals; in clean four-missing views all 96 finite, 88 miss true loss and 58 false at-most directions at illustrative $120k. If anchor shares the same omission all four methods admit the incomplete population; 19/96 clean four-missing loss intervals miss. Known A-only omission produces 19/96 misses under signer quorum and zero finite bounds for domain/anchor alternatives. Known A-only amount understatement 88/96 misses under signer/anchored signer, no finite bounds under domain policies. Mixed four-missing broad intervals often contain true loss despite false scope (only 3/384 miss for halved ceilings); containment is not evidence of semantic validity. Do not interpret 0 misses for uncapped or unavailable as useful accuracy.

Corroboration policy cannot infer hidden dependencies from signatures alone. An anchor cannot detect amounts with correct IDs or omissions shared by the anchor. This is an observational limitation, not a solution to universal population completeness. Future external witnesses require provenance and dependency governance, distinct origin systems, materiality, explicit failure assumptions and coverage audits.

## Reproduction

    PYTHONPATH=atlas/src python -m atlas_systemic.r5_domains_development
    python -m unittest discover -s atlas/tests -q

R5_DOMAINS_RESULTS.json contains counts and thresholds. Exact comparisons, deterministic rerun. Prior M4 gate unchanged; formal R5 and R0–R4/R6 remain open.
