#!/usr/bin/env python3
"""Asserting exact verifier for analytic Regimes IV-VI.

Every symbolic identity is asserted to simplify to zero.  Sign conditions on
rational intervals (or rational supersets of the true irrational-endpoint
intervals) are proved by exact Bernstein subdivision of the numerator after
clearing a denominator of known sign.  The three sign conditions that vanish
at an irrational endpoint and change sign outside the true interval are
handled by explicit endpoint lemmas:

* mu^2+mu-1 vanishes at g=(sqrt(5)-1)/2 and is increasing for mu>=0;
* the Regime IV state-gap numerator P4(mu) vanishes at mu*, with P4'<0 on
  the relevant interval and an exact rational root enclosure.
"""
import os,sys
from fractions import Fraction
from math import comb
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
import certify_reduced as cr

mu=sp.symbols('mu')
g=(sp.sqrt(5)-1)/2
MU_STAR_LO=Fraction('0.6301153961638')
MU_STAR_HI=Fraction('0.6301153961639')

def assert_zero(name,expr):
    val=sp.simplify(sp.together(expr))
    assert val==0, f'{name}: expected 0, got {sp.factor(val)}'
    print(f'  identity {name}: 0')

def _bernstein_coeffs(poly,a,b):
    """Exact Bernstein coefficients of a polynomial on [a,b]."""
    n=poly.degree()
    if n<0:
        return [Fraction(0)]
    # Coefficients in t=(x-a)/(b-a): P(a+(b-a)t)=sum c_k t^k.
    coeffs=[Fraction(0)]*(n+1)
    width=b-a
    for power,coef in poly.as_dict().items():
        k=power[0]
        coef=Fraction(int(coef.p),int(coef.q))
        # coef*(a+width*t)^k
        for j in range(k+1):
            coeffs[j]+=coef*comb(k,j)*(a**(k-j))*(width**j)
    out=[]
    for i in range(n+1):
        total=Fraction(0)
        for k in range(i+1):
            total+=coeffs[k]*Fraction(comb(i,k),comb(n,k))
        out.append(total)
    return out

def assert_nonnegative(name,expr,lo,hi,strict=False,max_depth=40):
    """Prove expr>=0 (or >0 if strict) on rational interval [lo,hi].

    The denominator must have one strict sign on the interval.  The
    numerator is proved nonnegative by exact Bernstein subdivision.
    """
    lo=Fraction(lo); hi=Fraction(hi)
    num,den=sp.together(sp.factor(expr)).as_numer_denom()
    den_val=cr.eval_expr(den,{mu:cr.Iv(lo,hi)})
    assert den_val.hi<0 or den_val.lo>0, f'{name}: denominator crosses zero'
    if den_val.hi<0:
        num=-num
    poly=sp.Poly(sp.expand(num),mu)
    stack=[(lo,hi,0)]
    pieces=0
    while stack:
        a,b,depth=stack.pop()
        coeffs=_bernstein_coeffs(poly,a,b)
        if strict:
            ok=all(c>0 for c in coeffs)
        else:
            ok=all(c>=0 for c in coeffs)
        if ok:
            pieces+=1
            continue
        assert depth<max_depth, f'{name}: Bernstein subdivision did not prove sign'
        mid=(a+b)/2
        stack.append((a,mid,depth+1))
        stack.append((mid,b,depth+1))
    print(f'  sign {name}: {">" if strict else ">="} 0 on [{float(lo):.12g},{float(hi):.12g}] ({pieces} Bernstein pieces)')

def Q(h,kexpr,beta):
    return sp.simplify(kexpr-beta-mu*(4-h))

def Gval(t,switches,u0=0):
    return sp.simplify((u0*t**2+sum(s*(t-p)**2 for s,p in switches))/2)

