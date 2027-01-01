# Canonical bundle provenance

## Recovered bundle

Library file: `/ProfileControl/profilecontrol-canonical-verification-bundle-2027-01-01.zip`

- Size: 21,985,476 bytes
- SHA-256: `d68925f6e973d4cb745aa00fde614ee35b03dc1ce463d9eca65732422d2fba01`
- All 17 entries in its canonical SHA-256 manifest passed `sha256sum -c` after extraction.
- The bundle also contains Python bytecode caches; these generated files are excluded from Git.

## Imported into GitHub

The following seven Python sources were imported byte-for-byte and checked against the canonical manifest:

- `verification/certify_reduced.py`
- `verification/certify_stages.py`
- `verification/verify_analytic.py`
- `verification/verify_profilecontrol_low_regime.py`
- `verification/verify_profilecontrol_intermediate_branch.py`
- `verification/verify_profilecontrol_high_regimes.py`
- `verification/replay_stages_individually.py`

Also byte-identical to the bundle copies:
- `lean/ProfileControl.lean` (source integrity verified; not compiled)
- `requirements.txt`
- `archive/package-README.md`
- `archive/ProfileControl_README.txt`
- `docs/REDUCTION-canonical.md`
- `docs/REPRODUCIBILITY-canonical.md`

See [the source integrity audit](../archive/SOURCE-INTEGRITY.md) for sizes, SHA-256 digests, and Git blob IDs.

## Retained in the Library bundle, not imported into GitHub

- Exact replay implementation: `replay_certificates.py`, 11,757 bytes, SHA-256 `27b3436f11a11f753984579607a21bbe14094d577a855324c50fa34ad3e0e444`.
- Certificate payloads `cert_I1.json`, `cert_I2.json`, `cert_II.json`, and `cert_III.json`; see [payload manifest](../certificates/PAYLOAD-MANIFEST.md).

A non-identical replay-verifier copy was removed. The exact file remains in the verified bundle, not in GitHub `main`.

## Replay results from the extracted bundle

Fresh exact stage-separated runs passed:
- I1: 210/210
- I2: 210/210
- II: 171/171
- III: 22/22

Total: **613/613**. The combined single-process replay timed out in the available execution window and is not marked PASS. This does not invalidate the four independently passing stage runs.

The low-load, intermediate-branch, high-regime, and analytic verifiers also passed. All eight Python scripts in the bundle passed `py_compile`.

## Scope boundary

The original source archive is separately identified by SHA-256 `c18f74ec98d319e6e2d1445d186aedeacf476951b9a72203de882ed9be59ee6f`; it is not a member of the recovered bundle ZIP. Do not infer that the recovered ZIP contains every file from that separate archive.

The imported Lean skeleton has not been compiled. No pinned Lean toolchain/Lake project is present, and `Certificate.identity` remains an explicit proof obligation. The GitHub Actions workflow currently checks the imported Python source set and four standalone/analytic verifiers only; it does not replay the four JSON payloads or build Lean.

