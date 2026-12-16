"""Second, plain-loop implementation (no numpy vector maths) compared with proc.py on some events."""
import sys,math,itertools,collections
sys.path.insert(0,'/ceph/users/yagil/muhlt/blind-2026-12-16-final/check/code')
import proc as P,numpy as np
C={int(r['id']):{k:float(v) for k,v in r.items()} for r in P.rows}
T,SC=P.T,P.SC
pairs=[p for p in itertools.combinations(range(9),2) if p!=(4,5)]
dot=lambda a,b:sum(x*y for x,y in zip(a,b))
def region(e): e=abs(e); return 0 if e<.83 else 1 if e<1.24 else 2
def loc(c,A,B,t,dirn=False):
    s=int((c['det']-1)*4+c['st']-1);tb=8 if c['det']==2 and c['st']==1 and c['ring'] in(1,4) else s
    b=min(int(abs(t['eta'])/.05),51);u=1/t['pt'];a=A[tb][b];d=B[tb][b]
    ph=t['phi']+t['q']*sum(a[i]*u**(i+1) for i in range(3));tl=math.sinh(t['eta'])*(1+sum(d[i]*u**(i+2) for i in range(3)))
    return s,tb,b,u,(math.cos(ph),math.sin(ph),tl)
def seg_ok(t,E,i):
    if E['ms_hasphi'][i]!=1: return False
    c=C[int(E['ms_id'][i])];s,tb,b,u,d=loc(c,T['A'],T['Bt'],t)
    if not T['ok'][tb][b]: return False
    ax=[(c['x'+k],c['y'+k],c['z'+k]) for k in 'xyz'];X,Y,Z=[tuple(c[w+k] for k in 'xyz') for w in 'xyz'];Pp=(c['px'],c['py'],c['pz'])
    rel=(Pp[0],Pp[1],Pp[2]-t['dz']);l=dot(rel,Z)/dot(d,Z)
    if l<=0: return False
    R=[l*d[j]-rel[j] for j in range(3)];x,y=dot(R,X),dot(R,Y);h=c['hlen']
    w=c['hwbot'] if y<-h else c['hwtop'] if y>h else c['hwbot']+(y+h)/(2*h)*(c['hwtop']-c['hwbot'])
    if abs(y)>=h+5 or abs(x)>=w+5 or abs(E['ms_x'][i]-x)>=50: return False
    S,Sd=T['S'][tb][b],T['Sd'][tb][b];hy=c['det']==2 or E['ms_haszed'][i]==1
    ib=0 if t['pt']<4 else 1 if t['pt']<5 else 2 if t['pt']<10 else 3 if t['pt']<=200 else 4;r=region(t['eta'])
    if abs(E['ms_x'][i]-x)/math.sqrt(S[0]+S[1]*u*u+E['ms_xerr'][i]**2)>=.95*P.CS[ib][r][s]: return False
    if hy and abs(E['ms_y'][i]-y)/math.sqrt(S[2]+S[3]*u*u+E['ms_yerr'][i]**2)>=.95*P.CT[ib][r][s]: return False
    _,_,_,_,d=loc(c,T['Ad'],T['Bd'],t);lx,ly=dot(d,X)/dot(d,Z),dot(d,Y)/dot(d,Z)
    if abs(E['ms_dxdz'][i]-lx)/math.sqrt(Sd[0]+Sd[1]*u*u+E['ms_dxdzerr'][i]**2)>=T['D'][ib][r][s][0]: return False
    if hy and abs(E['ms_dydz'][i]-ly)/math.sqrt(Sd[2]+Sd[3]*u*u+E['ms_dydzerr'][i]**2)>=T['D'][ib][r][s][1]: return False
    return s
def wrap(d):
    while d>math.pi:d-=2*math.pi
    while d<-math.pi:d+=2*math.pi
    return d
