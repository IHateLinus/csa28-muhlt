sa-match 2026-12-13-barrel-eta / clamp-test. Causal test of the DT theta slope wrap in the GMT barrel stub conversion
=====================================================================================================================

Made 13 Dec 2026, 13:27 to 13:52 PT, by a sub-agent (Opus 5.5).
It was run for two decisions of A. Yagil.
- 13 Dec 13:25 PT, "can do 1", to "causal test: clamp k at L1TPhase2GMTBarrelStubProcessor.cc:146 in a local copy, rerun the GMT on
  the 500 SingleMuPt10 events and compare the SA eta (1 to 2 jobs)".
- 13 Dec 13:46 PT, relayed by the coordinator, approving the verbose KMTF rerun of the lost events.

Status. The per-bin table was checked by an independent agent. It agrees per truth muon, see "What the per-bin table counts" below.
The verbose-KMTF part has not been checked independently.
Conditions. RelValSingleMuPt10, PU200, D128, CMSSW_20_1_0_pre5, the same 500 events as sa-loss and probe-v7. CPU, one thread.

Bottom line
- The wrap is the cause. When k is saturated, no barrel SA at truth |eta| 0.8 to 1.3 has the opposite sign. Released has 31 (9, 18 and 4 in the three bins).
- The clamp alone is not a usable fix. 20 of the 307 truth muons with a barrel SA lose it (truth |eta| 0.85 to 1.06), and 10 displaced SA are lost.
  At truth |eta| 0.9 to 1.3, 23 muons have a barrel SA in the released code and 4 in the clamped code.
- Why they are lost (measured on 4 events, 8 muons). Both stubs of these muons are saturated (st2 seed and st1 stub).
  The track starts at kSlope = +-32767/-32768. At the station 1 update the slope residual is 0, but the z residual moves kSlope
  further outward, by the term -G8 * residual_z. The new kSlope leaves 16 bits, and updateLUT rejects the update
  (KMTFCore.cc:1108-1111, "kSlope has saturated", return false). The chain breaks at step 1 with 1 stub, so no track is built.
  The released code builds all 8 of these tracks (with the wrapped, opposite-sign slope) and passes their prompt chi2.
- There is no pile-up exactly at the maximum |eta| 0.906. No SA reaches |hwEta| >= 1180, and the clamped maximum is 1179 (0.904).
  Clamped SA at truth |eta| >= 0.8 do cluster just below the maximum, 16 of 32 at |eta| 0.867 to 0.904 (5 of 52 in the released code).
  Muons whose stubs all saturate do not pile up there because they are lost instead.
- Nothing outside the barrel changes. The EMTF/OMTF forward SA (Fwd prompt and displaced) are identical. In the paired SA, phi changes for 1 (by 0.003)
  and pt changes for 2 (evt 8252 from 14.94 to 6.91 GeV, evt 7967 from 7.19 to 7.28 GeV).

The change (ktheta.diff, the only difference from the release in L1Trigger/Phase2L1GMT)
- L1TPhase2GMTBarrelStubProcessor.cc:146. The int k = thetaDigi().k() is clamped to [-(1<<15), (1<<15)-1] before the cast to
  ap_int<16>, as the existing k_centerDigi clamp does at lines 165-173.
- Area /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-ktheta. The package is copied from the release with rsync.
  Built with nice -n 19 scram b -j 2, 13:29 to 13:32 PT, rc 0 (build-ktheta.log).
- The released runs use /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5, which has no L1Trigger changes (only src/Muhlt).

Jobs (each a single cmsRun at a time or two at once, one thread, setsid nohup nice -n 19, logs here)
- rerun_l1mu_stubs_cfg.py is a copy of sa-loss code/rerun_l1mu_cfg.py with one change. It also reruns the GMT stub producer
  (l1tStubsGmt, release gmtStubs_cfi, the same parameters as the stored HLT module per edmProvDump), and KMTF and the forward
  translator read the rerun stubs. The stored stubs would not see the clamp. Process KTHETA.
