# MEETINGS

Supervisor meetings: the running agenda for the next one, and the record of past ones.

Phase A was steered by regular meetings with Dr. Renata Avros and Prof. Zeev Volkovich, and several
of the method's defining choices came out of them (the move from Isolation Forest to Otsu, symbolic
parameters rather than fixed numbers, multi-run averaging). Phase B should be steered the same way.

Two rules keep this file useful:

1. **The agenda is built from `docs/OPEN_QUESTIONS.md`, not from memory.** Anything that needs a
   supervisor decision belongs there first; this file is where those questions get scheduled.
2. **A decision taken in a meeting is written into `docs/DECISIONS.md` the same day**, with the
   meeting date as its provenance. This file records that it happened; `DECISIONS.md` records what
   was decided and is the file the code is checked against.

---

## Next meeting — agenda

**Date:** not yet scheduled.

**Show first:** the run of record on the corrected corpus (`docs/RESULTS.md` F-21), in Part 7 of the
Colab notebook, `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb`: all 49 creations replayed from the
run's archive at no cost, the threshold, the chart of every creation, and success metrics 1 (pass) and
3 (fail, 1 of 5, item R). Then success metric 2, the control experiment: pass (F-06). Then the
threshold's flag (item T), Stage 2: labels stable across runs and chunk lengths (F-03, F-04, item U),
and the noise check: no clear label moves without the foreign texts (F-08).

**Then the team's decisions of 2026-12-04, for confirmation** (`docs/DECISIONS.md` I42 to I47). The run
of record had waited on items J, K, L, M, N, O, B and G since 2026-11-26 with no meeting scheduled, so we
decided them with the proposals below. Each can still be overruled before the run of record; a change
after it means running again. Then item P: at temperature 0 the model returns the same answer to the
same request (F-17).

