sa-match v6 / v6-bypass, 13 Dec 2026. Window study (code/analysis/sa_match.py, step 5 windows |dphi| < 0.08 at the SA
station surface, |deta| < 0.5 barrel and 0.1 elsewhere, prompt truth muons) on probe-v9 ntuples
(/ceph/users/yagil/muhlt/probe-v9/<sample>, list in jobs-v9.txt), CMSSW_20_1_0_pre5 PU200 D128.
v6/<sample>: stored SA list l1sa (SA_LIST=l1sa). v6-bypass/<sample>: GMT bypass list l1sb (SA_LIST=l1sb, EMTF++ rels >= 120,
barrel stub eta from z, OMTF min stubs 2; A. Yagil 13 Dec 12:17 PT "run 2 w agent").
compare.txt: side by side by truth |eta| region (code/analysis/sa_match_compare.py). per_muon.csv holds the data.
Command per sample: code/analysis/run_sa_match_v6.sh <sample>. Validation of the ntuple: validation/.
The v6 stored-list per_muon.csv equals the v5 one row for row where the events overlap (SingleMuPt10 1000/1000 rows,
SingleMuPt100 first 600, ZMM 884, TTbar 164, BsToMuMu first 210 rows).
Not checked independently.
