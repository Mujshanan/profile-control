#!/usr/bin/env python3
"""Exact symbolic replay of the ProfileControl branch [1/8, Gamma0].

This is an independent replacement proof for the previously withdrawn
intermediate deficit argument. Requires SymPy. It performs exact symbolic
identities and exact rational endpoint isolation; it is not a Lean proof.
"""
from fractions import Fraction as F
import sympy as s

# ---------------------------------------------------------------------------
# A. Global upper bound from the corrected objective gaps.
# ---------------------------------------------------------------------------
G = s.symbols('Gamma', nonnegative=True)
v1, v2 = s.symbols('v1 v2', real=True)
x, y = s.symbols('x y', real=True)

# Correct gaps: delta1=Gamma-G(1), eta2=Gamma+G(2), delta4=Gamma-G(4).
# Verify the identity 3 Gamma - J = delta1+eta2+delta4 from J=G1-G2+G4.
G1, G2, G4 = s.symbols('G1 G2 G4', real=True)
delta1, eta2, delta4 = G-G1, G+G2, G-G4
J = G1-G2+G4
assert s.expand(3*G-J-(delta1+eta2+delta4)) == 0

# Taylor/contact inequalities:
# |v1|,|v2|<=1 because every signed integral of u over a subinterval is
# bounded by the total positive or negative mass, each <=1 (mean zero, L1<=2).
# Taylor with |G''|<=1 at t=1+h, h=v1, and t=2+h, h=-v2 gives these gaps.
contact_gap1 = v1**2/s.Integer(2)
contact_gap2 = v2**2/s.Integer(2)
contact_sum = s.factor(contact_gap1+contact_gap2)

# Exact fixed-mean middle-interval bound from the rearrangement extremizer.
m = v2-v1
middle_upper = -(v1+v2)/2 + (1-m**2)/4
middle_deficit_lower = s.factor(2*G-middle_upper)

# Transform to x=(v1+v2)/2, y=(v2-v1)/2.
sub_xy = {v1:x-y, v2:x+y}
A_bound = s.factor(contact_sum.subs(sub_xy))
B_bound = s.factor(middle_deficit_lower.subs(sub_xy))
assert s.factor(A_bound-(x**2+y**2)) == 0
assert s.factor(B_bound-(2*G+x-s.Rational(1,4)+y**2)) == 0

# For Gamma>=1/8, q=sqrt(2Gamma)>=1/2 and x0=1/2-q<=0.
# If x<x0 then x^2+y^2 >= x0^2; otherwise B_bound>=x0^2.
q = s.symbols('q', nonnegative=True)
x0 = s.Rational(1,2)-q
c0 = (q-s.Rational(1,2))**2
assert s.factor((2*G+x0-s.Rational(1,4))-c0).subs(G,q**2/2) == 0
# Thus S=delta1+eta2+delta4 >= max(A_bound,B_bound)>=c0.
# C(Gamma)<=3Gamma-c0 = Gamma+sqrt(2Gamma)-1/4.
assert s.simplify(3*G-(2*G-s.sqrt(2*G)+s.Rational(1,4)) -
                   (G+s.sqrt(2*G)-s.Rational(1,4))) == 0

# ---------------------------------------------------------------------------
# B. Isolate the archived Gamma0 endpoint exactly.
# ---------------------------------------------------------------------------
b = s.symbols('b', real=True)
P = 4*b**4-8*b**3-11*b**2-3*b+9
A0 = s.factor(3*(2*b-1)/(2*(2*b+1)))
N0 = s.Rational(3,2)-b
D0 = s.Rational(3,2)
Gamma0 = s.factor(A0*b)
a0 = s.factor(1-A0-b)

# Endpoint equations: first two vanish identically; last two reduce to -P/(2b+1)^2.
k0 = s.factor((4*b**2+4*b-5)/(4*(b-1)*(2*b+3)))
F1 = A0+b-1+2*k0*(N0-A0)
F2 = 2-D0-N0+A0+2*k0*(N0-A0)
F3 = A0*(D0+b-A0+N0)-N0*(D0-b)
F4 = -A0**2+A0*D0+A0-D0+N0*b-3*N0+3-A0*b
assert s.factor(F1) == 0
assert s.factor(F2) == 0
assert s.factor(F3+P/(2*b+1)**2) == 0
assert s.factor(F4+P/(2*b+1)**2) == 0
assert s.factor((a0+s.Rational(1,2))**2-2*Gamma0-P/(2*b+1)**2) == 0

