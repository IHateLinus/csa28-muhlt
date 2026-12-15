"""tables.npz + chambers.csv + pull cuts -> one text file for the CMSSW module. usage: export_tables.py <tables.npz> <out.txt>"""
import sys,csv,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); z=np.load(sys.argv[1]); A,Bt,S=z['A'],z['Bt'],z['S']; G=list(csv.DictReader(open(H+'/../out/chambers.csv')))
B=['3-4','4-5','5-10','10-200']; RG=['barrel','overlap','endcap']; C=np.zeros((5,3,8,2))
for r in csv.DictReader(open('/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv')): C[B.index(r['ptbin']) if r['ptbin'] in B else 4,RG.index(r['region']),(int(r['det'])-1)*4+int(r['st'])-1]=[float(r['Cs']),float(r['Ct'])]
with open(sys.argv[2],'w') as f:
    print(len(G),file=f)
    for g in G:
        s=(int(g['det'])-1)*4+int(g['st'])-1; t=8 if s==4 and int(g['ring']) in(1,4) else s
        print(g['id'],s,t,*[g[k] for k in 'px py pz xx xy xz yx yy yz zx zy zz hwbot hwtop hlen'.split()],file=f)
    for t in range(9):
        for b in range(A.shape[1]):
            ok=np.isfinite(A[t,b]).all() and np.isfinite(S[t,b]).all(); print(int(ok),*['%.7g'%x for x in (np.r_[A[t,b],Bt[t,b],S[t,b]] if ok else np.zeros(10))],file=f)
    C=np.where(np.isfinite(C),C,1e9)  # MB4 has no y cut
    for x in C.reshape(-1,2): print('%.7g %.7g'%tuple(x),file=f)
