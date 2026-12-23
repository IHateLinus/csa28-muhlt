# Study B, PF end to end on our muons, design, 22 Dec 2026 (draft, nothing run)

Go from A. Yagil, relayed by the HLT menu session 21:19 PT (his words, time not read): "yes, check and PF end to end".
The master asked to see the jet sample and the comparison before any run, and asked for jets and MET corrected to the generator scale.

## Question
- When PF reads our muons (muhltGlobalMuons, step A) in place of today's L3 muons, what changes for the physics objects of the 11 PF-only paths? These are PF muons, jets, MET and taus.
- Is it a gain, a loss or no change, against the release on the same events?
- Claim wanted: "with our muons, PF muons, jets, MET and taus are as good as the release's or better, within the uncertainties", or the place where they are worse.

## What changes between the two sides (one thing)
- Side R: the menu as released. PF reads hltPhase2L3Muons.
- Side M: the same menu and the same events. Only the muon input of the PF modules is changed to muhltGlobalMuons.
- Everything else is identical. That covers L1 (fixed GMT as in our checks, or as stored), tracking, calorimeters, JEC and PUPPI.

## Which menu [his or the master's]
- Our test config (menu_cfg.py) is HLT:75e33 without _timing. There PF reads today's muons in 3 modules: hltPfTrack (MuColl), hltPfTICL (muonSrc) and hltTiclCandidate (muons).
- The master's menu (HLT:75e33_timing with TOPCLUS) has 6 modules, 7 in S7. The extra ones are hltParticleFlowBlock, hltParticleFlowTmpBarrel and hltTopclusCharged.
- Recommendation: run B in the master's menu, the one that will carry our muons, with its customise plus one switch of the muon input. The master would need to give the config, or I build it from their customise files, read only.

## Samples
- ZMM_14, pre5, D128, PU200: two real muons per event. This tests PF muons, and the muon leaking into jets, MET and taus.
- TTbar_14TeV, pre5, D128, PU200 (30 RAW files here): jets, b jets, real MET from neutrinos, muons from W and b decays, hadronic taus.
- Size: 2 ZMM files and 4 TTbar files, about 600 events. That is 6 jobs per side, 12 one-thread jobs. Below 1 h at about 5 s per event with PF and taus (to be checked on the first job).

## Comparison, per event and paired (same events)
1. PF muons. Generator muons, prompt and from b and c decays, pT > 3, |eta| < 2.4, matched within dR 0.01 to a PF muon candidate. Efficiency per side, both, R only, M only. Also the gen muons that PF makes a charged hadron instead (dR 0.01).
2. Jets. AK4 PUPPI jets of the menu (corrected by the menu's own JEC), matched to generator jets (dR 0.2), pT > 30 GeV, |eta| < 4.
   - "Corrected to generator scale": each side gets its own response correction from the median pT ratio of reco to gen in pT and eta bins, on even events. Response and resolution are then compared on odd events. Resolution is half the 16 to 84% width over the median.
   - Also split: jets with a gen muon inside (dR < 0.4) against jets without. The effect should sit in the first group.
3. MET. PUPPI MET Type 1 and MHT of the menu, against generator MET (neutrinos).
   - Response is the projection on generator MET, in bins of generator MET, corrected per side as for jets.
   - Resolution is the parallel and perpendicular components.
   - In ZMM (gen MET near 0): the MET distribution, and the tail above 50 GeV.
4. Taus. HPS taus with DeepTau loose (as the IsoMu20 and tau paths), matched to generator hadronic taus (TTbar), efficiency per side.
   - Muons faking taus: the HPS taus matched within dR 0.1 to a generator muon (ZMM and TTbar), per side.
5. Path decisions of the 11 PF-only paths, both sides on the same events, the check-2 table. TTbar and ZMM are signal-like for these paths, so these are pass counts only, with no rate claim.
- Statistics: counts and 68% Clopper-Pearson intervals for fractions. A paired bootstrap of M / R for resolutions. A bin is called better or worse only when the 16 to 84% band excludes 1 (a 1-sigma criterion, stated on the result).
- Plots: response and resolution against pT, R and M on the same axes, with selection, sample and conditions on the plot, and under- and overflow shown.

## Expected [I], to be measured
- Barrel and endcap PF muon test equal to the release on ZMM (701 = 701, 745 = 745, checked). So PF muons should be close.
- Differences can come from type 4 muons (no L1, more muons than the release), from type 2 later, and from the 3 to 20 GeV range, which the ZMM PF test did not cover.

## Cost
- About 2 hours of my work: the switch config, a small FWLite or ntuple step, and the analysis.
- 12 one-thread jobs of about 1 hour, within the 32-thread limit (the BsToMuMu type 2 jobs end first).

## Open
- Which menu: the master's (_timing, 6 PF modules), recommended, or menu_cfg (3 modules).
- Fixed L1 or stored L1. Recommended: fixed, as all our comparisons.
- The tau and jet selections above are mine, to strike.
