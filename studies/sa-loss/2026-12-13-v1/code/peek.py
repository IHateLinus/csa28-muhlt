import ROOT, sys
from DataFormats.FWLite import Events, Handle
ev=Events(sys.argv[1])
h=dict(trk=(Handle('std::vector<l1t::phase2::EMTFTrack>'),('simEmtfDigisPhase2','','SALOSS')),
       hit=(Handle('std::vector<l1t::phase2::EMTFHit>'),('simEmtfDigisPhase2','','SALOSS')),
       sa=(Handle('std::vector<l1t::SAMuon>'),('l1tSAMuonsGmt','prompt','SALOSS')),
       saHLT=(Handle('std::vector<l1t::SAMuon>'),('l1tSAMuonsGmt','prompt','HLT')),
       fwd=(Handle('std::vector<l1t::SAMuon>'),('l1tFwdMuonsGmt','prompt','SALOSS')),
       omtf=(Handle('std::vector<l1t::SAMuon>'),('simOmtfPhase2Digis','constrCands','SALOSS')))
for e in ev:
    a=e.eventAuxiliary(); print('EVENT',a.run(),a.luminosityBlock(),a.event())
    for k,(hh,lab) in h.items(): e.getByLabel(lab,hh)
    for k in ['sa','saHLT','fwd','omtf']:
        for m in h[k][0].product(): print(' ',k,'pt %.2f eta %.3f phi %.3f tf %d q %d nstub %d hwQual %d'%(m.pt(),m.eta(),m.phi(),m.tfType(),m.charge(),m.stubs().size(),m.hwQual()))
    for t in h['trk'][0].product():
        print('  trk endcap',t.endcap(),'sec',t.sector(),'bx',t.bx(),'unc',t.unconstrained(),'valid',t.valid(),'qual',t.emtfQuality(),'rels',t.emtfRels(),'pt',t.emtfPt(),'mphi',t.modelPhi(),'meta',t.modelEta(),'mode',t.emtfModeV1(),t.emtfModeV2(),'mask',list(t.siteMask()))
    hits=h['hit'][0].product(); print('  nhits',hits.size())
    for x in list(hits)[:5]: print('   hit sub',x.subsystem(),'st',x.station(),'ring',x.ring(),'bx',x.bx(),'phi',x.globPhi(),'theta',x.globTheta(),'nb',x.flagNeighbor(),'valid',x.flagValid())
