Model claude-opus-5-5. Skill how-ayagil-works SKILL.md, 19932 bytes, file date 1980-01-01 (the sync sets that date).

# Independent recompute of time window and muon pairs

All numbers are measured by my own code from the inputs folder and the 110 ntuples. Odd events are the test. No expected number was given to me.

## 1. Main points
- My vector code and my one-by-one code agree on everything, on all 110 files.
- Z = 0.713 cm, from 1285 found pairs of opposite charge, even events. The bootstrap band is 0.65 to 0.735. Six pairs lie above Z.
- W removes many fakes and few true muons. Odd MinBias fakes go 857 to 288 for M3, 450 to 198 for M2, 416 to 166 for M4, 167 to 150 for M1. The true muon loss in BsToMuMu is 17, 12, 29 and 6 of 3720. No true muon is lost in ZMM for M1, M2, M3, and 2 of 649 for M4.
- W gives most for muons without an L1 match. With an L1 match asked (M1) it changes little.
- A is empty in a whole class of events. No A row exists in any event whose highest L1 muon is below 3.5 GeV (0 of 1899 MinBias, 0 of 363 BsToMuMu, 0 of 34 ZMM odd events with the highest L1 muon below 3.49). B runs in those events, and finds M1 muons in 86, 98 and 0 of them. The definitions do not say this. The plain A against B tables in section 4 are therefore not like for like.
- In the same events (highest L1 muon at 3.5 GeV or more) M1 and A find the same number of true muons within errors (BsToMuMu 2905 against 2927, -22 +- 12). M1 has 112 fakes against 259. In all events M1 looks better by 1.5 +- 0.4 %, and that comes from the events where A has nothing.
- On BsToMuMu pairs P1 is below PA, 868 against 894 events after the mass cut, -26 +- 9, about 3 sigma.
- M3 with W finds 222 +- 19 more true muons than A in the same BsToMuMu events (3149 against 2927 of 3488), with 171 against 259 fakes. This compares no L1 condition with an L1 condition.
- The MinBias pair counts after charge and dz are 3 to 17 events of 2750. They do not rank A against B, and show only that W removes events (P3 from 17 to 7, P2 from 12 to 7 in odd events).
- In the mass ranges the MinBias counts are 0 to 4. They say nothing about which option is better.

## 2. Commands
In check/code, after `source setup.sh`.
- Pilot. `python3 stage1_match.py <sample> <file> <out>` and the same with `slow`, first file of each sample.
- Full. `setsid nohup bash run_all.sh`, 10 processes, one thread each, nice 19, about 2 minutes. Log in check/log/run_all.log.
- `python3 gate.py 3.4999`, and `checks4.py` to `checks7.py` for the gate of A. Their output is in check/out. explore.py only printed to the screen.
- `python3 cmp.py`, `python3 stage2_counts.py`, `python3 stage2_slow.py`, `python3 explore.py`, `python3 checks.py`, `python3 checks2.py`, `python3 make_report.py`.
- Nothing was deleted. My first script was called select.py, which hid a Python module of that name. I renamed it. No result came from the failed start.

## 3. Cross-check of the two codes
- Station match. 12,495,392 decisions (track, station, without or with W) on all 110 files. 78,167 of them are matches. 0 disagree.
- Counts. A second one-by-one version of sections 2 and 3 gives the same Z and 360 of 360 equal counts.
- Limit. Both versions were written by me from the same reading of the definitions, and the station match versions share the reading of the csv and npz files. The check finds coding slips. It does not find a wrong reading.

## 4. Muons, section 2
Errors. Binomial for efficiency. For fakes the square root of the sum over events of (fakes in the event) squared. For differences the paired error on the same events.

@@FB@@
@@FZ@@
@@KO@@
Effect of W. W can only remove muons, so nothing can be gained.

@@WL@@
Options against method A.

@@VA@@
Even events, the events the tables were made on.

@@FBE@@
@@FZE@@
@@KE@@
Odd and even agree within the errors. There is no sign that the cuts are fitted to the even events.

## 5. Pairs, section 3
The denominators are 1365 (odd) and 1371 (even) BsToMuMu events, 254 and 228 ZMM events. The last bin of BsToMuMu and the Bs bin of ZMM are empty by physics.

@@PO@@
@@PD@@
@@PE@@
## 6. Readings of unclear points
- D index. The order of the regions and of ptbin in D is not written. I took barrel, overlap, endcap and the order of the pT list.
- Edges. pT bins and regions include their lower edge.
- |trk_eta| above 2.6 uses bin 51. No selected muon is there, so the reading does not matter.
- Valid time. The rule is written for DT only, so every CSC time counts as valid. No CSC segment has 0 or -998, so the reading does not matter. The test for a DT time of 0 or -998 is on the stored time, before adding 0.014.
- Two stations means two different s. DT 1 and CSC 1 count as two.
- Fakes in the region of the muon eta, true muons in the region of tp_eta.
- Section 2 does not ask for the same charge or for two different muons. I did not either.
- MinBias truth has no cut on where the muon was made. Muons from decays in flight count as real. If truth is limited to within 1 cm of the beam, 11 of 199 real muons of A become fakes, 23 of 253 for M1, 29 of 285 for M3 with W.
- Z is taken with linear interpolation, from allowed pairs. Without the L1 condition Z is 0.712. With the next higher or lower pair it is 0.719 or 0.704.
- Z of 0.735 changes no odd count. Z of 0.65 changes P3 in MinBias from 17 to 13, and its mass above 12 count from 4 to 1.

