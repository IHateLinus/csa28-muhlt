import os, sys, glob
import numpy as np, pandas as pd, uproot
from scipy.stats import binomtest
B='/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part4'
OUT=B+'/check/out'
TR={'BsToMuMu':'/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV',
    'MinBias':'/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValMinBias_14TeV'}
VARS=['D','G','H','Q','Z']; OTH=['D','H','Q','Z']
DR=0.025
def region(ae):
    return np.where(ae<0.83,'barrel',np.where(ae<1.24,'overlap',np.where(ae<2.4,'endcap','out')))
def dphi(a,b):
    d=a-b; return (d+np.pi)%(2*np.pi)-np.pi
log=open(OUT+'/checks.txt','w')
def L(*a):
    s=' '.join(str(x) for x in a); print(s); log.write(s+'\n')
truth_rows=[]; tk_all=[]
for s in ['BsToMuMu','MinBias']:
    files=sorted(glob.glob(f'{B}/l1/{s}/*_tkmu.csv'))
    L(f'[{s}] tkmu files', len(files), 'events files', len(glob.glob(f'{B}/l1/{s}/*_events.csv')))
    nev_tot=0
    for f in files:
        fid=os.path.basename(f)[:-9]
        tk=pd.read_csv(f); ev=pd.read_csv(f'{B}/l1/{s}/{fid}_events.csv')
        evs=set(ev.evt.tolist())
        if len(evs)!=len(ev): L('DUP events in list',s,fid,len(ev),len(evs))
        nev_tot+=len(evs)
        bad=set(tk.evt)-evs
        if bad: L('tkmu evt not in event list',s,fid,len(bad))
        bc=set(tk.coll)-set(VARS)
        if bc: L('unknown coll',s,fid,bc)
        tk['sample']=s; tk['file']=fid; tk_all.append(tk)
        t=uproot.open(f'{TR[s]}/{fid}.root')['probe/t'].arrays(['evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy'],library='np')
        e=t['evt']; sel=np.isin(e,list(evs))
        u,c=np.unique(e[sel],return_counts=True)
        if (c!=1).any() or len(u)!=len(evs):
            L('TRUTH entry mismatch',s,fid,'listed',len(evs),'found unique',len(u),'multi',int((c!=1).sum()))
        for i in np.where(sel)[0]:
            n=len(t['tp_pt'][i])
            assert all(len(t[k][i])==n for k in ['tp_eta','tp_phi','tp_vx','tp_vy'])
            for j in range(n):
                truth_rows.append((s,fid,int(e[i]),float(t['tp_pt'][i][j]),float(t['tp_eta'][i][j]),float(t['tp_phi'][i][j]),float(t['tp_vx'][i][j]),float(t['tp_vy'][i][j])))
    L(f'[{s}] listed events total', nev_tot)
T=pd.DataFrame(truth_rows,columns=['sample','file','evt','pt','eta','phi','vx','vy'])
TK=pd.concat(tk_all,ignore_index=True)
L('truth muons total by sample', T.groupby('sample').size().to_dict())
L('tkmu rows by sample,coll', TK.groupby(['sample','coll']).size().to_dict())
# duplicate key checks
key=['sample','file','evt','coll','hwPt','hwEta','hwPhi']
d=TK.duplicated(key,keep=False)
L('tkmu rows sharing (file,evt,coll,hwPt,hwEta,hwPhi):', int(d.sum()))
if d.any(): L(TK[d].head(20).to_string())
dfull=TK.duplicated(keep=False); L('fully identical tkmu rows:', int(dfull.sum()))
# does same hw key across variants have same ph values?
g=TK.groupby(['sample','file','evt','hwPt','hwEta','hwPhi'])[['phPt','phEta','phPhi']].nunique()
L('hw keys with >1 distinct phPt/phEta/phPhi across variants:', int((g>1).any(axis=1).sum()))
L('NaN in tkmu:', int(TK.isna().sum().sum()), 'NaN in truth:', int(T.isna().sum().sum()))
L('tkmu |phEta| range', TK.phEta.abs().min(), TK.phEta.abs().max(), 'phPhi range', TK.phPhi.min(), TK.phPhi.max())
L('truth phi range', T.phi.min(), T.phi.max())
T.to_csv(OUT+'/truth_muons.csv',index=False)
# group tkmu by (sample,file,evt)
TKg={k:v for k,v in TK.groupby(['sample','file','evt'])}
Tg={k:v for k,v in T.groupby(['sample','file','evt'])}
# --- found flags for prompt Bs truth pt>2 |eta|<2.4
T['r']=np.hypot(T.vx,T.vy)
P=T[(T['sample']=='BsToMuMu')&(T.r<1)&(T.pt>2)&(T.eta.abs()<2.4)].copy().reset_index(drop=True)
L('prompt Bs truth pt>2 |eta|<2.4:', len(P))
for v in VARS: P['f_'+v]=False
P['ntk_close_G']=0
for i,row in P.iterrows():
    k=('BsToMuMu',row.file,row.evt)
    if k not in TKg: continue
    tk=TKg[k]
    dr=np.hypot(tk.phEta.values-row.eta, dphi(tk.phPhi.values,row.phi))
    for v in VARS:
        P.at[i,'f_'+v]=bool(((dr<DR)&(tk.coll.values==v)).any())
