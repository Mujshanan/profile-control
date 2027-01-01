#!/usr/bin/env python3
"""Exact-rational interval certification for the reduced alpha-parameterized
primal-dual branches.

Every inclusion, sign check, preconditioner determinant, and derivative
enclosure below is evaluated with Fraction interval arithmetic.  Floating
point is used only to propose centers, radii, and preconditioners.
"""
import json, math, os, sys
from fractions import Fraction
import numpy as np
from scipy.optimize import root
import sympy as sp

A,b,N,D,k,al,mu = sp.symbols('A b N D k al mu')

class Iv:
    __slots__=('lo','hi')
    def __init__(self,lo,hi=None):
        self.lo=Fraction(lo); self.hi=self.lo if hi is None else Fraction(hi)
        if self.lo>self.hi: raise ValueError('empty interval')
    def __add__(self,o):
        o=o if isinstance(o,Iv) else Iv(o); return Iv(self.lo+o.lo,self.hi+o.hi)
    __radd__=__add__
    def __neg__(self): return Iv(-self.hi,-self.lo)
    def __sub__(self,o):
        o=o if isinstance(o,Iv) else Iv(o); return Iv(self.lo-o.hi,self.hi-o.lo)
    def __rsub__(self,o): return Iv(o)-self
    def __mul__(self,o):
        o=o if isinstance(o,Iv) else Iv(o)
        vals=[self.lo*o.lo,self.lo*o.hi,self.hi*o.lo,self.hi*o.hi]
        return Iv(min(vals),max(vals))
    __rmul__=__mul__
    def __truediv__(self,o):
        o=o if isinstance(o,Iv) else Iv(o)
        if o.lo<=0<=o.hi: raise ZeroDivisionError('interval division by zero-crossing interval')
        return self*Iv(Fraction(1,1)/o.hi,Fraction(1,1)/o.lo)
    def __rtruediv__(self,o): return Iv(o)/self
    def __pow__(self,n):
        if n<0: return Iv(1)/(self**(-n))
        if n==0: return Iv(1)
        r=Iv(1)
        for _ in range(n): r=r*self
        return r
    def intersect(self,o):
        lo=max(self.lo,o.lo); hi=min(self.hi,o.hi)
        return None if lo>hi else Iv(lo,hi)
    def width(self): return self.hi-self.lo

def eval_expr(expr,env):
    if isinstance(expr,sp.Symbol): return env[expr]
    if isinstance(expr,sp.Integer): return Iv(Fraction(int(expr)))
    if isinstance(expr,sp.Rational): return Iv(Fraction(int(expr.p),int(expr.q)))
    if isinstance(expr,sp.Float): return Iv(Fraction(str(expr)))
    if isinstance(expr,sp.Add):
        r=Iv(0)
        for t in expr.args: r=r+eval_expr(t,env)
        return r
    if isinstance(expr,sp.Mul):
        r=Iv(1)
        for t in expr.args: r=r*eval_expr(t,env)
        return r
    if isinstance(expr,sp.Pow):
        if not isinstance(expr.exp,sp.Integer): raise TypeError(f'non-integer power {expr}')
        return eval_expr(expr.base,env)**int(expr.exp)
    raise TypeError(f'unsupported expression {expr!r}')

class AForm:
    """Affine form const + coeff*delta, delta in [-h,h], with interval
    coefficients.  Used only for the parameter in F(center, alpha), where
    plain interval evaluation destroys correlations between equations."""
    __slots__=('const','coeff','h')
    def __init__(self,const,coeff=None,h=Fraction(0)):
        self.const=const if isinstance(const,Iv) else Iv(const)
        self.coeff=Iv(0) if coeff is None else (coeff if isinstance(coeff,Iv) else Iv(coeff))
        self.h=Fraction(h)
    def hull(self):
        r=max(abs(self.coeff.lo),abs(self.coeff.hi))*self.h
        return Iv(self.const.lo-r,self.const.hi+r)
    def __add__(self,o):
        o=o if isinstance(o,AForm) else AForm(o,h=self.h)
        return AForm(self.const+o.const,self.coeff+o.coeff,self.h)
    __radd__=__add__
    def __neg__(self): return AForm(-self.const,-self.coeff,self.h)
    def __sub__(self,o):
        o=o if isinstance(o,AForm) else AForm(o,h=self.h)
        return AForm(self.const-o.const,self.coeff-o.coeff,self.h)
    def __rsub__(self,o): return AForm(o,h=self.h)-self
    def __mul__(self,o):
        if isinstance(o,Iv): return AForm(self.const*o,self.coeff*o,self.h)
        if not isinstance(o,AForm): o=AForm(o,h=self.h)
        quad=(self.coeff*o.coeff)*Iv(Fraction(0),self.h*self.h)
        return AForm(self.const*o.const+quad,
                     self.const*o.coeff+o.const*self.coeff,self.h)
    __rmul__=__mul__
    def reciprocal(self):
        # 1/(c0+c1 d) = 1/c0 + d * (-c1/(c0*(c0+c1 d))), exact enclosure
        den=self.const+self.coeff*Iv(-self.h,self.h)
        return AForm(Iv(1)/self.const, (-self.coeff)/(self.const*den), self.h)
    def __truediv__(self,o):
        if isinstance(o,AForm):
            return self*o.reciprocal()
        return AForm(self.const/o,self.coeff/o,self.h)
    def __pow__(self,n):
        if n<0:
            return self.reciprocal()**(-n)
        r=AForm(Iv(1),h=self.h)
        for _ in range(n): r=r*self
        return r

