# RESULTS

The running record of Phase B findings. **Fill this in as results arrive, not at the end.**

Two reasons this file exists. First, the Phase B book is largely written from it, so keeping it current
turns report writing from an archaeology exercise into an editing exercise. Second, a finding recorded
the day it happened is honest, and a finding reconstructed three months later quietly becomes the
finding you wish you had got.

**Rules.**
- Every number cites a `run_id`. No number is typed by hand; all are generated from run artifacts.
- The prediction is written **before** the run, not after.
- Negative results are recorded with the same prominence as positive ones. A method that fails a check
  and says so is worth more than one that quietly passes everything.

---

## Status summary

| Success metric | Target | Status | Evidence |
|----------------|--------|--------|----------|
| 1. Reproducibility | Labels stable across the `M` runs for every non-borderline creation, implying at least 40 of 49 | **pass** | F-21: 0 of 30 judged creations changed label; 44 of 49 keep one label. Run of record `20261216T1757-ff6f0132-s20260731-full`. Stage 2 (F-03, F-04): no label moves in five runs or across `P` from 200 to 600. **At `P` = 800 it fails**, with `M` = 10 (F-24: 1 of 22 changes label) and `M` = 20 (F-26: 1 of 19), both times A Lover's Complaint, by a passage the model moved |
| 2. Profile contribution | Mode A delta significantly lower than Mode B, paired t-test at `alpha = 0.05` | **pass** | F-06: 300 pairs, mean difference -0.0458, two-sided p = 6.3e-15, `d_z` -0.47 |
| 3. Agreement with consensus | At least 4 of the 5 firmest cases classified correctly | **fail** | F-21: 1 of 5, King Henry VIII, suspicious and borderline. Q26. The same at `P` = 800, with 10 runs (F-24) and with 20 (F-26) |

| Validation check | Pass condition | Status | Evidence |
|------------------|----------------|--------|----------|
| Calibration | Delta variance small across repeated rewrites | **pass** | F-22: 99 of 100 chunks have CV at most 0.15; 90 of the 100 got the same text five times |
| Synthetic mixture | Spliced creations flagged, delta peaks at splice positions | **fail** | F-07: 0 of 3 above `tau`, the peak at the passage in 1 of 3; Marlowe's chunks score higher than the rest but stay below `tau` |
| Held-out generalization | Reserved unseen texts classified correctly | **fail** | F-27: 6 of 8. The Jew of Malta and The Advancement of Learning come out authentic, and The Spanish Tragedy is flagged only by its old spelling |
| Noise robustness | Authentic labels stable with and without injected noise | **pass** | F-08: 0 of 34 non-borderline creations change label without noise; both injected foreign creations scored above `tau` (F-21). Over 19 foreign texts at `P` = 800, 14 are above `tau` (F-26) |

---

## Configuration of record

The configuration of the run of record, `20261216T1757-ff6f0132-s20260731-full` (F-21). Everything
published comes from it unless explicitly noted. The first run of record (F-05) used the same
configuration on the corpus before the corrections of F-18 and F-20.

