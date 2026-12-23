# B1 barrel calorimeter isolation, plan for step 2 (tuning and measurement), 23 Dec 2026

Nothing here has been built or run. It is a plan for his go, through the master.

## His words
Relayed by the master, 23 Dec 07:07 PT, on the overnight decision MD-2 (B1, the release ECAL and HCAL PF clusters):
"your decisions were good. my only small correction is the suggestion to measure absoluet eff and not just rely on release eff. I suggest we continue w muhlt as you did."

So B1 continues, and it is judged on absolute numbers:
- the efficiency for generator muons on the plateau, with intervals;
- the absolute rate or fake rate of the IsoMu paths.

The release is shown only as a reference beside them. It is not the target.

## Done (step 1, NOT CHECKED by a second reader)
The release ECAL and HCAL isolation was reproduced offline, muon by muon: HCAL 127 of 127 and ECAL 84 of 84 (NOTE.md).

## What our side M has and does not have
- Side M (our muons in the paths) does not run the release cluster collection hltParticleFlowClusterECALUnseeded. That collection is made only inside the release IsoMu path.
- PF's own hltParticleFlowClusterECAL runs on side M. It comes from the same rechits (hltParticleFlowRecHitECALUnseeded) and the same clustering. The only extra step is the time assigner. [I, from the cfi files]
- hltParticleFlowClusterHCAL and the rho hltFixedGridRhoFastjetAll also run on side M.
- So B1 reads clusters the menu already makes, with no extra reconstruction. The first check is that the ECAL sums on the two collections agree, on side R, where both exist.
- None of these three collections is in the study B or PF test outputs today. The keep-all rule keeps only collections made by the threads' modules, so a new job is needed.

## Proposed job [P, needs his go]
- Side M, with the current menu settings: fixL1, our muons in PF, isolation filled, our vertex added, keep-all.
- It also keeps hltParticleFlowClusterECAL, hltParticleFlowClusterHCAL and hltFixedGridRhoFastjetAll, so the B1 sums can be computed offline in python. The cone, veto, threshold and rho are tuned there in minutes.
- Samples, all CMSSW_20_1_0_pre5 D128 PU200 RelVals on disk except QCD:
  - Prompt muons: ZMM, 15 files, and WToMuNu, 10 files.
  - Background muons: TTbar, 10 files, and QCD MuEnriched 50-80 and 80-120, 2 files each, 300 events per file. The QCD carries the 20_0_0_patch2 caveat (MD-1).
- That is 39 one-thread jobs of about 10 minutes, at most 32 at a time, so about 25 minutes. Above 10 jobs, it needs a Go line with his words.
- Output, about 4.5 MB per event with keep-all and the clusters: about 4000 events, about 18 GB, in /ceph/users/yagil/muhlt.
- Reference [his]. Side R on the same files would give the release IsoMu24 on the same events, as the reference he asked for. It doubles the jobs to 78. The alternative is side R on half the files, 20 jobs.

## Measurement [P]
- **Efficiency.**
  - Generator prompt muons from ZMM and W, |eta| < 2.4, on the plateau of the path. The plateau's lower edge is read from the turn-on in the data, not chosen beforehand.
  - Measured as a path efficiency per muon and per event, with 68 % Clopper-Pearson intervals, in the barrel and the endcap separately.
- **Fakes.** Non-prompt and pileup muons passing the IsoMu24 and IsoMu20 legs, per event and per muon, on TTbar and QCD, with intervals.
- **Tuning.** Done on even events and tested on odd events.
- **The cut is his choice, after he sees the curves.** I will show efficiency against fake rate for track only and for track plus B1 calo. He picks the operating point.

## The absolute rate, an open question for him
- MinBias PU200 (55 files on disk, about 5500 events) gives an absolute rate directly: each event is a bunch crossing, about 31 MHz of crossings with collisions [I]. But one passing event is worth about 5.6 kHz, and IsoMu24 is expected near a few hundred Hz. MinBias gives only an upper limit, of order 17 kHz at 95 %.
- A real absolute rate needs the QCD MuEnriched, W and Z samples weighted by their cross sections and filter efficiencies. Their values and the samples to use are his choice. Proposed as a separate step.
- The fake rate per event on TTbar and QCD, above, comes first.
