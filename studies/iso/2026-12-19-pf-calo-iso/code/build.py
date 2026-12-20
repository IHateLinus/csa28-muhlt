"""Per-muon table of HLT PF neutral isolation sums and the release calorimeter isolation, for the muons of the track isolation
table (studies/iso/2026-12-18-track-iso-ttbar/out/cands_{0,1}.csv, even and odd events).
Input: /ceph/users/yagil/muhlt/pf-calo-iso-v1/<sample>/<file>.root (rerun of release HLT PF with aging 1000, PF candidates pT > 0.5 GeV).
Neutral = PF pdgId 22 (photon) and 130 (neutral hadron). Cone dR < 0.3 around the muon (eta, phi of our muon).
Sums stored for each candidate pT threshold in THR and inner veto in VETO: column n_<thr>_<veto>.
Also g_0.5_0 and h_0.5_0 (photons, neutral hadrons alone), c_0.5_0 (charged PF, diagnostic), rho = stored release rho (hltFixedGridRhoFastjetAll).
Release: nearest release L3 muon within dR < 0.1 (rel_dr, rel_pt, rel_ecal, rel_hcal, rel_hgcal, -1 if none or missing).
usage: build.py   (writes ../out/pfiso_cands_{0,1}.csv)"""
import os,sys,glob,numpy as np,pandas as pd,uproot
H=os.path.dirname(os.path.abspath(__file__)); IS=H+'/../../2026-12-18-track-iso-ttbar/out/'; P='/ceph/users/yagil/muhlt/pf-calo-iso-v1/'
SMP={'ZMM':'RelValZMM_14','WToMuNu':'RelValWToMuNu_14TeV','TTbar':'RelValTTbar_14TeV','MinBias':'RelValMinBias_14TeV','BsToMuMu':'RelValBsToMuMu_14TeV'}
THR=[0.5,1.0,2.0,3.0]; VETO=[0.0,0.02,0.05,0.1]; R=0.3; RMATCH=0.1
BR=['event','rhoHLT','rhoOurs','metHLT_pt','metOurs_pt','metHLT_sumEt','metOurs_sumEt','pf_pdgId','pf_eta','pf_phi','pf_pt','relmu_eta','relmu_phi','relmu_pt','relmu_ecalIso','relmu_hcalIso','relmu_hgcalIso']
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
def load(sample,f):
    fn=P+SMP[sample]+'/'+f+'.root'
    if not os.path.exists(fn): return None
    a=uproot.open(fn)['Events'].arrays(BR,library='np'); return a
def main():
    nrhodiff=0; nev=0; mx=0.
    for fn in sorted(glob.glob(P+'*/*.root')):   # rerun against stored release, every event of the production
        a=uproot.open(fn)['Events'].arrays(['rhoHLT','rhoOurs','metHLT_pt','metOurs_pt','metHLT_sumEt','metOurs_sumEt'],library='np'); nev+=len(a['rhoHLT'])
        rel=np.maximum.reduce([np.abs(a['rhoOurs']/a['rhoHLT']-1),np.abs(a['metOurs_pt']-a['metHLT_pt'])/np.maximum(a['metHLT_sumEt'],1),np.abs(a['metOurs_sumEt']/a['metHLT_sumEt']-1)])
        nrhodiff+=int(np.sum(rel>1e-6)); mx=max(mx,float(rel.max()))   # float32 rounding is about 1.2e-7
    for par in (0,1):
        c=pd.read_csv(IS+f'cands_{par}.csv'); out=[]
        for (s,f),g in c.groupby(['sample','file']):
            a=load(s,f)
            if a is None: print('FIXME no PF table for',s,f,len(g),'muons'); continue
            idx={int(e):i for i,e in enumerate(a['event'])}
            for r in g.itertuples(index=False):
                d=dict(zip(g.columns,r));   # column names kept as they are ('class' too)
                i=idx.get(int(r.evt))
                if i is None: print('FIXME event missing',s,f,r.evt); continue
                pid=np.abs(a['pf_pdgId'][i]); pt=a['pf_pt'][i]
                dr=np.hypot(a['pf_eta'][i]-r.eta,dphi(a['pf_phi'][i],r.phi)); neu=(pid==22)|(pid==130)
                for t in THR:
                    for v in VETO: d[f'n_{t}_{v}']=float(pt[neu&(pt>t)&(dr<R)&(dr>=v)].sum())
                d['g_0.5_0']=float(pt[(pid==22)&(dr<R)].sum()); d['h_0.5_0']=float(pt[(pid==130)&(dr<R)].sum())
                d['c_0.5_0']=float(pt[(pid==211)&(dr<R)].sum()); d['rho']=float(a['rhoHLT'][i])
                rdr=np.hypot(a['relmu_eta'][i]-r.eta,dphi(a['relmu_phi'][i],r.phi))
                if len(rdr) and rdr.min()<RMATCH:
                    k=int(np.argmin(rdr)); d.update(rel_dr=float(rdr[k]),rel_pt=float(a['relmu_pt'][i][k]),rel_ecal=float(a['relmu_ecalIso'][i][k]),
                                                    rel_hcal=float(a['relmu_hcalIso'][i][k]),rel_hgcal=float(a['relmu_hgcalIso'][i][k]))
                else: d.update(rel_dr=-1,rel_pt=-1,rel_ecal=-1,rel_hcal=-1,rel_hgcal=-1)
                out.append(d)
        o=pd.DataFrame(out); o.to_csv(H+f'/../out/pfiso_cands_{par}.csv',index=False); print('parity',par,'muons in',len(c),'out',len(o))
    print('events in production',nev,'| events where rerun rho, PF MET (over sum Et) or sum Et differ from the stored release by more than 1e-6 relative:',nrhodiff,'| largest relative difference',mx)
main()
