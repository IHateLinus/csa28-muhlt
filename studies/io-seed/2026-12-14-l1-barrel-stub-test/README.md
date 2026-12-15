# Barrel GMT stub eta test: why barrel muons have no L1 tracker muon (14 Dec 2026)

NOT CHECKED. Candidate result. No independent recomputation yet.

Request. A. Yagil approved 14 Dec 15:24 PT, "start these" (test of the candidate mechanism of
studies/io-seed/2026-12-14-barrel-seeding). Made 15:26 to 15:45 PT by a sub-agent (Opus 5.5) on cgpu-1, CPU only.
Conditions. CMSSW_20_1_0_pre5, PU200, D128, RelVal GEN-SIM-DIGI-RAW. SingleMuPt100 1 file (100 events), SingleMuPt10 1 file (100 events).

## Bottom line [M, NOT CHECKED]
- The mechanism is confirmed by a rerun. When the barrel GMT stubs given to the tracker-muon matching carry eta instead of
  the DT theta z and k digis, the barrel fraction of truth muons with an L1 tracker muon within dR < 0.02 goes from
  24/72 (0.33) to 69/72 (0.96) in SingleMuPt100 and from 20/58 (0.34) to 57/58 (0.98) in SingleMuPt10.
- No muon found in (a) is lost in (b). Overlap goes up by 1 and 2 muons. The endcap is unchanged, muon by muon.
- Fake L1 tracker muons (no truth muon within 0.02) go down, from 3.81 to 2.94 per event (SingleMuPt100) and from 3.91 to 3.18 (SingleMuPt10).
  In (a), 50 and 45 endcap fakes carry a barrel stub, matched through the meaningless eta. In (b) 0 and 5 do.
  (b) also makes 24 and 38 new fakes, mostly barrel and overlap. Fakes above 5 GeV do not change materially (16 vs 13, 10 vs 11).
- The released rerun (a) reproduces the stored L1 tracker muons exactly, in every event, every column.
- Weak spots. 100 events per sample, single-muon guns, two pT points. The conversion is in floating point, so it is no firmware proposal.
  eta2 comes from the slope k, which wraps above |eta| about 0.88 (L1 emulator issue 5). The match then relies on eta1 from z.

## 1. The mechanism in the release code (CMSSW_20_1_0_pre5, /cvmfs/cms.cern.ch/el8_amd64_gcc14/cms/cmssw/CMSSW_20_1_0_pre5/src)
Stub filling (L1Trigger/Phase2L1GMT/src/L1TPhase2GMTBarrelStubProcessor.cc)
- 145-148. `ap_int<16> z = pairs.thetaDigi().z(); ap_int<16> k = pairs.thetaDigi().k(); float zPhys = z * (1500. / (1 << 16)); float kPhys = k * (2. / (1 << 16));`
- 177-183. `if (pairs.thetaDigi().quality() >= 0) { stub.setEta(z, k, 3); stub.setOfflineQuantities(globalPhi, ..., zPhys, kPhys); } else { stub.setEta(z_centerDigi, k_centerDigi, 0); ... }`
- 216. makeStubs calls only `out.push_back(buildStubwithZandkSlope(pair));` (buildStub and buildStubNoEta are not called).
Stub producer (L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTStubProducer.cc)
- 125-130. Each barrel stub goes to "kmtf" unchanged and to "tps" through convertToHybrid.
- 79-95. convertToHybrid copies `stub.eta1(), stub.eta2(), stub.etaQuality()` unchanged into the tps stub.
Tracker-muon matching (L1Trigger/Phase2L1GMT/src/TPSAlgorithm.cc)
- 405-406. `ap_int<BITSETA> eta = track.eta(); out.eta = eta / ETADIVIDER;` (TPSAlgorithm.h:20, ETADIVIDER = 1 << (13 - 8) = 32).
- 433-435. `deltaEta(const ap_int<BITSSTUBETA>& eta1, const ap_int<BITSSTUBETA>& eta2)`, BITSSTUBETA = 8 (DataFormats/L1TMuonPhase2/interface/Constants.h:32).
- 497-498. `deltaEta1 = deltaEta(prop.eta, stub->eta1()); if (deltaEta1 <= prop_sigma_eta1 && (stub->etaQuality() == 0 || (stub->etaQuality() & 0x1)))`
- 511-512. same with `stub->eta2()` and `etaQuality() & 0x2`.
- 527-528. Barrel: `out.valid = (coord1Matched == 1 && (eta1Matched == 1 || eta2Matched == 1))`. So a barrel stub matches only if
  the 8-bit truncation of z or of k happens to fall within sigma of the track eta.
