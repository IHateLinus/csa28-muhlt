"""Stage 1. Station match of every track with pT > 3, one ntuple in, one npz out.
usage: stage1_match.py <sample> <ntuple> <out.npz> [slow]   slow = one-by-one second version"""
import sys, csv, math, numpy as np, uproot
IN='/ceph/users/yagil/muhlt/blind-2026-12-17-timecut-pairs/inputs/'
T={k:v for k,v in np.load(IN+'tables.npz').items()}
REG=['barrel','overlap','endcap']; PTB=['3-4','4-5','5-10','10-200','>200']
def num(s): return float('inf') if s.strip() in('','inf') else float(s)
C=np.full((5,3,8,2),np.nan)
for r in csv.DictReader(open(IN+'position_cuts.csv')):
    s=(int(r['det'])-1)*4+int(r['st'])-1
    C[PTB.index(r['ptbin']),REG.index(r['region']),s]=[num(r['Cs']),num(r['Ct'])]
assert not np.isnan(C).any()
CH={int(r['id']):{k:float(v) for k,v in r.items()} for r in csv.DictReader(open(IN+'chambers.csv'))}
CID=np.array(sorted(CH)); COL=['px','py','pz','xx','xy','xz','yx','yy','yz','zx','zy','zz','hwbot','hwtop','hlen','det','st','ring']
CA=np.array([[CH[i][c] for c in COL] for i in CID])
TK=['trk_pt','trk_eta','trk_phi','trk_q','trk_dz']
MS=['ms_id','ms_det','ms_st','ms_ring','ms_hasphi','ms_haszed','ms_x','ms_y','ms_xerr','ms_yerr','ms_dxdz','ms_dydz','ms_dxdzerr','ms_dydzerr','ms_time']
OTH=['l1tkfix_pt','l1tkfix_eta','l1tkfix_phi','tp_pt','tp_eta','tp_phi','tp_q','tp_vx','tp_vy','pumu_pt','pumu_eta','pumu_phi','pumu_bx','pumu_r']
def wrap(d): return (d+np.pi)%(2*np.pi)-np.pi

def fast(t,m,full=False):
    """returns (ntrk,8) bool without W and with W"""
    n=len(t['trk_pt']); out=np.zeros((2,n,8),bool)
    use=(m['ms_hasphi']==1); ix=np.searchsorted(CID,m['ms_id']); ix=np.minimum(ix,len(CID)-1)
    use&=CID[ix]==m['ms_id']
    if n==0 or not use.any(): return out
    g=CA[ix[use]]; m={k:v[use] for k,v in m.items()}
    P=g[:,0:3];X=g[:,3:6];Y=g[:,6:9];Z=g[:,9:12];hb,ht,hl,det,st,ring=g[:,12:18].T
    s=((det-1)*4+st-1).astype(int); tb=np.where((s==4)&((ring==1)|(ring==4)),8,s)
    csc=det==2; my=csc|(m['ms_haszed']==1)
    raw=m['ms_time']; tm=raw+np.where(csc,0.174,0.014)
    valid=csc|((raw!=0)&(raw>-998)); late=valid&(np.abs(tm)>12.5)
    pt,eta,phi,q,dz=(t[k][:,None] for k in TK)
    b=np.minimum((np.abs(eta)/0.05).astype(int),51); tb=np.broadcast_to(tb,(n,len(tb)))
    b=np.broadcast_to(b,tb.shape); u=1/pt; ok=T['ok'][tb,b]
    def vec(a,bt):
        a=a[tb,b]; bt=bt[tb,b]
        ph=phi+q*(a[...,0]*u+a[...,1]*u**2+a[...,2]*u**3)
        tl=np.sinh(eta)*(1+bt[...,0]*u**2+bt[...,1]*u**3+bt[...,2]*u**4)
        return np.stack([np.cos(ph),np.sin(ph),tl],-1)
    v=vec(T['A'],T['Bt']); o=np.zeros((n,1,3)); o[:,0,2]=dz[:,0]
    with np.errstate(all='ignore'):
        L=((P-o)*Z).sum(-1)/(v*Z).sum(-1)
        h=o+L[...,None]*v-P; xt=(h*X).sum(-1); yt=(h*Y).sum(-1)
        f=np.clip((yt+hl)/(2*hl),0,1); hw=hb+(ht-hb)*f
        good=ok&(L>0)&(np.abs(yt)<hl+5)&(np.abs(xt)<hw+5)
        dx=np.abs(m['ms_x']-xt); good&=dx<50
        S=T['S'][tb,b]; Sd=T['Sd'][tb,b]
        px=dx/np.sqrt(S[...,0]+S[...,1]*u**2+m['ms_xerr']**2)
        py=np.where(my,np.abs(m['ms_y']-yt)/np.sqrt(S[...,2]+S[...,3]*u**2+m['ms_yerr']**2),0)
        d=vec(T['Ad'],T['Bd']); w=(d*Z).sum(-1); lx=(d*X).sum(-1)/w; ly=(d*Y).sum(-1)/w
        ax=np.abs(m['ms_dxdz']-lx)/np.sqrt(Sd[...,0]+Sd[...,1]*u**2+m['ms_dxdzerr']**2)
        ay=np.where(my,np.abs(m['ms_dydz']-ly)/np.sqrt(Sd[...,2]+Sd[...,3]*u**2+m['ms_dydzerr']**2),0)
    pb=np.digitize(pt,[4,5,10,200]); rg=np.digitize(np.abs(eta),[0.83,1.24])
    c=C[pb,rg,s]; D=T['D'][pb,rg,s]; sc=float(T['scale'])
    good&=(px<sc*c[...,0])&(py<sc*c[...,1])&(ax<D[...,0])&(ay<D[...,1])
    if full: return good,s,tm,valid,late,csc
    for k in range(8):
        j=s==k
        out[0][:,k]=good[:,j].any(1); out[1][:,k]=(good&~late)[:,j].any(1)
    return out