- run_job.sh released|clamped <tag> <maxEvents> takes the 5 input files of sa-loss jobs A and B.
  It ran as a 5-event pilot (released-pilot5.log), then released-sm10-500 and clamped-sm10-500, 13:35 to 13:39 PT, 3:53 each, 1.8 GB.
- run_dump_compare.sh runs dump_clamp.py (FWLite to csv) and then compare_clamp.py.
  run_dump_compare.log holds the first compare pass. Its truth line has a wrong denominator ("494 of 485"), and its tables are identical.
  The current output is compare_clamp.txt (the same text as run_compare_v3.log).
- kmtf_verbose_cfg.py and run_verbose.sh rerun only the stubs and KMTF, verbose, on events 1028, 1083, 3977 and 8254.
  The clamped area ran first, then the released area (verbose-clamped.log, verbose-released.log), 13:49 to 13:51 PT.
  parse_verbose.py makes verbose_summary.txt.
- Before the jobs, yagil's processes were counted with ps. btag had 17 jobs, 65 threads, about 91 GB. muhlt had 8 jobs, 8 threads, 8 GB. Both runs stayed within the limits.
- The EDM outputs are in /ceph/users/yagil/muhlt/ktheta-clamp-test/: released-sm10-500.root, clamped-sm10-500.root,
  verbose-*.root, and the pilot.

Validation. The released rerun equals the stored HLT products, every column, per event and in order.
kmtf stubs 1570 = 1570, tps stubs 8119 = 8119, SA prompt 789 = 789, SA displaced 705 = 705. 0 events differ.
The stored HLT KMTF and Fwd collections are not in the RAW and were not compared.

Clamped against released (compare_clamp.txt section 2)
- kmtf stubs: 173 change, only in eta2 (k). The released values ranged from -32760 to 32600, the clamped ones are -32768 or 32767.
  The tps stubs change in the same 84 events.
- The raw DT theta k (stored pair digis, theta quality >= 0) is out of 16-bit range in 394 of 2345.
- KMTF prompt goes from 342 to 322, KMTF displaced from 386 to 376, SA prompt from 789 to 769 and SA displaced from 705 to 695.
  Fwd prompt and displaced are identical.

What the per-bin table counts, and why it differs from the independent check
- Association, as in ../check/check_eta.py part (a). Truth is a probe-v7 muon TP with pT > 2 GeV, r_vtx < 1 cm, and a DT st1 or st2 sim-hit phi.
  A barrel KMTF prompt SA (tfType 0) is associated with the truth muon whose DT st1 or st2 sim-hit phi is nearest, if |dphi| < 0.05.
  The SA phi is phPhi. There is no eta condition. The bins are [lo, hi) in truth |eta|.
- compare_clamp.txt section 4 counts SA muons. Every associated SA is a row, so a truth muon with two barrel SA counts twice.
  The released rows therefore sum to 331 SA, for 307 truth muons. The extra SA come from 23 muons at |eta| < 0.8 and 1 at 0.8 to 0.9.
- The independent check counts truth muons, with the nearest SA per truth muon. per_truth_table.txt (per_truth_table.py, from
  matched_sa.csv only) gives both. Per truth muon it reproduces the check, 256/6/254 at 0-0.8 and 28/9/17/0.152 at 0.8-0.9.
  The per-SA table is not an error, but per truth muon is the cleaner unit. The per-truth table is below.

Per truth muon. The columns are N, opposite sign, |deta| < 0.5, |hwEta| >= 1180 and median |deta|. Released, then clamped.
  0-0.8      256  6  254  0  0.021  |  256  7  254  0  0.021
  0.8-0.9     28  9   17  0  0.152  |   27  0   26  0  0.034
  0.9-1.0     18 18    0  0  1.719  |    4  0    4  0  0.080
  1.0-1.3      5  4    1  0  1.697  |    0  0    0  0  n/a
  >= 1.3       0  0    0  0  n/a    |    0  0    0  0  n/a
