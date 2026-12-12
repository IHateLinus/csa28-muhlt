# muhlt STATE

Last updated: 12 Dec 2026 13:31 PT (session on cgpu-1)

## What muhlt is about
An alternative path for muon reconstruction at HLT, in A. Yagil's words (12 Dec 2026, about 13:29 PT):
"start with all L1 muon accepts and L1 muon objects.
look in a 'narrow' (e.g. 0.1?) for an HLT general track, using this, look for muon hits in the muon syste(s) (in-out)
look backwords from L1 muon segment/track in the muon system for a track in the outer tracker (outside-in)
keep both kinds and we look for duplicates later"

So, per L1 muon in L1-muon-accepted events, two candidate kinds are built and both kept.
- Inside-out (IO). An HLT general track in a narrow cone (size proposed 0.1, not decided) around the L1 muon, propagated out to collect muon-system hits.
- Outside-in (OI). From the L1 muon-system segment or track, propagate back to find a track in the outer tracker.
- Duplicates between IO and OI are studied later.

## Found so far (not decided, for his choices)
- Release area: /ceph/users/yagil/CMSSW_20_1_0_pre5 (Phase-2).
- Local samples: /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre4/ RelValTTbar_14TeV and RelValQCD_Pt15To7000_Flat_14, GEN-SIM-DIGI-RAW, PU200, D128. No dedicated muon sample (single muon, DY to mumu) found locally.

## Open (needs his word)
See the design questions in the session reply of 12 Dec 13:31 PT. Repeated here once he answers.

## Decisions
- 12 Dec 13:25 PT, "lets resolve priorities btw the threads as needed" (thread resource sharing).

## Where files are
- Record repo: ~/csa28/exchange/muhlt (IHateLinus/csa28-muhlt)
- Work area: ~/csa28/muhlt
