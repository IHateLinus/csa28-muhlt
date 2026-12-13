# Plots of the L1 muon emulator issues and of what the GMT bypass recovers

Made 13 Dec 2026 12:53 PT by a sub-agent, on A. Yagil's request of 12:46 PT ("no plots tio justify cuts. or failures. or dup cut.").
Release CMSSW_20_1_0_pre5, PU200, geometry D128 for every plot. Each plot carries its selection on the figure.
The plots are not independently checked as figures. Their counts are compared below with the independently checked numbers.

## Inputs (read only)

- Bypass SA muons per variant: ../2026-12-13-v2-bypass/check2/data (dumped by the independent check), with the probe-v7 truth ntuples it used
  (singlemupt10 f1 and f2to5, zmm f1to3, ttbar f2 and f3 under /ceph/users/yagil/muhlt/probe-v7).
- EMTF++ tracks, GMT stubs and release SA muons of the 500 SingleMuPt10 events: ../2026-12-13-v1/tables-v1.
- Lost endcap muons with their nearest EMTF++ track: ../2026-12-13-v1/check/lost_endcap_tracks.csv (independent check).
- KMTF tracks released and fixed: ../../kmtf-aphi-wrap/2026-12-13-v1/{singlemu10,zmm}_tracks.csv.

The efficiency and unmatched definitions follow check2/code/analyse.py. Found means an SA prompt muon within dR 0.1 of the simulated
muon's position at ME2 or MB2 (else ME1 or MB1). Prompt muons have r_vtx < 1 cm and pT > 2 GeV. Unmatched means an SA muon with no
signal-interaction simulated muon (pT > 0.5 GeV) with a station position within dR 0.3, so pileup muons count as unmatched.

## Plots

1. plot1_endcap_eff_vs_eta (data/plot1_endcap_eff_vs_eta.csv)
   Message. The release loses endcap muons at every |eta| above 1.4, worst at 2.2 to 2.4, and relevance >= 120 recovers most of them.
   SingleMuPt10 found per bin 1.24-1.4 ... 2.2-2.4, released 44/44, 67/86, 77/94, 51/70, 30/70, 6/80 (total 275/444),
   relevance >= 120 total 411/444 (2.2-2.4 67/80), no relevance cut 440/444.
   ZMM released 159/175, relevance >= 120 170/175, no relevance cut 175/175. ZMM bin 1.24-1.4 has 15 muons (open markers, below 20).
2. plot2_relevance_nearest_track (data/plot2_relevance_nearest_track.csv)
   Message. No lost endcap muon has a nearby track at 127. Their tracks sit just below, 136 of 169 at 120 to 126.
   Lost 169 (all with a valid bx0 constrained track within dR 0.3), scores 127 0, 126 63, 120-125 73, 98-119 18, below 98 15, quality <= 3 4.
   Found 275 (all with such a track), scores 127 224, 126 30, 120-125 9, 98-119 5, below 98 7, quality <= 3 3.
   For found muons the nearest track need not be the one that made the SA muon.
3. plot3_overlap_eff_vs_eta (data/plot3_overlap_eff_vs_eta.csv)
   Message. The release loses overlap muons below |eta| 1.0, and computing the barrel stub eta from z recovers almost all.
   SingleMuPt10 bins 0.83-0.9, 0.9-1.0, 1.0-1.1, 1.1-1.24, released 10/28, 12/25, 20/20, 57/60 (99/133),
   stub eta from z 26/28, 25/25, 20/20, 59/60 (130/133), no OMTF stub requirement 28/28, 25/25, 20/20, 59/60 (132/133).
   ZMM released 1/7, 4/18, 26/27, 26/26 (57/78), both variants 78/78. ZMM bins 0.83-0.9 (7) and 0.9-1.0 (18) are below 20.
4. plot4_dt_stub_eta_field (data/plot4_dt_stub_eta_field.csv)
   Message. The DT stub eta field holds z in cm (-650 to 652), so it falls inside the |deta| < 0.3 window only by accident near z = 0.
   1570 DT stubs in bx 0, 1166 with a prompt simulated muon within |dphi| < 0.3. 5 of 1166 pass |field - muon eta| < 0.3, all with
   field 0.5035 cm next to muons at eta 0.20 to 0.28. 0 of the 236 stubs paired with overlap muons (|eta| >= 0.83) pass.
   With asinh(z / R_station) 1112 of 1166 and 198 of 236 pass.
   The simulated muon eta stands in for the OMTF candidate eta that the translator uses. The independent check (v1 check/) did the
   test against the candidates and found 0 DT stubs passing.
5. plot5_kmtf_vertex_phi (data/plot5_kmtf_vertex_phi.csv)
   Message. The wrapped constant biases the KMTF vertex phi. The fix moves the bias from -0.23 to +0.07 rad at 10 GeV, and widens the ZMM tail.
   SingleMuPt10 64 matched prompt-list tracks, median charge x dphi -0.229 released, +0.066 fixed, fixed closer for 52 of 64,
   95% point of |dphi| 0.288 and 0.265. ZMM 54 tracks, -0.065 and +0.014, closer 41 of 54, 95% point 0.136 and 0.230.
   One ZMM fixed track lies above +0.5 rad. One file per sample (100 and 84 events).
6. plot6_unmatched_per_event (data/plot6_unmatched_per_event.csv)
   Message. Only removing the relevance cut costs much (0.8 to 0.95 unmatched SA muons per event, almost all EMTF++). The other variants add 0.015 to 0.18, the most without the OMTF stub requirement.
   Unmatched per event, released / rel >= 120 / no rel cut / stub eta from z / no OMTF stub req. / rel >= 120 and eta from z:
   SingleMuPt10 (500 events) 0.156 / 0.172 / 0.812 / 0.172 / 0.322 / 0.188,
   ZMM (260 events) 0.177 / 0.192 / 0.954 / 0.208 / 0.327 / 0.223,
   TTbar (200 events) 0.090 / 0.110 / 0.920 / 0.110 / 0.270 / 0.130.
   Upper bound on fakes, since pileup muons count. Trigger rates not measured.

Also in data/: muons-<sample>.csv (per simulated muon, number of SA muons within dR 0.1 per variant) and sa-<sample>.csv
(per SA muon, variant, track finder, matched or not), the tables behind plots 1, 3 and 6.

## Check against the checked numbers

All region totals, the four check2 endcap bins, the overlap bins, the duplicate counts and the unmatched counts by track finder agree
exactly with check2/results-singlemu-500.txt, results-zmm-300.txt and the sum of results-ttbar-f2.txt and results-ttbar-f3.txt.
The six released endcap bins agree with the v1 check (lost 0, 19, 17, 19, 40, 74). The lost list built here equals the 169 muons of
check/lost_endcap_tracks.csv, and the score categories equal the check's (63, 73, 18, 15, 4 with quality <= 3).
The KMTF numbers agree with kmtf-aphi-wrap check/README.md (medians -0.229 to +0.066 and -0.065 to +0.014, closer 52/64 and 41/54,
ZMM 95% point 0.136 to 0.230).
Known difference, not new. With no relevance cut the plots show 440/444 SingleMuPt10 endcap muons (check2), where the study reports 439/444.
New numbers not in any check. The found-muon scores of plot 2, the stub counts of plot 4, and the SingleMuPt10 95% points of plot 5.

## Commands

    cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    O=~/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-plots; cd $O
    nice -n 19 python3 code/make_plots.py $O > logs/make_plots-v1.log 2>&1

Run time about 1 minute on one core. The log prints every count above.
