"""builder variants with their code, one setting changed. usage: run_variant.py <name> <chi2 cut> <window quantile or 0 = stored constants> [constants file]"""
import sys, numpy as np
B='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/'; sys.path.insert(0,B+'code'); sys.dont_write_bytecode=True
import light_sa as ls
name,chi,wq=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); W='/ceph/users/yagil/muhlt/check-standalone/'; con=sys.argv[4] if len(sys.argv)>4 else B+'out/constants.npz'
ls.CHI2=chi
if wq>0: ls.WQ=wq; con=W+'const-'+name+'.npz'; ls.fit(B+'out/full-list.txt',con)
ls.run(B+'out/full-list.txt',con,W+'cands-'+name+'.npz')
