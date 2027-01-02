# fraudML

Research code, financial fraud-detection examples, and the **Project ATLAS** exploratory thesis.

## Project ATLAS

**Adaptive Trust, Liquidity and Systemic Risk Analytics** explores a question at the intersection of financial data science and cryptography: when is a mathematically verified financial claim actually supported by the underlying evidence?

ATLAS is a research case study of verifiable high-autonomy systems. It combines synthetic double-entry ledgers, exact scoped financial constraints, signed evidence reconciliation, restricted aggregate zero-knowledge comparisons, selective refusal, and conditional network stress. It is not the BIS Project Atlas.

- [ATLAS documentation and reproduction](atlas/README.md)
- [Exploratory thesis](atlas/thesis/ATLAS_EXPLORATORY_THESIS.md) · [Longitudinal manuscript](atlas/manuscript/ATLAS_MANUSCRIPT.md)
- [Benchmark data card](atlas/benchmark/DATA_CARD.md) · [Dataset permissions](atlas/DATASETS.md)
- [Milestone and research closeout](atlas/research/EXPLORATORY_CLOSEOUT.md)

### What the results mean

In an overlapping development sweep, reconciliation reduced false favorable reserve signs from 492 to 20 across 2,048 deliberately corrupt views while increasing insufficient-evidence outcomes from 143 to 1,960. The earlier disjoint pilot retained only 6 of 32 clean directional outputs versus 32 of 32 under self-report. These are descriptive synthetic findings, including a negative feasibility result; they do not establish superiority or predict real insolvency. Valid signatures can attest correlated or false records.

### Reproduce the synthetic research

From `atlas/`, use Python 3.12, install the pinned `requirements.txt`, and provide system libsodium with Ristretto255 support. Use a fresh virtual environment.

```sh
cd atlas
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m atlas_bench validate --input benchmark/example
python -m unittest discover -s tests -v
```

## Research status and permissions

Exploratory research only; no independent validation, peer review, registered confirmatory evaluation, production authorization, or first-ever novelty claim. The original closeout is anchored at commit `216153ff71aca256df1eb4204631ef41daa924e1`. Any publication manuscript or release requires separate author approval; this README links only to the existing exploratory research.

The repository's existing [MIT license](LICENSE) applies to its original software and associated documentation; it does not clear the rights to externally sourced materials. Coin Metrics data and derivatives under CC BY-NC 4.0 are not redistributed; raw source payloads are excluded. Review [dataset terms](atlas/DATASETS.md) before redistributing research artifacts. No commercial clearance for external sources is implied.

Other legacy fraud-detection notebooks and examples remain in the root; they are not part of the proposed ATLAS archive.
