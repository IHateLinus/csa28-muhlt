# Independent recomputation, blind part 4

Started Tue 15 Dec 2026 11:05 PT, report written 11:07 PT. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md 19932 bytes, dated 2026-12-15 08:08.

## What was done
I read only the input folder l1/ (45 BsToMuMu and 55 MinBias file pairs) and the matching .root files in the two truth folders (branches evt, tp_pt, tp_eta, tp_phi, tp_vx, tp_vy only). My own code is code/check.py and code/dups.py. All tables were computed from the definitions in the request. One thread, nice 19, CPU only. Peak memory 354 MB, run time 52 s.

Commands
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval $(scramv1 runtime -sh)
CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 nice -n 19 python3 .../check/code/check.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 nice -n 19 python3 .../check/code/dups.py

## Choices I made where the definitions left room
- Region edges are taken as barrel |eta| < 0.83, overlap 0.83 <= |eta| < 1.24, endcap 1.24 <= |eta| < 2.4. Only 3 prompt truth muons lie within 1e-4 of an edge, so this cannot matter.
- Found uses any tracker muon of the variant in the event, with no cut on its own eta, pT or quality.
- Table 3 "all" means all tracker muons with no eta cut (|phEta| goes up to 2.45). "barrel" means |phEta| < 0.83.
- In Table 3b a variant muon is "new" if no G muon at all (matched or not) has the same file, evt, hwPt, hwEta, hwPhi. "gone" is the mirror. Since every hw key carries identical phPt, phEta, phPhi in all variants (checked, 0 exceptions), a shared muon has the same matched status in both, so this reading and the reading "no unmatched G muon with the same key" give the same counts.
- Sign test is the exact two-sided binomial test with p = 0.5 on gained versus lost (scipy binomtest). p = 1 when both are 0. A printed p of 0 means below double precision (less than 1e-300).

## Odd things found
1. Duplicate rows. 588 tracker muon rows are exact copies of another row (same file, evt, coll and all columns), always in pairs, only in variants Q and Z: BsToMuMu 182 rows in Q and 182 in Z, MinBias 112 in Q and 112 in Z. No duplicates in D, G or H. They do not change Tables 1, 2 and 4 (found is "any muon"). They inflate Q and Z counts in Table 3. I show Table 3 both as read (each row counted) and with duplicates removed. Whoever produced the variants should check whether Q and Z emit the same muon twice.
2. Q and Z find more truth muons than G overall, and Q loses none in any cell (Q +89/-0, Z +97/-5 overall). They also have about 1800 more unmatched muons in BsToMuMu and about 1600 more in MinBias, compared with G, almost all of them new. 53 of Q's 89 gains are in the endcap, the largest endcap bin being 2-3 GeV (+23/-0).
3. D loses truth muons against G in barrel and overlap only (+14/-94 overall, p = 1e-15), and is identical to G in the endcap (+0/-0 in every endcap bin).
4. H is statistically indistinguishable from G in every cell (+8/-6 overall, p = 0.79).
5. Barrel efficiency for 2-3 GeV is 2/760 in G, which is what one expects since such muons barely reach the barrel muon stations. This is physics and is not a bug, as far as I can tell.
6. Table 4 has 14 truth muons (10 barrel, 4 overlap), all with pT between 3.2 and 5.2 GeV and none in the endcap. Of these 14, H finds 1, Q finds 2 and Z finds 3. The other 11 are found by D alone.
7. In Table 4, case 6527488a evt 36339, G has a tracker muon 0.032 away from the truth (just outside 0.025) with a different pT and eta word, while D, H and Z have a muon at 0.003. So that "D finds, G does not" case is a different track being picked, not a missing muon.

## Integrity checks, raw output (also in out/checks.txt and out/dups.txt)
- Every tkmu file has an events file, every tkmu evt is in its event list, all coll values are in {D,G,H,Q,Z}. (No warnings printed.)
- Each listed event has exactly one truth entry in its .root file (no "TRUTH entry mismatch" printed). Listed events: BsToMuMu 5087, MinBias 5479.
- All truth vector branches have equal length per entry (assert passed). No NaN.

