# Calorimeter isolation for our muons, design note, 22 Dec 2026 (draft, nothing built, nothing run)

Asked by A. Yagil, relayed by the HLT menu session 21:38 PT, his words (time not read): "can we do M1 and then add caloiso?", and "maybe also calo deposits".
The master's framing: IsoMu24 ECAL and HCAL isolation back, barrel from the release ECAL and HCAL clusters, endcap from TOPCLUS (hgcal's).
Every choice marked [his] is open for him. Nothing here is a result.

## The question
- Calorimeter isolation added to our track isolation. Does it lower the background of IsoMu24 (and of the IsoMu20 leg) at equal prompt-muon efficiency? The comparison is against the release's track plus calorimeter isolation. At what CPU?
- Second, "maybe also calo deposits". Does the energy the muon itself leaves along its path help reject fakes (punch-through, decays in flight)? Does it give PF the caloCompatibility it reads? That value is -9999 for us and for the release today.

## What exists today
- Release IsoMu24 (HLT:75e33). All sums use the release candidates, cone 0.3, no veto, no rho, no threshold. Each cut is on sum ET / pT.
  - ECAL: MuonHLTEcalPFClusterIsolationProducer on hltParticleFlowClusterECALUnseeded, cut 0.41.
  - HCAL: MuonHLTHcalPFClusterIsolationProducer on hltParticleFlowClusterHCAL, cut 0.40.
  - HGCAL: layer clusters (hltMergeLayerClusters), cone 0.2, veto 0.02 for hadronic, cut 4.70.
  - Track: L3-seeded tracking, cut 0.07.
  - In Phase 2, ECAL and HCAL (HB) are barrel only, so these two cuts act in the barrel. The endcap is HGCAL.
- Ours in the menu (v1):
  - Barrel: track isolation 0.25.
  - Endcap (|eta| >= 1.5): track < 0.15, and the rho-subtracted HGCAL depth isolation / pT < 0.738. The depth isolation sums TOPCLUS EM1, EM2, HAD1 and HAD2 in cone 0.3, in ET.
  - His "agree" 21 Dec 13:1x PT. The blind check passed 21 Dec 13:46.
- His decisions on record.
  - 19 Dec 12:53-12:54 PT. His words "for calorimetry iso, we sum towers in the same cone" and "yes to iso proposals". ECAL plus HCAL towers in the barrel and TOCLUS in the endcap. The muon's own deposit is left out with a small inner veto cone. Threshold and pileup correction are set when measured.
  - 20 Dec 11:20 PT, "agree". Menu v1 has track isolation only, and the release calorimeter filters are out.
  - 21 Dec, "agree (a) record check later". The barrel stays at track < 0.25, with joint tuning with ECAL and HCAL PF later.
- Measured before, NOT CHECKED (studies/iso/2026-12-19-pf-calo-iso).
  - The release's calorimeter sums are cut on sum / pT with no pileup correction. So they reject mostly through pT, and muons below about 10 GeV fail almost always.
  - In the same pT bins the release had no clear advantage (out/ana_bins.log).

## Proposal

### Barrel (|eta| < 1.5)
- Inputs [his].
  - B1. The release ECAL and HCAL PF clusters, read by a producer of ours on our candidates. The menu already makes these clusters for e/gamma and PF.
  - B2. ECAL plus HCAL towers, as in his 19 Dec words. That needs a barrel tower producer, which the menu does not have.
  - My recommendation is B1. It adds no reconstruction, and the release isolation can be reproduced exactly as the first check. It differs from his 19 Dec words, so it needs his word.
- Variable. ECAL and HCAL sums in cone 0.3, kept separate, as the HGCAL depths are.
  - Added to the release definition: an inner veto around the muon's extrapolated position at the calorimeter, a pileup correction with rho, and a threshold.
  - Veto size, threshold and rho source are set from data on even events, as for the endcap.
- Cut. Joint with the track isolation (the joint tuning of 21 Dec).
  - For example: track < a and (ECAL + HCAL - rho x area) / pT < b.
  - Chosen at the same target prompt efficiency as the endcap (the 98.5% row). The target is [his].

### Endcap (|eta| >= 1.5)
- Keep the TOPCLUS depth isolation that is in the menu now.
- Nothing new is needed unless the deposit variable below is added. The questions for hgcal are at the end.

### Deposits along the muon ("maybe also calo deposits")
- Variable: the energy in the cells or clusters the muon crosses, per depth.
  - Barrel: ECAL and HCAL, from the extrapolated track. TrackDetectorAssociator, already used by MuhltGlobalFit for the chambers, can also return the crossed ECAL crystals and HCAL towers (useEcal, useHcal). It reads the ECAL and HCAL rechits.
  - Endcap: EM1, EM2, HAD1 and HAD2 energy in a small cone (about 0.05) around the muon's position propagated to the HGCAL face.
