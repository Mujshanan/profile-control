#!/usr/bin/env python3
"""Staged generation of Regime I-III Krawczyk certificate records.

Alpha endpoints and chunks are passed as decimal strings and converted to
exact Fractions inside certify_reduced.certify_range, so adjacent records
tile exactly with no floating-point slivers.
"""
import json,os,sys,time
BASE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,BASE)
import certify_reduced as cr

STAGE_SYSTEMS={
    'I1':['endpoint'],
    'I2':['endpoint','trans_ap0'],
    'II':['regime_II','trans_A0'],
    'III':['regime_III','trans_am0'],
}

def save(name,out,systems):
    payload={
        'schema_version':2,
        'stage':name,
        'systems':cr.system_metadata(systems,STAGE_SYSTEMS[name]),
        'records':cr.strip_private(out),
    }
    with open(os.path.join(BASE,f'cert_{name}.json'),'w') as f:
        json.dump(payload,f,separators=(",",":"))
    print('saved',name,flush=True)

def load_records(name):
    with open(os.path.join(BASE,f'cert_{name}.json')) as f:
        data=json.load(f)
    return data['records'] if 'records' in data else data

def stage_I1(systems):
    s=systems['endpoint'];guess=[0.2382544103,0.6888292000,0.8113,0.0637]
    recs=cr.certify_range(s,'0','0.042',guess,list(s.checks),['dGamma','dap'],'0.0002')
    print('I1',len(recs),'min dGamma',min(r['derivs_float']['dGamma'][0] for r in recs),
          'max dap',max(r['derivs_float']['dap'][1] for r in recs),flush=True)
    save('I1',{'endpoint_regime_I_0_0042':recs},systems)

def stage_I2(systems):
    s=systems['endpoint']
    prev=load_records('I1')['endpoint_regime_I_0_0042'][-1]
    if cr.Fraction(prev['alpha'][1])!=cr.Fraction(21,500):
        raise RuntimeError('cert_I1.json does not end exactly at alpha=0.042; rerun stage I1')
    guess=[float(cr.Fraction(v)) for v in prev['center']]
    recs=cr.certify_range(s,'0.042','0.0842',guess,list(s.checks),['dGamma','dap'],'0.0005')
    print('I2',len(recs),'min dGamma',min(r['derivs_float']['dGamma'][0] for r in recs),
          'max dap',max(r['derivs_float']['dap'][1] for r in recs),flush=True)
    guess=recs[-1]['_center_float']
    trans=cr.certify_range(s,'0.0842','0.0843',guess,[n for n in s.checks if n!='ap'],
                           ['dGamma','dap'],'0.0001')
    pt=cr.certify_point(systems['trans_ap0'],
        [0.297887002375,0.627701743224,0.761013944561,1.73307444,0.084232466926],
        list(systems['trans_ap0'].checks))
    print('trans_ap0',pt['_center_float'],pt['kbox'][4],flush=True)
    save('I2',{'endpoint_regime_I_0042_00842':recs,'regime_I_transition':trans,'trans_ap0':pt},systems)

def stage_II(systems):
    s=systems['regime_II'];guess=[0.297887002375,0.627701743224,0.761013944561,1.73307444]
    checks=list(s.checks)
    trans=cr.certify_range(s,'0.0842','0.0843',guess,[n for n in checks if n!='gapGamma'],
                           ['dGamma','dgapGamma'],'0.0001')
    print('II trans',len(trans),trans[0]['derivs_float'],flush=True)
    recs=cr.certify_range(s,'0.0843','0.1420',trans[-1]['_center_float'],checks,['dGamma'],'0.001')
    print('II',len(recs),'min dGamma',min(r['derivs_float']['dGamma'][0] for r in recs),flush=True)
    transA=cr.certify_range(s,'0.1420','0.1423',recs[-1]['_center_float'],
                            [n for n in checks if n!='A'],['dGamma','dA'],'0.0001')
    print('II A trans',len(transA),flush=True)
    pt=cr.certify_point(systems['trans_A0'],
        [0.0,0.734659315598,0.432854410193,1.631316,0.142155787541],
        list(systems['trans_A0'].checks))
    print('trans_A0',pt['_center_float'],pt['kbox'][4],flush=True)
    save('II',{'regime_II_transition':trans,'regime_II':recs,
               'regime_II_A_transition':transA,'trans_A0':pt},systems)

def stage_III(systems):
    s=systems['regime_III'];guess=[0.734659315598,0.432854410193,1.631316]
    checks=list(s.checks)
    trans=cr.certify_range(s,'0.1420','0.1423',guess,[n for n in checks if n!='q0gap'],
                           ['dGamma','dq0gap'],'0.0001')
    print('III trans',len(trans),flush=True)
    recs=cr.certify_range(s,'0.1423','0.1482',trans[-1]['_center_float'],checks,['dGamma'],'0.0005')
    print('III',len(recs),'min dGamma',min(r['derivs_float']['dGamma'][0] for r in recs),flush=True)
    transam=cr.certify_range(s,'0.1482','0.1483',recs[-1]['_center_float'],
                             [n for n in checks if n!='am'],['dGamma','dam'],'0.0001')
    print('III am trans',len(transam),flush=True)
    pt=cr.certify_point(systems['trans_am0'],
        [0.728046801208,0.431592689922,1.630115396164,0.148227055643],
        list(systems['trans_am0'].checks))
    print('trans_am0',pt['_center_float'],pt['kbox'][3],flush=True)
    save('III',{'regime_III_transition':trans,'regime_III':recs,
                'regime_III_am_transition':transam,'trans_am0':pt},systems)

STAGES={'I1':stage_I1,'I2':stage_I2,'II':stage_II,'III':stage_III}

if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in STAGES:
        print('usage: python certify_stages.py {I1|I2|II|III}',file=sys.stderr)
        raise SystemExit(2)
    systems=cr.build_systems();stage=sys.argv[1];t=time.time()
    STAGES[stage](systems)
    print('seconds',round(time.time()-t,1))