def eval_affine(expr,env,h):
    if isinstance(expr,sp.Symbol):
        v=env[expr]
        return v if isinstance(v,AForm) else AForm(v,h=h)
    if isinstance(expr,(sp.Integer,sp.Rational,sp.Float)):
        return AForm(eval_expr(expr,{}),h=h)
    if isinstance(expr,sp.Add):
        r=AForm(Iv(0),h=h)
        for t in expr.args: r=r+eval_affine(t,env,h)
        return r
    if isinstance(expr,sp.Mul):
        r=AForm(Iv(1),h=h)
        for t in expr.args: r=r*eval_affine(t,env,h)
        return r
    if isinstance(expr,sp.Pow):
        if not isinstance(expr.exp,sp.Integer): raise TypeError(f'non-integer power {expr}')
        return eval_affine(expr.base,env,h)**int(expr.exp)
    raise TypeError(f'unsupported expression {expr!r}')

def eval_dual(expr,env,dvar):
    """Interval value and derivative by automatic differentiation on the
    original expression tree.  This avoids the severe dependency blow-up
    caused by interval-evaluating sympy's expanded derivative formulas."""
    if isinstance(expr,sp.Symbol):
        return env[expr], Iv(dvar.get(expr,0) if isinstance(dvar,dict) else (1 if expr==dvar else 0))
    if isinstance(expr,(sp.Integer,sp.Rational,sp.Float)):
        return eval_expr(expr,env), Iv(0)
    if isinstance(expr,sp.Add):
        v=Iv(0); d=Iv(0)
        for t in expr.args:
            tv,td=eval_dual(t,env,dvar); v=v+tv; d=d+td
        return v,d
    if isinstance(expr,sp.Mul):
        vals=[eval_dual(t,env,dvar) for t in expr.args]
        v=Iv(1)
        for tv,td in vals: v=v*tv
        d=Iv(0)
        for i,(tv,td) in enumerate(vals):
            term=td
            for j,(uv,ud) in enumerate(vals):
                if j!=i: term=term*uv
            d=d+term
        return v,d
    if isinstance(expr,sp.Pow):
        if not isinstance(expr.exp,sp.Integer): raise TypeError(f'non-integer power {expr}')
        n=int(expr.exp); bv,bd=eval_dual(expr.base,env,dvar)
        if n==0: return Iv(1),Iv(0)
        return bv**n, Iv(n)*(bv**(n-1))*bd
    raise TypeError(f'unsupported expression {expr!r}')

def eval_grad(expr,env,dvars):
    if isinstance(expr,sp.Symbol):
        return env[expr],[Iv(1 if expr==v else 0) for v in dvars]
    if isinstance(expr,(sp.Integer,sp.Rational,sp.Float)):
        return eval_expr(expr,env),[Iv(0) for _ in dvars]
    if isinstance(expr,sp.Add):
        v=Iv(0);g=[Iv(0) for _ in dvars]
        for t in expr.args:
            tv,tg=eval_grad(t,env,dvars);v=v+tv;g=[g[i]+tg[i] for i in range(len(dvars))]
        return v,g
    if isinstance(expr,sp.Mul):
        vals=[eval_grad(t,env,dvars) for t in expr.args]
        v=Iv(1)
        for tv,tg in vals:v=v*tv
        g=[]
        for i in range(len(dvars)):
            total=Iv(0)
            for a,(tv,tg) in enumerate(vals):
                term=tg[i]
                for b,(uv,ug) in enumerate(vals):
                    if b!=a:term=term*uv
                total=total+term
            g.append(total)
        return v,g
    if isinstance(expr,sp.Pow):
        if not isinstance(expr.exp,sp.Integer):raise TypeError(f'non-integer power {expr}')
        n=int(expr.exp);bv,bg=eval_grad(expr.base,env,dvars)
        if n==0:return Iv(1),[Iv(0) for _ in dvars]
        return bv**n,[Iv(n)*(bv**(n-1))*bg[i] for i in range(len(dvars))]
    raise TypeError(f'unsupported expression {expr!r}')