# Regime definitions.  In IV-VI the ap/am atoms are inactive, so phi=Q.
regimes={}
B=(3*mu**2-mu-1)/(mu**2-1);C=3*mu/(mu+1);D=mu+1;E=mu+2;F=(3*mu**2-2*mu-2)/(mu**2-1)
tau=mu*(mu**2-mu+1)/(2*(mu+1));lam=sp.simplify(2-mu*(4-D)-tau)
GamIV=-(mu-2)*(mu**4-2*mu**2-2*mu+2)/(mu**2-1)**2
CIV=-(mu**6-8*mu**3+12*mu**2-3)/(2*(mu**2-1)**2)+sp.Rational(1,2)
regimes['IV']=dict(
    interval=(Fraction('0.6180339887'),Fraction('0.6301153962')),
    switches=[(-1,B),(1,C),(1,D),(-1,E),(-1,F)],
    qpoints=[(B,3-B,-tau),(C,2,-tau),(D,2,tau),(E,4-E,tau),(F,4-F,-tau)],
    beta=lam,tau=tau,Gamma=GamIV,C=CIV,N=C-B,A=sp.Integer(0),B=B,Cc=C,D=D,E=E,F=F,u0=0,
    pos_length=E-D,neg_length=(C-B)+(4-F))
A=(mu**2+mu-1)/(mu**2-1);B=(3*mu**2-mu-1)/(mu**2-1);C=3*mu/(mu+1)
D=(mu+2)/(mu+1);E=(mu**2-2)/(mu**2-1);F=(3*mu**2-2*mu-2)/(mu**2-1)
tau=-mu*(mu-1)/(mu+1);lam=-(2*mu**2+mu-2)/(mu+1)
GamV=(3*mu**4-4*mu**2-6*mu+5)/((mu-1)**2*(mu+1)**2)
CV=-(mu**4-8*mu**3+16*mu**2-5)/(2*(mu-1)**2*(mu+1)**2)
regimes['V']=dict(
    interval=(Fraction(1,2),Fraction('0.6180339888')),
    switches=[(-1,A),(-1,B),(1,C),(1,D),(-1,E),(-1,F)],
    qpoints=[(A,3-A,tau),(B,3-B,-tau),(C,2,-tau),(D,2,tau),(E,4-E,tau),(F,4-F,-tau)],
    beta=lam,tau=tau,Gamma=GamV,C=CV,N=C-B,A=A,B=B,Cc=C,D=D,E=E,F=F,u0=1,
    pos_length=A+(E-D),neg_length=(C-B)+(4-F))
A=(mu**2+mu-1)/(mu**2-1);D=(mu+2)/(mu+1);E=D+1-A;F=sp.Integer(3)
tau=-(2*mu**2-1)/(2*(mu+1));lam=-(4*mu**2-3)/(2*(mu+1))
GamVI=(3*mu**4-6*mu**2-mu+3)/((mu-1)**2*(mu+1)**2)
CVI=(3*mu**4-9*mu**2+4)/(2*(mu-1)**2*(mu+1)**2)
regimes['VI']=dict(
    interval=(Fraction(0),Fraction(1,2)),
    switches=[(-1,A),(1,D),(-1,E),(-1,F)],
    qpoints=[(A,3-A,tau),(D,2,tau),(E,4-E,tau),(F,1,-tau)],
    beta=lam,tau=tau,Gamma=GamVI,C=CVI,N=sp.Integer(0),A=A,B=D,Cc=D,D=D,E=E,F=F,u0=1,
    pos_length=A+(E-D),neg_length=4-F)

for name,r in regimes.items():
    print(name,'beta=',sp.factor(r['beta']),'tau=',sp.factor(r['tau']))
    for h,kexpr,target in r['qpoints']:
        assert_zero(f'{name} Q switch at {sp.factor(h)}',Q(h,kexpr,r['beta'])-target)
    assert_zero(f'{name} positive length =1',r['pos_length']-1)
    assert_zero(f'{name} negative length =1',r['neg_length']-1)
    G4=Gval(4,r['switches'],r['u0'])
    if name=='IV':
        G1=Gval(1,[(-1,r['B'])],0);G2=Gval(2,[(-1,r['B']),(1,r['Cc']),(1,r['D'])],0)
    elif name=='V':
        G1=Gval(1,[(-1,r['A']),(-1,r['B'])],1);G2=Gval(2,[(-1,r['A']),(-1,r['B']),(1,r['Cc']),(1,r['D'])],1)
    else:
        G1=Gval(1,[(-1,r['A'])],1);G2=Gval(2,[(-1,r['A']),(1,r['D'])],1)
    assert_zero(f'{name} G4-Gamma',G4-r['Gamma'])
    assert_zero(f'{name} J-C',(G1-G2+G4)-r['C'])
    lo,hi=r['interval']
    assert_nonnegative(f'{name} tau',r['tau'],lo,hi,strict=(name!='VI'))
    assert_nonnegative(f'{name} mu atom',mu,lo,hi,strict=(name!='VI'))

