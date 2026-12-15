# Independent recomputation, blind part 3

Time 2026-12-15 09:04 PT. Model Opus 5.5 (claude-opus-5-5). Skill file how-ayagil-works SKILL.md, 19932 bytes, dated 2026-12-15 08:08.

## What was done
I wrote my own code from the definitions in the request only. I opened nothing in the muhlt study folders, nothing under btag or hgcal, and no other folder under /ceph/users/yagil than the input folder and the two truth folders named in the request (6 branches read). No git, nothing deleted. One thread, nice 19, peak memory 254 MB, Part A wall time 21 s.

Code is in check/code (partA.py, partB.py, xcheck.py). Raw outputs are in check/out (partA.txt, partB.txt, xcheck.txt, the table CSVs, and per-object tables truth_found.csv, tkmu_unmatched.csv, per_muon_flags.csv).

Commands
```
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
nice -n 19 python3 .../check/code/partB.py
nice -n 19 python3 .../check/code/partA.py
nice -n 19 python3 .../check/code/xcheck.py
```

## How I read the definitions
- The truth tree has one entry per event with vector branches (one vector element per truth muon). "Exactly one entry per listed event" was checked on the tree entries.
- Found uses any tracker muon of the variant in the event, of any pT and region. The region of a truth muon comes from tp_eta.
- Unmatched uses all truth muons in the event, of any pT, origin and eta (main table 3). I also give tables 3-alt with truth restricted to |tp_eta| < 2.4, because the request says to drop such truth. Only BsToMuMu "all" changes, by 59 R muons and by 4 muons in M and W new. Barrel and MinBias are identical.
- Barrel for tracker muons uses |phEta| < 0.83. For new and gone, the muon is in the barrel by its own phEta. The same-muon key includes hwEta, so both copies share phEta.
- new = an unmatched variant muon whose key (file, evt, hwPt, hwEta, hwPhi) is not among any R muons (matched or not). gone = an unmatched R muon whose key is not among any muons of the variant.
- Sign test is the exact two-sided binomial test with p = 0.5 on gained + lost (scipy binomtest), p = 1 when both are 0. A printed p = 0 is below double precision (under 1e-300).
- Part B gained = U_K true and U_R false, lost = U_R true and U_K false. The same for IO.
- Pt bins in Part A are (lo, hi] with tp_pt > 2. In Part B they are [lo, hi) on tp_pt >= 3. trk_ok needs trk_pt > 3 as stated.

