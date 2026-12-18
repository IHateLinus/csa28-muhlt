"""Beam spot of every event, from recoBeamSpot_offlineBeamSpot__HLT of the raw files (reco::BeamSpot x0, y0, z0, BeamWidthX, BeamWidthY, sigmaZ).
All raw files of the six samples of this study (those whose probe ntuples are used). usage: beamspot.py <processes> [pilot]
Output out/beamspot.csv: sample lumi evt x0_cm y0_cm z0_cm wx_cm wy_cm sigmaz_cm. Summary per sample in the log."""
import sys,os,glob,csv; from multiprocessing import Pool; H=os.path.dirname(os.path.abspath(__file__)); O=os.path.abspath(H+'/../out')
B='/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/'
SM={'WToMuNu':'RelValWToMuNu_14TeV','ZMM':'RelValZMM_14','BsToMuMu':'RelValBsToMuMu_14TeV','MinBias':'RelValMinBias_14TeV','Upsilon1S':'RelValUpsilon1SToMuMu_14','TTbar':'RelValTTbar_14TeV'}
def one(j):
    l,raw=j; import ROOT; ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable(); from DataFormats.FWLite import Events,Handle
    h=Handle('reco::io_v1::BeamSpot'); R=[]
    for e in Events(raw):
        i=e.eventAuxiliary(); e.getByLabel('offlineBeamSpot','','HLT',h); b=h.product()
        R.append((l,i.luminosityBlock(),i.event(),b.x0(),b.y0(),b.z0(),b.BeamWidthX(),b.BeamWidthY(),b.sigmaZ()))
    return R
if __name__=='__main__':
    J=[(l,p) for l,s in SM.items() for p in sorted(glob.glob(f'{B}{s}/GEN-SIM-DIGI-RAW/*/*/*.root'))]
    if len(sys.argv)>2: J=[x for x in J if x[0]=='TTbar'][:1]
    print('files',len(J),flush=True)
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,J,chunksize=1)
    R=[r for q in Q for r in q]; fn=O+('/beamspot_pilot.csv' if len(sys.argv)>2 else '/beamspot.csv'); w=csv.writer(open(fn,'w')); w.writerow('sample lumi evt x0_cm y0_cm z0_cm wx_cm wy_cm sigmaz_cm'.split()); w.writerows(R)
    import numpy as np
    for l in SM:
        v=np.array([r[3:] for r in R if r[0]==l])
        if len(v)==0: continue
        print(l,'events',len(v),'distinct (x0,y0,z0,wx,wy,sigmaz)',len({tuple(x) for x in v}),'min',['%.4g'%x for x in v.min(0)],'max',['%.4g'%x for x in v.max(0)])
    print('END ok')