# Slope identities used in the threshold argument (see REDUCTION.md).
for name in ['IV','V']:
    r=regimes[name];L=r['D']-r['Cc'];R=r['F']-r['E']
    assert_zero(f'{name} slope C-D',mu-2*r['tau']/L)
    assert_zero(f'{name} slope E-F',(-1+mu)+2*r['tau']/R)
r=regimes['V']
assert_zero('V slope A-B',(-1+mu)+2*r['tau']/(r['B']-r['A']))
r=regimes['VI']
assert_zero('VI slope E-F',(-1+mu)+2*r['tau']/(r['F']-r['E']))
assert_zero('VI E-D-(1-A)',r['E']-r['D']-(1-r['A']))

print('\nEndpoint lemma for mu^2+mu-1')
quad=mu**2+mu-1
assert_zero('quad(g)',quad.subs(mu,g))
assert_nonnegative('quad derivative 2mu+1',sp.diff(quad,mu),Fraction(0),Fraction(1),strict=True)
print('  hence quad<=0 for 0<=mu<=g and quad>=0 for mu>=g')

print('\nSign checks')
# IV: true interval [g,mu*]; rational superset used except endpoint lemmas.
r=regimes['IV'];lo,hi=r['interval']
for nm,expr in [('B',r['B']),('1-B',1-r['B']),('C-1',r['Cc']-1),('D-C',r['D']-r['Cc']),
                ('2-D',2-r['D']),('E-2',r['E']-2),('F-E',r['F']-r['E']),('4-F',4-r['F']),
                ('-(phi1+tau)',-(Q(1,2,r['beta'])+r['tau'])),
                ('phi0+tau',Q(0,3,r['beta'])+r['tau']),
                ('phi2-tau',Q(2,2,r['beta'])-r['tau'])]:
    assert_nonnegative('IV '+nm,expr,lo,hi,strict=True)
assert_zero('IV tau-phi0-quad',(r['tau']-Q(0,3,r['beta']))-quad)
print('  sign IV tau-phi0 = quad >=0 on [g,mu*] by endpoint lemma')
Tm=r['D']+r['N']
GTm=Gval(Tm,[(-1,r['B']),(1,r['Cc']),(1,r['D'])],0)
P4=mu**4-2*mu**3-mu**2-2*mu+2
assert_zero('IV Gamma+G(Tm) factor form',
            (r['Gamma']+GTm)-(-(mu-2)*P4/((mu-1)**2*(mu+1)**2)))
def P4_at(x):
    return x**4-2*x**3-x**2-2*x+2
assert P4_at(MU_STAR_LO)>0 and P4_at(MU_STAR_HI)<0
assert_nonnegative('IV -P4 derivative',-sp.diff(P4,mu),Fraction('0.618'),Fraction('0.631'),strict=True)
print(f'  mu* root enclosure: {MU_STAR_LO} < mu* < {MU_STAR_HI}')
print('  sign IV Gamma+G(Tm) >=0 on [g,mu*], equality at mu*')
P6=mu**6-3*mu**4+4*mu**3-12*mu**2+12*mu-6
assert_zero('IV dGamma factor form',
            sp.diff(r['Gamma'],mu)-(-P6/((mu-1)**3*(mu+1)**3)))
assert_nonnegative('IV -P6',-P6,lo,hi,strict=True)
print('  sign IV dGamma/dmu <0 (denominator (mu-1)^3<0)')

# V: true interval [1/2,g]; rational superset used except quad lemma.
r=regimes['V'];lo,hi=r['interval']
for nm,expr,strict in [('B-A',r['B']-r['A'],True),('1-B',1-r['B'],False),
                       ('C-1',r['Cc']-1,False),('N',r['N'],False),
                       ('D-C',r['D']-r['Cc'],True),('2-D',2-r['D'],True),
                       ('E-2',r['E']-2,True),('F-E',r['F']-r['E'],True),
                       ('4-F',4-r['F'],True),
                       ('-(phi1+tau)',-(Q(1,2,r['beta'])+r['tau']),False),
                       ('phi2-tau',Q(2,2,r['beta'])-r['tau'],True)]:
    assert_nonnegative('V '+nm,expr,lo,hi,strict=strict)
