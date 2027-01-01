# M10 clean-package reproduction and handoff

Analysis snapshot remote commit `3e4f215a8306cbec9d288dd945bcda803566058d`, Git tree `a227edfac3f59372a7588ace19efa29e5db4283e`. The same tree was exported via git archive from local commit dbc822994a63fcb024ca89e15aec5e510fb4b46f before remote commit; remote fetch verified identical tree, local branch synchronized via pull. This is an explicitly scoped local reproduction, not an independent external reviewer. Release manifest M10_REPRODUCTION.json includes 87 source-snapshot files by relative path, SHA-256 and bytes. It intentionally does not self-hash or claim to include the later release/status documents.

Clean archive reproduction, Python 3.12.16, libsodium 1.0.18, same environment: 84/84 tests; M2, M3, M4 example bundles each 12 cases; new randomized proofs verified and exact state/error counts and paired statistics matched for 128 development and 128 pilot cases; all 144 rational clearing cases and historical M1 summary and modeled scenarios reproduced. Timing, random proof transcripts and process RSS are not deterministic or compared byte-for-byte. Restricted market reacquisition and blend hash match in M9 separately; the archive requires no market input or raw bank/Ethereum logs. No externally independent implementation/reviewer, clean-machine dependency installation, original full raw M1 reacquisition or M7 confirmatory experiment.

## Reproduce

Use the source snapshot commit above. From a clean Linux environment with Python 3.12, libsodium 1.0.18 or compatible Ristretto255 symbols (system dependency, e.g. libsodium23 on Debian-family systems), and Python dependencies in requirements.txt:

```sh
git clone https://github.com/Datascifer/fraudML.git
cd fraudML
git checkout 3e4f215a8306cbec9d288dd945bcda803566058d
python -m pip install -r atlas/requirements.txt
PYTHONPATH=atlas/src python atlas/src/reproduce.py --atlas atlas \
  --source-commit "$(git rev-parse HEAD)" --source-tree "$(git rev-parse HEAD^{tree})"
```

The script repeats proof runs with fresh CSPRNG openings/nonces and sample root already disclosed in pilot results. It checks pilot root hash, deterministic count/statistics rather than proof randomness, and reports file manifest and local process/dependency context. Reproduction manifest checked from archive. A clean clone has the same source tree but output metadata commit SHA and current system versions may differ. Pre-release output source_commit reflects the local equivalent snapshot, not a remote object ID. No external raw source or private credentials are necessary for this local reproduction. To independently reproduce M1, use documented acquisition (15+ GB), verify source inventory/licensing, and redo all preprocessing. To reproduce optional market values, explicitly acknowledge noncommercial usage, acquire matching source hashes outside Git and use market_context.py; do not publish restricted records.

M10 partial: local reproducibility package complete, independent reproduction and confirmation-dependent full release are not complete. Do not issue a final thesis release or tag representing peer-reviewed confirmation.
