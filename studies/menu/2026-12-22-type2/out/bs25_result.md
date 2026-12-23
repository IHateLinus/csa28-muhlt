# Type 2 check on 25 more BsToMuMu files, 22 Dec 2026, run 21:37-21:53 PT, NOT CHECKED by a blind reader
Code: MuhltPromptMuons V3 (b80f865), build menu-v1-type2-pre5, run_bs25.sh at 8d7cb8f (files code/bs25_files.txt). Output /ceph/users/yagil/muhlt/menu-v1-type2-pre5/bs25-type2-8d7cb8f.
C++: TYPE2=1 T2ALL=1 LOSTFIX=0 fixL1=1, all events, 25 jobs rc 0, 2863 events. Python: ref_type2.py with the final list (track chi2 from the sa-with-track-v1 trackfit tables), 25 jobs rc 0.

Standalones (compare_type2.py): {'cpp': 799, 'py': 799, 'same': 799, 'onlycpp': 0, 'onlypy': 0, 'diff': 0, 'track_cpp': 173, 'track_py': 173}
Type 2 muons, after the track chi2 cut and the type 4 overlap (final_compare.py): {'cpp': 57, 'py': 57, 'same': 57, 'onlycpp': 0, 'onlypy': 0}

With the 8-file check (check8_result.md, 176 of 176 and 9 of 9) and the first check (54 of 54): 1029 of 1029 standalones, 233 with a track, 66 of 66 type 2 muons where the final step was compared (the first 3 files were compared before the final step existed).
