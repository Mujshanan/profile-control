# Verification status

Last consolidated: 2027-01-01.

This ledger records the strongest supported status without promoting partial evidence into a global result.

## Mathematical results

| Item | Status | Scope / qualification |
|---|---|---|
| Objective identity | PROVED as a mathematical reduction; Lean proof still open | For admissible states, the objective reduces to endpoint values: \(J=G(1)-G(2)+G(4)\). |
| Global weak concavity of the value function | PROVED | Follows from convexity of the feasible set and linearity of the objective. |
| Strict global concavity | DISPROVED | The first value branch is linear. |
| Low-load value branch | CHECKED | \(C(\Gamma)=3\Gamma\) for \(0\le\Gamma\le1/8\), and \(C(\Gamma)=\Gamma+\sqrt{2\Gamma}-1/4\) for \(1/8\le\Gamma\le\Gamma_0\). |
| Transition endpoint | CHECKED | Quartic \(4b^4-8b^3-11b^2-3b+9=0\); admissible root isolated in \([0.688829199973,0.688829199974]\). |
| Global unified primal–dual theorem | MISSING | No complete assembly covering all regimes is established in this checkout. |

## Rational interval replay

Recorded individual stage results:

| Stage | Replayed records | Result |
|---|---:|---|
| I1 | 210 / 210 | REPLAYED |
| I2 | 210 / 210 | REPLAYED |
| II | 171 / 171 | REPLAYED |
| III | 22 / 22 | REPLAYED |
| **Total** | **613 / 613** | **All individual stage replays passed** |

Important qualification: the combined orchestration timed out. Therefore, do not describe the combined run as passed. The individual stage results do not by themselves establish global completeness or clean-checkout reproducibility.

The three standalone low/intermediate/high-regime verifiers were rerun successfully from the recovered canonical bundle in the current working environment. They confirm the low-load control and endpoint quartic, the corrected intermediate-branch bound and matching feasible control, and the declared Regime V–VI symbolic/endpoint identities. The archived analytic verifier for regimes IV–VI also passed in its recorded environment. These checks are separate from the Krawczyk stage replay and Lean proof; they have not yet been rerun from a clean GitHub checkout.

## Lean formalization