```
[BsToMuMu] tkmu files 45 events files 45
[BsToMuMu] listed events total 5087
[MinBias] tkmu files 55 events files 55
[MinBias] listed events total 5479
truth muons total by sample {'BsToMuMu': 17752, 'MinBias': 2223}
tkmu rows by sample,coll {('BsToMuMu', 'D'): 22408, ('BsToMuMu', 'G'): 22460, ('BsToMuMu', 'H'): 22466, ('BsToMuMu', 'Q'): 24457, ('BsToMuMu', 'Z'): 24449, ('MinBias', 'D'): 14442, ('MinBias', 'G'): 14466, ('MinBias', 'H'): 14473, ('MinBias', 'Q'): 16129, ('MinBias', 'Z'): 16120}
tkmu rows sharing (file,evt,coll,hwPt,hwEta,hwPhi): 588
      run  lumi     evt coll  hwPt  hwEta  hwPhi  hwQual     phPt     phEta     phPhi    sample                                  file
876     1    86  266599    Q    77   3047   3637       1  2.40625  2.337020  2.789544  BsToMuMu  00916ac8-620f-4370-8ab7-ce7fa6aae2a3
877     1    86  266599    Q    77   3047   3637       1  2.40625  2.337020  2.789544  BsToMuMu  00916ac8-620f-4370-8ab7-ce7fa6aae2a3
880     1    86  266599    Z    77   3047   3637       1  2.40625  2.337020  2.789544  BsToMuMu  00916ac8-620f-4370-8ab7-ce7fa6aae2a3
881     1    86  266599    Z    77   3047   3637       1  2.40625  2.337020  2.789544  BsToMuMu  00916ac8-620f-4370-8ab7-ce7fa6aae2a3
2145    1    86  268491    Q    69   2171  -1993       7  2.15625  1.665136 -1.528612  BsToMuMu  00916ac8-620f-4370-8ab7-ce7fa6aae2a3
2146    1    86  268491    Q    69   2171  -1993       7  2.15625  1.665136 -1.528612  BsToMuMu  00916ac8-620f-4370-8ab7-ce7fa6aae2a3
2156    1    86  268491    Z    69   2171  -1993       7  2.15625  1.665136 -1.528612  BsToMuMu  00916ac8-620f-4370-8ab7-ce7fa6aae2a3
2157    1    86  268491    Z    69   2171  -1993       7  2.15625  1.665136 -1.528612  BsToMuMu  00916ac8-620f-4370-8ab7-ce7fa6aae2a3
4685    1    58  180967    Q   254    472  -2947      15  7.93750  0.362019 -2.260321  BsToMuMu  01be2cce-a64f-4fb8-b8a8-2afccad24c73
4686    1    58  180967    Q   254    472  -2947      15  7.93750  0.362019 -2.260321  BsToMuMu  01be2cce-a64f-4fb8-b8a8-2afccad24c73
4695    1    58  180967    Z   254    472  -2947      15  7.93750  0.362019 -2.260321  BsToMuMu  01be2cce-a64f-4fb8-b8a8-2afccad24c73
4696    1    58  180967    Z   254    472  -2947      15  7.93750  0.362019 -2.260321  BsToMuMu  01be2cce-a64f-4fb8-b8a8-2afccad24c73
6511    1    54  167227    Q    89  -2400  -3372       1  2.78125 -1.840777 -2.586292  BsToMuMu  04ab7075-1035-46b1-8cc6-9ef4d90d2ec1
6512    1    54  167227    Q    89  -2400  -3372       1  2.78125 -1.840777 -2.586292  BsToMuMu  04ab7075-1035-46b1-8cc6-9ef4d90d2ec1
6516    1    54  167227    Z    89  -2400  -3372       1  2.78125 -1.840777 -2.586292  BsToMuMu  04ab7075-1035-46b1-8cc6-9ef4d90d2ec1
6517    1    54  167227    Z    89  -2400  -3372       1  2.78125 -1.840777 -2.586292  BsToMuMu  04ab7075-1035-46b1-8cc6-9ef4d90d2ec1
9768    1    56  174070    Q   117   1236   2609       1  3.65625  0.948000  2.001078  BsToMuMu  0b990667-3cfc-45b3-a008-50b4614962ff
9769    1    56  174070    Q   117   1236   2609       1  3.65625  0.948000  2.001078  BsToMuMu  0b990667-3cfc-45b3-a008-50b4614962ff
9775    1    56  174070    Z   117   1236   2609       1  3.65625  0.948000  2.001078  BsToMuMu  0b990667-3cfc-45b3-a008-50b4614962ff
9776    1    56  174070    Z   117   1236   2609       1  3.65625  0.948000  2.001078  BsToMuMu  0b990667-3cfc-45b3-a008-50b4614962ff
fully identical tkmu rows: 588
hw keys with >1 distinct phPt/phEta/phPhi across variants: 0
NaN in tkmu: 0 NaN in truth: 0
tkmu |phEta| range 0.000767 2.449767 phPhi range -3.141593 3.140826
truth phi range -3.141479969024658 3.1415371894836426
prompt Bs truth pt>2 |eta|<2.4: 9353

=== Table 1: found k/n (k/n) ===
 region       pt    n                  D                  G                  H                  Q                  Z
 barrel    (2,3]  760     2/760 (0.0026)     2/760 (0.0026)     2/760 (0.0026)     3/760 (0.0039)     3/760 (0.0039)
 barrel    (3,4]  842   307/842 (0.3646)   342/842 (0.4062)   342/842 (0.4062)   345/842 (0.4097)   346/842 (0.4109)
 barrel    (4,5]  559   457/559 (0.8175)   465/559 (0.8318)   466/559 (0.8336)   471/559 (0.8426)   472/559 (0.8444)
 barrel   (5,10] 1056 1005/1056 (0.9517) 1015/1056 (0.9612) 1015/1056 (0.9612) 1023/1056 (0.9688) 1023/1056 (0.9688)
 barrel (10,inf]  330   312/330 (0.9455)   314/330 (0.9515)   314/330 (0.9515)   316/330 (0.9576)   316/330 (0.9576)
 barrel    all>2 3547 2083/3547 (0.5873) 2138/3547 (0.6028) 2139/3547 (0.6030) 2158/3547 (0.6084) 2160/3547 (0.6090)
overlap    (2,3]  342    34/342 (0.0994)    34/342 (0.0994)    34/342 (0.0994)    37/342 (0.1082)    37/342 (0.1082)
overlap    (3,4]  427   235/427 (0.5504)   244/427 (0.5714)   245/427 (0.5738)   249/427 (0.5831)   250/427 (0.5855)
overlap    (4,5]  262   220/262 (0.8397)   231/262 (0.8817)   231/262 (0.8817)   234/262 (0.8931)   234/262 (0.8931)
overlap   (5,10]  515   481/515 (0.9340)   485/515 (0.9417)   485/515 (0.9417)   490/515 (0.9515)   490/515 (0.9515)
overlap (10,inf]  151   144/151 (0.9536)   145/151 (0.9603)   145/151 (0.9603)   145/151 (0.9603)   145/151 (0.9603)
overlap    all>2 1697 1114/1697 (0.6565) 1139/1697 (0.6712) 1140/1697 (0.6718) 1155/1697 (0.6806) 1156/1697 (0.6812)
 endcap    (2,3]  855   712/855 (0.8327)   712/855 (0.8327)   712/855 (0.8327)   735/855 (0.8596)   735/855 (0.8596)
 endcap    (3,4]  975   858/975 (0.8800)   858/975 (0.8800)   858/975 (0.8800)   869/975 (0.8913)   869/975 (0.8913)
 endcap    (4,5]  654   600/654 (0.9174)   600/654 (0.9174)   600/654 (0.9174)   612/654 (0.9358)   612/654 (0.9358)
 endcap   (5,10] 1281 1227/1281 (0.9578) 1227/1281 (0.9578) 1227/1281 (0.9578) 1233/1281 (0.9625) 1233/1281 (0.9625)
 endcap (10,inf]  344   323/344 (0.9390)   323/344 (0.9390)   323/344 (0.9390)   324/344 (0.9419)   324/344 (0.9419)
 endcap    all>2 4109 3720/4109 (0.9053) 3720/4109 (0.9053) 3720/4109 (0.9053) 3773/4109 (0.9182) 3773/4109 (0.9182)
    all    (2,3] 1957  748/1957 (0.3822)  748/1957 (0.3822)  748/1957 (0.3822)  775/1957 (0.3960)  775/1957 (0.3960)
    all    (3,4] 2244 1400/2244 (0.6239) 1444/2244 (0.6435) 1445/2244 (0.6439) 1463/2244 (0.6520) 1465/2244 (0.6529)
    all    (4,5] 1475 1277/1475 (0.8658) 1296/1475 (0.8786) 1297/1475 (0.8793) 1317/1475 (0.8929) 1318/1475 (0.8936)
    all   (5,10] 2852 2713/2852 (0.9513) 2727/2852 (0.9562) 2727/2852 (0.9562) 2746/2852 (0.9628) 2746/2852 (0.9628)
    all (10,inf]  825   779/825 (0.9442)   782/825 (0.9479)   782/825 (0.9479)   785/825 (0.9515)   785/825 (0.9515)
    all    all>2 9353 6917/9353 (0.7395) 6997/9353 (0.7481) 6999/9353 (0.7483) 7086/9353 (0.7576) 7089/9353 (0.7579)

=== Table 2: gained/lost vs G, sign-test p ===
variant                            D              H                  Q                  Z
region  pt                                                                               
barrel  (2,3]              +0/-0 p=1      +0/-0 p=1          +1/-0 p=1          +1/-0 p=1
        (3,4]      +4/-39 p=3.11e-08      +4/-4 p=1       +3/-0 p=0.25      +7/-3 p=0.344
        (4,5]         +6/-14 p=0.115      +2/-1 p=1     +6/-0 p=0.0312     +8/-1 p=0.0391
        (5,10]      +0/-10 p=0.00195      +0/-0 p=1    +8/-0 p=0.00781    +8/-0 p=0.00781
        (10,inf]         +0/-2 p=0.5      +0/-0 p=1        +2/-0 p=0.5        +2/-0 p=0.5
        all>2     +10/-65 p=5.15e-11      +6/-5 p=1  +20/-0 p=1.91e-06  +26/-4 p=5.95e-05
overlap (2,3]              +0/-0 p=1      +0/-0 p=1       +3/-0 p=0.25       +3/-0 p=0.25
        (3,4]        +3/-12 p=0.0352      +2/-1 p=1     +5/-0 p=0.0625     +7/-1 p=0.0703
        (4,5]      +0/-11 p=0.000977      +0/-0 p=1       +3/-0 p=0.25       +3/-0 p=0.25
        (5,10]         +1/-5 p=0.219      +0/-0 p=1     +5/-0 p=0.0625     +5/-0 p=0.0625
        (10,inf]           +0/-1 p=1      +0/-0 p=1          +0/-0 p=1          +0/-0 p=1
        all>2      +4/-29 p=1.09e-05      +2/-1 p=1  +16/-0 p=3.05e-05  +18/-1 p=7.63e-05
endcap  (2,3]              +0/-0 p=1      +0/-0 p=1  +23/-0 p=2.38e-07  +23/-0 p=2.38e-07
        (3,4]              +0/-0 p=1      +0/-0 p=1  +11/-0 p=0.000977  +11/-0 p=0.000977
        (4,5]              +0/-0 p=1      +0/-0 p=1  +12/-0 p=0.000488  +12/-0 p=0.000488
        (5,10]             +0/-0 p=1      +0/-0 p=1     +6/-0 p=0.0312     +6/-0 p=0.0312
        (10,inf]           +0/-0 p=1      +0/-0 p=1          +1/-0 p=1          +1/-0 p=1
        all>2              +0/-0 p=1      +0/-0 p=1  +53/-0 p=2.22e-16  +53/-0 p=2.22e-16
all     (2,3]              +0/-0 p=1      +0/-0 p=1  +27/-0 p=1.49e-08  +27/-0 p=1.49e-08
        (3,4]       +7/-51 p=2.4e-09      +6/-5 p=1  +19/-0 p=3.81e-06  +25/-4 p=0.000104
        (4,5]      +6/-25 p=0.000878      +2/-1 p=1  +21/-0 p=9.54e-07  +23/-1 p=2.98e-06
        (5,10]     +1/-15 p=0.000519      +0/-0 p=1  +19/-0 p=3.81e-06  +19/-0 p=3.81e-06
        (10,inf]        +0/-3 p=0.25      +0/-0 p=1       +3/-0 p=0.25       +3/-0 p=0.25
        all>2     +14/-94 p=1.01e-15  +8/-6 p=0.791  +89/-0 p=3.23e-27  +97/-5 p=3.46e-23

=== Table 3a: unmatched tracker muons (unmatched of total) ===
  sample region              D              G              H              Q              Z
BsToMuMu    all 15423 of 22408 15395 of 22460 15399 of 22466 17236 of 24457 17225 of 24449
BsToMuMu barrel   1165 of 3248   1134 of 3272   1129 of 3268   1328 of 3506   1319 of 3499
 MinBias    all 14435 of 14442 14459 of 14466 14466 of 14473 16121 of 16129 16112 of 16120
 MinBias barrel     867 of 869     871 of 873     870 of 872     997 of 999     989 of 991

=== Table 3b: unmatched new/gone vs G ===
  sample region variant  unm_var  unm_G  new  gone            p
BsToMuMu    all       D    15423  15395  146   118 9.638044e-02
BsToMuMu    all       H    15399  15395   27    23 6.718110e-01
BsToMuMu    all       Q    17236  15395 1821    13 0.000000e+00
BsToMuMu    all       Z    17225  15395 1831    34 0.000000e+00
BsToMuMu barrel       D     1165   1134  101    70 2.150654e-02
BsToMuMu barrel       H     1129   1134   12    17 4.582583e-01
BsToMuMu barrel       Q     1328   1134  189     1 2.434244e-55
BsToMuMu barrel       Z     1319   1134  195    16 2.723230e-40
 MinBias    all       D    14435  14459   38    62 2.097874e-02
 MinBias    all       H    14466  14459   25    18 3.603777e-01
 MinBias    all       Q    16121  14459 1626     2 0.000000e+00
 MinBias    all       Z    16112  14459 1635    20 0.000000e+00
 MinBias barrel       D      867    871   24    28 6.778086e-01
 MinBias barrel       H      870    871    7     8 1.000000e+00
 MinBias barrel       Q      997    871  118     0 6.018531e-36
 MinBias barrel       Z      989    871  118     8 3.163316e-26

=== Table 4: prompt Bs truth pt>2 found by D not by G ===
                                file    evt       pt       eta       phi  region   f_H   f_Q   f_Z
04ab7075-1035-46b1-8cc6-9ef4d90d2ec1 165865 4.858383 -0.061822  2.521922  barrel False False False
0bbc0a64-ddcf-4f04-a787-f61ab6cde008 307847 3.831979  0.475752 -1.038540  barrel False False False
15f11709-0cff-4067-8d40-f9a5cb2a6743 225938 4.056721  0.200648  2.701541  barrel False False False
15f11709-0cff-4067-8d40-f9a5cb2a6743 227166 3.908869 -0.643918  2.269959  barrel False False False
16bc7ed4-9eab-4fe4-a4ff-01de35f32a23 283760 3.505114  0.937927 -0.146449 overlap False False False
3ba2e1ca-00fd-4130-bccf-44a8022bf3d7 232546 4.044028 -0.231188 -0.537425  barrel False  True  True
3ba2e1ca-00fd-4130-bccf-44a8022bf3d7 232814 3.804664 -0.458341  2.952873  barrel False False False
4a57b49c-cfe3-4a29-bdcd-fde6e6018f55  50693 4.165427  0.391009 -1.619562  barrel False False False
4cac69aa-3c69-41bb-bbe9-d2438a0d3722 196519 3.635685  0.835405  3.069069 overlap False False False
4decc8e0-1bac-4de3-b179-3788d5895629 239684 3.251449  0.652705 -0.779422  barrel False False False
55a60eb3-0c5d-46a8-870b-f7748ecf5218 230140 4.221986  0.141633 -1.476875  barrel False  True  True
55cd60c1-2c98-4197-86a3-de9407518436 305344 3.524867  0.931180 -0.505384 overlap False False False
64c3e8d9-6c00-4398-b792-8404c70ec1b0   5594 5.128914 -0.914642 -1.295651 overlap False False False
6527488a-6a3a-410c-bca5-a340fdfc59d5  36339 4.363581 -0.221087  0.318158  barrel  True False  True
-- 04ab7075-1035-46b1-8cc6-9ef4d90d2ec1 evt 165865 pt 4.858 eta -0.0618: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual  phPt    phEta    phPhi       dR
   D   156    -83   3287      15 4.875 -0.06366 2.521097 0.002014
-- 0bbc0a64-ddcf-4f04-a787-f61ab6cde008 evt 307847 pt 3.832 eta 0.4758: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual    phPt    phEta     phPhi       dR
   D   123    617  -1356      15 3.84375 0.473233 -1.040039 0.002932
-- 15f11709-0cff-4067-8d40-f9a5cb2a6743 evt 225938 pt 4.057 eta 0.2006: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual    phPt    phEta    phPhi      dR
   D   135    267   3516      15 4.21875 0.204786 2.696738 0.00634
-- 15f11709-0cff-4067-8d40-f9a5cb2a6743 evt 227166 pt 3.909 eta -0.6439: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual    phPt     phEta    phPhi       dR
   D   123   -837   2960       1 3.84375 -0.641971 2.270292 0.001975
-- 16bc7ed4-9eab-4fe4-a4ff-01de35f32a23 evt 283760 pt 3.505 eta 0.9379: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual    phPt    phEta     phPhi       dR
   D   113   1223   -191      15 3.53125 0.938029 -0.146495 0.000112
-- 3ba2e1ca-00fd-4130-bccf-44a8022bf3d7 evt 232546 pt 4.044 eta -0.2312: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual  phPt     phEta     phPhi       dR
   D   128   -297   -703       3   4.0 -0.227796 -0.539194 0.003825
   Q   128   -297   -703       1   4.0 -0.227796 -0.539194 0.003825
   Z   128   -297   -703       1   4.0 -0.227796 -0.539194 0.003825
-- 3ba2e1ca-00fd-4130-bccf-44a8022bf3d7 evt 232814 pt 3.805 eta -0.4583: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual    phPt     phEta    phPhi       dR
   D   123   -594   3845       1 3.84375 -0.455592 2.949078 0.004686
-- 4a57b49c-cfe3-4a29-bdcd-fde6e6018f55 evt 50693 pt 4.165 eta 0.3910: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual  phPt    phEta     phPhi       dR
   D   132    507  -2114       3 4.125 0.388864 -1.621418 0.002836
-- 4cac69aa-3c69-41bb-bbe9-d2438a0d3722 evt 196519 pt 3.636 eta 0.8354: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual   phPt    phEta    phPhi       dR
   D   114   1094   4006      15 3.5625 0.839087 3.072564 0.005076
-- 4decc8e0-1bac-4de3-b179-3788d5895629 evt 239684 pt 3.251 eta 0.6527: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual  phPt    phEta     phPhi      dR
   D   104    857  -1019      15  3.25 0.657311 -0.781563 0.00508
-- 55a60eb3-0c5d-46a8-870b-f7748ecf5218 evt 230140 pt 4.222 eta 0.1416: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual    phPt    phEta     phPhi       dR
   D   137    184  -1929       7 4.28125 0.141126 -1.479524 0.002697
   Q   137    184  -1929      15 4.28125 0.141126 -1.479524 0.002697
   Z   137    184  -1929      15 4.28125 0.141126 -1.479524 0.002697
   Q   126     75  -1879      15 3.93750 0.057524 -1.441175 0.091372
   Z   126     75  -1879      15 3.93750 0.057524 -1.441175 0.091372
-- 55cd60c1-2c98-4197-86a3-de9407518436 evt 305344 pt 3.525 eta 0.9312: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual    phPt    phEta     phPhi       dR
   D   115   1207   -663       1 3.59375 0.925757 -0.508515 0.006262
-- 64c3e8d9-6c00-4398-b792-8404c70ec1b0 evt 5594 pt 5.129 eta -0.9146: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual   phPt     phEta     phPhi       dR
   D   166  -1188  -1692      15 5.1875 -0.911185 -1.297748 0.004044
-- 6527488a-6a3a-410c-bca5-a340fdfc59d5 evt 36339 pt 4.364 eta -0.2211: tkmu within dR<0.1
coll  hwPt  hwEta  hwPhi  hwQual    phPt     phEta    phPhi       dR
   D   140   -292    415      15 4.37500 -0.223961 0.318301 0.002878
   H   140   -292    415      15 4.37500 -0.223961 0.318301 0.002878
   Z   140   -292    415      15 4.37500 -0.223961 0.318301 0.002878
   G   129   -329    421      15 4.03125 -0.252340 0.322903 0.031611
   Q   129   -329    421      15 4.03125 -0.252340 0.322903 0.031611
```

