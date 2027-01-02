# Project ATLAS

> **Current scope (2027-01-01 ET): exploratory thesis closeout.** The author elected a research-only exploratory thesis, preserving the earlier negative pilot and all exposed development results. See [the coherent thesis](thesis/ATLAS_EXPLORATORY_THESIS.md), [closure matrix](research/EXPLORATORY_CLOSEOUT.md), and [source/artifact adjudication](research/COMPARATOR_FINAL_REVIEW.md). No independent validation, prospective fresh root, preregistration, confirmatory superiority or live finance. Historical milestone and review notes below describe earlier scopes; original confirmation gates remain deferred.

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
- [M5 proof profile](experiments/M5_PROOF.md)
- [M6 pilot and M7 design review](experiments/M6_M7_DESIGN_REVIEW.md)
- [M8 exact stress model](experiments/M8_NETWORK.md)
- [M9 historical case](experiments/M9_HISTORY.md)
- [M10 clean package reproduction](experiments/M10_RELEASE_AND_REPRODUCTION.md)
- [Working manuscript v1.0 (longitudinal record)](manuscript/ATLAS_MANUSCRIPT.md)
- [Thesis draft](thesis/THESIS_DRAFT.md)
- [Milestone completion review](thesis/COMPLETION_REVIEW.md)
- [Milestone status](STATUS.md)
- [R5 multi-institution development and recommendations](research/R5_MULTINODE_METHODS.md)

## Publication status

The existing [exploratory thesis](thesis/ATLAS_EXPLORATORY_THESIS.md) and longitudinal manuscript are research drafts, not published or peer-reviewed papers. A publication release, DOI or manuscript submission requires separate author approval. The [closeout](research/EXPLORATORY_CLOSEOUT.md) preserves the historical evidence and scope; its content manifest refers to commit `216153ff71aca256df1eb4204631ef41daa924e1`, not this updated README.

## M5–M11 research package

Linux, Python 3.12, system libsodium with Ristretto255 (tested 1.0.18), plus Python requirements. Research only. Run from `atlas/`:

```sh
PYTHONPATH=src python -m atlas_proofs.experiment --seeds 32
PYTHONPATH=src python -m atlas_systemic --qa reports/qa.json
python -m unittest discover -s tests -v
```

The M5 proof validates aggregate sign over signed commitments, **not** full ledger-to-aggregate calculation or source truth. M6 pilot was run with a disjoint committed root; the M7 confirmatory gate remains closed because pilot coverage is poor and review/support/proof scope is incomplete. Do not start confirmatory generation or call the working manuscript final. Reproduction of the tested analysis snapshot uses the [M10 guide](experiments/M10_RELEASE_AND_REPRODUCTION.md). No restricted or private source records in repository.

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


## R5 multi-institution development (not formal R5 closure)

Using only existing synthetic development fixtures:

```sh
PYTHONPATH=src python -m atlas_systemic.r5_multinode --output-dir /tmp/atlas-r5-repeat
python -m unittest discover -s tests -q
```

Four uncertain nodes, two overlapping panels, eight evidence patterns, six topology/shock combinations per network. Compare output to research/R5_MULTINODE_*.json. No fresh pilot, proof of clearing, actual exposure or confirmation. Independent review and R3/R4 gates remain on hold.

## R5 coupled cap development (research only)

```sh
PYTHONPATH=src python -m atlas_systemic.r5_caps_development --output-dir /tmp/atlas-caps-repeat
python -m unittest discover -s tests -q
```

See [R5 cap methodology](research/R5_CAPS_METHODS.md) and R5_CAPS_*.json; complete origination ceiling source is synthetic, caps are conditional and no live financial authorization or proof of completeness. R0–R4 review gates unchanged.

R5.5–R5.6: [population completeness and common-source failure](research/R5_DOMAINS_METHODS.md).

R5.7–R5.8: [finite topology stress and bounded refinement](research/R5_TOPOLOGY_METHODS.md); exact finite candidate set, conditional cap optimization.

R5.9: [integrated matched evidence-to-network study](research/R5_INTEGRATED_METHODS.md). Run `PYTHONPATH=src python -m atlas_systemic.r5_integrated_development` from atlas/. No private clearing proof, new data or confirmation.

R5.10–R5.11: [identification and declared failure graph](research/R5_IDENTIFICATION_METHODS.md). Conditional only; no real dependency graph.

R5.12–R5.13: [record-to-risk authorized linkage](research/R5_RECORD_LINKAGE_METHODS.md). Public proof not clearing proof.

R5.14 [review packet](research/R5_REVIEW_PACKET.md): run `python src/r5_review.py --full --tests` from atlas after inspecting source and provisioning dependencies. No fresh pilot or real financial inputs.

R3.1 internal critical review: [dispositions and reviewer gates](research/R31_REVIEW_DISPOSITION.md), [reference sensitivity](research/R31_FINANCIAL_REVIEW.md), [public-proof domain limitation](research/R31_CRYPTO_REVIEW.md). Public v1 comparison proof checks 64-bit domain, not the narrower financial policy cap; do not treat it as proof of full compliance. Historical R5.14 manifest verifies against its frozen commit, not the amended checkout. Revised prospective work remains on HOLD.

R3.2a/c: [opt-in capped proof v2 specification](research/R32_PROOF_SPEC.md), [independent review packet](research/R32_INDEPENDENT_REVIEW_PACKET.md) and [validation outcomes](research/R32_PROOF_VALIDATION.json). V1 remains default/historical. Explicit v2 APIs (`atlas_proofs.policy_v2`, `atlas_proofs.audit_v2`, `atlas_systemic.record_risk_v2`) are research-only and refuse v1. To replay deterministic outcomes use `PYTHONPATH=src python -m atlas_proofs.r32_development` from atlas; verify the listed content manifest with `PYTHONPATH=src python -m atlas_proofs.r32_review_manifest`. No production/security assurance or prospective data.

R3.2b/d: [targeted prior-art and artifact adjudication](research/R32_LITERATURE_ADJUDICATION.md), [preparatory statistical protocol](research/R32_PROSPECTIVE_DESIGN.md) and [hypothetical joint design outcomes](research/R32_HYPOTHETICAL_JOINT_DESIGN.json). Run deterministic, data-free planning report with `PYTHONPATH=src python -m atlas_assurance.r32_design` from atlas. Only assumed finite laws; no generated ledger or random samples, selected margins/sample size or protocol lock. Snapshot verifier `PYTHONPATH=src python -m atlas_assurance.r32bd_manifest`. Original R32a/c snapshot remains at its earlier commit.