## 7. What a reader should know
Conditions that are not equal between A and B
- Event gate of A. How I found it. M1 gains 87 and loses 16 against A in BsToMuMu events with one true muon, and gains 49 and loses 66 in events with two. The same low muon is found by A only when another L1 muon of the event is above 3.5 GeV. The lowest leading L1 pT of any event with an A row is 3.50 GeV. I think A starts only when the event has an L1 muon of at least 3.5 GeV (inferred). Method B has no such condition. Either ask it of both, or say on the result that B also runs where A does not. The table below has the main counts with the same gate on both. File same_event_gate_odd.csv.

@@GT@@
- L1. A asks for an L1 match. M2, M3 and M4 do not. Only M1 asks for L1 per muon like A. The gain of M2 and M3 over A mixes a different muon selection with dropping L1. In BsToMuMu odd, M3 minus M1 is 312 muons, M1 minus A is 54 (in the same events -22).
- Pairs. All muons of A count as matched to L1, so PA is in effect two L1 muons. P1 is the same. P2 and P3 accept one L1 muon and one without. Compare PA with P1 for the method, and P1 with P2 and P3 for the L1 condition.
- The L1 statement for A is confirmed. 3680 of 3709 A muons in BsToMuMu have an l1tkfix muon above 2 GeV within 0.025, and 3707 within 0.3. For the other L1 list in the ntuple (l1tk) it is only 2858. A was evidently run on l1tkfix, the same list as B.
- Time. W is applied to B only. The inputs do not say whether A uses any time information. A against B with W may therefore compare unequal use of time.
- Muon |eta|. A has no muon above 2.4 among its MinBias fakes. B has 15 of 857 (M3) and 2 of 288 (M3 with W). Small.
- A exists for odd events only, so it has no even cross-check. The edge at 3.5 GeV described above is the only pattern of missing events I found.

The time window
- The time window is as good as the simulated times. For matched segments of true muons in BsToMuMu the middle 68 % is -3.1 to 3.8 ns in CSC and -3.6 to 2.4 ns in DT. About 2 % of CSC (302 of 15392) and 2.7 % of DT (218 of 8214) lie outside the window. The window is wide compared with the core. Data may have worse times or other offsets, which this sample cannot show.
- The corrections +0.174 and +0.014 ns are negligible next to 12.5 ns.
- In MinBias 71 % of the matched CSC segments on tracks that are not real muons are outside the window (4652 of 6588), and 55 % in DT (443 of 799). That is why W works. The loss of true muons is nearly all in the barrel and overlap.
- 2901 of 63020 DT segments with phi have no valid time and stay. This is small.

The pair counts
- One MinBias event of 2750 is 0.036 % of crossings. Read as one crossing each at about 30 MHz, one event is about 11 kHz (inferred). Counts of 1 to 4 events have errors of 50 to 100 %. Many more MinBias events are needed before a pair option is chosen on rate.
- Z is set by BsToMuMu alone (0.723 there, 0.055 in ZMM). 0.7 cm is loose. With 0.2 cm P3 with W keeps 923 of 1057 signal events in BsToMuMu and goes from 7 to 5 MinBias events. This is a choice for A. Yagil, I changed nothing.
- Z comes from six pairs above the cut. Its band moves the P3 MinBias count by several events.
- The dz cut is made on P3 and then used for all options including A. The dz of A agrees with the dz of the nearest track (68 % within 0.0001 cm in BsToMuMu), so this is fair.
- After charge and dz every option has 2 MinBias muon pairs with both muons real (odd events). All other passing pairs have at least one fake.

The tables
- D repeats the same values in many places, for example DT station 3 with 8.86 and 19.37 for several pT bins and regions. They look like stand-in values where there were few muons. Above 200 GeV the DT 1 and 2 angle cuts are 22 to 70 sigma, so there is in effect no angle cut. The samples have too few such muons to tell whether this matters.
- The chamber numbers, stations and rings of chambers.csv agree with the ntuple for all 1.18 million segments.
- All efficiencies include tracks that were not found. 3683 of 3720 true muons in BsToMuMu odd have a global track above 3 GeV within 0.05. That is the ceiling for B.

Not done. I did not check how the tables and cuts were made, or what A does inside. I did not test real data, other pileup, or displaced muons. This sample asks for muons within 1 cm of the beam.