## Part A raw output (checks, tables 1, 2, 3)
```
CHECKS
BsToMuMu: 45 files, 5087 listed events
MinBias: 55 files, 5479 listed events
tracker muons sharing (file,evt,hwPt,hwEta,hwPhi) within the same variant: 0
tkmu per variant and sample:
coll          K      M      P      R      T      W
sample                                            
BsToMuMu  22460  23392  23350  22408  22382  23354
MinBias   14466  15253  14322  14442  14408  15215

TABLE 1 found counts (k), n = prompt BsToMuMu truth muons
 region       pt    n    P    R    K    M    T    W
 barrel    (2,3]  760    3    2    2    3    2    2
 barrel    (3,4]  842   78  307  342  315  309  343
 barrel    (4,5]  559  163  457  465  463  457  468
 barrel   (5,10] 1056  399 1005 1015 1013 1005 1021
 barrel (10,inf)  330   99  312  314  314  312  316
 barrel    all>2 3547  742 2083 2138 2108 2085 2150
overlap    (2,3]  342   34   34   34   34   34   34
overlap    (3,4]  427  201  235  244  242  241  252
overlap    (4,5]  262  204  220  231  223  221  232
overlap   (5,10]  515  426  481  485  485  482  490
overlap (10,inf)  151  118  144  145  144  143  144
overlap    all>2 1697  983 1114 1139 1128 1121 1152
 endcap    (2,3]  855  714  712  712  729  712  729
 endcap    (3,4]  975  858  858  858  865  858  865
 endcap    (4,5]  654  600  600  600  611  600  611
 endcap   (5,10] 1281 1228 1227 1227 1233 1227 1233
 endcap (10,inf)  344  323  323  323  324  323  324
 endcap    all>2 4109 3723 3720 3720 3762 3720 3762
    all    (2,3] 1957  751  748  748  766  748  765
    all    (3,4] 2244 1137 1400 1444 1422 1408 1460
    all    (4,5] 1475  967 1277 1296 1297 1278 1311
    all   (5,10] 2852 2053 2713 2727 2731 2714 2744
    all (10,inf)  825  540  779  782  782  778  784
    all    all>2 9353 5448 6917 6997 6998 6926 7064

TABLE 2 gained/lost vs R
 region       pt variant    n  found_R  found_v  gained  lost         p
 barrel    (2,3]       P  760        2        3       2     1         1
 barrel    (2,3]       K  760        2        2       0     0         1
 barrel    (2,3]       M  760        2        3       1     0         1
 barrel    (2,3]       T  760        2        2       0     0         1
 barrel    (2,3]       W  760        2        2       0     0         1
 barrel    (3,4]       P  842      307       78       7   236  1.33e-60
 barrel    (3,4]       K  842      307      342      39     4  3.11e-08
 barrel    (3,4]       M  842      307      315       8     0   0.00781
 barrel    (3,4]       T  842      307      309       3     1     0.625
 barrel    (3,4]       W  842      307      343      40     4  1.71e-08
 barrel    (4,5]       P  559      457      163       5   299  1.31e-81
 barrel    (4,5]       K  559      457      465      14     6     0.115
 barrel    (4,5]       M  559      457      463       6     0    0.0312
 barrel    (4,5]       T  559      457      457       1     1         1
 barrel    (4,5]       W  559      457      468      17     6    0.0347
 barrel   (5,10]       P 1056     1005      399       1   607 1.15e-180
 barrel   (5,10]       K 1056     1005     1015      10     0   0.00195
 barrel   (5,10]       M 1056     1005     1013       8     0   0.00781
 barrel   (5,10]       T 1056     1005     1005       1     1         1
 barrel   (5,10]       W 1056     1005     1021      17     1  0.000145
 barrel (10,inf)       P  330      312       99       0   213  1.52e-64
 barrel (10,inf)       K  330      312      314       2     0       0.5
 barrel (10,inf)       M  330      312      314       2     0       0.5
 barrel (10,inf)       T  330      312      312       0     0         1
 barrel (10,inf)       W  330      312      316       4     0     0.125
 barrel    all>2       P 3547     2083      742      15  1356         0
 barrel    all>2       K 3547     2083     2138      65    10  5.15e-11
 barrel    all>2       M 3547     2083     2108      25     0  5.96e-08
 barrel    all>2       T 3547     2083     2085       5     3     0.727
 barrel    all>2       W 3547     2083     2150      78    11  1.37e-13
overlap    (2,3]       P  342       34       34       1     1         1
overlap    (2,3]       K  342       34       34       0     0         1
overlap    (2,3]       M  342       34       34       0     0         1
overlap    (2,3]       T  342       34       34       0     0         1
overlap    (2,3]       W  342       34       34       0     0         1
overlap    (3,4]       P  427      235      201       5    39  1.41e-07
overlap    (3,4]       K  427      235      244      12     3    0.0352
overlap    (3,4]       M  427      235      242       7     0    0.0156
overlap    (3,4]       T  427      235      241       8     2     0.109
overlap    (3,4]       W  427      235      252      20     3  0.000488
overlap    (4,5]       P  262      220      204       2    18  0.000402
overlap    (4,5]       K  262      220      231      11     0  0.000977
overlap    (4,5]       M  262      220      223       3     0      0.25
overlap    (4,5]       T  262      220      221       2     1         1
overlap    (4,5]       W  262      220      232      13     1   0.00183
overlap   (5,10]       P  515      481      426       3    58  3.29e-14
overlap   (5,10]       K  515      481      485       5     1     0.219
overlap   (5,10]       M  515      481      485       4     0     0.125
overlap   (5,10]       T  515      481      482       1     0         1
overlap   (5,10]       W  515      481      490      10     1    0.0117
overlap (10,inf)       P  151      144      118       0    26  2.98e-08
overlap (10,inf)       K  151      144      145       1     0         1
overlap (10,inf)       M  151      144      144       0     0         1
overlap (10,inf)       T  151      144      143       0     1         1
overlap (10,inf)       W  151      144      144       1     1         1
overlap    all>2       P 1697     1114      983      11   142  3.54e-30
overlap    all>2       K 1697     1114     1139      29     4  1.09e-05
overlap    all>2       M 1697     1114     1128      14     0  0.000122
overlap    all>2       T 1697     1114     1121      11     4     0.118
overlap    all>2       W 1697     1114     1152      44     6  3.24e-08
 endcap    (2,3]       P  855      712      714       2     0       0.5
 endcap    (2,3]       K  855      712      712       0     0         1
 endcap    (2,3]       M  855      712      729      17     0  1.53e-05
 endcap    (2,3]       T  855      712      712       0     0         1
 endcap    (2,3]       W  855      712      729      17     0  1.53e-05
 endcap    (3,4]       P  975      858      858       0     0         1
 endcap    (3,4]       K  975      858      858       0     0         1
 endcap    (3,4]       M  975      858      865       7     0    0.0156
 endcap    (3,4]       T  975      858      858       0     0         1
 endcap    (3,4]       W  975      858      865       7     0    0.0156
 endcap    (4,5]       P  654      600      600       0     0         1
 endcap    (4,5]       K  654      600      600       0     0         1
 endcap    (4,5]       M  654      600      611      11     0  0.000977
 endcap    (4,5]       T  654      600      600       0     0         1
 endcap    (4,5]       W  654      600      611      11     0  0.000977
 endcap   (5,10]       P 1281     1227     1228       1     0         1
 endcap   (5,10]       K 1281     1227     1227       0     0         1
 endcap   (5,10]       M 1281     1227     1233       6     0    0.0312
 endcap   (5,10]       T 1281     1227     1227       0     0         1
 endcap   (5,10]       W 1281     1227     1233       6     0    0.0312
 endcap (10,inf)       P  344      323      323       0     0         1
 endcap (10,inf)       K  344      323      323       0     0         1
 endcap (10,inf)       M  344      323      324       1     0         1
 endcap (10,inf)       T  344      323      323       0     0         1
 endcap (10,inf)       W  344      323      324       1     0         1
 endcap    all>2       P 4109     3720     3723       3     0      0.25
 endcap    all>2       K 4109     3720     3720       0     0         1
 endcap    all>2       M 4109     3720     3762      42     0  4.55e-13
 endcap    all>2       T 4109     3720     3720       0     0         1
 endcap    all>2       W 4109     3720     3762      42     0  4.55e-13
    all    (2,3]       P 1957      748      751       5     2     0.453
    all    (2,3]       K 1957      748      748       0     0         1
    all    (2,3]       M 1957      748      766      18     0  7.63e-06
    all    (2,3]       T 1957      748      748       0     0         1
    all    (2,3]       W 1957      748      765      17     0  1.53e-05
    all    (3,4]       P 2244     1400     1137      12   275  4.34e-66
    all    (3,4]       K 2244     1400     1444      51     7   2.4e-09
    all    (3,4]       M 2244     1400     1422      22     0  4.77e-07
    all    (3,4]       T 2244     1400     1408      11     3    0.0574
    all    (3,4]       W 2244     1400     1460      67     7  2.12e-13
    all    (4,5]       P 1475     1277      967       7   317  4.17e-84
    all    (4,5]       K 1475     1277     1296      25     6  0.000878
    all    (4,5]       M 1475     1277     1297      20     0  1.91e-06
    all    (4,5]       T 1475     1277     1278       3     2         1
    all    (4,5]       W 1475     1277     1311      41     7  6.24e-07
    all   (5,10]       P 2852     2713     2053       5   665 4.56e-190
    all   (5,10]       K 2852     2713     2727      15     1  0.000519
    all   (5,10]       M 2852     2713     2731      18     0  7.63e-06
    all   (5,10]       T 2852     2713     2714       2     1         1
    all   (5,10]       W 2852     2713     2744      33     2  3.67e-08
    all (10,inf)       P  825      779      540       0   239  2.26e-72
    all (10,inf)       K  825      779      782       3     0      0.25
    all (10,inf)       M  825      779      782       3     0      0.25
    all (10,inf)       T  825      779      778       0     1         1
    all (10,inf)       W  825      779      784       6     1     0.125
    all    all>2       P 9353     6917     5448      29  1498         0
    all    all>2       K 9353     6917     6997      94    14  1.01e-15
    all    all>2       M 9353     6917     6998      81     0  8.27e-25
    all    all>2       T 9353     6917     6926      16     7    0.0931
    all    all>2       W 9353     6917     7064     164    17  2.26e-31

TABLE 3a unmatched tracker muons (truth of any pT, origin, eta)
  sample region  unm_P  unm_R  unm_K  unm_M  unm_T  unm_W
BsToMuMu    all  17833  15423  15395  16322  15388  16218
BsToMuMu barrel   1910   1165   1134   1269   1121   1169
 MinBias    all  14317  14435  14459  15246  14401  15208
 MinBias barrel    788    867    871    941    831    885

TABLE 3b new/gone vs R
  sample region variant  unm_R  unm_v  new  gone         p
BsToMuMu    all       P  15423  17833 3832  1422 2.13e-251
BsToMuMu barrel       P   1165   1910 1602   857  1.17e-51
BsToMuMu    all       K  15423  15395  118   146    0.0964
BsToMuMu barrel       K   1165   1134   70   101    0.0215
BsToMuMu    all       M  15423  16322  900     1 1.07e-268
BsToMuMu barrel       M   1165   1269  104     0  9.86e-32
BsToMuMu    all       T  15423  15388   63    98   0.00718
BsToMuMu barrel       T   1165   1121   21    65  2.15e-06
BsToMuMu    all       W  15423  16218 1020   225 3.69e-121
BsToMuMu barrel       W   1165   1169  156   152     0.864
 MinBias    all       P  14435  14317 1094  1212    0.0148
 MinBias barrel       P    867    788  561   640    0.0244
 MinBias    all       K  14435  14459   62    38     0.021
 MinBias barrel       K    867    871   28    24     0.678
 MinBias    all       M  14435  15246  812     1 2.98e-242
 MinBias barrel       M    867    941   74     0  1.06e-22
 MinBias    all       T  14435  14401   42    76   0.00224
 MinBias barrel       T    867    831   15    51  1.01e-05
 MinBias    all       W  14435  15208  884   111 3.78e-150
 MinBias barrel       W    867    885   90    72     0.181

TABLE 3a-alt unmatched, truth restricted to |eta|<2.4
  sample region  unm_P  unm_R  unm_K  unm_M  unm_T  unm_W
BsToMuMu    all  17892  15482  15454  16385  15447  16281
BsToMuMu barrel   1910   1165   1134   1269   1121   1169
 MinBias    all  14317  14435  14459  15246  14401  15208
 MinBias barrel    788    867    871    941    831    885

TABLE 3b-alt
  sample region variant  unm_R  unm_v  new  gone         p
BsToMuMu    all       P  15482  17892 3832  1422 2.13e-251
BsToMuMu barrel       P   1165   1910 1602   857  1.17e-51
BsToMuMu    all       K  15482  15454  118   146    0.0964
BsToMuMu barrel       K   1165   1134   70   101    0.0215
BsToMuMu    all       M  15482  16385  904     1  6.7e-270
BsToMuMu barrel       M   1165   1269  104     0  9.86e-32
BsToMuMu    all       T  15482  15447   63    98   0.00718
BsToMuMu barrel       T   1165   1121   21    65  2.15e-06
BsToMuMu    all       W  15482  16281 1024   225 5.11e-122
BsToMuMu barrel       W   1165   1169  156   152     0.864
 MinBias    all       P  14435  14317 1094  1212    0.0148
 MinBias barrel       P    867    788  561   640    0.0244
 MinBias    all       K  14435  14459   62    38     0.021
 MinBias barrel       K    867    871   28    24     0.678
 MinBias    all       M  14435  15246  812     1 2.98e-242
 MinBias barrel       M    867    941   74     0  1.06e-22
 MinBias    all       T  14435  14401   42    76   0.00224
 MinBias barrel       T    867    831   15    51  1.01e-05
 MinBias    all       W  14435  15208  884   111 3.78e-150
 MinBias barrel       W    867    885   90    72     0.181
```