def det_fraction(M):
    M=[row[:] for row in M]; n=len(M); det=Fraction(1); prev=Fraction(1)
    for i in range(n-1):
        piv=next((r for r in range(i,n) if M[r][i]!=0),None)
        if piv is None: return Fraction(0)
        if piv!=i: M[i],M[piv]=M[piv],M[i]; det=-det
        for r in range(i+1,n):
            for c in range(i+1,n):
                M[r][c]=(M[r][c]*M[i][i]-M[r][i]*M[i][c])/prev
            M[r][i]=Fraction(0)
        prev=M[i][i]
        if prev==0: return Fraction(0)
    return det*M[n-1][n-1]

def frac_str(x): return f'{x.numerator}/{x.denominator}'
def parse_frac(s): return Fraction(s)
def exact_fraction(x):
    """Convert an endpoint/chunk specification to an exact Fraction.

    Floats are interpreted through their decimal repr, matching the values
    written in the stage driver (for example 0.042 means 21/500).  All
    subsequent tiling arithmetic is exact rational arithmetic.
    """
    if isinstance(x,Fraction): return x
    if isinstance(x,int): return Fraction(x)
    return Fraction(str(x))

class System:
    def __init__(self,name,exprs,variables,param=al):
        self.name=name; self.exprs=list(exprs); self.vars=list(variables); self.param=param
        self.jac=[[sp.diff(e,v) for v in self.vars] for e in self.exprs]
        args=self.vars+([param] if param is not None else [])
        self.Fnum=sp.lambdify(args,self.exprs,'numpy')
        self.Jnum=sp.lambdify(args,self.jac,'numpy')
        self.Falnum=sp.lambdify(args,[sp.diff(e,param) for e in self.exprs],'numpy') if param is not None else None
        self.checks={}; self.derivs={}
    def f(self,x,alpha=None):
        args=list(x)+([alpha] if self.param is not None else [])
        return np.array(self.Fnum(*args),dtype=float).ravel()
    def jac_num(self,x,alpha=None):
        args=list(x)+([alpha] if self.param is not None else [])
        return np.array(self.Jnum(*args),dtype=float)
    def fal(self,x,alpha):
        return np.array(self.Falnum(*x,alpha),dtype=float).ravel()

def krawczyk(system,center,radii,alpha_iv,Yfloat):
    n=len(center)
    box=[Iv(center[i]-radii[i],center[i]+radii[i]) for i in range(n)]
    env_c={v:Iv(center[i]) for i,v in enumerate(system.vars)}
    env_b={v:box[i] for i,v in enumerate(system.vars)}
    if system.param is not None:
        env_c[system.param]=alpha_iv; env_b[system.param]=alpha_iv
    if system.param is not None:
        amid=(alpha_iv.lo+alpha_iv.hi)/2; ah=(alpha_iv.hi-alpha_iv.lo)/2
        env_c[system.param]=AForm(Iv(amid),Iv(1),ah)
        Fc=[eval_affine(e,env_c,ah) for e in system.exprs]
    else:
        ah=Fraction(0)
        Fc=[AForm(eval_expr(e,env_c),h=ah) for e in system.exprs]
    Jiv=[eval_grad(e,env_b,system.vars)[1] for e in system.exprs]
    # Yfloat may be a floating-point proposal or an exact Fraction matrix
    # read back from a certificate record.  In the latter case use it
    # unchanged so replay reproduces the stored K box exactly.
    Y=[[Yfloat[i][j] if isinstance(Yfloat[i][j],Fraction)
        else Fraction(str(round(float(Yfloat[i][j]),12)))
        for j in range(n)] for i in range(n)]
    detY=det_fraction(Y)
    if detY==0: return None
    # K = c - Y Fc + (I-YJ)(box-c)
    K=[]; Mrows=[]
    for i in range(n):
        s=AForm(Iv(center[i]),h=ah); Mrow=[]
        for j in range(n): s=s-Y[i][j]*Fc[j]
        for j in range(n):
            mij=(Iv(1) if i==j else Iv(0))
            for t in range(n): mij=mij-Y[i][t]*Jiv[t][j]
            Mrow.append(mij); s=s+mij*Iv(-radii[j],radii[j])
        Mrows.append(Mrow); K.append(s.hull())
    margins=[min(K[i].lo-box[i].lo,box[i].hi-K[i].hi) for i in range(n)]
    if any(m<=0 for m in margins): return None
    inter=[box[i].intersect(K[i]) for i in range(n)]
    return dict(box=box,K=K,inter=inter,Jiv=Jiv,Y=Y,M=Mrows,detY=detY,margin=min(margins),margins=margins)

