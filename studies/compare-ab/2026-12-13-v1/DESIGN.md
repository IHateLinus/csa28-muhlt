# Release HLT muons (Path A) against track plus L1 standalone matching (Path B), design note v1

Written 13 Dec 2026 16:58 PT, from A. Yagil's decisions of 16:57 PT (his words in STATE.md).

## Question
For prompt muons, how often does each path produce a muon, and how many extra objects does each produce that are not prompt muons?

## The two paths
- Path A is the release Phase-2 HLT muon reconstruction, CMSSW_20_1_0_pre5, menu HLT_75e33, exactly as released. It is seeded only by L1 tracker muons. Its output is the stored collection hltPhase2L3Muons, read from the RelVal files with no HLT rerun.
- Path B uses only HLT general tracks with pT > 2 GeV, with no new tracking and no fits. A track is a Path B muon when it falls inside the windows of an L1 standalone muon of the list (|dphi| < 0.08 at the station surface, |deta| < 0.5 for bmtf and 0.1 for omtf and emtf).
- Path B is shown with two L1 standalone lists.
  - The chosen setup. The fixed L1 list (EMTF++ relevance cut removed and barrel stub eta from z), plain duplicate removal, and the OMTF surface ME2 with MB1 fallback. This is the setup decided at 15:09 PT.
  - The release L1 list, for reference.
- Inside-out is not part of Path B in this comparison. It is not final yet.

## What is the same and what differs
- Same events, same samples, same truth muons, same denominator, for both paths.
- They differ in seeding (L1 tracker muons against L1 standalone muons), in the tracks used (Path A builds its own tracks and fits, Path B uses general tracks) and in the output definition. The comparison is end to end and does not isolate one of these.
- No L1 accept is applied to either path. Both are compared at the HLT object level.

## Samples
CMSSW_20_1_0_pre5, PU200, geometry D128, ntuples /ceph/users/yagil/muhlt/probe-v10, tree probe/t. Each event holds both lists (l1sa the release list, l1sb the fixed list with duplicate removal), the general tracks with their truth link, the truth muons and hltPhase2L3Muons (l3, pT, eta, phi only, no truth link). SingleMuPt10 500 events, SingleMuPt100 500, ZMM 435, TTbar 200, BsToMuMu 586. MinBias to be added when copied (needs his go on size).

## Truth and denominator
- Denominator. All prompt truth muons (production radius < 1 cm) with pT > 2 GeV and |eta| < 2.4.
- Regions by truth |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap 1.24 to 2.4.
- Path A found. An hltPhase2L3Muons object within dR < 0.05 of the truth muon at the vertex. The dR distribution is looked at first and shown, and the cut is confirmed against it.
- Path B found. The truth muon's general track is a Path B muon (inside the windows of any L1 standalone muon of the list). Also shown, the stricter rule that the L1 standalone muon itself is within dR < 0.1 of the truth muon at its station.
- Path B ceiling. The subset of truth muons that have a truth-matched general track with pT > 2 GeV is shown as the most Path B can reach.

## Results to produce
- Efficiency against truth pT and truth eta, per sample and region, both paths on the same plot, with counts and 68% intervals.
- Turn-on curves. Efficiency against truth pT with a threshold on the reconstructed pT (Path A muon pT, Path B track pT) at 5, 10 and 20 GeV.
- Muons found by one path only, counted per sample and region, in both directions.
- Extra objects. Per event in TTbar (and MinBias when added), Path A and Path B objects not matched to a prompt truth muon, split into those matched to a non-prompt truth muon (for example from b decays) and the rest. Path B objects are counted once per track.
- Resolution and timing are later.

## What would change a decision
- If Path B with the chosen setup is close to Path A in efficiency at similar extra-object rates, Path B is worth building out.
- If Path B loses a region (for example low pT endcap in BsToMuMu), that region sets the next work.

## Known before running (inferred, from a quick look at the ntuples at 16:58 PT)
- hltPhase2L3Muons is empty in about 25 to 30% of SingleMu and ZMM events. In those events the leading L1 tracker muon has pT of 2 to 5 GeV, so the true muon has no L1 tracker muon. In events with HLT muons the leading L1 tracker muon pT follows the true muon pT. So an empty collection reads as no seed, as expected from L1 tracker muon seeding. Whether muon reconstruction ran in every event is not shown by the ntuples.
