# Milestone log

> **Scope amendment — 2027-01-01 ET:** Author selected an exploratory thesis without external certification or confirmatory claims. [Final scope/acceptance matrix](research/EXPLORATORY_CLOSEOUT.md) supersedes active execution plans; historical entries below retain their original status. R3.3/3.4, R4 and original independent R5/R6 gates deferred. GitHub API reconciliation: #1–#5 already merged externally to this session; #7–#15 open draft when inspected. No merge performed in this closeout.

| Date (ET) | Milestone | State | Evidence |
|---|---|---|---|
| 2026-12-31 | Roadmap | Complete | ROADMAP.md; branch created in fraudML; initial GitHub roadmap commit 83ba98b. |
| 2026-12-31 | M0 rapid review and protocol | First-pass design complete; exhaustive systematic review open | 120 unique DOI records screened, 44 retained and 3 initially included abstracts; 22 supplementary abstracts screened, 6 PDFs retrieved and section-inspected, Xiezhi institutional thesis PDF checked; targeted evidence register only. Protocol v1.0, candidate gap revised; outstanding full-text and second-reader steps before M6. GitHub commit 9683879. |
| 2026-12-31 | M1 core public data | Acquisition, preprocessing and scoped validation complete | 111/111 source hashes verified; 48/48 Ethereum objects, 24+24 bank quarters, scoped market and disclosure data; 1,548,473 exact ERC-20 events linked; 7 unit tests passed. See reports/VALIDATION.md and source_inventory.json. Revised scope excludes DefiLlama due to terms. |
| 2026-12-31 | Manuscript | Working draft v0.2 | Methods, related work and measured acquisition QA only. No confirmatory outcomes or claims of first-ever mechanism. |
| 2026-12-31 | M2 ATLAS-Bench | Development benchmark complete | 64 seeds, 256 unique ledgers, 768 paired views, 6,400 balanced posting lines; 6,144 development stress cases checked, repeat artifact digests equal; 30 tests passed. |
| 2026-12-31 | M2 optional market sidecar | Complete, noncommercial research-only | Coin Metrics source hashes match M1; 4,061 observed + 8,122 synthetic = 12,183; local restricted payloads outside Git, public structural QA only. |
| 2026-12-31 | Manuscript update | Working draft v0.3 | M2 methods and development QA, distinct optional market dataset; no H1 results. |
| 2026-12-31 | M3 financial constraint engine | Complete, conditional research arithmetic | 4 predicates, 31 daily prefix checks, 768 persisted/6,144 stress case views (overlapping), independent exact endpoint and truth reference, zero false directional verdicts for the trusted/missing fixtures; corrupt evidence remains unsafe (492 false favorable reserve signs of 2,048 deliberately admitted corrupt views). 53 tests passed. See constraints/M3_VALIDATION.md. |
| 2026-12-31 | Manuscript update | Working draft v0.4 | M3 conditional bound proof and measured development QA; separate no-proof/no-authorization claims. |
| 2027-01-01 | M4 evidence reconciliation | Complete within synthetic research scope | Ed25519 pinned role keys, exact matching, conditional claim gates, signed/replayed receipts and local signed witness challenge/supersession. 6,144 overlapping stress views; 492 to 20 corrupt false favorable reserve signs after gate, with large abstention tradeoff; 73 tests passed. See evidence/M4_VALIDATION.md. |
| 2027-01-01 | Manuscript update | Working draft v0.5 | M4 conditional support, signature/receipt and witness methods; measured development QA with limitations. |
| 2027-01-01 | M5 | Limited proof implemented; full record link open | Real Ristretto255 Pedersen/Schnorr OR aggregate range/sign proof; signed adapter mapping. See experiments/M5_PROOF.md. |
| 2027-01-01 | M6 | Disjoint pilot complete; HOLD preregistration | Local root commitment before sampling, 32 clusters, 128 views; pilot false favorable 5 to 1, clean coverage 32/32 to 6/32. No H1. |
| 2027-01-01 | M7 | Exploratory complete; confirmation NOT RUN | 32 development clusters /128 views, 11 to 1 false favorable; 85 development and 81 pilot proofs. No confirmation root. See experiments/M6_M7_DESIGN_REVIEW.md. |
| 2027-01-01 | M8 | Restricted exact solver/scenario complete; full proof/network inference partial | 144 exact clearing scenarios and exhaustive subset comparison, selected aggregate proof only. |
| 2027-01-01 | M9 | Source-limited retrospective partial | M1 daily count aggregate, Coin Metrics hashes + M2 blend reproduction, private observed-only market metrics, documented timeline and hypothetical network cases. |
| 2027-01-01 | M10 | Fresh-archive local reproduction complete; external independent open | 84 tests, 166 study proofs repeated, exact count results and 144 clearing cases rechecked, 87 file hashes. See experiments/M10_REPRODUCTION.json. |
| 2027-01-01 | M11 | Draft integration complete; thesis finalization open | Manuscript v0.6, thesis and methods/network draft manuscripts; open M0/M5–M10 research gates. See thesis/COMPLETION_REVIEW.md. |

