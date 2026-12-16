# Standalone pT without the beam line, against today's pT with the beam line. 16 Dec 2026. NOT CHECKED
Decided by A. Yagil, 16 Dec, "yes for beamline free pT. compare to one w beam for prompt". Method in the header of code/freept.py. Same candidates, segments and tables, the distance to the beam line is one more unknown. Nothing is tuned.
Prompt, odd events, pileup 200. Half of the 16-84% width of (q/pT measured) / (q/pT true), and share with the right charge.
| true pT | barrel beam | barrel free | overlap beam | overlap free | endcap beam | endcap free |
|---|---|---|---|---|---|---|
| 3-5 | 7%, 1.00 | 12%, 0.99 | 10%, 1.00 | 11%, 1.00 | 15%, 1.00 | 23%, 0.95 |
| 5-10 | 7%, 1.00 | 13%, 0.99 | 9%, 1.00 | 18%, 0.98 | 16%, 1.00 | 48%, 0.91 |
| 10-30 | 9%, 1.00 | 31%, 0.98 | 15%, 1.00 | 36%, 0.98 | 23%, 0.99 | 78%, 0.84 |
| 30-100 | 10%, 1.00 | 40%, 0.96 | 16%, 0.99 | 43%, 0.96 | 29%, 0.98 | 136%, 0.78 |
Above 30 GeV the free q/pT is about 25% low in the median, so pT is too high. Cause not found.
Displaced and pT cuts in out/freept.log, freept.csv, rate.log. The candidates are still found with windows and chi2 that assume the beam line.
