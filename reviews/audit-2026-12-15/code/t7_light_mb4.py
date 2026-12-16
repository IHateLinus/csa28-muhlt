"""Audit test 7. As t1 (the 'use' part of light_match.py unchanged, pilot3 tables, odd events), on the study's own pilot list,
with the cells whose pull cut is infinite (MB4, 3-4 GeV) closed (cut 0), to see what the light matching gains from them.
usage: t7_light_mb4.py <outdir> <list> [close]"""
import sys
SRC='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-match/code/light_match.py'
s=open(SRC).read()
head=s[:s.index('# ---- fit')].replace("H=os.path.dirname(os.path.abspath(__file__))","H=os.path.dirname(SRC)")
use=s[s.index('# ---- use'):s.index('vv=S[X[:,0]')]
load="z_=np.load(H+'/../out/pilot3/tables.npz'); A,Bt,S=z_['A'],z_['Bt'],z_['S']\nprint('infinite x cuts at (ptbin,region,station)',np.argwhere(np.isinf(C[...,0])).tolist())\n"
if len(sys.argv)>3: load+="C[np.isinf(C[...,0])]=0\n"
exec(compile(head+load+use,'x','exec'))
