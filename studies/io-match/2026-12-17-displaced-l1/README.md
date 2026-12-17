# Displaced muons, what each L1 requirement costs. 17 Dec 2026. NOT CHECKED
A. Yagil, 17 Dec, "I do not understand poiint 2. what does it mean L1 condition? what are the options?" Definitions in code/l1opt.py. Displaced gun, no pileup, odd events, N 4326. MinBias PU200, 5500 events, muon above 10 and above 20 GeV.
| L1 muon required | found | barrel | endcap | MinBias > 10 GeV | MinBias > 20 GeV |
|---|---|---|---|---|---|
| none | 91.7% | 87.7% | 95.6% | 0.71% (39) | 0.44% (24) |
| L1 standalone anywhere in the event | 77.9% | 86.7% | 67.6% | 0.11% (6) | 0.07% (4) |
| L1 standalone within 0.6 of ours | 66.4% | 82.2% | 54.8% | 0.02% (1) | 0.02% (1) |
| L1 standalone within 0.3 (used before) | 54.9% | 64.3% | 49.8% | 0.02% (1) | 0.02% (1) |
| L1 tracker muon | 0.2% | | | | |
The 0.3 is too tight. L1 gives phi at station 1, ours at the beam line. 1.0 gives 68.4%, and that is all there is, on 68.4% of the muons L1 has a standalone muon on that side. Above 30 GeV 75.1% with 0.3 and 76.7% with 0.6.
"Anywhere" is generous in this gun, the second muon of the event can give the L1 muon.
Without pileup in the gun. In MinBias above 3 GeV the wider 0.6 takes 28 events, 0.3 takes 1.
