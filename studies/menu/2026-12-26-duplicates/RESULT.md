# Duplicate fix oneMuonPerL1, tests of 26 Dec 2026. NOT CHECKED by a second reader.
MuhltPromptMuons V4, default off. Of the type 1 muons on one L1 tracker muon that share a segment, one is kept: more valid hits, tie lower chi2/ndof (his go 15:09 PT).
Module-only: muons and the filters of Mu50, Mu37_Mu27 and TriMu remade on stored inputs. BsToMuMu and EtaBToJpsiJpsi inputs made by inputs_cfg.py. No full menu job.
Option off = stored muons in every event with inputs. Per sample: out/cmp_*.txt, each removed pair: out/choice_*.txt.
Removed: tt-bar 6, QCD mu 80-120 5, Z' 2, Bs 1 in 500 events, none elsewhere (Z to mumu, W, QCD mu 50-80, EtaB 206 events). Close real pairs tt-bar 7580 and 5466 and QCD mu 299303 are kept.
Only path decision that changes: TriMu, tt-bar 7598 (33 to 32 accepts in 3000 events).
Weak point: "more hits" keeps the wrong track in 3 of 9 clear pairs (QCD 330114, 330263, tt-bar 352). "Nearer to the L1 muon" is wrong in 1 of 9 (tt-bar 352). Too few to separate the two. The other 5 pairs (321939, 323916, 772, 4029, 6645) have no clear generator match for either track. Pairs judged by eye from out/choice_*.txt.
