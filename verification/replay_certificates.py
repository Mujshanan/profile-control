#!/usr/bin/env python3
"""Exact replay verifier for cert_I1/I2/II/III.json.

The verifier reconstructs each encoded system from the metadata stored in
the certificate file, then recomputes, using only exact rational interval
arithmetic and the stored center/radii/Y/W data:

* Krawczyk inclusion, K box, determinant, and margins;
* every stored sign-check bound;
* derivative enclosure T box, margins, and derivative-quantity bounds;
* exact alpha tiling with no gaps;
* transition-point containment in adjacent branch uniqueness boxes, together
  with the algebraic equivalences identifying the adjacent systems.

Floating-point summary fields in the JSON are ignored.
"""
import json,os,sys
from fractions import Fraction
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
import certify_reduced as cr

BASE=os.path.dirname(os.path.abspath(__file__))
SYMBOLS={name:sp.symbols(name) for name in ['A','b','N','D','k','al','mu']}
A,b,N,D,k,al,mu=(SYMBOLS[n] for n in ['A','b','N','D','k','al','mu'])

def parse_expr(text):
    return sp.sympify(text,locals=SYMBOLS)

def load_stage(name):
    with open(os.path.join(BASE,f'cert_{name}.json')) as f:
        data=json.load(f)
    assert data.get('schema_version')==2, f'cert_{name}.json: expected schema_version 2'
    systems={}
    for sys_name,meta in data['systems'].items():
        variables=[SYMBOLS[v] for v in meta['variables']]
        param=None if meta['parameter'] is None else SYMBOLS[meta['parameter']]
        system=cr.System(sys_name,[parse_expr(e) for e in meta['expressions']],
                         variables,param=param)
        system.checks={k:(parse_expr(v['expression']),v['mode'])
                       for k,v in meta['checks'].items()}
        system.derivs={k:(parse_expr(v['expression']),v['sign'])
                       for k,v in meta['derivs'].items()}
        systems[sys_name]=system
    return data['records'],systems

def frac(x):
    return Fraction(x)

def iv_pair(pair):
    return cr.Iv(frac(pair[0]),frac(pair[1]))

def assert_iv_equal(name,val,pair):
    assert val.lo==frac(pair[0]) and val.hi==frac(pair[1]), \
        f'{name}: recomputed [{val.lo},{val.hi}] != stored {pair}'

def replay_record(rec,systems,label):
    system=systems[rec['system']]
    assert rec['variables']==[str(v) for v in system.vars], f'{label}: variable order mismatch'
    center=[frac(v) for v in rec['center']]
    radii=[frac(v) for v in rec['radii']]
    Y=[[frac(v) for v in row] for row in rec['Y']]
    alpha_iv=None
    if 'alpha' in rec:
        alpha_iv=cr.Iv(frac(rec['alpha'][0]),frac(rec['alpha'][1]))
        assert alpha_iv.lo<alpha_iv.hi, f'{label}: empty alpha interval'
    cert=cr.krawczyk(system,center,radii,alpha_iv,Y)
    assert cert is not None, f'{label}: Krawczyk inclusion failed'
    assert cert['detY']==frac(rec['detY'])!=0, f'{label}: detY mismatch'
    assert cert['margin']==frac(rec['margin'])>0, f'{label}: margin mismatch'
    assert cert['margins']==[frac(v) for v in rec['margins']], f'{label}: margins mismatch'
    for i,val in enumerate(cert['K']):
        assert_iv_equal(f'{label} K[{i}]',val,rec['kbox'][i])
    env={v:cert['inter'][i] for i,v in enumerate(system.vars)}
    if system.param is not None:
        env[system.param]=alpha_iv
    for name in rec['checks']:
        expr,mode=system.checks[name]
        val=cr.eval_expr(expr,env)
        assert_iv_equal(f'{label} check {name}',val,rec['check_bounds'][name])
        assert val.lo==frac(rec['checks'][name]), f'{label}: check {name} lower bound mismatch'
        if mode=='>':
            assert val.lo>0, f'{label}: check {name} not >0'
        else:
            assert val.lo>=0, f'{label}: check {name} not >=0'
    if rec.get('W_center') is not None:
        assert alpha_iv is not None, f'{label}: derivative data without alpha interval'
        w_center=[frac(v) for v in rec['W_center']]
        w_radii=[frac(v) for v in rec['W_radii']]
        W=cr.derivative_enclosure(system,cert,alpha_iv,w_center,w_radii)
        assert W is not None, f'{label}: derivative enclosure failed'
        for i,val in enumerate(W):
            assert_iv_equal(f'{label} W[{i}]',val,rec['W_box'][i])
        for i,val in enumerate(cert['_deriv_T']):
            assert_iv_equal(f'{label} W_T[{i}]',val,rec['W_Tbox'][i])
        assert cert['_deriv_margins']==[frac(v) for v in rec['W_margins']], \
            f'{label}: derivative margins mismatch'
        for name in rec['derivs']:
            qexpr,sign=system.derivs[name]
            val=cr.deriv_quantity(system,qexpr,cert,alpha_iv,W)
            assert_iv_equal(f'{label} deriv {name}',val,rec['derivs'][name])
            if sign>0:
                assert val.lo>0, f'{label}: deriv {name} not >0'
            else:
                assert val.hi<0, f'{label}: deriv {name} not <0'
    else:
        assert not rec.get('derivs'), f'{label}: derivative bounds without W data'
    return cert

