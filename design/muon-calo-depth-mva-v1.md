# Muon ID from the energy a muon leaves in the calorimeter depths, design note v1

23 Dec 2026, draft for A. Yagil, revised after 18:10 PT after an independent reader. Nothing is built, nothing is run, nothing is decided.
Release CMSSW_20_1_0_pre5, Phase-2 HLT, geometry D128, PU200, CPU only.
The RelVal samples were made with aging 1000 [M, STATE.md 19 and 20 Dec, the rerun reproduces stored quantities]. For the Fall26 samples this is not verified [I].
Labels are [M] measured with its source file, [I] inferred, [P] proposal, [D] his decision on record.
Paths that start with studies/ are in ~/csa28/exchange/muhlt.

Terms used below.
- TOPCLUS is the HGCAL tower clustering of the hgcal thread. Its towers are made by the module hltHgcalRecHitTowers.
- The tower rho is the pileup density from those towers, module hltHgcalTowerRho.
- TICLGeom is the release table of HGCAL cell positions that the towers are built from.
- The cell threshold is the energy cut on single HGCAL hits before they enter a tower (parameter ecut, the same as for the release layer clusters).
- Aging 1000 is the detector ageing scenario the samples were simulated with.
- The B1 study is our barrel calorimeter isolation scan of 23 Dec (studies/iso/2026-12-22-calo-iso-design). Its jobs ran our menu only and kept every collection our modules make, 4.3 MB per event.
- V7 is the version of our module MuhltGlobalFit that fills the muon's calorimeter energies and caloCompatibility.
- The IsoMu24 isolation step means muons that passed every filter of our IsoMu24 path before the isolation filter.

## 0. His words, the question and the bottom line
His words, 23 Dec 17:53-17:58 PT.
"the muon has a few things", "energy it deposits in flight", "we can count EM1 and EM2 as well as had 1 (separately) along the muon trajectory and maybe use fir muon ID", "can even try to put these into a small MVA".
The MVA is tuned on guns and tested on real prompt muons.

Earlier words of his that this note must respect.
- 15 Dec about 13:24 PT, "we can add calorimeter depos (ecal/hcal) from towers intersected..", and about 13:26, "no HGCal clusters." [D, STATE-history.md line 174]. Those words were about isolation.
- 17 Dec, read 17:04 PT, "ID: a small BDT for prompt muons, isolation not among its inputs so ID and isolation stay two outputs and the path decides. Prompt (W, Z, DY) against non-prompt (b, c decays, fakes), trained on even, tested on odd. Small statistics are enough." [D, STATE-history.md line 87, study studies/id/2026-12-17-bdt].
- 23 Dec about 12:0x PT, "track only for now, revisit calo later" [D, STATE.md]. Calorimeter isolation is parked.

How this idea relates to the 17 Dec ID BDT.
- The 17 Dec BDT is the muon ID of the design. Its inputs are track and segment quantities, and isolation is kept out of it.
- The depth energies are a candidate new input family for that ID, or a second ID output beside it. Which of the two is his choice. It is choice C0 in section 6, "what the crossed-tower energy is".
- The energy in the crossed tower is the muon's own deposit plus whatever else falls in that tower. In a jet the second part is isolation-like.
- So his 17 Dec rule is at stake. Whether the crossed-tower energy counts as ID, or as isolation, is his choice (C0). Gate G2 of section 4 is the step that shows the distributions per class. Its data show how much of the fake rejection comes from jet energy.

Question. Does the energy in the calorimeter cells a muon crosses, kept per depth, reject fake muons at equal prompt efficiency?
Claim we want to be able to make. "At X % prompt efficiency the depth variables remove Y % of fakes of origin Z."
What would change a decision. A clear gain over the simple cut justifies the BDT. A gain for one origin only says where to use it. No gain closes the item.
Populations served. W and Z muons above 24 GeV first, as his words on real prompt muons say. Low-pT muons (BsToMuMu, Upsilon, the dimuon paths) second, where fakes are many and the track bends most [P, my addition]. Muons above 200 GeV third, where radiative losses grow [P, my addition].

