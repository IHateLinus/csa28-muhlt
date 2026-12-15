# Probe ntuple v13: released and fixed L1 tracker muons side by side (14 Dec 2026)

Request. A. Yagil 14 Dec ~15:50 PT, "2. fixed L1. agree to add it in". Every study must be able to show released and fixed L1 side by side.
Made 15:55 to 16:15 PT by a sub-agent (Opus 5.5) on cgpu-1, CPU only. Validation below is [M], NOT CHECKED by an independent agent.
Conditions. CMSSW_20_1_0_pre5, PU200, D128, RelVal GEN-SIM-DIGI-RAW.

## What v13 is
- v13 = v12 plus twelve branches l1tkfix_* (pt, eta, phi, q, z0, d0, qual, nst, ots_eta, ots_phi, tp, tp_pdg).
  They have exactly the content of l1tk_*, filled by the same code (one lambda fillL1Tk used for both).
- l1tk_* stay the stored released collection l1tTkMuonsGmt (process HLT).
- l1tkfix_* come from the GMT stub producer and the GMT tracker-muon producer rerun in the probe job from the stored inputs,
  with the barrel stub eta fix (barrelTpsEtaFromZ = True, patch of studies/io-seed/2026-12-14-l1-barrel-stub-test/code/patch.diff).
  New labels muhltStubsGmtFix and muhltTkMuonsGmtFix, so nothing that reads the stored l1tStubsGmt or l1tTkMuonsGmt changes.
  Inputs as (b) of the validated test config: gmtStubs and gmtTkMuons of L1Trigger/Phase2L1GMT/python/gmt_cfi.py, release defaults,
  only srcStubs of the tracker-muon producer points to the new stubs.
- Switch l1TkFix=0 in probe_cfg.py gives v12 (l1tkfix_* empty, LogWarning in the log).

## Code and area
- Code: code/probe-v13/Muhlt (copy of code/probe-v12/Muhlt). Changes only in Probe/plugins/MuhltProbeNtuple.cc and Probe/test/probe_cfg.py.
  Diffs vs v12: code/diff-MuhltProbeNtuple.cc.txt, code/diff-probe_cfg.py.txt.
- Release area: /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5 (new). src/Muhlt -> code/probe-v13/Muhlt.
  src/L1Trigger/Phase2L1GMT copied with cp -rp from the l1test area (git cms-addpkg not used, global git config not touched).
  Its only difference from the release is the patch (code/diff-L1Trigger-Phase2L1GMT-vs-release.txt, same content as the stub test patch.diff).
- Build: code/build.sh, nice 19, scram b -j4, rc 0 at 15:59 PT (out/build.log). A first build failed on a member
  initialisation order error (-Werror=reorder) in my edit, fixed, log kept in out/earlier/build-try1-reorder-error.log.
- Production runner (NOT started): code/jobs/probe_v13_prod_v1.sh, diff vs the v12 runner in code/diff-probe_prod_runner.txt.

