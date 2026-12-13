# Rules written before any result was seen (13 Dec 2026 15:10 PT)

Written at 15:10 PT, before the code was written or run. Nothing in this file was changed after results were seen.

Pair. A pair is a KMTF (bmtf) SA that the dedup removes (in the probe-v9 l1sb list, absent from the probe-v10 l1sb list,
compared by tf, hwPt, hwEta, hwPhi) and its OMTF partner, the prompt OMTF SA in the same event nearest in |dphi| of the
two SA phi values, each at its own station (the pairing of v8 choice 6). No cut on the partner |dphi|.
A KMTF SA with no prompt OMTF SA in its event has no partner and is removed, as in plain dedup.
Only L1 quantities are used: eta and phi of the two SA. No truth.

- a (his rule): sign(eta KMTF) == sign(eta OMTF): keep the KMTF SA, remove its OMTF partner. Otherwise plain dedup
  (KMTF removed, OMTF kept).
- b: sign(eta KMTF) == sign(eta OMTF): keep both SA (no removal). Otherwise plain dedup.
- c(T): same sign and |eta KMTF - eta OMTF| > T: keep both. Otherwise plain dedup.
- d(T): same sign and |eta KMTF - eta OMTF| > T: keep KMTF, remove OMTF partner. Otherwise plain dedup.
  An OMTF SA that is partner of two removed KMTF SA is removed if either pair says so.

Threshold T for c and d: scanned 0.05 to 0.60 in steps of 0.05. T is chosen on even event numbers only, all five
samples pooled, OMTF fallback surface, rule R1: the T with the smallest (truth muons lost vs B) + (duplicates left);
on a tie the larger T (closer to plain dedup). Then c and d are tested on odd events with that T.
Rules a and b have no free parameter and are shown on all events.

Before the study: rule b is expected to keep all muons that a or plain dedup keep, at the price of duplicates where the
signs agree. Rule a is expected to lose muons whose OMTF member is right and KMTF member wrong with the same sign.
