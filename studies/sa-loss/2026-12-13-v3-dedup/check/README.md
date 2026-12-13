Independent check of the duplicate cleaning (fresh agent, Opus 5.5, report 13:14 PT 13 Dec 2026). Own code on the EDM outputs and the
probe-v7 truth, without the study's code, tables or numbers. Its own python re-run of the cleaner equals the EDM output in all 960
events for all variants. Agrees with the study on every number: duplicates barrel 27->19, 13->3, 4->2; overlap 29->22, 7->6, 4->2;
endcap unchanged; unmatched 94->59, 58->27, 26->19; BMTF SA 342->282, 167->118, 74->62; one ZMM muon lost (1:114:11356); the three
tolerances identical. KMTF and OMTF copies of one stub differ in integer coord1, coord2, quality; offline phi and region fields equal.
New: most removed "unmatched" BMTF SA lie within |dphi| < 0.1 of a truth muon (35/35, 30/31, 6/7) with eta of opposite sign
(31/35, 26/30, 5/6): wrong-eta BMTF duplicates of overlap muons, counted as fakes by the dR < 0.3 rule.
Raw outputs: result-*.txt, emulate.txt, diag2.txt, diag3.txt. Data pickles stay in the scratchpad check-dedup folder.
