"""Second version, one object at a time, plain loops. Shares only the input tables with fast.py."""
import math, numpy as np, csv, itertools
IN='/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/inputs/'
sc=dict(np.load(IN+'standalone_constants.npz')); sw=dict(np.load(IN+'second_pass_windows.npz')); tb=dict(np.load(IN+'station_tables.npz'))
ch={int(r['id']):r for r in csv.DictReader(open(IN+'chambers.csv'))}
PN={p:i for i,p in enumerate([p for p in itertools.combinations(range(9),2) if p!=(4,5)])}
fin=math.isfinite
def wr(x):
    while x>math.pi: x-=2*math.pi
    while x<-math.pi: x+=2*math.pi
    return x
def cl(x,a,b): return min(max(x,a),b)
def sgn(x): return 1 if x>0 else (-1 if x<0 else 0)
def seg(h):
    c=ch[h['id']]; g=lambda k: float(c[k]); dt=c['det']=='1'; s=int(c['st']); ring=int(c['ring'])
    st=s-1 if dt else ((4 if ring in (1,4) else 5) if s==1 else 4+s)
    y,dy=h['y'],h['dydz']
    if dt and h['haszed']==0: y=dy=0.
    X=[g('p'+i)+h['x']*g('x'+i)+y*g('y'+i) for i in 'xyz']; V=[h['dxdz']*g('x'+i)+dy*g('y'+i)+g('z'+i) for i in 'xyz']
    if sum(p*q for p,q in zip(X,V))<0: V=[-v for v in V]
    R=math.hypot(X[0],X[1]); ph=math.atan2(X[1],X[0]); z=X[2]
    vr=(V[0]*X[0]+V[1]*X[1])/R; vp=(V[1]*X[0]-V[0]*X[1])/R; vz=abs(V[2])
    if dt: b=math.atan2(vp,vr); t=V[2]/vr-z/R if vr else math.inf; f=math.cos(b)**2
    else: b=math.atan(vp/vz*abs(z)/R) if vz else math.nan; t=vr/vz-R/abs(z) if vz else math.nan; f=abs(z)/R
    tm=h['time']; ok=True
    if dt and (tm==0 or tm<=-998): ok=True
    else: ok=abs(tm+(0.014 if dt else 0.174))<=12.5
    return dict(st=st,sid=5 if st==4 else st,dt=dt,R=R,phi=ph,z=z,eta=math.asinh(z/R),b=b,t=t,eb=min(1,h['dxdzerr']*f),ep=h['xerr']/R,hz=(not dt) or h['haszed']==1,ok=ok and h['hasphi']==1 and fin(b))
def cell(eta): return min(int(abs(eta)/0.1),24)
def F(c,k): return c[0]*k+c[1]*k*abs(k)+c[2]*k**3
def dF(c,k): return c[0]+2*c[1]*abs(k)+3*c[2]*k*k
def solve(J,C,r,prior=None):
    L=np.linalg.cholesky(C); Jw=np.linalg.solve(L,J); rw=np.linalg.solve(L,r)
    if prior is not None: Jw=np.vstack([Jw,prior[0]]); rr=np.append(rw,prior[1])
    else: rr=rw
    return np.linalg.lstsq(Jw,rr,rcond=None)[0],float(rw@rw),Jw
def info(a,b):
    if a['st']>=b['st'] or (a['st'],b['st'])==(4,5): return None
    p=PN[(a['st'],b['st'])]; eta=b['eta'] if (not a['hz'] and b['hz']) else a['eta']
    return p,cell(eta),eta,wr(b['phi']-a['phi'])
def D(a,b): return np.diag([a['eb']**2+.0015**2,b['eb']**2+.0015**2,a['ep']**2+b['ep']**2+.001**2])
def one(a,b):
    q=info(a,b)
    if q is None: return None
    p,e,eta,y3=q; c=sc['A'][p,e]
    if not (fin(c[0,0]) and sc['use'][p]): return None
    both=a['hz'] and b['hz']; v=[abs(a['b']),abs(b['b']),abs(y3),abs(b['eta']-a['eta']) if both else 0,abs(a['t']) if a['hz'] else 0,abs(b['t']) if b['hz'] else 0]
    if any(not x<=w for x,w in zip(v,sc['W'][p,e])): return None
    k,u=0.,.15; Y=[a['b'],b['b'],y3]
    for it in range(5):
        J=np.array([[dF(c[m],k)] for m in range(3)]); r=np.array([Y[m]-F(c[m],k) for m in range(3)])
        dx,chi,Jw=solve(J,D(a,b)+sc['C1'][p,e]*u*u,r)
        if it<4: k=cl(k+dx[0],-.5,.5); u=abs(k)
    if not (chi<10 or (chi<20 and abs(k)>.1 and e<8)): return None
    return dict(k=k,s=1/math.sqrt((Jw**2).sum()),eta=eta,e=e)
