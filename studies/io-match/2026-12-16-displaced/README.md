# Displaced muons, first test. 16 Dec 2026. NOT CHECKED
Asked by A. Yagil, 16 Dec, "should we find and test on displaced muons?", "like large displacement?", "or even just a simple muon gun w displacement up to e.g. 50cm", "PU is just a waste here".
Samples, no pileup. (1) Central DisplacedMuons gun, Phase2Fall26DIGI, one file per pT range, /ceph/users/yagil/samples/displaced-gun-nopu. It starts up to 3 m out, 2% of the starts are within 50 cm. Made with CMSSW_20_0_0_patch2. (2) Our gun, same generator, start within 50 cm of the beam line, |z| below 100 cm, dxy flat 0 to 50 cm, CMSSW_20_1_0_pre5, D128, 4500 events, /ceph/users/yagil/muhlt/displaced-gun-50cm.
code/disp.py counts (definitions in its header), code/fakes.py the standalone in MinBias with pileup 200.