def derivative_enclosure(system,cert,alpha_iv,w_center,w_radii):
    n=len(w_center)
    env={v:cert['inter'][i] for i,v in enumerate(system.vars)}
    env[system.param]=alpha_iv
    # Directional derivative J*w_center + F_alpha, evaluated by AD over the
    # whole box/parameter interval.  Centering is essential: the uncentered
    # form loses the correlation in (I-YJ)*w.
    direction={v:w_center[i] for i,v in enumerate(system.vars)}
    direction[system.param]=Fraction(1)
    cache_key=(tuple(w_center),alpha_iv.lo,alpha_iv.hi,
               tuple((v.lo,v.hi) for v in cert['inter']))
    if cert.get('_dir_key')==cache_key:
        dir_deriv=cert['_dir_deriv']
    else:
        dir_deriv=[eval_dual(e,env,direction)[1] for e in system.exprs]
        cert['_dir_key']=cache_key; cert['_dir_deriv']=dir_deriv
    Y=cert['Y']; Jiv=cert['Jiv']
    W=[Iv(w_center[i]-w_radii[i],w_center[i]+w_radii[i]) for i in range(n)]
    T=[]
    for i in range(n):
        s=Iv(w_center[i])
        for j in range(n): s=s-Y[i][j]*dir_deriv[j]
        for j in range(n):
            s=s+cert['M'][i][j]*Iv(-w_radii[j],w_radii[j])
        T.append(s)
    if any(not (W[i].lo<T[i].lo and T[i].hi<W[i].hi) for i in range(n)):
        return None
    cert['_deriv_T']=T
    cert['_deriv_margins']=[min(T[i].lo-W[i].lo,W[i].hi-T[i].hi) for i in range(n)]
    return W

def deriv_quantity(system,qexpr,cert,alpha_iv,W):
    env={v:cert['inter'][i] for i,v in enumerate(system.vars)}
    env[system.param]=alpha_iv
    total=eval_dual(qexpr,env,system.param)[1]
    for i,v in enumerate(system.vars):
        total=total+eval_dual(qexpr,env,v)[1]*W[i]
    return total

def round_frac(x,digits=12):
    return Fraction(str(round(float(x),digits)))
def ceil_frac(x,digits=12):
    q=10**digits
    return Fraction(math.ceil(float(x)*q),q)

