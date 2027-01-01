# Lean formalization

The conditional mathematical skeleton is present at `ProfileControl.lean`. The repository now pins Lean 4.37.1 in `lean-toolchain` and Mathlib 4.37.1 in the root `lakefile.lean`. The committed `lake-manifest.json` locks Mathlib and all transitive dependencies. The separate Lean workflow builds directly from that lock, then runs an axiom audit and Lean checker. The first build attempt stopped before compilation because the library was not marked as a default target; that target is now configured, and a clean-checkout rerun is pending.

Open obligations include adding the missing beta parameter and explicit pointwise residual-kernel relation to Certificate, deriving rather than assuming Certificate.identity, completing the hinge-kernel integration argument and global primal–dual assembly, and passing the clean-checkout build, axiom audit, and Lean checker with the committed lock file. See [the identity proof plan](../docs/lean-identity-proof-plan.md).

The hinge-kernel route is a proof plan, not a compiled theorem. Do not add sorry or axioms to make the build appear complete.
