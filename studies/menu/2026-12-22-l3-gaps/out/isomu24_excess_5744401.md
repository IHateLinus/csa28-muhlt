# Study B, IsoMu24 events passed with our muons and failed with the release muons. 22 Dec 2026. NOT CHECKED.

Request: the master, 22 Dec 23:21 PT. Offline, on the stored study B outputs (/ceph/users/yagil/muhlt/studyB-5744401), no new jobs.
Code: code/isomu24_excess.py, code/dump_isomu24_order.py. Per-event lines: out/isomu24_excess_5744401.txt. Path module order: out/isomu24_order_R.txt.

## The two paths are not the same path
- Release HLT_IsoMu24_FromL1TkMuon, after the L3 pT filter at 24 GeV, applies four isolation filters in turn:
  - ECAL PF-cluster isolation / pT < 0.41;
  - HCAL PF-cluster isolation / pT < 0.40;
  - HGCAL layer-cluster isolation, cut 4.70;
  - regional track isolation, cut 0.07.
- Our side (the master's switch menu, HM_MUHLT=switch, HM_MUHLTM1=1) applies one isolation filter, muhltIso025:
  - barrel (|eta| < 1.5): our track isolation < 0.25;
  - endcap: our track isolation < 0.15 and HGCAL sumSub / pT < 0.738.
- There is no ECAL or HCAL isolation on our side. This is gap 2 of the L3 gaps plan, the subject of MD-2.

## The 20 events
- Counts: QCD MuEnr 50-80: 4, QCD MuEnr 80-120: 6, ZMM: 3, TTbar: 7. There are 0 events the other way in every sample.
- Same muon. In 19 of 20, the release has an L3 candidate within dR 0.01 of our muon, with pT within 2%. In 1 (TTbar, a non-prompt muon from a Bs), the release has no L3 muon there and its path stops at the L3 pT filter.
- Generator match of our muon:
  - QCD: 10 of 10 not prompt, all from B hadrons;
  - ZMM: 3 of 3 prompt, from the Z;
  - TTbar: 2 prompt, from the W, and 5 not prompt.

Where the release path stopped (the TriggerResults index):

| release filter that failed | QCD 50-80 | QCD 80-120 | ZMM | TTbar | all |
|---|---|---|---|---|---|
| ECAL isolation 0.41 | 0 | 4 | 0 | 3 | 7 |
| HCAL isolation 0.40 | 0 | 1 | 1 | 0 | 2 |
| HGCAL isolation 4.70 | 2 | 0 | 1 | 0 | 3 |
| track isolation 0.07 | 2 | 1 | 1 | 3 | 7 |
| L3 pT filter (no release muon) | 0 | 0 | 0 | 1 | 1 |
| all | 4 | 6 | 3 | 7 | 20 |

## What it means
- In QCD, 5 of the 10 extra events are muons the release rejects with ECAL or HCAL isolation (barrel), which our path does not apply. Calorimeter isolation as in MD-2 (B1, the release ECAL and HCAL clusters) would act on these 5 [I: if our cut rejects them like the release cut].
- The other 5 QCD events fail the release HGCAL isolation (2, endcap, release sum 143 and 162 GeV, passed by our HGCAL cut on the subtracted sum) or the release track isolation (3, our track isolation 0.00 to 0.22, below our cut 0.25). MD-2 does not touch these.
- In ZMM and TTbar, 5 of the 10 extra events are prompt muons from Z or W that the release rejects. These are efficiency gains on our side at the same time as the QCD excess. The study B samples are too small to set the operating point (10 events).

## Not done
- The release ECAL, HCAL and track isolation values are not stored in the study B outputs, only the HGCAL map. The values for these 20 events need a small rerun with those maps kept (about 20 events). That is a new job, so it waits for the master's word.
- No blind recompute yet (see the message to the master).
