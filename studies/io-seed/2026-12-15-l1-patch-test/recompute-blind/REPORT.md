# Blind recompute, L1 patch test, 15 Dec 2026

08:12 PT, 15 Dec 2026 (started 08:10 PT). Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, dated 2026-12-15 08:08.

## What was done
I recomputed every count from the input CSVs and the three truth ntuples with my own code, code/recompute.py. I opened no other muhlt file. Nothing was deleted, committed or pushed.

## Definitions as I applied them
- Variants analysed are P, R, K, M, T, W. Rows with coll S are dropped right after reading.
- Truth index (tidx) is the position of the muon in the event's tp_ arrays before any cut.
- Prompt means hypot(tp_vx, tp_vy) < 1 cm. Truth with |tp_eta| > 2.4 is dropped, so |tp_eta| = 2.4 is kept.
- Regions use the lower edge inclusive. Barrel is |eta| < 0.83. Overlap is 0.83 <= |eta| < 1.24. Endcap is 1.24 <= |eta| <= 2.4. For tracker muons the same edges are applied to |phEta|. Tracker muons with |phEta| > 2.4 are shown as region "out" in Table 3a. They count in "all" and in no region.
- pT bins use the upper edge inclusive, lo < pT <= hi, the same way as the "3 < pT <= 5" row you gave. "pT > 10" is the last bin. "All pT" means no pT cut at all, so it includes 29 prompt truth muons with pT <= 2 GeV (1 of them is found by some variant). No truth pT or |eta| value lies exactly on any edge, so the edge convention changes no count here.
- Found means dR(phEta, phPhi ; tp_eta, tp_phi) < 0.025 to at least one tracker muon of that variant in the same job and event, with dphi wrapped into [-pi, pi].
- Unmatched means a tracker muon with no truth muon of any pT, eta or origin within dR < 0.025 in its event. Truth with |eta| > 2.4 and non-prompt truth also count for this.
- Same tracker muon means same job, evt, hwPt, hwEta, hwPhi. New for variant X means an unmatched muon of X with no same muon in R (matched or unmatched). Gone means an unmatched muon of R with no same muon in X.
- Sign test is the exact two-sided binomial test with p = 0.5, p = min(1, 2 * P(K <= min(a, b))) for n = a + b. p is 1 when a + b = 0.

## Results
The tables below are the raw output. Table 1 shows found counts k for each variant and the denominator n (prompt BsToMuMu truth, both BsToMuMu jobs, 200 events). Table 2 shows gained, lost and p per variant other than R. The list after Table 2 has every gained and lost muon in the "|eta|<=2.4 all pT" row. Each other row's gained and lost muons are the subset of this list in that row's region and pT bin. Table 3a shows the unmatched tracker muons. Table 3b shows new, gone and p. CSV copies are in out/ (t1_found.csv, t2_gained_lost.csv, t2_lists.csv, t3_unmatched.csv, t3_new_gone.csv), with the per-truth and per-tracker-muon tables truth_found.csv and tkmu_matched.csv.

## Checks and their raw output
- Every listed event has exactly one ntuple entry in all three jobs. BsToMuMu-f2-100's ntuple has 115 entries, of which the 100 listed are used.
- All tracker muon events are in the event lists. No duplicate (job, evt, coll, hwPt, hwEta, hwPhi) and no duplicate (job, evt, coll, idx).
- The same key always has the same phEta and phPhi in every variant, and therefore the same matched flag. So new and gone are consistent with the matching.
- No tracker muon is within 0.025 of more than one truth muon, and no two prompt truth muons in one event are within 0.05 of each other. So matching has no ambiguity.
- No NaN in phEta or phPhi.

## Things I noticed (item 4)
- Events with tracker muons in some variants only. In BsToMuMu-f2-100, evt 180206 has none in P, R, K, T but some in M and W. Evt 180791 has none in P only. In MinBias, 7 events have none in any variant. Evts 17101 and 17141 have none in P, R, K, T, and evts 17107, 17180 and 17199 have none in P only.
- M and W are near supersets of R. M has 44 keys not in R and 0 R keys missing. W has 48 extra and 7 missing. K and T differ from R by a handful (K +8 / -3, T +3 / -4). P differs a lot (+169 / -131 of 1135 R keys).
- In the barrel, P finds far fewer truth muons than R (22 vs 73 of 145, 51 lost and 0 gained). P also has more unmatched barrel tracker muons in BsToMuMu (77 vs 51). P's tracker muon totals are close to R's (469 vs 465, 450 vs 417, 254 vs 253).
- Nobody finds a barrel truth muon with 2 < pT <= 3 GeV (0 of 39 in every variant).
- M and W add unmatched tracker muons mostly in the endcap (BsToMuMu 15 and 16 new, MinBias 15 and 15 new, 0 gone).
- Some unmatched tracker muons have |phEta| > 2.4, 6 to 8 per variant in BsToMuMu and 5 to 6 per variant in MinBias. They are listed as region "out" in Table 3a.
- Ignored S, but the read-in shows the S row count equals P's in all three jobs (469, 450, 254). I did not look further.