## Part B raw output (checks, tables 4, 5, 6)
```
CHECKS
per_muon rows 13763; dup (sample,file,evt,tp_index): 0
tp_pt min 2.0090; max |tp_eta| 2.3998
trk<0 count 68; trk<0 with any of io,B,in_R,in_K nonzero: 0
io values [0, 1]
B values [0, 1]
in_R values [0, 1]
in_K values [0, 1]
same track shared by two truth muons (sample,file,evt,trk>=0): 0
minbias events 5500; dup (file,ev): 0; dup (file,evt): 0; files 55
minbias tracks 7927; dup (file,ev,trk): 0
tracks whose (file,ev,evt) is not in events: 0; track pt min 2.000
minbias objects K-only 6, R-only 1, sign p 0.125

TABLE 4
        sample    n  U_R  U_K  gained  lost         p  IO_R  IO_K  IO_gained  IO_lost      IO_p   OI
      BsToMuMu 7396 5846 5864      23     5 0.0009122  5520  5560         46        6 1.033e-08 3367
EtaBToJpsiJpsi  462  376  377       1     0         1   349   352          3        0      0.25  246
SingleMuPt1000  844  825  825       0     0         1   799   799          0        0         1  754
     Upsilon1S  564  510  513       3     0      0.25   479   483          4        0     0.125  414
       WToMuNu  650  640  640       0     0         1   615   615          0        0         1  617
           ZMM 1246 1222 1222       0     0         1  1171  1171          0        0         1 1185
  ZpToMM_m6000  457  442  442       0     0         1   423   423          0        0         1  418

TABLE 5 BsToMuMu
 region    pt   n  U_R  U_K  gained  lost       p
 barrel [3,4) 842  139  146       8     1 0.03906
 barrel [4,5) 559  377  383       9     3   0.146
overlap [3,4) 427  126  128       3     1   0.625
overlap [4,5) 262  208  209       1     0       1
 endcap [3,4) 975  827  827       0     0       1
 endcap [4,5) 654  606  606       0     0       1

TABLE 6 MinBias
input  objects_all  per_event_all  objects_barrel  per_event_barrel  n_events
    R         1267         0.2304             192           0.03491      5500
    K         1272         0.2313             196           0.03564      5500
```