def try_segment(system,alo,ahi,guess,check_names,deriv_names):
    alo=exact_fraction(alo); ahi=exact_fraction(ahi)
    if not alo<ahi: raise ValueError('empty alpha segment')
    amid=float((alo+ahi)/2); width=float(ahi-alo)
    sol=root(lambda x:system.f(x,amid),guess,method='hybr')
    if (not sol.success or not np.all(np.isfinite(sol.x))
            or not np.all(np.isfinite(sol.fun))
            or np.max(np.abs(sol.fun))>1e-9): return None
    x=sol.x
    J=system.jac_num(x,amid)
    try:
        dxda=np.linalg.solve(J,-system.fal(x,amid)); Y=np.linalg.inv(J)
    except np.linalg.LinAlgError:
        return None
    if not (np.all(np.isfinite(dxda)) and np.all(np.isfinite(Y))):
        return None
    center=[round_frac(v) for v in x]
    alpha_iv=Iv(alo,ahi)
    for scale in [1.6,2.2,3.0,4.5,7.0,11.0]:
        radii=[ceil_frac(abs(dxda[i])*width/2*scale+1e-9+width*0.0005) for i in range(len(x))]
        try: cert=krawczyk(system,center,radii,alpha_iv,Y)
        except ZeroDivisionError: continue
        if cert is None: continue
        env={v:cert['inter'][i] for i,v in enumerate(system.vars)}; env[system.param]=alpha_iv
        check_vals={}; ok=True
        for name in check_names:
            expr,mode=system.checks[name]
            try: val=eval_expr(expr,env)
            except ZeroDivisionError: ok=False; break
            check_vals[name]=val
            if mode=='>' and not val.lo>0: ok=False; break
            if mode=='>=' and not val.lo>=0: ok=False; break
        if not ok: continue
        # derivative enclosure, if requested
        W=None; deriv_vals={}; w_center_store=None; w_radii_store=None
        if deriv_names:
            for wscale,wbase in [(0.01,0.002),(0.02,0.005),(0.04,0.01),(0.08,0.01),(0.15,0.03),(0.3,0.08),(0.6,0.2)]:
                w_center=[round_frac(v) for v in dxda]
                w_radii=[ceil_frac(abs(dxda[i])*wscale+wbase) for i in range(len(x))]
                try: Wtry=derivative_enclosure(system,cert,alpha_iv,w_center,w_radii)
                except ZeroDivisionError: Wtry=None
                if Wtry is None: continue
                vals={}; good=True
                for name in deriv_names:
                    qexpr,sign=system.derivs[name]
                    try:
                        val=deriv_quantity(system,qexpr,cert,alpha_iv,Wtry)
                    except ZeroDivisionError:
                        good=False; break
                    vals[name]=val
                    if sign>0 and not val.lo>0: good=False; break
                    if sign<0 and not val.hi<0: good=False; break
                if good:
                    W=Wtry; deriv_vals=vals
                    w_center_store=w_center; w_radii_store=w_radii; break
            if W is None: continue
        rec=dict(system=system.name,variables=[str(v) for v in system.vars],
                 parameter=str(system.param),
                 alpha=[frac_str(alo),frac_str(ahi)],
                 center=[frac_str(v) for v in center],radii=[frac_str(v) for v in radii],
                 Y=[[frac_str(v) for v in row] for row in cert['Y']],
                 detY=frac_str(cert['detY']),
                 kbox=[[frac_str(v.lo),frac_str(v.hi)] for v in cert['K']],
                 margin=frac_str(cert['margin']),
                 margins=[frac_str(v) for v in cert['margins']],
                 margin_float=float(cert['margin']),
                 checks={name:frac_str(val.lo) for name,val in check_vals.items()},
                 check_bounds={name:[frac_str(val.lo),frac_str(val.hi)]
                               for name,val in check_vals.items()},
                 checks_float={name:float(val.lo) for name,val in check_vals.items()},
                 derivs={name:[frac_str(val.lo),frac_str(val.hi)]
                         for name,val in deriv_vals.items()},
                 derivs_float={name:[float(val.lo),float(val.hi)]
                               for name,val in deriv_vals.items()},
                 _center_float=[float(v) for v in center])
        if W is not None:
            rec['W_center']=[frac_str(v) for v in w_center_store]
            rec['W_radii']=[frac_str(v) for v in w_radii_store]
            rec['W_box']=[[frac_str(v.lo),frac_str(v.hi)] for v in W]
            rec['W_Tbox']=[[frac_str(v.lo),frac_str(v.hi)] for v in cert['_deriv_T']]
            rec['W_margins']=[frac_str(v) for v in cert['_deriv_margins']]
        else:
            rec['W_center']=None; rec['W_radii']=None
        return rec
    return None

def certify_segment(system,alo,ahi,guess,check_names,deriv_names,depth=0):
    alo=exact_fraction(alo); ahi=exact_fraction(ahi)
    rec=try_segment(system,alo,ahi,guess,check_names,deriv_names)
    if rec is not None: return [rec]
    if depth>=14: raise RuntimeError(f'failed segment {system.name} [{alo},{ahi}]')
    mid=(alo+ahi)/2
    left=certify_segment(system,alo,mid,guess,check_names,deriv_names,depth+1)
    right=certify_segment(system,mid,ahi,left[-1]['_center_float'],check_names,deriv_names,depth+1)
    return left+right

def certify_range(system,alo,ahi,guess,check_names,deriv_names,chunk):
    alo=exact_fraction(alo); ahi=exact_fraction(ahi); chunk=exact_fraction(chunk)
    if not alo<ahi: raise ValueError('empty alpha range')
    if chunk<=0: raise ValueError('chunk must be positive')
    records=[]; x=alo; g=list(guess)
    while x<ahi:
        y=min(ahi,x+chunk)
        if y<=x: raise RuntimeError('alpha tiling failed to advance')
        recs=certify_segment(system,x,y,g,check_names,deriv_names)
        records+=recs; g=recs[-1]['_center_float']; x=y
    return records

