# R3.2b/d review disposition and reproduction

2027-01-01 ET. This packet supplements R3.2a/c, not a replacement for its original frozen snapshot. Review R32a/c at commit cb2e552f3c8a1489a73af8285e17e0e56eaeec76; the old R32_REVIEW_MANIFEST is not intended to match this edited checkout. R3.1 and frozen R5.14 commits remain unmodified. No fresh root, prospective data, paid resource, commercial deployment, merge or external sign-off.

- R3.2b: targeted prior-art extraction, PPoL v1 substantive sections and LPOR artifact/venue evidence accessible. LPOR and FinAbstain direct full texts, final version adjudication, exhaustive retrieval and independent second reader still open; N6–N8 unresolved.
- R3.2d: proposed exact-count calibration function (fixed rule, not fitted), conservative IUT plan with three bounded cluster means, exact deterministic mathematical probability enumeration over six explicitly artificial laws x three hypothetical n. No new case generation or randomness; no approved threshold, margin, power or sample size. Coverage equivalence test remains a separate proposal subject to power/design approval.
- Artifact comparisons remain conceptual/domain-adapter plans; code not downloaded or run. No empirical benchmark of external methods at equal coverage; equivalent achieved coverage must be prespecified and validated prospectively, not inferred from calibration.
- External independent roles and return-form requirements from R32_INDEPENDENT_REVIEW_PACKET.md remain required; no reviewer added. R3.3 protocol lock, R3.4 prospective pilot, R4 confirmation and formal R5/R6 remain HOLD.

## Reproduction (existing environment, no external data)

From atlas:
```sh
PYTHONPATH=src python -m atlas_assurance.r32bd_manifest
PYTHONPATH=src python -m atlas_assurance.r32_design > /tmp/r32bd-design.json
cmp /tmp/r32bd-design.json research/R32_HYPOTHETICAL_JOINT_DESIGN.json
PYTHONPATH=src python -m unittest discover -s tests -p test_r32_design.py -v
PYTHONPATH=src python -m unittest discover -s tests -v
```
Manifest covers listed ATLAS contents, not external provenance, absence of extra files or independent approval. Use exact reviewed Git commit, not movable branch. Record independent reviewer response per prior packet.

Historical manifest handling: the previous R32a/c unit test required its frozen manifest to match the current checkout. That is inappropriate after subsequent manuscript/protocol edits. Preserve the exact original manifest, validate its 185 listed blobs against the immutable original commit, and make both manifest-verifier unit tests fixture-based. The explicit snapshot-verification commands remain necessary, including current 194-file verification; do not rewrite the older manifest to conceal changes.

## Internal run record

- Complete local suite: 161 tests passed, no failures or errors (78.088 s). Initial run exposed the historical-manifest checkout assumption described above; corrected and reran the full suite.
- Frozen historical manifests: 166 R5 files and 185 R32a/c files verified at their original Git snapshots; current 194-file manifest verified separately.
- Exact hypothetical design JSON replay covered by the test suite; SHA-256 `88469cf426965308265b7b740537061a34fdb4df9d8b424654842f518b5755d7`.
- This is internal implementation validation only; statistics, numerical margins, sample size, source coverage and novelty conclusions have not received independent reviewer approval.