Use Git add/commit and GitHub connected repository writes; local git fetch/pull verifies remote. No direct CLI authentication was available for Git push, so GitHub integration performed authenticated commits/ref updates instead. No forced updates, no paid cloud, no Supabase. Third-party data and derived restricted sidecar not committed; temporary storage only. A 12-case fully synthetic development example is committed; full core dataset regenerates from the source and manifest. No original unpublished parent paper distributed, only a newly drafted companion.


### Post-M11 amendment — 2027-01-01 ET

Research-only novelty resolution plan documented in research/NOVELTY_RESOLUTION.md; five priority claims retired, three candidate contributions held for further review and empirical testing. Protocol and thesis amended prospectively, working manuscript v0.7. No new pilot, confirmatory data, licensing change, or claim of completed novelty review. R0–R6 gates remain open.

| Date (ET) | Milestone | State | Evidence |
|---|---|---|---|
| 2027-01-01 | R0 | Partial, narrowed candidate claims | 20 supplemental queries, 95 result occurrences with provisional link/version grouping (not unique included papers); 44 old DOI/title queries reissued; 28 old-record open attempts; source-level comparison and explicit access gaps. See R0_ADJUDICATION.md. |
| 2027-01-01 | R1 | Development reference implemented; independent review open | 768 existing views; trusted directional reference 157/256, missing/corrupt 0/256 each; zero incorrect directional reference labels. See R1_REFERENCE.md. |
| 2027-01-01 | Manuscript | Working draft v0.8 | Revised prior-art boundaries, scope and preliminary common support reference; confirmatory HOLD. |
| 2027-01-01 | R2 | Development implementation and matched comparisons complete; independent review open | 768 reused views; 499 valid proofs and authorized replay checks; 49 matched directions, 9 unsupported reconciled vs 37/31 ranked issuer/independent; 3 vs 1 economic error for reconciled vs ranked independent. No full private row linkage. See R2_COMPARATIVE_METHODS.md. |
| 2027-01-01 | R3 | Design memo only; HOLD pilot | No new root; cluster-level prospective endpoint and power considerations; no frozen thresholds, margins or sample size. |
| 2027-01-01 | Manuscript | Working draft v0.9 | Revised exploration, proof/aggregation boundary, matched coverage and limits, negative result preserved. |
| 2027-01-01 | Consolidated GitHub PR | Draft #1 open, unmerged | M0–M11 and R0–R2; 13 commits, 106 files, head 35590bd. R3 branch stacked from this head. |
| 2027-01-01 | R3 | Development protocol tooling and diagnostics complete; independent review/fresh pilot HOLD | 32 reused calibration + 32 reused evaluation clusters; 384 evaluation views; frozen illustrative cutoffs, descriptive paired cluster resampling, hypothetical power grid, reviewer checklist. No new pilot root. |
| 2027-01-01 | Manuscript | Working draft v0.10 | Fixed-cutoff selective assurance and power/review assumptions revised. |
| 2027-01-01 | R5 | Preparatory development only; formal gate open | 3,072 known-topology views on 768 reused focal cases; 1,536 explicit two-topology set views; conditional loss bounds, 824 corrupt independent truth misses vs 30 each strict/role-local; role-local adds 172 trusted/112 corrupt finite bounds, no extra observed misses. No private clearing proof or new data. |
| 2027-01-01 | Manuscript | Working draft v0.11 | Restricted network evidence-bound derivation, matched outcomes and limitations. R3 pilot/R4 confirmation HOLD. |

