# Artifact layout and migration status

## Current repository layout

```text
.
├── .github/workflows/profilecontrol-checks.yml
├── README.md
├── archive/
│   ├── ProfileControl_README.txt
│   ├── SOURCE-INTEGRITY.md
│   └── SHA256SUMS.canonical.txt
├── certificates/
│   ├── README.md
│   └── PAYLOAD-MANIFEST.md
├── docs/
│   ├── problem.md
│   ├── dual-certificate-reduction.md
│   ├── REDUCTION-canonical.md
│   ├── REPRODUCIBILITY-canonical.md
│   ├── bundle-provenance.md
│   └── verification-status.md
├── lean/
│   └── ProfileControl.lean
└── verification/
    ├── certify_reduced.py
    ├── certify_stages.py
    ├── replay_stages_individually.py
    ├── verify_analytic.py
    ├── verify_profilecontrol_low_regime.py
    ├── verify_profilecontrol_intermediate_branch.py
    └── verify_profilecontrol_high_regimes.py
```

## Migration status

Imported and hash-checked: seven canonical Python source files, the Lean skeleton, pinned Python requirements, package README, reduction note, reproducibility note, and Lean status note.

Still held in the verified Library ZIP rather than GitHub:
- `replay_certificates.py`;
- `cert_I1.json`, `cert_I2.json`, `cert_II.json`, `cert_III.json`.

The payload inventory and hashes are recorded in `certificates/PAYLOAD-MANIFEST.md`. Source blob IDs and SHA-256 values are in `archive/SOURCE-INTEGRITY.md`.

## Migration rules

1. Preserve original files byte-for-byte.
2. Record SHA-256, byte size, source, and date for each imported artifact.
3. Keep generated outputs separate from source inputs.
4. Pin the exact command, toolchain, and dependency versions for each replay.
5. Distinguish stage-separated replay from combined replay.
6. Mark missing dependencies and unreplayed artifacts as MISSING or UNVERIFIED.
7. Do not claim a clean-checkout reproduction until that exact path has run.
