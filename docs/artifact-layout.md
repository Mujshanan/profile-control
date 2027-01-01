# Artifact layout and migration rules

The repository is being populated incrementally. Directories below are the intended organization; absent source payloads must not be represented by placeholder claims that they have been migrated.

## Intended layout

\`\`\`text
.
├── README.md
├── docs/
│   ├── problem.md
│   ├── verification-status.md
│   └── artifact-layout.md
├── certificates/
│   └── README.md
├── verification/
│   └── README.md
├── lean/
│   └── README.md
└── archive/
    └── README.md
\`\`\`

## Migration rules

1. Preserve original files byte-for-byte whenever possible.
2. Record SHA-256, byte size, source location, and date for every imported artifact.
3. Keep generated outputs separate from source inputs.
4. Record the exact command, toolchain, and dependency versions for each replay.
5. Distinguish an individual stage replay from a combined run.
6. Mark missing dependencies and unreplayed certificates as MISSING or UNVERIFIED; do not infer success.
7. Do not claim a clean-checkout reproduction until it has actually been run.

## Known source bundle

A prior consolidated Library bundle was recorded with SHA-256:

\`d68925f6e973d4cb745aa00fde614ee35b03dc1ce463d9eca65732422d2fba01\`

It was described as \`/ProfileControl/profilecontrol-canonical-verification-bundle-2027-01-01.zip\` and included the original source archive, standalone verifiers, replay driver, README, and hash manifest. The original source archive was recorded with SHA-256:

\`c18f74ec98d319e6e2d1445d186aedeacf476951b9a72203de882ed9be59ee6f\`

These hashes are provenance references only. The files have **not** yet been imported into this GitHub checkout, and their current availability must be confirmed before migration.

## Import checklist

- [ ] Locate the exact Library bundle and confirm its hash.
- [ ] Extract into a staging area without modifying source bytes.
- [ ] Compare every extracted file against the included manifest.
- [ ] Classify inputs, source code, generated certificates, logs, and outputs.
- [ ] Import in small, reviewable commits.
- [ ] Re-run documented verifiers from a clean checkout.
