# Blind check of ID and isolation with ttbar, 18 Dec 2026 00:00 PT. Comparison with the two studies

Checker: Opus 5.5, fresh agent. It was given only DEFINITIONS.md and copies of the per-muon tables. Its report is report.md (verbatim), and its code and logs are in check/.

## Result
All numbers asked for agree count for count with the studies, and nothing differs. The numbers compared:
- Isolation:
  - cut A 0.701 and cut B 0.226, with the same bootstrap ranges;
  - every class at the six cuts;
  - ttbar W and b in pT bins.
- ID:
  - the working points at 95, 98 and 99% of W/Z, and at 98% of ttbar W;
  - the chi2/ndof < 2.04 row;
  - the pT bins at 98%.
- Impact parameter:
  - the |dxy|/error' counts below 2, 3 and 5;
  - the medians with and without the beam width.
- The beam spot: one value in all rows.

The study reports W and Z separately for isolation, and the checker reports them together (W/Z prompt 958/965 at 0.226 = 321 + 637). They agree.

## Points the checker raised, and what was done
1. **The two studies label pileup muons and fakes differently for 59 candidates.**
   - The ID study calls a candidate a pileup muon when its hit-matched simulated particle is a muon (|trk_any_pdg| 13).
   - The isolation study calls it one when a pileup muon of bunch crossing 0 lies within ΔR 0.05.
   - Both rules come from the first passes. This is a definition difference, not a computing error.
   - Open for A. Yagil: one rule for both. I propose the hit-matched muon (|trk_any_pdg| 13), which uses the track's own hits.
2. **Six ttbar muons with a J/psi mother** are c in the isolation study and left out in the ID study. Open, with a proposal to leave J/psi out of c in both.
3. **Cut A is not stable.**
   - It is the second-largest of 147 even ttbar W muons. Its 16-84% range is 0.15 to 1.19.
   - The study had already found this. Open for A. Yagil.
4. **Cut A is defined with <= and applied with <.** No odd muon lies at either cut, so no number changes. Noted.
5. **No other faults were found:** no duplicates, no NaN, and even and odd events are not mixed.
