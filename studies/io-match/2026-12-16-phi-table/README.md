# Two points of the blind check, the bend table of MB1 and MB2 and a time window on the segments of our tracks. 16 Dec 2026. NOT CHECKED
1. Bend. Our crossing in MB1 and MB2 is off along the bend by up to 6 cm, opposite for the two charges. Terms u, u^3, u^4, u^5 (u = 1/pT) in place of u, u^2, u^3 cure it, MB1 above 20 GeV from -1.6, 2.7 (median, half width) to 0.1, 0.3 cm on even events (out/phifit.log).
2. Time. Segments more than 12.5 ns from their crossing are dropped, window and offsets as for the standalone, not tuned.
Cuts derived again on even events, scale 0.95. Muons found / fakes, fixed L1, BsToMuMu and 2750 MinBias events. Window rows of "no L1 asked, 1 station" equal the blind check (288 and 326 fakes).
| | odd, trigger | odd, all muons, decided rule | even, trigger | even, all muons, decided rule |
|---|---|---|---|---|
| z table, in use | 2981 / 167 | 3203 / 450 | 2950 / 180 | 3148 / 463 |
| z table + window | 2975 / 150 | 3191 / 198 | 2940 / 164 | 3128 / 229 |
| new bend | 2965 / 160 | 3181 / 439 | 2923 / 164 | 3107 / 443 |
| new bend + window | 2962 / 142 | 3170 / 190 | 2917 / 151 | 3093 / 216 |
Trigger = rule and L1 match. Decided rule = one station in barrel and overlap and two in the endcap with L1 match, two stations without.
The window pays. The new bend does not, it acts as a tighter cut, because the expected error shrinks with the offset. Not adopted, a comparison at equal fakes with a wider scale was not made.
Caveat. Segment times are from simulation and may be too good. Release, trigger form, odd 2927 / 259.
