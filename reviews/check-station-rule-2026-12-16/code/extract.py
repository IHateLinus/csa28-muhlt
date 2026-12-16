"""Per file: evaluate the station matching of DEFINITIONS.md for L1-linked tracks, read M1, pickle plain records.
usage: extract.py <line index in files.txt>   (output work/<index>.pkl)"""
import sys, csv, pickle, math
import numpy as np, uproot
B='/ceph/users/yagil/muhlt/blind-2026-12-16-stations/'
I=B+'inputs/'
T=np.load(I+'tables.npz')
A,Bt,S,Ad,Bd,Sd,D,OK=[T[k] for k in ('A','Bt','S','Ad','Bd','Sd','D','ok')]
REG={'barrel':0,'overlap':1,'endcap':2}; PTB={'3-4':0,'4-5':1,'5-10':2,'10-200':3,'>200':4}
Cs=np.full((5,3,8),np.inf); Ct=np.full((5,3,8),np.inf)
for r in csv.DictReader(open(I+'position_cuts.csv')):
    k=(PTB[r['ptbin']],REG[r['region']],(int(r['det'])-1)*4+int(r['st'])-1)
    if r['Cs']!='': Cs[k]=float(r['Cs'])
    if r['Ct']!='': Ct[k]=float(r['Ct'])
CH={}
for r in csv.DictReader(open(I+'chambers.csv')):
    f=lambda *n: np.array([float(r[x]) for x in n])
    det,st,ring=int(r['det']),int(r['st']),int(r['ring'])
    s=(det-1)*4+st-1
    CH[int(r['id'])]=dict(s=s,tb=8 if (det==2 and st==1 and ring in (1,4)) else s,det=det,p=f('px','py','pz'),
        x=f('xx','xy','xz'),y=f('yx','yy','yz'),z=f('zx','zy','zz'),wb=float(r['hwbot']),wt=float(r['hwtop']),L=float(r['hlen']))
def region(eta): a=abs(eta); return 0 if a<0.83 else (1 if a<1.24 else 2)
def ptbin(pt): return 0 if pt<4 else 1 if pt<5 else 2 if pt<10 else 3 if pt<=200 else 4
def dr(e1,p1,e2,p2):
    d=np.abs(np.asarray(p1)-np.asarray(p2))%(2*np.pi); d=np.minimum(d,2*np.pi-d)
    return np.hypot(np.asarray(e1)-np.asarray(e2),d)
def direction(tA,tB,tb,b,pt,eta,phi,q):
    u=1/pt; a=tA[tb,b]; c=tB[tb,b]
    f=phi+q*(a[0]*u+a[1]*u*u+a[2]*u**3)
    return np.array([math.cos(f),math.sin(f),math.sinh(eta)*(1+c[0]+c[1]*u*u+c[2]*u**3)])
def match(tr,segs,cache_missing):
    """segments passing geometry. returns list of (s, measures_y, px, py, ax, ay, signed pulls)"""
    pt,eta,phi,q,dz=tr; u=1/pt; b=min(int(abs(eta)/0.05),51); out=[]
    for cid,sl in segs.items():
        c=CH.get(cid)
        if c is None: cache_missing.append(cid); continue
        tb=c['tb']
        if not OK[tb,b]: continue
        d=direction(A,Bt,tb,b,pt,eta,phi,q); o=np.array([0,0,dz])
        den=d@c['z']
        if den==0: continue
        t=((c['p']-o)@c['z'])/den
        if t<=0: continue
        h=o+t*d-c['p']; xt=h@c['x']; yt=h@c['y']
        if not abs(yt)<c['L']+5: continue
        fr=min(max((yt+c['L'])/(2*c['L']),0),1)
        if not abs(xt)<c['wb']+(c['wt']-c['wb'])*fr+5: continue
        e=direction(Ad,Bd,tb,b,pt,eta,phi,q); ez=e@c['z']; lx=(e@c['x'])/ez; ly=(e@c['y'])/ez
        for g in sl:
            x,y,xe,ye,dx,dy,dxe,dye,hz=g
            if not abs(x-xt)<50: continue
            my=c['det']==2 or hz==1
            px=(x-xt)/math.sqrt(S[tb,b,0]+S[tb,b,1]*u*u+xe*xe)
            py=(y-yt)/math.sqrt(S[tb,b,2]+S[tb,b,3]*u*u+ye*ye) if my else 0.
            ax=(dx-lx)/math.sqrt(Sd[tb,b,0]+Sd[tb,b,1]*u*u+dxe*dxe)
            ay=(dy-ly)/math.sqrt(Sd[tb,b,2]+Sd[tb,b,3]*u*u+dye*dye) if my else 0.
            out.append((c['s'],my,px,py,ax,ay))
    return out
