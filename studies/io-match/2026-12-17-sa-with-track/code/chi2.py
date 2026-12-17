"""Can the track fit tell decays in flight. Search region box 2. usage: chi2.py
Good = own track of a true muon (Bs and ZMM), SA-only, and in-out separately. Background = MinBias tracks by kind. Cuts are set on EVEN good in-out muons (98, 95, 90% kept) and applied to odd and even.
chi2 = fit chi2/ndof. signed dk = (|q/pT| SA - |q/pT| track) / error, > 0 when the muon system sees less momentum than the tracker. lost hits, |dxy|/error."""
import sys; import cone as N; from derive import *; W=N.W if hasattr(N,'W') else None
F=float(sys.argv[2]) if len(sys.argv)>2 else 2.; pc=lambda v:np.percentile(v,[16,50,84,95]).round(2) if len(v) else '-'
def cols(x): return np.c_[x[:,2],x[:,4],np.abs(x[:,6]),x[:,3]]     # chi2, lost, |dxy|/err, hits   of info columns kind rad chi2 hits lost pix dxys
def sets(par):
    C=N.LD(par); o={}
    G=[];I=[]
    for l in('BsToMuMu','ZMM'):
        c=C[l]; ok,b=N.pick(c,'box',F); _,_,_,k,bb,dr=N.sig(c,ok,b); g=bb[dr<.05]; p=c['pair'][g]; s=c['sa'][p[:,0].astype(int)]; G.append(np.c_[cols(p[:,10:17]),(np.abs(s[:,1])-1/p[:,5])/s[:,2],p[:,5],p[:,11],p[:,6]]); io=c['io']; h=near(io[:,:3],c['mu'],.05)[0]>=0; io=io[h]; I.append(np.c_[cols(io[:,4:11]),np.zeros(len(io)),io[:,3],io[:,5],io[:,1]])
    o['good SA-only']=np.concatenate(G); o['good in-out']=np.concatenate(I); c=C['MinBias']; ok,b=N.pick(c,'box',F); g=b[ok]; p=c['pair'][g[g>=0]]; s=c['sa'][p[:,0].astype(int)]; V=np.c_[cols(p[:,10:17]),(np.abs(s[:,1])-1/p[:,5])/s[:,2],p[:,5],p[:,11],p[:,6]]
    for k in range(4): o['MinBias SA-only '+N.KN[k]]=V[p[:,10]==k]
    io=c['io']; V=np.c_[cols(io[:,4:11]),np.zeros(len(io)),io[:,3],io[:,5],io[:,1]]
    for k in range(4): o['MinBias in-out '+N.KN[k]]=V[io[:,4]==k]
    return o
S={p:sets(p) for p in(0,1)}; B={k:np.concatenate([S[0][k],S[1][k]]) for k in S[0]}
print('even and odd together. 16 50 84 95%')
for k,v in B.items(): print(k,len(v),'| chi2',pc(v[:,0]),'| lost hits mean %.2f'%v[:,1].mean() if len(v) else '','| dxy sig',pc(v[:,2]),'| hits',pc(v[:,3]),'| signed dk',pc(v[:,4]) if 'SA' in k else '','| radius',pc(v[:,6]))
for lo,hi in((3,5),(5,1e9)):
    for r in range(3): v=B['good in-out']; h=(v[:,5]>=lo)&(v[:,5]<hi)&(reg(v[:,7])==r); print('good in-out pT',lo,hi,['barrel','overlap','endcap'][r],h.sum(),'chi2',pc(v[h,0]))
print('\ncut on chi2 set on even good in-out muons, events counted: set | even kept of all | odd kept of all')
for q in(98,95,90,80):
    t=np.percentile(S[0]['good in-out'][:,0],q); print('keep %d%%: chi2/ndof < %.2f'%(q,t)); 
    for k in S[0]: print('   ',k,'|',int((S[0][k][:,0]<t).sum()),'of',len(S[0][k]),'|',int((S[1][k][:,0]<t).sum()),'of',len(S[1][k]))
v,u=B['MinBias SA-only decays to muon'],B['good SA-only']
print('\nseparation, share of pairs where the decay has the larger value (0.5 = none)'); au=lambda a,b:(np.mean(a[:,None]>b[None])+.5*np.mean(a[:,None]==b[None]))
for nm,bg in(('SA-only decays',v),('SA-only no truth',B['MinBias SA-only no truth']),('in-out decays',B['MinBias in-out decays to muon'])):
    gd=B['good in-out'] if 'in-out' in nm else u
    for j,x in((0,'chi2'),(1,'lost hits'),(2,'dxy sig'),(4,'signed dk')):
        a=au(bg[:,j],gd[:,j]); se=np.sqrt((a*(1-a)+(len(bg)-1)*(a/(2-a)-a*a)+(len(gd)-1)*(2*a*a/(1+a)-a*a))/len(bg)/len(gd)); print(nm,len(bg),x,'%.2f +- %.2f'%(a,se))
    for lo,hi in((0,60),(60,125),(125,1e4)): h=(bg[:,6]>=lo)&(bg[:,6]<hi); print('   decay radius',lo,hi,'cm',h.sum(),'chi2',pc(bg[h,0]))
