# ProfileControl

Rigorous optimal-control analysis of a constrained state-space problem. The project combines an exact primal–dual framework, algebraic regime characterization, rational interval verification, and Lean formalization.

## Repository status

This repository is the canonical home for the ProfileControl project. It contains the project documentation, seven byte-matched Python source files, the byte-matched Lean skeleton, Python dependency pins, provenance records, and a CI workflow. The exact Krawczyk replay verifier and four large certificate payloads remain in the verified Library bundle rather than this checkout; Lean has not been compiled.

See:
- [Mathematical problem and established identities](docs/problem.md)
- [Primal–dual reduction](docs/dual-certificate-reduction.md)
- [Lean objective and certificate identity proof plan](docs/lean-identity-proof-plan.md)
- [Verification ledger and open obligations](docs/verification-status.md)
- [Recovered bundle provenance](docs/bundle-provenance.md)
- [Source integrity audit](archive/SOURCE-INTEGRITY.md)
- [Certificate payload inventory](certificates/PAYLOAD-MANIFEST.md)
- [Artifact layout and migration rules](docs/artifact-layout.md)

## Verification policy

Every result must be labeled by what was actually checked:
- **PROVED** — a mathematical argument or formal theorem is complete.
- **REPLAYED** — a specified verifier was executed successfully on the stated inputs.
- **CHECKED** — an independent exact/symbolic calculation passed, with its scope stated.
- **MISSING** — a required artifact or proof is not present.
- **UNVERIFIED** — evidence is incomplete, unavailable, or not reproducible from this checkout.
- **ABSTAIN** — no conclusion is asserted.

A successful stage replay is not a global theorem. A script passing in an existing environment is not proof of clean-checkout reproducibility. Solver status alone is never a certificate.

## Current scope

The optimization problem, universal objective identity, low-load branch, and exact interval/analytic evidence are documented. All four Krawczyk stages have freshly passed separately (613/613 records); a combined one-process replay timed out and is not claimed as a pass. The global primal–dual assembly and Lean obligations remain open.

## Continuous integration

The current GitHub Actions workflow runs Python compilation and the four imported standalone/analytic verifiers. It does not run the Krawczyk stage replay because the exact replay source and four certificate payloads are not yet in this checkout, and it does not build Lean.

## Reproducibility

Do not report this repository as fully reproducible until:
1. all required source and certificate inputs are present;
2. hashes and versions are pinned;
3. the documented commands run from a clean checkout; and
4. the Lean project has a pinned toolchain and a successful build.
