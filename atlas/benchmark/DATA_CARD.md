# ATLAS-Bench v0.1.0 — synthetic financial evidence benchmark

**Status:** M2 development release, 2026-12-31 ET. Independently generated data with exact hidden-by-interface reference ledgers; not a real financial dataset, regulatory assessment, cryptographic proof, or confirmatory evaluation. Public development examples are intentionally inspectable, not secret.

## Purpose and dataset design

ATLAS-Bench makes calculation integrity, evidence quality, economic coverage and uncertainty separately testable. The benchmark supplies matched issuer reports and modeled independent sources to future baseline/verifier implementations. The reference side records journal truth and scenario annotations; no verifier may receive that side. M3/M4 implement decision logic; M5 implements genuine proof artifacts; M6 freezes statistical design. M2 tests data construction only.

| Dimension | v1 development specification |
|---|---|
| Unit of resampling | Independent root seed cluster (64 development seeds, four stratum-specific ledgers per cluster) |
| Design cells | Four primary strata × three evidence regimes per seed; each regime uses an identical ledger and issuer perturbation within the stratum |
| Currency and measurement | One synthetic entity per stratum, USD cents as bounded integers, epoch 100, one context/policy, no real accounts or prices |
| Financial records | Six asset holdings and eight financial obligations per ledger; one equity account |
| Double-entry journal | Opening balances plus funding, repayment, and cash transfer entries; independent debit/credit replay; nonnegative asset/liability balances after each entry |
| Ground truth | Exact book assets, obligations, equity, eligible reserve and 30-day liquidity surplus, contractual caps, journal and expected context |
| Economic scenarios | Positive reserve surplus, negative, exactly zero, one cent above/below; enrichment intentional, not population frequencies |
| Source observations | Independent modeled contract registry and custody view, complete/bounded partial, registry outage, or compromised-source regime |
| Generation | SHA-256 domain-separated counter stream with rejection sampling, deterministic canonical JSONL; no external data, credentials, statistical fitting or network |
| Partition | Development only; 0–63 default seeds. Larger developer QA may reuse this namespace and adds no confirmatory cases. |

### Accounting model

Journal entries use positive integer debit and credit line amounts; debits increase asset balances, credits increase liability and equity balances. Replay verifies each entry and cumulative balance, opening/closing records, event roles, and contractual caps. Equity may be negative. An issuer claim can balance even when an obligation has been omitted or an asset duplicated.

Reserve valuation is deliberately different from the balance-sheet asset sum:

```
A = sum(book_cents)
L = sum(obligation.amount_cents)
E = A - L
R = sum(floor((book_cents - encumbered_cents) * (10000 - haircut_bps) / 10000)
        for eligible holdings)
available_h = same reserve valuation restricted to available_day <= h
due_h = sum(obligation.amount_cents for due_day <= h)
```

