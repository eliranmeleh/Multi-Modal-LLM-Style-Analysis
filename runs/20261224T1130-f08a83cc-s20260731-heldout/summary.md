# Held-out generalization (M14)

Run `20261224T1130-f08a83cc-s20260731-heldout`, against baseline `20261216T1757-ff6f0132-s20260731-full`. `docs/SPEC.md` section 7.

**Verdict: fail.** At least one reserved text was misclassified; see heldout.csv.

| | |
|---|---|
| measured | 6 of 8 held-out texts classified as expected |
| passes if | every held-out text is classified as its expected_label |

The reserved texts were scored under the baseline's profiles against its tau,
chunk by chunk and run by run as a creation is. They were reserved before the
pipeline was finalized (docs/DATA.md section 1.1) and never shape a profile.