def slow(t,m):
    n=len(t['trk_pt']); out=np.zeros((2,n,8),bool)
    for i in range(n):
        pt,eta,phi,q,dz=(float(t[k][i]) for k in TK); u=1/pt
        ib=min(int(abs(eta)/0.05),51)
        pb=0 if pt<4 else 1 if pt<5 else 2 if pt<10 else 3 if pt<200 else 4
        rg=0 if abs(eta)<0.83 else 1 if abs(eta)<1.24 else 2
        for j in range(len(m['ms_id'])):
            e={k:float(m[k][j]) for k in MS}
            if e['ms_hasphi']!=1: continue
            c=CH.get(int(m['ms_id'][j]))
            if c is None: continue
            s=int((c['det']-1)*4+c['st']-1); tb=8 if c['det']==2 and c['st']==1 and c['ring'] in(1,4) else s
            if not T['ok'][tb,ib]: continue
            A=T['A'][tb,ib]; B=T['Bt'][tb,ib]; ph=phi+q*(A[0]*u+A[1]*u*u+A[2]*u*u*u)
            v=(math.cos(ph),math.sin(ph),math.sinh(eta)*(1+B[0]*u*u+B[1]*u**3+B[2]*u**4))
            dot=lambda a,n: a[0]*c[n+'x']+a[1]*c[n+'y']+a[2]*c[n+'z']
            den=dot(v,'z')
            if den==0: continue
            L=dot((c['px'],c['py'],c['pz']-dz),'z')/den
            if L<=0: continue
            h=(L*v[0]-c['px'],L*v[1]-c['py'],dz+L*v[2]-c['pz']); xt=dot(h,'x'); yt=dot(h,'y')
            if abs(yt)>=c['hlen']+5: continue
            y=max(-c['hlen'],min(c['hlen'],yt)); hw=c['hwbot']+(c['hwtop']-c['hwbot'])*(y+c['hlen'])/(2*c['hlen'])
            if abs(xt)>=hw+5: continue
            dx=abs(e['ms_x']-xt)
            if dx>=50: continue
            S=T['S'][tb,ib]; my=c['det']==2 or e['ms_haszed']==1
            if not dx/math.sqrt(S[0]+S[1]*u*u+e['ms_xerr']**2)<0.95*C[pb,rg,s,0]: continue
            if my and not abs(e['ms_y']-yt)/math.sqrt(S[2]+S[3]*u*u+e['ms_yerr']**2)<0.95*C[pb,rg,s,1]: continue
            A=T['Ad'][tb,ib]; B=T['Bd'][tb,ib]; ph=phi+q*(A[0]*u+A[1]*u*u+A[2]*u*u*u)
            d=(math.cos(ph),math.sin(ph),math.sinh(eta)*(1+B[0]*u*u+B[1]*u**3+B[2]*u**4))
            Sd=T['Sd'][tb,ib]; D=T['D'][pb,rg,s]; w=dot(d,'z')
            if not abs(e['ms_dxdz']-dot(d,'x')/w)/math.sqrt(Sd[0]+Sd[1]*u*u+e['ms_dxdzerr']**2)<D[0]: continue
            if my and not abs(e['ms_dydz']-dot(d,'y')/w)/math.sqrt(Sd[2]+Sd[3]*u*u+e['ms_dydzerr']**2)<D[1]: continue
            out[0][i,s]=True
            if c['det']==2: bad=abs(e['ms_time']+0.174)>12.5
            else: bad=e['ms_time']!=0 and e['ms_time']>-998 and abs(e['ms_time']+0.014)>12.5
            if not bad: out[1][i,s]=True
    return out

if __name__=='__main__':
    sample,f,o=sys.argv[1:4]; fn=slow if 'slow' in sys.argv[4:] else fast
    ar=uproot.open(f)['probe/t'].arrays(['run','lumi','evt']+TK+MS+OTH,library='np')
    n=len(ar['evt']); acc={k:[] for k in TK+OTH}; cnt={k:[] for k in ('trk','l1tkfix','tp','pumu')}
    st=[];seg=[]
    for i in range(n):
        g=lambda ks:{k:np.asarray(ar[k][i],dtype=np.int64 if k=='ms_id' else np.float64) for k in ks}
        t=g(TK); k3=t['trk_pt']>3; t={k:v[k3] for k,v in t.items()}; m=g(MS)
        st.append(fn(t,m)); r={**t,**g(OTH)}
        for k in acc: acc[k].append(r[k])
        for p,k in (('trk','trk_pt'),('l1tkfix','l1tkfix_pt'),('tp','tp_pt'),('pumu','pumu_pt')): cnt[p].append(len(r[k]))
        seg.append(np.stack([np.full(len(m['ms_id']),i)]+[m[k] for k in('ms_id','ms_det','ms_st','ms_ring','ms_hasphi','ms_haszed','ms_time')],1))
    np.savez(o,sample=sample,run=ar['run'],lumi=ar['lumi'],evt=ar['evt'],st=np.concatenate(st,1),seg=np.concatenate(seg),
        **{k:np.concatenate(v) for k,v in acc.items()},**{'n_'+k:np.array(v) for k,v in cnt.items()})
