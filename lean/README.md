# Lean formalization

This directory is reserved for the Lean development and pinned Lake project. The conditional mathematical skeleton is now present at `ProfileControl.lean`. It has not been compiled in this checkout.

Open obligations include adding the missing beta parameter and explicit pointwise residual-kernel relation to Certificate, deriving rather than assuming Certificate.identity, completing the hinge-kernel integration argument and global primal–dual assembly, and pinning lean-toolchain/lakefile/lake-manifest followed by a successful clean build. See [the identity proof plan](../docs/lean-identity-proof-plan.md).

The hinge-kernel route is a proof plan, not a compiled theorem. Do not add sorry or axioms to make the build appear complete.
