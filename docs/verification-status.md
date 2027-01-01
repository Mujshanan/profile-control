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

**Status: INCOMPLETE / NOT BUILD-VERIFIED.**

Known obligations:
1. Prove Certificate.identity rather than retaining it as a structure field or hypothesis.
2. Formalize the hinge-kernel representation and the integration/linearity argument.
3. Import or reconstruct the Regime I–III Krawczyk certificate payloads and replay them in the Lean-facing development, where required.
4. Complete the unified primal–dual certificate assembly across regimes.
5. Pin lean-toolchain, lakefile, and lake-manifest, then run a clean build.

The hinge-kernel reduction is a proof plan, not a compiled Lean theorem:
\(H_t(h)=\max(t-h,0)\), \(G(u,t)=\int_0^4H_t(h)u(h)\,dh\), with the proposed residual kernel
\(\phi=K-a_+H_{T_+}+a_-H_{T_-}-\mu H_4\).
The intended proof integrates a pointwise certificate identity. Mathlib lemma names and the common-interval representation still need to be checked in a pinned environment.

## Completion estimate

No single percentage is assigned to the whole project: mathematical regime coverage, certificate replay, source migration, and Lean formalization are different workstreams. A single aggregate number would conceal the still-missing global theorem and build.

Suggested independent tracking:
- Mathematical low-load branch: established for the stated interval.
- Interval replay: all 613 recorded stage items individually replayed; combined orchestration unresolved.
- Standalone low/intermediate/high verifiers: PASS from extracted canonical bundle; clean-checkout reproduction pending.
- Lean proof: incomplete.
- Canonical repository migration: documentation scaffold, Lean skeleton, three standalone verifiers, stage replay driver, dependency pins, and provenance manifests imported; core Krawczyk replay/generator sources and large certificate payloads still pending.

## Next critical tasks

1. Recover and inventory the canonical source archive and certificate payloads.
2. Copy artifacts without rewriting them; preserve original SHA-256 hashes and record provenance.
3. Add exact replay commands and dependency/environment pins.
4. Pin the Lean toolchain and build the current Lean sources.
5. Replace the Certificate.identity assumption with the hinge-kernel proof.
6. Prove the missing global regime assembly, then run an independent clean-checkout audit.
