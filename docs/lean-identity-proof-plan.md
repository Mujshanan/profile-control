# Objective and certificate identity: Lean proof plan

## Status boundary

The objective identity is a mathematical reduction:
[
J(u)=G(u,1)-G(u,2)+G(u,4).
]
It follows from a direct kernel decomposition. The current Lean file does not prove it. In particular, the current `Certificate.identity` is a structure field assumed for each certificate, not a theorem derived from the certificate's data.

This note isolates the missing bridge. It is a proof plan, not a compiled Lean result.

## 1. Objective identity by hinge kernels

Define
[
H_t(h)=(t-h)_+=max(t-h,0).
]
For every (hin[0,4]),
[
K(h)=H_1(h)-H_2(h)+H_4(h).
]
The three ranges give:
- (0le hle1): ((1-h)-(2-h)+(4-h)=3-h);
- (1le hle2): (0-(2-h)+(4-h)=2);
- (2le hle4): (0-0+(4-h)=4-h).

For (tin[0,4]), the state definition is equivalently
[
G(u,t)=int_{[0,4]} H_t(h)u(h),dh,
]
because the hinge vanishes for (h>t) and equals (t-h) for (hle t). Integrating the kernel decomposition yields the objective identity. This argument uses only integrability of (u) on ([0,4]); the mean-zero constraint is not needed for this objective identity.

## 2. The actual missing certificate relation

The archived residual-kernel parameterization is
[
phi(h)=K(h)-eta-a_+H_{T_+}(h)+a_-H_{T_-}(h)-mu H_4(h).
]
Equivalently,
[
K(h)=phi(h)+eta+a_+H_{T_+}(h)-a_-H_{T_-}(h)+mu H_4(h).
]
After multiplication by (u) and integration, the (eta)-term vanishes by the feasibility condition (int_0^4u=0). The remaining hinge integrals are (G(T_+)), (G(T_-)), and (G(4)), giving
[
J(u)=int_0^4phi(h)u(h),dh+a_+G(u,T_+)-a_-G(u,T_-)+mu G(u,4).
]

The current `Certificate` structure has fields for `phi`, the multipliers, and contact points, but it has neither a `beta` field nor a pointwise equation connecting `phi` to `K) and the hinge kernels. Its `identity` field therefore assumes exactly the bridge that the formalization is meant to establish.

## 3. Minimal faithful schema repair

Add:
1. `beta : ℝ`;
2. a pointwise `kernel_identity` field asserting, for every (hin[0,4]),
   [
   K(h)=phi(h)+eta+a_+H_{T_+}(h)-a_-H_{T_-}(h)+mu H_4(h).
   ]

Remove the assumed `identity` field. Replace it with a theorem derived from `kernel_identity`, `Feasible.mean`, and the hinge-integral representation of (G). Do not replace the missing relation with another opaque certificate hypothesis.

## 4. Helper-lemma route

The proof can be separated into small reusable lemmas:

- **Hinge continuity and integrability.** (H_t) is continuous. Since (u) is integrable on the compact interval ([0,4]), the product (H_tu) is interval-integrable there.
- **Hinge representation.** For (tin[0,4]), prove
  [
  GOf(u,t)=int_{[0,4]}H_t(h)u(h),dh.
  ]
  One route converts the closed-interval integral to an interval integral, splits at (t), uses (H_t(h)=t-h) on ([0,t]), and uses (H_t(h)=0) on ([t,4]).
- **Certificate identity.** Integrate the pointwise `kernel_identity`; use `Feasible.mean` to cancel (etaint u); rewrite the three hinge integrals as the three state values.

Current Mathlib documentation exposes the relevant interval-integration tools: `intervalIntegrable_iff_integrableOn_Icc_of_le`, `IntervalIntegrable.continuousOn_mul`, `IntervalIntegrable.mono_set`, `intervalIntegral.integral_add_adjacent_intervals`, `intervalIntegral.integral_congr`, `integral_Icc_eq_integral_Ioc`, and `intervalIntegral.integral_of_le`. These names identify a plausible proof route; they do not establish that a proposed Lean script compiles against a project toolchain.

## 5. Closure conditions

The obligation is closed only when:
- `beta` and the exact pointwise kernel relation are represented in the certificate data;
- `Certificate.identity` is a proved theorem, not a structure field or axiom;
- the helper lemmas compile in a pinned Lean/Mathlib environment;
- the existing certificate construction is updated to supply the new data;
- the project builds from a clean checkout without `sorry`, `admit`, or added axioms.

## 6. Current execution boundary

The repository still has no pinned `lean-toolchain`, `lakefile`, or `lake-manifest`, and no Lean/Lake/Elan executable is available in the current execution container. The existing source is byte-matched to the archived skeleton but is not build-verified. Keep this obligation **OPEN / NOT BUILD-VERIFIED** until the project is pinned and built.


## 7. Verified pointwise-kernel milestone (2027-01-01)

The Lean source now contains `K_eq_hinge_kernels`, proving on `[0,4]` that
`K h = max (1-h) 0 - max (2-h) 0 + max (4-h) 0`.
This theorem passed a clean-checkout Lean 4.37.1 / Mathlib 4.37.1 run:
[GitHub Actions run #53169271725](https://github.com/Mujshanan/profile-control/actions/runs/53169271725), commit
`937121e697363f4f899c437a33436542f814fb05`.

The same run passed `lake build --wfail`, bundled `leanchecker` targeting
`ProfileControl`, and `axiom-audit` over 104 declarations (allowed dependencies
only: `propext`, `Classical.choice`, `Quot.sound`).

This closes only the pointwise kernel-decomposition item. The next unproved lemma
is the common-interval hinge representation of the current state definition:
`GOf u t = ∫ h in Icc 0 4, max (t-h) 0 * u h`, for `t ∈ Icc 0 4`.
The current `GOf` is still defined by integration over `Icc 0 t`; do not silently
change that definition to make the representation tautological. Prove the
equivalence using the interval bounds and integrability of `u). Once available,
the certificate identity can be derived by integrating `kernel_identity` and
using `Feasible.mean` to cancel the `beta` term.


## 8. Interval-splitting detail — correction and exact obligation

For (t\in[0,4]), the target state representation is
`GOf u t = ∫ h in Icc 0 4, max (t-h) 0 * u h`.

The proof must not claim that the original integrand `(t-h) * u h` vanishes on `(t,4]`; it generally does not. Only the hinge integrand `max (t-h) 0 * u h` vanishes there.

The measure-theoretic argument is:
1. Establish integrability on `Icc 0 4` of `h ↦ max (t-h) 0 * u h`. This must be derived from `Feasible.integrable` and boundedness/measurability of the hinge multiplier on the compact interval, or stated as a temporary lemma hypothesis and discharged separately.
2. Split `Icc 0 4` into the disjoint measurable pieces `Icc 0 t` and `Ioc t 4` (using `0 ≤ t ≤ 4`).
3. On `Icc 0 t`, simplify `max (t-h) 0 = t-h`.
4. On `Ioc t 4`, prove `max (t-h) 0 * u h = 0` pointwise.
5. Apply the integral-over-disjoint-union theorem, then simplify the zero integral and identify the remaining term with the existing `GOf` definition.

Only after this lemma is proved can the three hinge terms in `K_eq_hinge_kernels` be integrated and identified with `GOf u 1 - GOf u 2 + GOf u 4`.

This is a proof plan, not a Lean proof result. No new theorem is claimed by this entry.