Weak spots known before any run.
- Above 24 GeV the muon-enriched QCD gives fake muons in hundreds (614 in the endcap in the 33 files run on 21 Dec, section 5). Their split into b, c, decays in flight and punch-through is not known for QCD alone.
- The only PU200 muon guns on disk have fixed pT of 10, 100 and 1000 GeV. None covers the W and Z range [M, directory listing].
- This item runs beside the default-menu test and takes no threads from it. Every step with jobs waits for his go.

## 1. Variables per muon [P]
The inner track is propagated in the magnetic field to each depth. A straight line from the vertex is not used.
The bend at the ECAL radius is about 0.74 / pT rad, which is 0.03 at 24 GeV and 0.15 at 5 GeV [I, studies/iso/2026-12-22-calo-iso-design/NOTE.md].
In the barrel the tool is the release TrackDetectorAssociator, which MuhltGlobalFit already uses. In the endcap it is a propagation to a z plane.

Endcap.
- The input is the TOPCLUS towers. This follows his 15 Dec words on towers and on no HGCAL clusters.
  - The TOPCLUS clusters start from a seed of 0.5 GeV ET [M, topclusClusters_cff.py]. A muon deposit may stay below it [I, not measured]. Using towers is my proposal and his choice (C8).
- The tower grid [M, /ceph/users/yagil/shared/topclus/v3-61e32d021dd/src/DataFormats/HGCalReco/interface/HGCalTowerGrid.h].
  - The towers point to (0, 0, 0) and cover |eta| 1.305 to 3.045 on each side.
  - EM towers are 100 x 360 with size 0.0174 x 0.01745. Hadronic towers are 20 x 72 with size 0.087 x 0.0873. One hadronic tower covers 5 x 5 EM towers.
  - There is one row per (section, side, depth, ieta, iphi). The functions bin() and row() give the row from a direction.
  - Each row holds the energy, the energy-weighted position sums, the hit counts and the time sums [M, HGCalTowerSoA.h].
- The depths [M, topclusClusters_cff.py]. EM1 is CE-E layers 1-10. EM2 is CE-E from layer 11. HAD1 is CE-H layers 1-7. HAD2 is CE-H from layer 8.
- For each depth the track is propagated to the z of the middle of that depth.
  - The crossed tower is the one whose bin holds the direction of that point seen from (0, 0, 0). The cells were assigned to towers that way, so this is geometry.
  - The header can also re-point a tower to (0, 0, z0) for its ET. Whether the stored ET uses the muon's z0 is his choice (C10).
  - The z of each depth's middle is not known to me. The cluster producer uses 326 cm for EM and 400.458 cm for hadronic cells [M].
- Four values are stored. They are the EM1 and EM2 energy in the crossed EM tower, and the HAD1 and HAD2 energy in the crossed hadronic tower.
- An option with neighbours adds two values, EM1 and EM2 summed over the 3 x 3 EM towers around the crossed one. It covers a propagation error and a track that crosses a tower edge inside the depth.
- A 3 x 3 sum of hadronic towers is left out on purpose. It would be 0.26 wide, which is an isolation cone. It is listed in C8 so he can put it back.
- A pileup term per depth is stored beside the energies, and nothing is subtracted. It is the depth rho of hltHgcalTowerRho in the muon's |eta| band, times the tower area, times the number of towers summed.
  - Rho is in GeV of ET per unit eta-phi area, in 7 bands from 1.5 to 2.9 [M, v3 README].
  - A muon between 1.305 and 1.5 has a tower and no rho band. It gets a pileup term of 0 and a flag.
  - One EM tower is small. Most single towers should hold no pileup energy and a few should hold a lot [I]. Rho gives the mean only. Gate G2 shows whether the term is of any use per tower.