Units of the stub eta (what the matching expects)
- DataFormats/L1TMuonPhase2/interface/MuonStub.h:154-155 say "eta coordinate - in units of 3.0/512".
- The matching compares with track eta / 32, track eta LSB 2pi/8192 (Constants.h:94), so the unit actually used is 2pi/256 = 0.0245.
  The same unit is the Barrel etaLSB = 7.68334e-04*32 in gmtStubs_cfi.py:29, the unit of the coarseEta tables there (line 34),
  and the endcap stub eta (L1TPhase2GMTEndcapStubProcessor.cc:37, `int eta1 = int(gp.eta() / eta1LSB_)`, eta1LSB gmtStubs_cfi.py:15).
Default L1 configuration (L1Trigger/Configuration/python/SimL1Emulator_cff.py)
- 184 `l1tStubsGmt = gmtStubs.clone()`, 197-198 `l1tTkMuonsGmt = gmtTkMuons.clone(srcStubs = 'l1tStubsGmt:tps')`, 200 and 204 add both
  to the Phase-2 L1 emulator. The builder is not configurable, makeStubs line 216 always uses buildStubwithZandkSlope.
- KMTF reads the same z and k on purpose (KMTFCore.cc:87, 90, `seed->eta1(), satKSlope(seed->eta2())`), from the "kmtf" collection.

The reading of the request was right. The z and k digis reach the tracker-muon eta test as if they were eta.

## 2. Release area and build
- /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5 (scramv1 project, el8_amd64_gcc14).
- `git cms-addpkg` refused to run, it asks for `git config --global user.github`. I did not change his global git config.
  The package L1Trigger/Phase2L1GMT was copied from the release with `cp -rp` instead (diff -r against the release was empty before the patch).
- Built with `nice -n 19 scram b -j4`, 15:32 to 15:34 PT, rc 0 (out/build.log, only ROOT header warnings).
- The patch is the only change (code/patch.diff, against the release). Only plugins/Phase2L1TGMTStubProducer.cc changes.

