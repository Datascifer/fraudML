# M1 measured validation report — 2026-12-31 America/New_York

Core acquisition scope completed, using the documented rights-based exclusion of DefiLlama. Acquisition and processing performed in the current research workspace, not paid services. SHA-256 verification was repeated from local payload bytes after acquisition. This report is QA, not confirmation of H1 or financial solvency. Source archives and transformed records remain local, ephemeral and out of Git; retrieval code and checksums are reproducible.

## Measured coverage

| Check | Result |
|---|---:|
| Core source payloads with verified byte count and SHA-256 | 111 / 111, 15,220,759,265 bytes |
| Ethereum Parquet objects | 48 / 48, 15,029,557,879 bytes |
| FFIEC Call Report archives | 24 / 24 |
| FDIC quarterly datasets | 24 / 24 |
| FDIC certificate-quarter rows | 118,268 |
| FFIEC IDRSSD-quarter RC rows | 117,863 |
| Cross-source institution-quarter matches | 117,860 |
| Matched assets / liabilities / bank-equity fields exactly equal | 117,860 / 117,860 for each |
| Treasury 3m and 10y yield days | 1,501; no missing values |
| Coin Metrics USDC and DAI event-day rows | 12 each; price and supply present |
| SEC SVBFG selected balance sheet facts | 4; A−L−E inclusive NCI = 0 |
| Circle independent accountant reports | 2 PDFs; text parsed; date/coverage limitations documented |
| Ethereum blocks / logs / token transfer rows / transaction rows (Parquet metadata) | 85,330 / 29,545,815 / 15,085,797 / 12,661,139 |
| Scoped exact ERC-20 transfer events | 1,548,473 |
| Scoped normalized transfer-table records matched to exact events | 1,548,473 |
| Unique matched transaction hashes (sum of per-day counts) | 1,009,623 |
| Scoped float precision loss rows (cast back differs from original uint256) | 153,050 (9.88%) |
| Cross-day block parent/number links | 11 / 11 |
| Scoped date partitions with no unresolved key/address/amount-rounded/transaction linkage mismatch | 12 / 12 |
| Fresh March 6 exact event output digest compared to staged output | match |
| Unit tests | 7 pass |

## Validation and corrective actions

1. Three FFIEC retrievals initially returned non-ZIP payloads (2023Q2, 2024Q1, 2024Q3). Each was retried and ZIP integrity checked. Current inventory has all 24, no missing or corrupt core files. Added retry wrapper.
2. Treasury source selected directly instead of unavailable FRED CSV. Coin Metrics retained under noncommercial terms; no DefiLlama derivative data in core. All core raw sources hashed independently.
3. FDIC and FFIEC liabilities/assets exactly match where CERT and period match. FDIC equity maps to bank equity 3210, not total equity including noncontrolling interests G105. 408 unmatched FDIC records and three FFIEC records not joined (two usable CERT keys and one not usable). The 3,228 FFIEC nonzero identity residuals were at most one USD thousand. Nulls are not imputed. No fraudulent accounting conclusion from discrepancies.
4. AWS transfer values are double precision; 153,050 exact ERC-20 integer amounts would change on conversion from the floating-point value. Recover uint256 from log ABI data. Source transfer-table indexed address fields use padded 32-byte words, whereas decoded event addresses use 20-byte address representation. Initial comparison flagged all from/to addresses; strict zero-padding normalization and independent recheck resolved all mismatches. Matching float rounding only corroborates representation, not precision. Source blocks verified internally for continuity, but not cryptographically anchored against a separate archival node; source ETL may be incomplete.
5. Scoped event processing ran in stages during large-object download, with exact ABI decode and block matching, independently rechecked normalized transfer addresses, joined unique target transaction hashes and verified block/time correspondence; last dates revalidated after final acquisition. A fresh full March 6 rerun using the corrected normalizer produced the same exact event digest. Not all non-target transaction/log payload rows were semantically validated; their complete files and schemas/metadata are acquired, and scoped data were checked. Final hashes include 17 local Parquet views.
6. SEC holding-company data differ from bank-level data, and Circle examinations are snapshots (February report includes an unexamined subsequent-event statement; March report issued April 28). Neither source provides all liabilities or daily accessible reserves. Public data, evidence scope and capture assumptions are insufficient for an actual solvency proof. Keep historical case retrospective.
7. Licensing handling is conservative. Access is not permission to republish. All data remain outside Git. DefiLlama access-test payloads quarantined; no further querying or transformation. For reproducibility use `acquire.py`, `preprocess.py`, the source inventory and SHA checks. Data acquisition reported by UTC (Jan 1 UTC is still Dec 31 Eastern).

The machine-readable QA and source inventory are in this directory. Full M1 scope covers only the frozen, revised public data window; no hidden bank obligations, private customer histories, custodian statements, full multi-chain global inventory, bilateral portfolios or paid data. The present storage is temporary. Use authorized durable storage or rerun acquisition before later milestones. No Supabase required for current local research.