| Item | Value |
|------|-------|
| Provider and model snapshot | `gemini`, `gemini-3.1-flash-lite` (I44), temperature 0 |
| `P` | 400 words |
| `M` | 3, noise injected in runs 2 and 3 (The Fatal Dowry, James the Fourth) |
| Distance metric | FWED |
| Threshold method | exact Otsu (`otsu_exact`) |
| Seed | 20260731 |
| Function-word list | `data/function_words/en_core_v1.txt`, 127 words |
| Profile extraction | at most 76,000 estimated tokens per call (I42): 20 calls and a merge in run 1, 21 and a merge in runs 2 and 3 |
| Refusal rule | a marker counts only when the task follows it (I50, #66) |
| Corpus | the supplied files (I48), corrected by #57 and #63 (F-18, F-20): 49 creations, 1,056,432 words |
| Package version / commit | 0.1.0 / `b5defab` |

---

## Findings

Use one block per finding. Copy the template.

### Template

> **F-nn. Short title**
> **Date:** · **Run id:** · **Milestone:**
> **Question:** what was being asked.
> **Prediction (written before the run):** what was expected.
> **Result:** the numbers.
> **Verdict:** against the stated pass condition.
> **Surprising:** what did not behave as expected.
> **Action:** what happens next because of this.

---

### F-00. The corpus is larger than the documented estimate, and the excess is editorial apparatus
**Date:** 2026-08-15. **Run id:** none (corpus build). **Milestone:** M2.

**Question.** `docs/DATA.md` section 7 estimates the corpus at 0.9 to 1.0 million words. The assembled
corpus measures **1,065,092**. Is the corpus wrong, or is the estimate measuring something else?

**Result.** Measured over all 49 normalized creations:

| Component | Words | Share |
|---|---:|---:|
| Speaker prefixes | 71,638 | 6.7% |
| Stage directions | 30,352 | 2.8% |
| Act and scene headings | 6,686 | 0.6% |
| **Retained apparatus, total** | **108,676** | **10.2%** |
| Spoken text | 956,416 | 89.8% |
| **Corpus total** | **1,065,092** | 100% |

**Verdict.** The corpus is right and the estimate was measuring spoken text. Removing the apparatus we
deliberately keep leaves 956,416 words, inside the documented 0.9 to 1.0 million. The sanity band in
`corpus/manifest.py` was corrected to bound the quantity actually being measured rather than being
relaxed until it passed.

**Surprising.** How much of a play is not dialogue: one word in ten. This is a real input to
`docs/OPEN_QUESTIONS.md` Q4, which until now had no number attached. Speaker prefixes are 6.7 percent
of every chunk's raw material, and they are proper nouns, so they contribute almost nothing to the
function-word sequence the metric actually reads. The decision to keep them is close to free for FWED,
but it is **not** free for the rewrite step, where those 108,676 words are sent to the model and paid
for, and where a model may rewrite a stage direction oddly.

**Action.** Inspect a sample of rewritten chunks containing stage directions at M10, as Q4 already
requires. If the model mangles them, revisit. No change now.

**Also recorded at M2:** front-matter stripping removes 14,395 words of scene lists and cast lists
across 46 of the 49 creations. The three untouched are the poems, which have neither. Per-creation
removal counts are in `data/manifest.json` under `normalization`.

---

### F-00b. The corpus needs three profile-extraction calls, as the design assumed
**Date:** 2026-08-15. **Run id:** none (offline planning). **Milestone:** M6.

**Question.** `docs/DECISIONS.md` I3 designed the multi-call profile path on the premise that the
corpus does not fit one context window, expecting 2 to 4 calls. Is that true of the corpus we
actually assembled?

**Result.** 49 creations, 1,065,092 words, **1,437,851 estimated tokens** at 1.35 tokens per word.
Packing whole creations under a budget of 70 per cent of the window:

| Context window | Input budget | Calls (`k`) |
|---|---:|---:|
| 128,000 | 89,600 | 17 |
| 200,000 | 140,000 | 11 |
| 1,000,000 | 700,000 | **3** |
| 2,000,000 | 1,400,000 | 2 |

**Verdict.** Confirmed. At the million-token window of the leading candidate model, `k = 3`, inside
the predicted range. The merge call is therefore the normal path and not a rare fallback, which is
what `docs/OPEN_QUESTIONS.md` Q1 asks the supervisors to confirm.

**Surprising.** How sharply `k` rises below a million tokens: a 128k model would need 17 extraction
calls per run, so the profile would be assembled from 17 partial views and one merge. That is a real
argument for the large-window model at M9, independent of rewrite quality, and it is worth stating
in the model-choice decision rather than discovering during a run.

**Action.** Record `k` per run in the run artifacts, which Step 1 already does. Revisit if the model
chosen at M9 has a smaller window.

---

### F-01. Candidate model comparison
**Milestone:** M9. **Status:** pending.

Ten identical chunks rewritten by each candidate model. Compare rewrite fidelity, output cleanliness,
run-to-run stability and latency. This is the evidence for the model choice that the approved book
defers to the proof of concept.

| Model | Content preserved | Style shifted | Clean output | Mean delta | Notes |
|-------|-------------------|---------------|--------------|------------|-------|

**Decision and reason:**

---

### F-02. Proof of concept separation
**Milestone:** M10. **Status:** pending. A pilot run failed this prediction for a reason that makes
it no test of the method (F-15).

**Prediction:** Macbeth and Hamlet score below Henry VIII, Timon of Athens and A Yorkshire Tragedy,
with no overlap.

| Creation | Expected | `score_mean` | `score_std` | Label |
|----------|----------|--------------|-------------|-------|

---

### F-03. Run-to-run stability: no label moves in five runs, but most chunks do, because each run has its own profile

**Milestone:** M11, Stage 2 (`docs/EXPERIMENTS.md`). **Status:** measured; **(a) passes**; the `M`
recommendation goes to the supervisors (Q28).
**Run:** sweep `20261216T1848-c53f0f1b-s20260731-sensitivity`, live, 2026-12-16, 18:48 to 19:25 UTC, code at `b5defab`:
`python -m mmlsa experiment sensitivity --config configs/sensitivity.yaml --set llm.requests_per_minute=240 --set llm.concurrency=8 --yes`.
The five proof-of-concept creations (A Yorkshire Tragedy, King Henry VIII, Timon of Athens, Hamlet,
Macbeth), `M` = 5 at each `P`, noise in runs 2 to 5 (The Fatal Dowry, James the Fourth, The Lady of
Pleasure, The Noble Spanish Soldier). The stability table is read at `P` = 400. 8,328 live calls over the
five values of `P`, none failed, plus 231 from a first start of the same sweep stopped after a few
minutes because `configs/sensitivity.yaml` inherits a concurrency of 1 (sweep
`20261216T1843-eccab6c6-s20260731-sensitivity`, abandoned; its answers were reused from the cache).
In all 8,559 live calls, 9,038,334 input and 4,572,353 output tokens, **$9.12**. Every run's
`code_version.json` reads `dirty: true`: the checkout held the run of record's generated report,
untracked, and the check counts any untracked file outside `docs` and `tests` (#73). No code differed
from `b5defab`. The sweep's tables and each run's scores and threshold are committed under `runs/`.

**Result, at `P` = 400.**

| Creation | Runs 1 to 5 | Mean | SD | CV | Labels |
|----------|-------------|------|----|----|--------|
| A Yorkshire Tragedy | 0.0962, 0.0956, 0.0726, 0.0922, 0.0875 | 0.0888 | 0.0097 | 0.109 | s s s s s |
| King Henry VIII (exempt) | 0.0636, 0.0695, 0.0518, 0.0685, 0.0625 | 0.0632 | 0.0070 | 0.111 | s s s s s |
| Timon of Athens (exempt) | 0.0345, 0.0420, 0.0285, 0.0398, 0.0305 | 0.0351 | 0.0058 | 0.165 | a a a a a |
| Macbeth | 0.0320, 0.0303, 0.0289, 0.0296, 0.0372 | 0.0316 | 0.0034 | 0.106 | a a a a a |
| Hamlet | 0.0317, 0.0318, 0.0218, 0.0369, 0.0262 | 0.0297 | 0.0058 | 0.196 | a a a a a |

Each run is thresholded on its own scores (`tau` 0.0490, 0.0557, 0.0404, 0.0542 and 0.0499). **No
creation changes label in five runs**; the condition counts three, since King Henry VIII and Timon of
Athens are consensus cases and exempt, so on this subset it is a weak test, and the full corpus's 0 of
30 (F-21) is the stronger one. The labels of the first three runs equal those of all five
(`m_check.csv`).

**The chunks are another matter.** Of the 255 chunks, 223 (87.5 percent) have a coefficient of
variation across the five runs above 0.15, the calibration bound; the median is 0.44, and 10 chunks have
0. Book A's rule is to raise `M` and repeat when that share is non-trivial, and the sweep's verdict says
so ("raise M above 5 ... repeat the sweep"). We have not repeated it, for a reason the calibration check
gives (F-22): under one profile the model returns the same rewrite almost every time. The variation
between runs therefore comes from the runs' different profiles, each extracted with a different foreign
creation in the corpus, not from sampling; more runs would add more profiles, and the CV of a chunk would
not fall. Creation scores, which average all of a creation's chunks, vary far less (CV 0.11 to 0.20), and no label
moves.

**What it means.** Stage 2's first condition passes, here and on the full corpus. The rule for `M` was
written for a model whose repeated answers differ; this one's do not, and the variation it would average
away is the variation the noise step puts in on purpose. `M` = 3 stays, and the question goes to the
supervisors (Q28): whether to keep `M` = 3 with this reading, or to raise `M` as the rule says.

---

### F-04. Chunk-length sensitivity: the labels hold from 200 to 600 words; the scores fall as chunks grow

**Milestone:** M11, Stage 2. **Status:** measured; **(b) passes.**
**Run:** the sweep of F-03, `20261216T1848-c53f0f1b-s20260731-sensitivity`: one run of `M` = 5 at each `P`, the five proof-of-concept
creations. The sweep runs on that subset, not the 49, because each `P` is a full set of `M` runs and
re-chunks every creation: scaled from these calls, the sweep would cost about $100 on the 49, against
$9.12 on these five.

| Creation | `P` = 200 | 300 | 400 | 500 | 600 | Label at every `P` |
|----------|-----------|-----|-----|-----|-----|--------------------|
| A Yorkshire Tragedy | 0.1069 | 0.0930 | 0.0888 | 0.0896 | 0.0797 | suspicious |
| King Henry VIII (exempt) | 0.0851 | 0.0724 | 0.0632 | 0.0607 | 0.0588 | suspicious |
| Timon of Athens (exempt) | 0.0489 | 0.0449 | 0.0351 | 0.0333 | 0.0326 | authentic |
| Hamlet | 0.0517 | 0.0361 | 0.0297 | 0.0274 | 0.0250 | authentic |
| Macbeth | 0.0487 | 0.0335 | 0.0316 | 0.0279 | 0.0256 | authentic |
| `tau` | 0.0684 | 0.0587 | 0.0491 | 0.0470 | 0.0457 | |
| live calls | 2,763 | 1,959 | 1,463 | 1,173 | 970 | |

**No creation changes label across the five lengths.** The order is the same from 300 to 600 words:
A Yorkshire Tragedy, King Henry VIII, Timon of Athens, then the two tragedies. At 200 words Hamlet moves
from last to third, just above Timon (0.0517 against 0.0489), still below `tau`. The scores fall as
the chunk grows (A Yorkshire Tragedy alone rises slightly, from 400 to 500): by 28 to 43 percent for the
three authentic plays between 200 and 400 words, by 7 to 19 percent between 400 and 600. A short chunk is
rewritten more, in proportion, than a long one.

**What it means.** The result does not depend on `P` = 400, Book A's choice: the labels hold from 200
to 600, and the order holds from 300. Scores are comparable only at one `P`. 400 stays, as specified;
it is also where most of the fall with `P` is over, at about half the calls of 200.

---

### F-05. Full corpus run: the apocryphal plays rise to the top, the five consensus collaborations do not

**Milestone:** M12, the run of record (I49, #58). **Status:** measured; **superseded by F-21**, the
same run repeated on the corrected corpus on 2026-12-16. This run
was made on the corpus before the review of #57 and the noise cleaning of #63 (F-18, F-20): the poems'
by-lines went into every Step 1 request, Arden of Feversham (5th) still had its editor's notes, The Two
Noble Kinsmen (4th) is in old spelling (Q27), and run 2's foreign text, The Fatal Dowry, was 59 percent
an editor's prose. Its numbers below are the record of that run, not the result of the method.
**Run:** `20261215T1019-3e835e18-s20260731-full`, live, 2026-12-15, 10:19 to 11:23 UTC, code at `2f3fe70`
(branch `eliran/56-supplied-corpus`, clean tree), on the supplied corpus (I48, F-18).
`python -m mmlsa run --config configs/full.yaml --set llm.model_id=gemini-3.1-flash-lite`, with the
cache and the run directory outside the repository and the paid-tier rate (`--set llm.concurrency=8
--set llm.requests_per_minute=240`). `gemini-3.1-flash-lite` (`model_version` the same on every
answer), temperature 0, `M = 3`, `P = 400`, I42's extraction budget, noise in runs 2 and 3. 8,371 calls:
8,370 live, 1 from the cache; 14,140,669 input and 5,148,376 output tokens on the live calls, **$11.26**
at F-13's prices. 65 calls failed during a 21-minute network outage on the first computer (62
certificate errors, 3 "network unreachable"); the rewrite step's retry rounds sent each again and
every one was answered. Separately, validation rejected four rewrites of corpus chunks, all as
refusals, and all false: chunk 7 of King Richard III in each of the three runs and chunk 50 of Sir
John Oldcastle in run 2. Each rewrite is a full rewrite whose opening 200 characters carry a line
the model gave a character ("I cannot forgive", "I cannot make this gew-gaw stand"), a marker the
passage itself does not hold, so I35's rule does not exempt it. They leave 1 of King Richard III's
78 chunks and 1 of Sir John Oldcastle's 58 in one run; no creation is marked unreliable. Seven
chunks of the two noise creations failed as well (four too short, three content lost). The report is
`reports/20261215T1019-3e835e18-s20260731-full/report.md`; the run's small artifacts are committed under
`runs/20261215T1019-3e835e18-s20260731-full/` (see the note on paths below).

**The threshold.** `tau` = **0.0805**, exact Otsu; the bimodality check raised no flag (separability
0.77, gap 0.0179 between King Henry VIII at 0.0716 and Thomas Lord Cromwell at 0.0894). The
scikit-image cross-check gives the same partition. **9 suspicious, 40 authentic**; borderline (within
0.01 of `tau`): King Henry VIII, Thomas Lord Cromwell, The Merry Devil of Edmonton.

| Rank | Creation | Score | SD over runs | Label | Apocryphal in `corpus_sources.yaml` | Prior study |
|------|----------|-------|--------------|-------|------|------|
| 1 | The London Prodigal | 0.1319 | 0.0359 | suspicious | yes | suspicious |
| 2 | The Puritan Widow | 0.1251 | 0.0153 | suspicious | yes | suspicious |
| 3 | A Yorkshire Tragedy | 0.1178 | 0.0235 | suspicious | yes | suspicious |
| 4 | The Two Noble Kinsmen | 0.1005 | 0.0141 | suspicious | yes | authentic |
| 5 | Arden of Feversham | 0.0969 | 0.0219 | suspicious | yes | suspicious |
| 6 | The Merry Wives of Windsor | 0.0940 | 0.0125 | suspicious | | suspicious |
| 7 | Sir John Oldcastle | 0.0933 | 0.0259 | suspicious | yes | authentic |
| 8 | The Merry Devil of Edmonton | 0.0897 | 0.0203 | suspicious, borderline | yes | authentic |
| 9 | Thomas Lord Cromwell | 0.0894 | 0.0248 | suspicious, borderline | yes | authentic |
| 10 | King Henry VIII | 0.0716 | 0.0158 | authentic, borderline | | authentic |
| 11 | Sir Thomas More | 0.0667 | 0.0138 | authentic | yes | authentic |
| 12 | Pericles | 0.0612 | 0.0189 | authentic | | authentic |

All 49 are in the report's table and in `scores.csv`; the lowest are Titus Andronicus (0.0216) and
Romeo and Juliet (0.0241).

**Success metric 1, stable labels: pass.** Each run thresholded on its own scores: 0 of the 35 judged
creations changed label (the consensus cases and any creation borderline in some run are exempt;
`stability.csv`). Counted over all 49, 48 keep one label in the three runs; the one that does not,
King Henry VIII, is exempt and borderline (suspicious in run 1 only). That is above Book A's bar of
40 of 49 and the 43 its wording implies (Book B section 9). The three runs rank the creations alike (Spearman 0.936, 0.916 and 0.917 between
pairs) and each run's nine highest are the same nine. Their levels differ: the mean score is 0.0637
in run 1, 0.0599 in run 2 and 0.0408 in run 3, so most of the spread across runs is a shift of the
whole run, not a reordering. Every merged profile passed the source check; run 3's is the longest
(315 words against 254 and 241) and is the only one that opens on "a mix of blank verse ... and prose".
That this is why its rewrites change less is a hypothesis, not tested.

**Success metric 3, the five consensus cases: fail, 0 of 5** (at least 4 required).

| Case | Co-author | Score | Rank of 49 | Label |
|------|-----------|-------|------------|-------|
| King Henry VIII | John Fletcher | 0.0716 | 10 | authentic, borderline |
| King Henry VI Part 1 | Christopher Marlowe | 0.0516 | 21 | authentic |
| Timon of Athens | Thomas Middleton | 0.0423 | 31 | authentic |
| King Henry VI Part 2 | Christopher Marlowe | 0.0342 | 38 | authentic |
| King Henry VI Part 3 | Christopher Marlowe | 0.0288 | 45 | authentic |

**The injected noise: both foreign creations above `tau`.** The Fatal Dowry scored 0.2192 in run 2,
the highest score of that run by far (the highest creation reached 0.1366). James the Fourth scored
0.0874 in run 3, fourth of 50 in that run, the lowest-scoring run.

**Agreement with the prior study** (Table 7's fifteen, I47): both suspicious 5, both authentic 30,
only ours 4 (The Two Noble Kinsmen, Sir John Oldcastle, The Merry Devil of Edmonton, Thomas Lord
Cromwell), only the prior study's 10 (A Lover's Complaint, A Midsummer Night's Dream, King Henry V, King
Henry VI Parts 1 and 3, King John, Locrine / Mucedorus, The Comedy of Errors, Timon of Athens, Venus and
Adonis). 35 of 49 agree; Cohen's kappa 0.243. Four of the prior study's ten are the four supplied files
that needed a step in F-18 and are on its list (King John, A Midsummer Night's Dream, The Comedy of
Errors, King Henry VI Part 1); all four are authentic here, ranked 42, 32, 17 and 21.

**An observation that was not pre-registered.** `data/corpus_sources.yaml` marks 12 creations
apocryphal. 8 of the 9 suspicious creations are among them; their scores are higher than the other 37
creations' (Mann-Whitney U, one-sided, AUC 0.905, p = 1.5e-5). The four apocryphal creations below `tau`
are Sir Thomas More, Fair Em, Locrine / Mucedorus and King Edward III (ranks 11, 14, 16 and 40). This is
a description of the result, not a success metric, and the apocryphal list was not written to test it.

**What it means.**

1. **The method separates whole works by other hands** (qualified by F-27: most, not all). The highest scores belong to plays Shakespeare
   is not thought to have written, and both foreign creations land above `tau`, one of them far above
   everything in the corpus.
2. **It does not flag collaborations in which Shakespeare wrote much of the play.** All five consensus
   cases fall below `tau`; King Henry VIII alone comes near it. A creation's score is the mean of its
   chunks, so the passages of a second hand are averaged with Shakespeare's. The chunk deltas are
   already recorded (`deltas/`), so whether the chunks of King Henry VIII that tradition gives to
   Fletcher score higher than the rest can be measured without a call. That analysis is not part of
   the specification and is put to the supervisors (Q26). The averaging was tested later as an
   explanation and is not supported for three of the five plays (F-21, point 3).
3. **The labels are stable; the level of a run is not.** Success metric 1 passes, the order of the
   creations hardly changes, and the run-to-run spread is mostly a level shift that follows the run's
   profile and noise creation (F-17).
4. **The agreement with the prior study is modest (kappa 0.243).** It is reported in both directions.
   Whether the prior study read King John and A Midsummer Night's Dream with the play appended to them
   (F-18) is a question for its authors; it bears on four of the ten creations only it flags.

**Note on paths.** The run was given absolute paths for its cache and run directory (`llm.cache_dir`,
`run.out_dir`), which name the first computer's user folder. In the committed copy of
`config.snapshot.yaml` those two values are written as the defaults `cache` and `runs`; nothing else
differs. The config hash in the run id (`3e835e18`) was computed with the absolute paths.

**Action.** The report and the artifacts are committed (#58), and the run reproduces byte for byte from
its archive (F-19); Part 7 of the notebook shows it in Colab. Q26 goes to the supervisors with the
result. The experiments that follow (I49) use this run as their baseline: the control experiment, the
validation checks and, once Q25 is answered, the Stage 2 sweep.

---

### F-06. Control experiment
**Milestone:** M13. **Status:** measured; **success metric 2 passes.**

Paired t-test on per-chunk deltas, Mode A versus Mode B. Report p-value, mean difference with a
confidence interval, Cohen's `d`, Wilcoxon signed-rank, achieved power, and sample size.

This is the finding that decides whether the method measures something real or reproduces what the
model already knows. Report the outcome plainly in either direction.

**Run:** `20261216T1839-ff6f0132-s20260731-full`, live, 2026-12-16, code at `b5defab`,
`python -m mmlsa experiment control --config configs/full.yaml --set llm.requests_per_minute=240 --yes`,
the configuration of the run of record (F-21). A stratified sample of 300 of the 2,663 chunks, each
rewritten under the run's profile (Mode A) and under the generic instruction naming the author
(Mode B, I38). Step 1 and the 300 Mode A rewrites are the run of record's own requests and came from
the cache (321 calls); the 307 Mode B calls were live, 7 of them retries after validation. 191,303
input and 192,238 output tokens, **$0.34**. No pair was lost. Its `code_version.json` reads `dirty: true` only
because the checkout held the run of record's generated report, untracked (#73); no code differed.

| | |
|---|---|
| pairs | 300 of 300 |
| mean delta, Mode A (profile) | 0.0292 |
| mean delta, Mode B (generic) | 0.0750 |
| mean difference A - B | **-0.0458**, 95% CI -0.0567 to -0.0348 |
| paired t | -8.220, df 299, two-sided p = 6.3e-15 |
| Cohen's `d_z` | -0.475 |
| Wilcoxon signed-rank | statistic 6,119.5, two-sided p = 3.2e-20 |
| achieved power, post hoc | 1.000 |

**Verdict: pass.** Rewriting toward the extracted profile changes a chunk's function words about 40
percent as much as rewriting toward the model's own idea of the author. Every figure is in
`runs/20261216T1839-ff6f0132-s20260731-full/summary.md` and `control.json`; `pairs.csv` holds the
300 pairs of deltas.

**What it means.** The profile carries information the model does not supply on its own: the
distance the method measures is the distance to the corpus as described, not to a memorized picture
of its author. The effect is medium by Cohen's convention, and the sample was fixed before the run
(I38), so the power is not what made it significant.

**Update, 2026-12-30:** the same 300 chunks under the profiles of runs 2 and 3 pass as well, run 2 with about half the effect (F-31).

---

### F-07. Synthetic mixture: a Marlowe passage usually scores higher than the work around it, and never lifts the work over `tau`

**Milestone:** M14, the mixture check (`docs/SPEC.md` section 7). **Status:** measured; **fail.**
**Run:** `20261224T1129-f08a83cc-s20260731-mixture`, live, 2026-12-24, code at `e94d0e9` (clean tree), against the run
of record (F-21): `python -m mmlsa experiment mixture --config configs/full.yaml --baseline 20261216T1757-ff6f0132-s20260731-full --set
llm.requests_per_minute=240 --yes`. 800 consecutive words of a Marlowe play replace 800 words in each of the three
clearly authentic creations with the lowest scores; places and passages are drawn by the seed. 27 live calls, none
failed; $0.03.
**Prediction** (written on #46 before the first call): fail, because about 3 chunks of 38 to 64 cannot carry the mean
over `tau`; the peak at the passage in at most 1 of 3.

**Result: 0 of 3 above `tau`, the peak at the passage in 1 of 3.** As predicted. The check asks for 3 and 3.

**With larger passages.** The same command with `--set experiment.mixture.splice_words=4000`
(`20261224T1130-7f973c56-s20260731-mixture`, $0.12) and `=8000` (`20261224T1131-8c18ac5c-s20260731-mixture`, $0.20). These
were announced with the prediction as an extra measurement and do not change the verdict.

| Marlowe in place of | 800 words: score, passage / rest | 4,000 words | 8,000 words | Without Marlowe |
|---|---|---|---|---|
| Romeo and Juliet (Doctor Faustus) | 0.0163, 0.0324 / 0.0155 | 0.0180, 0.0264 / 0.0163 | 0.0234, **0.0330** / 0.0187 | 0.0157 |
| The Rape of Lucrece (Edward II) | 0.0194, **0.0473** / 0.0170 | 0.0220, **0.0306** / 0.0184 | 0.0211, **0.0260** / 0.0150 | 0.0175 |
| Titus Andronicus (Tamburlaine) | 0.0185, 0.0069 / 0.0192 | 0.0174, 0.0200 / 0.0167 | 0.0150, **0.0181** / 0.0130 | 0.0187 |

*Score: the whole spliced text. Passage / rest: the mean delta of the chunks that hold Marlowe and of the others. Bold: the
text's highest chunk is at the passage.*

At 8,000 words the peak is at the passage in 3 of 3. That is weaker than it sounds: the passage is then 21 of the 38 to 64
chunks, so a peak anywhere would fall there about 36 to 61 percent of the time.

**What it means.**

1. **A foreign passage does leave a trace.** In 8 of the 9 texts the chunks with Marlowe have a higher mean delta than the
   rest, up to 2.8 times. The exception is the 800-word passage in Titus Andronicus.
2. **The trace is not enough for a label.** The Marlowe chunks average 0.007 to 0.047, below `tau` = 0.0487 in all nine.
   So for this author no share, however large, would be expected to turn a work suspicious, and the limit is not only that the mean
   dilutes a short passage (Q21, point 4). The Jew of Malta, a whole play by Marlowe, is below `tau` too (F-27).
3. **It fits success metric 3.** Marlowe is the co-author claimed for the three parts of King Henry VI, and none of them is
   flagged (F-21, F-26). Part 1 was the nearest to `tau` of the three, and that closeness was its old spelling (Q27, F-26).

---

### F-08. Noise robustness: no clear label moves without the foreign texts, and they cause most of the spread between runs

**Milestone:** M14. **Status:** measured; **the noise check passes.**
**Runs:** without noise `20261216T1943-8a6766d3-s20260731-full`, live, 2026-12-16, at `b5defab`
(`dirty: false`), the run of record's configuration with `--set noise.enabled=false` (and
`--set llm.requests_per_minute=240`, which changes no request). 8,060 calls: 2,712 from the cache (run 1,
whose requests are the run of record's run 1, and the extraction bins the foreign texts had not
changed), 5,348 live; none failed. 7,446,483 input and 3,337,601 output tokens, $6.87, 24 minutes.
The check: `python -m mmlsa experiment noise --config configs/full.yaml --with-noise
20261216T1757-ff6f0132-s20260731-full --without-noise 20261216T1943-8a6766d3-s20260731-full`, run
`20261216T2008-167df6c8-s20260731-noise`, no model calls. Both run directories' small files are
committed; the check's `CHANGES.md` lists the one field changed in the copy.

**The check.** `docs/SPEC.md` section 7: no creation outside the borderline band of either run may
change label. **0 of 34 changed; 15 borderline creations are left out.** Pass.

| | With noise (F-21) | Without noise |
|---|---|---|
| `tau` | 0.0487 | 0.0424 |
| suspicious | 9 | 12: the same 9, plus King Henry V, King Henry VI Part 1 and Locrine / Mucedorus |
| bimodality flag | raised | raised (gap 0.42 SD at the split, against 0.5) |
| median SD of a creation's score over the 3 runs | 0.0111 | 0.0019 |

The three creations that join the suspicious set were all borderline in the run of record (ranks 12 to
14, within 0.0062 of its `tau`). The two runs' scores correlate at Pearson 0.957 and Spearman 0.945.
43 of 49 creations score lower without noise (median ratio 0.85): the runs with a foreign text in the
profile move every score up as well as apart. Without noise the run of record's nine suspicious creations
are nine of the ten highest; the tenth is King Henry V, which rises from rank 13 to 6. The seven
apocryphal plays of F-21's suspicious set stay suspicious.

**Where the foreign texts landed** (from the run of record's `noise_diagnostics.csv`): The Fatal Dowry
0.1162 in run 2, rank 2 of 50; The Scottish History of James the Fourth 0.0740 in run 3, rank 3 of 50.
Both are above `tau`, as F-21 reports.

**The spread between runs comes mostly from the noise.** Without noise the median spread of a
creation's score over the three runs falls from 0.0111 to 0.0019, about a sixth. What is left has two
sources, both measured here:

- Runs 2 and 3 sent the same 2,663 rewrite prompts, about eleven minutes apart, each under its own
  cache key (I32). 2,281 answers (85.7 percent) came back byte for byte the same; the largest difference
  between a creation's `s_2` and `s_3` is 0.0040. This matches the calibration check (F-22: 90 of 100
  chunks gave the same text five times).
- Of the 20 extraction bins, 19 got the same answer as in the run of record. Bin 15 sent the same
  prompt (`prompt_sha256` equal) and got a different answer at 19:44 than at 17:57; asked again at 19:55
  it gave the 19:44 answer. That changed the merged profile of runs 2 and 3, so run 1 (from the cache)
  differs from them: median `|s_1 - s_2|` 0.0030, largest 0.0233.

This answers the question F-21 left open for Q28: the chunk-level variation the sweep found (F-03) is
mostly the foreign text in each run's profile, not the model. More runs would add more foreign
profiles, not less spread. It also qualifies F-17: at temperature 0 the model answers an identical
request identically most of the time, not always; at this scale about one rewrite in seven, and one
long extraction request in twenty, came back different.

### F-09. The first real calls, and the model of record

**Milestone:** M9. **Status:** measured, partial. **Runs:** `compare-20260829T1200-s20260731`
(mini fixture), `compare-20260829T1212-s20260731` (mini fixture), `compare-20260829T1216-s20260731`
(five real creations).

The project's first live API calls, on 2026-08-29. Four things were measured that no offline test
could have produced.

**1. The model named in the configuration could not be called at all.** `gemini-2.5-flash` returns
`404 NOT_FOUND` — "no longer available to new users" — to any project created after its cutoff. It is
still listed by `models.list()`, so the catalogue is not the authority on what a key can reach. The
model of record is now `gemini-3.5-flash`, chosen on measured behaviour: see `DECISIONS.md` I28 and
`OPEN_QUESTIONS.md` Q16.

**2. The free tier allows 5 requests per minute per model**, reported as quota
`GenerateRequestsPerMinutePerProjectPerModel-FreeTier`. `configs/default.yaml` had asked for 240 at
concurrency 8, which is 48 times over, and the first run lost every rewrite to a 429 while the runner
retried into the same wall. Now 5 and 1. **This sets the scale of everything remaining:** a full-corpus
run of roughly 7,500 calls is about 25 hours of wall clock on the free tier, so M12 needs either a paid
tier or a schedule.

**3. On real text the rewrites are clean.** Ten chunks drawn round-robin from five creations, of which
seven produced usable rewrites and three were lost to 429s. No response needed cleaning, no preamble,
no code fence. Length ratios 0.9875 to 1.0425 against a permitted band of 0.60 to 1.60, and content
retention 0.89 to 0.99. Per-chunk deltas, after the correction in F-10:

| creation | chunk | delta | length ratio | content retention |
|---|---|---|---|---|
| a_yorkshire_tragedy | 11 | 0.0188 | 1.0000 | 0.949 |
| a_yorkshire_tragedy | 12 | 0.0888 | 1.0100 | 0.890 |
| king_henry_viii | 36 | 0.0265 | 0.9925 | 0.983 |
| king_henry_viii | 37 | 0.0227 | 1.0275 | 0.926 |
| the_life_of_timon_of_athens | 31 | — | 1.0425 | 0.988 |
| the_life_of_timon_of_athens | 32 | — | 1.0000 | 0.962 |
| the_tragedy_of_hamlet | 11 | 0.1399 | 0.9875 | 0.982 |

Mean delta over the five scored at the time, 0.0593, standard deviation 0.0534. **No weight should be
put on that number.** It is five chunks from five creations with no ground truth attached, and the two
Timon chunks were not scored in that run because of F-10. It establishes that the pipeline produces
plausible deltas end to end on real text, and nothing more.

**4. The profile comes back contrastive on real text too.** First written here as "the mini fixture
is not a rehearsal for real text", on the evidence that the fixture produced a contrastive profile and
three-version rewrites while real text produced clean ones. **That conclusion was wrong and is
corrected here**: the clean *rewrites* were real, but the *profiles* from the PoC corpus enumerate the
creations exactly as the fixture's did — 9 references to "Creation N" from `gemini-3.5-flash` and 12
from `gemini-3.1-flash-lite`, in run `compare-20260829T1247-s20260731`. For example: "Creation 1 uses
earthy, domestic, and often bawdy language ... Creation 2 and 4 utilize formal, courtly, and political
lexicon."

What the fixture changed was only whether Step 3 *acted* on the enumeration. It is the more serious
half of the problem, because it is silent: see `OPEN_QUESTIONS.md` Q15, now raised from a possibility
to an observation, and the threat-to-validity note below.

### F-11. Model comparison, the M9 acceptance artifact

**Milestone:** M9. **Status:** measured. **Run:** `compare-20260829T1247-s20260731`.
Ten identical chunks, drawn round-robin from the five PoC creations, seed 20260731.

| model | ok | mean delta | sd | length ratio | retention | needed cleaning | latency ms |
|---|---|---|---|---|---|---|---|
| `gemini-3.5-flash` | 7/10 | 0.0516 | 0.0460 | 1.009 | 0.954 | 0 | 2814 |
| `gemini-3.1-flash-lite` | 10/10 | 0.0323 | 0.0327 | 1.001 | 0.958 | 0 | 3098 |

The three chunks missing from the first row are the daily free-tier quota, not the model: see the note
on 20 requests per day in F-09.

**Output cleanliness.** Neither model needed cleaning on any chunk: no preamble, no code fence, no
commentary. Length ratios sit within 1 per cent of the original and content retention above 0.95 for
both. On this evidence the validation checks are not doing much work on real text — which is the
desired state, and the opposite of what the mini fixture suggested.

**Rewrite fidelity, read by hand.** Both models change function words and pronouns and leave content
words alone, which is precisely what the distance metric reads: "You speak like a green girl" becomes
"Thou speakest like a green girl", "teach you" becomes "teach thee", "yourself" becomes "thyself".

**They archaize rather than modernize.** This is worth stating because `docs/TESTING.md` section 7
names quiet modernization as the failure that would inflate every delta uniformly and look like a
working method. The observed direction is the opposite: the extracted profile describes archaic
second-person forms, and both models move the text toward that norm. The delta is therefore reading
distance from the corpus norm, which is the intent.

**Where they differ, and why it favours the smaller model.** `gemini-3.5-flash` reformats prose into
verse lines, **inserts words that were not there** ("yfaith"), and produces occasional broken grammar
("Ay, fashion you may call'st; go to"). `gemini-3.1-flash-lite` preserves the original layout and
stays grammatical ("Ay, fashion thou mayst call it"). Insertion is the more serious fault: it is
content the original did not have, and it is measured as style.

**Recommendation, for the supervisors' agreement.** `gemini-3.1-flash-lite` on this evidence, on three
grounds: it completed every chunk, it altered layout least, and it did not insert content. Its lower
mean delta (0.0323 against 0.0516) is **not** part of the argument — a lower delta is not a better
model, and reading it that way is the error `summary.md` warns against in its own header. Ten chunks
and one provider is thin evidence; a second provider should be measured before M12 if a key can be had.

### F-10. The refusal check discarded lines of dialogue, not refusals

**Milestone:** M9. **Status:** found and fixed. **Run:** `compare-20260829T1216-s20260731`.

Two of the ten chunks were rejected with reason `refusal` while returning full-length, in-style,
high-retention rewrites. The cause was a substring scan of the whole response against the refusal
markers, matching lines spoken by a character:

| chunk | marker matched | the line |
|---|---|---|
| 31 | `i will not` | `I will not kiss thee; then the rot returns` |
| 32 | `i cannot` | `Keep it, I cannot eat it.` |

Both phrases appear in the **original** passage as well as in the rewrite, so the check was not reading
the model's behaviour at all. The damage is not the lost chunk but the manner of the loss: chunks were
discarded **as a function of their content**, so the surviving sample of a creation was biased toward
passages whose characters happen not to refuse anything, and a creation with many such lines could
cross `rewrite.max_failed_fraction` and be marked unreliable for its subject matter.

Fixed by anchoring the scan to the opening of the response (`DECISIONS.md` I27,
`rewrite.validation.refusal_scan_chars`, default 200). Re-validating the two stored responses under the
fix accepts both, at content retention 0.988 and 0.962 and length ratios 1.0425 and 1.0000. Usable
chunks in that run go from 5 of 10 to 7 of 10.

**Worth stating plainly:** 612 offline tests did not catch this, and could not have. The suite's
pathological responses were all written by us, and we wrote refusals that look like refusals. It took
one real creation's dialogue to expose it. Regression tests now cover the three markers most likely to
appear in dramatic speech.

**A third form, found in the first run of record (2026-12-15, #64).** Four chunks failed as refusals
and none was one. King Richard III's chunk 7 opens mid-line, "cannot forgive, Lo here I lend thee this
sharp-pointed sword", because the chunk boundary fell after the "I"; the rewrite restored it, the
passage itself lacks "I cannot", and the chunk failed in all three runs. Sir John Oldcastle's chunk 50
failed in run 2 on "I cannot make this gew-gaw stand". A marker now counts only when the task follows
it within eight words of the same sentence, or when it is "as an AI" (`DECISIONS.md` I50). Measured
before the change, with no call:

| What was re-validated | Old rule flags | New rule flags |
|---|---:|---:|
| The run's 8,199 stored rewrites, against their chunks | 4 (the four above) | 0 |
| The 730 sentences of the 49 creations and 9 noise texts that hold a marker, each read as a rewrite's opening | 730 | 0 |
| The refusal forms in `tests/unit/test_rewrite_validation.py` | all | all |

The repeated run of record uses the new rule, so these chunks are no longer rejected for what a character says.

### F-12. The free tier caps input tokens per minute, and a retried profile call can exhaust it

**Milestone:** none; the Colab notebook asked for at meeting 1. **Status:** measured.
**Runs:** `runs/notebook/live/20261121-133013` (failed) and `runs/notebook/live/20261121-133338`
(succeeded), both from `notebooks/run_in_colab.ipynb` on 2026-11-21. Local, not committed.

The free tier limits input tokens as well as requests: **250,000 input tokens per minute per model**
for `gemini-3.1-flash-lite` (quota `GenerateContentInputTokensPerModelPerMinute-FreeTier`). A profile
request for *Macbeth* and *Henry VIII* is **69,883 input tokens**; the dry-run estimate was 62,801.

**The failure.** The service answered 503 three times in a row, and each retry resent the whole
request. The fourth attempt crossed the per-minute token quota, and the remaining attempts got 429.
With `llm.max_transient_retries` at 5 the profile failed, and the comparison had nothing to rewrite
against. The runner's token bucket did not prevent it: it estimates tokens from words plus
`max_output_tokens`, about 30 per cent under the real count here, against a 1,000,000 budget sized
for a paid tier.

**The fix, in the notebook only.** With `llm.tokens_per_minute=100000` and
`llm.max_transient_retries=8` (the notebook's `FREE_TIER` setting) the same command succeeded: the
profile on its first attempt, three rewrites on their second attempt after a 503, 6 of 6 rewrites
usable, mean delta 0.0867 (sd 0.0453), 7 calls. Run again, it issued no calls and reproduced every
delta exactly. `configs/default.yaml` is unchanged, because the runs of record are planned on a paid key.

**Three observations, none of them a result.**
1. The profile came back contrastive again ("Creation 1 ... Creation 2 ..."), as in F-09 and Q15.
2. The rewrites added Markdown emphasis to speaker names and stage directions (`**KING.**`,
   `[*King takes his seat*]`), which the August rewrites did not. FWED is unaffected, because
   asterisks and brackets are stripped as edge punctuation, but the layout changed.
3. The per-play means, *Macbeth* 0.0908 and *Henry VIII* 0.0826 on three passages each, say nothing
   at this size, and are shown in the notebook only as a preview of Step 5.

### F-13. The notebook runs in Colab end to end, and the remaining project is costed from measurement

**Milestone:** none; preparation for M10 to M14. **Status:** measured.
**Run:** the Colab notebook on the `notebook-review-fixes` branch, 2026-11-24, code at `4df8129`,
results kept in the Colab runtime for this run (Drive not mounted). Not committed.

**The notebook.** Every cell ran without error in Google Colab. Parts 1 to 3: 70 corpus checks, the
mini run's tau 0.0517 with `mini_beta` suspicious. Part 4 on `gemini-3.1-flash-lite`: 7 of 7 calls
answered after 11 responses of 503 (service busy) were retried; **76,853 input and 4,268 output
tokens**. The passage the notebook explains scored FWED 17 / 189 = 0.0899, equal to the pipeline's
recorded delta and to the value measured on 2026-11-21. Part 5 issued no calls and reproduced every
delta. The Part 6 dry run planned 972 calls.

**The profile is about 500 tokens.** The extracted profile was 316 words in the six structured
sections, so every rewrite prompt carries roughly 500 tokens of profile, not the 1,500 assumed in
`docs/reviews/2026-11-23-colab-notebook-and-cost.md`.

**The token model.** Input per rewrite call = 75 (template) + profile + `P` x 1.58 tokens; output =
`P` x 1.58 (a rewrite is as long as its passage, F-11); a profile call reads its corpus at 1.58
tokens per word (F-12). On this run it predicts 77,067 input and 4,291 output tokens against the
measured 76,853 and 4,268, within 0.5 per cent.

**Calls per experiment**, from `run --dry-run` with each experiment's settings (`P` = 400 and
`M` = 3 unless stated):

| Experiment | New calls, upper bound | Cost on `gemini-3.1-flash-lite` |
|---|---|---|
| M10 proof of concept | 972 | $1.43 |
| M11 stability and `P` sweep (`P` 200 to 600 at `M` = 5) | 9,181 | $10.84 |
| M12 full corpus | 8,270 (not 7,500) | $12.20 |
| M13 control, Mode A and B on 300 chunks | about 600 | $1.23 |
| M14 calibration, 100 chunks x 5 | 500 | $0.66 |
| M14 held-out, 7 texts | 1,836 | $2.41 |
| M14 noise test, no-noise runs 2 and 3 | 5,374 | $7.05 |
| M14 synthetic mixture | 540 to 8,259, by design | $1.15 to $11.28 |
| **Total** | **27,000 to 35,000** | **$37 to $47**, plus 5 per cent for retries |

Prices from Google's pricing page on 2026-11-24: `gemini-3.1-flash-lite` $0.25 input and $1.50
output per million tokens. The same work costs $56 to $72 on `gemini-3.5-flash-lite` and $98 to
$125 on `gemini-3.8-flash`, whose price doubles on 2027-01-01. Upper bounds: reuse through the
cache (M10's runs inside M11, M12's run 1 inside M13 Mode A) lowers them. M17, purification, is
optional and not counted; it could add up to five full runs.

**What the project's API key can do.** Read from Google AI Studio for the project `mmlsa-phase-b`:
**free tier, no billing set up.** On the free tier `gemini-3.1-flash-lite` and
`gemini-3.5-flash-lite` now allow **15 requests a minute, 250,000 input tokens a minute and 500
requests a day** each; every other text model allows 20 a day. Tier 1, once billing is set up,
allows about 4,000 a minute and 150,000 a day for the same model. A Google AI Pro subscription on
the same account does not change the tier by itself, but it includes 10 dollars a month of Google
Cloud credit through the Google Developer Program, which the Gemini API can draw on once billing is
set up with a 5 dollar prepayment and the credit is claimed in AI Studio. Colab's built-in
`google.colab.ai.generate_text` is no substitute for the API: it takes a prompt and a model name
only, with no `temperature`, and returns text without token counts or a model version.

**Consequences.**
1. **M10 fits the free tier**: 972 calls is two days at 500 a day, and its profile requests (about
   160,000 tokens, up to 210,000 with an injected creation) fit under the per-minute token limit,
   narrowly: a retried profile call inside the same minute would not (F-12).
2. **The whole project does not**: 54 to 70 days at 500 a day, and the full corpus packs into three
   profile requests of about 560,000 tokens each, which exceed the free tier's 250,000 tokens per
   minute and cannot succeed there at all. `profile.context_budget_tokens` could pack smaller bins,
   but that changes `k`, a method parameter, so it needs the supervisors' agreement.
3. **`gemini-3.5-flash`, the provider default in `src/mmlsa/llm/providers/gemini.py`, is gone**:
   it is absent from the pricing page and from the project's model list. Any run that leaves
   `llm.model_id` null would fail. The notebook already passes `MODEL` (review N4).

**Decided 2026-11-24 by Miron and Eliran, #7 and #13:** M10 runs on the paid tier only, as planned
in #4. Consequence 1 says what the free tier could hold, not the plan, and notebook Part 6 keeps its
paid-only gate.

---

### F-14. Saved answers survive a new Colab session, and an em dash can hide a function word

**Milestone:** none; preparation for M10. **Status:** measured.
**Run:** the Colab notebook at `15513b3` (`main`), 2026-11-24 evening, Google Drive mounted,
results in `MyDrive/mmlsa`. Not committed.

**A re-run costs nothing, across sessions.** First session: Part 4 made 7 live calls, with
76,853 input and 4,268 output tokens, the same counts as the morning's run in F-13, as expected at
`temperature = 0`; Part 5 then made none. The runtime was deleted (*Disconnect and delete runtime*)
and the notebook run again in a fresh one: Part 4 made **0 new calls, 7 from the cache on Drive**,
and every delta was identical (mean 0.0867, sd 0.0453, 6 of 6 usable). The morning's 7 answers had
been lost, because Drive was not mounted then. A run of record must therefore keep
`llm.cache_dir` on Drive, or copy it there. `run --dry-run` does not consult the cache: it reports
every call as new (`RunPlan.cached_calls` is never filled).

**An em dash between two words hides a function word.** In passage `king_henry_viii_0036` the
original reads `There - on my conscience` and the rewrite `There—on my conscience`. The tokenizer
strips dashes only at the edges of a token (`EDGE_PUNCTUATION`), so `There—on` stays one token and
`on` drops out of the rewrite's function-word sequence: FWED counts a deletion that is no change of
style, 1 of the passage's 17 edits. If Gemini joins words with em dashes more often than the
Gutenberg texts do, every delta rises slightly. Raised as #15; like Q10 it changes every
delta, so it should be settled before M10.

**The profile names the plays.** The extraction prompt omits titles and the author, yet the profile
calls its two creations "Henry VIII" and "Macbeth": the model recognises the texts. This is the
memorization risk that the control experiment (M13) measures.

**The notebook's M10 estimate.** Before #13 the Part 6 dry run printed about $1.74, because it
assumed 1,500 profile tokens per rewrite; since #13, with the measured 500 (F-13), it prints about
$1.48, close to the $1.43 of the cost table.

---

### F-15. The M10 pilot: the style profile describes only the first play, and the prediction fails

**Milestone:** M10, as a pilot. Not a run of record: Q10, Q15 and the em dash (#15) were still open.
**Status:** measured.
**Runs:** `20261124T1848-9ca6d014-s20260731-poc`, live, 2026-11-24, at `b210093` (#19), with
`configs/poc.yaml`, `gemini-3.1-flash-lite`, `M = 3`, `P = 400`, noise on: 1,005 calls, 1,738,992
input and 610,981 output tokens, $1.35, six minutes. Fourteen rewrites failed: twelve on the refusal
check, all of them false refusals (#20), and two chunks of the noise plays as too short. After #24 the
run was recomputed at `8fe984d` in `--mode replay`, with no new call, as
`20261124T2009-363c8cee-s20260731-poc`; only the two too-short noise chunks still fail. The numbers
below are from the replay. Both
run directories and the saved answers are on the first computer, outside the repository, not committed.

**Prediction (in `configs/poc.yaml` before the run):** Macbeth and Hamlet authentic; Henry VIII,
Timon of Athens and A Yorkshire Tragedy suspicious.

**Result.**

| Creation | Expected | `score_mean` | `s_1` | `s_2` | `s_3` | Label |
|----------|----------|--------------|-------|-------|-------|-------|
| A Yorkshire Tragedy | suspicious | 0.0565 | 0.0435 | 0.0705 | 0.0557 | suspicious |
| Henry VIII | suspicious | 0.0340 | 0.0201 | 0.0396 | 0.0423 | authentic |
| Macbeth | authentic | 0.0288 | 0.0178 | 0.0354 | 0.0333 | authentic |
| Hamlet | authentic | 0.0284 | 0.0198 | 0.0336 | 0.0318 | authentic |
| Timon of Athens | suspicious | 0.0266 | 0.0173 | 0.0354 | 0.0271 | authentic |

`tau = 0.0453`, exact Otsu, bimodality check passed. Both noise plays scored above `tau` in their run:
The Fatal Dowry 0.1150 (run 2), James the Fourth 0.0685 (run 3). Run 1, without noise, scored about
half of runs 2 and 3 for every play (mean 0.0237 against 0.0429 and 0.0380); not yet explained (`OPEN_QUESTIONS.md` Q19).

**Verdict.** The prediction fails: one of three suspicious creations found, and Timon is the lowest
score of all. The reason is below, and it means the run did not test the method as specified.

**The profile is a profile of A Yorkshire Tragedy.** In every run the whole input fitted one bin
(estimated 137,657, 212,025 and 169,815 tokens), so Step 1 was one extraction call and no merge call.
The creations are rendered in the order of their identifiers, so A Yorkshire Tragedy is Creation 1 in
every run. The profile that came back describes that play alone:

1. Of the examples the profile quotes, every one that occurs in only one play of the run comes from A
   Yorkshire Tragedy: six in run 1 (*money, money, money*; *bastards, bastards, bastards*;
   *codpiece*; *mortgage*; *scrivener*; *slidd*), four in run 2, two in run 3. None comes from the
   other four plays or from the noise play. Each example was searched for, as a whole word, in the
   chunk text of every play in the run.
2. Its prose retells that play: "the low-register, bawdy prose of the servingmen and the elevated ...
   blank verse of the husband and wife", "financial and legal terminology ... reflecting the domestic
   and economic themes of the play".
3. Step 3 follows it. In the original chunks of Henry VIII, Timon, Hamlet and Macbeth those example
   words occur 3 times; in their rewrites 218 times in run 1 (*yfaith* 159), 64 in run 2 (*ninny* 56)
   and 62 in run 3 (*spurns* 57). The Henry VIII prologue's "Such as give / Their money out of hope
   they may believe" comes back as "Their money—money, money—out of hope". These are mostly content
   words, which FWED sees only through the sentences built around them, so the counts show what the
   rewrite is steered toward, not the size of the effect on the deltas.

Every chunk was therefore rewritten toward the style of one non-Shakespearean play rather than toward
a generic norm. This is a different failure from the one in Q15, where the profile enumerated the
creations; here it covers one of them.

**The same request gave a different answer three months apart.** Run 1's extraction request is
byte-identical to the one M9 sent for `gemini-3.1-flash-lite` (cache key `1305fbf8…`, the same prompt
hash, `temperature = 0`, the same model id). On 2026-08-29 the answer had 675 output tokens and 6,270
characters and described all five creations (Q15). On 2026-11-24 it had 451 output tokens and
about 2,100 characters and described Creation 1 only. Either the service changed behind the same
model name or `temperature = 0` is not deterministic at this length; we cannot tell which. One call
decides the profile of a whole run, so it is the saved answer, replayed, that makes a run
reproducible, not the request.

**Scene by scene.** Chunks were mapped to scenes through the act and scene headings in their text,
and scenes to authors: Henry VIII after Spedding (1850), Shakespeare in 1.1, 1.2, 2.3, 2.4 and 5.1,
Fletcher in the rest, with 3.2, which they share, left out; Timon with Middleton in 1.2 and 3.1 to
3.6, after Holdsworth and Jowett. A chunk counts for an author when at least three quarters of its
words fall in that author's scenes. Mean delta per chunk, averaged over the three runs:

| Play | Shakespeare | Co-author | Mann-Whitney, two-sided |
|------|-------------|-----------|-------------------------|
| Henry VIII | 0.0459 (19 chunks) | Fletcher 0.0284 (31 chunks) | p = 0.036 |
| Timon of Athens | 0.0264 (32 chunks) | Middleton 0.0254 (16 chunks) | p = 0.86 |

Fletcher's scenes changed less than Shakespeare's, the reverse of the method's premise. His two
processional scenes (4.1, the coronation, and 5.4, the christening) score lowest (0.0231, 6 chunks),
but his other scenes are also below Shakespeare's (0.0296, 25 chunks). Neighbouring chunks are not
independent, so the p-values overstate the certainty. With the profile describing a third play, these
comparisons measure distance from A Yorkshire Tragedy and say nothing yet about the method; they are
the check to repeat once the profile is fixed.

**Action.** Q18 and agenda item J: how Step 1 should be run so that the profile describes the whole
corpus. Until that is settled, check the profile of every run before trusting its scores. Rerunning
the pilot with a corrected profile costs about the same as the pilot, $1.40.

---

### F-16. Smaller extraction bins: the profile describes what the plays share, and the order matches the prediction

**Milestone:** M10, as a second pilot (Q18, #49). Not a run of record: Q10 and Q15 are still open.
**Status:** measured.
**Run:** `20261128T1834-86d84184-s20260731-poc`, live, 2026-11-28, at `1b1647a` (`main` at `f0541f7`
plus the book draft), with `configs/poc.yaml` and one change from F-15:
`--set profile.context_budget_tokens=76000`, the smallest budget that still holds the largest creation
of the three runs (The Fatal Dowry, about 74,400 estimated tokens). `gemini-3.1-flash-lite`, `M = 3`,
`P = 400`, noise on as in F-15 (The Fatal Dowry in run 2, James the Fourth in run 3). 990 calls: 8
extraction, 3 merge and 979 rewrites, of which 10 were validation retries; none failed. 1,687,129
input and 614,311 output tokens, $1.34, about five minutes. The run directory and the
saved answers are on the first computer, outside the repository, not committed.

**Packing.** Step 1 now takes two or three extraction calls per run, then the specified merge call:

| Run | Extraction calls |
|-----|------------------|
| 1 | Timon + Hamlet; A Yorkshire Tragedy + Henry VIII + Macbeth |
| 2 | The Fatal Dowry; Timon + Hamlet; A Yorkshire Tragedy + Henry VIII + Macbeth |
| 3 | James the Fourth + Hamlet; A Yorkshire Tragedy + Henry VIII + Timon; Macbeth |

**The profile describes what the plays share.** The profile source check (I37) found, in none of the
three merged profiles, a quoted example that occurs in only one creation; in F-15 the first run's
profile quoted six from A Yorkshire Tragedy alone. Run 1's merged profile, 283 words, describes verse
and prose by social register, *thou* against *you*, soliloquies and asides, and rhetorical punctuation;
the one example the check could trace, *'tis*, occurs in all five plays. The merge call did what the
specification's prompt asks of it ("keep only patterns that are consistent across the analyses").

**Result.**

| Creation | Expected | `score_mean` | `s_1` | `s_2` | `s_3` | Label | In F-15 |
|----------|----------|--------------|-------|-------|-------|-------|---------|
| A Yorkshire Tragedy | suspicious | 0.1071 | 0.1090 | 0.1344 | 0.0779 | suspicious | 0.0565 |
| Henry VIII | suspicious | 0.0674 | 0.0587 | 0.0929 | 0.0506 | authentic | 0.0340 |
| Timon of Athens | suspicious | 0.0585 | 0.0399 | 0.1056 | 0.0300 | authentic | 0.0266 |
| Macbeth | authentic | 0.0382 | 0.0372 | 0.0414 | 0.0360 | authentic | 0.0288 |
| Hamlet | authentic | 0.0366 | 0.0344 | 0.0499 | 0.0254 | authentic | 0.0284 |

`tau = 0.0872`, exact Otsu over the five scores, bimodality check passed (separability 0.79), the split
falling between Henry VIII and A Yorkshire Tragedy. The binned cross-check puts its threshold at
0.0673, just under Henry VIII's 0.0674, the behaviour Q11 describes. The Fatal Dowry scored 0.1762 in
run 2, above `tau`; James the Fourth 0.0739 in run 3, below it.

**Verdict.** The ranking is the one the prediction implies: the three expected-suspicious creations
score above the two expected-authentic ones, where in F-15 Timon scored lowest of all. The threshold,
set on five scores, separates A Yorkshire Tragedy alone, so by label the prediction again finds one of
three. Every score is higher than in F-15, and `tau` nearly doubles (0.0453 to 0.0872).

**Scene by scene, the rule of F-15.** The same mapping code, run on F-15's replay, reproduces F-15's
table exactly; on this run:

| Play | Shakespeare | Co-author | Mann-Whitney, two-sided | In F-15 |
|------|-------------|-----------|-------------------------|---------|
| Henry VIII | 0.0808 (19 chunks) | Fletcher 0.0633 (31 chunks) | p = 0.36 | 0.0459 against 0.0284, p = 0.036 |
| Timon of Athens | 0.0526 (32 chunks) | Middleton 0.0613 (16 chunks) | p = 0.26 | 0.0264 against 0.0254, p = 0.86 |

Within the two co-authored plays the co-author's scenes do not stand out: Fletcher's still score below
Shakespeare's, no longer significantly, and Middleton's above, not significantly. So Henry VIII's
higher score is not carried by Fletcher's scenes. Neighbouring chunks are not independent, so the
p-values overstate the certainty.

**Noise (Q19).** The pattern of F-15, run 1 without noise at about half of runs 2 and 3, did not recur:
the mean over the five plays is 0.0558 in run 1, 0.0848 in run 2 (The Fatal Dowry) and 0.0440 in run 3
(James the Fourth). One foreign play does not simply raise every score. With one run per condition
and a different profile in each, the question stays open.

**At full scale.** `run --config configs/full.yaml --dry-run` with the same budget packs each run into
20 or 21 extraction calls: 65 profile calls in all, against 8,259 rewrites, 8,324 calls (F-13 planned
8,270). The corpus is sent once per run either way, so the cost hardly changes.

**Action.** Bring this to the supervisors with Q18: option 1 does what it was proposed for, at almost no
cost, and changes `k`. Until they decide, the run of record waits, as before, for Q18 and Q10.

### F-17. At temperature 0 the model answers an identical request identically, so without noise the `M` runs are copies

**Milestone:** M10, as a third pilot (Q19, #52). Not a run of record.
**Status:** measured.
**Run:** `20261204T2018-17b6bebb-s20260731-poc`, live, 2026-12-04, started at `8403f67` (`main` at
`48fd1aa` plus F-16's record; no code differs from `main`), with F-16's configuration and noise off:
`--set profile.context_budget_tokens=76000 --set noise.enabled=false`. `gemini-3.1-flash-lite`,
`M = 3`, `P = 400`. 783 calls: 263 from the cache (run 1, whose requests are F-16's run 1, and run 2's
two extraction calls, whose bins F-16's run 2 had sent too), 520 live; none failed. 712,259 input and
324,087 output tokens, $0.66, under three minutes. The run directory and the saved answers are on the
first computer, outside the repository, not committed.

**What came back.** Runs 2 and 3 sent the same prompts as run 1, each under its own cache key (I32),
and the model returned the same text every time:

- all 257 rewrites: the same response in all three runs, byte for byte (`response_sha256` in
  `calls.jsonl`);
- Step 1: the extraction answers and the merged profile are the same files in all three runs.

Run 1's answers were recorded on 2026-11-28 and those of runs 2 and 3 on 2026-12-04, so the answers
held across six days. Every `s_i` equals the others, `score_std` is 0 for every play, and the scores are
F-16's run 1 exactly.

| Creation | Expected | No noise (every run) | F-16 run 2, with The Fatal Dowry | F-16 run 3, with James the Fourth |
|----------|----------|----------------------|----------------------------------|-----------------------------------|
| A Yorkshire Tragedy | suspicious | 0.1090 | 0.1344 | 0.0779 |
| Henry VIII | suspicious | 0.0587 | 0.0929 | 0.0506 |
| Timon of Athens | suspicious | 0.0399 | 0.1056 | 0.0300 |
| Macbeth | authentic | 0.0372 | 0.0414 | 0.0360 |
| Hamlet | authentic | 0.0344 | 0.0499 | 0.0254 |
| Mean of the five | | 0.0558 | 0.0848 | 0.0440 |

`tau = 0.0839`, exact Otsu, bimodality check passed (separability 0.91), A Yorkshire Tragedy alone
above it. The order is again the predicted one, Timon only just above Macbeth (0.0399 against
0.0372). The profile source check passed; the one example it could trace, *'tis*, occurs in all five
plays.

**What it means.**

1. **The model adds no variation of its own at temperature 0.** Phase A expected the model to vary
   from run to run ("the LLM adds noise by itself", meeting 11), and S2 averages `M` runs to cancel
   that. For `gemini-3.1-flash-lite` at temperature 0 there is nothing to cancel: identical inputs
   give identical outputs.
2. **Under the main proposal, all the variation between runs is the injected noise.** Run 1 is the
   result without noise; runs 2 to `M` differ from it only by their foreign creation, which can move
   every score up (The Fatal Dowry) or down (James the Fourth). The mean over `M` runs is a mean over
   noise creations.
3. **Q19, for this model.** F-15's pattern, every play at about half its score without noise, came with
   the one-play profiles. With F-16's profiles a noise creation shifts the scores in either direction.
   The variant without noise costs one run, not `M`: its scores are run 1's.
4. **Some checks measure a variance that is zero by construction.** Stage 2(a) with noise off, and the
   calibration check, which repeats one request, will find no variation at all with this model. With
   noise on, Stage 2(a) measures the effect of the noise creations. This bears on Q21 point 5 and Q22,
   and is Q24.

**Action.** Recorded with the team's decisions of 2026-12-04 (I42 to I47). For the supervisors: Q24,
what the `M` runs are for when the model does not vary.

**Update, 2026-12-16 (F-08).** On the full corpus the answers were not always identical: of 2,663
identical rewrite prompts sent twice eleven minutes apart, 2,281 (85.7 percent) came back the same, and
one of 20 extraction requests changed its answer within two hours. The runs without noise are close,
not copies.

### F-18. The corpus is now the reference paper's own files, and they differ from our reconstruction mostly in edition

**Milestone:** M2, redone (I48, #56). No LLM call.
**Status:** measured.
**Input:** the folder Prof. Volkovich gave us at the meeting of 2026-12-09, committed unchanged as
`data/supplied/shakespeare/` (51 files). `python -m mmlsa corpus fetch`, then `corpus verify`: **71 checks
passed** (the 70 before, plus The Sonnets in the held-out set).

**What the folder held.** All 49 creations of Table 4, one file each, most from Gutenberg's older
complete-works file (each work opens with its year), the apocryphal plays from their own editions. Five
files needed a step before normalization, each declared in `data/corpus_sources.yaml` and recorded per
text in `data/manifest.json`:

| File | What it held | Step | Words removed |
|------|--------------|------|---------------|
| `KING JOHN.txt` | the whole of The Merchant of Venice after King John | `cut_from`, and `start_at` past a cast list with no heading | 22,250 and 142 |
| `A MIDSUMMER NIGHT_S DREAM.txt` | the whole of King Richard II after the play | `cut_from` | 23,293 |
| `The Comedy of Errors.txt` | a critical edition's textual notes after every scene (`F1. _Salinus_ F2 F3 F4.`) | `notes_heading` | 3,058, in 10 blocks |
| `The Two Noble Kinsmen by Shakespeare.txt` | an editor's note and the 1634 title page before the cast list | `start_at` | 185 |
| `KING HENRY VI part I.txt` | a title line over the Latin act heading | `start_at` | 7 |

`King Henry IV, Part 1.txt` and `Love_s Labour_s Lost.txt` also carried five licence notices each
between the acts, removed from every supplied file by rule. Two files hold The Taming of the Shrew;
they differ in seven words, and the one that corrects two misprints is used. `text to classify.txt`
is The Sonnets, not one of the 49; it joins the held-out set (expected: authentic).

**Against the reconstruction it replaces** (the Gutenberg 1500 series, `main` at `9f70faa`):

| | Reconstruction | Supplied files |
|---|---|---|
| Words, 49 creations | 1,065,092 | **1,058,194** |
| Estimated tokens (`estimate_tokens`, 1.35 a word) | 1,437,851 | 1,428,534 |
| Median change in a creation's share of function words | | 0.09 points |
| Creations whose share moved by more than 0.5 points | | 5 |

The five, largest first: The Comedy of Errors (49.61 to 47.49 percent; the critical edition abbreviates
its speech prefixes, `_Ant. S._` for `ANTIPHOLUS OF SYRACUSE`, so the prefixes carry 329 fewer *of*),
King Henry VI Part I (46.15 to 44.69; a First Folio text in old spelling, "Actus Primus. Scoena Prima"),
Arden of Feversham (46.27 to 47.31), The Two Noble Kinsmen (46.97 to 46.24; Tucker Brooke's 1908 text
of the 1634 quarto, the old-spelling edition the reconstruction had deliberately avoided), and The Rape
of Lucrece (44.81 to 44.14). Word counts moved by less than 5 percent everywhere; the largest change is
Arden of Feversham, 1,115 fewer words.

**What it means.**

1. **Q12 and Q13 are answered by the supervisors' own files.** The agreement table (I47) now compares
   our labels with labels computed on the same texts, so a disagreement can no longer be an edition
   difference.
2. **The paper's corpus mixes editions,** modernized and old spelling. Using the files as given keeps
   the comparison exact; the mixture is a property of the prior study's data, reported as such.
3. **Every saved answer for the 49 is now stale.** The chunks change, so the cache cannot serve the
   pilots' rewrites. The run of record pays for all of its calls, as it would have anyway.

**Action.** Decision I48. The pilots F-15 to F-17 were run on the reconstruction; their findings about
the method stand, their scores are not comparable with runs on this corpus.

**After review, 2026-12-15 (#57).** Reading the cleaned texts line by line found words in seven
creations that are not the works' own. Two new declared steps remove them (`drop_lines`, `drop_blocks`,
`docs/DATA.md` section 4), and a test now fails if any creation contains the author's name.

| Creation | What it held | Step | Words removed |
|----------|--------------|------|---------------|
| Arden of Feversham | an editor's notes after each scene, with no heading, two of them naming the author | `drop_blocks`, from the first note (`I. i. 4.`) to the next act or scene heading | 1,609, in 16 blocks |
| Locrine / Mucedorus | Mucedorus's cast list, in the middle of the file | `drop_blocks` | 75 |
| A Midsummer Night's Dream | the end of its cast list and the setting line | `start_at` the first act heading | 35 more than before |
| Antony and Cleopatra | 31 scene markers of the transcription (`ACT_2\|SC_7`) | `drop_lines` | 31 |
| The Rape of Lucrece | the author's by-line and his signature under the dedication | `drop_lines` | 5 |
| A Lover's Complaint | the author's by-line and the year line | `drop_lines` | 4 |
| Venus and Adonis | the signature under the dedication and the year line | `drop_lines` | 3 |

The corpus is now **1,056,432 words**, 1,762 fewer; `corpus verify` passes its 71 checks. Arden's last
chunk at `P` = 400 is now two words, "stuff. [_Exit._", with no function word; it is kept, as every last
chunk is (I6), and recorded as degenerate.

The review also found that two creations are in old spelling, which the function-word list cannot
read: counting the words that become a function word when *u*/*v* and a final *e* are modernised
(`haue`, `vpon`, `vnto`, `doe`, `wee`), **4.0 percent** of King Henry VI Part I's function words and
**1.7 percent** of The Two Noble Kinsmen's are hidden, against a median of 0.02 percent for the 49 and at
most 0.4 percent for any other. If the model modernises them in the rewrite, they appear as inserted
function words and raise the delta of two works the prior study counts as collaborations, so the
method would agree with it partly for a reason that is not style. Kept as given; Q27.

**Action.** The run of record built on the corpus before this review must be run again on this one.

---

### F-20. The noise texts were up to half editors' matter, and two of them named the target author

**Milestone:** M2, data (#62). No LLM call.
**Status:** measured.
**Input:** the nine noise downloads, read line by line after the review of #57 found editorial matter
in the 49. `python -m mmlsa corpus fetch`, then `corpus verify`.

**What they held.** The noise pool is scholarly editions, and the rules for Gutenberg files keep an
edition's own matter unless it sits before a cast list. Each text is now cut to the work itself, with
the steps the supplied files use (`start_at`, `cut_from`), declared in `data/corpus_sources.yaml`:

| Noise text | What was removed | Words before | Words after |
|------------|------------------|-------------:|------------:|
| The Fatal Dowry | preface, introduction, critical estimate, note on the text, the 1632 title page and cast list; notes, glossary, footnotes | 55,088 | **22,519** |
| Satiro-Mastix | a German introduction and contents; German textual notes, commentary and index | 48,040 | **24,803** |
| A Defence of Poesie | the 1891 edition's title page and introduction; footnotes | 31,701 | 26,760 |
| James the Fourth | a transcriber's note, a list of irregular readings, a list of characters and a note on them, the title page | 23,821 | 21,913 |
| Utopia | the editor's introduction and contents | 43,619 | 42,235 |
| The Duchess of Malfi | footnotes and the transcriber's comments | 26,132 | 25,268 |
| The Noble Spanish Soldier | the editor's endnotes | 15,862 | 15,082 |
| The Lady of Pleasure | a note on page images, the title page, the cast list; a transcriber's list of corrections | 21,940 | 21,663 |
| All for Love | nothing: the editor's note goes with the front matter | 22,053 | 22,053 |

In all, **65,960 words** were not the works'. The Fatal Dowry was 59 percent editorial matter and named
Shakespeare 22 times; Satiro-Mastix 48 percent, 21 times. No noise text names the target author now,
and a test fails if one does. Every text stays inside the 10,000 to 60,000 words the pool requires.

**What it means.**

1. **The noise results of the run of record are confounded.** Run 2 injected The Fatal Dowry, so its
   profile was extracted from a corpus that included a modern essay about Massinger and Shakespeare,
   and its rewritten chunks were mostly an editor's prose. Its delta, the highest of the 50, measured
   that prose as much as Massinger's verse. The run is repeated on the cleaned texts.
2. **Old spelling is in the noise pool too.** Measured as in F-18, the share of function words hidden
   by old spelling is 4.4 percent in The Fatal Dowry (the 1632 quarto), 4.3 in Satiro-Mastix, 3.2 in
   James the Fourth and 1.5 in The Lady of Pleasure, and 0 in the other five. A noise text is meant to
   be foreign, so this does not break the test it serves. But a high noise delta can come partly from
   spelling, and the report says so when it reads the noise ranks (Q27).

**Action.** The run of record is repeated once #57 and this change are merged.

### F-23. The held-out and mixture texts carried their editions' matter too

**Milestone:** M2, data (#69). No LLM call.
**Status:** measured.
**Input:** the seven held-out downloads, The Sonnets and the three mixture sources, read at their
beginnings and ends and searched for note markers and for the target author's name. No score was
computed on any of them. `python -m mmlsa corpus fetch`, then `corpus verify` (71 checks passed).

**What they held.** Eight of the eleven texts held words that are not the work's. Each is now cut to
the work itself, as the noise texts were in F-20, with the steps declared in
`data/corpus_sources.yaml`. A new step, `drop_markers`, drops the marker of an editor's note inside
a line (`[12]`) and keeps the line.

| Text | Set | What was removed | Words before | Words after |
|------|-----|------------------|-------------:|------------:|
| Volpone | held-out | the glossary | 38,506 | **28,910** |
| The Jew of Malta | held-out | the editor's notes (212 blocks) and 195 markers of them in the play | 24,800 | **19,361** |
| The Advancement of Learning | held-out | the transcriber's note, the publisher's page and the editor's introduction; one footnote and its marker | 84,047 | 82,406 |
| The Spanish Tragedie | held-out | the transcriber's credit, the by-line, an editor's note, the title page and the cast list | 22,882 | 22,622 |
| The Sonnets | held-out | the by-line | 17,658 | 17,655 |
| Doctor Faustus | mixture | the transcriber's comments, three title pages and the cast list; the editor's notes (267 blocks) and 267 markers | 22,349 | **16,904** |
| Tamburlaine, Part 1 | mixture | the editor's notes (318 blocks) and 314 markers | 23,635 | **18,101** |
| Edward the Second | mixture | the transcriber's credit, the by-line and the cast list | 23,103 | 22,990 |

In all, **28,031 words** were not the works'. Five of the texts named the target author, 23 times
together: The Jew of Malta 10, Tamburlaine 9, Doctor Faustus 2, Volpone 1 and The Sonnets 1. No
held-out or mixture text names the author now or carries a note or a marker, and a test fails if one
does. Twelfth Night, All's Well That Ends Well and King Henry IV Part 2 needed nothing. The 49
creations and the nine noise texts are unchanged, byte for byte.

**What it means.**

1. **No recorded result is affected.** The run of record does not read these texts, and the checks
   that do (M14, #46) have not been recorded yet.
2. **About a quarter of four texts was an editor's.** Volpone, The Jew of Malta, Doctor Faustus and
   Tamburlaine were each 22 to 25 percent editors' matter. A held-out text is scored whole, so that
   share would have been scored as Jonson's or Marlowe's own. The mixture check splices 800
   consecutive words of a source into a play: in Doctor Faustus the last fifth of the file was notes,
   and a splice taken from the play itself carried a marker every 60 words or so.
3. **Three of the files have changed at Project Gutenberg since they were first fetched** on
   2026-08-15. Doctor Faustus and Tamburlaine were updated there in October 2026, in their credits
   and in the notes, which are cut. Edward the Second is now served without ligatures and accents, so
   ten of its lines spell a name or a Latin word differently ("Actaeon" for "Actæon", "Caesar",
   "Phoebus", "conge"). None of the ten words is a function word. The downloads are not committed, so
   the earlier files cannot be rebuilt from the repository.

**Action.** The two noise texts that still carry markers, The Duchess of Malfi (138) and A Defence of
Poesie (97), are left as they are, so that a run reads the noise pool the run of record read (#69).

---

### F-19. The run of record reproduces byte for byte from its archive, with no key

**Milestone:** M15, the acceptance test (#58). No LLM call.
**Status:** measured; M15 accepted.
**Archive:** `python -m mmlsa release --run-id 20261215T1019-3e835e18-s20260731-full` packed the run's
directory and the 8,306 cache entries its ledger used into
`20261215T1019-3e835e18-s20260731-full.tar.gz`, 50,122,728 bytes, SHA-256
`a6e2f4d73b75cd538a0df92b1c2a0cae8fb2a4598bed6456fe9d9399da6dcc1d`. It is kept in the project's shared
Drive folder (`MyDrive/mmlsa/release`), not in the repository. (The repeated run's archive, below, is
the one published.)

**The test, as `docs/PLAN.md` M15 words it.** The archive unpacked into an empty folder; a clean checkout
of the run's commit `2f3fe70`; no API key in the environment and `MMLSA_ALLOW_LIVE=0`; then
`python -m mmlsa reproduce --run-id 20261215T1019-3e835e18-s20260731-full` with `run.out_dir` and
`llm.cache_dir` pointing into the unpacked archive. It printed `scores.csv identical`,
`threshold.json identical` and **`REPRODUCED byte for byte`**, with `code_differs: false` in the
reproduction record, in 29 seconds. The 65 calls that failed in the original run during the network
outage were failed again from the run's ledger, as `release` intends, and no request was sent.

**The same test in the notebook.** Part 7 of `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` reads the
archive from Drive, checks its SHA-256, checks out the run's commit into a folder of its own, runs
`reproduce` and then `report`, and draws the results. Run outside Colab on the first computer, it gave
the same `REPRODUCED byte for byte`, "0 new, 8306 from saved copies", and a report identical to the
committed one except one header line: a replay counts the 65 replayed failures as "live" calls
(`65 live, 8,306 from the cache`), because the manifest counts every uncached ledger entry as live.
The runner itself counts no live call. This is a labelling fault of replays only, recorded as an issue.

**The repeated run of record (F-21), 2026-12-16.** `release` packed
`20261216T1757-ff6f0132-s20260731-full` with the 8,179 cache entries its ledger used:
`20261216T1757-ff6f0132-s20260731-full.tar.gz`, 48,949,581 bytes, SHA-256
`d568d8ca9ffa114cb5afdb73c5bdd21df327794f5ece46fe14dd3b5a056eb7da`. Unpacked into an empty folder and
replayed from a clean checkout of `b5defab`, with no API key in the environment, `reproduce` printed
`scores.csv identical`, `threshold.json identical` and **`REPRODUCED byte for byte`**. The run was
made with the relative `cache` and `runs`, so the committed snapshot is the run's own, unedited, and
nothing in the archive names a local folder.

**Published 2026-12-17** as the GitHub release [`run-of-record-2026-12-16`](https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis/releases/tag/run-of-record-2026-12-16), tagged at
`b5defab`, with its `.sha256`. Downloaded from the release without signing in, the archive is 48,949,581
bytes with the SHA-256 above, so it is the archive tested here. Before publishing it was scanned: no API
key and no local path in any file.

**On Python 3.12 and later (#109, 2026-12-24).** Miron ran Part 7 in Colab, which has Python 3.13, and it stopped:
`scores.csv DIFFERENT`. The same happens here on Python 3.13.5 under the run's own code. Only
`score_length_weighted` differs, the diagnostic of Q3 that no label uses, by at most 2.1e-17; `tau`, the scores and
the labels are identical. The cause is the built-in `sum()`, which corrects its rounding since Python 3.12. The code now
adds that column from left to right, as 3.11 did, and with it the run reproduces byte for byte on Python 3.11.15, on 3.13.5
and in Colab on 3.13.18. The run's own commit still does so on 3.11 only.

**What it means.** Every number in F-05 and F-21 can be regenerated by anyone with the repository and the
archive, without a key and at no cost, from the model's recorded answers. The answers, not the
requests, are what make the run reproducible (F-15).

---

### F-21. The run of record on the corrected corpus: the same plays on top, a narrower gap, one consensus case across

**Milestone:** M12, the run of record (I49, #58). **Status:** measured; **this is the run of record**,
replacing F-05's.
**Run:** `20261216T1757-ff6f0132-s20260731-full`, live, 2026-12-16, 17:57 to 18:33 UTC, code at
`b5defab` (`main` after #57, #63, #66, #67 and #68, clean tree), on the corrected corpus (F-18, F-20):
1,056,432 words. `python -m mmlsa run --config configs/full.yaml --set llm.requests_per_minute=240`,
from a checkout outside the synced folder with the default relative `cache` and `runs`, so the
committed snapshot is the run's own. `gemini-3.1-flash-lite` (the same `model_version` on all 8,179
answers), temperature 0, `M = 3`, `P = 400`, I42's extraction budget, noise in runs 2 and 3: The Fatal
Dowry and James the Fourth, the same two as in F-05, now cut to the works (F-20). 8,179 calls, all
live, **none failed**: 65 profile calls and 8,114 rewrites; 14,924,801 input and 5,040,930 output
tokens, **$11.29** at F-13's prices. Validation rejected 13 rewrites of six chunks, in four creations, at
the first attempt and accepted each at the second; no chunk failed, no creation is unreliable, and
under I50's rule (#66) no rewrite was rejected as a refusal (F-05 had four false ones). The report is
`reports/20261216T1757-ff6f0132-s20260731-full/report.md`, with the control experiment (F-06) and the
calibration check (F-22) included; the run's small artifacts are committed under
`runs/20261216T1757-ff6f0132-s20260731-full/`.

**The threshold, and its flag.** `tau` = **0.0487**, exact Otsu, between King Henry VIII (0.0518) and
Troilus and Cressida (0.0456). **The bimodality check raised a flag** (I17): the gap at the split is
0.0062, 0.34 standard deviations, under the 0.5 required; the separability, 0.74, is above its bar. The
scikit-image cross-check lands 0.0032 lower, at 0.0455, which would add Troilus and Cressida alone. As
Q9's interim rule asks, the Gaussian-mixture split is reported beside Otsu's: `gmm_2` gives `tau` =
0.0503 and **the same nine creations**. The labels below are Otsu's, as specified, and the two methods
agree on them. The narrow gap shows in the borderline count: 10 creations lie within 0.01 of `tau`,
against 3 in F-05.

**9 suspicious, 40 authentic.**

| Rank | Creation | Score | SD over runs | Label | Apocryphal in `corpus_sources.yaml` | Prior study | Rank in F-05 |
|------|----------|-------|--------------|-------|------|------|------|
| 1 | The London Prodigal | 0.0867 | 0.0338 | suspicious | yes | suspicious | 1 |
| 2 | The Puritan Widow | 0.0864 | 0.0258 | suspicious | yes | suspicious | 2 |
| 3 | A Yorkshire Tragedy | 0.0845 | 0.0197 | suspicious | yes | suspicious | 3 |
| 4 | The Two Noble Kinsmen | 0.0703 | 0.0155 | suspicious | yes | authentic | 4 |
| 5 | Sir John Oldcastle | 0.0660 | 0.0250 | suspicious | yes | authentic | 7 |
| 6 | Thomas Lord Cromwell | 0.0636 | 0.0225 | suspicious | yes | authentic | 9 |
| 7 | The Merry Wives of Windsor | 0.0634 | 0.0169 | suspicious | | suspicious | 6 |
| 8 | The Merry Devil of Edmonton | 0.0562 | 0.0146 | suspicious, borderline | yes | authentic | 8 |
| 9 | King Henry VIII | 0.0518 | 0.0130 | suspicious, borderline | | authentic | 10 |
| 10 | Troilus and Cressida | 0.0456 | 0.0127 | authentic, borderline | | authentic | 13 |
| 11 | Sir Thomas More | 0.0449 | 0.0095 | authentic, borderline | yes | authentic | 11 |
| 12 | King Henry VI Part 1 | 0.0440 | 0.0092 | authentic, borderline | | suspicious | 21 |
| 13 | King Henry V | 0.0428 | 0.0022 | authentic, borderline | | suspicious | 18 |
| 14 | Locrine / Mucedorus | 0.0425 | 0.0130 | authentic, borderline | yes | suspicious | 16 |
| 15 | Arden of Feversham | 0.0424 | 0.0228 | authentic, borderline | yes | suspicious | 5 |
| 16 | Fair Em | 0.0415 | 0.0203 | authentic, borderline | yes | authentic | 14 |
| 17 | Pericles | 0.0398 | 0.0164 | authentic, borderline | | authentic | 12 |

All 49 are in the report's table and in `scores.csv`; the lowest are Romeo and Juliet (0.0157) and The
Rape of Lucrece (0.0175).

**Success metric 1, stable labels: pass.** Each run thresholded on its own scores: 0 of the 30 judged
creations changed label (`stability.csv`; the consensus cases, Pericles and any creation borderline in
some run are exempt). Counted over all 49, 44 keep one label in the three runs, above Book A's 40 and
the 43 its wording implies. The five that do not are all borderline: Arden of Feversham, King Henry V,
King Henry VI Part 1, Sir Thomas More and Troilus and Cressida. The runs agree less than in F-05:
Spearman 0.864, 0.865 and 0.859 between pairs (F-05: 0.92 to 0.94), and each run's nine highest share
eight with the nine above, the ninth being Troilus and Cressida, Arden of Feversham and King Henry V in
runs 1, 2 and 3. The level moves with the run again (F-17): the mean score is 0.0296 in run 1, 0.0508 in
run 2 and 0.0315 in run 3. In F-05 run 3 was the low one; here run 2, whose profile was extracted with
The Fatal Dowry in the corpus, is the high one.

**Success metric 3, the five consensus cases: fail, 1 of 5** (at least 4 required).

| Case | Co-author | Score | Rank of 49 | Label | F-05 |
|------|-----------|-------|------------|-------|------|
| King Henry VIII | John Fletcher | 0.0518 | 9 | **suspicious**, borderline | 0.0716, rank 10, authentic |
| King Henry VI Part 1 | Christopher Marlowe | 0.0440 | 12 | authentic, borderline | 0.0516, rank 21 |
| Timon of Athens | Thomas Middleton | 0.0331 | 22 | authentic | 0.0423, rank 31 |
| King Henry VI Part 2 | Christopher Marlowe | 0.0242 | 37 | authentic | 0.0342, rank 38 |
| King Henry VI Part 3 | Christopher Marlowe | 0.0216 | 42 | authentic | 0.0288, rank 45 |

**The injected noise: both foreign creations above `tau`.** The Fatal Dowry scored 0.1162 in run 2,
second of 50 in that run after The London Prodigal (0.1257); James the Fourth scored 0.0740 in run 3,
third of 50 after A Yorkshire Tragedy (0.0808). Cut to the work itself, The Fatal Dowry no longer
stands far above the corpus, as it did in F-05 (0.2192), when most of it was an editor's prose (F-20).

**Agreement with the prior study** (Table 7's fifteen, I47): both suspicious 4, both authentic 29, only
ours 5 (King Henry VIII, Sir John Oldcastle, Thomas Lord Cromwell, The Merry Devil of Edmonton, The Two
Noble Kinsmen), only the prior study's 11 (A Lover's Complaint, A Midsummer Night's Dream, Arden of
Feversham, King Henry V, King Henry VI Parts 1 and 3, King John, Locrine / Mucedorus, The Comedy of
Errors, Timon of Athens, Venus and Adonis). 33 of 49 agree; Cohen's kappa **0.135** (F-05: 0.243). Four of
the eleven, Arden of Feversham, King Henry V, King Henry VI Part 1 and Locrine / Mucedorus, are
borderline here.

**The apocryphal plays, as in F-05, not pre-registered.** 7 of the 9 suspicious creations are among the
12 that `corpus_sources.yaml` marks apocryphal, and the 12 score higher than the other 37 (Mann-Whitney
U, one-sided, AUC 0.903, p = 1.7e-5; F-05: 0.905). The five below `tau` are Sir Thomas More, Locrine /
Mucedorus, Arden of Feversham, Fair Em and King Edward III (ranks 11, 14, 15, 16 and 36).

**Against F-05.** The two runs rank the 49 alike (Spearman 0.949) and eight of the nine are in both
suspicious sets: one creation crossed each way, King Henry VIII in (rank 10 to 9) and Arden of
Feversham out (rank 5 to 15), the creation that lost 1,609 words of editor's notes in #57 (F-18). Every
score is lower: `tau` 0.0805 to 0.0487, the median creation 0.0453 to 0.0320. Each run's level follows
its profile (F-17), and all three profiles changed with the corpus, so the scale of the scores is a
property of a run, not of the method; the order is what carries over.

**What it means.**

1. **The result of F-05 stands on the corrected corpus.** The same plays rise to the top, the order
   barely moves, both foreign creations land above `tau`, and the one large move, Arden of Feversham,
   is the one the correction explains.
2. **The boundary is less sharp.** Otsu's split no longer falls in a visible gap, and ten creations are
   borderline. Otsu and the Gaussian mixture agree on the nine, so the labels do not depend on the
   choice between them, but a reader should take the result as a ranking with a clear top group and a
   band of uncertain creations below it, as the borderline category intends (Q9).
3. **Success metric 3 still fails**, now by one: King Henry VIII crosses `tau`, the other four do not.
   F-05 explained this by the averaging: a creation's score is the mean of its chunks, so a
   co-author's share would be averaged with Shakespeare's. Tested on this run with no model call
   (#85), the explanation is not supported for three of the four. The aggregates that look only at a
   creation's highest chunks, the upper quartile and the 90th percentile, leave Timon of Athens at
   ranks 24 and 31, King Henry VI Part 2 at 38 and Part 3 at 37 and 43, so these plays have few high
   chunks to hide. King Henry VI Part 1 does cross under the upper quartile (rank 9). No aggregate
   passes the metric; the best gives 2 of 5. The mean stays the method. The check by scene goes to
   the supervisors (Q26).
4. **The agreement with the prior study fell** (kappa 0.243 to 0.135), mainly because Arden of
   Feversham, which both flagged before, dropped below `tau`. It is reported in both directions.

**Action.** This run is the baseline of every experiment that follows (I49): the control experiment
(F-06, pass), the calibration check (F-22, pass), the Stage 2 sweep, the comparison of distances and
classifiers (#61) and, after #69, the held-out and mixture checks. Q9, Q26 and Q27 go to the
supervisors with these numbers.

**Update, 2026-12-28: point 3 from a command, with the check by scene (#85, I54).**
`python -m mmlsa experiment aggregates --config configs/full.yaml --baseline 20261216T1757-ff6f0132-s20260731-full`,
run `20261228T0947-9582b457-s20260731-aggregates`, no call, on `1e12c86` with a clean tree. It gives the numbers of
point 3 again: King Henry VI Part 1 is at rank 9 under the upper quartile, and shares ranks 9 and 10 with King
Henry VIII under the share of chunks above a chunk-level threshold, where the two have the same score. No aggregate
finds more than 2 of the 5 (`aggregates.csv`, `scores.csv`).

The check by scene, which point 3 left open, by the rule of F-15 (`data/scene_attribution.yaml`). Mean delta per
chunk over the runs; the last two rows are the same command on the ten runs at 800 words (F-24), run
`20261228T0947-d090e8ae-s20260731-aggregates`:

| Play | Run | Shakespeare | Co-author | Mann-Whitney, two-sided | Shift check |
|------|-----|-------------|-----------|-------------------------|-------------|
| King Henry VIII | this run | 0.0534 (21 chunks) | Fletcher 0.0476 (32 chunks) | p = 0.55 | 67 percent |
| Timon of Athens | this run | 0.0306 (31 chunks) | Middleton 0.0389 (16 chunks) | p = 0.007 | 76 percent |
| King Henry VIII | ten runs, 800 words | 0.0524 (10 chunks) | Fletcher 0.0456 (14 chunks) | p = 0.46 | 53 percent |
| Timon of Athens | ten runs, 800 words | 0.0264 (16 chunks) | Middleton 0.0477 (7 chunks) | p = 0.022 | 20 percent |

Fletcher's scenes score a little below Shakespeare's in both runs, as in both pilots. Middleton's score higher in
both, and in 9 of the ten runs at 800 words taken alone. But neighbouring chunks are not independent, so the
p-values are too small. The shift check moves the author labels along the play: a difference at least this large
comes up at 76 percent of the positions at 400 words and at 20 percent at 800. For Timon of Athens that is a hint and
no more. Success metric 3 stays failed, 1 of 5. These numbers were first computed with a script outside the
repository (#85, 2026-12-24); the command gives them again, except that King Henry VIII's p-value at 400 words is
0.55 and was given as 0.56. The first script computed the same 0.5545: it printed 0.555, and that was rounded a
second time (#114).

---

### F-22. Calibration: repeated rewrites give the same delta, mostly because they give the same text

**Milestone:** M14, the calibration check (`docs/SPEC.md` section 7). **Status:** measured; **pass.**
**Run:** `20261216T1841-ff6f0132-s20260731-calibration`, live, 2026-12-16, code at `b5defab`, against
the run of record (F-21):
`python -m mmlsa experiment calibration --config configs/full.yaml --baseline 20261216T1757-ff6f0132-s20260731-full --set llm.requests_per_minute=240 --yes`.
A stratified sample of 100 chunks from 48 creations, each rewritten five times under run 1's profile,
all else constant. Repeat 1 is the run of record's own answer, from the cache; repeats 2 to 5 are new
samples of the same request under their own cache keys (I32). 400 live calls, none failed; 450,228
input and 249,858 output tokens, **$0.49**. `dirty: true` in its `code_version.json` has the cause
stated in F-06 (#73).

**Result.** 99 of the 100 chunks have a coefficient of variation of the delta at most 0.15; the check
requires 90 (Q21). 97 have a CV of exactly 0, and the largest is 0.37. The reason is plain in the
rewrites: for 90 of the 100 chunks the five answers are the same text, and for the other 10 there are
two different texts among the five.

**What it means.** At temperature 0 the model is close to deterministic, as F-17 found for whole runs.
So the check passes, and the variation across the `M` runs of the run of record does not come from
sampling: it comes from the runs' different profiles, which differ because each run injects a
different foreign creation. Run-to-run stability (success metric 1) is therefore a test of the method
under different profiles, not under repeated draws, and the calibration pass should not be read as
more than that.

---

### F-24. Chunks of 800 words and ten runs: the same nine stay suspicious, three join at the edge, and success metric 1 fails

**Milestone:** M11, parameter values asked for at meeting 3 (Q25, #84, #86). **Status:** measured, reported
beside the run of record (F-21), which it does not replace. Extended to 20 runs in F-26.
**Run:** `20261223T2019-1b9c7c3b-s20260731-full`, live, 2026-12-23, code at `340a855` (#90, clean tree).
`python -m mmlsa run --config configs/full.yaml --set chunking.P=800 --set chunking.min_chunks=20 --set
run.M=10 --set llm.requests_per_minute=240 --set llm.concurrency=16`. It extends
`20261223T1929-21474d77-s20260731-full`, the same command with `run.M=3`, whose 4,491 answers came from the
cache. 15,085 calls, none failed; 42,998,996 input and 18,294,502 output tokens over both, **$36.79** at
F-13's prices ($10.03 and $26.76). Seven works fall short of 20 chunks and are written out several times
(I52): A Lover's Complaint six times, A Yorkshire Tragedy three times, Fair Em, Thomas Lord Cromwell, The
Merry Devil of Edmonton, The Rape of Lucrece and Venus and Adonis twice. The small artifacts are committed
under `runs/` and `reports/`, as for F-21.

**Question.** Prof. Volkovich found it odd that the labels do not depend on the chunk length, and three runs
too few. F-04 had varied `P` on five creations only.
**Prediction.** None was recorded before the run.

**Result: 12 suspicious, 37 authentic.** `tau` = **0.0484**, exact Otsu, flagged: the gap at the split is
0.23 standard deviations, under the 0.5 required. Ten creations are borderline.

| Creation | F-21, `P` 400, `M` 3: rank, distance from `tau` | Here: rank, distance from `tau` | Suspicious in, of 10 runs |
|---|---|---|---|
| The Puritan Widow | 2, +78% | 1, +104% | 10 |
| The London Prodigal | 1, +78% | 2, +71% | 10 |
| A Yorkshire Tragedy | 3, +74% | 3, +67% | 10 |
| The Two Noble Kinsmen | 4, +45% | 4, +60% | 10 |
| Sir John Oldcastle | 5, +36% | 5, +40% | 10 |
| Thomas Lord Cromwell | 6, +31% | 6, +34% | 10 |
| The Merry Wives of Windsor | 7, +30% | 7, +27% | 10 |
| Pericles | 17, -18%, authentic | 8, +10%, borderline | 8 |
| King Henry V | 13, -12%, authentic | 9, +9%, borderline | 10 |
| The Merry Devil of Edmonton | 8, +16% | 10, +6%, borderline | 10 |
| Arden of Feversham | 15, -13%, authentic | 11, +5%, borderline | 7 |
| King Henry VIII | 9, +6% | 12, +5%, borderline | 10 |

1. **The nine creations of F-21 stay, and each is suspicious in every one of the ten runs taken alone.**
   The three that join were borderline in F-21. No other label differs: 46 of 49 are the same. The ranks
   correlate with F-21's at 0.89 (Spearman).
2. **Three things differ from F-21: `P`, `M`, and that seven works are written out several times.** Three of
   the twelve are among the seven, A Yorkshire Tragedy, Thomas Lord Cromwell and The Merry Devil of Edmonton.
   They were suspicious in F-21 too, so this changes no reading. The first three runs change only the
   chunking, and give 12 as well, but with Locrine / Mucedorus and King Henry VI Part 1 in place of Pericles
   and Arden of Feversham. The longer chunks add three creations at the edge; the number of runs decides which.
3. **Three runs were too few for the edge.** Averaging the first 1 to 10 runs gives 12, 13, 12, 14, 12, 13,
   12, 12, 12 and 12 suspicious creations, and from the seventh run on they are the same 12.

**Success metric 1, stable labels: fail.** 1 of the 22 judged creations changes label, A Lover's Complaint,
suspicious in runs 2 and 10. In both, the chunk with index 9 is one where the model moved a passage (#94)
and scores 0.77; in run 2 the chunk with index 12 is another, 0.37. The poem has 2,500 words and is written out six times, and the
model moves text at the seam where one copy ends and the next begins: 3 of its 50 seam chunks. Without those chunks its score would
be about 0.029 and 0.019, under those runs' own `tau` of 0.060 and 0.035. Over all 49, 36 keep one label in
the ten runs, below Book A's 40 (F-21: 44, over three).

**Success metric 3, the consensus cases: fail, 1 of 5,** King Henry VIII, as in F-21. King Henry VI Part 1 is
5 percent under `tau` at rank 14; Timon of Athens, Part 2 and Part 3 are at 24, 45 and 48. Part 1 is that close only
by its old spelling: with old forms read as modern it is at rank 30 (F-26, #101).

**The noise texts: 7 of 9 above `tau`.** Two foreign texts are below it: All for Love (0.0420, -13 percent),
which Dryden wrote in imitation of Shakespeare's style, and A Defence of Poesie (0.0351, -27 percent). The
two noise texts of F-21 could not show this: the method does not catch every foreign author.

**Against the 2025 study:** 6 of its 15 are suspicious here (F-21: 4), kappa 0.237 (0.135). Arden of Feversham
and King Henry V are the two added.

**A moved passage scores as a change of style (#94).** In 39 of the 14,550 chunks (0.27 percent; 13 of 7,989 in
F-21) the function words of the rewrite are nearly the original's, in another order: the model moved a
passage. FWED compares sequences, so it scores up to 0.87. Separately, the French scene of King Henry V is
translated into English in every run. The labels with such chunks left out, computed after the fact and
**not** used as the result:

| Labels computed from | F-21 | Here |
|---|---|---|
| **every chunk, the method** | 9 | 12 |
| without the French scene | 9 | 11, King Henry V leaves (-17%) |
| without the moved chunks | 9 | 15 |
| without both | 9 | 14 |
| the median chunk in place of the mean | 10 | 11 |

The nine creations of F-21 are suspicious in all ten columns.

**Verdict.** The answer to his question: the chunk length matters, at the edge only. What the method says
with confidence is the nine; King Henry V should not be reported as suspicious without its French scene
beside it. **Action.** Show it to him on 2026-12-27 and ask whether 20 chunks is a good minimum: he
asked to repeat only a text with too few, and the seams of A Lover's Complaint are a reason to repeat no
more than that. `P` = 400 and `M` = 3 stay the configuration of
record unless he decides otherwise.

---

### F-25. Distance and classifier comparison: no distance separates better than FWED, and no pair passes success metric 3

**Milestone:** M16, experiment E7 (`docs/designs/M16-distance-and-classifier-comparison.md`, I51).
**Status:** measured.
**Run:** `20261224T0736-ab79ccb1-s20260731-metrics`, 2026-12-24, code at `2239ae3`, `dirty: false`, against the run
of record (F-21):
`python -m mmlsa experiment metrics --config configs/full.yaml --baseline 20261216T1757-ff6f0132-s20260731-full`.
No model call and no cost. The run of record's 8,101 saved rewrites, 7,989 of the 49 creations and 112
of its two noise texts, are scored again under five distances, `fwed`, `fw_freq_cosine`,
`fw_freq_manhattan`, `signal` and `combined`, and each distance's 49 scores are split by five
classifiers, `otsu`, `gmm`, `kmedoids` and two Isolation Forest variants: 25 pairs. Its `scores.csv`
and `comparison.csv` are byte for byte those of the comparison first made on 2026-12-23 at `24b71aa`
and reported in #59. No prediction was written for this experiment. What was fixed before any result
is the rule that names a winner (section 7 of the design): most consensus cases, then separability,
then fewest unstable creations.

**Result.** The full table is `summary.md` in the run's directory.

1. **The `fwed` and `otsu` row is F-21 again:** `tau` 0.0487, the same nine suspicious, 1 of the 5
   consensus cases, kappa 0.135.
2. **The winner by the rule is `fw_freq_manhattan` with `isolation_forest`:** `tau` 0.0367, 11
   suspicious, 2 of 5, 3 unstable, kappa 0.169. Its eleven are the nine of F-21 with King Henry VI
   Part 1 and Sir Thomas More.
3. **No pair passes success metric 3.** The most any pair classifies is 2 of the 5: four pairs give 2,
   nineteen give 1 and two give 0.
4. **Separability hardly tells the distances apart.** It is Otsu's ratio on the 49 scores:

   | Distance | Separability |
   |---|---|
   | `fw_freq_manhattan` | 0.7419 |
   | `fwed` | 0.7405 |
   | `combined` | 0.7229 |
   | `signal` | 0.6823 |
   | `fw_freq_cosine` | 0.6724 |

   With `otsu`, `gmm` or `kmedoids`, `fw_freq_manhattan` flags exactly the nine of F-21.
5. **The top of the ranking does not depend on the pair.** Five of the nine are suspicious under all
   25 pairs: A Yorkshire Tragedy, Sir John Oldcastle, The London Prodigal, The Merry Wives of Windsor
   and The Puritan Widow. The other four are suspicious under 22 to 24: The Two Noble Kinsmen and
   Thomas Lord Cromwell 24, King Henry VIII 23, The Merry Devil of Edmonton 22. How many more are
   flagged depends on the pair, from 6 in all (`fw_freq_cosine` with `gmm`) to 30 (`fw_freq_cosine`
   with `kmedoids`).
6. Both noise texts are above `tau` under 24 pairs, and one of the two under `fw_freq_cosine` with
   `gmm`.

**Printed line numbers raise two plays under `signal`.** `signal` ranks The Comedy of Errors first of
the 49 and Arden of Feversham eighth, where `fwed` ranks them 19th and 15th. Their supplied files print
line numbers, 346 and 231 tokens that are only digits, 346 and 211 of them multiples of five, and no
other creation prints line numbers. A rewrite drops them, and `signal` counts every token of a chunk
in its windows of 20, so a dropped number reads as a change of density. Computed after the fact from
the same saved rewrites, outside this run (#84): with every all-digit token left out before the
windows are cut, the two plays fall to ranks 47 and 36 under `signal`, its separability rises to
0.7171 and that of `combined` to 0.7415, and no `signal` or `combined` pair flags either play. The
fifteen rows of `fwed`, `fw_freq_cosine` and `fw_freq_manhattan` do not change, because these
distances read function words only, and the winner is the same. So the `signal` and `combined` rows
of the table carry the layout of two editions, and say nothing about the style of those two plays.

**Update, 2026-12-24: `signal` leaves numbers out.** Agreed in #84: the texts stay as supplied, and
`signal` leaves a token that is only digits out of its windows (`experiment.metrics.signal_skip_numbers`,
on by default). **Run** `20261224T1235-da895363-s20260731-metrics`, the same command, code at `2eb9154`,
`dirty: false`, no model call. With the option off the command gives the table above again, byte for
byte. The fifteen rows of `fwed`, `fw_freq_cosine` and `fw_freq_manhattan` are unchanged, and so is the
winner. The ten rows that change:

| Distance | Separability | `otsu` | `gmm` | `kmedoids` | `isolation_forest` | `isolation_forest_fixed` |
|---|---|---|---|---|---|---|
| `signal`, numbers counted | 0.6823 | 20 (1) | 19 (1) | 21 (1) | 9 (0) | 12 (1) |
| `signal`, numbers left out | 0.7171 | 19 (1) | 18 (1) | 19 (1) | 19 (1) | 19 (1) |
| `combined`, numbers counted | 0.7229 | 10 (1) | 10 (1) | 10 (1) | 10 (1) | 10 (1) |
| `combined`, numbers left out | 0.7415 | 9 (1) | 9 (1) | 9 (1) | 11 (1) | 11 (1) |

Each entry is the number of suspicious creations and, in brackets, the consensus cases among them. The
Comedy of Errors goes from rank 1 to 47 under `signal` and from 10 to 30 under `combined`, Arden of
Feversham from 8 to 36 and from 11 to 20; they are suspicious under 4 and 2 of the 25 pairs, where they
were under 14 and 7. The numbers of The Two Noble Kinsmen count its speakers and scenes and are left out
too: it is now suspicious under all 25 pairs, 24 before. So six of the nine are suspicious under all 25
pairs and the other three under 24. Four pairs give 2 of 5, twenty give 1 and one gives 0.

**Old spelling carries the winner's second consensus case.** The four pairs that give 2 of 5 are
exactly the four that flag King Henry VI Part 1. Its supplied file is in old spelling, a rewrite
modernises it, and a distance over function words counts "hee" becoming "he" as a change (Q27, #101).
Computed after the fact from the same saved rewrites, outside this run: with 23 old forms read as the
modern word on both sides, no pair gives more than 1 of 5, King Henry VI Part 1 is flagged by none, and
the winner by the rule is `fw_freq_manhattan` with `gmm`, flagging the nine of F-21. The `fwed` and
`otsu` row does not change, and the separability of `fwed` and of `fw_freq_manhattan` rises to 0.7454
and 0.7491.

**What it means.** FWED with exact Otsu stays the method. Two distances have a higher separability,
`fw_freq_manhattan` by 0.0014 and, since the update above, `combined` by 0.0010, and each gives the
same nine under Otsu. The winner is chosen with the consensus cases,
so its 2 of 5 is not an independent test of success metric 3, and its second case comes from the
spelling of one file. Success metric 3 stays the one measured on `fwed` with `otsu`: 1 of 5 (F-21). The six works at the top
(five before the update) are flagged whatever the distance and the classifier; what changes with them
is how many works near the threshold are flagged with them.

**Action.** M16 is done. Decided in #84 on 2026-12-24: the files keep their line numbers and `signal`
leaves numbers out (the update above). Old spelling is reported as Q27 says, the scores as measured
with the mapped ones beside them (#101). The same comparison on the twenty runs at 800 words is F-30.

---

### F-26. Twenty runs at 800 words: the same twelve, settled from the seventh run on; success metrics 1 and 3 still fail

**Milestone:** M11, the number of runs asked for at meeting 3 (Q25, #84). **Status:** measured, reported beside
the run of record (F-21), which it does not replace. 20 of the 30 runs he named are done.
**Run:** `20261224T0913-0686a34e-s20260731-full`, live, 2026-12-24, code at `8a25ed8` (#98, clean tree), the
command of F-24 with `run.M=20`. Runs 1 to 10 are F-24's, read from the cache, and give its scores to the last
digit; runs 11 and 12 were made first, as `20261224T0856-96de22ad-s20260731-full`. Runs 11 to 20 inject the first
ten of the 20 added foreign texts (I53). 30,113 calls, none failed; 85,631,151 input and 36,461,493 output tokens,
$76.10 at F-13's prices. **$74.70** of it was spent, $36.79 + $7.62 + $30.29: the 65 profile answers of runs 1 to 3
came from the run of record. The small artifacts are committed under `runs/` and `reports/`, as for F-21.
In the committed `config.snapshot.yaml` the cache folder is written `cache`; the run was started with that
folder's full path on our computer, so the file hashes to `b2ae73a0` and not to the `0686a34e` of the run id.

**Question.** Is ten runs enough, or does the list still move?
**Prediction.** None was recorded before the run.

**Result: 12 suspicious, 37 authentic, the same 12 as F-24.** `tau` = **0.0533**, exact Otsu, flagged: the gap at
the split is 0.28 standard deviations, under the 0.5 required. Twelve creations are borderline, five of them
suspicious.

| Creation | F-21, `P` 400, `M` 3: rank, distance from `tau` | Here: rank, distance from `tau` | Suspicious in, of 20 runs |
|---|---|---|---|
| The Puritan Widow | 2, +78% | 1, +93% | 20 |
| The London Prodigal | 1, +78% | 2, +76% | 20 |
| A Yorkshire Tragedy | 3, +74% | 3, +62% | 20 |
| The Two Noble Kinsmen | 4, +45% | 4, +51% | 20 |
| Sir John Oldcastle | 5, +36% | 5, +37% | 20 |
| Thomas Lord Cromwell | 6, +31% | 6, +32% | 20 |
| The Merry Wives of Windsor | 7, +30% | 7, +30% | 20 |
| Pericles | 17, -18%, authentic | 8, +12%, borderline | 18 |
| The Merry Devil of Edmonton | 8, +16% | 9, +10%, borderline | 20 |
| King Henry V | 13, -12%, authentic | 10, +8%, borderline | 17 |
| King Henry VIII | 9, +6% | 11, +6%, borderline | 19 |
| Arden of Feversham | 15, -13%, authentic | 12, +5%, borderline | 14 |

1. **The list settles at the seventh run.** Averaging the first 1 to 6 runs gives 12, 13, 12, 14, 12 and 13
   suspicious creations; from 7 runs to 20 they are the same 12 at every step. `tau` rises slowly, from 0.0484 at
   ten runs to 0.0533.
2. **A run alone is not enough.** Taken alone, the 20 runs flag between 9 and 24 creations. Eight of the nine of
   F-21 are among them every time and King Henry VIII in 19 of 20; F-24's "every run" held for ten.
3. **46 of 49 labels are F-21's,** and the ranks correlate with it at 0.90 (Spearman), with F-24 at 0.99.
4. **The next below the line,** all borderline: Sir Thomas More (-5 percent, above its own run's `tau` in 12 of 20),
   The Comedy of Errors (-8 percent, 10 of 20), Fair Em, King Henry VI Part 1, Locrine / Mucedorus, Much Ado about
   Nothing and Coriolanus. Prof. Volkovich named the first two as suspicious.

**Success metric 1, stable labels: fail.** 1 of the 19 judged creations changes label, A Lover's Complaint again,
suspicious in runs 2, 10, 11, 16 and 19. In those five runs and in no other the model moved a passage in the
chunk with index 9 (#94), which then scores 0.76 or 0.77 against 0.01 to 0.04. Without the moved chunks the poem
is under that run's `tau` in all five. The label changes by one chunk at one seam, not by its style. Over all 49, 27
keep one label in the 20 runs (F-24: 36 in ten): the more runs, the more often one of them crosses `tau`.

**Success metric 3, the consensus cases: fail, 1 of 5,** King Henry VIII. King Henry VI Part 1 is at rank 16, Timon of
Athens at 31, Part 2 and Part 3 at 43 and 47. Averaging more runs does not bring them closer.

**The noise texts: 14 of 19 above `tau`.** Below it: The Duchess of Malfi (0.0503), All for Love (0.0420), A
Defence of Poesie (0.0351), The Wounds of Civil War (0.0285) and Areopagitica (0.0104). The last is prose by Milton
and scores lower than every one of the 49. A low score is therefore not evidence that a text is Shakespeare's.

**Old spelling (Q27, #101).** Every score again with 31 old forms ("hee", "shee", "wee") read as the modern word,
in the chunk and in its rewrite:

| | As measured | Old forms read as modern |
|---|---|---|
| `tau`, suspicious creations | 0.0533, 12 | 0.0532, the same 12 |
| King Henry VI Part 1 | 0.0470, rank 16, above its own run's `tau` in 8 of 20 | 0.0304, rank 34, in none |
| The Two Noble Kinsmen | 0.0805, rank 4 | 0.0754, rank 4 |
| James the Fourth (noise) | 0.0643, above | 0.0413, below: 13 of 19 |
| The other old-spelling noise texts | The Fatal Dowry 0.1138, The Lady of Pleasure 0.1260, Satiro-Mastix 0.1327, The Martyr'd Souldier 0.0934, Sir Gyles Goosecappe 0.0988, Two Tragedies in One 0.0583 | 0.0948, 0.1181, 0.1020, 0.0916, 0.0911, 0.0553, all above |

King Henry VI Part 1 is close to the line by its spelling, not by its style, and we do not report it as nearly
suspicious.

**Against the 2025 study:** 6 of its 15 are suspicious here, kappa 0.237, as in F-24.

**Without the chunks where a passage moved (#94):** 73 of 29,100 chunks (0.25 percent). Computed after the fact and
**not** used as the result:

| Labels computed from | Suspicious | Change |
|---|---|---|
| **every chunk, the method** | 12 | |
| without the French scene | 11 | King Henry V leaves (-14%) |
| without the moved chunks | 10 | King Henry V and Arden of Feversham leave |
| without both | 10 | the same two leave |
| the median chunk in place of the mean | 12 | those two leave, King Henry VI Part 1 and Sir Thomas More join |

**The nine of F-21 and Pericles are suspicious in all five.**

**Verdict.** Ten runs were enough: ten more changed no label. The nine of F-21 stand, Pericles joins them under
every check, and King Henry V and Arden of Feversham depend on a few chunks. More runs do not repair success
metrics 1 and 3. **Action.** Show it to Prof. Volkovich on 2026-12-27 and ask whether runs 21 to 30, about $38, are still
wanted.

**Published 2026-12-24** as the GitHub release [`runs-800-words-2026-12-24`](https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis/releases/tag/runs-800-words-2026-12-24), tagged at `8a25ed8`: the run's folder and the
30,113 answers it used, 314,568,074 bytes, SHA-256 `6416c18503c09bef8dd9b9350d9fcfb489a3f90571d63a4df806672bc17bc2b3`. Before publishing, the
archive was unpacked into a fresh clone at that commit with no API key, and `reproduce` printed
`scores.csv identical`, `threshold.json identical` and **`REPRODUCED byte for byte`**. A scan found no key and
no local path in any file. Downloaded from the release without signing in, it has the same SHA-256.

---

### F-27. Held-out texts: 6 of 8 right, and one of the 6 only by its old spelling

**Milestone:** M14, the held-out check (`docs/SPEC.md` section 7). **Status:** measured; **fail.**
**Run:** `20261224T1130-f08a83cc-s20260731-heldout`, live, 2026-12-24, code at `e94d0e9` (clean tree), against the run
of record (F-21): `python -m mmlsa experiment heldout --config configs/full.yaml --baseline 20261216T1757-ff6f0132-s20260731-full --set
llm.requests_per_minute=240 --yes`. Seven texts reserved before the pipeline was finished, cut to the works by #88, and The
Sonnets, which the supervisors supplied (I48), scored under the run of record's three profiles against its `tau`. They are
in no profile. 1,849 live calls, none failed;
2,128,859 input and 1,065,804 output tokens, $2.13. With F-07 the two checks cost **$2.48**.
**Prediction** (on #46, before the first call): fail; the four Shakespeare texts authentic, The Advancement of Learning
wrong, no firm expectation for the other three.

| Text | Author | Expected | Score | From `tau` | Label | Right |
|---|---|---|---|---|---|---|
| The Spanish Tragedy | Kyd | suspicious | 0.0574 | +18% | suspicious, borderline | yes, but see below |
| Volpone | Jonson | suspicious | 0.0511 | +5% | suspicious, borderline | yes |
| Twelfth Night | Shakespeare | authentic | 0.0451 | -7% | authentic, borderline | yes |
| The Jew of Malta | Marlowe | suspicious | 0.0394 | -19% | authentic, borderline | **no** |
| All's Well That Ends Well | Shakespeare | authentic | 0.0387 | -20% | authentic, borderline | yes |
| King Henry IV, Part 2 | Shakespeare | authentic | 0.0333 | -32% | authentic | yes |
| The Sonnets | Shakespeare | authentic | 0.0250 | -49% | authentic | yes |
| The Advancement of Learning | Bacon | suspicious | 0.0244 | -50% | authentic | **no** |

**Result: 6 of 8.** The check asks for all eight (I46). The scores were recomputed from the saved deltas and agree.

**The Spanish Tragedy is right for the wrong reason.** Its Gutenberg text is in old spelling, 27 old forms per 1,000
words; the other seven have 0.2 or fewer. With 50 old forms ("hee", "haue") read as the modern word in the chunk and in
its rewrite, as in F-26, it falls from 0.0574 to 0.0424, 13 percent below `tau`. So of the four works by other authors,
Volpone alone is flagged by its style, by 5 percent.

**What it means.**

1. **The method does not recognise every other author.** The texts injected as noise are mostly above `tau`, 2 of 2 in the run
   of record and 14 of 19 at 800 words, but Marlowe and Bacon are not, and Twelfth Night scores above The Jew of Malta. F-05's
   first conclusion, that the method separates whole works by other hands, holds for the apocryphal plays and for most
   foreign texts, not for all.
2. **Authentic does not mean Shakespeare.** The lowest of the eight is Bacon's prose, as Areopagitica was the lowest in F-26.
3. **All four Shakespeare texts are below `tau`,** so none of his works that the profile had not seen was called foreign.
4. **The model knows the text by heart.** The Sonnets' chunk 8 begins in the middle of Sonnet 29, at "deaf heaven with my
   bootless cries". In run 2 the rewrite puts back the lines before it, "When, in disgrace with fortune", which the chunk
   does not hold. This is direct evidence of the memorization that F-06 tests as a whole.

**Not done.** Whether the 20 runs at 800 words would label these eight otherwise. That is about 6,000 calls and is not planned.

**Action.** The conclusion is reworded in the book, `README.md` and section 7.12 of the notebook.

---

### F-28. The length-weighted mean: one label changes after 20 runs, three after ten, and the list settles later

**Milestone:** none; the sensitivity check of Q3, asked for in #112. **Status:** measured. **It changes no result:** the
unweighted mean stays the score.
**Runs:** the run of record (F-21), the ten and the twenty runs at 800 words (F-24, F-26) and the held-out check (F-27).
No model call. `tests/integration/test_length_weighted_labels.py` recomputes the first table and the settling point from
the committed files.

**Question.** The last chunk of a text is whatever is left of it (I6), and it counts as much as a full one. At `P` = 800
four works end in fewer than 100 words: King Henry V (13), King Henry VI Part 3 (41), The Merry Wives of Windsor (57) and
The Comedy of Errors (70). King Henry V's last chunk holds five function words, scores 0.295 on average, and is one vote
of 35. Does a label rest on such a chunk? `scores.csv` holds the length-weighted mean of every creation, but its labels
had not been computed.
**Prediction.** None was recorded.

**Result.** Exact Otsu on the 49 length-weighted scores:

| Run | Unweighted, the method | Length-weighted | Labels that change |
|---|---|---|---|
| Run of record, `P` 400, `M` 3 | 9 suspicious, `tau` 0.0487 | 9, `tau` 0.0488 | none |
| Ten runs, `P` 800 | 12, `tau` 0.0484 | 15, `tau` 0.0444 | King Henry VI Part 1, Locrine / Mucedorus and Sir Thomas More join |
| Twenty runs, `P` 800 | 12, `tau` 0.0533 | 11, `tau` 0.0539 | King Henry V leaves |

1. **King Henry V's label rests on 13 words after twenty runs,** and not after ten: it goes from 8 percent above `tau` to 6
   percent below, and in the ten runs from 9 percent above to 6 percent above. F-26 already gave it as a label that
   depends on a few chunks.
2. **The weighted list settles later.** Averaging the first 1 to 20 runs, the unweighted list is the same 12 from the
   seventh run on. The weighted one has between 9 and 16 creations on the way and is the same 11 only from the
   eighteenth. The three that join after ten runs are 2 to 5 percent above its `tau`, and none of them is above it after
   twenty.
3. **Nothing changes in the run of record.** The nine are the same, and all nine are suspicious under both means in all
   three rows. This is not for lack of short chunks: at `P` = 400 eight texts end in fewer than 100 words, and Arden of
   Feversham ends in 2.
4. **The foreign texts do not change:** 14 of 19 above `tau` in the twenty runs, 7 of 9 in the ten and 2 of 2 in the run of
   record, under both means.
5. **The eight held-out texts keep their labels.** Twelfth Night, whose last chunk has 14 words, goes from 7 to 25 percent
   below `tau`.
6. **Leaving out the short chunks is the same.** With no chunk under half of `P`, the labels are those of the weighted mean
   in all three rows.

**Verdict.** The weighted mean treats a short chunk more fairly, and makes the list less steady as runs are added. It
does not settle which of the two should be the score. **Action.** Q3 goes to Prof. Volkovich with both sides, agenda item
V. Until he answers, King Henry V is reported as borderline and as resting on its last chunk and on its French scene.

---

### F-29. The score follows how new a text's word forms are, and still separates the apocryphal plays beyond it

**Milestone:** none; asked for in #112. **Status:** measured. Points 1 and 3 to 6, and the run of record in
points 2 and 7, were counted by both of us with separate scripts; the 800-word numbers of points 2 and 7 were counted once.
**It changes no result.**
**Runs:** the run of record (F-21) and the twenty runs at 800 words (F-26). No model call.
`tests/integration/test_word_forms.py` recomputes points 1, 3, 4, 5 and 6 from the committed files. Points 2 and 7 need the saved
rewrites, which are in the two releases.

**Question.** A rewrite toward the profile makes words older: `you` becomes `thou`, `has` becomes `hath`. A text that
already uses the older forms leaves less to change. How far does the score follow that, and does it say anything about
who wrote a text beyond it?
**Prediction.** None for the first part. For the second, what counts as yes was written down on 2026-12-28 before the
script ran: with the share taken out, the score separates the 9 from the 29 with an AUC of at least 0.70 and p < 0.05, and the
foreign texts agree.

**Definitions.** The *share* of a text is newer / (newer + older), counted on the original with the tokenizer of FWED.
Newer: `you`, `your`, `yours`, `yourself`, `has`, `does`. Older: `thou`, `thee`, `thy`, `thine`, `thyself`, `ye`, `hath`,
`doth`. The *9 apocryphal* plays are A Yorkshire Tragedy, The Puritan Widow, The London Prodigal, Thomas Lord Cromwell,
Sir John Oldcastle, The Merry Devil of Edmonton, Fair Em, Locrine / Mucedorus and Arden of Feversham. The *29 undisputed* works
are the 49 without these, the five consensus cases, King Edward III, Sir Thomas More, The Two Noble Kinsmen, Pericles, A
Lover's Complaint and Titus Andronicus. These groups are ours and are not the `apocryphal` mark of
`data/corpus_sources.yaml`, which has 12 works. They judge the answer and choose nothing.

**Result.**

1. **The score follows the share.** Spearman's correlation, without the chunks shorter than half of `P`:

   | Works | 20 runs at 800 words | Run of record |
   |---|---|---|
   | All 49 | 0.64 | 0.59 |
   | 29 undisputed | 0.71 | 0.72 |
   | 9 apocryphal | 0.95 | 0.92 |

   Run 1 alone at 800 words gives 0.46 on the 49. With no chunk left out the 49 give 0.63 and 0.58.
2. **Where it comes from.** In run 1 of the run of record 4,434 of the 7,572 function words that the rewrite replaced
   went from a newer form of the list to an older one, and 26 the other way. That is 31 percent of all counted
   edits, 31 to 41 percent over the three runs, and 28 to 47 percent over the twenty.
3. **The share does not separate the two groups, and the score does.** AUC, 9 against 29, where 0.5 is chance:

   | | 20 runs at 800 words | Run of record |
   |---|---|---|
   | The share alone | 0.55 | 0.55 |
   | The score | 0.97 (252 of 261 pairs) | 0.96 (251) |
   | The score with the share taken out | 0.98 (256) | 0.98 (255) |

   "Taken out" is what is left after a straight line of the score on the share, fitted on all 49 without labels.
4. **At the same share the apocryphal plays score higher.** Each of the nine is above all five undisputed works
   nearest to it in share, in both runs, at 1.5 to 2.6 times their mean.
5. **The foreign texts agree.** Each of the 19, compared inside its own run with the 29: with the share taken out the
   median one is above 97 percent of them (one-sided Wilcoxon, p = 0.0001). Areopagitica is the lowest, at 21 percent.
   Both conditions of the prediction hold.
6. **Taking the share out is no clear gain.** At 800 words 18 works are then suspicious: all nine apocryphal plays, and
   five undisputed works in place of two (King Henry V, The Merry Wives of Windsor, The Comedy of Errors, Venus and
   Adonis, The Rape of Lucrece). The consensus cases stay at 1 of 5, with King Henry VI Part 1 in place of King Henry VIII.
7. **Neither is reading both forms as one word.** The answer depends on which forms are joined:

   | Forms joined | 20 runs at 800 words | Run of record |
   |---|---|---|
   | None, the method | 12 suspicious, 7 of the 9 | 9 suspicious, 6 of the 9 |
   | The list above | 16, 9 of the 9, mean score 60 percent | 16, 9 of the 9, 64 percent |
   | Also `art`, `hast`, `dost`, `shalt`, `wilt` | 12, 8 of the 9, 52 percent | 10, 7 of the 9, 57 percent |

   The consensus cases stay at 1 or 2 of 5, and the 9 are above the 29 in 254 to 256 of the 261 pairs. So the two groups do not
   stand apart because of these forms.

**Limits.** Nine and 19 texts are few, and the two groups are our own lists. Date and genre are not held fixed. The share is
one measure of how new the English is: `are`, `have`, `shall` and `will` against `art`, `hast`, `shalt` and `wilt` are not in it.
The check does not show why the score separates the groups. The model may know Shakespeare's own text better and change
it less; only the control experiment (F-06) speaks to that. The held-out texts stay at 6 of 8 (F-27).

**Verdict.** How new the English of a text is moves its score up or down, and does not make the ranking. It moves plays near
the threshold: Fair Em and Locrine / Mucedorus have older forms and end under `tau`, in the borderline band. **Action.** The method does not change. No
run with other prompts now (#112): its reason was that the score might follow only the age of the English. Agenda item W.

---

### F-30. Other distances at 800 words: without word order the nine stay, and a third consensus case comes only with 22 works flagged

**Milestone:** M16, experiment E7, on the twenty runs; asked for in #94. **Status:** measured. **It changes no result.**
**Run:** `20261230T1338-2b2604a2-s20260731-metrics`, 2026-12-30, code at `075897a`, `dirty: false`, against F-26:
`python -m mmlsa experiment metrics --config configs/full.yaml --baseline 20261224T0913-0686a34e-s20260731-full
--set chunking.P=800 --set chunking.min_chunks=20 --set run.M=20`. No model call.

**Question.** FWED compares sequences, so a moved passage scores as a large change (#94). Do the labels at 800 words hold
under a distance that ignores order, `fw_freq_manhattan`?
**Prediction,** on #94 before the run: the nine of F-21 stay; King Henry V stays above `tau`; A Lover's Complaint changes
label in fewer runs than the five of F-26; no more than 2 of the 5 consensus cases.

**Result.** The full table is `summary.md` in the run's directory.

1. **The `fwed` and `otsu` row is F-26 again:** the same 12, `tau` 0.0533.
2. **Without order the nine stay.** `fw_freq_manhattan` with `otsu` flags 11, `tau` 0.0437: the nine, Pericles (+14 percent)
   and The Comedy of Errors (+4 percent). Arden of Feversham (-4 percent) and King Henry V (-8 percent) leave.
3. **We were wrong about King Henry V.** Its French scene is still its highest chunk, 0.215 on average, and no
   longer enough to lift the play.
4. **A Lover's Complaint is below `tau` in all 20 runs,** where under FWED it is above in five. Its change of label is the
   moved text and nothing else.
5. **`signal` gives 3 of the 5 consensus cases, and we do not count it as a success.** With `otsu`, `gmm` or `kmedoids` it flags 22
   of the 49, seven of them undisputed. Twenty-two works drawn at random hold at least three of the five with
   probability 0.40. King Henry VI Part 1, one of the three, is there by its old spelling: with 24 old forms read as the modern
   word in the two files in old spelling, it falls from rank 22 to 30 and leaves the list. Only King Henry VIII is
   clearly inside, rank 11 and 18 percent above `tau`. Timon of Athens is at rank 20, 5 percent above, and King Henry VI Part 1 is
   the last of the 22, 3 percent above.
6. **No pair passes success metric 3.** Three pairs give 3 of 5, one gives 2, fifteen give 1 and six give 0. Our prediction of
   at most 2 holds for the distance we asked about and not for `signal`.
7. **The rule of the design names another winner than at 400 words,** `signal` with `otsu`. It puts the consensus cases first,
   so its choice is not an independent test (F-25). Separability: `signal` 0.7387, `fwed` 0.6847, `fw_freq_manhattan` 0.6531,
   `combined` 0.6514, `fw_freq_cosine` 0.6395.

Points 3 and 4, and the numbers on chance and on old spelling in point 5, were computed after the run from the same saved
rewrites, with a script that gives the run's own scores.

**Not done.** Success metric 1 under another distance than FWED.

**Verdict.** The nine do not depend on word order. King Henry V and Arden of Feversham are at the edge once more: they leave here,
and under the checks of F-26. No distance finds the co-written plays. **Action.** FWED with exact Otsu stays the method.

---

### F-31. One profile moves a whole run, so runs and not texts are the unit; success metric 2 holds under three profiles

**Milestone:** M15, from the plan of #120. **Status:** measured. **It changes no result.** No model call: the files of the twenty
runs, the run of record and the control experiment. `tests/integration/test_runs_as_unit.py` recomputes the numbers.

**Question.** Could a test over texts tell a better prompt from an ordinary difference between two runs? And success metric 2 was
measured under one profile (F-06): does it hold under others?

**Result.**

1. **The scores of a run move together.** In the twenty runs at 800 words the mean score of the 49 goes from 0.025 (run 1, whose
   profile holds no foreign text) to 0.058, and a run's own `tau` from 0.031 to 0.076. All rewrites of a run use one profile (F-22).
2. **A test over texts finds changes that are not there.** Score divided by the run's own `tau`, one run against another, one-sided
   Wilcoxon over the 49 at 0.05: 123 of the 380 ordered pairs are "better", 32 percent where 5 are expected. The prompts were
   the same in all of them.
3. **With one number per run the error is as stated:** four runs against four, exact permutation test, under 5 percent.
4. **Success metric 2 holds under all three profiles of the run of record,** on the 300 chunks of F-06 and the same generic rewrites:

   | Profile of | Mode A | Mode B | Difference | `d_z` | two-sided p |
   |---|---|---|---|---|---|
   | Run 1 (F-06) | 0.0292 | 0.0750 | -0.0458 | -0.47 | 6.3e-15 |
   | Run 2 | 0.0512 | 0.0750 | -0.0238 | -0.27 | 5.8e-06 |
   | Run 3 | 0.0282 | 0.0750 | -0.0468 | -0.56 | 1.2e-19 |

**Limits.** Three profiles are few, and run 2 shows that the size of the effect depends on the profile: about half of run 1's. Point 3
uses the twelve highest creations of the other runs in place of foreign texts.

**Verdict.** The pass of metric 2 does not hang on run 1's profile. **Action.** A comparison of prompts takes the run as its unit
(`docs/designs/extraction-prompt.md`). F-29 is not affected: each of its 19 foreign texts comes from another run.

---

## Deviations from the specification

Anything that ended up differing from `docs/SPEC.md`, with the reason and the approval.
Empty is the expected state.

| Date | What changed | Why | Approved by |
|------|--------------|-----|-------------|
| 2026-12-04 | `k`, the number of extraction calls in Step 1, is set by `profile.context_budget_tokens = 76000` instead of by the context window alone, so each call holds one to three creations | One call over five plays returned a profile of the first play alone (F-15); with the smaller bins the merged profile describes what the plays share (F-16) | The team, I42 (#52); sent to the supervisors for confirmation |
| 2026-12-24 | The noise pool is sorted by id and entered at the seed's offset as specified, but in two groups: the nine texts the recorded runs used, then the 20 added for `M` up to 30 | Sorted together, the new texts would have changed the foreign text of every recorded run with noise (I53, #97) | The team; to be asked of the supervisors on 2026-12-27 (#84) |

## Threats to validity

Carried into the final report. Start from the known limitations in `docs/SPEC.md` section 8, and add
anything discovered during implementation.

| Threat | Evidence for or against | How it is reported |
|--------|-------------------------|--------------------|
| Profile contamination in the single-round method | | Stated limitation |
| LLM memorization of the corpus | Control experiment (F-06). Seen directly in F-27: a rewrite put back lines of Sonnet 29 that its chunk does not hold | F-06 and F-27 |
| Uniform modernization inflating all deltas | **Checked at M9 and not observed.** Both models archaize toward the profile rather than modernize (F-11) | F-11 |
| **A contrastive profile flattening the signal** | **Observed at M9 on real text, both models** (F-09 item 4, Q15). A profile that describes each creation separately invites Step 3 to rewrite a chunk toward its own creation's style, which shrinks every delta | Q15; tested at M10 by whether the known cases separate |
| **A profile that describes only the first creation of a long input** | **Observed in the M10 pilot, all three runs** (F-15). One extraction call over five or six plays returned a profile of Creation 1 alone, and Step 3 rewrote every play toward it. The same request had covered all five plays in August. **With smaller extraction bins and the merge call, no merged profile quotes a one-play example** (F-16) | F-15, F-16, Q18 |
| **The same request returning a different profile over time** | **Observed** (F-15): a byte-identical extraction request at `temperature = 0` gave a different profile in August and November | Reproduction replays the saved answers: the run of record reproduces byte for byte from its archive (F-19) |
| Editions differing from the prior study's | **Removed** (F-18): the corpus is the reference paper's own files, given to us by the supervisors | I48 |
| Genre effect confounding authorship (poems vs plays) | Genre-split scores in F-05 | |
| Run-to-run stochasticity | F-03. One profile moves all scores of its run together (F-31) | A test between settings takes the run as its unit |
| **A rewrite that moves a passage** | **Observed** (F-24, F-26, #94): in 0.16 percent of chunks at `P` = 400 and 0.25 percent at 800 the rewrite keeps the function words and changes their order, which FWED scores as a large change. More frequent at the seam of a text written out several times | F-26: the labels are given with and without those chunks; the nine suspicious creations of F-21 hold either way |
| **The score follows how new a text's English is** | **Observed** (F-29, #112): it correlates with the share of newer forms (`you` against `thou`, `has` against `hath`) at 0.64 on the 49 over the twenty runs at 800 words, and at 0.59 in the run of record. The share alone does not separate the apocryphal plays from the undisputed works (AUC 0.55); the score with the share taken out does (0.98) | F-29: a text with older forms scores lower than its style alone would give, which matters near `tau` |
| **A last chunk of a few words that counts as a full one** | **Observed** (F-28, #112): at `P` = 800 King Henry V ends in a chunk of 13 words, and after twenty runs its label changes when chunks are weighted by their length | F-28: the labels under both means; Q3 |
