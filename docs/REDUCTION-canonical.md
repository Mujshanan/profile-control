# Primal-dual reduction for Regimes I-VI

This note records the mathematical reduction that the encoded systems in
\`certify_reduced.py\` and the formulas in \`verify_analytic.py\` are intended to
certify.  It covers the Gamma range reached by Regimes I-VI, namely
Gamma >= Gamma0, where Gamma0 is the endpoint-branch value at alpha=0, plus
Gamma>=3 by reusing the mu=0 certificate.  The small-Gamma regime below
Gamma0 is not part of this package.

## 1. Problem and dual certificate

Let G''=u on [0,4], G(0)=G'(0)=0, |u|<=1, int_0^4 |u|<=2,
int_0^4 u=0, and |G|<=Gamma.  Maximize

    J(u)=int_0^1 (3-h)u(h)dh + int_1^2 2u(h)dh + int_2^4 (4-h)u(h)dh.

Integration by parts gives J=G(1)-G(2)+G(4), and also J=int_0^4 K(h)u(h)dh
with K=3-h on [0,1], K=2 on [1,2], K=4-h on [2,4].

A dual certificate consists of alpha>=0, beta free, nonnegative atoms
ap,am,mu, contact points Tp,Tm, and

    phi(h)=K(h)-beta-ap(Tp-h)_+ + am(Tm-h)_+ - mu(4-h).

Since G(t)=int_0^t (t-h)u(h)dh and G'(4)=int_0^4 u=0 for feasible u,

    int phi u = J - ap G(Tp) + am G(Tm) - mu G(4).          (1)

Hence, with excess e(h)=(|phi(h)|-alpha)_+,

    J <= 2alpha + int_0^4 e(h)dh + (ap+am+mu)Gamma          (2)

for every feasible u.  A candidate attains the bound if int|u|=2,
phi u=alpha|u|+e a.e., and every positive atom is saturated with the sign
in (1): G(Tp)=Gamma if ap>0, G(Tm)=-Gamma if am>0, G(4)=Gamma if mu>0.
The last display is the threshold/complementarity condition used below:
u=+1 where phi>alpha, u=-1 where phi<-alpha, u=0 where |phi|<alpha, with
equality cases allowed.

## 2. Switch pattern for Regimes I-III

Write c=b+N, E=D+1-A, F=3+N, Tp=A+b, Tm=D+N-A, and

    W=b-A, L=D-c, R=F-E=2+N-D+A.

The control is

    +1 on [0,A], 0 on [A,b], -1 on [b,c], 0 on [c,D],
    +1 on [D,E], 0 on [E,F], -1 on [F,4],

with A=0 in Regime III.  Positive length A+(E-D)=1 and negative length
N+(4-F)=1, so int|u|=2 and int u=0.

The checks in \`build_systems\`, including the explicit N-A>0 check, give

    0<=A<b<Tp<c<D<2<Tm<E<F<4,   Tp<1<c,   D<2,

with A>0 in Regimes I-II.  Indeed Tp<c and D<Tm are exactly A<N;
Tm<E and F<4 are N<1; E<F is R>0.

Define

    ap = 1-2alpha/W-2alpha/L,
    am = 1-2alpha/R-2alpha/L,
    mu = 1-2alpha/R,

with ap replaced by the inactive value 0 in Regimes II-III (in Regime II
the displayed formula is the equation ap=0; in Regime III the Tp atom is
inactive).  Choose beta so phi(D)=alpha.  The phi slopes on the three
zero-control intervals are then

    [A,b]: -2alpha/W,   [c,D]: 2alpha/L,   [E,F]: -2alpha/R,

so phi(c)=-alpha and phi(F)=-alpha.  The first two encoded equations are
exactly phi(c)-phi(b)=0 and phi(E)-phi(D)=0: expanding the piecewise-linear
phi on [b,c] (kinks at Tp and 1) gives

    F_I1=(A+b-1)+2alpha((N-A)/L-A/W),

and expanding on [D,E] (kinks at 2 and Tm) gives

    F_I2=(2-D-N+A)+2alpha((N-A)/L-(1-N)/R).

Thus phi(A)=alpha, phi(b)=phi(c)=-alpha, phi(D)=phi(E)=alpha,
phi(F)=-alpha.  Threshold inequalities follow interval by interval:

* [0,A] has slope -2alpha/W, so phi>=alpha there (A>0, alpha>0).
* [A,b], [c,D], [E,F] are linear between -alpha and alpha.
* [b,c] starts and ends at -alpha, first decreases on [b,Tp], then is
  convex on [Tp,c] because its slope jumps up at h=1; hence phi<=-alpha.
* [D,E] starts and ends at alpha; phi(2)>alpha from the initial slope
  2alpha/L, and phi(Tm)>alpha because the final slope is -2alpha/R;
  linearity on [2,Tm] gives phi>=alpha.
* [F,4] has slope -2alpha/R, so phi<=-alpha there.

In Regime III, A=0 and [0,b] has slope -1+2alpha/L<0 (from am>0), while
q0gap=alpha-phi(0)=-1+2alphaD/L>0 is checked; hence |phi|<alpha on [0,b].
At alpha=0 in the endpoint variables, alpha/L is replaced by the finite
variable k=alpha/L and all threshold inequalities are non-strict; the same
slope argument applies with equality allowed.

For the state, G' is positive before Tp, negative between Tp and Tm, and
positive after Tm (with the obvious A=0 modification).  Thus G increases to
G(Tp)=A*b, decreases to

    G(Tm)=-GamII,   GamII=A^2-AD-AN+DN-Nb,

then increases to G(4).  The remaining equations are state/contact
identities:

    F_I3 = G(Tm)+A*b,
    F_I4 = G(4)-A*b,
    F_II4 = G(4)-GamII.

Regime I: F_I3=F_I4=0, Gamma=A*b, and ap,am,mu>0 are checked.
Regime II: ap=0 is F_II1; F_II2 is equivalent to F_I1 under ap=0 because
F_I1 at ap=0 equals F_II2*W*L/(L+W); F_II3=F_I2; F_II4=0 and
gapGamma=GamII-A*b>0 are checked.  Hence Gamma=GamII=-G(Tm)=G(4) and
G(Tp)<Gamma.
Regime III: A=0, the equations are F_I1,F_I2 restricted to A=0 and
G(4)-N(D-b)=0; Gamma=N(D-b)=-G(Tm)=G(4), with am,mu,q0gap>0 checked.

The endpoint system is Regime I after substituting D=b+N+alpha/k,
L=alpha/k.  It is regular at alpha=0 and equivalent to Regime I for
alpha>0.

## 3. What the Krawczyk records prove

For each alpha segment, the stored center, radii, and exact preconditioner
Y define the parametric Krawczyk operator in \`certify_reduced.krawczyk\`.
Strict inclusion of the K box in the uniqueness box, with detY!=0, gives a
unique solution of the encoded system in that box for every alpha in the
segment.  The stored W center/radii give the differentiated fixed-point
enclosure, hence differentiability of the branch and the stored derivative
sign bounds.  \`replay_certificates.py\` recomputes all of these quantities
exactly from the JSON records and stored system metadata.

In particular dGamma/dalpha>0 on Regimes I-III, so Gamma is strictly
increasing along the alpha branch.  The alpha intervals tile [0,0.1483]
exactly, with overlaps only in the transition neighborhoods.

Transition identification is checked in \`replay_certificates.py\`:

* ap=0: the point satisfies F_I+ap; algebraically it also satisfies F_II,
  and its box lies in both the endpoint and Regime II uniqueness boxes.
  Also GamII-A*b=-F_I3, so the two Gamma formulas agree there.
* A=0: the point satisfies F_II+A; algebraically it also satisfies F_III,
  and its box lies in both Regime II and Regime III uniqueness boxes.
  GamII at A=0 is N(D-b).
* am=0: the point satisfies F_III+am and lies in the Regime III uniqueness
  box.  The Regime IV endpoint at mu=mu* lies in the point uniqueness box;
  the IV curve satisfies F_III1,F_III2,am=0 identically, and F_III3 along
  that curve is the state-gap factor vanishing exactly at mu*.

## 4. Analytic Regimes IV-VI

In Regimes IV-VI ap=am=0 and phi=Q(h)=K(h)-beta-mu(4-h), with tau playing
the role of alpha.  \`verify_analytic.py\` asserts, rather than prints:

* Q switch values +/-tau;
* positive and negative control lengths equal 1;
* G(4)=Gamma and J=C(mu);
* slope identities on [C,D] and [E,F] (and [A,B] in Regime V, [E,F] in
  Regime VI);
* ordering, tau>=0, mu>=0, endpoint phi gaps, and state gaps;
* dGamma/dmu<0 in IV-V and <=0 in VI;
* endpoint Gamma/C values at mu=g,1/2,0;
* the Regime III-IV transition algebra.

The threshold argument is the ap=am=0 specialization of Section 2, with
two modifications.  In Regime IV, A=0, phi(0) lies between -tau and tau
(the upper gap is mu^2+mu-1>=0 for mu>=g), and phi decreases on [0,B].
In Regime VI the pattern is +1,0,+1,0,-1 on
[0,A],[A,D],[D,E],[E,F],[F,4]; phi<=tau on [A,D] with minimum at h=1
controlled by phi(1)+tau>=0, and phi>=tau on [D,E] with maximum at h=2.

State bounds are: Regime IV min G(Tm), max G(4), with
Gamma+G(Tm)=-(mu-2)P4(mu)/((mu-1)^2(mu+1)^2)>=0 on [g,mu*];
Regime V max/min controlled by Gamma-G(Tp)>0 and Gamma+G(Tm)>0;
Regime VI G is nondecreasing from 0 to Gamma.

As mu decreases, Gamma increases: mu* to g in IV, g to 1/2 in V, and
1/2 to 0 in VI, reaching Gamma=3 at mu=0.  For Gamma>3, reuse the mu=0
certificate: the candidate has |G|<=3<=Gamma and the dual atoms are zero,
so the same bound C=2 is attained.

## 5. Remaining formalization gap

The Lean file formalizes the conditional weak-duality/master-theorem
structure but does not yet import these regime certificates or discharge
the integration-by-parts identity hypothesis.  That is a formalization
gap, separate from the exact numerical/analytic certificates above.
