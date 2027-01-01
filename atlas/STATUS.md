# Milestone log

| Date (ET) | Milestone | State | Evidence |
|---|---|---|---|
| 2026-12-31 | Roadmap | Complete | ROADMAP.md; branch created in fraudML; initial GitHub roadmap commit 83ba98b. |
| 2026-12-31 | M0 rapid review and protocol | First-pass design complete; exhaustive systematic review open | 120 unique DOI records screened, 44 retained and 3 initially included abstracts; 22 supplementary abstracts screened, 6 PDFs retrieved and section-inspected, Xiezhi institutional thesis PDF checked; targeted evidence register only. Protocol v1.0, candidate gap revised; outstanding full-text and second-reader steps before M6. GitHub commit 9683879. |
| 2026-12-31 | M1 core public data | Acquisition, preprocessing and scoped validation complete | 111/111 source hashes verified; 48/48 Ethereum objects, 24+24 bank quarters, scoped market and disclosure data; 1,548,473 exact ERC-20 events linked; 7 unit tests passed. See reports/VALIDATION.md and source_inventory.json. Revised scope excludes DefiLlama due to terms. |
| 2026-12-31 | Manuscript | Working draft v0.2 | Methods, related work and measured acquisition QA only. No confirmatory outcomes or claims of first-ever mechanism. |
| 2026-12-31 | M2 ATLAS-Bench | Development benchmark complete | 64 seeds, 256 unique ledgers, 768 paired views, 6,400 balanced posting lines; 6,144 development stress cases checked, repeat artifact digests equal; 30 tests passed. |
| 2026-12-31 | M2 optional market sidecar | Complete, noncommercial research-only | Coin Metrics source hashes match M1; 4,061 observed + 8,122 synthetic = 12,183; local restricted payloads outside Git, public structural QA only. |
| 2026-12-31 | Manuscript update | Working draft v0.3 | M2 methods and development QA, distinct optional market dataset; no H1 results. |
| Next | M3 | Ready for exact accounting/reference constraint engine | Compute three-state reserve/liquidity coverage with conservative bounds; no M3 implementation claimed. M0 full-text review still open before M6. |

Use Git add/commit and GitHub connected repository writes; local git fetch/pull verifies remote. No direct CLI authentication was available for Git push, so GitHub integration performed authenticated commits/ref updates instead. No forced updates, no paid cloud, no Supabase. Third-party data and derived restricted sidecar not committed; temporary storage only. A 12-case fully synthetic development example is committed; full core dataset regenerates from the source and manifest. No original unpublished parent paper distributed, only a newly drafted companion.
