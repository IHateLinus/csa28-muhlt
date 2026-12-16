# Ntuple version 15, pilot. Segment time (15 Dec 2026). NOT CHECKED
Version 14 plus three branches, ms_time, ms_timez, ms_nhitphi. Code code/probe-v15 (header says what each holds), build area /ceph/users/yagil/muhlt/v15, outputs /ceph/users/yagil/muhlt/probe-v15-pilot.
Pilot. One BsToMuMu and one MinBias file, 100 events each. All 215 old branches are identical to the v14 production files (out/compare-bs.txt, out/compare-mb.txt).
Cost per file of 100 events. 5.2 minutes, 2.6 GB, 14 MB.

Is the time real.
- CSC. CSCSegment::time() is the mean of the strip and wire times of the hits. The HLT rechits are made with timing corrections on. Filled for every segment.
- DT. t0 of the segment, from a fit of a common drift time offset (DTSegmentUpdator::calculateT0corr). The HLT config does not name the switch computeT0Seg, its default in DTMeantimerPatternReco4D.cc is true, so it is filled. It is only stored, the segment itself is not corrected. No usable value in 54 of 1110 segments with a phi view.

Result, code/seg_time.py, out/seg_time.log, out/segment_time.png. Small numbers. In-time muons sit at 0 within about 5 ns, other crossings at multiples of 25 ns, in DT and CSC.
The window is set and tested on the same 200 events. -7.2 to 5.9 ns holds 99% of 144 in-time candidates (142).
Unclaimed candidates above 5 GeV. 47 of 47 muons of other crossings removed, 11 of 14 candidates without a muon removed, 1 of 5 real in-time muons lost. With +-12.5 ns the same, and 0 of 5 lost.
The full production is not started, it needs the go of A. Yagil.