def mask(ms,pb,rg):
    m=0
    for s,my,px,py,ax,ay in ms:
        if abs(px)<0.95*Cs[pb,rg,s] and abs(py)<0.95*Ct[pb,rg,s] and abs(ax)<D[pb,rg,s,0] and abs(ay)<D[pb,rg,s,1]: m|=1<<s
    return m
def main(i):
    samp,nt,edm=open(I+'files.txt').read().split('\n')[i].split()
    BR=['run','lumi','evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','trk_pt','trk_eta','trk_phi','trk_q','trk_dz','trk_tp','l1tkfix_pt','l1tkfix_eta','l1tkfix_phi',
        'ms_id','ms_hasphi','ms_haszed','ms_x','ms_y','ms_xerr','ms_yerr','ms_dxdz','ms_dydz','ms_dxdzerr','ms_dydzerr','ms_det','ms_st','pumu_pt','pumu_eta','pumu_phi','pumu_bx']
    d=uproot.open(nt)['probe/t'].arrays(BR,library='np')
    evs=[]; miss=[]; idbad=0
    for k in range(len(d['evt'])):
        g=lambda n: d[n][k].astype(float)
        e=dict(samp=samp,file=i,id=(int(d['run'][k]),int(d['lumi'][k]),int(d['evt'][k])))
        e['tp']=np.stack([g('tp_pt'),g('tp_eta'),g('tp_phi'),np.hypot(g('tp_vx'),g('tp_vy'))],1)
        e['pu']=np.stack([g('pumu_pt'),g('pumu_eta'),g('pumu_phi'),g('pumu_bx')],1)
        pt,eta,phi=g('trk_pt'),g('trk_eta'),g('trk_phi')
        L=g('l1tkfix_pt')>2; le,lp=g('l1tkfix_eta')[L],g('l1tkfix_phi')[L]
        segs={}
        ids=d['ms_id'][k]
        M=np.stack([g(n) for n in ('ms_x','ms_y','ms_xerr','ms_yerr','ms_dxdz','ms_dydz','ms_dxdzerr','ms_dydzerr','ms_haszed')],1)
        for j in np.nonzero(d['ms_hasphi'][k]==1)[0]:
            c=int(ids[j]); segs.setdefault(c,[]).append(M[j])
            if c in CH and CH[c]['s']!=(d['ms_det'][k][j]-1)*4+d['ms_st'][k][j]-1: idbad+=1
        e['trk']=[]
        for j in np.nonzero(pt>3)[0]:
            if not len(le) or not dr(eta[j],phi[j],le,lp).min()<0.025: continue
            ms=match((pt[j],eta[j],phi[j],int(d['trk_q'][k][j]),float(d['trk_dz'][k][j])),segs,miss)
            pb=ptbin(pt[j])
            e['trk'].append(dict(pt=pt[j],eta=eta[j],phi=phi[j],tp=int(d['trk_tp'][k][j]),ms=ms,masks=[mask(ms,pb,r) for r in range(3)]))
        e['ntrk3']=int((pt>3).sum()); e['M1']=None
        evs.append(e)
    # M1
    import ROOT; ROOT.gROOT.SetBatch(True)
    ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
    from DataFormats.FWLite import Events, Handle
    by={e['id']:e for e in evs}; assert len(by)==len(evs)
    h=Handle('vector<reco::io_v1::Muon>'); nedm=extra=0
    for ev in Events(edm):
        a=ev.eventAuxiliary(); key=(int(a.run()),int(a.luminosityBlock()),int(a.event())); nedm+=1
        if key not in by: extra+=1; continue
        ev.getByLabel(('hltPhase2L3Muons','','MURELFIX'),h); assert h.isValid(); assert by[key]['M1'] is None
        by[key]['M1']=[(m.pt(),m.eta(),m.phi()) for m in h.product() if m.pt()>3]
    info=dict(n=len(evs),odd=sum(e['id'][2]%2 for e in evs),nedm=nedm,extra=extra,oddmiss=sum(e['id'][2]%2==1 and e['M1'] is None for e in evs),
        evenin=sum(e['id'][2]%2==0 and e['M1'] is not None for e in evs),missch=len(miss),idbad=idbad)
    pickle.dump((evs,info),open(B+f'check/work/{i}.pkl','wb')); print(i,samp,info,flush=True)
if __name__=='__main__': [main(int(a)) for a in sys.argv[1:]]