## Cross-check between the two inputs (xcheck.py, raw output, first lines of the long list)
```
_merge
both          9353
right_only       2
left_only        0
Name: count, dtype: int64
                                           file    evt  idx  tp_index  pt    tp_pt  eta    tp_eta  vx  vy
8918  6527488a-6a3a-410c-bca5-a340fdfc59d5.root  36835  NaN         0 NaN  2.66810  NaN -0.061884 NaN NaN
8919  6527488a-6a3a-410c-bca5-a340fdfc59d5.root  36835  NaN         1 NaN  2.78307  NaN  0.076373 NaN NaN
max |dpt| 4.997558593800022e-05 max |deta| 4.999809265049393e-06
l1 BsToMuMu files 45 union files 45 union evts 4915
minbias union vs l1 events {'both': 5479, 'left_only': 21, 'right_only': 0}
_merge     file                                     
left_only  00cea687-4097-4b75-807f-d15f58deee6f.root    1
           04fc9639-3c8c-4389-af27-51963a000552.root    1
           05cd29df-00a9-43d9-a910-ad6c3642b6b7.root    2
           06ae579f-2381-4319-a3dd-3c79188b2db3.root    1
           06d0098d-3fe8-46c3-aaa7-74ae19ca9823.root    1
           06fbd1ed-388b-4c02-82e4-3b8dc1262eaa.root    1
           07207041-8112-4d59-80f1-5ce942823bb0.root    1
           0774f6b9-ea64-4174-a26d-b873dcf74498.root    1
           0787d81b-9f7a-482d-bc81-a98f4c989752.root    1
           078ebcc5-abc2-495c-92c0-e37c5d40aecf.root    1
           08813cdf-cfc2-4a1d-a87c-72f9c85347c3.root    1
           08bd158a-2b56-4ded-8a32-da16d5378246.root    1
           0a1a9f0e-9263-437a-8c5d-6b01a3521452.root    1
           0d35e859-f649-4854-864c-eb01af9c693a.root    1
           0d957fe9-a9c8-4ad1-9ef6-88b54274c4b6.root    2
           0df3b44d-9a2f-45bb-b1b8-da93fa36fce3.root    2
           0e849ceb-f0ed-495d-a116-b6deca498d7b.root    1
           0f79e9a8-241c-4947-9737-31fb61a70423.root    1
... (one or two missing events in each of the remaining files, 21 in total)
```

