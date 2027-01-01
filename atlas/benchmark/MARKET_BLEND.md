# Optional market-context blend: Coin Metrics + 2x synthetic observations

**Intent:** user-confirmed research-only use. This is a separate noncommercial **market context** sidecar, not a synthetic financial obligation dataset, hidden-truth ledger, actual issuer backing evidence, or statistical sample of market behavior. It does not alter the primary M2 ledger benchmark or feed the M6 holdout. Later M8/M9 may use independently labeled context for sensitivity analysis and historical reconstruction, subject to source permission and amended preregistration. No market data/fitted parameters from this source enter the primary generator.

## Source and rights

Coin Metrics' [Community Data archive](https://github.com/coinmetrics/data) explicitly uses [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). [License legal code, definition of NonCommercial](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en) defines NonCommercial with reference to the primary intended commercial advantage/monetary compensation; [CC FAQ](https://creativecommons.org/faq/) provides guidance. A research project is not inherently noncommercial if primarily directed toward product development or a commercial advantage. Current research intent is recorded, not a legal opinion or commercial clearance. Maintain the source attribution and source-license restrictions on derived records. The synthetic ledger benchmark is independent; the two simulated market rows per source date are derived from source data and conservatively treated as restricted too. Do not publish those rows on GitHub, commercialize them, or incorporate them into a commercial training or product pipeline without permission or an applicable independently reviewed rights basis.

Reacquired USDC/DAI CSVs and license from the original public archive; all three source hashes match the M1 inventory exactly. This preserves the historical snapshot; these are refreshed retrospective source histories, not confirmed point-in-time observations available to market participants on the original date. Code, source metadata, aggregate structural QA and hashes only are committed.

## Method and measured coverage

Frozen dates January 1, 2019–December 31, 2024; separately label March 6–17, 2023 UTC as historical event context. Select daily `PriceUSD` and `SplyCur` observations for USDC and DAI. Exclude missing/nonpositive observations without imputation (DAI had 323 excluded early records, no duplicated source dates). Use exact decimal strings, no binary floating conversion. Native supply is not the issuer's total liabilities or cash backing. For each observed asset-day, generate exactly two rows, with the same parent identifier and physical date:

1. Synthetic stress: price multiplied by 1 minus a deterministic 50–500 basis-point shock; supply multiplied by 1 minus 100–1500 bps.
2. Synthetic normalization: price moves 10–90% of the way toward USD 1; supply changes by 0–300 bps.

Scenario parameters are invented, not distributional estimates, causal forecasts or calibrated probabilities. Their deterministic draw is conditional on the contemporaneous parent, no future records. Maintain source hash, parent ID, row ID, asset/date/period, explicit scenario type, synthetic flag and parameter values. When modeling later, split chronologically by parent date (all assets and their derived rows kept together) before fitting, never treat the three related records as independent, never place synthetic rows in real-event performance estimates. No split or ML training performed here.

| Window/asset | Observed | Synthetic | Total |
|---|---:|---:|---:|
| USDC | 2,192 | 4,384 | 6,576 |
| DAI | 1,869 | 3,738 | 5,607 |
| Entire window | 4,061 | 8,122 | 12,183 |
| Pre-event | 2,727 | 5,454 | 8,181 |
| March 6–17 event subset | 24 | 48 | 72 |
| Post-event | 1,310 | 2,620 | 3,930 |

Validation: actual source records matched exactly; all parents had one original plus two distinct labeled variants; independent Fraction-based checks recomputed both transforms. Repeat generation was byte-identical. See `market-blend-validation.json` for measured counts/source and output hashes; `market-source-acquisition.json` for timestamps. The 3.15 MB CSV is local/ephemeral only and not committed. The source and output paths must be outside Git checkouts. The CLI requires an explicit noncommercial research acknowledgement.

## Reproduction (only for authorized noncommercial research)

From `atlas/`, obtain the exact licensed CSVs and license from [USDC](https://raw.githubusercontent.com/coinmetrics/data/master/csv/usdc.csv), [DAI](https://raw.githubusercontent.com/coinmetrics/data/master/csv/dai.csv), [license](https://raw.githubusercontent.com/coinmetrics/data/master/LICENSE). Compare to the acquisition manifest; upstream is mutable. Store as `usdc.csv`, `dai.csv`, `LICENSE.txt` in a directory outside Git.

```sh
PYTHONPATH=src python -m atlas_bench.market_blend \
  --source /outside/git/coinmetrics --output /outside/git/market-blend --research-only
PYTHONPATH=src python -m atlas_bench.market_blend \
  --source /outside/git/coinmetrics --output /outside/git/market-blend --research-only --validate
```

Neither the synthetic market scenarios nor the original dataset support financial-investment recommendations. If commercialization is contemplated, stop use of restricted market inputs pending separate license permission/replacement. Retain the synthetic core benchmark.
