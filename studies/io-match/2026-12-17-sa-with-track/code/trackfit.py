"""Fit quality of the HLT general tracks of the same events, pT > 1.5. usage: trackfit.py <processes> <outdir>
From recoTracks_hltGeneralTracks__HLT of the raw files (the input of our ntuple). One npz per file, columns lumi evt pt eta phi chi2 ndof hits lost pixel dxy dxyerr qoverp_err."""
import sys,os,numpy as np; from multiprocessing import Pool; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code')
def one(job):
    raw,o=job; import ROOT; ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable(); from DataFormats.FWLite import Events,Handle
    h=Handle('std::vector<reco::io_v1::Track>'); R=[]
    for e in Events(raw):
        i=e.eventAuxiliary(); e.getByLabel('hltGeneralTracks','','HLT',h)
        for t in h.product():
            if t.pt()>1.5: p=t.hitPattern(); R.append((i.luminosityBlock(),i.event(),t.pt(),t.eta(),t.phi(),t.chi2(),t.ndof(),t.numberOfValidHits(),t.numberOfLostHits(),p.numberOfValidPixelHits(),t.dxy(),t.dxyError(),t.qoverpError()))
    np.savez_compressed(o,T=np.array(R)); return len(R)
if __name__=='__main__':
    import glob,subprocess; out=sys.argv[2]; os.makedirs(out,exist_ok=True); B='/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/'; RAW={}
    for s in('RelValMinBias_14TeV','RelValBsToMuMu_14TeV','RelValZMM_14'):
        for p in glob.glob(B+s+'/GEN-SIM-DIGI-RAW/*/*/*.root'): RAW[os.path.basename(p)]=p
    import sa; J=[]
    for l,p in sa.cc.paths():
        if l in('BsToMuMu','ZMM','MinBias'): b=os.path.basename(p); J.append((RAW[b],f'{out}/{l}__{b[:-5]}.npz'))
    with Pool(int(sys.argv[1])) as P: n=P.map(one,J,chunksize=1)
    print('files',len(n),'tracks',sum(n),'END ok')