| 2027-01-01 | R5 multi-node | Preparatory only; formal R5 gate open | 64 mixed and 16 overlapping clean-only networks, 3,840 known-topology and 1,920 two-topology views; 121 local tests passed; all references contain model truth. Mixed context blocks finite strict/role-local upper; corruption threshold diagnostics. R5_MULTINODE_METHODS.md. |
| 2027-01-01 | Manuscript | Working draft v0.12 | Joint evidence failure, conditional threshold, non-identification, negative usability finding. R0–R4 gates unchanged. |

| 2027-01-01 | R5 coupled caps | Preparatory only; formal gate open | 3,840 reused scenario views; truthful synthetic caps give finite role-local intervals throughout, 0 observed truth misses; false signed cap stress reveals economic misses and conflict. Exact constrained outer bounds and witness gap; 130 local tests. See R5_CAPS_METHODS.md. |
| 2027-01-01 | Manuscript | Working draft v0.13 | Coupled bounds, cap attestation threat model and negative outcome on threshold utility; no new pilot/confirmation. |
| 2027-01-01 | R5.5–R5.6 | Preparatory experiment | Signed inventory quorum versus declared domain and ID anchor; correlated omission/amount and outages; hidden dependence remains unresolved. Manuscript v0.14. |

| 2027-01-01 | R5.7–R5.8 | Development only | 43 finite candidates; ring/dense misses candidate loss in 31/48 mixed and 6/12 clean groups; 120 refinement views; manuscript v0.15. Formal R5 open. |

| 2027-01-01 | R5.9 | Integrated development only | 720 condition cells / 6,480 method cells, 96 matched node proof diagnostic views; manuscript v0.16. Signed/declared/anchored shared amount failure persists; conditional risk bound not financial truth. |

| 2027-01-01 | R5.10–R5.11 | Development only | 11,664 threshold checks; five declared dependency graphs; manuscript v0.17. No independent identification/privacy assertion. |

| 2027-01-01 | R5.12–R5.13 | Restricted development only | 27 rejection cases, 1,296 reference clearing cases, two fractional thresholds; positive and retained hidden-shared-fault negative control. Manuscript v0.18. |

| 2027-01-01 | R5.14 | Review package prepared, not externally reviewed | Frozen integrity manifest, deterministic replay, independent review response template and gate checklist; manuscript v0.19. |

| 2027-01-01 | R3.1a–d | Internal review performed; independent review HOLD | 768 exposed views; partial reference adds 47 supported corrupt views, fixed outputs and economic errors; confirmed v1 public cap limitation; revised joint coverage/error gate proposal. Manuscript v0.20; external reviewers and prospective lock outstanding. See R31_REVIEW_DISPOSITION.md. |

| 2027-01-01 | R3.2a/c | Prototype and internal reviewer package prepared; independent review HOLD | v2 capped aggregate proof with two additional complement ranges, 57 fixed expected-outcome checks; reserve/network opt-in linkage, v1 unchanged, hidden shared fault remains. Manuscript v0.21. R3.2b/d and all prospective gates open. |

| 2027-01-01 | R3.2b/d | Internal targeted review and protocol preparation; independent review HOLD | LPOR/PPoL artifacts identified, PPoL v1 sections and PPNA/DStress limitations checked, LPOR/FinAbstain full text still unavailable. 18 hypothetical finite-law/count evaluations, exact mass enumeration plus calibration-only matching; no empirical power estimate or sample size. Manuscript v0.22, no new root/registration. |

| 2027-01-01 | Exploratory closeout (author-approved scope change) | Internally complete; original prospective/external gates deferred | Coherent exploratory thesis v1.0, recovered full-text sources, actual pinned LPOR fixed-fixture replay, 163/163 clean-archive tests, 202-file current manifest and 166/185/194 historical file inventories verified; R3.3/R3.4/R4 not executed; no independent sign-off. See research/EXPLORATORY_CLOSEOUT.md. |
