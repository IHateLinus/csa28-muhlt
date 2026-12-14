# How rare are tracks above 200 GeV with muon-station matches (14 Dec 2026). NOT CHECKED
His words ~14:10 PT: "in case we have a track of >200GeV and consistent muon hits, we pass it. These should be rare (need to check..".
General tracks pT > 200 GeV; stations = DT/CSC stations with a segment passing the seeded_io provisional cuts (pT > 15 cuts).
Code code/highpt_rare.py, run code/run.sh, table out/tracks_pt200.csv, printed counts in out/run.log.
Result [M]: no track other than a signal muon has even one matched station, in any sample: 0 of 41 such tracks
(MinBias 3 in 500 ev, signal-sample others 38 in 3369 ev). SingleMuPt1000 muons: 592 tracks > 200, 524 with >= 1 station, 512 with >= 2.
