#!/usr/bin/env python3
"""Exact symbolic replay of ProfileControl Regimes V--VI and their adjoining endpoints.

Requires SymPy.  All algebraic identities are checked symbolically over Q(m)
(or Q(q)); endpoint identities use exact sqrt(5).  The script is an algebraic
replay, not an interval-arithmetic or Lean certificate.
"""
import sympy as s

m, q, t = s.symbols("m q t", real=True)
sqrt5 = s.sqrt(5)
r = (sqrt5 - 1) / 2


def z(expr, label):
    reduced = s.factor(s.cancel(expr))
    assert reduced == 0, f"{label}: residual {reduced}"


def same(a, b, label):
    z(a - b, label)


def integ(f, lo, hi):
    return s.integrate(f, (t, lo, hi))

# ---------------------------------------------------------------------------
# Regime V: initial +1 arc, crossing the t=1 and t=2 kernel breakpoints.
# ---------------------------------------------------------------------------
A = (m**2 + m - 1) / (m**2 - 1)
B = (3*m**2 - m - 1) / (m**2 - 1)
N = (1 - 2*m) / (m**2 - 1)
C = 3*m / (m + 1)
D = (m + 2) / (m + 1)
E = (m**2 - 2) / (m**2 - 1)
F = 3 + N
lam = (2 - 2*m**2 - m) / (m + 1)
tau = m * (1 - m) / (m + 1)
GammaV = (3*m**4 - 4*m**2 - 6*m + 5) / (1 - m**2)**2
ValueV = (-m**4 + 8*m**3 - 16*m**2 + 5) / (2*(1 - m**2)**2)

# Arc lengths, mass balance, and endpoint ordering identities.
same(B - A, 2*m/(m + 1), "V: B-A")
same(C - B, N, "V: C-B")
same(E - D, 1 - A, "V: E-D")
same(F - E, 2*m/(m + 1), "V: F-E")
same(A + E - D, 1, "V: positive mass")
same(N + 4 - F, 1, "V: negative mass")

# Kernel values K=3-t on [0,1], K=2 on [1,2], K=4-t on [2,4].
phi0 = lambda x: 3 - x - lam - m*(4 - x)
phi1 = lambda x: 2 - lam - m*(4 - x)
phi2 = lambda x: 4 - x - lam - m*(4 - x)
for residual, label in [
    (phi0(A) - tau, "V: phi(A)=tau"),
    (phi0(B) + tau, "V: phi(B)=-tau"),
    (phi1(C) + tau, "V: phi(C)=-tau"),
    (phi1(D) - tau, "V: phi(D)=tau"),
    (phi2(E) - tau, "V: phi(E)=tau"),
    (phi2(F) + tau, "V: phi(F)=-tau"),
    (phi0(1) - phi1(1), "V: phi continuous at 1"),
    (phi1(2) - phi2(2), "V: phi continuous at 2"),
]:
    z(residual, label)

# Direct exact integrations of terminal state G(4) and objective J.
GammaV_direct = (
    integ(4-t, 0, A)
    - integ(4-t, B, C)
    + integ(4-t, D, E)
    - integ(4-t, F, 4)
)
ValueV_direct = (
    integ(3-t, 0, A)
    - integ(3-t, B, 1)
    - integ(2, 1, C)
    + integ(2, D, 2)
    + integ(4-t, 2, E)
    - integ(4-t, F, 4)
)
same(GammaV_direct, GammaV, "V: terminal state formula")
same(ValueV_direct, ValueV, "V: objective formula")
same(s.diff(ValueV, m), m*s.diff(GammaV, m), "V: envelope slope")

# State extrema when A-N changes sign.
m0 = (s.sqrt(17) - 3) / 2
Tmin = s.factor(D + N - A)
same(Tmin, 2*m/(1-m**2), "V: location of interior minimum")
Gmax = s.factor(integ(B-t, 0, A))  # exact G(B)=A*B-A^2/2
Gmin = s.factor(
    integ(Tmin-t, 0, A)
    - integ(Tmin-t, B, 1)
    - integ(Tmin-t, 1, C)
    + integ(Tmin-t, D, Tmin)
)
same(Gmax, A*B - A**2/2, "V: exact local maximum")
same(Gmin, -(6*m**3 - 4*m**2 + 2*m - 1)/(1-m**2)**2,
     "V: exact local minimum")
Qmax = m**4 - 2*m**3 + m**2 - 14*m + 9
Qmin = 3*m**4 - 6*m**3 - 8*m + 6
same(GammaV - Gmax, Qmax/(2*(1-m**2)**2), "V: upper state margin")
same(GammaV + Gmin, Qmin/(1-m**2)**2, "V: lower state margin")