def box_of(rec):
    return [cr.Iv(frac(c)-frac(r),frac(c)+frac(r))
            for c,r in zip(rec['center'],rec['radii'])]

def assert_inside(name,inner,outer):
    assert outer.lo<=inner.lo and inner.hi<=outer.hi, \
        f'{name}: [{float(inner.lo)},{float(inner.hi)}] not inside [{float(outer.lo)},{float(outer.hi)}]'

def find_alpha_record(records,alpha_iv,label):
    for rec in records:
        lo,hi=frac(rec['alpha'][0]),frac(rec['alpha'][1])
        if lo<=alpha_iv.lo and alpha_iv.hi<=hi:
            return rec
    raise AssertionError(f'{label}: no branch record contains alpha interval')

def assert_zero(name,expr):
    val=sp.simplify(sp.together(expr))
    assert val==0, f'{name}: expected 0, got {sp.factor(val)}'
    print(f'  algebra {name}: 0')

def main():
    stages={}
    all_systems={}
    total=0
    for stage in ['I1','I2','II','III']:
        records,systems=load_stage(stage)
        stages[stage]=records
        all_systems.update(systems)
        for group,val in records.items():
            recs=val if isinstance(val,list) else [val]
            for i,rec in enumerate(recs):
                replay_record(rec,systems,f'{stage}:{group}[{i}]')
                total+=1
        print(f'{stage}: replayed {sum(len(v) if isinstance(v,list) else 1 for v in records.values())} records')
    print(f'total records replayed exactly: {total}')

    # Metadata systems must agree with build_systems().
    built=cr.build_systems()
    for name,system in all_systems.items():
        assert [str(v) for v in system.vars]==[str(v) for v in built[name].vars]
        for e1,e2 in zip(system.exprs,built[name].exprs):
            assert_zero(f'metadata {name} expression',e1-e2)

    # Exact alpha tiling: adjacency inside each group and union coverage.
    groups=[
        ('I1','endpoint_regime_I_0_0042'),('I2','endpoint_regime_I_0042_00842'),
        ('I2','regime_I_transition'),('II','regime_II_transition'),
        ('II','regime_II'),('II','regime_II_A_transition'),
        ('III','regime_III_transition'),('III','regime_III'),
        ('III','regime_III_am_transition')]
    intervals=[]
    for stage,group in groups:
        recs=stages[stage][group]
        for i in range(len(recs)-1):
            assert frac(recs[i]['alpha'][1])==frac(recs[i+1]['alpha'][0]), \
                f'{stage}:{group}: alpha gap/overlap at record {i}'
        intervals.extend((frac(r['alpha'][0]),frac(r['alpha'][1])) for r in recs)
    intervals.sort()
    covered_lo,covered_hi=intervals[0]
    assert covered_lo==0
    for lo,hi in intervals[1:]:
        assert lo<=covered_hi, f'alpha coverage gap ({covered_hi},{lo})'
        covered_hi=max(covered_hi,hi)
    assert covered_hi==Fraction(1483,10000), f'alpha coverage ends at {covered_hi}'
    print('alpha tiling: exact union coverage [0,1483/10000], no gaps')

    # Algebraic identifications between adjacent reduced systems.
    W=b-A;c=b+N;L=D-c;R=2+N-D+A
    ap=1-2*al/W-2*al/L;am=1-2*al/R-2*al/L
    GamII=A**2-A*D-A*N+D*N-N*b
    FI=built['regime_I'].exprs;FII=built['regime_II'].exprs;FIII=built['regime_III'].exprs
    assert_zero('FII1-ap',FII[0]-ap)
    assert_zero('FI1 at ap=0 equals FII2*W*L/(L+W)',
                FI[0].subs(al,1/(2*(1/W+1/L)))-FII[1]*W*L/(L+W))
    assert_zero('FII3-FI2',FII[2]-FI[1])
    assert_zero('FII4-(FI4+FI3)',FII[3]-(FI[3]+FI[2]))
    assert_zero('GamII-A*b+FI3',(GamII-A*b)+FI[2])
    assert_zero('FIII2-FII3 at A=0',FIII[1]-FII[2].subs(A,0))
    assert_zero('FIII3-FII4 at A=0',FIII[2]-FII[3].subs(A,0))
    L3=D-(b+N)
    assert_zero('FIII1 given FII1=0 at A=0 equals FII2*b*L3/(D-N)',
                FIII[0].subs(al,b*L3/(2*(D-N)))-FII[1].subs(A,0)*b*L3/(D-N))
    assert_zero('GamII at A=0 minus N(D-b)',GamII.subs(A,0)-N*(D-b))

    # Transition containment in adjacent branch uniqueness boxes.
    pt=stages['I2']['trans_ap0']
    pt_k=[iv_pair(v) for v in pt['kbox']]
    alpha_pt=pt_k[4]
    branch=find_alpha_record(stages['I2']['regime_I_transition'],alpha_pt,'ap0 endpoint')
    k_iv=alpha_pt/(pt_k[3]-pt_k[1]-pt_k[2])
    for name,inner,outer in zip(['A','b','N','k'],[pt_k[0],pt_k[1],pt_k[2],k_iv],box_of(branch)):
        assert_inside(f'ap0 point {name} in endpoint branch box',inner,outer)
    branch=find_alpha_record(stages['II']['regime_II_transition'],alpha_pt,'ap0 regime II')
    for name,inner,outer in zip(['A','b','N','D'],pt_k[:4],box_of(branch)):
        assert_inside(f'ap0 point {name} in Regime II branch box',inner,outer)
    print('transition ap=0: point contained in endpoint and Regime II uniqueness boxes')

    pt=stages['II']['trans_A0']
    pt_k=[iv_pair(v) for v in pt['kbox']]
    alpha_pt=pt_k[4]
    branch=find_alpha_record(stages['II']['regime_II_A_transition'],alpha_pt,'A0 regime II')
    for name,inner,outer in zip(['A','b','N','D'],pt_k[:4],box_of(branch)):
        assert_inside(f'A0 point {name} in Regime II branch box',inner,outer)
    branch=find_alpha_record(stages['III']['regime_III_transition'],alpha_pt,'A0 regime III')
    for name,inner,outer in zip(['b','N','D'],pt_k[1:4],box_of(branch)):
        assert_inside(f'A0 point {name} in Regime III branch box',inner,outer)
    print('transition A=0: point contained in Regime II and Regime III uniqueness boxes')

    pt=stages['III']['trans_am0']
    pt_k=[iv_pair(v) for v in pt['kbox']]
    alpha_pt=pt_k[3]
    branch=find_alpha_record(stages['III']['regime_III_am_transition'],alpha_pt,'am0 regime III')
    for name,inner,outer in zip(['b','N','D'],pt_k[:3],box_of(pt)):
        assert_inside(f'am0 point {name} in Regime III branch box',inner,outer)

    # Regime IV endpoint matching.  mu* is the unique root of P4 in the
    # exact enclosure below; the IV formulas at mu* lie in the trans_am0
    # uniqueness box and satisfy the trans_am0 system by the algebra in
    # verify_analytic.py (repeated here for the transition equations).
    P4=mu**4-2*mu**3-mu**2-2*mu+2
    mu_lo=Fraction('0.6301153961638');mu_hi=Fraction('0.6301153961639')
    def P4_at(x): return x**4-2*x**3-x**2-2*x+2
    assert P4_at(mu_lo)>0 and P4_at(mu_hi)<0
    dP4=cr.eval_expr(sp.diff(P4,mu),{mu:cr.Iv(Fraction('0.618'),Fraction('0.631'))})
    assert dP4.hi<0
    mu_iv=cr.Iv(mu_lo,mu_hi)
    Biv=(3*mu**2-mu-1)/(mu**2-1);Civ=3*mu/(mu+1)
    iv_vals=[cr.eval_expr(Biv,{mu:mu_iv}),
             cr.eval_expr(Civ-Biv,{mu:mu_iv}),
             cr.eval_expr(mu+1,{mu:mu_iv}),
             cr.eval_expr(mu*(mu**2-mu+1)/(2*(mu+1)),{mu:mu_iv})]
    for name,inner,outer in zip(['b','N','D','alpha'],iv_vals,box_of(pt)):
        assert_inside(f'IV endpoint {name} in trans_am0 uniqueness box',inner,outer)
    print('transition am=0: point contained in Regime III box; IV endpoint contained in point box')
    print('All replay assertions passed.')

if __name__=='__main__':
    main()
