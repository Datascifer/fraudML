# Project ATLAS

Adaptive Trust, Liquidity and Systemic Risk Analytics is a research case study of verifiable high-autonomy systems, centered on scoped financial evidence and traditional/decentralized finance. The objective is to develop and empirically evaluate independently checkable financial constraint assertions under incomplete liabilities, then model stress sensitivity. No actual solvency certification or investment prediction.

- [Roadmap](ROADMAP.md)
- [Literature review and related work](research/REVIEW.md)
- [Research protocol](research/PROTOCOL.md)
- [Dataset terms and schema decisions](DATASETS.md)
- [ATLAS-Bench development dataset card](benchmark/DATA_CARD.md)
- [M2 measured validation](benchmark/M2_VALIDATION.md)
- [Optional research-only market blend](benchmark/MARKET_BLEND.md)
- [M3 financial constraint mathematics and interface](constraints/FRAMEWORK.md)
- [M3 measured development QA](constraints/M3_VALIDATION.md)
- [M4 reconciliation and governance specification](evidence/RECONCILIATION.md)
- [M4 measured development QA](evidence/M4_VALIDATION.md)
- [Working manuscript](manuscript/ATLAS_MANUSCRIPT.md)
- [Milestone status](STATUS.md)

## M4 quick start (synthetic signed evidence)

From this directory, install `requirements.txt` (M4 pins cryptography for Ed25519). No real source keys or paid services. The QA signer uses public test keys and signs corrupt and trusted cases identically.

```sh
PYTHONPATH=src python -m atlas_evidence --bundle benchmark/example
PYTHONPATH=src python -m atlas_evidence --seeds 512
python -m unittest discover -s tests -v
```

M4 separates signature admission, deterministic record matching, arithmetic and final **conditional research gates**. See `evidence/RECONCILIATION.md` for receipt replay, witness challenge and checkpoint limitations. This is not authorization to execute or proof that sources are complete or truthful.

## M3 quick start (conditional financial arithmetic)

From this directory; no market data or other dependencies required for M3:

```sh
PYTHONPATH=src python -m atlas_constraints qa --bundle benchmark/example
PYTHONPATH=src python -m atlas_constraints qa --seeds 512
python -m unittest discover -s tests -v
```

The separate evidence and self-report adapters compute book equity, reserve coverage, horizon liquidity, and all day-prefix liquidity using bounded integer arithmetic. Source admissions are explicit assumed premises, not authentication; the engine returns conditional states and never authorizes. See the framework for evaluating a single public fixture and separate approved context. M4 is required for evidence gates.

## M2 quick start (no third-party financial data needed)

From this directory, the standard-library synthetic generator and verifier can run independently:

```sh
PYTHONPATH=src python -m atlas_bench generate --output /outside/repo/atlas-dev --seeds 64
PYTHONPATH=src python -m atlas_bench validate --input /outside/repo/atlas-dev
PYTHONPATH=src python -m atlas_bench validate --input benchmark/example
python -m unittest discover -s tests -p 'test_bench.py' -v
```

The development benchmark has 768 paired cases, 256 unique ledger truths and 64 seed clusters. The full data files regenerate byte-for-byte from the code; the example and QA manifests are committed. Pilot and confirmatory generation are deliberately disabled/not implemented. No M1 input required.

For authorized **noncommercial research only**, the separately licensed Coin Metrics market sidecar includes two synthetic market scenarios per observed asset-day (see [market blend](benchmark/MARKET_BLEND.md)). Never use that data/derivatives as actual liabilities or include it in the public Git repository. The user confirmed research-only intent; commercial use requires separate review.

## M1 source acquisition

Run from this directory with Python 3.12 and a venv. The following commands include noncommercial-only Coin Metrics data; use only under appropriate permissions and separate from commercial workflows. Install requirements. Set `ATLAS_DATA` to a separate data directory with at least 25 GB available. No accounts, credentials or paid cloud services are required for the current core scope.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export ATLAS_DATA=/absolute/path/to/atlas-data
python src/acquire.py small
python src/acquire.py bank --workers 4
python src/acquire.py ethereum --workers 5
python src/preprocess.py all
python -m unittest discover -s tests -v
```

The source acquisition pulls 24 FFIEC and 24 FDIC quarters, small source archives, 48 date-partitioned Ethereum Parquet objects in the historical window, and per-source manifests with SHA-256. Resume partial S3 downloads by re-running the same command. Network and provider terms may change. The pipeline now excludes DefiLlama pending explicit permission. No third-party payloads in this repository. Refer to the inventory for actual retrieved/verified files and exceptions; no assumption of immutable source archives. Use only non-commercial research for Coin Metrics unless licensed otherwise. No new external data if unavailable.

Use `python src/literature_search.py` to repeat the bounded metadata searches (Crossref results can change). `python src/literature_metadata.py /private/path/literature-private.json` fetches retained abstracts for private review; do not redistribute the result. Manual eligibility decisions and methodology are in research files. No confirmatory results yet.