P['region']=region(P.eta.abs().values)
bins=[(2,3),(3,4),(4,5),(5,10),(10,np.inf)]
def ptbin(pt):
    for lo,hi in bins:
        if pt>lo and pt<=hi: return f'({lo},{hi}]'
P['ptbin']=[ptbin(x) for x in P.pt]
P.to_csv(OUT+'/prompt_bs_truth_found.csv',index=False)
def sp(a,b):
    return 1.0 if a+b==0 else binomtest(a,a+b,0.5).pvalue
rows=[]; rows2=[]
for reg in ['barrel','overlap','endcap','all']:
    for pb in [f'({lo},{hi}]' for lo,hi in bins]+['all>2']:
        m=np.ones(len(P),bool)
        if reg!='all': m&=(P.region==reg).values
        if pb!='all>2': m&=(P.ptbin==pb).values
        S=P[m]; n=len(S)
        r={'region':reg,'pt':pb,'n':n}
        for v in VARS: r[v]=int(S['f_'+v].sum())
        rows.append(r)
        for v in OTH:
            ga=int((S['f_'+v]&~S.f_G).sum()); lo_=int((~S['f_'+v]&S.f_G).sum())
            rows2.append({'region':reg,'pt':pb,'n':n,'variant':v,'gained':ga,'lost':lo_,'p':sp(ga,lo_)})
E=pd.DataFrame(rows); E.to_csv(OUT+'/t1_eff.csv',index=False)
for v in VARS: E[v]=[f'{k}/{n} ({k/n:.4f})' if n else '0/0' for k,n in zip(E[v],E.n)]
L('\n=== Table 1: found k/n (k/n) ==='); L(E.to_string(index=False))
G2=pd.DataFrame(rows2); G2.to_csv(OUT+'/t2_gainlost.csv',index=False)
L('\n=== Table 2: gained/lost vs G, sign-test p ===')
W=G2.copy(); W['cell']=W.apply(lambda x:f"+{x.gained}/-{x.lost} p={x.p:.3g}",axis=1)
L(W.pivot_table(index=['region','pt'],columns='variant',values='cell',aggfunc='first',sort=False).to_string())
# --- unmatched tkmu
um=np.zeros(len(TK),bool)
TKi=TK.reset_index(drop=True)
for k,idx in TKi.groupby(['sample','file','evt']).groups.items():
    tk=TKi.loc[idx]
    if k not in Tg: um[idx]=True; continue
    tr=Tg[k]
    dr=np.hypot(tk.phEta.values[:,None]-tr.eta.values[None,:], dphi(tk.phPhi.values[:,None],tr.phi.values[None,:]))
    um[idx]=~(dr<DR).any(axis=1)
TKi['unmatched']=um; TKi['barrel']=TKi.phEta.abs()<0.83
TKi.to_csv(OUT+'/tkmu_flagged.csv',index=False)
rows=[]
for s in ['BsToMuMu','MinBias']:
    for reg in ['all','barrel']:
        S=TKi[(TKi['sample']==s)&((TKi.barrel) if reg=='barrel' else True)]
        r={'sample':s,'region':reg}
        for v in VARS:
            sv=S[S.coll==v]; r[v]=f"{int(sv.unmatched.sum())} of {len(sv)}"
        rows.append(r)
L('\n=== Table 3a: unmatched tracker muons (unmatched of total) ==='); L(pd.DataFrame(rows).to_string(index=False))
kk=['sample','file','evt','hwPt','hwEta','hwPhi']
Gk=set(map(tuple,TKi[TKi.coll=='G'][kk].values))
rows=[]
for s in ['BsToMuMu','MinBias']:
    for reg in ['all','barrel']:
        S=TKi[(TKi['sample']==s)&((TKi.barrel) if reg=='barrel' else True)]
        for v in OTH:
            Vk=set(map(tuple,TKi[TKi.coll==v][kk].values))
            uv=S[(S.coll==v)&S.unmatched]; ug=S[(S.coll=='G')&S.unmatched]
            new=sum(tuple(x) not in Gk for x in uv[kk].values)
            gone=sum(tuple(x) not in Vk for x in ug[kk].values)
            rows.append({'sample':s,'region':reg,'variant':v,'unm_var':len(uv),'unm_G':len(ug),'new':new,'gone':gone,'p':sp(new,gone)})
U=pd.DataFrame(rows); U.to_csv(OUT+'/t3_newgone.csv',index=False)
L('\n=== Table 3b: unmatched new/gone vs G ==='); L(U.to_string(index=False))
# --- 4
D4=P[P.f_D&~P.f_G]
L('\n=== Table 4: prompt Bs truth pt>2 found by D not by G ===')
L(D4[['file','evt','pt','eta','phi','region','f_H','f_Q','f_Z']].to_string(index=False))
D4.to_csv(OUT+'/t4_D_not_G.csv',index=False)
# extra cross-check: nearest tkmu details for those
for _,row in D4.iterrows():
    tk=TKg[('BsToMuMu',row.file,row.evt)]
    dr=np.hypot(tk.phEta.values-row.eta, dphi(tk.phPhi.values,row.phi))
    near=tk.assign(dR=dr)[dr<0.1].sort_values('dR')
    L(f'-- {row.file} evt {row.evt} pt {row.pt:.3f} eta {row.eta:.4f}: tkmu within dR<0.1'); L(near[['coll','hwPt','hwEta','hwPhi','hwQual','phPt','phEta','phPhi','dR']].to_string(index=False))
log.close()