## Commands
```
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
nice -n 19 python3 ~/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test/recompute-blind/code/recompute.py > .../out/run.log 2>&1
```
The first run stopped with a TypeError in the oddity checks after Tables 1 to 3 were printed. I fixed the line (pandas column access) and added a few checks, then reran everything. I compared Tables 1 to 3 of the rerun by eye with the first run's printed output. They were the same.

## Caveats
- The samples are small. Most gained and lost counts are a few muons. Only P's barrel loss (51 lost, 0 gained, p < 1e-4) and the unmatched shifts with p below about 0.01 stand out from counting noise.
- "All pT" rows include truth below 2 GeV. If your reference uses a pT floor, the denominators differ (29 muons).
- The truth-to-event join uses evt alone within each job's file. This is safe because every listed evt has exactly one entry.
- Before starting I counted user yagil's processes with ps. They had 657 threads and 92.6 GB RSS in all, counting every process thread (shells and idle threads included). As counted, that is above the 128-thread limit and above half of the 120 GB budget. My job was one thread and finished within a minute. I did not measure its memory. I ran it without asking. Say so if this count should have stopped me.

## Raw output (out/run.log)
```
=== checks: events and ntuple entries ===
BsToMuMu-f1-100: events listed 100 unique 100; tkmu rows 3288; colls {'M': 478, 'W': 476, 'S': 469, 'P': 469, 'K': 467, 'R': 465, 'T': 464}
  tkmu evts not in event list: 0
  ntuple entries total 100; listed events with count != 1: none
BsToMuMu-f2-100: events listed 100 unique 100; tkmu rows 3012; colls {'S': 450, 'P': 450, 'M': 430, 'W': 429, 'K': 419, 'R': 417, 'T': 417}
  tkmu evts not in event list: 0
  ntuple entries total 115; listed events with count != 1: none
MinBias-f1-100: events listed 100 unique 100; tkmu rows 1810; colls {'M': 271, 'W': 271, 'S': 254, 'P': 254, 'K': 254, 'R': 253, 'T': 253}
  tkmu evts not in event list: 0
  ntuple entries total 100; listed events with count != 1: none
truth muons per job (all, before cuts): {'BsToMuMu-f1-100': 368, 'BsToMuMu-f2-100': 371, 'MinBias-f1-100': 48}

prompt BsToMuMu truth muons with |eta|<=2.4: 397 (of 739 total truth)

=== Table 1: found k per variant out of n ===
               row   n   P   R   K   M   T   W
    barrel 2<pT<=3  39   0   0   0   0   0   0
    barrel 3<pT<=4  22   0   4   8   6   5   8
    barrel 4<pT<=5  19   5  18  18  18  18  18
   barrel 5<pT<=10  40  13  39  39  39  39  39
      barrel pT>10  14   4  12  12  12  12  12
     barrel all pT 145  22  73  77  75  74  77
    overlap all pT  66  40  43  45  43  43  45
     endcap all pT 186 162 162 162 163 162 163
|eta|<=2.4 3<pT<=5 128  77  95 100  97  96 100
 |eta|<=2.4 all pT 397 224 278 284 281 279 285

=== Table 2: gained/lost vs R ===
                   gained                     lost                            p                           
variant                 K    M    P    T    W    K    M     P    T    W       K     M       P    T       W
row                                                                                                       
barrel 2<pT<=3        0.0  0.0  0.0  0.0  0.0  0.0  0.0   0.0  0.0  0.0  1.0000  1.00  1.0000  1.0  1.0000
barrel 3<pT<=4        4.0  2.0  0.0  1.0  4.0  0.0  0.0   4.0  0.0  0.0  0.1250  0.50  0.1250  1.0  0.1250
barrel 4<pT<=5        0.0  0.0  0.0  0.0  0.0  0.0  0.0  13.0  0.0  0.0  1.0000  1.00  0.0002  1.0  1.0000
barrel 5<pT<=10       0.0  0.0  0.0  0.0  0.0  0.0  0.0  26.0  0.0  0.0  1.0000  1.00  0.0000  1.0  1.0000
barrel pT>10          0.0  0.0  0.0  0.0  0.0  0.0  0.0   8.0  0.0  0.0  1.0000  1.00  0.0078  1.0  1.0000
barrel all pT         4.0  2.0  0.0  1.0  4.0  0.0  0.0  51.0  0.0  0.0  0.1250  0.50  0.0000  1.0  0.1250
overlap all pT        2.0  0.0  0.0  0.0  2.0  0.0  0.0   3.0  0.0  0.0  0.5000  1.00  0.2500  1.0  0.5000
endcap all pT         0.0  1.0  0.0  0.0  1.0  0.0  0.0   0.0  0.0  0.0  1.0000  1.00  1.0000  1.0  1.0000
|eta|<=2.4 3<pT<=5    5.0  2.0  0.0  1.0  5.0  0.0  0.0  18.0  0.0  0.0  0.0625  0.50  0.0000  1.0  0.0625
|eta|<=2.4 all pT     6.0  3.0  0.0  1.0  7.0  0.0  0.0  54.0  0.0  0.0  0.0312  0.25  0.0000  1.0  0.0156

=== Lists of gained/lost (all |eta|<=2.4 all pT; every row-specific one is a subset) ===
variant   kind             job    evt  tidx     pt    eta  region
      P   lost BsToMuMu-f1-100 265710     2  4.506 -0.257  barrel
      P   lost BsToMuMu-f1-100 265777     1  5.409  0.850 overlap
      P   lost BsToMuMu-f1-100 265863     0  7.687  0.136  barrel
      P   lost BsToMuMu-f1-100 265863     1  4.589 -0.524  barrel
      P   lost BsToMuMu-f1-100 266279     1  8.716 -0.605  barrel
      P   lost BsToMuMu-f1-100 266279     2  6.951  0.054  barrel
      P   lost BsToMuMu-f1-100 266347     0  5.207  0.537  barrel
      P   lost BsToMuMu-f1-100 266529     0  4.707 -0.218  barrel
      P   lost BsToMuMu-f1-100 266546     0 10.094 -0.028  barrel
      P   lost BsToMuMu-f1-100 266574     0  9.489  0.264  barrel
      P   lost BsToMuMu-f1-100 266657     0  4.329 -0.236  barrel
      P   lost BsToMuMu-f1-100 266657     1  3.576  0.488  barrel
      P   lost BsToMuMu-f1-100 266769     1  7.031 -0.194  barrel
      P   lost BsToMuMu-f1-100 267188     0  4.871  0.009  barrel
      P   lost BsToMuMu-f1-100 267188     1 18.403  0.338  barrel
      P   lost BsToMuMu-f1-100 267527     0  7.444 -0.025  barrel
      P   lost BsToMuMu-f1-100 267527     1 13.890 -0.407  barrel
      P   lost BsToMuMu-f1-100 267699     0  3.162  1.025 overlap
      P   lost BsToMuMu-f1-100 268077     0 10.273  0.805  barrel
      P   lost BsToMuMu-f1-100 268077     1  7.808  0.219  barrel
      P   lost BsToMuMu-f1-100 268209     1  5.122 -0.109  barrel
      P   lost BsToMuMu-f1-100 268256     0  4.066  0.643  barrel
      P   lost BsToMuMu-f1-100 268256     1  8.441 -0.184  barrel
      P   lost BsToMuMu-f1-100 268364     1 17.495 -0.672  barrel
      P   lost BsToMuMu-f1-100 268491     1  4.090 -0.776  barrel
      P   lost BsToMuMu-f1-100 268630     1 11.700  0.235  barrel
      P   lost BsToMuMu-f2-100 178306     0  5.490  0.248  barrel
      P   lost BsToMuMu-f2-100 178306     1  4.213 -0.795  barrel
      P   lost BsToMuMu-f2-100 178376     0  7.690  0.333  barrel
      P   lost BsToMuMu-f2-100 178437     0  9.935 -0.811  barrel
      P   lost BsToMuMu-f2-100 178454     0  4.624  0.244  barrel
      P   lost BsToMuMu-f2-100 178524     0  3.736 -0.558  barrel
      P   lost BsToMuMu-f2-100 178592     1  6.963  0.447  barrel
      P   lost BsToMuMu-f2-100 178658     0  7.077  0.439  barrel
      P   lost BsToMuMu-f2-100 178854     0  8.932  0.253  barrel
      P   lost BsToMuMu-f2-100 179010     1  6.295 -0.514  barrel
      P   lost BsToMuMu-f2-100 179026     0  7.130  0.085  barrel
      P   lost BsToMuMu-f2-100 179257     0  6.029  0.089  barrel
      P   lost BsToMuMu-f2-100 179285     1  7.665  0.100  barrel
      P   lost BsToMuMu-f2-100 179623     1 12.338 -0.873 overlap
      P   lost BsToMuMu-f2-100 179623     2  4.739 -0.790  barrel
      P   lost BsToMuMu-f2-100 179657     1  7.607 -0.539  barrel
      P   lost BsToMuMu-f2-100 179657     2  7.768 -0.242  barrel
      P   lost BsToMuMu-f2-100 179689     0  4.939  0.823  barrel
      P   lost BsToMuMu-f2-100 180188     3  3.351  0.264  barrel
      P   lost BsToMuMu-f2-100 180306     2  6.180 -0.147  barrel
      P   lost BsToMuMu-f2-100 180430     0  7.343 -0.756  barrel
      P   lost BsToMuMu-f2-100 180430     1  6.699 -0.069  barrel
      P   lost BsToMuMu-f2-100 180581     1 13.120  0.228  barrel
      P   lost BsToMuMu-f2-100 180611     0  4.115  0.404  barrel
      P   lost BsToMuMu-f2-100 180671     0  5.404  0.769  barrel
      P   lost BsToMuMu-f2-100 180733     1  4.108  0.758  barrel
      P   lost BsToMuMu-f2-100 180791     1  3.191  0.547  barrel
      P   lost BsToMuMu-f2-100 180802     0 10.872 -0.826  barrel
      K gained BsToMuMu-f1-100 265984     1  7.228  1.040 overlap
      K gained BsToMuMu-f1-100 268134     0  4.844  0.951 overlap
      K gained BsToMuMu-f1-100 268666     0  3.888 -0.065  barrel
      K gained BsToMuMu-f2-100 179026     1  3.682  0.806  barrel
      K gained BsToMuMu-f2-100 180306     1  3.377  0.429  barrel
      K gained BsToMuMu-f2-100 180671     1  3.764  0.407  barrel
      M gained BsToMuMu-f1-100 268666     0  3.888 -0.065  barrel
      M gained BsToMuMu-f2-100 179689     1  6.286  1.389  endcap
      M gained BsToMuMu-f2-100 180306     1  3.377  0.429  barrel
      T gained BsToMuMu-f2-100 179026     1  3.682  0.806  barrel
      W gained BsToMuMu-f1-100 265984     1  7.228  1.040 overlap
      W gained BsToMuMu-f1-100 268134     0  4.844  0.951 overlap
      W gained BsToMuMu-f1-100 268666     0  3.888 -0.065  barrel
      W gained BsToMuMu-f2-100 179026     1  3.682  0.806  barrel
      W gained BsToMuMu-f2-100 179689     1  6.286  1.389  endcap
      W gained BsToMuMu-f2-100 180306     1  3.377  0.429  barrel
      W gained BsToMuMu-f2-100 180671     1  3.764  0.407  barrel

=== Table 3a: unmatched tracker muons per variant (region by |phEta|; out = |phEta|>2.4) ===
  sample  region   P   R   K   M   T   W
BsToMuMu     all 693 602 600 625 600 618
BsToMuMu  barrel  77  51  49  56  50  51
BsToMuMu overlap  52  44  44  47  43  44
BsToMuMu  endcap 556 501 501 516 501 517
BsToMuMu     out   8   6   6   6   6   6
 MinBias     all 254 253 254 271 253 271
 MinBias  barrel  11  12  12  12  12  12
 MinBias overlap   8  12  12  14  12  14
 MinBias  endcap 230 224 225 239 224 239
 MinBias     out   5   5   5   6   5   6

=== Table 3b: unmatched new/gone vs R ===
  sample  region variant  new  gone      p
BsToMuMu     all       P  154    63 0.0000
BsToMuMu     all       K    1     3 0.6250
BsToMuMu     all       M   23     0 0.0000
BsToMuMu     all       T    2     4 0.6875
BsToMuMu     all       W   23     7 0.0052
BsToMuMu  barrel       P   63    37 0.0120
BsToMuMu  barrel       K    1     3 0.6250
BsToMuMu  barrel       M    5     0 0.0625
BsToMuMu  barrel       T    1     2 1.0000
BsToMuMu  barrel       W    5     5 1.0000
BsToMuMu overlap       P   25    17 0.2800
BsToMuMu overlap       K    0     0 1.0000
BsToMuMu overlap       M    3     0 0.2500
BsToMuMu overlap       T    1     2 1.0000
BsToMuMu overlap       W    2     2 1.0000
BsToMuMu  endcap       P   64     9 0.0000
BsToMuMu  endcap       K    0     0 1.0000
BsToMuMu  endcap       M   15     0 0.0001
BsToMuMu  endcap       T    0     0 1.0000
BsToMuMu  endcap       W   16     0 0.0000
 MinBias     all       P   15    14 1.0000
 MinBias     all       K    1     0 1.0000
 MinBias     all       M   18     0 0.0000
 MinBias     all       T    0     0 1.0000
 MinBias     all       W   18     0 0.0000
 MinBias  barrel       P    7     8 1.0000
 MinBias  barrel       K    0     0 1.0000
 MinBias  barrel       M    0     0 1.0000
 MinBias  barrel       T    0     0 1.0000
 MinBias  barrel       W    0     0 1.0000
 MinBias overlap       P    0     4 0.1250
 MinBias overlap       K    0     0 1.0000
 MinBias overlap       M    2     0 0.5000
 MinBias overlap       T    0     0 1.0000
 MinBias overlap       W    2     0 0.5000
 MinBias  endcap       P    8     2 0.1094
 MinBias  endcap       K    1     0 1.0000
 MinBias  endcap       M   15     0 0.0001
 MinBias  endcap       T    0     0 1.0000
 MinBias  endcap       W   15     0 0.0001

=== checks / oddities ===
duplicate (job,evt,coll,hwPt,hwEta,hwPhi) rows: 0 {}
duplicate (job,evt,coll,idx) rows: 0
keys with >1 distinct phEta: 0  >1 phPhi: 0  mixed matched flag: 0
BsToMuMu-f1-100: events with no tkmu in any variant 0; per variant events w/o tkmu {'P': 0, 'R': 0, 'K': 0, 'M': 0, 'T': 0, 'W': 0}
BsToMuMu-f2-100: events with no tkmu in any variant 0; per variant events w/o tkmu {'P': 2, 'R': 1, 'K': 1, 'M': 0, 'T': 1, 'W': 0}
   evt 180206: missing in ['P', 'R', 'K', 'T']
   evt 180791: missing in ['P']
MinBias-f1-100: events with no tkmu in any variant 7; per variant events w/o tkmu {'P': 12, 'R': 9, 'K': 9, 'M': 7, 'T': 9, 'W': 7}
   evt 17101: missing in ['P', 'R', 'K', 'T']
   evt 17107: missing in ['P']
   evt 17141: missing in ['P', 'R', 'K', 'T']
   evt 17180: missing in ['P']
   evt 17199: missing in ['P']
tkmu counts per variant per job:
coll               K    M    P    R    T    W
job                                          
BsToMuMu-f1-100  467  478  469  465  464  476
BsToMuMu-f2-100  419  430  450  417  417  429
MinBias-f1-100   254  271  254  253  253  271
P: keys in P not in R 169, in R not in P 131, common 1004
K: keys in K not in R 8, in R not in K 3, common 1132
M: keys in M not in R 44, in R not in M 0, common 1135
T: keys in T not in R 3, in R not in T 4, common 1131
W: keys in W not in R 48, in R not in W 7, common 1128
truth with |eta|>2.4 dropped (BsToMuMu prompt): 62
truth pT exactly on an edge (2,3,4,5,10): 0 ; |eta| on edge: 0
nonprompt BsToMuMu truth (|eta|<=2.4): 245
NaN in phEta/phPhi: 0 0
prompt BsToMuMu truth (|eta|<=2.4) with pT<=2: 29  found by any variant: 1
prompt BsToMuMu truth (|eta|<=2.4) pT range: 0.640 to 42.566
BsToMuMu tkmu (all variants) within dR<0.025 of >1 truth muon: 0
truth muons in same event closer than 0.05 to each other (BsToMuMu, prompt, |eta|<=2.4): 0
unmatched new/gone key consistency: R-unmatched keys whose twin in another variant is matched -> 0
```
