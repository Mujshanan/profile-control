# Lean formalization

The conditional mathematical skeleton is present at `ProfileControl.lean`. The repository now pins Lean 4.37.1 in `lean-toolchain` and Mathlib 4.37.1 in the root `lakefile.lean`. The committed `lake-manifest.json` locks Mathlib and all transitive dependencies. The separate Lean workflow builds directly from that lock, then runs an axiom audit and Lean checker. The first source build exposed an invalid `sSup` set-builder, which is now corrected. The next build reached the supremum upper-bound proof and exposed a missing `BddAbove` witness; that witness is now supplied in commit `4db1606529fc1bbba68a6f466d4df39be82579a5`. Clean-checkout run [#53168090030](https://github.com/Mujshanan/profile-control/actions/runs/53168090030) is testing the correction. No build, axiom-audit, or Lean-checker pass is claimed yet.

Open obligations include adding the missing beta parameter and explicit pointwise residual-kernel relation to Certificate, deriving rather than assuming Certificate.identity, completing the hinge-kernel integration argument and global primal–dual assembly, and passing the clean-checkout build, axiom audit, and Lean checker with the committed lock file. See [the identity proof plan](../docs/lean-identity-proof-plan.md).

The hinge-kernel route is a proof plan, not a compiled theorem. Do not add sorry or axioms to make the build appear complete.