assert_zero('V A denominator form',r['A']-quad/((mu-1)*(mu+1)))
assert_zero('V phi0-tau form',(Q(0,3,r['beta'])-r['tau'])-(-quad/(mu+1)))
print('  sign V A>=0 and phi0-tau>=0 on [1/2,g] by quad lemma')
Tp=r['A']+r['B'];Tm=r['D']+r['N']-r['A']
GTp=Gval(Tp,[(-1,r['A']),(-1,r['B'])],1)
GTm=Gval(Tm,[(-1,r['A']),(-1,r['B']),(1,r['Cc']),(1,r['D'])],1)
assert_nonnegative('V Gamma-G(T+)',r['Gamma']-GTp,lo,hi,strict=True)
assert_nonnegative('V Gamma+G(T-)',r['Gamma']+GTm,lo,hi,strict=True)
Q3=2*mu**3-9*mu**2+6*mu-3
assert_zero('V dGamma factor form',
            sp.diff(r['Gamma'],mu)-(-2*Q3/((mu-1)**3*(mu+1)**3)))
assert_nonnegative('V -Q3',-Q3,lo,hi,strict=True)
print('  sign V dGamma/dmu <0 (denominator (mu-1)^3<0)')

# VI: exact rational interval [0,1/2].
r=regimes['VI'];lo,hi=r['interval']
for nm,expr,strict in [('A',r['A'],True),('1-A',1-r['A'],False),
                       ('D-1',r['D']-1,True),('2-D',2-r['D'],False),
                       ('E-2',r['E']-2,False),('F-E',r['F']-r['E'],False),
                       ('phi0-tau',Q(0,3,r['beta'])-r['tau'],True),
                       ('phi1+tau',Q(1,2,r['beta'])+r['tau'],False),
                       ('tau-phi1',r['tau']-Q(1,2,r['beta']),False),
                       ('phi2-tau',Q(2,2,r['beta'])-r['tau'],False)]:
    assert_nonnegative('VI '+nm,expr,lo,hi,strict=strict)
assert_zero('VI dGamma factor form',
            sp.diff(r['Gamma'],mu)-((3*mu**2+1)/((mu-1)**3*(mu+1)**3)))
print('  sign VI dGamma/dmu <=0, strict for mu>0 (numerator>0, denominator<0)')

print('\nEndpoint values')
for name in ['IV','V']:
    r=regimes[name]
    assert_zero(f'{name} Gamma(g)-(5-2sqrt5)',r['Gamma'].subs(mu,g)-(5-2*sp.sqrt(5)))
    print(f"  {name} C(g)={sp.simplify(r['C'].subs(mu,g))}")
for name in ['V','VI']:
    r=regimes[name]
    assert_zero(f'{name} Gamma(1/2)-19/9',r['Gamma'].subs(mu,sp.Rational(1,2))-sp.Rational(19,9))
    assert_zero(f'{name} C(1/2)-31/18',r['C'].subs(mu,sp.Rational(1,2))-sp.Rational(31,18))
r=regimes['VI']
assert_zero('VI Gamma(0)-3',r['Gamma'].subs(mu,0)-3)
assert_zero('VI C(0)-2',r['C'].subs(mu,0)-2)

print('\nRegime III-IV transition algebra')
b,N,D,al=sp.symbols('b N D al')
r=regimes['IV']
subs={b:r['B'],N:r['N'],D:r['D'],al:r['tau']}
L=D-(b+N);R=2+N-D
FIII=[-(1-b)+2*al*N/L,
      (2-D-N)+2*al*(N/L-(1-N)/R),
      -D*N+2*N*b-D-3*N+3]
am3=1-2*al/R-2*al/L
assert_zero('IV curve satisfies FIII1',FIII[0].subs(subs))
assert_zero('IV curve satisfies FIII2',FIII[1].subs(subs))
assert_zero('IV curve satisfies am=0',am3.subs(subs))
assert_zero('IV curve FIII3 factor form',
            FIII[2].subs(subs)-(-(mu-2)*P4/((mu-1)**2*(mu+1)**2)))
print('\nAll analytic assertions passed.')
