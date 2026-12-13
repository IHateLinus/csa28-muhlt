Independent check of the barrel SA eta wrap (fresh agent, Opus 5.5, report 13:23 PT 13 Dec 2026), own code, without the study's code or numbers.
Code chain confirmed line by line: DTTrigPhase2Prod.cc:1034 k=(int)round(slope*2^15), plain int in L1Phase2MuDTThDigi.h:39, cast to
ap_int<16> at L1TPhase2GMTBarrelStubProcessor.cc:146, kPhys after the cast (148), clamp 166-172 only for k_centerDigi, KMTF satKSlope
cannot undo it, SA eta = 0.905*slope (KMTFCore.cc 1249-1252, 1279).
Data, all five samples, KMTF prompt SA associated by phi only (< 0.05 to DT st1/st2 sim-hit phi): opposite-sign eta 26/938 at truth
|eta| < 0.8, 28/101 at 0.8-0.9, 63/66 at 0.9-1.0, 34/42 at 1.0-1.3; at |eta| >= 0.9, 90 of 97 opposite-sign SA lie within 0.15 of the
predicted wrapped eta. Stubs (SingleMuPt10): k never leaves [-0.9956, 0.9986]; 96/102 wrong sign at |eta| >= 0.9, 89 on the wrap line.
Open: SA eta between the two lines at 0.8-1.05 (inferred: mixed wrapped and unwrapped stubs in one fit, not tested); 34 opposite-sign
stubs at |sinh eta| < 0.95, mostly k near 0 or near-threshold wraps, a few outliers. Full raw output: run3.log.
