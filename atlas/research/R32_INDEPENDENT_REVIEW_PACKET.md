# R3.2c — Independent review package and disposition gates

Date: 2027-01-01 ET. Prepared internally; no reviewer identities, signatures, acceptances or external contact fabricated. Do not merge, register, generate a fresh seed/root, run R3 prospective pilot or R4 confirmation. Original R5.14 frozen commit 02e43d698b3695a4adf29cc2185c5b2ef4a09e1b and R3.1 commit b7f2fb61232474517e1cf2a7d59c3be1bcfea09b stay separately reproducible. R3.2 source package hash manifest records exact files for review; reviewer must also identify the actual checked-out commit/tree from the draft PR, not just its branch.

## Review queue

| ID | Required expertise | Artifact / question | Closure evidence |
|---|---|---|---|
| C1 (blocking) | Independent applied cryptographer | R32_PROOF_SPEC, policy_v2.py, group.py, proof.py. Does the five-range public statement enforce the cap without modular wrap given stated assumptions? Check soundness, hiding, OR/FS composition, generator derivation, entropy, malformed inputs, canonical encodings, key and version pinning. | Written review of exact commit and independent rerun, adverse findings disposition; stronger claim only within accepted statement. |
| C2 (blocking) | Crypto/security engineer | audit_v2.py, record_risk_v2.py and R5 packet. Can a public proof validate unrelated endpoints; is authorized evidence replay correct and downgrade fail-closed? | Reproduce wrong-aggregate rejection, v1/v2 refusal, source/policy/clearing binding; document out-of-scope real authorization, source truth, side channels/DoS. |
| F1 (blocking) | Financial accounting/risk specialist plus mathematical reviewer | R31_FINANCIAL_REVIEW, R5 methods; scope, resource eligibility, caps, actual liability completeness, settlement model, hidden reliance, whole vs row reference, exact clearing and identification. | Written assumption-by-assumption disposition, review of admissibility oracle leakage and limits, supported wording only. |
| S1 (blocking) | Independent statistician | R31_STATISTICAL_REVIEW, revised R3 protocol. Prespecify target population/design weighting, pair, non-inferiority/coverage/utility gates, primary direction claims, clustering, sample-size/power, calibration split, missingness, multiplicity, interval and stop rule. | Written signed-off protocol draft before new root; numerical design decisions justified independent of exposed outcomes. |
| L1 (blocking novelty/confirmation) | Independent literature second reader | R0 and R31_LITERATURE_REVIEW, NOVELTY_RESOLUTION. Full text LPOR/FinAbstain and network/verification comparators, version/access, eligibility/exclusions, evidence of overlap. | Independent extraction/adjudication, unresolved exceptions and nuanced claims; no first-ever assertion. |
| R1 (blocking) | Independent reproducibility reviewer | R5 original manifest/replay, R31 sensitivity JSON, R32 validation JSON and manifest. | Clean checkout hashes, recorded environment/dependencies, command logs and outcomes; confirm results without modifying source or relying on author-produced output alone. |

No reviewer is assigned automatically. One reviewer may cover more than one role only with documented competence and independence; authors/developers cannot sign off as independent. Disclose conflicts including employment, financial exposure and contribution. Reviewer sign-off may be a signed record or traceable institutional acknowledgement, not necessarily cryptographic signature; do not equate a signature with technical correctness.

## Reviewer run instructions (offline, no paid resources)

1. Obtain authorized repo access. Check out exact R3.2 draft PR head without merging; record commit/tree and environment. No restricted raw data required. Install project dependencies from repository requirements per README; use compatible system libsodium. Review dependency versions/availability; no network/data acquisition required for reproduction after setup.
2. Verify file hashes in R32_REVIEW_MANIFEST.json by running `python -m atlas_proofs.r32_review_manifest` under `PYTHONPATH=src` from atlas. Hashes identify contents, not provenance or independent validation. Do not compare R5 manifest against newer working tree. For R5.14, extract original immutable commit and follow original R5 review packet.
3. Replay R32 proof JSON byte-for-byte and run full unittest suite. Randomized proof material is not persisted; only deterministic verdicts/sizes. Replay R31 sensitivity using existing development panel, no new seeds. Inspect failure cases, not just final count. Read mathematical relation section and independently examine bounded arithmetic, input schema, signed context, exact endpoint linkage, dependency model, oracle/reference and negative controls.
4. Independently attempt falsification on fixed synthetic protocol test cases (not prospective experimental samples). Do not create/examine a fresh confirmatory/pilot root or change experimental design on observed data. No actual institution keys or data, live execution, spend, or commercial deployment.
5. Complete disposition record below; share through approved repository review or institutional process. Keep sensitive details outside public Git; use non-sensitive evidence summary and pointer if authorized.

## Reviewer return form (blank; copy once per review)

- Review ID(s):
- Reviewer name/institution, expertise and independence:
- Conflicts and role:
- Reviewed exact commit and tree / date / environment:
- Material and commands independently inspected/executed:
- Hash/replay/test evidence (attach logs or authorized reference):
- Claim or requirement reviewed:
- Finding(s) with file/line/reference and independently reproduced counterexample if any:
- Severity: blocking / major / minor / observation
- Disposition: accept / changes required / insufficient evidence / out of scope
- Assumptions, limitations and unresolved questions:
- Required remediation and closure evidence:
- Reviewer acknowledgement/signature and date:
- Author response, remediation commit, retest:
- Reviewer re-review disposition/date:
- Remaining blockers:

## Gate order

1. Complete C1/C2; patch/re-review blocking findings or narrow/delay the stronger claim. Preserve v1 compatibility but no fallback on v2 paths.
2. F1, S1, L1, R1 complete; R3.2b targeted full texts and R3.2d prospective numerical protocol remain open. No novelty first-ever claims, no unsupported external replication/security claim.
3. Obtain explicit user approval of resolved reviewer dispositions and a genuinely prospective protocol lock (R3.3), including pre-specified holdout and no root reuse. Only then request authorization for R3.4 development of new prospective data, independent of exposed panel; R4 remains gated by pilot/registration acceptance, R5 formal and R6 publication remain open.

## Current internal disposition

C1/C2: new profile prototype, deterministic checks passed; requires independent review. F1/S1/L1/R1: independent work not completed. Economics and uncertainty findings unchanged: the hidden shared source control still produces an authorized mathematically consistent but economically wrong loss. This is a critical negative control, not a bug masked by a tighter cap. No reviewer responses yet; no prospective gate closed.

## Internal validation execution record

- Final internal code/test run: Python 3.12.16, cryptography 50.0.0, libsodium 1.0.18, Linux x86_64; 155/155 tests passed (64.203 s, including four new unit tests). No independent reviewer executed these runs.
- Fixed outcome replay is byte-identical in the test suite (57 specified checks), SHA-256 of R32_PROOF_VALIDATION.json: 389ba3cc020b6b91eb6d253f6fc5c3819ce42de062ee0762ac6fd25b1c275b4a. Scalar boundary grid: 72 cases. Positive reconciled reserve replay accepted, invalid signature and wrong mode rejected.
- Original R5.14 commit manifest checked by this internal execution against its Git blobs: 166/166 matched; legacy proof, audit and network record-risk modules unchanged. R32 manifest covers 185 listed files; exact commit anchors its bytes. It does not assert absence of unlisted local files. This execution record is a documentation-only addition after the final test run; regenerated manifest then verified separately.
