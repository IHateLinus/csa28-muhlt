"""Why is the DT1 and DT2 crossing shifted along the bend. Uses stored crossings only, against A of tables.npz."""
import sys;sys.path.insert(0,'/ceph/users/yagil/muhlt/blind-2026-12-16-final/check/code')
import proc as P,numpy as np,csv
from multiprocessing import Pool
L=[l.split() for l in open(P.INP+'files.txt') if l.strip() and 'MinBias' not in l]
def go(l):
    out=[]
    for E in P.events(l[1]):
        full=dict(pt=E['trk_pt'],eta=E['trk_eta'],phi=E['trk_phi'],q=E['trk_q'],dz=E['trk_dz']);ic,kn=P.cidx(E['io_ch_id']);t=E['io_ch_trk'];h=np.flatnonzero(kn);h=h[(full['pt'][t[h]]>3)&(E['trk_tp'][t[h]]>=0)]
        if not len(h): continue
        j=ic[h];k=t[h];c=P.cross(full,k,j);X=P.cP[j]+E['io_ch_x'][h][:,None]*P.cX[j]+E['io_ch_y'][h][:,None]*P.cY[j]
        u=1/full['pt'][k];d=P.wrap(np.arctan2(X[:,1],X[:,0])-full['phi'][k])*full['q'][k];a=P.T['A'][c['tb'],c['b']];s=P.T['S'][c['tb'],c['b']]
        out.append(np.column_stack([c['tb'],c['b'],full['pt'][k],c['ok'],d/u,a[:,0]+a[:,1]*u+a[:,2]*u*u,np.hypot(X[:,0],X[:,1]),np.sqrt(s[:,0]+s[:,1]*u*u)]))
    return np.concatenate(out)
with Pool(10) as p: a=np.concatenate(p.map(go,L))
a=a[a[:,3]>0];R=[]
for tb in range(4):
    for lo,hi,n in((3,5,'3-5'),(5,10,'5-10'),(10,20,'10-20'),(20,1e9,'>20')):
        for e0,e1 in((0,6),(6,12),(12,17),(17,25),(0,52)):
            q=(a[:,0]==tb)&(a[:,1]>=e0)&(a[:,1]<e1)&(a[:,2]>lo)&(a[:,2]<=hi)
            if q.sum()<10: continue
            x=a[q];R.append(['DT%d'%(tb+1),n,'%.2f-%.2f'%(e0*.05,e1*.05) if e1<52 else 'all',int(q.sum()),'%.3f'%np.median(x[:,4]),'%.3f'%np.median(x[:,5]),'%.2f'%np.median((x[:,5]-x[:,4])/x[:,2]*x[:,6]),'%.2f'%np.median(x[:,7])])
h=['station','pT','|eta|','n','bend x pT, stored (rad GeV)','bend x pT, table','table minus stored along phi (cm)','sigma x of the table (cm)']
w=csv.writer(open(P.OUT.replace('parts/','')+'extra_dt_bend.csv','w'));w.writerow(h);w.writerows(R)
print('| '+' | '.join(h)+' |\n|'+'---|'*len(h))
for r in R: print('| '+' | '.join(map(str,r))+' |')
for tb in range(4): print('A DT%d'%(tb+1),'bins 2, 8, 14:',np.round(P.T['A'][tb,[2,8,14]],3).tolist(),'S:',np.round(P.T['S'][tb,[2,8,14]],3).tolist())