# Exact endpoint matching Regimes IV and V at m=r.
GammaIV = -(q-2)*(q**4 - 2*q**2 - 2*q + 2)/(1-q**2)**2
ValueIV = -(q**6 - q**4 - 8*q**3 + 14*q**2 - 4)/(2*(1-q**2)**2)
lamIV = (q**3 - 3*q**2 - 3*q + 4)/(2*(q+1))
tauIV = q*(q**2 - q + 1)/(2*(q+1))
same(GammaV.subs(m, r), GammaIV.subs(q, r), "IV/V: Gamma match")
same(ValueV.subs(m, r), ValueIV.subs(q, r), "IV/V: value match")
same(lam.subs(m, r), lamIV.subs(q, r), "IV/V: lambda match")
same(tau.subs(m, r), tauIV.subs(q, r), "IV/V: tau match")

# ---------------------------------------------------------------------------
# Regime VI: the [B,C] negative arc has vanished.
# ---------------------------------------------------------------------------
A6 = (m**2 + m - 1) / (m**2 - 1)
D6 = (m + 2) / (m + 1)
E6 = (m**2 - 2) / (m**2 - 1)
lam6 = (3 - 4*m**2) / (2*(m + 1))
tau6 = (1 - 2*m**2) / (2*(m + 1))
Gamma6 = (3*m**4 - 6*m**2 - m + 3) / (1 - m**2)**2
Value6 = (3*m**4 - 9*m**2 + 4) / (2*(1 - m**2)**2)

same(E6-D6, 1-A6, "VI: middle positive arc length")
same(A6 + E6-D6, 1, "VI: positive mass")
same(4-3, 1, "VI: negative mass")
phi06 = lambda x: 3-x-lam6-m*(4-x)
phi16 = lambda x: 2-lam6-m*(4-x)
phi26 = lambda x: 4-x-lam6-m*(4-x)
for residual, label in [
    (phi06(A6)-tau6, "VI: phi(A)=tau"),
    (phi06(1)+tau6-(1-2*m), "VI: lower band at 1"),
    (phi06(1)-tau6 + m/(m+1), "VI: upper band at 1"),
    (phi16(D6)-tau6, "VI: phi(D)=tau"),
    (phi26(E6)-tau6, "VI: phi(E)=tau"),
    (phi26(3)+tau6, "VI: phi(3)=-tau"),
    (phi06(0)-tau6 - (1-m-m**2)/(m+1), "VI: initial saturation sign"),
    (phi06(1)-phi16(1), "VI: phi continuous at 1"),
    (phi16(2)-phi26(2), "VI: phi continuous at 2"),
]:
    z(residual, label)

Gamma6_direct = integ(4-t, 0, A6) + integ(4-t, D6, E6) - integ(4-t, 3, 4)
Value6_direct = (
    integ(3-t, 0, A6)
    + integ(2, D6, 2)
    + integ(4-t, 2, E6)
    - integ(4-t, 3, 4)
)
same(Gamma6_direct, Gamma6, "VI: terminal state formula")
same(Value6_direct, Value6, "VI: objective formula")
same(s.diff(Value6, m), m*s.diff(Gamma6, m), "VI: envelope slope")

# V/VI and VI/constant-tail junctions.
same(GammaV.subs(m, s.Rational(1,2)), s.Rational(19,9), "V: Gamma at 1/2")
same(ValueV.subs(m, s.Rational(1,2)), s.Rational(31,18), "V: value at 1/2")
same(Gamma6.subs(m, s.Rational(1,2)), s.Rational(19,9), "VI: Gamma at 1/2")
same(Value6.subs(m, s.Rational(1,2)), s.Rational(31,18), "VI: value at 1/2")
same(Gamma6.subs(m, 0), 3, "VI: Gamma at 0")
same(Value6.subs(m, 0), 2, "VI: value at 0")
same(lam.subs(m, s.Rational(1,2)), lam6.subs(m, s.Rational(1,2)),
     "V/VI: lambda match")
same(tau.subs(m, s.Rational(1,2)), tau6.subs(m, s.Rational(1,2)),
     "V/VI: tau match")

# Derivative identities used for the monotonicity/concavity proof.
PV = 2*m**3 - 9*m**2 + 6*m - 3
same(s.diff(GammaV, m), -2*PV/(m**2-1)**3, "V: Gamma derivative")
same(s.diff(Gamma6, m), (3*m**2+1)/(m**2-1)**3, "VI: Gamma derivative")

# The fixed high-load dual certificate: lambda=3/2, mu=0, tau=1/2.
# Positive-part integral is 1/2 on [0,1] and 1/2 on [3,4].
high_load_positive_part = integ(1-t, 0, 1) + integ(t-3, 3, 4)
same(high_load_positive_part, 1, "high-load positive-part integral")

print("PASS: exact symbolic identities for Regimes V and VI")
print("PASS: endpoint matching IV/V, V/VI, VI/high-load")
print("PASS: direct terminal-state and objective integrations")
print("PASS: envelope-slope identities and state-extremum formulas")
print("NOTE: interval/Krawczyk verification and Lean formalization are separate obligations")
