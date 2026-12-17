"""Plain-loop check of the track to segment matching of section 7, one file, against run.py output."""
import math,csv,sys,numpy as np,uproot
IN='/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/inputs/'
fn,ref=sys.argv[1:3]; Z={k:v for k,v in np.load(IN+'tables.npz').items()}; ref=np.load(ref)
ch={int(r['id']):{k:float(v) for k,v in r.items()} for r in csv.DictReader(open(IN+'chambers.csv'))}
cut={(r['ptbin'],r['region'],int(r['det']),int(r['st'])):[float(r[c]) if r[c] not in ('','inf') else None for c in ('Cs','Ct')] for r in csv.DictReader(open(IN+'position_cuts.csv'))}
X=uproot.open(fn)['probe/t'].arrays(library='np',filter_name=['ms_*','trk_*','l1tkfix_*'])
out=[];cl=0
for ev in range(len(X['trk_pt'])):
    segs=[];claimed=set()
    for i in range(len(X['ms_id'][ev])):
        s={k:float(X['ms_'+k][ev][i]) for k in ('x','y','xerr','yerr','dxdz','dydz','dxdzerr','dydzerr','time','hasphi','haszed')}; c=ch[int(X['ms_id'][ev][i])]; s['c']=c; dt=c['det']==1
        if s['hasphi']!=1: continue
        if not(dt and (s['time']==0 or s['time']<=-998)) and abs(s['time']+(.014 if dt else .174))>12.5: continue
        s['i']=i; s['my']=(not dt) or s['haszed']==1; segs.append(s)
    for pt,eta,phi,q,dz in zip(*[X['trk_'+k][ev].astype(float) for k in ('pt','eta','phi','q','dz')]):
        if not pt>3: continue
        u=1/pt; b=min(int(abs(eta)/.05),51); pb='3-4' if pt<4 else '4-5' if pt<5 else '5-10' if pt<10 else '10-200' if pt<=200 else '>200'; ip=['3-4','4-5','5-10','10-200','>200'].index(pb)
        rg='barrel' if abs(eta)<.83 else 'overlap' if abs(eta)<=1.24 else 'endcap'; ir=['barrel','overlap','endcap'].index(rg); stn=set();mine=set()
        for s in segs:
            c=s['c']; det,st=int(c['det']),int(c['st']); n=(det-1)*4+st-1; t=8 if det==2 and st==1 and c['ring'] in (1,4) else n
            if not Z['ok'][t,b]: continue
            def vec(a,bb):
                f=phi+q*sum(Z[a][t,b,j]*u**(j+1) for j in range(3)); return (math.cos(f),math.sin(f),math.sinh(eta)*(1+sum(Z[bb][t,b,j]*u**(j+2) for j in range(3))))
            v=vec('A','Bt'); w=vec('Ad','Bd'); ax={a:(c[a+'x'],c[a+'y'],c[a+'z']) for a in 'xyz'}; dot=lambda p,a: sum(i*j for i,j in zip(p,ax[a]))
            o=(-c['px'],-c['py'],dz-c['pz']); lam=-dot(o,'z')/dot(v,'z')
            if lam<=0: continue
            p=[i+lam*j for i,j in zip(o,v)]; x,y=dot(p,'x'),dot(p,'y'); h=c['hlen']; fr=min(max((y+h)/(2*h),0),1); hw=c['hwbot']+(c['hwtop']-c['hwbot'])*fr
            if abs(y)>=h+5 or abs(x)>=hw+5 or abs(s['x']-x)>=50: continue
            S=Z['S'][t,b];Sd=Z['Sd'][t,b]; C=cut[pb,rg,det,st]; DD=Z['D'][ip,ir,n]
            if C[0] is not None and abs(s['x']-x)/math.sqrt(S[0]+S[1]*u*u+s['xerr']**2)>=.95*C[0]: continue
            if abs(s['dxdz']-dot(w,'x')/dot(w,'z'))/math.sqrt(Sd[0]+Sd[1]*u*u+s['dxdzerr']**2)>=DD[0]: continue
            if s['my']:
                if C[1] is not None and abs(s['y']-y)/math.sqrt(S[2]+S[3]*u*u+s['yerr']**2)>=.95*C[1]: continue
                if abs(s['dydz']-dot(w,'y')/dot(w,'z'))/math.sqrt(Sd[2]+Sd[3]*u*u+s['dydzerr']**2)>=DD[1]: continue
            stn.add(n); mine.add(s['i'])
        l1=any(p>2 and math.hypot(e-eta,math.remainder(f-phi,2*math.pi))<.025 for p,e,f in zip(*[X['l1tkfix_'+k][ev].astype(float) for k in ('pt','eta','phi')]))
        U=len(stn)>=(2 if ir==2 else 1) and l1; V=len(stn)>=2; out.append([len(stn),l1,U,V,U or V])
        if U or V: claimed|=mine
    cl+=len(claimed)
o=np.array(out).astype(int); r=ref['trkinfo'].astype(int); print('tracks',len(o),len(r),'rows that differ',(o!=r).any(1).sum(),'claimed slow',cl,'fast',ref['nclaimed'],'good',o[:,4].sum())
