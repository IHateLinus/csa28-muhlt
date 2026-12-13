# Code reading of the L1 SA phi definitions (CMSSW_20_1_0_pre5), 13 Dec 2026

Fresh agent (Opus 5.5), report 11:18 PT, read only. Summary of its findings with its citations (paths under
/cvmfs/cms.cern.ch/el8_amd64_gcc14/cms/cmssw/CMSSW_20_1_0_pre5/src):

- Endcap (EMTF++): SA phi = track.modelPhi() = centre of the winning road's hitmap column (TrackBuildingLayer.cc:160-161,
  509; OutputLayer.cc:88), the pattern key row, which is ME2 for prompt patterns in zones 0 and 1 (EMTFModel.cc:65-67,
  116-122, 232-234, 319-325); near ME2 or ME3 in zone 2 and for displaced patterns. Quantised to about 0.27 degrees.
- Overlap (OMTF): SA phi is meant to be phi at MB2 for every reference layer: reference hit phi plus the winning
  pattern's mean shift to logic layer 2 = MB2 (OMTFProcessor.cc:803-830, GoldenPattern.cc:14-15, OmtfProcessorPhase2.cc:203-207, 243).
- Barrel (KMTF): SA phi = phiAtMuon, stored at step 1 = MB1 surface (KMTFCore.cc:196-197; Phase2L1TGMTKMTFProducer.cc:108).
  Without an MB1 stub it is the Kalman state propagated to station 1 from the innermost station used.
- KMTF phiAtVertex: propagate() multiplies K by ap_fixed<15,2>(aPhi[step-1]) (KMTFCore.cc:570). aPhi[0] = 5.6533 is
  outside the range [-2, 2) of ap_fixed<15,2>.

Verified by the muhlt session, 11:19 PT [M]: apfixed_test.cc compiled with the release hls headers
(external/hls/2025.05-37fdef59d218f151e0f4e23fa6669650) prints aPhi[0] = 5.653335 -> 1.653320 (wraps by 4);
aPhi[1..3] and -bPhi are represented correctly. So the station-1-to-vertex phi propagation in the release KMTF
emulator uses 1.653 in place of 5.653. This explains phiAtVertex staying near phiAtMuon in our data. It does not
change the SA phi that the GMT outputs (phiAtMuon). Effect on the prompt pT or the vertex constraint not checked.