- Why the extrapolated position.
  - At the ECAL radius the muon has bent in phi by about 0.74 / pT rad (pT in GeV). That is 0.03 at 24 GeV and 0.15 at 5 GeV.
  - So a veto cone around the vertex direction misses the deposit of low-pT muons.
- Use [his], after the data are seen. Three options.
  - (i) Store only.
  - (ii) A MIP-compatibility cut against punch-through and decays in flight.
  - (iii) Fill the muon's calEnergy and caloCompatibility, so that PF's TM2DCompatibility test can use them. This links to study B.

## CPU (estimated, not measured)
- B1 adds one producer per sum. The release cones cost microseconds per muon, and the menu already makes the clusters.
- Barrel deposits: the calorimeter part of TrackDetectorAssociator, about 0.1 ms per muon. To be measured.
- Endcap deposits reuse the TOPCLUS clusters.
- How to measure: the timing report of one job with the new modules and one without, on ZMM and MinBias.

## Check
1. Reproduction. Our producer with release settings on release candidates equals the release ECAL and HCAL isolation muon by muon. This is the test done for HGCAL on 20 Dec (35 of 35).
2. Tuning on even events, test on odd events.
   - Prompt muons from ZMM and WToMuNu.
   - Background: non-prompt and pileup muons from TTbar, QCD and MinBias.
   - Results in pT bins (his "B. compare where we can", 20 Dec).
3. IsoMu24 against the release, on the same events with the fixed L1 (the check-2 method).
   - Path efficiency on ZMM and WToMuNu, with intervals.
   - Rate on MinBias and TTbar, with intervals.
   - The same for the IsoMu20 leg.
4. A blind recompute of the chosen point before it goes to him as a result.
- Step 1 status, 22 Dec 21:57 PT, NOT CHECKED by a second reader.
  - HCAL: a python recompute from the stored clusters equals the release map for 127 of 127 muons. 35 of them are nonzero, all in the barrel. The largest difference is 0. Code code/check_release_hcaliso.py, output out/check_release_hcaliso.txt, on the ZMM file of menu-v1/jobs/repro2-zmm-fix0.
  - ECAL: our MuhltHgcalDepthIso with the release cone equalled the release ECAL isolation for 84 of 84 muons (22 Dec 09:57, studies/menu/2026-12-20-v1/out/check_depthiso_ebc5137.txt).
- Size: 4 samples, a few files each, one-thread jobs, under 20 jobs in all, plus the python analysis. Its go comes with the plan.

## Questions for hgcal (endcap), to be sent as message text
1. Is TOPCLUS v1-b17cfb1a28b (shared archive) still the version the menu runs? Has the cluster or tower definition changed since 20 Dec?
2. For the deposit along the muon. Can TOPCLUS give the energy per depth at a given (eta, phi) at the HGCAL face, or should we sum clusters in a small cone? Which cone or cell size makes sense for a MIP?
3. Is the muon's own energy (a MIP in EM1 to HAD2) visible above noise at PU200, per depth? Any number or plot they have.
4. Does the hgcal tower rho exclude anything around muons? Our 21 Dec setting is "exclude empty".
5. Is any change planned to hltTopclusPFClusters or the tower map that would move our cut 0.738?

## hgcal's answers (message 22 Dec about 21:45 PT, from their records, no jobs, not checked; details in their area, not opened by muhlt)
1. v1 is outdated. v2 moved HAD2 to start at CE-H layer 8 (v1 used 13). v3-61e32d021dd = v2 + tower rho, "Use this one". Our menu build area (menu-v1-type2-pre5) already builds v3-61e32d021dd, and menu_cfg sets layer 8.
2. Per-depth PFCluster collections EM1, EM2, HAD1, HAD2 exist, and any cone can be summed. No per-point or along-track producer. Towers are 7 eta x 12 phi, too coarse for a deposit. So the endcap deposit would be a small cone sum of clusters around the propagated position.
3. Whether a muon MIP is above noise per depth at PU200, and whether a MIP forms a TOPCLUS cluster at all, is not known yet (never measured on muons). The endcap deposit variable needs that measurement first.
4. The rho exclude is empty by his 21 Dec decision. excludeDR 0.4 exists if set.
5. The digi plugin gives identical output. Their R2 touches PF candidates only. Their growth scan would change the clusters if adopted (undecided). The effect on our 0.738 cut is not known yet.

## Open for him
- Barrel inputs: B1 (release clusters) or B2 (towers).
- The target prompt efficiency of the joint barrel cut.
- The deposit variable: built now and stored only, or after the isolation.
