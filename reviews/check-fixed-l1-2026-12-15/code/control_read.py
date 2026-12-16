"""Compare stored l1tTkMuonsGmt, the remake without the fix and the remake with the fix. usage: control_read.py <out.root>"""
import sys, numpy as np, ROOT
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
def reg(e): a=abs(e); return 0 if a<0.83 else 1 if a<1.24 else 2
n=0; tot={k:np.zeros(3,int) for k in('stored','off','on')}; same_off=0; same_on=0; nev=0
for e in Events(sys.argv[1]):
    nev+=1; S={}
    for k,lab in(('stored',('l1tTkMuonsGmt','')),('off',('ctrlTkMuOff','','MUCTRL')),('on',('ctrlTkMuOn','','MUCTRL'))):
        h=Handle('vector<l1t::io_v1::TrackerMuon>'); e.getByLabel(lab,h); S[k]=sorted((m.phPt(),m.phEta(),m.phPhi()) for m in h.product())
        for m in S[k]:
            if m[0]>2: tot[k][reg(m[1])]+=1
    same_off+=S['stored']==S['off']; same_on+=S['stored']==S['on']
print('events',nev,'events where the remake without the fix equals the stored L1 exactly:',same_off,'| where the remake with the fix equals the stored:',same_on)
for k in tot: print(k,'L1 tracker muons pt>2 in barrel, overlap, endcap:',tot[k].tolist())