def two(a,b):
    q=info(a,b)
    if q is None: return None
    p,e,eta,y3=q; c=sc['A'][p,e]; C1=sc['C1'][p,e]
    if not sc['use'][p] or not all(fin(x) for x in c[:,0]) or not np.isfinite(C1).all(): return None
    Q=[math.tan(s['b'])*s['R']/max(abs(s['z']),1) for s in (a,b)]; lim=.9*min(a['R'],b['R']); k=d=0.; u=.15
    for it in range(12):
        sa=math.sqrt(a['R']**2-d*d); sb=math.sqrt(b['R']**2-d*d); ds=sb-sa
        if abs(ds)<5: ds=-5. if ds<0 else 5.
        cc=(b['z']-a['z'])/ds; rel=min(1.5*1.414/abs(ds),1); bp=[]; V=D(a,b)+C1*u*u
        for i,s in enumerate((a,b)):
            x=s['b'] if s['dt'] else math.asin(cl(Q[i]*abs(cc),-.95,.95)); bp.append(x)
            if not s['dt']: V[i,i]+=(x*rel)**2
        ta,tb_=math.asin(d/a['R']),math.asin(d/b['R'])
        r=np.array([bp[0]-F(c[0],k)+ta,bp[1]-F(c[1],k)+tb_,y3-F(c[2],k)+ta-tb_])
        J=np.array([[dF(c[0],k),-1/sa],[dF(c[1],k),-1/sb],[dF(c[2],k),-1/sa+1/sb]])
        dx,chi,Jw=solve(J,V,r)
        if it<11: k=cl(k+dx[0],-.5,.5); d=cl(d+dx[1],-lim,lim); u=abs(k)
    L=[0,0,0,0]
    if a['hz'] and b['hz']:
        tl=math.atan2(1,cc); th=lambda s: math.atan2(1,s['t']+s['z']/s['R']) if s['dt'] else math.atan2(s['t']+s['R']/max(abs(s['z']),1),sgn(s['z']))
        L=[a['z']-cc*sa,wr(th(a)-tl),wr(th(b)-tl),b['eta']-a['eta']]
    return dict(k=k,d=d,chi=chi,s=math.sqrt(np.linalg.inv(Jw.T@Jw)[0,0]),L=L,p=p)
def nconf(S,keys,a,b,ids):
    link=lambda x,y: (x,y) in keys or (y,x) in keys
    l=[x for x in ids if S[x]['sid'] not in (S[a]['sid'],S[b]['sid']) and link(x,a) and link(x,b)]
    return len({S[x]['sid'] for x in l}),l
def stfit(S,segs,k0,d0):
    s=[S[i] for i in segs]; n=len(s); c=[cell(x['eta']) for x in s]; ii=[x['st'] for x in s]+[9+x['st'] for x in s]
    m=tb['M'][c[0]][np.ix_(ii,ii)]; w,v=np.linalg.eigh(m); Mp=sum(max(w[j],0)*np.outer(v[:,j],v[:,j]) for j in range(2*n))
    lim=.9*min(x['R'] for x in s); k=k0; d=cl(d0,-lim,lim); f=0.
    for it in range(14):
        ss=[math.sqrt(max(x['R']**2-d*d,1)) for x in s]; ms=sum(ss)/n; mz=sum(x['z'] for x in s)/n; vs=max(sum((q-ms)**2 for q in ss),25)
        cc=abs(sum((q-ms)*(x['z']-mz) for q,x in zip(ss,s)))/vs; rel=min(1.5/math.sqrt(vs),1)
        V=Mp*max(abs(k),.001)**2; r=np.zeros(2*n); J=np.zeros((2*n,3))
        for i,x in enumerate(s):
            g=math.asin(cl(d/x['R'],-.95,.95)); h=1/math.sqrt(x['R']**2-d*d); b=x['b']; V[i,i]+=x['eb']**2+1e-6; V[n+i,n+i]+=x['ep']**2+4e-8
            if not x['dt']: b=math.asin(cl(math.tan(x['b'])*x['R']/max(abs(x['z']),1)*cc,-.95,.95)); V[i,i]+=(b*rel)**2
            cb,cp=tb['B'][x['st'],c[i]],tb['P'][x['st'],c[i]]
            r[i]=b-F(cb,k)+g; r[n+i]=wr(x['phi']-s[0]['phi']-f-F(cp,k)-g); J[i]=[dF(cb,k),-h,0]; J[n+i]=[dF(cp,k),h,1]
        dx,chi,_=solve(J,V,r,prior=([0,1e-4,0],-d*1e-4))
        if it<13: k=cl(k+dx[0],-.5,.5); d=cl(d+dx[1],-lim,lim); f+=dx[2]
    return k,d,chi
