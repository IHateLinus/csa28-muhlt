#!/usr/bin/env python3
"""Extra checks: (1) A's rerun collections vs the HLT-input collections in the same file, (2) the both-associated
muons whose SA differs, (3) per-truth-muon detail for 0.8-0.9."""
import os, pandas as pd, numpy as np
D = os.path.expanduser('~/csa28/exchange/muhlt/studies/sa-match/2026-12-13-barrel-eta/clamp-test')
K = ['run','lumi','evt']
C = ['pt','eta','phi','hwPt','hwEta','hwPhi','tf','q','hwQual','nstub','stub_layers']
for lab, n in (('A','released'),('B','clamped')):
    s = pd.read_csv(f'{D}/{n}_sa.csv')
    for kind in ('prompt','displaced'):
        x = s[s.coll==f'sa_{kind}_KTHETA'][K+C]; y = s[s.coll==f'sa_{kind}_HLT'][K+C]
        m = x.merge(y, how='outer', indicator=True)._merge.value_counts().to_dict()
        print(f'{lab}: sa_{kind}_KTHETA vs sa_{kind}_HLT, exact match on {C}: {m}')
    st = pd.read_csv(f'{D}/{n}_stubs.csv')
    sc = [c for c in st.columns if c not in K+['coll','idx']]
    for kind in ('kmtf','tps'):
        x = st[st.coll==f'stub_{kind}_KTHETA'][K+['idx']+sc]; y = st[st.coll==f'stub_{kind}_HLT'][K+['idx']+sc]
        m = x.merge(y, how='outer', indicator=True)._merge.value_counts().to_dict()
        print(f'{lab}: stub_{kind}_KTHETA vs stub_{kind}_HLT exact match: {m}')
pm = pd.read_csv(f'{D}/check/paired.csv')
b = pm[pm.matched_A & pm.matched_B & ((pm.sa_eta_A!=pm.sa_eta_B)|(pm.sa_pt_A!=pm.sa_pt_B)|(pm.sa_phi_A!=pm.sa_phi_B))]
print('\nboth-associated with differing SA:')
print(b[K+['j','teta','sa_eta_A','sa_eta_B','sa_pt_A','sa_pt_B','dphi_A','dphi_B']].sort_values('teta', key=abs).to_string(index=False))
x = pm[(pm.aeta>=0.8)&(pm.aeta<0.9)]
print('\n0.8-0.9 per truth muon:')
print(x[K+['j','teta','matched_A','sa_eta_A','matched_B','sa_eta_B']].sort_values('teta', key=abs).to_string(index=False))
