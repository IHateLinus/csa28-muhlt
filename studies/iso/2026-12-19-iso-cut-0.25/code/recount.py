"""Isolation pass rates at reliso_dz005 < 0.25 with one pileup rule and J/psi out of c. NOT CHECKED.
A. Yagil 19 Dec 2026 12:02 PT: ".25 for W/Z muons", "agree w recomendations in 2." (one pileup rule = hit-matched muon,
|trk_any_pdg| 13, as the ID study; charmonium mothers 44x left out of c to mu X).
Input: the per-candidate tables of studies/iso/2026-12-18-track-iso-ttbar/out (cands_1.csv odd, cands_0.csv even),
and studies/id/2026-12-18-bdt-ttbar/out/cands_build.csv only to compare class counts with the ID study.
usage: recount.py > ../out/recount.log"""
import os,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); S=H+'/../../../'
IS=S+'iso/2026-12-18-track-iso-ttbar/out/'; CUT=0.25
def relabel(d):
    d=d.copy(); d['class0']=d['class']; m=d.tp_motherId.abs()
    nosig=d['class'].isin(['pileup','fake'])   # MinBias and TTbar candidates without a signal-event muon
    d.loc[nosig,'class']=np.where(d.trk_any_pdg[nosig].abs()==13,'pileup','fake')
    onium=(d['class']=='c')&(m<1000000)&(((m%1000)//10)==44); d.loc[onium,'class']='ccbar_out'; return d
def wilson(k,n): p=k/n; return p,np.sqrt(p*(1-p)/n)
o=relabel(pd.read_csv(IS+'cands_1.csv')); e=relabel(pd.read_csv(IS+'cands_0.csv'))
print('relabelled, odd: pileup<->fake changes per sample'); ch=o[o['class']!=o.class0]; print(ch.groupby(['sample','class0','class']).size().to_string())
ROWS=[('W/Z sample muons',o['sample'].isin(['WToMuNu','ZMM'])&(o['class']=='prompt')),
      ('ttbar W muons',(o['sample']=='TTbar')&(o['class']=='W')),
      ('ttbar b to mu X',(o['sample']=='TTbar')&(o['class']=='b')),
      ('ttbar c to mu X',(o['sample']=='TTbar')&(o['class']=='c')),
      ('ttbar fakes',(o['sample']=='TTbar')&(o['class']=='fake')),
      ('MinBias fakes',(o['sample']=='MinBias')&(o['class']=='fake')),
      ('ttbar pileup muons',(o['sample']=='TTbar')&(o['class']=='pileup')),
      ('MinBias pileup muons',(o['sample']=='MinBias')&(o['class']=='pileup')),
      ('BsToMuMu b decay (check)',(o['sample']=='BsToMuMu')&(o['class']=='bdecay'))]
rows=[]
for lab,h in ROWS:
    n=int(h.sum()); k=int((o.reliso_dz005[h]<CUT).sum()); p,er=wilson(k,n); rows.append((lab,n,k,100*p,100*er))
    print(f'{lab:28s} N {n:5d}  pass < {CUT} {k:5d}  {100*p:5.1f} +- {100*er:.1f} %')
pd.DataFrame(rows,columns=['class','N','pass','pct','err_pct']).to_csv(H+'/../out/iso_0.25_odd.csv',index=False)
he=e['sample'].isin(['WToMuNu','ZMM'])&(e['class']=='prompt'); k=int((e.reliso_dz005[he]<CUT).sum()); n=int(he.sum())
print(f'even W/Z sample muons, where 0.25 sits: {k}/{n} = {100*k/n:.1f}% pass')
# class counts against the ID study (same odd candidates, same rules now)
I=pd.read_csv(S+'id/2026-12-18-bdt-ttbar/out/cands_build.csv'); import sys; sys.path.insert(0,S+'id/2026-12-18-bdt-ttbar/code')
import lib; d=lib.load(verbose=False); d=d[d.parity==1]
idn={'ttbar b to mu X':(d.cls=='ttb').sum(),'ttbar c to mu X':(d.cls=='ttc').sum(),'ttbar fakes':((d.cls=='ttfakepu')&~d.pumu).sum(),
     'MinBias fakes':((d.cls=='fakepu')&~d.pumu).sum(),'ttbar pileup muons':((d.cls=='ttfakepu')&d.pumu).sum(),'MinBias pileup muons':((d.cls=='fakepu')&d.pumu).sum(),
     'ttbar W muons':(d.cls=='ttW').sum(),'W/Z sample muons':(d.cls=='prompt').sum()}
print('\nN per class, odd: isolation table now / ID table'); [print(f'  {lab:28s} {n:5d} / {idn.get(lab,"-")}') for lab,n,*_ in rows]
