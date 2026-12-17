import pandas as pd
O='/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check/out/'
def md(df):
    df=df.reset_index(); df.columns=[str(c) for c in df.columns]
    return '\n'.join(['| '+' | '.join(df.columns)+' |','|'+'---|'*len(df.columns)]+['| '+' | '.join(str(x) for x in r)+' |' for r in df.values.tolist()])
def pv(d,ix,c,v): return d.pivot_table(index=ix,columns=c,values=v,sort=False,aggfunc='first')
R=[]; M=['B1','B2','B3','2nd','S0','S1','S2','L1SA']
t=pd.read_csv(O+'T1.csv'); t=t[t.half=='odd']; R+=['### T1. Muons found at any pT, odd events, tp_pt > 3','',md(pv(t,['sample','region','dxy','muons'],'method','found')[M]),'']
t=pd.read_csv(O+'T2.csv'); t=t[(t.half=='odd')&(t.region=='all')]
for a in (10,20): R+=[f'### T2. Muons given a pT above {a}, odd events, all regions','',md(pv(t[t.above==a],['sample','dxy','tp_pt','muons'],'method','passing')[M]),'']
t=pd.read_csv(O+'T3.csv'); t=t[(t.half=='odd')&(t.region=='all')]
for a,b,n in (('median','median_err','median'),('halfwidth','halfwidth_err','half of the 16 to 84 percentile width'),('share_pos','share_err','share above 0')):
    t['v']=t[a].map('{:.3f}'.format)+' +- '+t[b].map('{:.3f}'.format); R+=[f'### T3. q/pT times true q pT, {n}, odd events, all regions','',md(pv(t,['sample','dxy','tp_pt'],'method','v')),'']
t=pd.read_csv(O+'T4.csv'); R+=['### T4. GUN1, tp_pt > 3, all events, muons with the object','',md(pv(t,['region','dxy','muons'],'object','found')),'']
for f,ix,h in (('T5',['method','segments','pass','L1'],'T5. MinBias'),('T6',['method','condition'],'T6. MinBias')):
    t=pd.read_csv(O+f+'.csv'); t['v']=t.events.astype(str)+' ('+t.events_with_not_real.astype(str)+')'; t['above']='> '+t.above.astype(str); R+=[f'### {h}, events of 5500 with at least one, in brackets events with one that is not real','',md(pv(t,ix,'above','v')),'']
print('\n'.join(R))
