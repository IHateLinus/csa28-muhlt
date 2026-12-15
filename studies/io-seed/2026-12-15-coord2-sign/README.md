# Sign of stub coord2 against propagated coord2 on true muon tracks (15 Dec 2026). NOT CHECKED, candidate

Follow-up of studies/io-seed/2026-12-15-far-shared-stubs (event 232814, where the lost muon's propagated coord2 was -83 against a
stub coord2 of +83), asked by the coordinating session within A. Yagil's "do all" item 1 (15 Dec 09:18 PT).
Question: is there a sign convention problem between the barrel stub coord2 and the propagated coord2 for some DT wheel or charge,
for the fixed L1 + coord2 scale (c1), with the fixed L1 (fix, released coord2 = phiBend/256) as reference?

## Job
- One verbose rerun of fix and c1 (TPS and trackMatching verbose = 1), BsToMuMu files 00916ac8 and 01be2cce, 215 events, 1 thread,
  nice 19, 9 min, 1.6 GB (out/job_resources.txt). Own area /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_signcheck, a copy of
  CMSSW_20_1_0_pre5_patch taken 15 Dec 09:25 after its part-4 build (part-4 switches default off), ProjectRename.
- Verbose logs on /ceph/users/yagil/muhlt/l1test/coord2-sign/ (tps.log 1.3 GB, job.log 1.6 GB), parsed tables in parsed/.
- Code: code/run_job.sh, rerun_fix_c1_verbose_cfg.py and parse_tps_log.py (copied from coord2-losses), dump_variants.py (copied from
  l1-patch-test), sign_table.py (new). Outputs out/sign_table_log.txt, out/sign_by_*.csv, out/true_muon_stub_tests.csv,
  out/disagree_detail.txt, out/sign_stubs.csv.

## Definitions (also in sign_table.py)
- True muon = prompt (r < 1 cm) truth muon, pT > 2, |eta| < 1.24, with an L1 track linked to it in the probe v13 ntuple.
- Its L1 track in the log = same event and charge, |pT - tp_l1trk_pt| < 0.05 GeV, dR at vertex < 0.02. The log does not print the
  L1 track truth link, so this is a kinematic stand-in (FIXME in the code). 137 tracks matched in each of fix and c1, none to 2 muons.
- Stub tests = barrel tests where coord1 matched. Wheel = etaRegion of the stub (join on event, collection, layer, coord1, coord2 to
  the stub dump). 664 of 730 tests joined; 66 not joined (5 ambiguous dump keys dropped, the rest not found in the dump). Not chased.
- Own stub = stub global phi within 0.05 rad of the truth muon's sim position at DT station 1 or 2.
- agree / disagree = sign(stub coord2) equal / opposite to sign(propagated coord2), both non-zero. zero = either is 0.

## Result [M, not checked]
All coord1-matched barrel stub tests of the true muon track (332 per collection):

| | n | agree | disagree | zero | agree of non-zero | stub - prop, 16 / 50 / 84 % |
|---|---|---|---|---|---|---|
| c1 | 332 | 296 | 32 | 4 | 0.90 | -6 / 0 / +6 |
| fix | 332 | 165 | 5 | 162 | 0.97 | -28 / +2 / +31 |

c1 by wheel: -2 47/3, -1 33/4, 0 75/5, +1 73/9, +2 68/11 (agree / disagree). By charge: q -1 124/15, q +1 172/17.
Median stub and propagated coord2 follow the charge: q -1 +19 and +19, q +1 -16 and -16.
c1 by layer: MB1 103/4, MB2 91/3, MB3 65/10, MB4 37/15.
Own stubs only: c1 291/26, fix 162/3, same pattern.

- No sign convention problem for any wheel or charge. In c1 the signs agree in 86 to 94 % of tests in every wheel and 89 / 91 %
  for the two charges, and the stub minus propagated distribution is centred at 0 with a 16-84 % width of +-6 units.
- The disagreements are mostly small values. In c1 the median |stub coord2| of a disagreeing test is 6.5 against 24 for an agreeing
  one, and 25 of 32 are in MB3 / MB4, where the bend is small. 8 have both values above 10; 4 of those are not the muon's own stub.
- fix agrees in sign too (165 / 170 non-zero), but half its stub coord2 values are 0 because phiBend/256 is about 20 times too small.
- So 232814 (far-shared-stubs) is one of the few large disagreements, most likely a stub of another particle or a mismeasured bend.
  It is not a convention error.

## Not done
- No independent recomputation. 66 unjoined stub tests not investigated. Only 215 events, barrel only.
