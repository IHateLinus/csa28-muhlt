# Displaced muons, first test. 16 Dec 2026. NOT CHECKED
Asked by A. Yagil, 16 Dec, "should we find and test on displaced muons?", "like large displacement?", "or even just a simple muon gun w displacement up to e.g. 50cm", "PU is just a waste here".
Samples, no pileup. (1) Central DisplacedMuons gun, Phase2Fall26DIGI, one file per pT range, /ceph/users/yagil/samples/displaced-gun-nopu. It starts up to 3 m out, 2% of the starts are within 50 cm. Made with CMSSW_20_0_0_patch2. (2) Our gun, same generator, start within 50 cm of the beam line, |z| below 100 cm, dxy flat 0 to 50 cm, CMSSW_20_1_0_pre5, D128, 4500 events, /ceph/users/yagil/muhlt/displaced-gun-50cm.
code/disp.py counts (definitions in its header), code/fakes.py the standalone in MinBias with pileup 200.

Correction. Sample (1) has the older cut-based final track selection. Only sample (2) tests our release.

Result, our gun, 8648 muons, pT 3 to 100 GeV, |eta| < 2.4, no pileup (out/gun-50cm.csv).
| dxy cm | muons | release muons | global track | tracks with segments | standalone | standalone with L1 standalone |
|---|---|---|---|---|---|---|
| 0-1 | 158 | 3 | 54 | 54 | 154 | 95 |
| 1-5 | 768 | 1 | 146 | 136 | 728 | 518 |
| 5-10 | 866 | 0 | 85 | 61 | 800 | 555 |
| 10-20 | 1760 | 0 | 31 | 15 | 1618 | 1094 |
| 20-50 | 5096 | 0 | 0 | 0 | 3913 | 2351 |
| all | 8648 | 4 | 316 | 266 | 7213 | 4613 |
Tracking (out/trk_steps.log). Rerun with pre5, steps kept. Pixel tracks 2, before the final selection 323, global tracks 316. The loss is before the final selection.
MinBias, pileup 200, 5500 events, segments left by our tracks (out/fakes.csv). 322 candidates above 3 GeV, 1 with the L1 standalone match.