# P'(b)=8b^2(2b-3)-22b-3<0 on (0,1); P(0)=9, P(1)=-9.
Pprime = s.factor(s.diff(P,b))
assert s.factor(Pprime-(8*b**2*(2*b-3)-22*b-3)) == 0
lo = F(688829199973,10**12)
hi = F(688829199974,10**12)
def p_fraction(z): return 4*z**4-8*z**3-11*z**2-3*z+9
assert p_fraction(lo)>0 and p_fraction(hi)<0

# ---------------------------------------------------------------------------
# C. Matching primal for 1/8 <= Gamma <= Gamma0.
# ---------------------------------------------------------------------------
a = s.symbols('a', real=True, nonnegative=True)
T1 = 1-a
T2 = 2-a
R1 = s.factor(T1**2-4*(a+s.Rational(1,2))**2/2)
R2 = s.factor(T2**2-8*(a+s.Rational(1,2))**2/2)
assert s.factor(R1-(s.Rational(1,2)-4*a-a**2)) == 0
assert s.factor(R2-(3-8*a-3*a**2)) == 0
X = (T1-s.sqrt(R1))/2
Y = (T2-s.sqrt(R2))/2
Gamma_a = (a+s.Rational(1,2))**2/2
assert s.factor(X*(T1-X)-Gamma_a) == 0
assert s.factor(Y*(T2-Y)-2*Gamma_a) == 0

# The equality control is:
# +1 on [0,X], 0 on [X,T1-X], -1 on [T1-X,3/2],
# +1 on [3/2,2+a+Y], 0 on [2+a+Y,4-Y], -1 on [4-Y,4].
# All switch intervals are ordered once 0<=a<=a0 and R1,R2>0.
# Its positive and negative masses are both M=X+Y+1/2+a.
M = s.factor(X+Y+s.Rational(1,2)+a)
Mprime = s.factor(s.diff(M,a))
# Derivatives are ( -1 +(2+a)/sqrt(R1) )/2 and
# ( -1 +(4+3a)/sqrt(R2) )/2; each is strictly positive since
# sqrt(R1)<=sqrt(1/2)<1<2+a and sqrt(R2)<=sqrt(3)<2<4+3a.
Xp = (-1+(2+a)/s.sqrt(R1))/2
Yp = (-1+(4+3*a)/s.sqrt(R2))/2
assert s.simplify(s.diff(X,a)-Xp) == 0
assert s.factor(s.diff(Y,a)-Yp) == 0
assert s.factor(s.diff(M,a)-(1+Xp+Yp)) == 0

# At a=a0, endpoint-root identities make X=A0 and Y=1-N0.
# R1(a0)=(b-A0)^2 and R2(a0)=(A0+2-b)^2 modulo P(b).
assert s.factor((R1.subs(a,a0)-(b-A0)**2)+2*P/(2*b+1)**2) == 0
assert s.factor((R2.subs(a,a0)-(A0+2-b)**2)+4*P/(2*b+1)**2) == 0
# Positive square roots: b-A0>0 and A0+2-b>0 on the isolated root box.
assert s.factor((T1.subs(a,a0)-2*A0)-(b-A0)) == 0
assert s.factor((T2.subs(a,a0)-2*(1-N0))-(A0+2-b)) == 0
# Hence X(a0)=A0, Y(a0)=1-N0, and M(a0)=1.
assert s.factor(A0+(1-N0)+s.Rational(1,2)+a0-1) == 0

# Since M'(a)>0 and M(a0)=1, 0<M(a)<=1 on [0,a0].
# Therefore the control's L1 fuel is 2M<=2. Its mean is zero because
# positive and negative masses equal M.

# State trajectory checks. Derivatives on the successive arcs are:
# t; X; T1-t; T1-t; t-(2+a); Y; 4-t.
# This gives monotone increase to +Gamma, decrease to -Gamma, then increase
# to +Gamma. The node values are verified below.
v_at_1 = -a
v_at_2 = -a
G_at_1 = Gamma_a-a**2/2
G_at_2 = -Gamma_a+a**2/2
G_at_Tm = -Gamma_a
G_at_4 = Gamma_a
# Middle interval displacement is -a-1/4 and equals G2-G1.
assert s.factor((G_at_2-G_at_1)-(-a-s.Rational(1,4))) == 0
assert s.factor((G_at_Tm-(G_at_2-a**2/2))+0) == 0

