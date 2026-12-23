# Why our track isolation is smaller than the release's on non-prompt muons (MD-11). 22 Dec 2026 23:33 PT. NOT CHECKED.
Request: the master, 22 Dec 23:41 PT. Offline, no jobs. Code: code/trkiso_tracks.py. Track lists: out/trkiso_tracks_md11.txt.
Input: the MD-9 rerun outputs (QCD MuEnr 50-80 and 80-120, Fall26 PU200, 20_0_0_patch2), side R, which keep both track collections.

## The two definitions, from the code and the menu config

| | release (IsoMu24) | ours (muhltIso025) |
|---|---|---|
| module | L3MuonCombinedRelativeIsolationProducer, PixelTrackExtractor | MuhltTrackIso (Muhlt/TrackIso/plugins/MuhltTrackIso.cc) |
| tracks | hltPhase2L3MuonGeneralTracks: muon-seeded regional tracking, high purity (initial and high-pT triplet steps) | hltGeneralTracks, all |
| track quality | none beyond the collection (no chi2, no hit cut) | none beyond the collection |
| track pT minimum | none | 0.8 GeV |
| longitudinal | abs(vz(track) - vz(muon)) < 0.25 cm | abs(dz(track) - dz(muon)) < 0.05 cm, dz() to the origin |
| transverse | abs(dxy to the beam spot) < 0.2 cm | none |
| cone | dR < 0.3, directions at r = 6 cm (phi turned by the field) | dR < 0.3, directions at the point of closest approach |
| inner veto | dR < 0.005 around the muon (or the leading track above 2 GeV within 0.025) | the muon's own track only |
| value | sum pT / candidate pT, cut 0.07 | sum pT / muon track pT, cut 0.25 (barrel) |

## Six non-prompt QCD muons (all from B hadrons), track by track
- Check of the recomputation:
  - our value is reproduced in 6 of 6;
  - the release value is reproduced in 5 of 6. In event 308993 my sum has one more track, 6.9 GeV at dR 0.296, at the cone edge. My field value and propagation are approximate.
- In the other 5 events the release sums 22 tracks, all above 0.8 GeV. Of these:
  - ours counts 7;
  - ours leaves out 14 because abs(dz - muon dz) is 0.07 to 0.20 cm, above our 0.05 cm and inside the release's 0.25 cm;
  - 1 is not in hltGeneralTracks.
- Ours counts no track that the release leaves out, except one of 2.5 GeV in event 308993.

| event | release value | ours | release tracks | counted by ours | left out by our dz window |
|---|---|---|---|---|---|
| 287737 | 0.139 | 0.000 | 1 | 0 | 1 |
| 295365 | 0.669 | 0.050 | 6 | 1 | 5 |
| 311181 | 0.806 | 0.222 | 5 | 2 | 2 (and 1 not in general tracks) |
| 315828 | 0.560 | 0.230 | 6 | 3 | 3 |
| 316282 | 0.468 | 0.000 | 4 | 0 | 4 |

## What it means
- The difference comes from the longitudinal window: 0.05 cm in dz for ours, 0.25 cm in vz for the release.
- Around a muon from a B hadron, the other tracks of the same jet sit 0.07 to 0.2 cm away in z. Many come from the B decay itself, displaced from the primary vertex. Our tight window drops them and the release keeps them.
- The track collection, the pT minimum, the cone and the veto play no material role in these 5 events.
- The 0.05 cm window is his decision: A. Yagil, 17 Dec 2026, "yes to all", |dz0| < 0.05 cm fixed (studies/iso/2026-12-18-track-iso-ttbar/README.md). The cut was then tuned to keep 99% of TTbar W muons. It also makes our isolation blind to the muon's own b jet. Whether to widen it, or add a second, wider sum, is his decision. A change would have to be measured on prompt muons (efficiency) and QCD (rate) together.
