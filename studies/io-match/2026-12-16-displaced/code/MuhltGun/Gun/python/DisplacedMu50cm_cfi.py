import FWCore.ParameterSet.Config as cms
# Muon pair back to back, pT and |dxy| flat, start within 50 cm of the beam line and 100 cm in z. mm. Same generator as the central DisplacedMuons sample, other limits.
generator = cms.EDProducer("FlatRandomPtAndDxyGunProducer",
    PGunParameters=cms.PSet(PartID=cms.vint32(-13), MinPt=cms.double(3.), MaxPt=cms.double(10.), MinEta=cms.double(-2.5), MaxEta=cms.double(2.5), MinPhi=cms.double(-3.14159265359), MaxPhi=cms.double(3.14159265359),
        dxyMin=cms.double(0.), dxyMax=cms.double(500.), LxyMax=cms.double(500.), LzMax=cms.double(1000.), ConeRadius=cms.double(1000.), ConeH=cms.double(3000.), DistanceToAPEX=cms.double(2000.)),
    Verbosity=cms.untracked.int32(0), psethack=cms.string('displaced muon to 50 cm'), AddAntiParticle=cms.bool(True), firstRun=cms.untracked.uint32(1))