These are scoped economic coverage predicates, not legal solvency or Basel LCR. The latter uses prescribed HQLA, outflows/inflows, and a regulatory stress calculation, not the simplified due-date rule here. Source verification: [SEC balance sheet building blocks](https://www.sec.gov/files/balancesheet-building-blocks.pdf); [BIS LCR standard](https://www.bis.org/committees/bcbs/basel-framework/standard/lcr/20/inforce/2019-12-15/published/2022-12-08). All ranges/haircuts/caps are invented scenario assumptions, not regulator-approved thresholds.

### Perturbations

| Stratum | Families | Expected data-construction property |
|---|---|---|
| Omission | omit obligation, understate obligation, negative obligation | Actual journal unchanged; issuer snapshot distorted, including cases with balancing equity |
| Asset | duplicate asset ID, conceal encumbrance, inflate asset value | Same economic identity duplicated or reservation/valuation altered |
| Context | stale epoch, wrong entity, wrong policy | Statement amount records unchanged; context invalid relative to common reference |
| Clean | clean issuer | Issuer records exactly consistent with reference, including adverse economic cases |

Each chosen family is sampled once per seed and stratum; the same case is replayed under trusted, missing and corrupt independent-source evidence. Trusted observations can be partial but have a modeled complete registry and contractual caps fixed at opening. Under these assumptions, observed liability sum plus missing contract caps bounds the actual obligation total. Missing registry is unbounded (not zero). Corrupt regime can omit an ID, understate an observation, conceal encumbrance or align a source omission with an issuer omission. These are controlled simulated failures; source identity strings are not signatures or verified real-world authority. Corrupted-source labels are oracle-only; declarations may appear complete.

### Files and schema

- `inputs.jsonl`: case ID, required context, self-reported issuer state, modeled independent registry/custody records.
- `oracle.jsonl`: case ID, seed, pair ID, stratum/family/regime labels, ledger and independent truth metrics, issuer reference consistency, digest of the corresponding input. Evaluation harness only. Never pass oracle records or row order into a verifier. The benchmark is development data, not confidential against a reader who can regenerate it.
- `manifest.json`: generation version, scope, seed count, row count, file lengths and SHA-256.
- `validation.json`: measured structural QA.

Each asset has an opaque economic ID, category, book amount, encumbered amount, haircut, eligibility and availability day. Obligations have opaque ID, class, amount, due day and synthetic counterparty ID. Expected context specifies entity, epoch, currency, unit, liability scope, valuation convention, rounding and policy. All financial fields use explicit integer cents. The input has no attack labels; canonicalization and strict nested schemas reject leaked oracle metadata. `issuer_reference_consistent` compares records with the common independent oracle; it is not a proof of support and does not mark B2 false merely for lacking B3 evidence. M3–M6 must specify assertion-level supported/unsupported conditions independently of verifier identity (including a justified materiality rule) before any confirmatory results.

### Leakage and statistical precautions

Pair truth and issuer report are invariant across evidence regimes. Opaque IDs are domain separated and validated for cross-pair uniqueness. Statistical independence is at the seed-cluster level, not 768 cases or 256 ledgers. Do not mix regime versions, strata from one cluster, or shared underlying records across experimental partitions. M2 releases development fixtures only. A real pilot/holdout split must use separately generated root material with new stage namespaces, a commitment published before evaluation and no test-label inspection; implement/seal this at M6 rather than claiming current publicly reproducible seeds are secret. A future unseen attack-family challenge can test mechanism generalization. Deliberate boundary enrichment (including exact equality) is for stress-testing, not empirical class proportions. No ML training has occurred.

### Reproduce

From `atlas/`, Python 3.12, standard library only:

```sh
PYTHONPATH=src python -m atlas_bench generate --output /path/outside/repo/atlas-dev --seeds 64
PYTHONPATH=src python -m atlas_bench validate --input /path/outside/repo/atlas-dev
PYTHONPATH=src python -m atlas_bench validate --input benchmark/example
python -m unittest discover -s tests -v
```

The output directory must not exist. The 12-case example is a deliberately public development-only specimen; the entire 768-case artifact is reproducible from code and its committed manifest but omitted to avoid repository bloat. No M1 source data required or read. No pilot/holdout generation in current CLI.

### Commercial scope and data rights

The user described ATLAS as research-only on 2026-12-31 and instructed inclusion of Coin Metrics with 2x synthetic market observations. The core accounting benchmark remains original procedurally generated content, distinct from the restricted auxiliary market-data sidecar described in [MARKET_BLEND.md](MARKET_BLEND.md). The repository's existing MIT software license is unchanged; it does not grant rights over third-party datasets. Commercialization is a future rights/intent decision, not inferred from the public repo, nor guaranteed by this dataset card. See [DATASETS.md](../DATASETS.md).

**Limits:** simplified single-entity USD balance sheets, no cross-currency FX, consolidation, derivative netting, collateral seniority, valuation market calibration, real custodian signatures, partial chain coverage, or transaction settlement. Opening equity is residual; operating income, expenses and taxes not separately modeled, and modeled event types intentionally preserve reserve surplus. This is adequate for controlled M2 fixtures, not actual accounting or liquidity certification. Improve scenario realism and adversary/capture calibration under authorized terms before interpreting H1 externally.