def certify_point(system,guess,check_names):
    sol=root(lambda x:system.f(x),guess,method='hybr')
    if not sol.success or np.max(np.abs(sol.fun))>1e-10:
        raise RuntimeError(f'point solve failed {system.name}: {sol.x} {sol.fun}')
    if not np.all(np.isfinite(sol.x)): raise RuntimeError(f'point solve nonfinite {system.name}')
    x=sol.x; J=system.jac_num(x)
    try:
        Y=np.linalg.inv(J)
    except np.linalg.LinAlgError as exc:
        raise RuntimeError(f'point Jacobian singular {system.name}') from exc
    if not np.all(np.isfinite(Y)): raise RuntimeError(f'point preconditioner nonfinite {system.name}')
    center=[round_frac(v) for v in x]
    for radius in [1e-7,3e-7,1e-6,3e-6,1e-5]:
        radii=[ceil_frac(radius) for _ in x]
        try: cert=krawczyk(system,center,radii,None,Y)
        except ZeroDivisionError: continue
        if cert is None: continue
        env={v:cert['inter'][i] for i,v in enumerate(system.vars)}
        vals={}; ok=True
        for name in check_names:
            expr,mode=system.checks[name]
            try:
                val=eval_expr(expr,env)
            except ZeroDivisionError:
                ok=False; break
            vals[name]=val
            if mode=='>' and not val.lo>0: ok=False; break
            if mode=='>=' and not val.lo>=0: ok=False; break
        if not ok: continue
        return dict(system=system.name,variables=[str(v) for v in system.vars],
                    parameter=None,
                    center=[frac_str(v) for v in center],
                    radii=[frac_str(v) for v in radii],
                    Y=[[frac_str(v) for v in row] for row in cert['Y']],
                    detY=frac_str(cert['detY']),
                    kbox=[[frac_str(v.lo),frac_str(v.hi)] for v in cert['K']],
                    margin=frac_str(cert['margin']),
                    margins=[frac_str(v) for v in cert['margins']],
                    margin_float=float(cert['margin']),
                    checks={name:frac_str(val.lo) for name,val in vals.items()},
                    check_bounds={name:[frac_str(val.lo),frac_str(val.hi)]
                                  for name,val in vals.items()},
                    checks_float={name:float(val.lo) for name,val in vals.items()},
                    derivs={},derivs_float={},W_center=None,W_radii=None,
                    _center_float=[float(v) for v in center])
    raise RuntimeError(f'point certification failed {system.name}')

