# Muon paths on Z' (6 TeV) to mumu, release against ours, 27 Dec 2026

NOT CHECKED by a second reader. 250 events, RelVal CMSSW_20_1_0_pre5, D128, PU200, the same events in both menus.
- Release = HLT:75e33_timing of pre5 as released, from cvmfs. Ours = demo-int f36b8ba48b4 with all switches of the 26 Dec allA run. The duplicate muon rule (HM_MUHLTONEPERL1) is not in it.
- Signature = generator muons above the path's own pT thresholds, abs eta < 2.4, no margin.
- Efficiency (his rule) = path fired / (signature and the path's own L1 seed fired). Brackets are 68 % Clopper-Pearson.
- Tables: out/zpmm/table.md. L1-matched numbers (0.1 for L1 and HLT): out/zpmm/check.txt. L1 losses by eta and pT: out/zpmm/l1_issues.md. Turn-on: out/zpmm/turnon_*.png, matched numbers, few events near threshold in this sample.
- First 400 Z to mumu events, test of the code: out/test400.
- Stopped 27 Dec 11:22 PT on his word, relayed: "mu are fine and closed". Z to mumu 1288, W and EtaB were not run, so TriMu has no signature number.
- Code: code/sigeff.py, dump_sig.py, turnon.py, run_one.sh, queue.sh. pset_ours.py is not used. Output: /ceph/users/yagil/muhlt/sigeff-2026-12-27.