**Status: BUILD, INDEPENDENT CHECKER, AND AXIOM AUDIT PASSED on commit `937121e6` (run #53169271725); mathematical formalization remains incomplete.**

Known obligations:
1. Replace the assumed Certificate.identity with a derived theorem: add the missing beta parameter and an explicit pointwise kernel_identity tying phi to K and the hinge kernels, then integrate it using Feasible.mean. See [the Lean identity proof plan](lean-identity-proof-plan.md).
2. Prove the integral hinge representation `GOf u t = ∫_[0,4] max (t-h) 0 * u h` for `t ∈ [0,4]`; then derive the certificate identity by integrating `kernel_identity` and cancelling `beta` with `Feasible.mean`.
3. Import or reconstruct the Regime I–III Krawczyk certificate payloads and replay them in the Lean-facing development, where required.
4. Complete the unified primal–dual certificate assembly across regimes.
5. Keep the Lean checks green on subsequent changes. On clean-checkout run [#53168777756](https://github.com/Mujshanan/profile-control/actions/runs/53168777756), the following all passed on commit `cf30fab9`: `lake build --wfail`; bundled `leanchecker` with explicit module prefix `ProfileControl`; and `axiom-audit`, which audited 102 declarations under `ProfileControl` and found all dependencies within `[propext, Classical.choice, Quot.sound]`. The follow-up change added `K_eq_hinge_kernels` to the source; [run #53169031152](https://github.com/Mujshanan/profile-control/actions/runs/53169031152) is the clean-checkout validation of that new theorem.

The pointwise objective kernel decomposition is expressed as `K_eq_hinge_kernels` in `ProfileControl.lean`. It compiled in clean-checkout run #53169271725. The integral representation of each hinge by `GOf` remains open. A source audit also found that `Certificate` still assumes `identity` without a field constraining `phi` to the residual-kernel formula, and omits `beta`, whose integral vanishes only by the mean-zero feasibility condition. The schema repair and integration route are recorded in [lean-identity-proof-plan.md](lean-identity-proof-plan.md).

\(H_t(h)=\max(t-h,0)\), \(G(u,t)=\int_0^4H_t(h)u(h)\,dh\), with the proposed residual kernel
\(\phi=K-a_+H_{T_+}+a_-H_{T_-}-\mu H_4\).
The intended proof integrates a pointwise certificate identity. The relevant interval-integral API names have been checked against current Mathlib documentation. The common-interval lemma route is still only a proof plan; it has not been implemented or compiled.

## Completion estimate

No single percentage is assigned to the whole project: mathematical regime coverage, certificate replay, source migration, and Lean formalization are different workstreams. A single aggregate number would conceal the still-missing global theorem and build.

Suggested independent tracking:
- Mathematical low-load branch: established for the stated interval.
- Interval replay: all 613 recorded stage items individually replayed; combined orchestration unresolved.
- Standalone low/intermediate/high verifiers: PASS from extracted canonical bundle; clean-checkout reproduction pending.
- Lean proof: incomplete; clean-checkout `lake build --wfail` passed on run #53168270250; `leanchecker` target mapping is being corrected; axiom audit not yet run to completion.
- Canonical repository migration: exact reduced Krawczyk engine, stage generator, analytic verifier, three standalone verifiers, stage driver, Lean skeleton, dependency pins, canonical documentation, and provenance manifests imported; exact replay verifier and four certificate payloads still pending.

## Next critical tasks

1. Recover and inventory the canonical source archive and certificate payloads.
2. Copy artifacts without rewriting them; preserve original SHA-256 hashes and record provenance.
3. Add exact replay commands and dependency/environment pins.
4. Complete the clean-checkout build, independent Lean checker, and axiom audit with explicit `ProfileControl` module targeting.
5. Replace the Certificate.identity assumption with the hinge-kernel proof.
6. Prove the missing global regime assembly, then run an independent clean-checkout audit.


## Repository migration checkpoint (2027-01-01)

Canonical source integrity:
- Seven Python source files now in `verification/` match the canonical bundle's recorded SHA-256 values.
- `lean/ProfileControl.lean` matches the archived Lean skeleton source.
- `requirements.txt` matches the archived dependency pins.
- The canonical reduction, reproducibility note, and Lean status note are preserved in the repository.

Execution checkpoint from the extracted canonical bundle:
- `py_compile`: all eight archived Python scripts passed.
- Standalone low-load, intermediate-branch, high-regime, and analytic verifiers: all passed.
- Fresh individual Krawczyk replay attempt: I1 passed (210 records); I2 timed out. Earlier recorded stage-by-stage evidence remains I1 210/210, I2 210/210, II 171/171, III 22/22. No fresh combined or clean-checkout pass is claimed.

Still missing from GitHub `main`:
- `replay_certificates.py` (exact byte-identical source transfer pending);
- `cert_I1.json`, `cert_I2.json`, `cert_II.json`, `cert_III.json` (large original payloads);
- successful clean-checkout Lean build, axiom audit, and Lean checker.

Completion percentages are tracked by workstream rather than summed: canonical docs/source verification is complete for the imported artifacts; replay-source and certificate-payload migration remain incomplete; Lean build and global primal-dual theorem remain open.


## GitHub Actions baseline (2027-01-01)

The first run of the repository workflow completed successfully:

- Workflow: [ProfileControl checks, run #1](https://github.com/Mujshanan/profile-control/actions/runs/53163792522)
- Commit: `30228e3f27fb1e4703182e7d51d421d3b23d03dc`
- Result: **SUCCESS**
- Completed steps: dependency installation, `compileall`, low-load verifier, intermediate-branch verifier, high-regime verifier, and analytic verifier.

Scope restriction: this workflow does not replay Krawczyk certificates, because `replay_certificates.py` and the four certificate JSON payloads are absent from the GitHub checkout. It does not build Lean. The Actions pass therefore verifies only the imported Python source set and the four configured checks.


### Current CI workflow result

The path-filtered workflow configuration is active. Documentation-only pushes are ignored; source, requirements, and workflow changes still trigger verification. The latest workflow-configuration run passed:

- [ProfileControl checks, run #5](https://github.com/Mujshanan/profile-control/actions/runs/53163948275)
- Commit: `c7a58d31f27eeb7f468d5ddf4b2e6e32632fc7e8`
- Result: **SUCCESS**

The CI boundary is unchanged: imported Python compilation and four standalone/analytic verifiers only. No Krawczyk JSON replay and no Lean build are included.


## Fresh exact replay checkpoint (2027-01-01)

Using the recovered canonical bundle and its exact `replay_certificates.py`, all four independent stage invocations passed:

| Stage | Exact records | Result |
|---|---:|---|
| I1 | 210 | PASS |
| I2 | 210 | PASS |
| II | 171 | PASS |
| III | 22 | PASS |
| **Total** | **613** | **613/613 stage-separated PASS** |

The separate runs are fresh exact-arithmetic replays of the archived records, including Krawczyk boxes, sign bounds, differentiated enclosures, transition containment, and alpha tiling. The canonical payload hashes and sizes are listed in `certificates/PAYLOAD-MANIFEST.md`.

The combined one-process `replay_certificates.py` invocation timed out in the available execution window. Record this as **ABSTAIN / not completed**, not as a failed certificate and not as a combined PASS. The stage-separated result remains PASS for each of the four stages.

Fresh standalone executions also passed:
- `verify_analytic.py` — Regimes IV–VI symbolic identities and Bernstein sign checks.
- `verify_profilecontrol_low_regime.py` — low-load control, dual residual, quartic endpoint.
- `verify_profilecontrol_intermediate_branch.py` — replacement deficit bound and matching primal on ([1/8,\Gamma_0]).
- `verify_profilecontrol_high_regimes.py` — Regimes V–VI symbolic identities and endpoint matches.

All eight Python source scripts in the recovered bundle passed `py_compile`. These executions used the extracted bundle and the current environment; they do not establish exact dependency-version reproducibility or a fresh GitHub checkout replay, because the large certificate payloads and exact replay source are still not present in GitHub `main`.

### Current GitHub migration status

- Seven of the eight canonical Python scripts are imported and hash-checked in GitHub.
- The exact `replay_certificates.py` source remains in the verified Library bundle, not GitHub. The attempted non-identical copy was removed.
- Four payload JSONs remain in the verified Library bundle, not GitHub.
- The CI workflow passes the currently configured Python checks, but does not include certificate replay.
- Lean remains uncompiled, and `Certificate.identity` remains unproved.


## Lean verification update — 2027-01-01, run #53169271725

Commit: `937121e697363f4f899c437a33436542f814fb05`.

The clean-checkout workflow completed successfully:
- `lake build --wfail`: PASS (18,449 Lake jobs).
- Bundled `leanchecker` with module prefix `ProfileControl`: PASS.
- `axiom-audit`: PASS; 104 declarations under `ProfileControl`, all dependencies within `propext`, `Classical.choice`, and `Quot.sound`.

The newly added `K_eq_hinge_kernels` theorem is therefore build-verified. It proves only the pointwise decomposition of the objective kernel on `[0,4]`. It does not prove the integral representation of `GOf), remove `Certificate.identity), or establish the global value function.

Immediate Lean obligation: prove the common-interval hinge representation of `GOf` from its current definition as an integral over `[0,t]`. Then add `beta` and `kernel_identity` to `Certificate`, remove the assumed `identity` field, and derive the identity by integration. Do not report the certificate identity as proved until the revised source passes the same three checks.