# ---------------- systems ----------------
def build_systems():
    systems={}
    # Endpoint transformed variables A,b,N,k, k=alpha/L, D=b+N+alpha/k
    Dd=b+N+al/k; W=b-A; c=b+N; R=2+A-b-al/k; sp_=A+b; sm=Dd+N-A
    ap=1-2*al/W-2*k; am=1-2*al/R-2*k; muu=1-2*al/R
    s=System('endpoint',[A+b-1+2*k*(N-A)-2*al*A/W,
                         2-Dd-N+A+2*k*(N-A)-2*al*(1-N)/R,
                         A*(Dd+b-A+N)-N*(Dd-b),
                         -A**2+A*Dd+A-Dd+N*b-3*N+3-A*b],[A,b,N,k])
    s.checks={'A':(A,'>'),'W':(W,'>'),'N':(N,'>'),'k':(k,'>'),'L':(al/k,'>='),
              'sp_lt_1':(1-sp_,'>'),'c_gt_1':(c-1,'>'),'D_lt_2':(2-Dd,'>'),
              'sm_gt_2':(sm-2,'>'),'one_minus_N':(1-N,'>'),'R':(R,'>'),
              'ap':(ap,'>'),'am':(am,'>'),'mu':(muu,'>'),'N_minus_A':(N-A,'>')}
    s.derivs={'dGamma':(A*b,1),'dap':(ap,-1)}
    systems['endpoint']=s

    # Regime I
    W=b-A;c=b+N;L=D-c;R=2+N-D+A;sp_=A+b;sm=D+N-A
    ap=1-2*al/W-2*al/L;am=1-2*al/R-2*al/L;muu=1-2*al/R
    F_I=[(A+b-1)+2*al*((N-A)/L-A/W),
         (2-D-N+A)+2*al*((N-A)/L-(1-N)/R),
         A*(D+b-A+N)-N*(D-b),
         -A**2+A*D+A-D+N*b-3*N+3-A*b]
    s=System('regime_I',F_I,[A,b,N,D])
    s.checks={'A':(A,'>'),'W':(W,'>'),'N':(N,'>'),'L':(L,'>'),'sp_lt_1':(1-sp_,'>'),
              'c_gt_1':(c-1,'>'),'D_lt_2':(2-D,'>'),'sm_gt_2':(sm-2,'>'),
              'one_minus_N':(1-N,'>'),'R':(R,'>'),'ap':(ap,'>'),'am':(am,'>'),'mu':(muu,'>'),'N_minus_A':(N-A,'>')}
    s.derivs={'dGamma':(A*b,1),'dap':(ap,-1)}
    systems['regime_I']=s

    # Regime II, ap=0
    GamII=A**2-A*D-A*N+D*N-N*b
    F_II=[1-2*al*(1/W+1/L),
          -(1-b)/W+(c-1)/L,
          (2-D-N+A)+2*al*((N-A)/L-(1-N)/R),
          -2*A**2+2*A*D+A*N-D*N+2*N*b+A-D-3*N+3]
    s=System('regime_II',F_II,[A,b,N,D])
    s.checks={'A':(A,'>'),'W':(W,'>'),'N':(N,'>'),'L':(L,'>'),'sp_lt_1':(1-sp_,'>'),
              'b_lt_1':(1-b,'>'),'c_gt_1':(c-1,'>'),'D_lt_2':(2-D,'>'),
              'sm_gt_2':(sm-2,'>'),'one_minus_N':(1-N,'>'),'R':(R,'>'),
              'am':(am,'>'),'mu':(muu,'>'),'gapGamma':(GamII-A*b,'>'),'N_minus_A':(N-A,'>')}
    s.derivs={'dGamma':(GamII,1),'dgapGamma':(GamII-A*b,1),'dA':(A,-1)}
    systems['regime_II']=s

    # Regime III, A=0; variables b,N,D
    c3=b+N;L3=D-c3;R3=2+N-D;sm3=D+N
    am3=1-2*al/R3-2*al/L3;mu3=1-2*al/R3;q0gap=-1+2*al*D/L3
    F_III=[-(1-b)+2*al*N/L3,
           (2-D-N)+2*al*(N/L3-(1-N)/R3),
           -D*N+2*N*b-D-3*N+3]
    s=System('regime_III',F_III,[b,N,D])
    s.checks={'b':(b,'>'),'N':(N,'>'),'L':(L3,'>'),'b_lt_1':(1-b,'>'),
              'c_gt_1':(c3-1,'>'),'D_lt_2':(2-D,'>'),'sm_gt_2':(sm3-2,'>'),
              'one_minus_N':(1-N,'>'),'R':(R3,'>'),'am':(am3,'>'),'mu':(mu3,'>'),
              'q0gap':(q0gap,'>')}
    s.derivs={'dGamma':(N*(D-b),1),'dq0gap':(q0gap,1),'dam':(am3,-1)}
    systems['regime_III']=s

    # Transition point systems, alpha included as a variable.
    # ap=0 on regime I equations
    s=System('trans_ap0',F_I+[ap],[A,b,N,D,al],param=None)
    s.checks={'A':(A,'>'),'W':(W,'>'),'N':(N,'>'),'L':(L,'>'),'sp_lt_1':(1-sp_,'>'),
              'c_gt_1':(c-1,'>'),'D_lt_2':(2-D,'>'),'sm_gt_2':(sm-2,'>'),
              'one_minus_N':(1-N,'>'),'R':(R,'>'),'am':(am,'>'),'mu':(muu,'>'),'alpha':(al,'>'),'N_minus_A':(N-A,'>')}
    systems['trans_ap0']=s
    # A=0 on regime II equations
    s=System('trans_A0',F_II+[A],[A,b,N,D,al],param=None)
    s.checks={'W':(W,'>'),'N':(N,'>'),'L':(L,'>'),'b_lt_1':(1-b,'>'),
              'c_gt_1':(c-1,'>'),'D_lt_2':(2-D,'>'),'sm_gt_2':(sm-2,'>'),
              'one_minus_N':(1-N,'>'),'R':(R,'>'),'am':(am,'>'),'mu':(muu,'>'),
              'gapGamma':(GamII-A*b,'>'),'alpha':(al,'>')}
    systems['trans_A0']=s
    # am=0 on regime III equations
    s=System('trans_am0',F_III+[am3],[b,N,D,al],param=None)
    s.checks={'b':(b,'>'),'N':(N,'>'),'L':(L3,'>'),'b_lt_1':(1-b,'>'),
              'c_gt_1':(c3-1,'>'),'D_lt_2':(2-D,'>'),'sm_gt_2':(sm3-2,'>'),
              'one_minus_N':(1-N,'>'),'R':(R3,'>'),'mu':(mu3,'>'),
              'q0gap':(q0gap,'>'),'alpha':(al,'>')}
    systems['trans_am0']=s
    return systems

def system_metadata(systems,names=None):
    """JSON-serializable definitions of the encoded systems.

    Expressions are stored as strings so a replay verifier can reconstruct
    the exact systems from the certificate file plus this library's interval
    arithmetic, without trusting hidden state in the generating process.
    """
    if names is None: names=list(systems)
    out={}
    for name in names:
        s=systems[name]
        out[name]=dict(
            variables=[str(v) for v in s.vars],
            parameter=None if s.param is None else str(s.param),
            expressions=[str(e) for e in s.exprs],
            checks={k:dict(expression=str(v[0]),mode=v[1])
                    for k,v in s.checks.items()},
            derivs={k:dict(expression=str(v[0]),sign=v[1])
                    for k,v in s.derivs.items()})
    return out

