# Comparison reviewer, draft hook. 15 Dec 2026. Not installed
A separate model reads each reply and each sub-agent report before the turn ends. It asks if every comparison is made under equal conditions. If not, the text goes back to be fixed, once.
Tested on 14 replies of 15 Dec with Fable, one pass (test/results-run1.log). All 6 bad ones were caught. Of 8 others, 6 passed and 2 were sent back (the 15:35 audit summary, and the same-L1 table, which did not say what was the same for both).
Tested live in two throwaway sessions, one on a reply and one on a sub-agent report. Both were sent back, and the second version passed.
Fable took 3 to 16 s per reply. Replies with fewer than two numbers are skipped. If the reviewer does not run, the reply goes out with a warning.
