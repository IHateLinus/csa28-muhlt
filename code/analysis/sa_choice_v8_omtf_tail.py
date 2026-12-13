#!/usr/bin/env python3
"""muhlt sa-match v8-choice (13 Dec 2026), item 4b diagnostic: what are the OMTF SA (loose association, release list l1sa,
surface ME2) with |deta(SA, track)| >= 0.1? Reads the v8 muons.csv tables. Output in studies/sa-match/2026-12-13-v8-choice/item4b_omtf_tail.txt."""
import pandas as pd, numpy as np, glob
M=pd.concat([pd.read_csv(f) for f in glob.glob('/home/users/yagil/csa28/exchange/muhlt/studies/sa-match/2026-12-13-v8-choice/data/*/muons.csv')])
D=M[(M.prompt==1)&(M.has_trk==1)&(M.tp_eta.abs()<2.4)&(M.surf=='me2only')&(M.list=='rel')]
o=D[D.la_tf.isin([1,2])]
out=o[o.la_deta_trk.abs()>=0.1]
print('omtf loose', len(o), 'outside deta 0.1:', len(out))
print(out.groupby('sample').size())
print('of outside: has an R1 SA', (out.r1_tf>=0).sum(), ' R1 SA is omtf', out.r1_tf.isin([1,2]).sum(), ' R1 found', out.r1_found.sum())
print('truth |eta| quantiles', out.tp_eta.abs().quantile([.1,.5,.9]).round(2).tolist(), 'pt q', out.tp_pt.quantile([.1,.5,.9]).round(1).tolist())
print('deta quantiles', out.la_deta_trk.abs().quantile([.1,.5,.9]).round(2).tolist())
ins=o[o.la_deta_trk.abs()<0.1]; print('inside: pt median', ins.tp_pt.median())