- The number of hits in each crossed tower depth is also stored. It is already in the tower table.

Barrel.
- ECAL. The energy in the crossed crystal(s) and the 3 x 3 sum. V7 already fills these in the muon's calEnergy (em, emS9) [D 23 Dec 07:59 and 09:00, studies/menu/2026-12-23-pf-iso/PLAN_calocompat.md].
- HCAL. The energy in the crossed HB tower, per depth. calEnergy has only the depth sum (had, hadS9) and HO. The per-depth values should come from the crossed HCAL rechits of the same association [I, to confirm in TrackDetMatchInfo.h].
- Pileup term. Open. One candidate is hltFixedGridRhoFastjetAll times the cell area. It is untested, and the pileup-corrected barrel calorimeter sum is parked by his 23 Dec words. No barrel pileup term is proposed for G1.

Regions. The tower grid starts at 1.305. All our endcap counts so far use |eta| >= 1.5. HB ends at 1.40 and EB at 1.479, and the release compatibility returns a fixed value at 1.35-1.52 [M, STATE.md 23 Dec 09:00]. The region edges are his choice (C9).

Where the values are stored. They go in or next to the muon object, beside caloCompatibility, with no cut. reco::Muon has no slot for four HGCAL depths, so the form is a choice (C2).
The release today. For a Phase-2 muon at |eta| >= 1.52 caloCompatibility is the constant 0.5 [M, PLAN_calocompat.md, MuonCaloCompatibility.cc 157]. The endcap has no calorimeter muon ID.

## 2. Classes from the generator [P, his choice C3]
On record.
- Prompt means production radius below 1 cm [D 13 Dec].
- Decays in flight are background [D 14 Dec, "I would NOT add them as signal"].
- "no to more sim hits. seems like punch through is not a big deal" [D 14 Dec 17:30]. A punch-through class of its own reopens this. That is why the first table below does not separate it.

Rule with generator particles only. It is the rule of the B1 study (code/ext_b1.py) with one class added.

| Class | Rule |
|---|---|
| Prompt | Nearest status-1 generator muon above 1 GeV within dR < 0.1, whose mother chain through muons and taus reaches a W or Z. In a gun, the gun muon. |
| b decay | A matched generator muon that is not prompt, with a b hadron among its ancestors. |
| c decay | The same with a c hadron and no b hadron. |
| Light resonance | A matched generator muon whose mother is an eta, rho, omega or phi. The B1 rule would put these under light hadrons. They are a pair of real muons from the collision point, so they get their own row. |
| Light hadron decay | A matched generator muon with light-hadron ancestors only, mother a pion or kaon. This is a decay in flight done by the generator. |
| Hadron, origin not separated | No generator muon within 0.1, a generator charged hadron within dR < 0.05, and |vz - generator vertex z| < 0.1 cm. This holds punch-through and decays in flight done by the detector simulation. Generator particles cannot tell them apart. |
| Pileup | No generator muon within 0.1 and |vz - generator vertex z| > 0.1 cm. Counted as background, shown as its own row. |
| Other | Everything else, shown as a count. |

- All matches use directions at the vertex and the nearest muon.
- Separating punch-through from simulated decays needs the simulated tracks (TrackingParticles), with no sim hits. It needs one small job first. It is option 2 of C3.
- Not known. Whether pion and kaon decays done by the detector simulation appear in the generator particles of the MuEnriched samples.

## 3. Training and test [P]
- His words set the frame. The signal for tuning is muon guns. The test is on prompt Z->mumu and W->munu muons.
- Numbers quoted for gun muons are tuning-sample numbers. Every efficiency that is reported comes from Z and W muons.
- Fakes come from QCD, by class, compared with the signal at equal kinematics. This can be done by weights or by bins in pT and |eta| (C5).
- Cuts and the BDT see even events only. Every quoted number comes from odd events. The guns are used whole for tuning.

