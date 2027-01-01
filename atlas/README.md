# Project ATLAS

Adaptive Trust, Liquidity and Systemic Risk Analytics is a research case study of verifiable high-autonomy systems, centered on scoped financial evidence and traditional/decentralized finance. The objective is to develop and empirically evaluate independently checkable financial constraint assertions under incomplete liabilities, then model stress sensitivity. No actual solvency certification or investment prediction.

- [Roadmap](ROADMAP.md)
- [Literature review and related work](research/REVIEW.md)
- [Research protocol](research/PROTOCOL.md)
- [Dataset terms and schema decisions](DATASETS.md)
- [Working manuscript](manuscript/ATLAS_MANUSCRIPT.md)
- [Milestone status](STATUS.md)

Run from this directory with Python 3.12 and a venv. Install requirements. Set `ATLAS_DATA` to a separate data directory with at least 25 GB available. No accounts, credentials or paid cloud services are required for the current core scope.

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