## Table 3 with duplicate rows removed, and edge checks
```
dup rows by sample,coll: {('BsToMuMu', 'Q'): 182, ('BsToMuMu', 'Z'): 182, ('MinBias', 'Q'): 112, ('MinBias', 'Z'): 112}
max multiplicity: 2
dup rows unmatched: {('BsToMuMu', 'Q'): 122, ('BsToMuMu', 'Z'): 122, ('MinBias', 'Q'): 112, ('MinBias', 'Z'): 112}
dup rows barrel: {('BsToMuMu', 'Q'): 38, ('BsToMuMu', 'Z'): 38, ('MinBias', 'Q'): 16, ('MinBias', 'Z'): 16}

Table 3a deduplicated
  sample region              D              G              H              Q              Z
BsToMuMu    all 15423 of 22408 15395 of 22460 15399 of 22466 17175 of 24366 17164 of 24358
BsToMuMu barrel   1165 of 3248   1134 of 3272   1129 of 3268   1320 of 3487   1311 of 3480
 MinBias    all 14435 of 14442 14459 of 14466 14466 of 14473 16065 of 16073 16056 of 16064
 MinBias barrel     867 of 869     871 of 873     870 of 872     989 of 991     981 of 983

Table 3b deduplicated
  sample region variant  new  gone            p
BsToMuMu    all       D  146   118 9.638044e-02
BsToMuMu    all       H   27    23 6.718110e-01
BsToMuMu    all       Q 1793    13 0.000000e+00
BsToMuMu    all       Z 1803    34 0.000000e+00
BsToMuMu barrel       D  101    70 2.150654e-02
BsToMuMu barrel       H   12    17 4.582583e-01
BsToMuMu barrel       Q  187     1 9.635020e-55
BsToMuMu barrel       Z  193    16 9.308329e-40
 MinBias    all       D   38    62 2.097874e-02
 MinBias    all       H   25    18 3.603777e-01
 MinBias    all       Q 1608     2 0.000000e+00
 MinBias    all       Z 1617    20 0.000000e+00
 MinBias barrel       D   24    28 6.778086e-01
 MinBias barrel       H    7     8 1.000000e+00
 MinBias barrel       Q  118     0 6.018531e-36
 MinBias barrel       Z  118     8 3.163316e-26
truth |eta| within 1e-4 of 0.83 : 1  tkmu |phEta| within 1e-4: 0
truth |eta| within 1e-4 of 1.24 : 2  tkmu |phEta| within 1e-4: 0
truth |eta| within 1e-4 of 2.4 : 0  tkmu |phEta| within 1e-4: 54
truth pt exactly at bin edges: 0
```

## Files
- code: /ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part4/check/code/check.py, dups.py
- tables: out/t1_eff.csv, t2_gainlost.csv, t3_newgone.csv (as read), t4_D_not_G.csv
- per object: out/prompt_bs_truth_found.csv (one row per prompt truth muon with found flags per variant), out/tkmu_flagged.csv (every tracker muon with unmatched and barrel flags), out/truth_muons.csv

## Caveats
- I have no reference numbers, so this is a recomputation only. Differences from the main study would come from the choices listed above, the duplicate rows, or bugs on either side.
- The n in Tables 1 and 2 is identical for all variants by construction (one truth set). The sign-test p values in Table 2 are not corrected for the 25 cells times 4 variants tested.
