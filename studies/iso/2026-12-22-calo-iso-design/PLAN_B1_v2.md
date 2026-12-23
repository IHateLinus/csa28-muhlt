# B1 calorimeter isolation, plan v2: measure the isolation itself, 23 Dec 2026

Nothing here has been built or run. Version 1 (PLAN_B1.md) is kept.

His words, relayed by the master: at 07:12 PT, "yes, have muhlt rewrite the iso plan that way", after "if we want to measure just isolation this is not enogh, right>??".
The master's 5 points follow, in order. Every choice that was inherited and not decided is marked [strike?] and listed at the end.

## Definitions
- **Prompt muon.** A generator muon with status 1, the last copy, whose mother chain reaches a W or a Z, through muons and taus only. A chain that passes through a hadron, such as W → c → μ, is non-prompt. This is stricter than the fresh agent's rule, which labelled 16 TTbar charm muons prompt.
- **HLT muon.** A muon of muhltL3Muons, which is the collection the paths read.
- **Match.** Generator to HLT muon within dR < 0.1, at the generator vertex direction, nearest muon. [strike?]
- **Reached the isolation step.** The leg was followed step by step, using the filter objects the paths store. For the HLT muon:
  - the leg's L1 seed fired, and an L1 tracker muon above the leg's L1 threshold lies within dR 0.3 of the muon (the path's own L1 match);
  - the HLT muon was reconstructed;
  - it is in the leg's L3 pT filter.
  - The two legs:
    - IsoMu24: L1 SingleTkMuon22, L3 filter muhltL3fL1TkSingleMu22L3Filtered24Q.
    - IsoMu20 leg of the tau cross path: L1 PuppiTauTkMuon4218, L3 filter muhltL3fL1TkSingleMu18Filtered20 with |eta| < 2.1.
- **Regions.** Barrel |eta| < 1.5, endcap 1.5 ≤ |eta| < 2.4, by the HLT muon's eta. 1.5 is where our menu switches to the HGCAL isolation. [strike?]

## 1. Isolation efficiency, per muon
- Denominator: prompt generator muons with |eta| < 2.4, matched to an HLT muon that reached the isolation step.
- Numerator: those that also pass the isolation.
- Per leg, per region, with 68 % Clopper-Pearson intervals.

## 2. Isolation rejection, per muon
- Denominator: non-prompt generator muons, and HLT muons with no generator match, that reached the isolation step, in QCD MuEnriched and TTbar. They are split into three classes:
  - **Muons in jets.** A non-prompt generator muon matched, with the ancestor hadron class, b, c or light, taken from the generator mother chain.
  - **Pileup muons.** No generator match, and |dz| > 0.1 cm to the generator vertex. This is the rule of NOTE_unmatched.md. [strike?]
  - **Hadrons, decay in flight or punch-through.** No generator muon, but a generator charged hadron within dR < 0.05.
- Rejection is the fraction that fails the isolation.
- Expected statistics. In study B, pileup and hadron muons above 20 GeV numbered 1. These two classes will be reported as counts, and the rejection curve rests on muons in jets.

## 3. Scan of the isolation cut
Three variables, each as a sum over the muon pT:
- **Track.** Our R03, the release offline definition now filled in muhltGlobalMuons. The paths today use MuhltTrackIso, with dz 0.05 cm.
- **Calorimeter, B1.** ECAL plus HCAL PF cluster ET in cone 0.3 around the muon, from PF's clusters on side M. The inner veto, the rho correction and the threshold are scanned. Barrel only, where ECAL and HCAL exist. In the endcap the calorimeter variable is the HGCAL depth isolation already in the menu.
- **Combined.** Track and calorimeter, as a joint two-dimensional cut, or a sum. [his choice after he sees both]

For each variable:
- efficiency against rejection, per leg and per region;
- comparisons made at equal efficiency;
- the working point read from the curve, never copied from the release.

The derivation is on even events and the evaluation on odd events.

## 4. End-to-end numbers at the chosen point
- **Path efficiency.**
  - Denominator: prompt generator muons on the plateau of the leg, with |eta| < 2.4 (2.1 for the IsoMu20 leg), in events where the leg's L1 seed fired.
  - The plateau's lower edge is read from the turn-on in these data. [strike?]
- **Fakes per event.**
  - Numerator: events where an IsoMu leg passes on a non-prompt or unmatched muon.
  - Denominator: all events of the sample.
- Both come with intervals. The release on the same events is shown as a reference only, if he wants it (see sizing).

## 5. Size, the smallest that answers it
- **Prompt, for the efficiency.**
  - Aim: about 300 muons per leg and region in the odd half, which gives about ±1 % at an efficiency of 97 %.
  - That is about 1200 prompt muons reaching the isolation step. ZMM gives about 1.4 per event above 24 GeV, so about 900 events: 10 ZMM files.
  - WToMuNu is dropped. [strike?]
- **Background, for the rejection.**
  - In study B, about 0.12 non-prompt muons above 20 GeV per QCD event.
  - About 400 muons, half of them for the evaluation, need about 3600 QCD events: 6 jobs of 300 events in each of QCD 50-80 and 80-120.
  - TTbar: 5 files, for the TTbar mix (W → c and b jets).
- **Jobs.**
  - 27 one-thread side M jobs (10 ZMM, 5 TTbar, 12 QCD), within the 32-thread cap. About 30 minutes (QCD about 26 minutes per 300 events). About 4.5 MB per event, so about 25 GB.
  - Above 10 jobs, it needs his go in his words.
- **Release reference [his].** Side R on the same 27 inputs doubles the cost. Side R on ZMM only (10 jobs) gives the reference efficiency. The reference fakes then come from study B (600 QCD events).
- **Kept in the output** (keep-all, plus what this plan reads):
  - hltParticleFlowClusterECAL, hltParticleFlowClusterHCAL and hltFixedGridRhoFastjetAll;
  - l1tGTAlgoBlockProducer (the L1 seed bits) and the L1 tracker muons;
  - the muhlt filter objects, which keep-all already keeps.

## Inherited choices, for him to strike
1. Samples: ZMM for the prompt muons, with W dropped. QCD MuEnriched Fall26 PU200, made with 20_0_0_patch2 (MD-1). RelVal TTbar.
2. The match: dR < 0.1, generator vertex direction, nearest muon.
3. The prompt definition: W or Z through muons and taus only.
4. The pileup rule: |dz| > 0.1 cm to the generator vertex.
5. The plateau edge: from the turn-on in the data.
6. The region boundary: |eta| 1.5. ECAL barrel ends at 1.479.
7. Cone 0.3 for all three variables, as in the release and our track isolation.
8. The even/odd split for the derivation.
9. The track variable: R03 with the release definition (vz 0.2 cm, no pT minimum), which differs from the paths' MuhltTrackIso (dz 0.05 cm, pT > 0.8). Scan both?