def final(S,c):
    k0,d0=c['k2'],c['d2']; g=[i for i in c['segs'] if fin(tb['B'][S[i]['st'],cell(S[i]['eta']),0])]; c['k3']=k0
    if not g: return
    fi={};sco={}
    for i in g:
        x=S[i]; e=cell(x['eta']); a=math.asin(cl(d0/x['R'],-.95,.95)); fi[i]=wr(x['phi']-F(tb['P'][x['st'],e],k0)-a); sco[i]=.3*abs(x['b']-F(tb['B'][x['st'],e],k0)+a)
    fm=math.atan2(sum(math.sin(v) for v in fi.values()),sum(math.cos(v) for v in fi.values())); best={}
    for i in g:
        q=abs(wr(fi[i]-fm))+sco[i]; s=S[i]['sid']
        if s not in best or q<best[s][0]: best[s]=(q,i)
    pk=[best[s][1] for s in sorted(best)][:6]
    if len(pk)<2: return
    r=stfit(S,pk,k0,d0)
    if len(pk)>=3 and r[2]>20:
        q=min((stfit(S,pk[:j]+pk[j+1:],k0,d0) for j in range(len(pk))),key=lambda t:t[2])
        if q[2]<r[2]-20: r=q
    c['k3']=r[0]
def event(hits,chi2cut):
    """hits: list of dicts of one event. returns candidates"""
    S={i:seg(h) for i,h in enumerate(hits)}; ids=[i for i in S if S[i]['ok']]
    kept={}
    for a in ids:
        for b in ids:
            q=one(S[a],S[b])
            if q: kept[a,b]=q
    left=set(kept); out=[]; used=set()
    while left:
        grp={left.pop()}; seg_=set(next(iter(grp))); grow=True
        while grow:
            new={p for p in left if p[0] in seg_ or p[1] in seg_}; grow=bool(new); left-=new; grp|=new
            for p in new: seg_|=set(p)
        bst=min(grp,key=lambda p:(-nconf(S,kept,p[0],p[1],ids)[0],kept[p]['s'])); q=kept[bst]; a=S[bst[0]]; ak=abs(q['k']); g=[x if fin(x) else 0 for x in sc['g'][a['st'],q['e']]]
        c=dict(pas=1,k1=q['k'],eta=q['eta'],phi=wr(a['phi']-sgn(q['k'])*(g[0]*ak+g[1]*ak**2+g[2]*ak**3)),segs=sorted(seg_)); used|=seg_
        f=[two(S[x],S[y]) for x in seg_ for y in seg_]; f=[x for x in f if x]
        if f: m=min(f,key=lambda x:x['s']); c.update(k2=m['k'],d2=m['d']); final(S,c)
        out.append(c)
    rest=[i for i in ids if i not in used]; good={}
    for a in rest:
        for b in rest:
            x,y=S[a],S[b]
            if x['st']>=y['st'] or abs(wr(y['phi']-x['phi']))>=1.2 or abs(x['b'])>=1.2 or abs(y['b'])>=1.2 or abs(y['eta']-x['eta'])>=.6: continue
            q=two(x,y)
            if q and abs(q['d'])<100 and abs(q['k'])<.4999 and q['chi']<chi2cut[q['p']] and all(abs(l)<=w for l,w in zip(q['L'],sw['W'][q['p']])): good[a,b]=q
    cf={p:nconf(S,good,p[0],p[1],rest) for p in good}; tk=set()
    for p in sorted(good,key=lambda p:(-cf[p][0],good[p]['s'])):
        if p[0] in tk or p[1] in tk: continue
        g=set(p)|{x for x in cf[p][1] if x not in tk}; tk|=g; q=good[p]
        c=dict(pas=2,k1=math.nan,k2=q['k'],d2=q['d'],eta=S[p[0]]['eta'],phi=S[p[0]]['phi'],segs=sorted(g)); final(S,c); out.append(c)
    return out
