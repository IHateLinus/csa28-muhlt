# Timing of two muon chains on the same events, 15 Dec 2026. NOT CHECKED

Question. How much CPU time per event do today's Phase-2 HLT muon chain and A. Yagil's new muon chain take, module by module.
Go: A. Yagil, 15 Dec 2026, 4 jobs = 2 chains x 2 repeats.

## Result [M, NOT CHECKED], CPU ms per event, mean of 2 repeats (repeat 1 / repeat 2)
300 BsToMuMu PU200 events, first left out, every module on every event (no filters). CMSSW_20_1_0_pre5, D128.

| step | today | new |
|---|---|---|
| muon local reco (7 modules) | 37.8 (38.1 / 37.5) | 38.3 (37.7 / 38.9) |
| L2 | 2.3 (2.3 / 2.3) | |
| L3 inside-out, private tracking | 64.2 (64.6 / 63.7) | |
| L3 outside-in | 0.9 (0.9 / 0.9) | |
| merge, global fit, ID | 8.6 (8.7 / 8.5) | |
| match global tracks pT > 3 to segments | | 49.9 (49.2 / 50.5) |
| same with pT > 2, the probe setting | | 155.0 (152.1 / 157.9) |
| standalone muon, stand-in | | 48.1 (47.2 / 48.9) |
| **muon reconstruction, new with pT > 3** | **113.7** (114.6 / 112.8) | **136.2** (134.2 / 138.3) |
| muon reconstruction, new with pT > 2 | 113.7 | 241.4 (237.0 / 245.7) |
| track isolation | 217.2 (218.9 / 215.5) | cone sums, not timed |
| **sum with track isolation, new with pT > 3** | **330.9** (333.5 / 328.3) | **136.2 + cone sums** |
| sum with track isolation, new with pT > 2 | 330.9 | 241.4 + cone sums |

Statistical error of the mean from event to event: out/table.csv (2.7 today and 1.5 new on the reconstruction sum, 11.5 on track isolation).

- Without isolation the new chain, with these stand-ins, is slower than today's. Its gain is all in the track isolation.
- The track isolation number is the no-filter one. It runs around every L3 muon of any pT. The menu runs it only after an L3 muon above 24 GeV (2 of 299 events here).
- The stand-ins are release modules, not our code. They say what existing code costs.
- Global tracks are read from the file and not charged to the new chain.

## Today's path with its filters [M, NOT CHECKED]
6 of 299 events pass the L1 filter, 2 pass the L3 pT 24 filter. Muon groups (local reco to track isolation).
- Over all events 4.1 ms (4.1 / 4.0). Over the 6 passing events 201 ms (203 / 200). Six events, so only an indication.
- Also run by this path, not charged to muons: 10 ms over all events (10.1 / 10.6), 515 ms over the 6 passing events (500 / 529).
- On the same 6 events the new chain takes 147 ms with pT > 3 (143 / 150).
Derived from the no-filter job with the stop position of the menu path in each event. No separate filtered job was run.

Also run, no filters: tracker local reco 158.7, calorimeter raw to digi and local reco 296.6, layer clusters and PF clustering 701.7, calorimeter isolation 31.8, total 1188.7 ms.
Muon raw to digi (CSC, DT, GEM) runs and takes 9.7 ms, but the menu's local reco reads simulated digis, so the output is not used. No RPC unpacker is in the path. Not charged to either chain, any chain on real data needs it.

## Checks
- Rerun of today's chain gives the stored hltPhase2L3Muons exactly, 536 and 536, same pT list in 300 of 300 events.
- Path stop position equals the stored one in 299 of 300 events. In one event (run 1, lumi 86, event 268364) the rerun fails the HCAL isolation filter and the stored one passes. Cause not known.
- Local reco 37.8 and 38.3 ms, earlier study 36.7 to 38.3.
- pT > 3 copy of the matcher run before or after the pT > 2 one: 45.7 and 47.3 ms (20 events), so its lower time is not a cache effect.
- Both repeats give the same objects.

## Choices that can change the result, for A. Yagil
1. Track pT of the matcher. The probe keeps the release value 2 GeV, the design says 3. 267 against 70 tracks per event. Both shown.
2. Track isolation without filters (every L3 muon) or with (L3 pT > 24).
3. Standalone muon run in every event.
4. GEM segments (about 19.5 ms) kept in both chains.
5. Iter2 seed classifier, hit and segment settings and all else as in the release.
6. The two pixel fitter and filter helper modules (0.01 ms) are put in L3 inside-out.

## Running
cgpu-1, EPYC 7763, 1 thread, nice 19 for both, load 15 to 23 of 256 cores, CPU only. Both chains of a repeat start together. New ends after 3 to 4 min, today after 11 min, so they overlap only in part.
Real time is within 1 to 2 % of CPU time for the modules (out/analyze.txt, groups.csv).
The first event is left out with its value in the log (0.1 ms steps). Event-setup, input, output and framework time are not in any row (group z in modules.csv).
A first production start was stopped by me after about 2 minutes because the per-event times were not printed (logs *.aborted-no-event-log.log on /ceph).

## Not done
Cone sums, our own matcher and standalone muon, GPU, a sample with more events passing the L1 filter, an independent recompute.

## Files
code/ (today_cfg.py, new_cfg.py, common.py, production.sh, start_pair.sh, run_one.sh, check_outputs.py, analyze.py, with_filters.py, final_table.py).
out/modules.csv every module with its group. out/table.csv, groups.csv, with_filters.csv, per_event.csv.gz, per_event_objects.csv. out/<job>/timing.json and job.log.gz.
ROOT outputs and logs: /ceph/users/yagil/muhlt/timing-two-chains/.
