"""Audit test 1. Runs the 'use' part of light_match.py UNCHANGED (source read, not edited) with the stored pilot3 tables on
files of my choice. The files are labelled BsToMuMu in the list so that the muon counting block runs.
usage: t1_light_other.py <outdir> <list> [even]   'even' counts on the even events (the half the tables were fitted on)"""
import sys
SRC='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-match/code/light_match.py'
s=open(SRC).read()
head=s[:s.index('# ---- fit')].replace("H=os.path.dirname(os.path.abspath(__file__))","H=os.path.dirname(SRC)")
use=s[s.index('# ---- use'):s.index('vv=S[X[:,0]')]
if len(sys.argv)>3 and sys.argv[3]=='even': use=use.replace('%2==1','%2==0')
load="z_=np.load(H+'/../out/pilot3/tables.npz'); A,Bt,S=z_['A'],z_['Bt'],z_['S']\n"
exec(compile(head+load+use,'x','exec'))
