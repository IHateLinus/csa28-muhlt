# Objects per event of each path step in MinBias PU200 (14 Dec 2026). NOT CHECKED, candidate

Request: A. Yagil 14 Dec 2026 about 13:18 PT, "launch agents as said" (agent 2, MinBias fake rate of the path steps).

## Question
How many objects per event does each step of the tentative muon path produce in MinBias PU200 events, which hold no
signal muon? Does the pileup estimate from the signal samples (other tracks per event, studies/io-match/2026-12-14-seeded-io)
agree with MinBias within uncertainties?

## Samples
- MinBias: RelValMinBias_14TeV, CMSSW_20_1_0_pre5, PU200, D128, 5 files x 100 events = 500 events, ntuple probe-v11b
  (|dx| window 50 cm), /ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV/<id>.root. All 5 jobs ended
  "RUN END rc=0". No job failed, none was rerun.
- Signal: the 4 probe-v11b pilot files used by the seeded-io study (SingleMuPt10, SingleMuPt100, BsToMuMu 500 events,
  ZMM 435 events), rerun through the same code to get the pT and region splits.

## Definitions (imported, unchanged)
code/minbias_fakes.py imports studies/io-match/2026-12-14-seeded-io/code/seeded_io.py and calls seeded_io.one as is.
Its function per_track repeats the per-event block of seeded_io.one line for line, and also writes one row per passing
track. The per-event counts of these rows are asserted equal to seeded_io.one for every file (all passed), and
seeded_io.one reproduces the saved seeded-io out/per_event.csv exactly (1935 events, all columns).
- B: outside-in Path B, track inside the windows of an l1sb prompt SA muon at its station (compare_ab_v1.in_windows,
  fallback surface).
- IOa: track within dR < 0.02 of an L1 tracker muon at the origin, and >= 2 DT/CSC stations with a segment passing the
  provisional cuts (tentative pT > 15 cuts, loose flat 99.5% below).
- IOb: B candidate plus the same station requirement. IOab: IOa or IOb.
- Tracks pT > 2 GeV. A track counts once per event however many seeds it is near.
- truth "any": all tracks. truth "other": trk_tp < 0, the signal-sample definition of other tracks.

## Choices (mine, to confirm)
- 68% interval: bootstrap over events, 16th-84th percentile of 2000 resamples, seed 1.
- Region of the track |eta| with an extra bin |eta| > 2.4 so the regions add up to the total (B windows and the L1 cone
  can pass tracks just above 2.4).
- MinBias "any" and "other" are both shown. They are identical here because no passing track is linked to a muon.

## Truth content in the ntuple
tp_ holds only muons (|pdgId| 13) of the signal interaction (bx 0, event 0) with pT > 0.5 (MuhltProbeNtuple.cc l. 476-482).
trk_tp < 0 means the track's best TP is anything else: a pileup particle of any kind, a non-muon of the signal
interaction, or no TP. Pileup muons are invisible in tp_. For IOa tracks a proxy is kept: |pdgId| of the TP of the L1
track of the nearest L1 tracker muon (l1tk_tp_pdg, any interaction). That is the seed's truth, not the HLT track's.

## Files
- code/minbias_fakes.py, code/analyze.py, code/run_signal.sh, code/run_minbias.sh, code/run_analyze.sh
- out/minbias/, out/signal/: passing_tracks.csv (one row per passing track), per_event_seeds.csv (seeds and candidates
  per event), truth_muons.csv (all tp_ entries), per_event_seeded_io_one.csv (reference counts from seeded_io.one)
- out/objects_per_event.csv: every number of the tables (sample, truth, split, bin, step, events, objects, mean, lo68, hi68)
- out/seeds_per_event.csv, out/comparison_totals.csv, out/minbias_IOa_seed_pdg.csv, out/minbias_truth_muons_pt2.csv
- out/summary.txt (all tables), logs out/run_*.log
- plots out/objects_per_event_minbias.png, out/passing_tracks_pt_eta_minbias.png, out/minbias_vs_signal.png

## Outside check
B in MinBias is 29 tracks in 500 events. The 13 Dec probe-v10 MinBias study (studies/compare-ab/2026-12-13-v1-minbias,
path Bfix, recomputed independently at that time) also has 29 objects. The 29 pT values agree one by one.

## Not checked
- No independent recomputation of these numbers yet.
- Truth of passing tracks beyond "not a signal-interaction muon" is not in the ntuple. The L1-seed pdgId is a proxy.
- 500 MinBias events only. Bins with few objects are counts, not findings.
- The two B tracks above 20 GeV (27.641 and 27.643 GeV, eta -1.3963 and -1.3962, 4 stations, L1 seed TP a mu+) sit in
  different files and events (001505d3 event 17163, 00d6030b event 69112). Read as the same pileup interaction mixed into
  both events [I]. Reuse of pileup events between the 500 events is not checked; it makes the events less independent
  than the bootstrap assumes.
