# Primal–dual reduction and certificate scope

## Problem

Let \(G''=u\) on \([0,4]\), with \(G(0)=G'(0)=0\), \(|u|\le1\), \(\int_0^4|u|\le2\), \(\int_0^4u=0\), and \(|G|\le\Gamma\). The objective is
\[
J(u)=\int_0^1(3-h)u(h)\,dh+\int_1^2 2u(h)\,dh+\int_2^4(4-h)u(h)\,dh.
\]
Integration by parts gives
\[
J=G(1)-G(2)+G(4).
\]

## Dual certificate

The archived reduction uses a free scalar \(\beta\), a threshold \(\alpha\ge0\), nonnegative state multipliers \(a_+,a_-,\mu\), contact points \(T_+,T_-\), and
\[
\phi(h)=K(h)-\beta-a_+(T_+-h)_+
+a_-(T_--h)_+-\mu(4-h).
\]
Using \(G(t)=\int_0^t(t-h)u(h)\,dh\) and \(G'(4)=\int_0^4u=0\),
\[
\int_0^4\phi u
=J-a_+G(T_+)+a_-G(T_-)-\mu G(4).
\]
With \(e(h)=(|\phi(h)|-\alpha)_+\), the pointwise threshold estimate and the \(L^1\) constraint yield
\[
J\le2\alpha+\int_0^4e(h)\,dh+(a_++a_-+\mu)\Gamma.
\]
Attainment requires equality in the threshold estimate, \(\int|u|=2\), and saturation of every state constraint whose multiplier is positive. This is the primal–dual certificate condition; numerical or interval evidence for a candidate does not replace the equality and feasibility checks.

## Archived regime coverage

- The exact Krawczyk records cover the encoded Regime I–III branch from the endpoint \(\Gamma=\Gamma_0\) through the alpha-zero endpoint, with transition checks at \(a_+=0\), \(A=0\), and \(a_-=0\).
- The analytic verifier covers the declared Regime IV–VI identities and signs, ending at \(\Gamma=3\).
- For \(\Gamma>3\), the archived reduction reuses the \(\mu=0\) certificate because the candidate has \(|G|\le3\le\Gamma\).
- The low-load verifier covers \(0\le\Gamma\le\Gamma_0\).

These are separate verification components. Their existence does not yet amount to a single stitched global theorem in Lean. The combined stage orchestration timed out; the 613 individual stage records passed their earlier stage-by-stage replay. See [verification status](verification-status.md) and [bundle provenance](bundle-provenance.md).

## Lean gap

The Lean skeleton retains the integration-by-parts/certificate identity as an explicit field. The residual-kernel formula suggests a proof by integrating a pointwise identity, but that proof is not yet formalized. The Lean skeleton has not been compiled and does not import the interval certificate payloads.