## Checks and what they show
- Every listed event has exactly one truth tree entry, in all 100 files. No tracker muon has an event outside its file's list. No unknown variant label. No two tracker muons share the same key within one variant.
- Per prompt BsToMuMu truth muon, my table and union/per_muon.csv agree on 9353 muons, with pT and eta equal within 5e-5. per_muon.csv has 2 more, both in file 6527488a-6a3a-410c-bca5-a340fdfc59d5, evt 36835 (tp_index 0 and 1). That event is not in the L1 event list for that file, so Part A has n = 9353 and Part B's BsToMuMu sample has 9355 before the tp_pt >= 3 cut.
- union/minbias_events.csv has 5500 events. The L1 MinBias event lists have 5479. All 5479 are in the union list, and 21 union events (one or two per file) are absent from the L1 lists. Table 6 divides by 5500 as the request says. The union L1 flags for those 21 events cannot come from the Part A L1 files, so how in_R and in_K were set there is not known to me.
- per_muon.csv: no duplicate muons, tp_pt from 2.009, |tp_eta| below 2.4, 68 muons with no track and none of them with a flag set, no track shared by two truth muons. MinBias tracks: no duplicates, all events in the event list, track pt from 2.0.

## Things worth noting (plain observations, no interpretation of the variants)
- Variant P finds far fewer prompt BsToMuMu muons than R in barrel and overlap (all pT > 2: 5448 vs 6917, 29 gained, 1498 lost) and has more unmatched muons in BsToMuMu (17833 vs 15423), but fewer in MinBias (14317 vs 14435).
- Variant M only adds to R. Gained 81, lost 0 in efficiency, and 900 new vs 1 gone unmatched in BsToMuMu, 812 vs 1 in MinBias. W behaves like K in the barrel and like M in the endcap (endcap gains of W and M are identical, 42 and 42, per bin equal too).
- Variant T is close to R. In the barrel it has fewer unmatched muons (gone 65, new 21 in BsToMuMu, p = 2e-6; 51 vs 15 in MinBias, p = 1e-5) with no efficiency loss (5 gained, 3 lost).
- K gains in barrel and overlap efficiency (94 gained, 14 lost overall) while its unmatched muons change little (BsToMuMu all 118 new, 146 gone, p = 0.10; MinBias all 62 new, 38 gone, p = 0.02).
- Barrel (2,3] has almost no found muons in any variant (2 or 3 out of 760). 
- Part B: U_K over U_R in BsToMuMu, 23 gained and 5 lost (p = 9e-4). 21 of the 23 gains are in barrel and overlap at tp_pt 3 to 5, and the endcap at 3 to 5 does not change. Other samples change by at most 3 muons. MinBias union objects rise from 1267 to 1272 (0.2304 to 0.2313 per event), 6 K-only and 1 R-only (p = 0.125).
- Small cells (for example barrel (2,3], all cells with gained + lost below about 10) should be read as counts.

## Caveats
- The unmatched definition with or without the |eta| < 2.4 truth cut changes BsToMuMu "all" by about 60 muons per variant. Both versions are given. The choice is his.
- I was told nothing about the variants, and I have no other numbers to compare with.