def standalone(E,idx):
    Q={}
    for i in idx:
        c=C[int(E['ms_id'][i])];dt=c['det']==1;hz=(not dt) or E['ms_haszed'][i]==1
        y=E['ms_y'][i] if hz else 0;dy=E['ms_dydz'][i] if hz else 0
        X=[c['p'+k]+E['ms_x'][i]*c['x'+k]+y*c['y'+k] for k in 'xyz'];V=[E['ms_dxdz'][i]*c['x'+k]+dy*c['y'+k]+c['z'+k] for k in 'xyz']
        if dot(V,X)<0:V=[-v for v in V]
        r=math.hypot(X[0],X[1]);ph=math.atan2(X[1],X[0]);z=X[2];vr=V[0]*math.cos(ph)+V[1]*math.sin(ph);vp=-V[0]*math.sin(ph)+V[1]*math.cos(ph)
        st=int(c['st'])-1 if dt else (4 if c['st']==1 and c['ring'] in(1,4) else 5 if c['st']==1 else int(c['st'])+4)
        tm=E['ms_time'][i]
        if dt:
            b=math.atan2(vp,vr);t=V[2]/vr-z/r;f=math.cos(b)**2
            if not(tm==0 or tm<=-998) and abs(tm+.014)>12.5: continue
        else:
            b=math.atan(vp/abs(V[2])*abs(z)/r);t=vr/abs(V[2])-r/abs(z);f=abs(z)/r
            if abs(tm+.174)>12.5: continue
        Q[i]=(st,ph,math.asinh(z/r),b,t,min(1,E['ms_dxdzerr'][i]*f),E['ms_xerr'][i]/r,hz)
    K={}
    for i in Q:
        for j in Q:
            a,b=Q[i],Q[j]
            if a[0]>=b[0] or (a[0],b[0])==(4,5): continue
            p=pairs.index((a[0],b[0]));eta=b[2] if (not a[7] and b[7]) else a[2];e=min(int(abs(eta)/.1),24)
            if not SC['use'][p] or not math.isfinite(SC['A'][p,e,0,0]): continue
            y=[a[3],b[3],wrap(b[1]-a[1])];v=[abs(q) for q in y]+[abs(b[2]-a[2]) if a[7] and b[7] else 0,abs(a[4]) if a[7] else 0,abs(b[4]) if b[7] else 0]
            if any(q>w for q,w in zip(v,SC['W'][p,e])): continue
            A=SC['A'][p,e];k,u=0.,.15
            def step(k,u):
                S=np.diag([a[5]**2+.0015**2,b[5]**2+.0015**2,a[6]**2+b[6]**2+.001**2])+SC['C1'][p,e]*u*u
                R=np.array([y[m]-(A[m,0]*k+A[m,1]*k*abs(k)+A[m,2]*k**3) for m in range(3)]);J=np.array([A[m,0]+2*A[m,1]*abs(k)+3*A[m,2]*k*k for m in range(3)])
                return J@np.linalg.solve(S,R),J@np.linalg.solve(S,J),R@np.linalg.solve(S,R)
            for _ in range(4):
                n,d,_c=step(k,u);k=max(-.5,min(.5,k+n/d));u=abs(k)
            n,d,chi=step(k,u)
            if chi<10 or (chi<20 and abs(k)>.1 and e<8): K[(i,j)]=(k,d**-.5,eta,e)
    nb=collections.defaultdict(set)
    for i,j in K: nb[i].add(j);nb[j].add(i)
    seen=set();out=[]
    for i in list(nb):
        if i in seen: continue
        comp,todo=set(),[i]
        while todo:
            x=todo.pop()
            if x in comp: continue
            comp.add(x);todo+=list(nb[x])
        seen|=comp;best=None
        for (a,b),(k,er,eta,e) in K.items():
            if a not in comp: continue
            n=len({4 if Q[l][0]==5 else Q[l][0] for l in nb[a]&nb[b]})
            if best is None or (-n,er)<best[0]: best=((-n,er),a,b,k,eta,e)
        _,a,b,k,eta,e=best;g=[q if math.isfinite(q) else 0 for q in SC['g'][Q[a][0],e]]
        sg=1 if k>0 else -1
        out.append((1/abs(k),sg,eta,wrap(Q[a][1]-sg*sum(g[m]*abs(k)**(m+1) for m in range(3)))))
    return sorted(out)
L=[l.split() for l in open(P.INP+'files.txt')]
nt=ns=bad=nc=0;mx=0
for f in (0,50,70):
    for ie,E in enumerate(P.events(L[f][1])):
        if ie>=25: break
        trk,seg,_=P.build(E);M=P.match(trk,seg)
        use=[i for i in range(len(E['ms_id'])) if E['ms_hasphi'][i]==1]
        claim=set()
        for it in range(len(trk['pt'])):
            t={k:float(trk[k][it]) for k in('pt','eta','phi','q','dz')};r=[seg_ok(t,E,i) for i in use]
            mine=np.array([x is not False for x in r]);nt+=1;ns+=mine.sum();bad+=(mine!=M[it]).sum()
            if len({x for x in r if x is not False})>=(2 if region(t['eta'])==2 else 1): claim|={i for i,x in zip(use,r) if x is not False}
        S=P.sa_prep(seg);cl=np.array([i in claim for i in use],bool)
        for sel,idx in ((np.ones(len(use),bool),use),(~cl,[i for i in use if i not in claim])):
            a=P.sa_run(S,sel);b=standalone(E,idx);a=sorted(tuple(x[:4]) for x in a);nc+=len(b)
            if len(a)!=len(b): print('COUNT DIFF',f,ie,len(a),len(b));continue
            if a: mx=max(mx,np.abs(1/np.array(a)[:,0]-1/np.array(b)[:,0]).max(),np.abs(np.array(a)[:,1:]-np.array(b)[:,1:]).max())
print('tracks',nt,'matched segment-track pairs',ns,'disagreements',bad,'standalone candidates',nc,'largest difference in 1/pT, charge, eta, phi',mx)
