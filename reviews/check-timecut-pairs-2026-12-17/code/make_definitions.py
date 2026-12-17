"""Writes DEFINITIONS.md of the blind check of time window and pairs. The track section is taken unchanged from the check of 16 Dec. usage: make_definitions.py <old DEFINITIONS.md> <new DEFINITIONS.md>"""
import sys
old=open(sys.argv[1]).read(); a=old.index('## 1. Tracks'); b=old.index('## 2. The standalone muon'); sec=old[a:b].rstrip()
head='''# Definitions for the recompute of time window and muon pairs. Counts only. Angles in rad, lengths in cm, momenta in GeV, times in ns.
Files. files.txt, sample and ntuple (tree probe/t). Events. odd = evt % 2 == 1, even = evt % 2 == 0. Tables and cuts were made on even events, so odd events are the test. Report odd and even separately.
Two methods. Method A = stored_muons_<sample>.npz, array M, columns run lumi evt pt eta phi q dz, use pt > 3. All of them count as matched to L1. Method A exists for odd events only. Method B = section 1.
Regions by |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap above. L1 muons. l1tkfix_* with pt > 2.

'''
tail='''

Time window W. The time of a segment is ms_time + 0.174 for CSC and ms_time + 0.014 for DT. A DT time of exactly 0 or of -998 and below is no valid time. With W, a segment with a valid time outside +-12.5 cannot be used. Segments without a valid time stay. Do everything without W and with W.
Muons of method B
 M1 = rule U with an L1 match.
 M2 = rule U with an L1 match, or rule V (no L1 match asked).
 M3 = rule U, no L1 match asked. M4 = rule V, no L1 match asked.

## 2. Found and fakes
True muon: tp_* with tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 1. Found by a method if a muon of the method lies within dR < 0.05. Samples BsToMuMu and ZMM. Region from tp_eta.
MinBias. A muon of a method is real if a true muon lies within dR < 0.05. True muons here: tp_* with tp_pt > 2, and pumu_* with pumu_pt > 2 and pumu_bx == 0. Any other is fake.
Give found and fakes for A, and for M1 to M4 without and with W, by region, and the muons gained and lost with W.

## 3. Pairs
Options, each a list of muons per event. PA = method A. P1 = M1. P2 = M2. P3 = M3. P1, P2, P3 without and with W. A pair is allowed only if at least one of its two muons has an L1 match.
dz of a track = trk_dz. dz of method A = column dz.
Signal. Events of BsToMuMu and ZMM with exactly two true muons (section 2), these two of opposite charge. For each true muon take the nearest muon of the option in dR. The pair counts as found if both are within 0.05, they are two different muons, and the pair is allowed.
MinBias. An event counts if any allowed pair of muons of the option passes the cuts.
Cuts. Opposite charge of the two muons, and |dz1 - dz2| < Z. Z is the 99.5 percentile of |dz1 - dz2| of the found pairs of opposite charge of option P3 without W, BsToMuMu and ZMM together, even events. Derive Z yourself and use it. Then in addition mass between 4.5 and 6.5, and mass above 12. Mass from pt, eta, phi and the muon mass 0.10566.
Give for each option the number of signal events in the denominator, found after charge and dz, after each mass range, and the MinBias events after the same cuts.
'''
open(sys.argv[2],'w').write(head+sec+tail)
