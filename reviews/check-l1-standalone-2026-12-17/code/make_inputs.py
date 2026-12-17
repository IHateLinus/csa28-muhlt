"""Inputs of the blind check of the prompt path with L1 standalone muons. usage: make_inputs.py <outdir>    odd events only
M1 release HLT (fixed L1), M3 our tracker plus segments (L1 above 2 GeV), S our standalone candidates on the unused segments. The checker does the L1 match, the track search and all counts himself from the ntuples."""
import sys,os; M='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/'; sys.path.insert(0,M+'2026-12-17-sa-with-track/code'); sys.path.insert(0,M+'2026-12-16-standalone-redesign/code')
import sa; from sa import *; from objects import bend; sp=importlib.util.spec_from_file_location('zc',M+'2026-12-16-z-table/code/count.py'); zc=importlib.util.module_from_spec(sp); sp.loader.exec_module(zc)
D='/ceph/users/yagil/muhlt/sa-with-track-v1/'; o=sys.argv[1]; os.makedirs(o,exist_ok=True); fl=open(o+'/files.txt','w')
for l in('BsToMuMu','ZMM','MinBias'):
    A=[];B=[];C=[]
    for lab,p in cc.paths():
        if lab!=l: continue
        fl.write(f'{l} {p}\n'); a=uproot.open(p)['probe/t'].arrays(['run','lumi','evt'],cut='evt%2==1'); z=np.load(f'{D}{l}__1__{os.path.basename(p)[:-5]}.npz'); assert len(a)==int(z['n']); L,E=np.asarray(a.lumi),np.asarray(a.evt)
        q=z['io']; e=q[:,0].astype(int); A.append(np.c_[L[e],E[e],q[:,1:4]])
        c=z['sa|free']; e=c[:,0].astype(int); s=c[:,8].astype(int); g=np.nan_to_num(T['g'][s,np.minimum((np.abs(c[:,4])/.1).astype(int),m.NETA-1)]); B.append(np.c_[L[e],E[e],c[:,4],c[:,5],m.wrap(c[:,5]+bend(c[:,1],s,c[:,4])),c[:,1],c[:,2],g])
        r=zc.release(p.replace(p.split('/muhlt/')[1].split('/')[0],'release-fixed-l1-v1/prod')); C+=[(int(a.lumi[i]),int(a.evt[i]),*x) for i in range(len(a)) for x in r[int(a.run[i]),int(L[i]),int(E[i])]]
    np.savez_compressed(f'{o}/lists_{l}.npz',M1=np.array(C),M3=np.concatenate(A),S=np.concatenate(B)); print(l,len(C),sum(map(len,A)),sum(map(len,B)),'g',B[0].shape)
