# Lean formalization

The conditional mathematical skeleton is present at `ProfileControl.lean`. The repository now pins Lean 4.37.1 in `lean-toolchain` and Mathlib 4.37.1 in the root `lakefile.lean`. The separate Lean workflow runs `lake update`, then the build, axiom audit, and Lean checker. The initial dependency-resolution step passed; the first corrected build is pending.

Open obligations include adding the missing beta parameter and explicit pointwise residual-kernel relation to Certificate, deriving rather than assuming Certificate.identity, completing the hinge-kernel integration argument and global primal–dual assembly, and committing the generated `lake-manifest.json` followed by successful clean build and audit runs. See [the identity proof plan](../docs/lean-identity-proof-plan.md).

The hinge-kernel route is a proof plan, not a compiled theorem. Do not add sorry or axioms to make the build appear complete.
