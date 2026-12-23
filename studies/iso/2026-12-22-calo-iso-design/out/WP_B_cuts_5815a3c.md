# Isolation working point B: release R03 tracks at 97 % prompt efficiency, cut values (23 Dec 2026), NOT CHECKED

Decision: A. Yagil 23 Dec 11:44 PT, "good call", relayed by the HLT menu session (working point B, release R03 tracks at 97 %, ROC roc_b1_5815a3c).
Source: out/roc_b1_5815a3c.txt (lines "track R03 only 0.97-even cut"), the same cuts as out/b1_scan_5815a3c.md rows "track R03 | 0.97". Code code/roc_b1.py, code/ana_b1.py.
Variable: isolationR03().sumPt / muon pT of muhltGlobalMuons (release offline track definition). Cut: pass if below. Set on even events, measured on odd events.

| Leg | Region (HLT muon eta) | Cut | Prompt eff, odd | Background rejection, odd |
|---|---|---|---|---|
| IsoMu24 (filter muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25) | barrel abs(eta) < 1.5 | 0.0891 | 678/707 | 82/87 |
| IsoMu24 | endcap 1.5 <= abs(eta) < 2.4 | 0.1005 | 332/345 | 19/22 |
| IsoMu20 (filter muhltL3crIsoL1TkSingleMu18f20TrkIso0p25) | barrel abs(eta) < 1.5 | 0.1047 | 730/754 | 128/136 |
| IsoMu20 | endcap 1.5 <= abs(eta) < 2.1 | 0.1266 | 255/261 | 32/35 |

The ROC has no other regions. Mu17_TrkIsoVVL_Mu8_TrkIsoVVL (cut 0.4) is not covered by this ROC.
