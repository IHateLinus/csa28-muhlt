# Today's HLT muons against the new chain, one change at a time. 15 Dec 2026, 16:53 PT. NOT CHECKED
Asked by A. Yagil, "lets summarize where we are and look at the overall picture w a PROPER comparison", then "compare every thing at once, given the stated conditions and maintaining fair comparison".
Same odd events, same muons, same pT cut (3 GeV), same rule for found (dR 0.05) and for fake. Definitions in the header of code/compare.py. Output out/run.log, out/summary.csv, out/cells.csv (all samples, regions and pT bins).

| | L1 | muons found of 3720 | fakes per MinBias event | real muons per event |
|---|---|---|---|---|
| today's HLT | as released | 2176, 58% | 0.079 +- 0.006 | 0.053 |
| new | as released | 2175, 58% | 0.043 +- 0.004 | 0.070 |
| new | barrel eta fixed | 2794, 75% | 0.047 +- 0.004 | 0.084 |
| new | none | 3015, 81% | 0.145 +- 0.007 | 0.091 |

- With the same L1 both find the same number of muons, in every signal sample.
- New uses the release propagation with the pull cut and the direction cut (x and y, q = 0.98). Our own matching performs the same without the direction cut, the two were not run together.
- The L1 fix here is the barrel eta fix only. Today's HLT was not rerun with it.
- 330 of the 398 fakes without L1 are in the endcap.
- Time is not compared. Our own chain has not run as one job.
