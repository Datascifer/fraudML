# ATLAS R5.14 — independent reviewer package (UNREVIEWED)

Research-only, noncommercial. No production, trading, regulatory, or commercial claim. No external reviewer has accepted any gate. Review this exact branch/commit, not a mutable screenshot or a metadata claim.

## Reproduction workflow
1. Fetch the agreed stacked draft or archive the specific reviewed commit. Inspect the code before execution; use a fresh environment. Install versions in atlas/requirements.txt (Python 3.12 observed; system libsodium with Ristretto255 required, observed 1.0.18). No install performed by replay; historical data access/licensing not required for R5. No network calls from replay.
2. From atlas directory: `python src/r5_review.py --manifest-only`. Manifest hashes all tracked atlas inputs/docs/code/test/results at package creation, excluding its own file and R5_REVIEW_RUN.json (generated after replay); Git commit binds those two files too. It is an integrity manifest, not a signature or proof of author identity. Do not regenerate expected hashes to make a failure pass. Report any missing/mismatch.
3. `python src/r5_review.py --full --tests` runs all eight R5 development modules on already exposed data and the repository test suite in temp output locations. Without --full only R5.10–13 replays. Compare byte hashes of all 16 R5 result JSON files, not statistical significance. Proof randomness is ephemeral; only aggregate metrics persisted. No actual financial inputs, new seed roots or data acquisition. Package does not reproduce M1 or M9 restricted raw datasets; use DATASETS.md and M10 release notes for those separate access conditions. Coin Metrics restricted raw/derived values remain outside Git.
4. Record exact Git tree/commit, manifest hash, environment, results and exceptions, independent reviewer identity/role/relationship/conflict disclosures. Local clean-archive replay is **not** independent replication. Do not take a passing unit suite as a proof of safety, validity or originality.

## Traceability and claim limits
| Research item | Primary artifact | Review question |
|---|---|---|
| R5 fixed W bounds | R5_DEVELOPMENT_METHODS.md | Monotonicity, unbounded liabilities; assumptions valid? |
| Multi-node joint failure | R5_MULTINODE_METHODS.md | Panel dependence, matched truth, abstention/utility? |
| Coupled cap | R5_CAPS_METHODS.md | Conditional outer bound, witness gap and wrong-cap control? |
| R5.5–6 completeness/lineage | R5_DOMAINS_METHODS.md | Can declared domains and ID anchor miss shared source? |
| R5.7–8 | R5_TOPOLOGY_METHODS.md | Finite lattice only; refinement not new evidence? |
| R5.9 | R5_INTEGRATED_METHODS.md | Common vs native candidate target; proof diagnostic separate? |
| R5.10–11 | R5_IDENTIFICATION_METHODS.md | Counterworld theorem, conditional hitting-set model, hidden graph? |
| R5.12–13 | R5_RECORD_LINKAGE_METHODS.md | Exact clearing witness, source/policy/receipt/proof binding, authorization/privacy limits? |
| Related work | R0_ADJUDICATION.md and NOVELTY_RESOLUTION.md | Identification, provenance, robust network and proof precedents; search completeness and candidate claims? |

## Independent disposition required (no substitute by developer)
- Financial/domain reviewer: independently justify scope, true obligation definition and external resource semantics, identify real missing/correlated sources, review model and financial applicability. Accept, request revision or reject each assumption and negative control.
- Mathematical reviewer: check threshold identifiability proof, clearing uniqueness, exact monotonicity/aggregate-cap bounds, finite topology enumeration, graph worst-case fault logic, and all adversarial witnesses. Do not interpret an identified interval as a loss distribution.
- Cryptographic reviewer: check key trust/rotation assumptions and canonical encoding, source/manifest/epoch/receipt binding and exact arithmetic, Ristretto255 proof, private openings, public-vs-authorized statement gap; no full record-level zero-knowledge proof and no security audit yet.
- Statistical reviewer: check R1 support truth/reference, candidate primary R2 comparison, cluster dependence and risk–coverage trade-offs, practical margins, denominator/exclusions, selection bias, power/finite-sample design, stopping/deviation rules. Development panels overlap and are already exposed. No use of R5 results for new confirmatory endpoint selection without prospective review.
- Literature second reader: finish R0 full-text adjudication and competing-work scope, document inaccessible sources; accept narrowed contributions only if evidence warrants. No first-ever claims.

Review response template (one per reviewer): role/identity; independence/conflicts; reviewed commit and manifest SHA; reproduction output hash; specific findings by artifact/claim; severity; required changes; disposition (accept within scope / revise / reject); date/signoff. All responses currently outstanding.

## R3/R4/R6 hard gates
R3 review package already exists in R3_PROTOCOL_REVIEW.md and R3_DESIGN_DRAFT.md. R5.10–14 does not alter its primary outcome, calibrations or margins. Before generating a fresh R3 pilot root, complete independent R0/R1/R2/reference/crypto and statistical protocol reviews, select/justify primary pair, estimands, target margins, sample design and ambiguity policy; record approval and code/protocol hash. Only then commit a fresh disjoint root before generation, with participant-approved protocol and no old data relabeled. Separate pilot root from confirmatory root, do not generate or inspect confirmatory root until R4 preregistration and approved power analysis; hold out all earlier exposed data. R4 and R6 remain HOLD. R5 development package may be reviewed now; formal completion is separate. No R3 fresh pilot, R4 registration/confirmation, external reproduction or publication has occurred.