What differs between signal and fakes besides the label.
- Gun muons are alone in the event. QCD fakes sit in jets, so their crossed towers also hold jet energy. See C0.
- The guns have fixed pT of 10, 100 and 1000 GeV. Z and W muons are at 25-60 GeV.
- The deposit should rise with momentum [I, energy loss of muons, not measured here]. In the endcap p = pT cosh(eta), so a 100 GeV pT muon at eta 2 has p = 376 GeV. Leaving pT out of the BDT does not remove this difference.
- So no training option is recommended before gate G2. G2 compares the per-depth shapes of gun 10, gun 100 and Z/W muons, against p and against pT.
  - If the shapes agree, guns can train the BDT and pT is left out as an input, since a fixed-pT signal would let the BDT learn the gun values.
  - If the shapes differ, the only option that works with samples on disk is to train on the even half of Z and W (C4 option 3). That departs from his words and needs his word.
- QCD MuEnriched was made with 20_0_0_patch2 and the RelVal samples with pre5 [M, STATE.md 22 Dec, the master's decision MD-1]. STATE.md records that the geometry check passed (out/geocheck_qcd_fall26.txt of the depth-isolation study).
- The MuEnriched filter asks for a generator muon. It lowers the share of the hadron class.

Pileup check. The same variables on DYToLL M-50 with PU140 and PU200, prompt muons, medians and 90 % points with errors, as in out/ana_pu.txt of the depth-isolation study.

## 4. Gates G1 to G4, each shown to him before the next
- G1. Store the variables, with no cut. The check is a Python recomputation from the stored towers on about 20 events, equal to the module muon by muon.
- G2. Distributions per class and region, with underflow and overflow bins and counts.
  - Gun 10 and gun 100 against Z and W, against p and pT.
  - The fraction of muons with zero energy per depth.
  - Fakes in jets against isolated fakes, to answer C0.
- G3. A simple cut, set on even events to a target prompt efficiency. The target is his (C7).
  - The form is his too (C11). One window on EM1 + EM2 and one on HAD1 + HAD2, or one window per depth. With four windows the way the efficiency loss is shared among them must be stated. My proposal is an equal loss per window.
- G4. A small BDT. His outline gives the inputs EM1, EM2, HAD1, HAD2, pT and eta. pT enters only if the training signal has a continuous pT spectrum (section 3).
  - More inputs (3 x 3 sums, pileup terms, hit counts) enter one at a time.
  - An input is kept only if the paired change of the odd-event fake rate is outside the 95 % band of a paired bootstrap. Three inputs are tried, so a 68 % band would pass one by chance too often [P].
- How G4 is judged. The fake rate per class, at equal prompt efficiency, on odd events, on the same muons and the same pT and eta range.
  - G4 against the simple cut G3.
  - G4 against today's menu isolation, track R03 sum / pT < 0.1 [D 23 Dec 11:51 and 12:05].
  - The release IsoMu24 isolation (ECAL 0.41, HCAL 0.40, HGCAL 4.70, track 0.07, as listed in studies/iso/2026-12-22-calo-iso-design/NOTE.md, source not verified by me in the release configuration) as the release column [D 15 Dec, "compare always w release #s"].
  - If he rules that the variables are ID (C0), also the fakes left after the menu isolation, with and without the depth ID, since his 17 Dec rule lets the path use both.
- No number is called a gain until the paired difference on the same odd muons is outside its 95 % band.
- A result he will rely on gets a blind recomputation from the saved per-muon table, on his word.

## 5. Samples, statistics, cost
RelVal samples on local disk, under /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/<sample>/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1.

| Sample | Files [M, listing] | Events | Use here |
|---|---|---|---|
| RelValSingleMuPt10 | 5 | about 500 [I, 100 in one file, STATE-history.md 13 Dec] | gun |
| RelValSingleMuPt100 | 5 | about 500 [I] | gun |
| RelValSingleMuPt1000 | 5 | about 500 [I] | gun, radiative losses |
| RelValZMM_14 | 15 | 1288 [M, studies/menu/2026-12-20-v1/out/check2.txt] | prompt test |
| RelValWToMuNu_14TeV | 10 | 1000 [M, check2.txt] | prompt test |
| RelValTTbar_14TeV | 30 | 3000 [M, check2.txt] | b decays, W muons |
| RelValMinBias_14TeV | 55 | 5500 [M, check2.txt] | pileup muons |
| RelValSinglePiFlatPt0p7To10 | 20 | not known | hadron class below 10 GeV |
| RelValBsToMuMu_14TeV | 45 | not known | low-pT muons from b [P] |
| RelValUpsilon1SToMuMu_14, RelValEtaBToJpsiJpsi_14TeV | 10, 10 | not known | low-pT prompt muons [P] |
| RelValZpToMM_m6000_14TeV | 5 | not known | muons above 200 GeV [P] |

- The guns have 2 muons per event (200 in 100 events [M, STATE-history.md 13 Dec]). So there are about 1000 muons per pT point [I].
- 444 SingleMuPt10 endcap muons are recorded [M, STATE-history.md line 235, the endcap edges and the files used were not re-read].
- Our own flat gun, /ceph/users/yagil/muhlt/prompt-gun-2to40, has no pileup (mixNoPU in gs_cfg.py and digi_cfg.py [M]). Its event count is not known to me. It does not serve for PU200 distributions.

Fall26 samples on local disk, /ceph/users/yagil/samples/mc/Phase2Fall26DIGI [M, listing, 28 files].
- QCD EMEnriched PU200, pT bins from 20-30 to 170-300, 18 files. Electron and photon guns, 10 files. Who copied them is not known to me, and I opened none.
- They are QCD without a muon filter. They could serve the hadron class. Their event counts and muon yield are not known.

Read over xrootd from FNAL in every earlier job, with no local copy found [M, studies/menu/2026-12-20-v1/code/jobs-fix-variants-fakes.txt, /ceph/users/yagil/muhlt/menu-v1/depthiso-l8-pu-chunks/workers.txt].
- QCD_Pt-50to80, 80to120, 120to170 MuEnrichedPt5, Phase2Fall26DIGI PU200 v1-v2. They have 61, 40, 61 files with 68987, 38737, 57973 events [M, STATE.md 21 Dec].
- DYToLL_M-50 Phase2Fall26DIGI, PU140 (v1-v1) and PU200. 5 files of each were used, with 608 and 585 prompt endcap muons [M, STATE.md, out/ana_pu.txt].
- Whether xrootd reads count as "on disk" is his choice (C1). Without them there is no muon-enriched QCD.

Existing outputs that may save jobs.
- /ceph/users/yagil/muhlt/b1-5815a3c holds the 42 outputs of the B1 study, 26 GB [M, listing]. They are 15 ZMM, 10 W, 5 TTbar and 12 QCD MuEnriched jobs of 300 events [M, inputs.txt, PLAN_B1_v3.md].
- These outputs hold hltHgcalRecHitTowers [M, STATE.md 23 Dec 07:27]. So the endcap variables of G1 and G2 could be prototyped in Python from them with no new HLT job.
- Not known. Whether the tower table is readable in Python, and whether the barrel ECAL and HCAL rechits are in these files. One read of one file establishes both.
- The outputs of the depth-isolation runs keep TOPCLUS clusters only [I, run options]. They cannot give the tower variables.

Counts on hand, muons above 24 GeV, endcap meaning 1.5 to 2.4.
- Prompt endcap muons in ZMM + W, all 25 files. 1377, with 686 even and 691 odd [M, STATE.md 21 Dec, out/tune_both.txt]. The 1475 of 20 Dec includes 99 from TTbar.
- Prompt muons at the IsoMu24 isolation step in the B1 study. Barrel 1349, endcap 669 [M, studies/iso/2026-12-22-calo-iso-design/out/b1_scan_5815a3c.md].
- QCD MuEnriched, 33 files, 33764 events, endcap. 623 muons, of which 614 hadron-decay, 2 prompt and 7 with no generator muon [M, studies/iso/2026-12-20-hgcal-depth-iso/out/qcd_counts.txt, my sum of its 33 rows].
- Class mix of the background muons at the IsoMu24 isolation step, odd events, B1 study [M, b1_scan_5815a3c.md]. It is the sum over all B1 samples, TTbar, W and ZMM included (ana_b1.py lines 52-54). So it is not the QCD mix.
  - Barrel, 87 muons. b 66, c 19, light 2, hadron 0, pileup 0.
  - Endcap, 22 muons. b 16, c 5, light 0, hadron 1, pileup 0.
  - The QCD-only mix is not known. It comes from the B1 per-muon table by selecting the rows with sample qcd50 or qcd80 and counting by class. That is a read of a saved table, with no job.

Events needed per class [P, binomial errors].
- G2. 300 per class and region show shapes and medians. A 1 % tail needs about 1000 (10 +- 3 events).
- G3. A 99 % point needs about 700 prompt muons in each half for +- 0.4 %. 275 was too few on 20 Dec [M, STATE.md]. A 97 % point needs about 300 for +- 1 %.
- G3 and G4, fakes. 300 per class in the odd half give +- 2.6 % on a 30 % pass rate. The paired comparison on the same muons is tighter.
- G4, training. About 1000 per class [P, rule of thumb]. His 17 Dec words say small statistics are enough for the ID BDT.

What the samples give [I].
- Prompt test. Enough in the barrel. The endcap has about 690 per half, enough for 97-98 % points and marginal for 99 %.
- Guns. About 1000 muons per pT point. Enough for G2 and G3, thin for G4.
- QCD endcap fakes. All 162 files would give about 3000 (614 x 162 / 33).
- Split of those by class. Not known for QCD alone, since the B1 mix includes TTbar. In that mixed sample b is about three quarters (16 of 22 endcap, 66 of 87 barrel) and c about a fifth (5 of 22, 19 of 87).
- The rare classes in the mixed B1 sample. Light 2 of 87 in the barrel and 0 of 22 in the endcap. Hadron 0 of 87 in the barrel and 1 of 22 in the endcap. In the 33 QCD files 7 of 623 endcap muons have no generator muon. That points to tens in all 162 files, known to a factor 2 to 3 at best. They will be shown as counts.
- These rare classes may reach 300 only at lower pT or in QCD without a muon filter. The pT floor is his choice (C6).

Cost [I, from recorded timings].
- Time per event. 3.6 s for the release menu on ZMM on 20 Dec [M, STATE.md 20 Dec 12:40]. The B1 jobs, our menu with every collection kept, took about 5.6 s per event wall [I, estimated from folder and file times, startup included, of b1-5815a3c, zmm_005e14a0 84 events 07:25 to 07:33, qcd50_0326ba84 300 events 07:24 to 07:52]. The table uses 5.6 s.
- Other recorded timings. About 3.3 h per QCD MuEnriched file with 8 muon variants side by side [M, STATE.md line 263, 21 Dec 17:02]. About 15 min per QCD flat file of about 1100 events [M, STATE.md 20 Dec].
- Memory. About 5 GB per job [M, PLAN_B1_v3.md line 95].
- Output. His words 23 Dec, "keeo all colelctions is true always" [D, STATE.md]. That is 4.3 MB per event [M, STATE.md 23 Dec 07:27].
- Limits in force. All our jobs on cgpu-1 together use at most 32 threads [D 22 Dec 09:55, STATE.md] and 120 GB. Going past 60 GB while another thread runs needs his word. So 12 jobs at once is the safe number, and 24 the most.

| Step | Events | CPU hours | Jobs | Output |
|---|---|---|---|---|
| Guns, 15 files | about 1500 | 2.3 | 15 | 6.5 GB |
| ZMM + W, 25 files (none if the B1 outputs serve) | 2288 | 3.6 | 25 | 10 GB |
| TTbar, 30 files | 3000 | 4.7 | 30 | 13 GB |
| Pion gun, 20 files | not known | not known | 20 | not known |
| QCD MuEnriched, the 33 files used before | 33.8k | 53 | 33 | 145 GB |
| QCD MuEnriched, all 162 files | 165.7k | 258 | 162 | 710 GB |
| DY PU140 and PU200, 5 files each, 1000 events each | 10k | 16, xrootd reads were slow | 10 | 43 GB |

- The smallest first step is G1 and a first G2 from the 15 gun jobs plus the existing B1 outputs. That is 2.3 CPU hours, 6.5 GB, and about 20 minutes with 12 jobs at once (two waves of about 9 minutes each).
- The B1 outputs hold 3600 QCD events. The 244 background muons at the IsoMu24 isolation step (188 barrel, 56 endcap [M, b1_scan_5815a3c.md]) are from all B1 samples, TTbar included. The QCD part is not known until the per-muon table is split by sample. This is a first look by region only.
- 300 endcap fakes above 24 GeV need about 16.5k QCD events, 26 CPU hours and 71 GB. Whether the output of large QCD runs may be reduced is his choice (C12).
- Every submission above 10 jobs needs his go in his words.

## 6. Choices for A. Yagil
Options are numbered 1, 2, 3 in each choice.
- C0. What the crossed-tower energy is. (1) ID, an input family of the 17 Dec ID BDT or a second ID output, and the jet energy in the tower is accepted. (2) Isolation, kept out of the ID, parked with the calorimeter isolation. (3) Decide after G2 shows how much rejection comes from jets. Recommendation 3.
- C1. QCD MuEnriched and DY PU140 are read over xrootd. (1) Allow xrootd reads of existing datasets, as in all QCD jobs so far. (2) Local disk only, which leaves TTbar, MinBias, the pion gun and the local QCD EMEnriched files. Recommendation 1.
- C2. Where the endcap values live. (1) Maps keyed to the muon, as MuhltHgcalDepthIso does, with no data-format change. (2) Also EM1 + EM2 and HAD1 + HAD2 in calEnergy em and had of the muon. (3) New fields in the muon data format, an upstream change. Recommendation 1 for G1 to G3. PF reads calEnergy, so 2 needs a PF check first.
- C3. Classes. His 14 Dec 17:30 words, "no to more sim hits. seems like punch through is not a big deal", come first. (1) Generator particles only, with the row "hadron, origin not separated". (2) Add simulated tracks, with no sim hits, to split punch-through from simulated decays. This reopens his 14 Dec words and costs one small job. Recommendation 1, and 2 only if G2 shows the hadron row matters.
- C4. Training signal for G4. (1) Guns 10 and 100 GeV, pT left out. (2) The same guns with pT in and background in pT windows around 10 and 100 GeV. (3) The even half of Z and W, guns as a cross-check. (4) A new flat-pT PU200 gun, a new production. No recommendation before G2. If the gun and Z/W shapes differ, 3 is the only option on disk.
- C5. Equal kinematics for fakes. (1) Weights in reconstructed pT and |eta| to the Z and W spectrum. (2) Weights in generator pT where a generator muon exists. (3) No weights, results in bins of pT and |eta|. Recommendation 3 for G2 and G3, since it adds no assumption, and 1 for the one-number comparison of G4.
- C6. pT floor. (1) Above 24 GeV, as IsoMu24. (2) Above 10 GeV, his medium-pT edge. (3) From 5 GeV for the rare classes only. Recommendation 1 for the headline and 3 as a separate table.
- C7. Target prompt efficiency. (1) 97 %. (2) 98 %. (3) 99 %. Recommendation 2, with the other two shown. The endcap 99 % point is marginal in statistics.
- C8. Endcap input and cells. (1) Towers, crossed tower only. (2) Towers, crossed tower and the 3 x 3 EM sum, both stored. (3) As 2 plus a 3 x 3 hadronic sum. (4) TOPCLUS clusters matched to the track. Recommendation 2 stored and 1 used first.
- C9. Regions. (1) Barrel below 1.3, transition 1.3 to 1.5, endcap 1.5 to 2.4, which keeps all earlier endcap counts comparable. The transition flag then uses the edges 1.3 and 1.5. (2) Endcap from the grid edge 1.305. (3) Transition flag with the edges 1.35 and 1.52, where the release compatibility returns its fixed value. Recommendation 1.
- C10. Tower ET. (1) Energy and ET seen from (0, 0, 0). (2) ET re-pointed to the muon's z0, as the header allows. Recommendation 1 for G1, since the deposit is compared in energy.
- C11. Form of the simple cut. (1) Two windows, EM1 + EM2 and HAD1 + HAD2. (2) Four windows with equal loss per window. Recommendation 1 first.
- C12. Output of large QCD runs. (1) Keep every collection, as his 23 Dec words say, 145 GB for 33 files. (2) An exception for this study, keeping the towers and what the per-muon table needs. Recommendation 2 for any run above the first step, on his word only.
- C13. First step. (1) Python prototype of the endcap variables on the B1 outputs, with no new jobs, if the towers are readable. (2) Straight to the producer and 15 gun jobs. Recommendation 1.
- C14. Barrel HCAL per depth. (1) The depth sum already in calEnergy. (2) Per-depth values from the crossed rechits. Recommendation 1 for G1 and G2.
- C15. Pileup term. (1) Endcap rho x area stored beside the raw values, nothing subtracted, no barrel term. (2) Subtract. (3) Leave it out. Recommendation 1.
- C16. Muons with mother 13 within 1 cm in TTbar. (1) Prompt only through W or Z, the B1 rule. (2) Also mother 13 within 1 cm, his 17 Dec 18:54 answer for isolation [STATE.md open item 9]. Recommendation 2, since it is his own earlier answer. TTbar serves here for b decays only, so the effect is small.

## Not known, and what would establish it
- The z of the middle of each TOPCLUS depth. Read the TICLGeom layer tables in a job, or ask hgcal through the master.
- Whether a muon's hits pass the cell threshold with aging 1000. G2 on the gun, the fraction of muons with zero energy per depth.
- Whether the deposit shapes of 10 GeV, 100 GeV and Z/W muons agree. G2.
- Whether the tower table and the barrel rechits can be read in Python from the B1 outputs. One read of one file.
- Events per file of the gun samples beyond the one file counted, and of the pion gun, BsToMuMu, Upsilon, EtaB and ZpToMM. One count per sample.
- Event count of our no-pileup gun prompt-gun-2to40. Its logs.
- Owner, event counts and muon yield of the local QCD EMEnriched files. Ask the master for the owner. One job gives the yield.
- Whether the Fall26 samples were made with aging 1000. Their dataset configuration in DAS.
- Whether simulated pion and kaon decays are in the generator particles of the MuEnriched samples. One job reading TrackingParticles.
- Whether a PU140 gun or a flat-pT PU200 gun exists in DAS. A DAS query, on his word since it leads to a copy.
- The per-depth HCAL values from the crossed rechits. Read TrackDetMatchInfo.h in the release area.
- The CPU of the new values per muon. The TimeReport of one job with and one without, on the same events.
- Whether a local copy of any QCD MuEnriched or DY file exists outside /ceph/users/yagil/samples. I searched that folder only.
