# Independent check of three L1 SA muon lists (A, B, C), 13 Dec 2026

Made by a fresh checker agent from the written definitions only. It did not read the analysis code, study outputs, STATE.md or decks. It read the producer MuhltProbeNtuple.cc to learn the branches, and probe_cfg.py only for the producer cut values tpPtMin, trkPtMinOTS and muPreselDEta.

## Inputs
- A: l1sa_* in /ceph/users/yagil/muhlt/probe-v9/<sample>-*/probe.root (tree probe/t)
- B: l1sb_* in the same probe-v9 files
- C: l1sb_* in /ceph/users/yagil/muhlt/probe-v10/<sample>-*/probe.root
- Samples: singlemupt10 (500 events), singlemupt100 (500), zmm (435), ttbar (200), bstomumu (586). Two folders per sample, validation folders not used.
- Run, lumi and event numbers of v9 and v10 agree exactly in set and order for every sample. tp_pt and tp_eta agree event by event (0 mismatches).

## Definitions as read
- Truth muons: every tp_* entry. The producer only writes TrackingParticles with |pdgId| 13 from the signal interaction (bx 0, event 0) with pT > 0.5 GeV. There is no pdg branch, so the |pdg| 13 requirement is fulfilled by construction. Cuts: tp_pt > 2, production radius sqrt(tp_vx^2 + tp_vy^2) < 1 cm (transverse radius), |tp_eta| < 2.4.
- Region by |tp_eta|: barrel < 0.83, overlap 0.83 to < 1.24, endcap 1.24 to < 2.4.
- SA muon: an entry with pt > 0, prompt and displaced entries (kind 0 and 1) together, as the list holds them.
- Track finder from tf (l1t::tftype): 0 bmtf, 1 and 2 omtf, 3 and 4 emtf. omtf_neg and omtf_pos count as one finder, also for duplicates.
- R1 dR: deta = SA eta - tp_eta, dphi = SA phi - phi at the station (wrapped to -pi..pi). Station positions are tp_dt1_*, tp_dt2_*, tp_csc1_*, tp_csc2_* (mean of the muon's own sim hits, -999 when no hit). bmtf uses dt1, else dt2. emtf uses csc2. omtf takes the smallest dR over the stations that exist. An SA with no usable station for a truth muon cannot match it.
- "R1-matched" means dR < 0.1 to the truth muon. The R1 SA of a truth muon is the nearest one. An SA may be the nearest for two truth muons (not prevented).
- Truth-matched track: general tracks with trk_tp == truth index and trk_pt > 2 (trk_tp is the reco-to-sim best TrackingParticle). If several, any of them may pass the window. In practice no truth muon had more than one, and tp_trk (sim-to-reco best) agrees with this choice for all 3548 selected truth muons.
- Window test: |SA eta - trk_eta| < W_eta and |dphi(SA phi, track phi on the surface)| < 0.08. Surface phi is trk_mb1_phi for bmtf and trk_me2_phi for omtf and emtf (ME2 plane on the side of the track eta). -999 (not propagated) fails. W_eta 0.5 bmtf, 0.1 omtf and emtf.
- Found under R1: R1 SA exists and a truth-matched track passes the window with it. Found under R2: any SA of the list (any finder, no dR rule) has a truth-matched track inside its window.
- Efficiency denominator: truth muons with a truth-matched track. 68% Clopper-Pearson.
- Unmatched SA per event: SA with dR >= 0.1 (or no station) to every tp_* entry of the event, with no cut on the truth muon (but tp_* only holds signal muons with pT > 0.5 GeV, so SA from pileup muons count as unmatched). Divided by all events of the sample.
- Duplicate: a selected truth muon with R1-matched (dR < 0.1) SA from two or more different finders.
- Item 5: an SA of B is removed when no SA of C in the same event has exactly the same float32 eta, phi and pt (one-to-one matching). "R1-matched" there is given two ways: dR < 0.1 to any tp_* entry, and to a selected truth muon. "Duplicate" there means the SA is R1-matched to a truth muon that is a duplicate in B.

## Commands
```
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval `scramv1 runtime -sh` && cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
nice -n 15 python3 check_lists.py > run.log 2>&1
```
python3 of CMSSW_20_1_0_pre5 (uproot 5.7.7, awkward 2.14.0, scipy 1.18.1). Run time about 40 s, one process.
run-first-crashed.log is the first run, which stopped at a print bug after the main table (identical to the final one).

## Files
- check_lists.py: the code
- table.csv: every number (per sample, list, region; paired counts; removed SA summary)
- per_muon.csv: one row per selected truth muon per list
- removed_sa.csv: one row per SA of B absent in C
- run.log: output of the final run

## Results
See run.log (copied below).

```
== singlemupt10: v9 files ['/ceph/users/yagil/muhlt/probe-v9/singlemupt10-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v9/singlemupt10-pre5-pu200-d128-f4to5/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/singlemupt10-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v10/singlemupt10-pre5-pu200-d128-f4to5/probe.root']
   events v9 500 v10 500 unique v9 500 unique v10 500 same set True same order True
   events used 500 (truth mismatch v9/v10: 0)
== singlemupt100: v9 files ['/ceph/users/yagil/muhlt/probe-v9/singlemupt100-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v9/singlemupt100-pre5-pu200-d128-f4to5/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/singlemupt100-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v10/singlemupt100-pre5-pu200-d128-f4to5/probe.root']
   events v9 500 v10 500 unique v9 500 unique v10 500 same set True same order True
   events used 500 (truth mismatch v9/v10: 0)
== zmm: v9 files ['/ceph/users/yagil/muhlt/probe-v9/zmm-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v9/zmm-pre5-pu200-d128-f4to5/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/zmm-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v10/zmm-pre5-pu200-d128-f4to5/probe.root']
   events v9 435 v10 435 unique v9 435 unique v10 435 same set True same order True
   events used 435 (truth mismatch v9/v10: 0)
== ttbar: v9 files ['/ceph/users/yagil/muhlt/probe-v9/ttbar-pre5-pu200-d128-f2/probe.root', '/ceph/users/yagil/muhlt/probe-v9/ttbar-pre5-pu200-d128-f3/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/ttbar-pre5-pu200-d128-f2/probe.root', '/ceph/users/yagil/muhlt/probe-v10/ttbar-pre5-pu200-d128-f3/probe.root']
   events v9 200 v10 200 unique v9 200 unique v10 200 same set True same order True
   events used 200 (truth mismatch v9/v10: 0)
== bstomumu: v9 files ['/ceph/users/yagil/muhlt/probe-v9/bstomumu-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v9/bstomumu-pre5-pu200-d128-f4to5/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/bstomumu-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v10/bstomumu-pre5-pu200-d128-f4to5/probe.root']
   events v9 586 v10 586 unique v9 586 unique v10 586 same set True same order True
   events used 586 (truth mismatch v9/v10: 0)

sample,list,region,n_truth,n_with_trk,n_r1sa,found_r1,eff_r1[lo,hi],found_r2,eff_r2[lo,hi],n_dup,unmatched/ev
singlemupt10,A,barrel,284,282,258,256,0.9078[0.8873,0.9251],264,0.9362[0.9182,0.9507],0,0.4260 (213/500)
singlemupt10,A,overlap,134,134,101,101,0.7537[0.7111,0.7923],102,0.7612[0.7188,0.7993],8,0.4260 (213/500)
singlemupt10,A,endcap,444,443,289,288,0.6501[0.6261,0.6734],299,0.6749[0.6513,0.6978],42,0.4260 (213/500)
singlemupt10,B,barrel,284,282,259,257,0.9113[0.8911,0.9284],265,0.9397[0.9221,0.9539],14,0.5400 (270/500)
singlemupt10,B,overlap,134,134,130,130,0.9701[0.9473,0.9843],130,0.9701[0.9473,0.9843],15,0.5400 (270/500)
singlemupt10,B,endcap,444,443,406,405,0.9142[0.8989,0.9276],424,0.9571[0.9452,0.9667],10,0.5400 (270/500)
singlemupt10,C,barrel,284,282,259,257,0.9113[0.8911,0.9284],265,0.9397[0.9221,0.9539],0,0.3940 (197/500)
singlemupt10,C,overlap,134,134,130,130,0.9701[0.9473,0.9843],130,0.9701[0.9473,0.9843],4,0.3940 (197/500)
singlemupt10,C,endcap,444,443,406,405,0.9142[0.8989,0.9276],424,0.9571[0.9452,0.9667],10,0.3940 (197/500)
singlemupt100,A,barrel,346,346,312,311,0.8988[0.8800,0.9152],334,0.9653[0.9525,0.9751],0,0.6600 (330/500)
singlemupt100,A,overlap,144,144,96,96,0.6667[0.6230,0.7078],99,0.6875[0.6444,0.7278],6,0.6600 (330/500)
singlemupt100,A,endcap,340,339,307,306,0.9027[0.8839,0.9189],317,0.9351[0.9189,0.9485],2,0.6600 (330/500)
singlemupt100,B,barrel,346,346,319,318,0.9191[0.9017,0.9338],337,0.9740[0.9624,0.9824],42,0.7860 (393/500)
singlemupt100,B,overlap,144,144,143,143,0.9931[0.9773,0.9988],143,0.9931[0.9773,0.9988],8,0.7860 (393/500)
singlemupt100,B,endcap,340,339,320,319,0.9410[0.9253,0.9538],330,0.9735[0.9616,0.9820],1,0.7860 (393/500)
singlemupt100,C,barrel,346,346,318,317,0.9162[0.8986,0.9311],336,0.9711[0.9591,0.9800],2,0.4680 (234/500)
singlemupt100,C,overlap,144,144,143,143,0.9931[0.9773,0.9988],143,0.9931[0.9773,0.9988],1,0.4680 (234/500)
singlemupt100,C,endcap,340,339,320,319,0.9410[0.9253,0.9538],330,0.9735[0.9616,0.9820],1,0.4680 (234/500)
zmm,A,barrel,238,238,213,213,0.8950[0.8713,0.9150],231,0.9706[0.9552,0.9813],0,0.5839 (254/435)
zmm,A,overlap,129,129,97,97,0.7519[0.7083,0.7914],98,0.7597[0.7163,0.7986],11,0.5839 (254/435)
zmm,A,endcap,278,277,246,245,0.8845[0.8621,0.9039],261,0.9422[0.9247,0.9562],3,0.5839 (254/435)
zmm,B,barrel,238,238,220,220,0.9244[0.9032,0.9415],232,0.9748[0.9601,0.9847],19,0.7149 (311/435)
zmm,B,overlap,129,129,128,128,0.9922[0.9747,0.9986],128,0.9922[0.9747,0.9986],11,0.7149 (311/435)
zmm,B,endcap,278,277,258,257,0.9278[0.9088,0.9434],274,0.9892[0.9788,0.9950],0,0.7149 (311/435)
zmm,C,barrel,238,238,218,218,0.9160[0.8940,0.9340],230,0.9664[0.9503,0.9779],0,0.4483 (195/435)
zmm,C,overlap,129,129,128,128,0.9922[0.9747,0.9986],128,0.9922[0.9747,0.9986],3,0.4483 (195/435)
zmm,C,endcap,278,277,258,257,0.9278[0.9088,0.9434],274,0.9892[0.9788,0.9950],0,0.4483 (195/435)
ttbar,A,barrel,66,66,53,53,0.8030[0.7419,0.8537],57,0.8636[0.8079,0.9066],0,0.2500 (50/200)
ttbar,A,overlap,25,25,13,13,0.5200[0.4025,0.6357],13,0.5200[0.4025,0.6357],1,0.2500 (50/200)
ttbar,A,endcap,34,34,26,26,0.7647[0.6698,0.8414],27,0.7941[0.7014,0.8665],2,0.2500 (50/200)
ttbar,B,barrel,66,66,54,54,0.8182[0.7582,0.8672],58,0.8788[0.8247,0.9194],2,0.3750 (75/200)
ttbar,B,overlap,25,25,19,19,0.7600[0.6448,0.8504],19,0.7600[0.6448,0.8504],3,0.3750 (75/200)
ttbar,B,endcap,34,34,28,28,0.8235[0.7335,0.8909],30,0.8824[0.7995,0.9376],0,0.3750 (75/200)
ttbar,C,barrel,66,66,54,54,0.8182[0.7582,0.8672],58,0.8788[0.8247,0.9194],0,0.3250 (65/200)
ttbar,C,overlap,25,25,19,19,0.7600[0.6448,0.8504],19,0.7600[0.6448,0.8504],0,0.3250 (65/200)
ttbar,C,endcap,34,34,28,28,0.8235[0.7335,0.8909],30,0.8824[0.7995,0.9376],0,0.3250 (65/200)
bstomumu,A,barrel,404,403,167,164,0.4069[0.3816,0.4327],203,0.5037[0.4777,0.5297],0,0.4573 (268/586)
bstomumu,A,overlap,203,202,87,82,0.4059[0.3697,0.4432],84,0.4158[0.3794,0.4531],0,0.4573 (268/586)
bstomumu,A,endcap,479,477,107,105,0.2201[0.2008,0.2406],107,0.2243[0.2049,0.2449],9,0.4573 (268/586)
bstomumu,B,barrel,404,403,178,168,0.4169[0.3915,0.4427],203,0.5037[0.4777,0.5297],16,0.6945 (407/586)
bstomumu,B,overlap,203,202,107,96,0.4752[0.4381,0.5127],99,0.4901[0.4528,0.5275],12,0.6945 (407/586)
bstomumu,B,endcap,479,477,170,168,0.3522[0.3297,0.3753],174,0.3648[0.3421,0.3880],11,0.6945 (407/586)
bstomumu,C,barrel,404,403,172,160,0.3970[0.3718,0.4227],190,0.4715[0.4456,0.4975],0,0.5666 (332/586)
bstomumu,C,overlap,203,202,105,94,0.4653[0.4283,0.5028],96,0.4752[0.4381,0.5127],7,0.5666 (332/586)
bstomumu,C,endcap,479,477,170,168,0.3522[0.3297,0.3753],174,0.3648[0.3421,0.3880],11,0.5666 (332/586)

paired: sample,pair,rule,region,first_not_second,second_not_first
singlemupt10,AvsB,r1,barrel,0,1
singlemupt10,AvsB,r1,overlap,0,29
singlemupt10,AvsB,r1,endcap,0,117
singlemupt10,AvsB,r2,barrel,0,1
singlemupt10,AvsB,r2,overlap,0,28
singlemupt10,AvsB,r2,endcap,0,125
singlemupt10,BvsC,r1,barrel,0,0
singlemupt10,BvsC,r1,overlap,0,0
singlemupt10,BvsC,r1,endcap,0,0
singlemupt10,BvsC,r2,barrel,0,0
singlemupt10,BvsC,r2,overlap,0,0
singlemupt10,BvsC,r2,endcap,0,0
singlemupt100,AvsB,r1,barrel,0,7
singlemupt100,AvsB,r1,overlap,0,47
singlemupt100,AvsB,r1,endcap,0,13
singlemupt100,AvsB,r2,barrel,0,3
singlemupt100,AvsB,r2,overlap,0,44
singlemupt100,AvsB,r2,endcap,0,13
singlemupt100,BvsC,r1,barrel,1,0
singlemupt100,BvsC,r1,overlap,0,0
singlemupt100,BvsC,r1,endcap,0,0
singlemupt100,BvsC,r2,barrel,1,0
singlemupt100,BvsC,r2,overlap,0,0
singlemupt100,BvsC,r2,endcap,0,0
zmm,AvsB,r1,barrel,0,7
zmm,AvsB,r1,overlap,0,31
zmm,AvsB,r1,endcap,0,12
zmm,AvsB,r2,barrel,0,1
zmm,AvsB,r2,overlap,0,30
zmm,AvsB,r2,endcap,0,13
zmm,BvsC,r1,barrel,2,0
zmm,BvsC,r1,overlap,0,0
zmm,BvsC,r1,endcap,0,0
zmm,BvsC,r2,barrel,2,0
zmm,BvsC,r2,overlap,0,0
zmm,BvsC,r2,endcap,0,0
ttbar,AvsB,r1,barrel,0,1
ttbar,AvsB,r1,overlap,0,6
ttbar,AvsB,r1,endcap,0,2
ttbar,AvsB,r2,barrel,0,1
ttbar,AvsB,r2,overlap,0,6
ttbar,AvsB,r2,endcap,0,3
ttbar,BvsC,r1,barrel,0,0
ttbar,BvsC,r1,overlap,0,0
ttbar,BvsC,r1,endcap,0,0
ttbar,BvsC,r2,barrel,0,0
ttbar,BvsC,r2,overlap,0,0
ttbar,BvsC,r2,endcap,0,0
bstomumu,AvsB,r1,barrel,1,5
bstomumu,AvsB,r1,overlap,1,15
bstomumu,AvsB,r1,endcap,0,63
bstomumu,AvsB,r2,barrel,0,0
bstomumu,AvsB,r2,overlap,0,15
bstomumu,AvsB,r2,endcap,0,67
bstomumu,BvsC,r1,barrel,8,0
bstomumu,BvsC,r1,overlap,2,0
bstomumu,BvsC,r1,endcap,0,0
bstomumu,BvsC,r2,barrel,13,0
bstomumu,BvsC,r2,overlap,3,0
bstomumu,BvsC,r2,endcap,0,0

removed (C vs B):
{'sample': 'singlemupt10', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 113, 'n_added': 0, 'removed_r1any': 40, 'removed_r1sel': 40, 'removed_dup': 40, 'removed_tfs': 'bmtf:113', 'tp_mismatch': 0}
{'sample': 'singlemupt100', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 254, 'n_added': 0, 'removed_r1any': 95, 'removed_r1sel': 95, 'removed_dup': 93, 'removed_tfs': 'bmtf:254', 'tp_mismatch': 0}
{'sample': 'zmm', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 170, 'n_added': 0, 'removed_r1any': 54, 'removed_r1sel': 53, 'removed_dup': 49, 'removed_tfs': 'bmtf:170', 'tp_mismatch': 0}
{'sample': 'ttbar', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 21, 'n_added': 0, 'removed_r1any': 11, 'removed_r1sel': 9, 'removed_dup': 9, 'removed_tfs': 'bmtf:21', 'tp_mismatch': 0}
{'sample': 'bstomumu', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 128, 'n_added': 0, 'removed_r1any': 53, 'removed_r1sel': 53, 'removed_dup': 40, 'removed_tfs': 'bmtf:128', 'tp_mismatch': 0}

per-muon B vs C differences:
singlemupt100 run 1 lumi 89 evt 8872 R1 found by B not C: truth eta -0.7410 pT 99.992 region barrel B R1 SA tf bmtf dR 0.0060, C R1 SA tf none
singlemupt100 run 1 lumi 89 evt 8872 R2 found by B not C: truth eta -0.7410 pT 99.992 region barrel B R1 SA tf bmtf dR 0.0060, C R1 SA tf none
zmm run 1 lumi 116 evt 11553 R1 found by B not C: truth eta -0.7525 pT 46.219 region barrel B R1 SA tf bmtf dR 0.0013, C R1 SA tf none
zmm run 1 lumi 116 evt 11553 R2 found by B not C: truth eta -0.7525 pT 46.219 region barrel B R1 SA tf bmtf dR 0.0013, C R1 SA tf none
zmm run 1 lumi 117 evt 11638 R1 found by B not C: truth eta -0.7561 pT 32.599 region barrel B R1 SA tf bmtf dR 0.0098, C R1 SA tf none
zmm run 1 lumi 117 evt 11638 R2 found by B not C: truth eta -0.7561 pT 32.599 region barrel B R1 SA tf bmtf dR 0.0098, C R1 SA tf none
bstomumu run 1 lumi 58 evt 179162 R1 found by B not C: truth eta -0.7529 pT 5.141 region barrel B R1 SA tf bmtf dR 0.0136, C R1 SA tf none
bstomumu run 1 lumi 58 evt 179162 R2 found by B not C: truth eta -0.7529 pT 5.141 region barrel B R1 SA tf bmtf dR 0.0136, C R1 SA tf none
bstomumu run 1 lumi 58 evt 179623 R1 found by B not C: truth eta -0.8726 pT 12.338 region overlap B R1 SA tf bmtf dR 0.0146, C R1 SA tf none
bstomumu run 1 lumi 58 evt 179623 R2 found by B not C: truth eta -0.8726 pT 12.338 region overlap B R1 SA tf bmtf dR 0.0146, C R1 SA tf none
bstomumu run 1 lumi 58 evt 179623 R2 found by B not C: truth eta -0.7897 pT 4.739 region barrel B R1 SA tf omtf dR 0.0694, C R1 SA tf omtf
bstomumu run 1 lumi 58 evt 180430 R1 found by B not C: truth eta -0.7560 pT 7.343 region barrel B R1 SA tf bmtf dR 0.0638, C R1 SA tf none
bstomumu run 1 lumi 58 evt 180430 R2 found by B not C: truth eta -0.7560 pT 7.343 region barrel B R1 SA tf bmtf dR 0.0638, C R1 SA tf none
bstomumu run 1 lumi 58 evt 180434 R2 found by B not C: truth eta 0.9196 pT 3.694 region overlap B R1 SA tf omtf dR 0.0088, C R1 SA tf omtf
bstomumu run 1 lumi 58 evt 180876 R1 found by B not C: truth eta 0.7324 pT 3.899 region barrel B R1 SA tf bmtf dR 0.0562, C R1 SA tf none
bstomumu run 1 lumi 58 evt 180876 R2 found by B not C: truth eta 0.7324 pT 3.899 region barrel B R1 SA tf bmtf dR 0.0562, C R1 SA tf none
bstomumu run 1 lumi 58 evt 180940 R1 found by B not C: truth eta -0.8682 pT 7.869 region overlap B R1 SA tf bmtf dR 0.0164, C R1 SA tf none
bstomumu run 1 lumi 58 evt 180940 R2 found by B not C: truth eta -0.8682 pT 7.869 region overlap B R1 SA tf bmtf dR 0.0164, C R1 SA tf none
bstomumu run 1 lumi 54 evt 166529 R2 found by B not C: truth eta -0.8208 pT 4.461 region barrel B R1 SA tf omtf dR 0.0904, C R1 SA tf omtf
bstomumu run 1 lumi 56 evt 171880 R2 found by B not C: truth eta 0.7326 pT 4.776 region barrel B R1 SA tf  dR nan, C R1 SA tf none
bstomumu run 1 lumi 56 evt 171908 R2 found by B not C: truth eta 0.7378 pT 5.242 region barrel B R1 SA tf  dR nan, C R1 SA tf none
bstomumu run 1 lumi 56 evt 174801 R1 found by B not C: truth eta -0.7269 pT 5.661 region barrel B R1 SA tf bmtf dR 0.0624, C R1 SA tf omtf
bstomumu run 1 lumi 56 evt 174801 R2 found by B not C: truth eta -0.7269 pT 5.661 region barrel B R1 SA tf bmtf dR 0.0624, C R1 SA tf omtf
bstomumu run 1 lumi 99 evt 306729 R1 found by B not C: truth eta -0.6880 pT 4.523 region barrel B R1 SA tf bmtf dR 0.0035, C R1 SA tf none
bstomumu run 1 lumi 99 evt 306729 R2 found by B not C: truth eta -0.6880 pT 4.523 region barrel B R1 SA tf bmtf dR 0.0035, C R1 SA tf none
bstomumu run 1 lumi 99 evt 308100 R1 found by B not C: truth eta 0.7150 pT 4.801 region barrel B R1 SA tf bmtf dR 0.0466, C R1 SA tf omtf
bstomumu run 1 lumi 99 evt 308100 R2 found by B not C: truth eta 0.7150 pT 4.801 region barrel B R1 SA tf bmtf dR 0.0466, C R1 SA tf omtf
bstomumu run 1 lumi 99 evt 309039 R1 found by B not C: truth eta -0.7629 pT 4.103 region barrel B R1 SA tf bmtf dR 0.0882, C R1 SA tf none
bstomumu run 1 lumi 99 evt 309039 R2 found by B not C: truth eta -0.7629 pT 4.103 region barrel B R1 SA tf bmtf dR 0.0882, C R1 SA tf none
bstomumu run 1 lumi 99 evt 309071 R2 found by B not C: truth eta -0.7340 pT 5.003 region barrel B R1 SA tf  dR nan, C R1 SA tf none
bstomumu run 1 lumi 99 evt 309308 R1 found by B not C: truth eta -0.6849 pT 4.052 region barrel B R1 SA tf bmtf dR 0.0522, C R1 SA tf none
bstomumu run 1 lumi 99 evt 309308 R2 found by B not C: truth eta -0.6849 pT 4.052 region barrel B R1 SA tf bmtf dR 0.0522, C R1 SA tf none

truth muons (list A rows) 3548; with >1 truth-matched track 0; tp_trk disagrees with trk_tp choice 0
```

## Prompt-only rerun (13 Dec 2026, about 14:44 PT)
The coordinator corrected the brief. The SA lists are the prompt SA muons only, kind == 0 (l1sa_kind, l1sb_kind). Displaced entries (kind 1) are not part of the lists. The script got an option --prompt that applies this cut to every list (A, B, C) in all items, including the unmatched count and the removed-SA match of item 5. Without the option it behaves as before. Everything else is unchanged. The earlier all-kinds files (run.log, table.csv, per_muon.csv, removed_sa.csv) are kept unchanged, and md5 checksums were verified after the rerun.

Command (same environment as above):
```
nice -n 15 python3 check_lists.py --prompt > run-prompt.log 2>&1
```
Outputs: run-prompt.log, table-prompt.csv, per_muon-prompt.csv, removed_sa-prompt.csv.

Raw output of the prompt-only run:
```
PROMPT_ONLY=True
== singlemupt10: v9 files ['/ceph/users/yagil/muhlt/probe-v9/singlemupt10-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v9/singlemupt10-pre5-pu200-d128-f4to5/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/singlemupt10-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v10/singlemupt10-pre5-pu200-d128-f4to5/probe.root']
   events v9 500 v10 500 unique v9 500 unique v10 500 same set True same order True
   events used 500 (truth mismatch v9/v10: 0)
== singlemupt100: v9 files ['/ceph/users/yagil/muhlt/probe-v9/singlemupt100-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v9/singlemupt100-pre5-pu200-d128-f4to5/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/singlemupt100-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v10/singlemupt100-pre5-pu200-d128-f4to5/probe.root']
   events v9 500 v10 500 unique v9 500 unique v10 500 same set True same order True
   events used 500 (truth mismatch v9/v10: 0)
== zmm: v9 files ['/ceph/users/yagil/muhlt/probe-v9/zmm-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v9/zmm-pre5-pu200-d128-f4to5/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/zmm-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v10/zmm-pre5-pu200-d128-f4to5/probe.root']
   events v9 435 v10 435 unique v9 435 unique v10 435 same set True same order True
   events used 435 (truth mismatch v9/v10: 0)
== ttbar: v9 files ['/ceph/users/yagil/muhlt/probe-v9/ttbar-pre5-pu200-d128-f2/probe.root', '/ceph/users/yagil/muhlt/probe-v9/ttbar-pre5-pu200-d128-f3/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/ttbar-pre5-pu200-d128-f2/probe.root', '/ceph/users/yagil/muhlt/probe-v10/ttbar-pre5-pu200-d128-f3/probe.root']
   events v9 200 v10 200 unique v9 200 unique v10 200 same set True same order True
   events used 200 (truth mismatch v9/v10: 0)
== bstomumu: v9 files ['/ceph/users/yagil/muhlt/probe-v9/bstomumu-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v9/bstomumu-pre5-pu200-d128-f4to5/probe.root']
   v10 files ['/ceph/users/yagil/muhlt/probe-v10/bstomumu-pre5-pu200-d128-f1to3/probe.root', '/ceph/users/yagil/muhlt/probe-v10/bstomumu-pre5-pu200-d128-f4to5/probe.root']
   events v9 586 v10 586 unique v9 586 unique v10 586 same set True same order True
   events used 586 (truth mismatch v9/v10: 0)

sample,list,region,n_truth,n_with_trk,n_r1sa,found_r1,eff_r1[lo,hi],found_r2,eff_r2[lo,hi],n_dup,unmatched/ev
singlemupt10,A,barrel,284,282,243,241,0.8546[0.8306,0.8759],259,0.9184[0.8988,0.9348],0,0.2160 (108/500)
singlemupt10,A,overlap,134,134,99,99,0.7388[0.6955,0.7782],101,0.7537[0.7111,0.7923],0,0.2160 (108/500)
singlemupt10,A,endcap,444,443,268,267,0.6027[0.5782,0.6267],274,0.6185[0.5942,0.6423],0,0.2160 (108/500)
singlemupt10,B,barrel,284,282,249,247,0.8759[0.8532,0.8957],261,0.9255[0.9065,0.9412],9,0.2760 (138/500)
singlemupt10,B,overlap,134,134,130,130,0.9701[0.9473,0.9843],130,0.9701[0.9473,0.9843],11,0.2760 (138/500)
singlemupt10,B,endcap,444,443,392,391,0.8826[0.8654,0.8980],410,0.9255[0.9109,0.9380],0,0.2760 (138/500)
singlemupt10,C,barrel,284,282,249,247,0.8759[0.8532,0.8957],261,0.9255[0.9065,0.9412],0,0.1940 (97/500)
singlemupt10,C,overlap,134,134,130,130,0.9701[0.9473,0.9843],130,0.9701[0.9473,0.9843],1,0.1940 (97/500)
singlemupt10,C,endcap,444,443,392,391,0.8826[0.8654,0.8980],410,0.9255[0.9109,0.9380],0,0.1940 (97/500)
singlemupt100,A,barrel,346,346,290,289,0.8353[0.8130,0.8555],332,0.9595[0.9460,0.9701],0,0.3280 (164/500)
singlemupt100,A,overlap,144,144,95,95,0.6597[0.6159,0.7011],98,0.6806[0.6372,0.7212],0,0.3280 (164/500)
singlemupt100,A,endcap,340,339,305,304,0.8968[0.8776,0.9134],315,0.9292[0.9125,0.9432],1,0.3280 (164/500)
singlemupt100,B,barrel,346,346,303,302,0.8728[0.8524,0.8909],336,0.9711[0.9591,0.9800],36,0.3920 (196/500)
singlemupt100,B,overlap,144,144,143,143,0.9931[0.9773,0.9988],143,0.9931[0.9773,0.9988],6,0.3920 (196/500)
singlemupt100,B,endcap,340,339,314,313,0.9233[0.9061,0.9378],324,0.9558[0.9416,0.9669],1,0.3920 (196/500)
singlemupt100,C,barrel,346,346,302,301,0.8699[0.8494,0.8882],335,0.9682[0.9558,0.9775],1,0.2340 (117/500)
singlemupt100,C,overlap,144,144,143,143,0.9931[0.9773,0.9988],143,0.9931[0.9773,0.9988],0,0.2340 (117/500)
singlemupt100,C,endcap,340,339,314,313,0.9233[0.9061,0.9378],324,0.9558[0.9416,0.9669],1,0.2340 (117/500)
zmm,A,barrel,238,238,198,198,0.8319[0.8043,0.8566],226,0.9496[0.9312,0.9637],0,0.2851 (124/435)
zmm,A,overlap,129,129,96,96,0.7442[0.7002,0.7841],97,0.7519[0.7083,0.7914],0,0.2851 (124/435)
zmm,A,endcap,278,277,242,241,0.8700[0.8467,0.8905],256,0.9242[0.9049,0.9401],0,0.2851 (124/435)
zmm,B,barrel,238,238,207,207,0.8697[0.8443,0.8918],228,0.9580[0.9407,0.9709],17,0.3494 (152/435)
zmm,B,overlap,129,129,128,128,0.9922[0.9747,0.9986],128,0.9922[0.9747,0.9986],7,0.3494 (152/435)
zmm,B,endcap,278,277,254,253,0.9134[0.8931,0.9303],270,0.9747[0.9615,0.9840],0,0.3494 (152/435)
zmm,C,barrel,238,238,205,205,0.8613[0.8353,0.8841],226,0.9496[0.9312,0.9637],0,0.2253 (98/435)
zmm,C,overlap,129,129,128,128,0.9922[0.9747,0.9986],128,0.9922[0.9747,0.9986],0,0.2253 (98/435)
zmm,C,endcap,278,277,254,253,0.9134[0.8931,0.9303],270,0.9747[0.9615,0.9840],0,0.2253 (98/435)
ttbar,A,barrel,66,66,43,43,0.6515[0.5836,0.7143],53,0.8030[0.7419,0.8537],0,0.1400 (28/200)
ttbar,A,overlap,25,25,12,12,0.4800[0.3643,0.5975],12,0.4800[0.3643,0.5975],0,0.1400 (28/200)
ttbar,A,endcap,34,34,25,25,0.7353[0.6387,0.8158],26,0.7647[0.6698,0.8414],0,0.1400 (28/200)
ttbar,B,barrel,66,66,44,44,0.6667[0.5991,0.7286],54,0.8182[0.7582,0.8672],2,0.2000 (40/200)
ttbar,B,overlap,25,25,19,19,0.7600[0.6448,0.8504],19,0.7600[0.6448,0.8504],2,0.2000 (40/200)
ttbar,B,endcap,34,34,28,28,0.8235[0.7335,0.8909],30,0.8824[0.7995,0.9376],0,0.2000 (40/200)
ttbar,C,barrel,66,66,44,44,0.6667[0.5991,0.7286],54,0.8182[0.7582,0.8672],0,0.1650 (33/200)
ttbar,C,overlap,25,25,19,19,0.7600[0.6448,0.8504],19,0.7600[0.6448,0.8504],0,0.1650 (33/200)
ttbar,C,endcap,34,34,28,28,0.8235[0.7335,0.8909],30,0.8824[0.7995,0.9376],0,0.1650 (33/200)
bstomumu,A,barrel,404,403,115,114,0.2829[0.2599,0.3070],141,0.3499[0.3254,0.3751],0,0.1980 (116/586)
bstomumu,A,overlap,203,202,85,80,0.3960[0.3600,0.4332],82,0.4059[0.3697,0.4432],0,0.1980 (116/586)
bstomumu,A,endcap,479,477,96,94,0.1971[0.1786,0.2169],96,0.2013[0.1826,0.2212],1,0.1980 (116/586)
bstomumu,B,barrel,404,403,129,120,0.2978[0.2744,0.3222],143,0.3548[0.3303,0.3801],13,0.3157 (185/586)
bstomumu,B,overlap,203,202,106,96,0.4752[0.4381,0.5127],96,0.4752[0.4381,0.5127],3,0.3157 (185/586)
bstomumu,B,endcap,479,477,152,150,0.3145[0.2927,0.3370],155,0.3249[0.3030,0.3477],2,0.3157 (185/586)
bstomumu,C,barrel,404,403,126,116,0.2878[0.2647,0.3120],137,0.3400[0.3157,0.3650],0,0.2713 (159/586)
bstomumu,C,overlap,203,202,104,94,0.4653[0.4283,0.5028],94,0.4653[0.4283,0.5028],0,0.2713 (159/586)
bstomumu,C,endcap,479,477,152,150,0.3145[0.2927,0.3370],155,0.3249[0.3030,0.3477],2,0.2713 (159/586)

paired: sample,pair,rule,region,first_not_second,second_not_first
singlemupt10,AvsB,r1,barrel,0,6
singlemupt10,AvsB,r1,overlap,0,31
singlemupt10,AvsB,r1,endcap,0,124
singlemupt10,AvsB,r2,barrel,0,2
singlemupt10,AvsB,r2,overlap,0,29
singlemupt10,AvsB,r2,endcap,0,136
singlemupt10,BvsC,r1,barrel,0,0
singlemupt10,BvsC,r1,overlap,0,0
singlemupt10,BvsC,r1,endcap,0,0
singlemupt10,BvsC,r2,barrel,0,0
singlemupt10,BvsC,r2,overlap,0,0
singlemupt10,BvsC,r2,endcap,0,0
singlemupt100,AvsB,r1,barrel,0,13
singlemupt100,AvsB,r1,overlap,0,48
singlemupt100,AvsB,r1,endcap,0,9
singlemupt100,AvsB,r2,barrel,0,4
singlemupt100,AvsB,r2,overlap,0,45
singlemupt100,AvsB,r2,endcap,0,9
singlemupt100,BvsC,r1,barrel,1,0
singlemupt100,BvsC,r1,overlap,0,0
singlemupt100,BvsC,r1,endcap,0,0
singlemupt100,BvsC,r2,barrel,1,0
singlemupt100,BvsC,r2,overlap,0,0
singlemupt100,BvsC,r2,endcap,0,0
zmm,AvsB,r1,barrel,0,9
zmm,AvsB,r1,overlap,0,32
zmm,AvsB,r1,endcap,0,12
zmm,AvsB,r2,barrel,0,2
zmm,AvsB,r2,overlap,0,31
zmm,AvsB,r2,endcap,0,14
zmm,BvsC,r1,barrel,2,0
zmm,BvsC,r1,overlap,0,0
zmm,BvsC,r1,endcap,0,0
zmm,BvsC,r2,barrel,2,0
zmm,BvsC,r2,overlap,0,0
zmm,BvsC,r2,endcap,0,0
ttbar,AvsB,r1,barrel,0,1
ttbar,AvsB,r1,overlap,0,7
ttbar,AvsB,r1,endcap,0,3
ttbar,AvsB,r2,barrel,0,1
ttbar,AvsB,r2,overlap,0,7
ttbar,AvsB,r2,endcap,0,4
ttbar,BvsC,r1,barrel,0,0
ttbar,BvsC,r1,overlap,0,0
ttbar,BvsC,r1,endcap,0,0
ttbar,BvsC,r2,barrel,0,0
ttbar,BvsC,r2,overlap,0,0
ttbar,BvsC,r2,endcap,0,0
bstomumu,AvsB,r1,barrel,1,7
bstomumu,AvsB,r1,overlap,0,16
bstomumu,AvsB,r1,endcap,1,57
bstomumu,AvsB,r2,barrel,0,2
bstomumu,AvsB,r2,overlap,1,15
bstomumu,AvsB,r2,endcap,1,60
bstomumu,BvsC,r1,barrel,4,0
bstomumu,BvsC,r1,overlap,2,0
bstomumu,BvsC,r1,endcap,0,0
bstomumu,BvsC,r2,barrel,6,0
bstomumu,BvsC,r2,overlap,2,0
bstomumu,BvsC,r2,endcap,0,0

removed (C vs B):
{'sample': 'singlemupt10', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 60, 'n_added': 0, 'removed_r1any': 19, 'removed_r1sel': 19, 'removed_dup': 19, 'removed_tfs': 'bmtf:60', 'tp_mismatch': 0}
{'sample': 'singlemupt100', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 122, 'n_added': 0, 'removed_r1any': 43, 'removed_r1sel': 43, 'removed_dup': 42, 'removed_tfs': 'bmtf:122', 'tp_mismatch': 0}
{'sample': 'zmm', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 82, 'n_added': 0, 'removed_r1any': 28, 'removed_r1sel': 28, 'removed_dup': 26, 'removed_tfs': 'bmtf:82', 'tp_mismatch': 0}
{'sample': 'ttbar', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 12, 'n_added': 0, 'removed_r1any': 5, 'removed_r1sel': 4, 'removed_dup': 4, 'removed_tfs': 'bmtf:12', 'tp_mismatch': 0}
{'sample': 'bstomumu', 'list': 'CvsB_removed', 'region': 'all', 'n_removed': 48, 'n_added': 0, 'removed_r1any': 22, 'removed_r1sel': 22, 'removed_dup': 17, 'removed_tfs': 'bmtf:48', 'tp_mismatch': 0}

per-muon B vs C differences:
singlemupt100 run 1 lumi 89 evt 8872 R1 found by B not C: truth eta -0.7410 pT 99.992 region barrel B R1 SA tf bmtf dR 0.0155, C R1 SA tf none
singlemupt100 run 1 lumi 89 evt 8872 R2 found by B not C: truth eta -0.7410 pT 99.992 region barrel B R1 SA tf bmtf dR 0.0155, C R1 SA tf none
zmm run 1 lumi 116 evt 11553 R1 found by B not C: truth eta -0.7525 pT 46.219 region barrel B R1 SA tf bmtf dR 0.0114, C R1 SA tf none
zmm run 1 lumi 116 evt 11553 R2 found by B not C: truth eta -0.7525 pT 46.219 region barrel B R1 SA tf bmtf dR 0.0114, C R1 SA tf none
zmm run 1 lumi 117 evt 11638 R1 found by B not C: truth eta -0.7561 pT 32.599 region barrel B R1 SA tf bmtf dR 0.0140, C R1 SA tf none
zmm run 1 lumi 117 evt 11638 R2 found by B not C: truth eta -0.7561 pT 32.599 region barrel B R1 SA tf bmtf dR 0.0140, C R1 SA tf none
bstomumu run 1 lumi 58 evt 179623 R1 found by B not C: truth eta -0.8726 pT 12.338 region overlap B R1 SA tf bmtf dR 0.0146, C R1 SA tf none
bstomumu run 1 lumi 58 evt 179623 R2 found by B not C: truth eta -0.8726 pT 12.338 region overlap B R1 SA tf bmtf dR 0.0146, C R1 SA tf none
bstomumu run 1 lumi 58 evt 179623 R2 found by B not C: truth eta -0.7897 pT 4.739 region barrel B R1 SA tf omtf dR 0.0694, C R1 SA tf omtf
bstomumu run 1 lumi 58 evt 180430 R1 found by B not C: truth eta -0.7560 pT 7.343 region barrel B R1 SA tf bmtf dR 0.0801, C R1 SA tf none
bstomumu run 1 lumi 58 evt 180430 R2 found by B not C: truth eta -0.7560 pT 7.343 region barrel B R1 SA tf bmtf dR 0.0801, C R1 SA tf none
bstomumu run 1 lumi 58 evt 180940 R1 found by B not C: truth eta -0.8682 pT 7.869 region overlap B R1 SA tf bmtf dR 0.0164, C R1 SA tf none
bstomumu run 1 lumi 58 evt 180940 R2 found by B not C: truth eta -0.8682 pT 7.869 region overlap B R1 SA tf bmtf dR 0.0164, C R1 SA tf none
bstomumu run 1 lumi 54 evt 166529 R2 found by B not C: truth eta -0.8208 pT 4.461 region barrel B R1 SA tf omtf dR 0.0904, C R1 SA tf omtf
bstomumu run 1 lumi 56 evt 174801 R1 found by B not C: truth eta -0.7269 pT 5.661 region barrel B R1 SA tf bmtf dR 0.0756, C R1 SA tf omtf
bstomumu run 1 lumi 56 evt 174801 R2 found by B not C: truth eta -0.7269 pT 5.661 region barrel B R1 SA tf bmtf dR 0.0756, C R1 SA tf omtf
bstomumu run 1 lumi 99 evt 306729 R1 found by B not C: truth eta -0.6880 pT 4.523 region barrel B R1 SA tf bmtf dR 0.0346, C R1 SA tf none
bstomumu run 1 lumi 99 evt 306729 R2 found by B not C: truth eta -0.6880 pT 4.523 region barrel B R1 SA tf bmtf dR 0.0346, C R1 SA tf none
bstomumu run 1 lumi 99 evt 309039 R1 found by B not C: truth eta -0.7629 pT 4.103 region barrel B R1 SA tf bmtf dR 0.0882, C R1 SA tf none
bstomumu run 1 lumi 99 evt 309039 R2 found by B not C: truth eta -0.7629 pT 4.103 region barrel B R1 SA tf bmtf dR 0.0882, C R1 SA tf none

truth muons (list A rows) 3548; with >1 truth-matched track 0; tp_trk disagrees with trk_tp choice 0
```
