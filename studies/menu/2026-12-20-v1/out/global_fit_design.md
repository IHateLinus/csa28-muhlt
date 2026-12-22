# Global fit on all muhlt muons: feasibility, cost, design. 22 Dec 2026, 09:38 PT. NOT BUILT, NOT CHECKED

His question (relayed by hltmenu 09:34 PT): "why cant we just run the global fit on ALL muhlt muons except the SA ones?"
Short answer: yes. It is feasible with existing CMSSW tools, because every muhlt muon already has its tracker track and its matched segments. No standalone search is needed.

## What PF actually checks for a muon that is also a tracker muon (PFMuonAlgo.cc, pre5)
Ours stay tracker muons, so PF goes to the tracker-muon branch of each global test. That branch does not check the standalone track's chi2 or pT error.
- GlobalTight (lines 111-127) needs:
  - isGlobalMuon and isStandAloneMuon
  - GlobalMuonPromptTight: global track chi2/ndof < 10 and at least 1 valid muon hit (MuonSelectors.cc line 742)
  - and either more than 2 arbitrated matches or TM2DCompatibilityTight
- GlobalLoose (lines 199-227) needs:
  - global chi2/ndof < 100
  - TMLastStationAngTight
  - standalone muon hits (DT + 2 x CSC) > 12
  - more than 1 arbitrated match
- "Arbitrated matches" counts chambers with BestInChamberByDR and BelongsToTrackByDR. We must set BestInChamberByDR as well. Without it nMatches = 0 and both tests fail whatever the fits give.
- The standalone track's own chi2, hit count and pT error are checked only for muons that are not tracker muons (lines 128-160). That is the later leftover-SA item.

## (a) Feasibility with existing tools [I, from code reading]
- Hits:
  - tracker: the inner track's hits (hltGeneralTracks with its TrackExtra, in the job)
  - muon: the component rechits of our matched segments (DT 1D hits of the 4D segment, CSC 2D hits), only those of the segments marked as belonging to the track
  - All go through the menu's muon and tracker TransientTrackingRecHit builders.
- Fits:
  - the menu's own KF fitters and smoothers: hltESPKFFittingSmootherForL2Muon for the standalone, hltESPL3MuKFTrajectoryFitter for the combined
  - with the SteppingHelix propagator, as in the L2 and L3 producers
  - GlobalMuonRefitter (RecoMuon/GlobalTrackingTools) refits a global track from a hit list and is the model for the combined fit
  - the seed state is the tracker track's outer state, with inflated errors
- Output:
  - Trajectories become reco::Track + TrackExtra + TrackingRecHit collections, as MuonTrackLoader does.
  - Two new track collections, standalone and global, are made by our module.
- Our segment matching, the muon list and the muon kinematics stay as they are.

## (b) CPU estimate [I]
- The release combined fit (hltPhase2L3GlbMuon, L3MuonProducer) takes 1.47 ms per event in the 15 Dec timing study (300 BsToMuMu PU200, plain pre5). That includes its own track matching.
- Our chain makes 1.97 muons per event where it runs (114 muons in 58 ZMM events, PF probe job) with 3.7 segments per muon. In MinBias the collection exists in 1 of 100 events (fix-variants-fakes, one file), because the path's L1 filter stops it first.
- Guess: 0.5 to 1 ms per muon for the two KF fits (about 20 to 40 hits, SteppingHelix in the muon system). That gives about 1 to 4 ms per event where the chain runs, near zero in MinBias.
- For scale: our muon reconstruction is 136 ms per event and today's is 114 ms (no filters).
- Not measured. A one-job timing test would settle it.

## (c) Design
1. A new producer, MuhltGlobalFit, after muhltL3Muons. MuhltPromptMuons and its V2 options do not change. It reads muhltL3Muons, hltGeneralTracks (with the hits) and the DT and CSC segments.
2. For each muon:
   - the standalone fit through the muon hits of its matched segments, seeded from the tracker track's outer state
   - the combined fit through the tracker hits plus the same muon hits
   - A muon whose fit fails stays a tracker-only muon, with a FIXME and a counter in the log.
3. It writes:
   - the standalone and global tracks with their extras and hits
   - a copy of the muon collection with setOuterTrack and setGlobalTrack, and type GlobalMuon | StandAloneMuon | TrackerMuon
   - BestInChamberByDR next to the existing BestInStationByDR, and the Phase2Muon flag, as the release Phase-2 muons have
4. Kinematics: the muon p4 and bestTrack stay the tracker track. This is a choice for him. The global fit would change the momentum, mostly at high pT.
5. Validation:
   - the PF probe again (PF muon and loose muon, release against ours, stored and fixed L1)
   - one timing job
   - the menu's path counts unchanged
   - the HLT objects compared with the 52259 reference (only the new refs and flags differ)

## Choices for him
- The muon p4 from the tracker track (as now) or from the global fit.
- Whether to also fill caloCompatibility. TrackerTight in the barrel needs it, but GlobalTight does not, so it is not needed for this design.

## Caveats
- Muons with one station: the standalone fit from one segment is weakly constrained (seeded from the tracker momentum). It passes GlobalTight only if TM2DCompatibilityTight holds, which needs |eta| >= 1.52, because nMatches > 2 needs 3 chambers. Not counted yet.
- How many of our muons would then pass GlobalTight or GlobalLoose is not known until the probe reruns. TMLastStationAngTight and the hit count are untested for ours.