## 3. The patch and the conversion (code/patch.diff)
- A new parameter barrelTpsEtaFromZ (default False). With False the code path is the released one, so (a) and (b) run from the same build.
- With True, convertToHybrid (barrel stubs, tps collection only) sets
  eta1 = int(asinh(z / R_station) / etaLSB), with z = offline_eta1 (cm, the stub's zPhys) and R = 445, 526, 635, 730 cm for MB1-MB4,
  the radii already used in buildStubwithZandkSlope (line 122);
  eta2 = int(asinh(kPhys) / etaLSB), with kPhys = offline_eta2 (dz/dr slope);
  etaLSB = the Barrel etaLSB parameter (0.024587). etaQuality, phi, offline quantities and the "kmtf" stubs are unchanged.
- Why this conversion. For a prompt muon, z / r at the station is cot(theta), so asinh(z/r) is the eta of the stub position as seen
  from the nominal vertex, and k is the local dz/dr, so asinh(k) is the eta of the segment direction. Truncation by int() as in the endcap stubs.
  Measured before the patch on the stored stubs of the SingleMuPt100 file (code/check_stub_zk.py, out/check_stub_zk_SingleMuPt100.csv,
  205 barrel kmtf stubs with theta, etaQuality 3, within 0.1 in phi of a generator muon): asinh(z/R) minus generator eta has median 0.000
  and 16-84% range -0.009 to 0.009. asinh(k) minus generator eta has 16-84% range -0.016 to 0.017, with wrong-sign values in wheels +-2
  where k wraps (issue 5). Stub eta LSB is 0.0246, so eta from z is within half an LSB.
- Without a theta digi (etaQuality 0), z and k are the wheel centre values. The patch converts them the same way. The matching then widens sigma by 6 (TPSAlgorithm.cc:492-493), as written for "Barrel no eta".

## 4. Config and jobs
- code/rerun_tkmu_cfg.py, process L1TEST. Process setup copied from clamp-test/rerun_l1mu_stubs_cfg.py (era Phase2C26I13M9,
  D128 geometry, GT auto:phase2_realistic_T35), whose stub rerun reproduced the stored stubs exactly on 13 Dec.
  (a) l1tStubsGmt (gmtStubs, barrelTpsEtaFromZ False) + l1tTkMuonsGmt (gmtTkMuons, srcStubs l1tStubsGmt:tps:L1TEST).
  (b) l1tStubsGmtFix (barrelTpsEtaFromZ True) + l1tTkMuonsGmtFix. Same job, same events. Inputs from the file:
  dtTriggerPhase2PrimitivePairDigis, simCscTriggerPrimitiveDigis, simMuonRPCDigis (and the other srcs of gmtStubs),
  l1tTTTracksFromTrackletEmulation:Level1TTTracks. All were in the RAW, nothing missing.
- code/run_job.sh (setsid nohup nice -n 19, one thread, OMP/OPENBLAS/MKL 1). Before the jobs, yagil processes used about 66 GB.
  Pilot 5 events (out/pilot5-SingleMuPt100.log). SingleMuPt100 100 events 15:36-15:37, SingleMuPt10 100 events 15:38-15:40, 1.6 GB each.
  Inputs out/input_SingleMuPt100.txt, out/input_SingleMuPt10.txt.
- EDM outputs /ceph/users/yagil/muhlt/l1test/out/SingleMuPt100-f1-100.root, SingleMuPt10-f1-100.root,
  pilot5-SingleMuPt100_numEvent5.root (VarParsing added the suffix; the first pilot dump looked for the name without it, out/pilot5/dump-wrongname.log).
- code/dump.py (FWLite, csv per object: tk muons stored/a/b, tps and kmtf stubs stored/a/b, generator muons), code/analyze.py
  (validation, efficiency, fakes, plot), code/fake_pairs.py (fakes common or only in a or b). Run by code/run_py.sh, run_analyze_all.sh, run_fake_pairs.sh.

## 5. Validation of the rerun (a) [M] (out/<sample>/ana/validation.txt)
Compared per event and in order, every column (pt, eta, phi, charge, hwPt, hwEta, hwPhi, hwQual, hwZ0, hwD0, nMatches, nStations, stub layers, stub types).
| sample | stored tk muons | rerun (a) | events differing | tps stubs stored = (a) | kmtf stubs stored = (a) = (b) |
|---|---|---|---|---|---|
| SingleMuPt100 | 494 | 494 | 0 of 100 | 1600 = 1600, 0 events differ | 379, 0 events differ |
| SingleMuPt10 | 524 | 524 | 0 of 100 | 1662 = 1662, 0 events differ | 313, 0 events differ |
(b) changes only eta1 and eta2 of the barrel tps stubs (379 and 313 stubs, stub type 1), nothing else.

## 6. (a) vs (b) [M, NOT CHECKED] (out/<sample>/ana/eff_regions.csv, summary.txt)
Truth muon = generator muon, status 1, |pdgId| 13, all pT. Region by truth |eta|. Found = an L1 tracker muon within dR < 0.02 of the truth direction at the vertex. 68% Clopper-Pearson.
| sample | region | n truth | (a) found | (a) frac [68% CP] | (b) found | (b) frac [68% CP] | only (b) / only (a) |
|---|---|---|---|---|---|---|---|
| SingleMuPt100 | barrel < 0.83 | 72 | 24 | 0.33 [0.27, 0.40] | 69 | 0.96 [0.92, 0.98] | 45 / 0 |
| SingleMuPt100 | overlap 0.83-1.24 | 20 | 19 | 0.95 [0.84, 0.99] | 20 | 1.00 [0.91, 1.00] | 1 / 0 |
| SingleMuPt100 | endcap 1.24-2.4 | 72 | 69 | 0.96 [0.92, 0.98] | 69 | 0.96 [0.92, 0.98] | 0 / 0 |
| SingleMuPt100 | outside >= 2.4 | 36 | 1 | 0.03 | 1 | 0.03 | 0 / 0 |
| SingleMuPt10 | barrel | 58 | 20 | 0.34 [0.28, 0.42] | 57 | 0.98 [0.94, 1.00] | 37 / 0 |
| SingleMuPt10 | overlap | 22 | 20 | 0.91 [0.80, 0.97] | 22 | 1.00 [0.92, 1.00] | 2 / 0 |
| SingleMuPt10 | endcap | 94 | 91 | 0.97 [0.94, 0.99] | 91 | 0.97 [0.94, 0.99] | 0 / 0 |
| SingleMuPt10 | outside | 26 | 2 | 0.08 | 2 | 0.08 | 0 / 0 |
The stored collection gives the same numbers as (a) in every row.
Stations of the matched tk muon, barrel. (a) mostly 1 (SingleMuPt100 23 of 24, SingleMuPt10 17 of 20). (b) mostly 3 or 4 (61 of 69, 49 of 57).

Fakes per event (tk muon with no truth muon within dR < 0.02; includes pileup muons; out/<sample>/ana/fakes.csv, out/fake_pairs.txt). No duplicates were found.
| sample | coll | tk muons | fakes | per event | barrel | overlap | endcap | fakes pT > 5 |
|---|---|---|---|---|---|---|---|---|
| SingleMuPt100 | (a) | 494 | 381 | 3.81 | 55 | 33 | 288 | 16 |
| SingleMuPt100 | (b) | 453 | 294 | 2.94 | 29 | 21 | 239 | 13 |
| SingleMuPt10 | (a) | 524 | 391 | 3.91 | 48 | 35 | 301 | 10 |
| SingleMuPt10 | (b) | 490 | 318 | 3.18 | 25 | 26 | 261 | 11 |
Paired (same events). SingleMuPt100, 270 fakes are in both, 111 only in (a), 24 only in (b) (16 barrel, 7 overlap, 1 endcap).
SingleMuPt10, 280 in both, 111 only in (a), 38 only in (b) (22 barrel, 11 overlap, 5 endcap).
In (a), 50 (SingleMuPt100) and 45 (SingleMuPt10) endcap fakes carry a barrel stub. In (b), 0 and 5.
(Region in fake_pairs.txt is from hwEta, in fakes.csv from eta(). The two differ by a few objects near the boundaries.)
Events at the GMT cap of 12 tk muons, SingleMuPt100 (a) 2, (b) 0. SingleMuPt10 0 and 0.

Plots. out/SingleMuPt100/ana/eff_vs_abseta.png, out/SingleMuPt10/ana/eff_vs_abseta.png (0.1 bins, underflow and overflow bins with counts in each series' colour, table eff_vs_abseta.csv).

## Choices made here (for A. Yagil)
1. Patch location. In convertToHybrid of the stub producer, so only the tps copy (tracker-muon matching) changes and KMTF keeps its z and k.
   Changing buildStubwithZandkSlope instead would also change KMTF and the SA muons.
2. Conversion. eta1 from z at the fixed station radius (as above), eta2 from k. Floating point, int() truncation as the endcap stubs.
   The radius ignores the real chamber radius per sector and the vertex z.
3. Both fields converted. Converting only eta1 would leave the 8-bit truncated k in eta2, which can still match by chance.
4. etaQuality kept as released (3 with a theta digi, 0 without).
5. Truth muons, generator status 1, all pT, regions by truth |eta| at 0.83, 1.24, 2.4. Matching to the truth direction at the vertex
   (no general track in this job), dR < 0.02 as in the seeding study.
6. Fake = tk muon with no generator muon within 0.02. Pileup muons therefore count as fakes.
7. Package copied (cp -rp) instead of git cms-addpkg, see section 2.
8. SingleMuPt10 file 006d5f7d (the first file used in sa-loss). SingleMuPt100 the first file in the directory listing.

## Not done
- No independent recomputation. The key numbers can be recomputed from out/<sample>/<sample>_tkmu.csv and _gen.csv alone.
- Only 2 x 100 events, two single-muon guns. No ZMM, BsToMuMu, TTbar or MinBias. Low pT (2-5 GeV) barrel, where the seeding study started, is not tested.
- No firmware-like (integer, LUT) conversion. No check of the eta1 versus eta2 contribution separately.
- The sigma tables of the matching (TPSLUTs) were tuned with the released stubs. They were not retuned.
- Downstream effects (HLT muon reconstruction seeded by l1tTkMuonsGmt) not rerun.
- No git commit or push (as instructed). STATE.md not updated by me.

## Update 14 Dec 2026, 16:26 to 16:36 PT. Cone dR < 0.025 and the L1 charge [M, NOT CHECKED]
Decisions of A. Yagil, 14 Dec 2026 about 16:24 PT. "Dr<0.025 cone." "add the charge when can".
Made by a sub-agent (Opus 5.5) on cgpu-1, CPU only, one python process at a time. The text above is kept as it was (dR < 0.02).
Here "released L1" is (a) and "fixed L1" is (b).

What changed
- code/dump.py. The charge column is now m.phCharge() = (-1)^hwCharge() (TrackerMuon.h line 62). It was m.charge(), which
  l1t::TrackerMuon never fills (0 for all 1441 and 1538 tk muons). New last column hwCharge (0 or 1). Rerun on the same EDM files
  by code/run_redump.sh (FWLite only, no new CMSSW job). Old csv and dump.log in out/<sample>/earlier/charge0-dr0p02/.
  code/check_redump.py (out/check_redump.txt): every other column is identical, row by row, in tkmu, stubs and gen csv. ALL OK.
- code/analyze.py and code/fake_pairs.py. Named constant DR_CONE = 0.025 for found and for fakes. Old outputs in
  out/<sample>/ana/earlier/dr0p02/ and out/earlier/dr0p02/fake_pairs.txt. Rerun by code/run_reanalyze.sh
  (new out/fake_pairs.txt is SingleMuPt100, out/fake_pairs_SingleMuPt10.txt is SingleMuPt10).
- Plots. Legend "released L1" and "fixed L1", outside the axes. k/n printed in each series' colour for under/overflow and every bin with n < 10.
- Code as it was before this update: code/earlier/charge0-dr0p02/.
- The 5-event pilot (out/pilot5) was not redumped. Its csv still carry charge 0.

Validation of the released rerun is unchanged. Stored = released L1 in every event and column, now including the real charge.

Cone 0.02 to 0.025, side by side: ../2026-12-14-l1-barrel-stub-test-v2/out/compare_dr0p02_dr0p025.md (code/compare_dr.py in v2).
No material change. One truth muon more is found in the SingleMuPt100 barrel, by both released and fixed L1
(released 24/72 to 25/72, 0.35 [0.29, 0.41]; fixed 69/72 to 70/72, 0.97 [0.94, 0.99]). Fakes go down by 1 in SingleMuPt100
(released 381 to 380, fixed 294 to 293, both barrel). SingleMuPt10 is identical in every row. No muon is lost.

Charge (out/<sample>/ana/charge_regions.csv). For each found truth muon, the tk muon nearest in dR inside the cone
(every found muon has exactly one) has the truth charge (-sign of pdgId) in every case.
| sample | released L1 barrel / overlap / endcap / all | fixed L1 barrel / overlap / endcap / all |
|---|---|---|
| SingleMuPt100 | 25/25, 19/19, 69/69, 114/114 | 70/70, 20/20, 69/69, 160/160 |
| SingleMuPt10 | 20/20, 20/20, 91/91, 133/133 | 57/57, 22/22, 91/91, 172/172 |
("all" includes the |eta| >= 2.4 muons, 1 and 2.) No wrong charge. At 100 and 10 GeV this says little about the charge at low pT.
