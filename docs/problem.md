# Mathematical problem and established identities

## Optimization problem

Maximize
\[
J=\int_0^4 K(t)u(t)\,dt,
\qquad
K(t)=
\begin{cases}
3-t,&t\in[0,1),\\
2,&t\in[1,2),\\
4-t,&t\in[2,4],
\end{cases}
\]
subject to
\[
|u(t)|\le1,\qquad \|u\|_{L^1}\le2,\qquad \int_0^4u(t)\,dt=0,
\]
and the state constraints
\[
G''=u,\quad G(0)=G'(0)=G'(4)=0,\quad |G(t)|\le\Gamma.
\]

## Universal objective identity

The central reduction recorded for this problem is
\[
\boxed{J=G(1)-G(2)+G(4).}
\]
This identity converts the weighted integral objective into a finite combination of state values. Its mathematical derivation is part of the established analysis. The corresponding Lean proof is still an open obligation; see [verification status](verification-status.md).

## Low-load value branch

The verified low-load formula is
\[
C(\Gamma)=
\begin{cases}
3\Gamma,&0\le\Gamma\le1/8,\\
\Gamma+\sqrt{2\Gamma}-1/4,&1/8\le\Gamma\le\Gamma_0.
\end{cases}
\]
The transition parameter is isolated by
\[
4b^4-8b^3-11b^2-3b+9=0,
\]
with the admissible root recorded in
\[
b\in[0.688829199973,0.688829199974],
\]
and
\[
\Gamma_0\in[0.164116594820923,0.164116594822168].
\]

The value function is globally weakly concave because the feasible set is convex and the objective is linear. Strict global concavity is not true: the first branch is linear.

## Proposed dual-kernel route

Define
\[
H_t(h)=\max(t-h,0),\qquad
G(u,t)=\int_0^4H_t(h)u(h)\,dh.
\]
The proposed residual kernel is
\[
\phi=K-a_+H_{T_+}+a_-H_{T_-}-\mu H_4.
\]
The intended formal proof integrates a pointwise certificate identity and uses linearity of integration. This is currently a proof strategy, not a completed Lean result.