| # | Item | Source | Why it needs them |
|---|---|---|---|
| X | **New, 2026-12-30.** You advised us to keep tuning. The prompts are the one part we have not varied. May we test another extraction prompt, which asks for the small words the creations share? What counts as better is fixed before the run: foreign texts we added must rank higher against the 49. This chooses a prompt with texts known to be foreign, not with the labels of the 49. Is that acceptable in an unsupervised method? | `docs/designs/extraction-prompt.md`; #120 | It would change Step 1 of the approved method. About $13. |
| W | **New, 2026-12-30, for information.** The score follows how new a text's English is, because the rewrite turns `you` into `thou` and `has` into `hath`: it correlates with the share of newer forms at 0.64 over the twenty runs at 800 words, and at 0.59 in the run of record. That share alone does not separate the apocryphal plays from the undisputed works, and the score does, also with the share taken out. So we report it as a limit and change nothing. Would they rather have a run with prompts that leave these forms alone? | `docs/RESULTS.md` F-29; #112 | New prompts would change Steps 1 and 3 of the approved method. A run at 800 words costs about $4. |
| V | **New, 2026-12-28.** The last chunk of a text can be a few words and counts as much as a full one. At 800 words King Henry V ends in 13 words, and after twenty runs it is suspicious only because of them. Should a creation's score weight each chunk by its length? In the run of record nothing changes. At 800 words the weighted list has 15 creations after ten runs and 11 after twenty, where the unweighted one has the same 12. | `docs/OPEN_QUESTIONS.md` Q3; `docs/RESULTS.md` F-28 | It would change Step 5 of the approved method. |
| T | **New, 2026-12-16.** In the run of record Otsu's `tau` does not fall in a visible gap (0.34 standard deviations, under I17's 0.5), and ten creations are borderline. The Gaussian mixture gives the same nine suspicious creations. We report Otsu's labels with the mixture's beside them. Is that the reading they want? | `docs/OPEN_QUESTIONS.md` Q9; `docs/RESULTS.md` F-21 | The book's Step 6 says to fall back when the scores are not bimodal, and does not say what to report when both agree. |
| U | **New, 2026-12-16.** In the Stage 2 sweep no label moves across five runs or across `P` from 200 to 600, but 87.5 percent of chunks vary between runs by more than the calibration bound, so Book A's rule says raise `M`. The variation comes from each run's profile, not from the model, which repeats itself under one profile (F-22). Keep `M` = 3? | `docs/OPEN_QUESTIONS.md` Q28; `docs/RESULTS.md` F-03, F-04, F-08, F-22 | Raising `M` costs about $3.80 a run ($7.50 for `M` = 5) and is not expected to change the chunk CV. The run without noise (F-08) cuts the spread between runs to a sixth, which bears the explanation out. |
| S | **New, 2026-12-15.** Two of the supplied files are in old spelling (King Henry VI Part I, The Two Noble Kinsmen); the function-word list misses 4.0 and 1.7 percent of their function words, and a rewrite that modernises them raises their delta. Proposal: keep the files, and report the two deltas with a spelling table applied as a sensitivity check, at no API cost. **Measured 2026-12-24 (#101):** with the old forms read as modern, King Henry VI Part I falls from rank 12 to 36 and The Two Noble Kinsmen from 4 to 5; `tau` and the nine suspicious creations do not change. | `docs/OPEN_QUESTIONS.md` Q27; `docs/RESULTS.md` F-18 | Bears on the agreement with the prior study for two of its collaborations. |
| Q | **Asked for at meeting 2, to make precise.** "Calibrate the parameters": our reading is Stage 2, the sweep of `P` over 200 to 600 and of `M` over 3 and 5 on the five proof-of-concept plays. | `docs/OPEN_QUESTIONS.md` Q25 | If the sweep picks another `P`, the run of record is repeated at it. |
| R | **Success metric 3 failed** in the run of record: 1 of the 5 consensus cases is above `tau` on the corrected corpus, King Henry VIII at rank 9 (0 of 5 in the first run). May the chunk-level comparison of the co-author's scenes be reported beside the metric, and how do they read the result? | `docs/OPEN_QUESTIONS.md` Q26; `docs/RESULTS.md` F-21, F-05 | It is the result the book's discussion turns on. |
| P | At temperature 0 the model returned the same profile and the same 257 rewrites in all three runs without noise, six days apart. So the `M` runs differ only by the injected noise creation, and Stage 2(a) without noise and the calibration check measure a variation that is zero by construction. Proposal: say so in the book, present the `M` runs as a test of robustness to a foreign creation, and decide whether `M` should be larger. | `docs/RESULTS.md` F-17; `docs/OPEN_QUESTIONS.md` Q24 | S2 assumed the model varies from run to run; it does not. |
| J | **Decided 2026-12-04, I42: smaller extraction bins. To confirm.** The M10 pilot: one extraction call over five plays returned a profile of A Yorkshire Tragedy alone, and every play was rewritten toward it. Proposal: smaller extraction bins, so the specified merge call keeps only what the plays share, tested on the PoC plays for about $1.40. Also the Henry VIII scenes by Fletcher, which changed less than Shakespeare's. | `docs/RESULTS.md` F-15; `docs/OPEN_QUESTIONS.md` Q18 | Changes `k`, which the specification sets; blocks M10. |
| K | **Decided 2026-12-04, I45: noise as specified, the variant without it reported beside it; measured in F-17. To confirm.** Also from the pilot: run 1, with no injected noise creation, scored about half of runs 2 and 3 for every play. If one foreign play raises every delta, the noise step shifts all the scores. Proposal: once J is settled, the five PoC plays with noise off and on, about $1.40. | `docs/RESULTS.md` F-15; `docs/OPEN_QUESTIONS.md` Q19 | Bears on the noise injection of the main proposal, and on the variant without noise. |
| L | **Decided 2026-12-04, I46: two-sided; the question on failed chunks is still open. To confirm.** Control experiment (M13): a one-sided or a two-sided paired t-test. Interim: two-sided, both p-values reported. Also: chunks one arm failed to rewrite leave the test, and they are the most rewritten ones; add a McNemar test on the failures? | `docs/OPEN_QUESTIONS.md` Q20; `docs/DECISIONS.md` I38 | Success metric 2 does not name the sides, and the choice must be fixed before the run. |
| N | **Decided 2026-12-04, I45: with noise; the rule for `M` is still open. To confirm.** Stage 2 (M11): is run-to-run stability measured with noise injection on or off? Interim: as configured, on. Also: which rule recommends `M`, since the per-chunk CV does not shrink as `M` grows. | `docs/OPEN_QUESTIONS.md` Q22; `docs/DECISIONS.md` I40 | "Identical inputs" and the noise of the main proposal pull against each other, and success metric 1 rests on it. |
| M | **Decided 2026-12-04, I46: the interim numbers; the splice size and the calibration remedy are still open. To confirm.** Validation checks (M14): the numbers behind "large majority" (0.9 of chunks with CV at most 0.15), "peak at the splice" (within one chunk), and "correct" held-out classification (every text). Also: an 800-word splice barely moves a whole play's score, and raising `M` cannot fix a calibration fail as the check measures it. | `docs/OPEN_QUESTIONS.md` Q21; `docs/DECISIONS.md` I39 | The spec states the conditions in words; they must be fixed before any check is recorded. |
| O | **Decided 2026-12-04, I47: Table 7's fifteen. To confirm.** Which of the 2025 paper's sets the agreement table uses: Table 4's first cluster (14), the fifteen all three methods flag in Table 7, or Table 9's works flagged by both models. Proposal: Table 7's fifteen. (Corrected 2026-11-28: the lists are in the paper.) | `docs/OPEN_QUESTIONS.md` Q23; `data/prior_findings.yaml` | They wrote the paper. |
| A | Which distances and classifiers to compare, and how the signal-based distance is defined. | `docs/DECISIONS.md` S6, S7; `docs/PLAN.md` M16 | Sets the scope of the comparison experiment. |
| B | **Decided 2026-12-04, I44. To confirm.** Model of record: `gemini-3.1-flash-lite`. | `docs/DECISIONS.md` I28; `docs/RESULTS.md` F-11 | Gemini 2.5 is closed to new projects. |
| C | The API budget, and what the college reimburses: Colab, the API, or both. | `docs/STATUS.md`, blocked list | Full-size runs need a paid key. |
| D | Reproduction by the peer examiner through replay of recorded answers, plus a small live rerun. | `README.md`, Reproducing a published run | Decides what the Reproducibility Guide promises. |
| E | Whether a second author's corpus is expected for the generalization goal. | Book section 2.3, goals | Scope. |
| F | One sentence in the extraction prompt requiring a single unified profile. | `docs/OPEN_QUESTIONS.md` Q15 | `docs/PROMPTS.md` is frozen. |
| G | **Decided 2026-12-04, I43: not added; the list stays as specified. To confirm.** *when, where, why, how* added to the function-word list as version 2. | `docs/OPEN_QUESTIONS.md` Q10 | Must be settled before any run of record. |
| H | **Answered 2026-12-09: they gave us the paper's own files (I48).** Their exact Gutenberg editions; Locrine and Mucedorus kept as one creation. | `docs/OPEN_QUESTIONS.md` Q12, Q13 | Removes a caveat from the agreement table. |
| I | Meeting cadence: every two weeks is proposed. | | |

Carried over from before meeting 1, still unconfirmed:

| # | Item | Source | Why it needs them |
|---|---|---|---|
| 1 | The profile **merge call**. The corpus does not fit one context window, so extraction is split across `k` calls; the book specifies the split but leaves consolidation implicit. We add one merge call. | `docs/OPEN_QUESTIONS.md` Q1, `docs/DECISIONS.md` I3 | It is an addition to the specified method, however small. Better confirmed than assumed. |
| 2 | Scoring the **injected noise creation** as a diagnostic, excluded from `tau` and from the reported set. | `docs/OPEN_QUESTIONS.md` Q2, `docs/DECISIONS.md` I7 | Free evidence that the pipeline works; confirm it does not count as changing the method. |
| 3 | **Model choice** for the pipeline LLM. The book defers this to the proof of concept. Plan: compare candidates at M9 on ten identical chunks and decide on measured rewrite fidelity and stability. | `docs/PLAN.md` M9, `docs/DECISIONS.md` S9 | They may have a preference, or access to a model we do not. |
| 4 | **Rewrite response validation** (length ratio, content retention, refusal detection) with bounded retries, and exclusion of chunks that still fail. | `docs/DECISIONS.md` I5 | Engineering the book does not cover, but it changes which chunks reach the mean. Worth stating openly. |
| 5 | **`temperature = 0` cannot be sent to several current models**, which reject the parameter outright rather than ignoring it. Implemented as: send it where accepted, record its absence where not, and let the `M`-run standard deviations at M11 carry the determinism argument. | `docs/OPEN_QUESTIONS.md` Q14 | The specification pins a generation parameter that some candidate models will not accept. The mitigation is already the book's own (average over `M` runs, pin the version, log every call), but the deviation should be on the record before results are reported, not after. |

## Meeting record

Newest at the top. Keep entries short: what was raised, what was decided, what changed as a result.

**Entry template**

```
### YYYY-MM-DD — meeting N

**Present.**
**Raised.**
**Decided.** -> recorded as DECISIONS.md <id>
**Actions.** who / what / by when
```

---

### 2026-12-27 — the results shown to Prof. Volkovich

**Present.** Prof. Zeev Volkovich and Eliran. Written from Eliran's notes; Miron was not there.
**Raised and decided.**
1. **The direction is good.**
2. **Three works come out suspicious and should not.** Not firm: the notes do not name the works, and Eliran is not
   certain that he noted this point correctly. Nothing is to be built on it before Prof. Volkovich confirms it. -> to be
   asked.
3. **Repeating a text** was meant for the short works only. He added that it matters little and that either way is
   acceptable. This is what was run: seven works, #84. -> I52 stands.
4. **Keep tuning the parameters** for better results. Which parameters, and what counts as better, is not in the
   notes. The consensus cases stay a test and are not tuned on (Q25, reading b).
5. **Co-written plays.** Part of such a play is Shakespeare's and part is not, so on average it comes out as not
   suspicious although it should be. An explanation in the report is enough. -> Q26, book 7.3.

**Beside item 5.** Our checks support this only in part: the mean is not the main reason (#85, F-07), and the book
says so.
**Not in the notes.** Whether 20 chunks is a good minimum; whether runs 21 to 30 are still wanted, and who pays;
which list he read on 23 December; the order of the noise texts (I53); Q9, Q27 and Q28.
**Actions.** Eliran: ask whether he named three works, and which, and the open points above.

---

### 2026-12-23 — meeting 3 of Phase B

**Present.** Prof. Zeev Volkovich and the team. Full notes: #84.
**Raised and decided.**
1. **More runs.** Three are not enough; he named 30. At temperature 0 a run differs from another only by
   its noise text (F-17), and the pool holds nine, so the team runs 10: one without noise and one per
   text. 30 needs 20 more foreign works and about $113 in all. To confirm with him.
   **Run the same evening:** `RESULTS.md` F-24. **2026-12-24:** 20 foreign works added (#97) and ten more runs
   made, 20 in all: F-26. 30 runs come to about $113 together, as estimated.
2. **Chunks of 800 words,** and a text that this leaves with too few chunks is written out several times in a
   row before chunking. He did not say how many times, or how many chunks are enough. The team takes 20,
   which seven of the 49 works do not reach; whether 20 is a good minimum is to be asked. -> #86, #90.
   *Confirmed 2026-12-27:* he meant the short works only (the entry of 2026-12-27). This item first said that he set no
   condition, as the notes in #84 do.
3. **Calibrate means try other values,** and items 1 and 2 are the first. -> Q25, resolved.
4. **The results against other studies.** Not Shakespeare's by them: The Merry Wives of Windsor, The Merry
   Devil of Edmonton, Thomas Lord Cromwell and Arden of Feversham. Suspicious: The Comedy of Errors and Sir
   Thomas More. Which studies he read from is to be asked.
5. **He expects the labels to be sensitive to the chunk length,** and asked how reliably the model rewrites
   a chunk. Our sweep of `P` covers five creations; the run at 800 words is the first on all 49.

**To correct with him.** We said the mean may hide a co-author's share. #85 does not support it for Timon
of Athens and King Henry VI Parts 2 and 3.
**Not settled.** Whether the college pays for the API.
**Actions.** Team: the runs at 800 words. Eliran: results in class on 2026-12-27.

---

### 2026-12-09 — meeting 2 of Phase B

**Present.** Prof. Zeev Volkovich and the team.
**Raised and decided.**
1. **The corpus.** Prof. Volkovich gave us the folder of texts the 2025 paper analysed, from his own
   drive, and asked us to work on those files. -> `docs/DECISIONS.md` I48, `docs/RESULTS.md` F-18.
   This answers agenda item H (Q12, Q13).
2. **Calibrate the parameters.** Asked for in those words; what exactly is to be calibrated is not yet
   clear to us. -> `docs/OPEN_QUESTIONS.md` Q25, with our reading.
3. **Results on the whole corpus now.** The project should have results for everything first;
   corrections, further experiments and anything else they ask for come after. -> I49.

**Not recorded.** Whether I42 to I47 were confirmed or changed; they stand as team decisions.
**Actions.** Team: switch to the supplied corpus (#56); confirm what item 2 means; the run of record.

---

### 2026-11-11 — meeting 1 of Phase B

**Present.** Dr. Renata Avros, Prof. Zeev Volkovich, Eliran Melihov, Miron Hanukaiev.
**Raised.** The start of Phase B. The implementation built in August was not shown.
**Decided.** Start the implementation now, and run the project in Google Colab. The team pays for the
API later. -> `docs/DECISIONS.md` I30 (Python 3.12 and 3.13 supported, because Colab runs 3.13).
**Actions.** Team: a Phase B specification and a Colab notebook that runs the pipeline, both shown at
the next meeting. Both done on 2026-11-21: the specification lives outside this repository, the
notebook is `notebooks/run_in_colab.ipynb`.

Phase A meeting notes live in the project folder outside this repository (`comments from meeting
7..11`).