## Validation [M, NOT CHECKED]
Pilots: code/run_pilot.sh, outputs /ceph/users/yagil/muhlt/probe-v13-pilot/, logs out/v1*-*.log. Same arguments as the v12 production
(ioMaxAbsDx=50, nThreads 1), 100 events each. v12 was rerun from the v12 area beside each v13 pilot, at the same time, for timing.
Files. SingleMuPt100 02de6b58-4f89-4dba-be23-4d23cef1446f (the stub test's file). MinBias 001505d3-c952-49ad-821a-d7f30aced04c.
Checks: code/run_checks.sh (smu, edm, mb), logs out/checks-*.log.

a. All v12 branches identical (code/compare_v12_v13.py: events matched by run, lumi, evt; per branch, per event, exact, entry counts included).
| sample | v12 reference | events | identical branches | only in v13 |
|---|---|---|---|---|
| SingleMuPt100 | v12 rerun beside v13 | 100 | 161 of 161 | 12 l1tkfix_* |
| MinBias | v12 production v1 output (log ends RUN END rc=0) | 100 | 161 of 161 | 12 l1tkfix_* |
| MinBias | v12 pilot v12-mb-001505d3-n100 | 100 | 161 of 161 | 12 l1tkfix_* |
| MinBias | v12 rerun beside v13 | 100 | 161 of 161 | 12 l1tkfix_* |
(out/compare_v12_v13_smu100.txt, compare_v12prod_v13_mb.txt, compare_v12pilot_v13_mb.txt, compare_v12rerun_v13_mb.txt)

b. l1tkfix_* equals the patched (b) collection of the stub test, same file, same events.
- Against the csv (out/SingleMuPt100/SingleMuPt100_tkmu.csv, coll b; code/compare_fix_csv.py, out/compare_l1tkfix_vs_stubtest_b_smu100.txt).
  97 events with tracker muons in the csv, all in the ntuple. Count per event equal in all 97. 453 objects in both.
  hwQual and nStations equal for all 453. pt, eta, phi differ (max 0.365 GeV, 0.0009, 0.002) because the csv holds the candidate p4
  (pt(), eta(), phi()) and the ntuple holds phPt, phEta, phPhi. The control l1tk_* vs csv coll stored shows the same (494 objects, max 0.365, 0.0008, 0.002).
  So the csv cannot test those fields at the level asked.
- Therefore also against the stub test's own EDM output /ceph/users/yagil/muhlt/l1test/out/SingleMuPt100-f1-100.root, same accessors as the
  ntuple, exact float equality (code/compare_fix_edm.py, out/compare_l1tkfix_vs_stubtest_edm_smu100.txt):
  l1tkfix_* vs l1tTkMuonsGmtFix (L1TEST): 100 events, 453 objects, all 8 fields (pt, eta, phi, q, z0, d0, qual, nst) exactly equal in 453.
  Controls. l1tk_* vs stored l1tTkMuonsGmt (HLT) 494 of 494, and vs the released rerun (a) 494 of 494.
- Not compared: l1tkfix_tp, l1tkfix_tp_pdg, l1tkfix_ots_* (not in the stub test). They are filled by the same code as l1tk_*.
- Sanity, not a study (code/sanity_fix_counts.py, out/sanity_fix_counts.txt). Signal muons with pT > 2 GeV linked by truth to an L1 tracker muon,
  SingleMuPt100: barrel l1tk 25/72, l1tkfix 70/72; overlap 19/20, 20/20; endcap 69/72, 69/72. Unlinked tracker muons 3.80 and 2.93 per event.
  The stub test (dR < 0.02 to generator muons) had 24/72 and 69/72. MinBias: 2.54 and 2.53 unlinked tracker muons per event.

c. Run time and peak memory, 100 events, one thread, nice 19, v12 and v13 run at the same time on the same file (/usr/bin/time -v).
| sample | version | user time (s) | wall | peak RSS (GB) |
|---|---|---|---|---|
| SingleMuPt100 | v12 | 241.8 | 6:08.9 | 2.69 |
| SingleMuPt100 | v13 | 234.1 | 6:08.8 | 2.67 |
| MinBias | v12 | 216.9 | 5:36.0 | 2.66 |
| MinBias | v13 | 225.9 | 5:40.6 | 2.56 |
No material difference in time or memory (the differences go both ways, within the run-to-run spread of a shared machine).
The earlier v12 MinBias pilot (15:02) took 228.4 s user, 2.66 GB.
No %MSG-w or %MSG-e in any of the four pilot logs.

## Production runner code/jobs/probe_v13_prod_v1.sh (NOT started)
- Modelled on code/jobs/probe_v12_prod_v1.sh, line by line (diff in code/diff-probe_prod_runner.txt).
- OUT /ceph/users/yagil/muhlt/probe-v13-prod-v1, area /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5, cfg code/probe-v13/.../probe_cfg.py.
- Same file lists. No skip of files done in v11b or v12. running() counts jobs of probe-v12-prod-v1 and probe-v13-prod-v1 together, MAXJ 10.
  memgb leaves out both production directories. Header names the go file messages/to-cc/go-probe-v13-prod-v1.txt (not written: needs his words).
- Inherited from v12, unchanged. (1) The cmsRun command lines do not contain the production directory, so their memory is in the ps
  sum and also counted as JOB_GB per running job (double count, on the safe side). (2) A job log without "RUN END" (a killed job)
  counts as running forever. (3) The v12 header said outputs <id>_numEvent100.root, the real name is <id>.root (maxEvents -1). Fixed in the v13 header only.

## Choices made here (for A. Yagil)
1. Branch prefix l1tkfix_ and module labels muhltStubsGmtFix, muhltTkMuonsGmtFix (the stub test used l1tStubsGmtFix in its own process;
   in the probe process a label l1tStubsGmt would shadow the stored stubs that muhltKMTF and muhltFwdBypass read by label).
2. The fixed collection is read with process name MUHLTPROBE explicit. The stored inputs of the stub producer are read by label only,
   as in the validated test config (none of those labels is produced in the probe process).
3. The csv check (3b as asked) was not sufficient for pt, eta, phi, so I added the exact check against the stub test's EDM file.
4. The l1test area was read only (EDM file and package sources). Nothing built or written there.

## Not done
- No independent recomputation. No production started. No git commit or push. STATE.md not updated.
- l1tkfix_tp truth link and ots values are not checked against an outside source.
- Only one file per sample, 100 events each.