Paired truth muons: 307 released, 287 clamped, 287 in both, 20 only in released.
Of the 287, eta changes for 17. 12 get the right sign back, and 1 (evt 1016) gets a newly wrong sign.

Verbose KMTF on 4 events (verbose_summary.txt). The 8 lost muons, all wheel +-2 with st2 and st1 stubs.
- Clamped. For each muon the st2 seed starts at kSlope -32768 or 32767. The st1 stub is matched, and its kSlope is the same saturated value (residual 0).
  The update overflows through the z term, kSlopeNew = trackSlope - G8 * (z_stub - z_track). In printed numbers:
  1028: -32768 - 0.110*737 = -32849, and 32767 - 0.045*(-1055) = 32814.
  1083: -32768 - 0.075*358 = -32795, and 32767 - 0.135*(-565) = 32843.
  3977: -32768 - 0.045*527 = -32792, and 32767 - 0.045*(-710) = 32799.
  8254: -32768 - 0.105*395 = -32809, and 32767 - 0.045*(-963) = 32810.
  Each is followed by "kSlope has saturated" (KMTFCore.cc:1108-1111, updateLUT, useOfflineAlgo = False) and a chain break at
  step 1 with 1 stub. Result: 0 prompt and 0 displaced tracks in all 4 events.
  The recomputation above is approximate (it uses the printed float gains, not the ap_fixed arithmetic), but every case leaves the range.
- Released. All 8 updates pass, with the wrapped slope of the opposite sign. All 8 prompt tracks pass chi2 (cleaned prompt 2 per event).
  The released log also shows 8 "z saturated high/low during propagation, step=1" lines (KMTFCore.cc:603-608). That z is saturated
  and the track continues. It is not a rejection.
- The other rejections KMTF can make (K saturation at 1066-1068, phiB at 1091-1092, z at 1102-1106, chi2) do not occur for these 8.
- Not shown: the other 12 lost muons. The mechanism is inferred to be the same, because all have 2 or more saturated stubs. A verbose run on them would confirm it.

What this means
- The clamp shows that the wrap causes the opposite-sign barrel SA. A saturating conversion alone trades wrong-sign SA for
  lost SA at |eta| 0.9 to 1.1, because KMTF keeps kSlope in 16 bits and rejects any update that would exceed it.
  A working fix would need headroom or saturation inside the KMTF update (KMTFCore.cc:1108) as well. That is a proposal, and it is not tested.

Other things seen
- evt 1016 (truth eta -0.115, the known mismeasured-slope case) goes from SA eta -0.733 to +0.770. One of its stubs was clamped.
  It is wrong in both variants.
- SingleMuPt10 events have two back-to-back muons. Lost SA often come in pairs from one event (1028, 1083, 3977, 8254).
- The plot marks the KMTF maximum at 0.906 and -0.905.

Files (this folder)
- ktheta.diff, build-ktheta.log
- rerun_l1mu_stubs_cfg.py, run_job.sh, released-pilot5.log, released-sm10-500.log, clamped-sm10-500.log
- dump_clamp.py, compare_clamp.py, run_dump_compare.sh, run_dump_compare.log, run_compare_v2.log, run_compare_v3.log, compare_clamp.txt
- released_sa.csv, released_stubs.csv, released_dtk.csv, clamped_sa.csv, clamped_stubs.csv, clamped_dtk.csv
  (per-object dumps, where dtk is the raw DT theta k before the cast), matched_sa.csv (one row per associated SA, both variants)
- per_truth_table.py, per_truth_table.txt, run_per_truth_table.log
- kmtf_verbose_cfg.py, run_verbose.sh, verbose-clamped.log, verbose-released.log, parse_verbose.py, verbose_summary.txt,
  run_parse_verbose.log
- sa_eta_vs_truth_released_clamped.png and .pdf. SA eta against truth eta, released and clamped side by side, with the selection in the title.
  The muons lost with the clamp are marked x at their truth eta. Each point is one associated SA (331 and 311). The palette validator was not run.

Not done: no commit, nothing deleted, STATE.md not touched.