def strip_private(obj):
    if isinstance(obj,dict): return {k:strip_private(v) for k,v in obj.items() if not k.startswith('_')}
    if isinstance(obj,list): return [strip_private(v) for v in obj]
    return obj

def main():
    systems=build_systems(); out={}
    # Endpoint + regime I in transformed variables A,b,N,k (k=alpha/L).
    # This system is regular at alpha=0 and stable along the whole branch.
    guess=[0.2382544103,0.6888292000,0.8113,0.0637]
    checks=list(systems['endpoint'].checks)
    recs=certify_range(systems['endpoint'],0.0,0.01,guess,checks,['dGamma','dap'],0.0002)
    recs+=certify_range(systems['endpoint'],0.01,0.0842,recs[-1]['_center_float'],checks,['dGamma','dap'],0.001)
    out['endpoint_regime_I']=recs; print('endpoint_regime_I',len(recs),'min margin',min(r['margin_float'] for r in recs),
          'min dGamma',min(r['derivs_float']['dGamma'][0] for r in recs),
          'max dap',max(r['derivs_float']['dap'][1] for r in recs))
    guess=recs[-1]['_center_float']
    recs=certify_range(systems['endpoint'],0.0842,0.0843,guess,
        [n for n in checks if n!='ap'],['dGamma','dap'],0.0001)
    out['regime_I_transition']=recs; print('regime_I_transition',len(recs))
    # transition ap0
    rec=certify_point(systems['trans_ap0'],[0.297887002375,0.627701743224,0.761013944561,1.73307444,0.084232466926],
                      list(systems['trans_ap0'].checks))
    out['trans_ap0']=rec; print('trans_ap0',rec['_center_float'],'kbox alpha',rec['kbox'][4])
    # regime II transition neighborhood and main
    guess=[0.297887002375,0.627701743224,0.761013944561,1.73307444]
    checksII=list(systems['regime_II'].checks)
    recs=certify_range(systems['regime_II'],0.0842,0.0843,guess,
        [n for n in checksII if n!='gapGamma'],['dGamma','dgapGamma'],0.0001)
    out['regime_II_transition']=recs; print('regime_II_transition',len(recs))
    guess=recs[-1]['_center_float']
    recs=certify_range(systems['regime_II'],0.0843,0.1420,guess,checksII,['dGamma'],0.001)
    out['regime_II']=recs; print('regime_II',len(recs),'min margin',min(r['margin_float'] for r in recs),
          'min dGamma',min(r['derivs_float']['dGamma'][0] for r in recs))
    guess=recs[-1]['_center_float']
    recs=certify_range(systems['regime_II'],0.1420,0.1423,guess,
        [n for n in checksII if n!='A'],['dGamma','dA'],0.0001)
    out['regime_II_A_transition']=recs; print('regime_II_A_transition',len(recs))
    rec=certify_point(systems['trans_A0'],[0.0,0.734659315598,0.432854410193,1.631316,0.142155787541],
                      list(systems['trans_A0'].checks))
    out['trans_A0']=rec; print('trans_A0',rec['_center_float'],'kbox alpha',rec['kbox'][4])
    # regime III
    guess=[0.734659315598,0.432854410193,1.631316]
    checksIII=list(systems['regime_III'].checks)
    recs=certify_range(systems['regime_III'],0.1420,0.1423,guess,
        [n for n in checksIII if n!='q0gap'],['dGamma','dq0gap'],0.0001)
    out['regime_III_transition']=recs; print('regime_III_transition',len(recs))
    guess=recs[-1]['_center_float']
    recs=certify_range(systems['regime_III'],0.1423,0.1482,guess,checksIII,['dGamma'],0.0005)
    out['regime_III']=recs; print('regime_III',len(recs),'min margin',min(r['margin_float'] for r in recs),
          'min dGamma',min(r['derivs_float']['dGamma'][0] for r in recs))
    guess=recs[-1]['_center_float']
    recs=certify_range(systems['regime_III'],0.1482,0.1483,guess,
        [n for n in checksIII if n!='am'],['dGamma','dam'],0.0001)
    out['regime_III_am_transition']=recs; print('regime_III_am_transition',len(recs))
    rec=certify_point(systems['trans_am0'],[0.728046801208,0.431592689922,1.630115396164,0.148227055643],
                      list(systems['trans_am0'].checks))
    out['trans_am0']=rec; print('trans_am0',rec['_center_float'],'kbox alpha',rec['kbox'][3])
    out_path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'reduced_branch_certificate.json')
    with open(out_path,'w') as f:
        json.dump(strip_private(out),f,indent=1)
    print('wrote',out_path)

if __name__=='__main__':
    main()
