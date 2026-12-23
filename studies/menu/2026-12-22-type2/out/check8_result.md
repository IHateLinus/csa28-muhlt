# Type 2 larger check, 22 Dec 2026, run 21:21-21:31 PT, NOT CHECKED by a blind reader
Code: MuhltPromptMuons V3 (b80f865), build menu-v1-type2-pre5, run_check8.sh at 7a365db. Output /ceph/users/yagil/muhlt/menu-v1-type2-pre5/check8-type2-7a365db.
C++: TYPE2=1 T2ALL=1 LOSTFIX=0 fixL1=1, all events, 8 jobs rc 0. Python: ref_type2.py on the probe-v15 ntuples of the same files, 8 jobs rc 0.

Compare (compare_type2.py, all 8 files): {'cpp': 176, 'py': 176, 'same': 176, 'onlycpp': 0, 'onlypy': 0, 'diff': 0, 'track_cpp': 47, 'track_py': 47}

Per file, C++ PROMPTMUONS line (type2 = type 2 muons written after the track chi2 cut and the type 4 overlap):
bs_01be2cce: PROMPTMUONS events 115 tracks 8061 segments 2811 pairs 68760 found 184 with L1 164 type2 1
bs_04ab7075: PROMPTMUONS events 135 tracks 9482 segments 3307 pairs 80261 found 200 with L1 184 type2 5
bs_0b990667: PROMPTMUONS events 112 tracks 8043 segments 2762 pairs 67104 found 177 with L1 159 type2 1
mb_0076f946: PROMPTMUONS events 100 tracks 6502 segments 1901 pairs 40599 found 14 with L1 11 type2 0
mb_00b88287: PROMPTMUONS events 100 tracks 6578 segments 1721 pairs 38865 found 15 with L1 12 type2 1
zmm_04966f16: PROMPTMUONS events 89 tracks 6147 segments 2187 pairs 50134 found 147 with L1 136 type2 0
zmm_06dce689: PROMPTMUONS events 91 tracks 6557 segments 2219 pairs 54772 found 158 with L1 146 type2 0
zmm_0a6e824d: PROMPTMUONS events 89 tracks 6284 segments 2216 pairs 52637 found 153 with L1 143 type2 1

Not compared with the python: the track chi2 cut and the overlap with type 4 after the search (47 standalones with a track give 9 type 2 muons).