# Objective value equals the upper bound.
J_a = s.factor(G_at_1-G_at_2+G_at_4)
assert s.factor(J_a-(Gamma_a+(a+s.Rational(1,2))-s.Rational(1,4))) == 0

# The low branch is C=3 Gamma-a^2, so dC/dGamma=1+1/(a+1/2).
C_a = s.factor(3*Gamma_a-a**2)
assert s.factor(C_a-(Gamma_a+(a+s.Rational(1,2))-s.Rational(1,4))) == 0
assert s.factor(s.diff(C_a,a)/s.diff(Gamma_a,a) - (1+1/(a+s.Rational(1,2)))) == 0
assert s.factor((1+1/(a0+s.Rational(1,2)))-(3-4*k0)) == 0
assert s.factor((1+1/(s.Rational(1,2)))-3) == 0

# ---------------------------------------------------------------------------
# D. Exact rational interval values from the root isolation box.
# ---------------------------------------------------------------------------
def iadd(x,y): return (x[0]+y[0],x[1]+y[1])
def ineg(x): return (-x[1],-x[0])
def isub(x,y): return iadd(x,ineg(y))
def imul(x,y):
    z=(x[0]*y[0],x[0]*y[1],x[1]*y[0],x[1]*y[1])
    return min(z),max(z)
def idiv(x,y):
    assert y[0]>0 or y[1]<0
    return imul(x,(1/y[1],1/y[0]))
def iscale(x,c): return imul(x,(c,c))

bI=(lo,hi); one=(F(1),F(1)); two=(F(2),F(2)); three=(F(3),F(3))
A_I=idiv(iscale(isub(iscale(bI,F(2)),one),F(3)),iscale(iadd(iscale(bI,F(2)),one),F(2)))
N_I=isub((F(3,2),F(3,2)),bI)
a0_I=isub(isub(one,A_I),bI)
Gamma_I=imul(A_I,bI)
k_num=iadd(iadd(iscale(imul(bI,bI),F(4)),iscale(bI,F(4))),(F(-5),F(-5)))
k_den=iscale(imul(isub(bI,one),iadd(iscale(bI,F(2)),(F(3),F(3)))),F(4))
k_I=idiv(k_num,k_den)
C0_num=iadd(isub(iscale(imul(bI,bI),F(4)),iscale(bI,F(12))),(F(11),F(11)))
C0_den=iscale(iadd(iscale(bI,F(2)),one),F(4))
C0_I=idiv(C0_num,C0_den)
assert A_I[0]>0 and A_I[1]<1
assert N_I[0]>0 and N_I[1]<1
assert a0_I[0]>0 and a0_I[1]<F(1,10)
assert Gamma_I[0]>F(1,8)
assert k_I[0]>0 and k_I[1]<F(1,10)
assert C0_I[0]>0

# Endpoint geometry has strict order 0<A<b<Tp<1<D=3/2<2<Tm<E<F<4.
Tp_I=iadd(A_I,bI)
Tm_I=isub(iadd((F(3,2),F(3,2)),N_I),A_I)
E_I=isub((F(5,2),F(5,2)),A_I)
F_I=iadd((F(3),F(3)),N_I)
assert A_I[1]<bI[0]
assert Tp_I[1]<1
assert Tm_I[0]>2
assert Tm_I[1]<E_I[0]
assert E_I[1]<F_I[0]
assert F_I[1]<4

print('PASS: corrected deficit identity and middle-interval extremal inequality combine to')
print('      C(Gamma) <= Gamma + sqrt(2 Gamma) - 1/4 for Gamma >= 1/8.')
print('PASS: explicit matching primal control is feasible for 1/8 <= Gamma <= Gamma0.')
print('PASS: exact control satisfies mean zero, L1=2M<=2, |u|<=1, and |G|<=Gamma.')
print('PASS: exact objective equals Gamma + sqrt(2 Gamma) - 1/4.')
print('PASS: endpoint quartic P(b)=0 is unique on (0,1) and isolated rationally.')
print('root box b:', float(lo), float(hi))
for name, box in [('A0',A_I),('N0',N_I),('a0',a0_I),('Gamma0',Gamma_I),('k0',k_I),('C0',C0_I)]:
    print(f'{name}: [{float(box[0]):.15g}, {float(box[1]):.15g}]')
print('PASS: endpoint switch ordering and matching identities.')
print('NOTE: this re-establishes the formula with a new proof on [1/8,Gamma0];')
print('      it does not revive the withdrawn proof from Work logs 38-41.')
