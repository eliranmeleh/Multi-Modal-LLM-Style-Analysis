# SESSION LOG

Append-only. One entry per working session, newest at the top. Never edit or delete a past entry;
if something recorded here turns out to be wrong, say so in a later entry.

This is the project's memory. `docs/STATUS.md` says where we are *now*; this file says how we got
here and, crucially, **why** — the reasoning that would otherwise be lost between sessions.

**Entry template**

```
## YYYY-MM-DD — <one-line goal>

**Goal.** What this session set out to do.
**Done.** What actually changed, with file paths.
**Verified.** The command that proves it, and its result. Not "it should work".
**Decided.** Any judgement call taken, and why. Cross-reference docs/DECISIONS.md if it is durable.
**Surprised by.** Anything that did not behave as expected. This is the highest-value line.
**Next.** The single next action, concretely enough to start cold.
```

---

## 2026-12-30 — Q26: the result of the rescoring without layout words (#107)

**Goal.** Put the result of #107 into Q26, in place of the sentence that said the rescoring was planned with M16.

**Done.**
- `docs/OPEN_QUESTIONS.md` Q26: the numbers of the rescoring of 2026-12-28, and what it does not show. One line in Q4
  points to it.
- `docs/RESULTS.md` F-21: a short update that points to Q26.
- `docs/STATUS.md`: #107 leaves the next actions.

**Verified.** The numbers are those of the result posted on #107: from the saved rewrites of the run of record,
`20261216T1757-ff6f0132-s20260731-full`, with no model call, after the 49 scores as in the run came out again exactly.
Documents only. `MMLSA_ALLOW_LIVE=0 pytest`: 1,124 passed, 4 skipped. `ruff check .`, `ruff format --check .` and
`mypy src` clean.

**Decided.** Nothing in the method changes. The rescoring is a diagnostic beside the scores, like the ones for printed
numbers (#84) and old spelling (#101).

**Surprised by.** Rules alone gave a wrong result (2026-12-28). The supplied files print many stage directions with no
bracket, and the rewrite puts them in brackets or italics. So the rules removed more from the rewrites than from the
files, and the scores rose by up to 42 percent for that reason alone. When something is removed from both sides of a
comparison, count first how much leaves each side.

**Next.** Nothing on #107. The twenty runs at 800 words were not rescored; their rewrites are in the release
`runs-800-words-2026-12-24`, so it would need no model call.

---

## 2026-12-30 — The poster after its approval (#117)

**Goal.** The corrections that the review of #118 asked for.

**Done.**
- `docs/poster/build.py`: step 1 says that the model does not see the author's name or the titles, since the speakers' names stay in the
  text (#107). Step 4 and the axis say "changed, added or removed", which is what FWED counts. The text over the chart says that two of the
  nine were written with John Fletcher, The Two Noble Kinsmen and King Henry VIII. The file's properties name us.
- `pyproject.toml`: the optional extra `poster`. `docs/DECISIONS.md` I55, `docs/RESEARCH_CODE_GUIDE.md` 2.

**Next.** The book as Word and PDF, and the video.

---

## 2026-12-30 — The poster, and the replay tried again from a fresh clone (#117)

**Goal.** The first of the files the course asks for at submission: the A0 poster.

**Done.**
- `docs/poster/build.py` builds `poster/Poster_Phase_B.pptx`, which can be edited in PowerPoint, and the PDF for the
  printer. The chart is drawn from the run of record's `scores.csv` and `threshold.json`; the other numbers are those of
  `docs/RESULTS.md`. The QR code opens the repository.
- `docs/REPRODUCIBILITY_GUIDE.md` 4.2 explains a warning that the replay prints (below).

**Verified.** In a fresh clone of the public repository at `b5defab`, with no key: `corpus verify`, 71 checks passed; the
three-text example, `tau` 0.0517 and 1 of 3; `reproduce` on the run of record, byte for byte, 27 seconds, 8,179 answers from
the cache and none from the model. The poster's example sentence gives 3 of 6 with `FunctionWordEditDistance`. PowerPoint
reports no text taller than its box.

**Surprised by.** The replay in that untouched clone warned of local changes. The guide says to unpack the archive into the
repository, and its three loose files make the tree look changed. An examiner who follows the guide sees the same line.

**Next.** The book as Word and PDF, and the video.

---

## 2026-12-30 — #116 after its approval

**Goal.** The corrections that the review of #116 asked for.

**Done.**
- `long_figures/` is out of the repository and in `.gitignore`. A notebook run outside Colab had left it, and the commit took it in.
- F-29 says which numbers were counted twice and which once. Its row under the threats to validity and agenda item W name the
  run behind each correlation. Fair Em and Locrine / Mucedorus end in the borderline band, not "just under" `tau`: they are 10 to 15
  percent below.
- F-30, item 5: how far each of the three consensus cases is above `tau` under `signal`.
- `docs/book/PHASE_B_BOOK.md`, 7.6 and 7.8: the same band, and "22 works or more", since the pair with 2 of 5 flags 28.

**Next.** Merge, close #94, and run the notebook in Colab.

---

## 2026-12-30 — The share of newer word forms, and the distances at 800 words (#112, #94)

**Goal.** Write up what we both counted on #112 as one finding, and answer Miron's question on #94: do the labels at 800
words hold under a distance that ignores order?

**Done.**
- `docs/RESULTS.md` F-29 and F-30, a row under the threats to validity, and the "Not done" line of F-25.
- `tests/integration/test_word_forms.py`: the correlations, the pairs, the nearest works, the foreign texts and the labels
  with the share taken out, from the committed files.
- Run `20261230T1338-2b2604a2-s20260731-metrics`, `experiment metrics` on the twenty runs. No call.
- The book, 4.1, 7.5 to 7.8 and 9. The notebook, a table in 7.13 and one in 7.14. Agenda item W. `docs/STATUS.md`.

**Verified.** The counts of the replacements give Miron's numbers on the run of record: 7,572, 4,434 and 26, and 64 and
57 percent with the forms joined. The rescoring gives F-26 in its `fwed` and `otsu` row.

**Decided.** Nothing in the method changes. No run with other prompts now (#112).

**Surprised by.** `signal` reaches 3 of the 5 consensus cases, more than any pair before. It flags 22 of the 49, and a random
22 would do as well with probability 0.40. A count of hits means little without the number of works flagged beside it.

**Next.** Items V and W go to Prof. Volkovich together. Then the poster and the video.

---

## 2026-12-30 — #115 after its approval: `main` merged in, and the book's 7.6

**Goal.** Bring the branch of #115 up to `main` (#113, #114), and make the correction its approval asked for.

**Done.**
- `main` merged in. Only this file conflicted, and every entry is kept, newest first.
- `docs/book/PHASE_B_BOOK.md`, 7.6: King Henry V's label at 800 words rests on two single chunks, its French scene and its
  last 13 words, and not on the scene alone.
- `docs/RESULTS.md` F-28, item 3: at `P` = 400 eight texts end in fewer than 100 words, counted again with `chunk_text`.

**Decided.** Q3 and agenda item V go to Prof. Volkovich without a recommendation, as the review suggests.

**Next.** The finding on the share of newer word forms (#112).

---

## 2026-12-30 — #114 after its review: `main` merged in, and 0.55 in the book's 7.3

**Goal.** Bring the branch of #114 up to `main` (#111), and make the correction its review asked for.

**Done.**
- `main` merged in. This file conflicted, and every entry is kept, newest first. The other documents merged without one.
- `docs/book/PHASE_B_BOOK.md`, 7.3: King Henry VIII's p-value by scene is 0.55 and not 0.56, and the sentence cites run
  `20261228T0947-9582b457-s20260731-aggregates`.
- `docs/RESULTS.md`, the update under F-21, and `docs/designs/aggregates-and-scenes.md`, section 6: where the 0.56 came
  from.

**Verified.** `scenes.csv` of that run gives 0.5545 for King Henry VIII. `MMLSA_ALLOW_LIVE=0 pytest` after the merge:
1,117 passed, 4 skipped. `ruff check .`, `ruff format --check .` and `mypy src` clean. Not checked: the page count
of the book, whose sentence is longer by the run id.

**Decided.** Nothing new.

**Surprised by.** The published 0.56 was one number rounded twice. The first script computed the same 0.5545, printed
it as 0.555, and that was then rounded to 0.56 (Eliran, in the review of #114). A value that goes into a document is
rounded once, from the full number.

**Next.** #113 goes in first, then `main` into this branch once more: this file will conflict again.

---

## 2026-12-28 — The labels under the length-weighted mean (#112, Q3)

**Goal.** Record as a finding that a last chunk of a few words can decide a label, and update Q3, as agreed in #112.

**Done.**
- `docs/RESULTS.md` F-28 and a row under the threats to validity; `docs/OPEN_QUESTIONS.md` Q3, with both sides;
  `docs/MEETINGS.md`, agenda item V; `docs/STATUS.md`, next actions.
- `tests/integration/test_length_weighted_labels.py`: recomputes the labels of three runs under both means, and the run
  from which each list settles, from the committed files.
- Section 7.13 of the notebook: a cell with the labels under both means, from the committed scores.

**Verified.** The four new tests pass. The length-weighted scores recomputed from `deltas/` and the corpus agree with the
column of `scores.csv` within 1e-7 in all three runs. No model call.

**Decided.** The score does not change: Q3 needs the supervisors. F-28 gives no recommendation between the two means.

**Surprised by.** #112 gave the table of the twenty runs and of the run of record only. In the ten runs at 800 words the
weighted mean adds three creations, and King Henry V stays. Its list settles at the eighteenth run and not at the seventh,
so the change is less clean than #112 makes it look.

**Next.** Ask Prof. Volkovich item V.

---

## 2026-12-28 — #111 after its approval: three corrections to the record of 27 December

**Goal.** Make the three corrections Miron's approval of #111 asked for before the merge.

**Done.**
- `docs/MEETINGS.md`, 2026-12-27, item 2: the point on three works is marked as not firm. The entry below reads as if
  he certainly said it; Eliran is not certain that he noted it correctly. Item 2 of meeting 3 names the entry it points to.
- `docs/DECISIONS.md` I52: its source now says that he confirmed on 2026-12-27 that he meant the short works only.
- `docs/STATUS.md`, next actions: the question to him is whether he named three works, and which.

**Verified.** Documents only: no code, no number of a run, no model call.

**Next.** #112: a pull request with the length-weighted labels as a finding and the update of Q3.

---

## 2026-12-28 — `experiment aggregates`: the five aggregates and the check by scene, as a command (#85)

**Goal.** Give the two analyses of #85 a command and run ids, so that the book no longer quotes scripts that are
outside the repository.

**Done.**
- `src/mmlsa/experiments/aggregates.py` and `scenes.py`; `experiment aggregates` in `cli.py`; `experiment.aggregates`
  in `config.py` and `configs/default.yaml`; `data/scene_attribution.yaml`. Design:
  `docs/designs/aggregates-and-scenes.md`. Decision: I54.
- Two runs, committed: `20261228T0947-9582b457-s20260731-aggregates` on the run of record, and
  `20261228T0947-d090e8ae-s20260731-aggregates` on the ten runs at 800 words.
- `docs/RESULTS.md`, an update under F-21: the check by scene with its run ids. Until now it was in the book and in
  #85 only. Q26, `docs/EXPERIMENTS.md`, `docs/TRACEABILITY.md` and `docs/STATUS.md` name the command.

**Verified.** `MMLSA_ALLOW_LIVE=0 pytest`: 1,117 passed, 4 skipped; 55 of them are new. `ruff check .`,
`ruff format --check .` and `mypy src` clean. Three tests run the command on the committed files of the two
baselines and compare the output with #85: the table of five aggregates, the ranks of the five consensus cases, and
the table by scene at 400 and at 800 words with its shift check.

**Decided.** I54. A quantile aggregate is named from its level (`q75`) and a level must be a whole percent, so a
changed level is never reported under another level's name. A play that the corpus does not hold, or that the run wrote out more than once, is left out of
the check by scene with a sentence in the summary, and the command goes on.

**Surprised by.** The check by scene came out to the digit from the rule as F-15 words it, without the script that
first made it: the rule is complete as written. One digit did not come out: King Henry VIII's p-value at 400 words is
0.5545 by `scipy`'s default and was published as 0.56. The exact method gives 0.5577, but it misses two of the other
three published p-values, so the default stays; which of the two gave that one number is not known. The mini fixtures
print the act on a line of its own, which neither of the two plays does; a reader of headings that knew only
`ACT I. SCENE 1.` would have put every scene of such an edition under act 0. And twelve of the 49 texts print
`Actus Primus. Scoena Prima.`, which is no heading here: a division for one of them is refused by name.

**Next.** The book, 7.3: "(p = 0.56)" is 0.55, and the sentence can cite the run. #111 holds the book.

---

## 2026-12-28 — `gmm_2`: equal scores, and the order of its component weights (#71, #72)

**Goal.** Close the two small issues on the Gaussian-mixture threshold.

**Done.**
- `src/mmlsa/pipeline/classify.py`, `gmm_2`: when all the scores are equal it returns their common value and fits
  nothing, as `otsu_exact` and `kmedoids_2` do, so no score is above `tau` (#71). Its diagnostics then hold
  `equal_scores` and no components.
- The same function lists `component_weights` in the order of `component_means` (#72). `tau` does not change.
- `tests/unit/test_otsu.py`: a test for each, written first and seen to fail.

**Verified.** `MMLSA_ALLOW_LIVE=0 pytest`: 1,065 passed, 4 skipped. `ruff check .`, `ruff format --check .` and
`mypy src` clean. On the scores of the run of record (`20261216T1757-ff6f0132-s20260731-full`, seed 20260731) the
means are 0.0300 and 0.0687 and the weights 0.812 and 0.188, where they were 0.188 and 0.812; `tau` is 0.0503 before
and after, with the same nine above it.

**Decided.** Equal scores give their common value and not a `ThresholdError`: the comparison of distances (M16) runs
`gmm` beside `otsu` and `kmedoids` on the same scores, and those two return the common value.

**Surprised by.** The cause of #71 is in the fit and not in the grid. With one distinct value scikit-learn leaves the
second component with no score and reports its mean as 0, so the split was drawn between 0 and the common value, and
`tau` came out near half of it. Scores equal at 0 gave the right answer by accident. A second case stays as it was:
48 scores at 0.05 and one that is up to 3e-15 above still get a `tau` below all 49, because the fit cannot tell values
this close apart; from 4e-15 up only the higher score is above `tau`. No run has such scores.

**Next.** Nothing from these two issues.

---

## 2026-12-27 — Prof. Volkovich's answers on the results

**Goal.** Record what he said on 27 December, and give the book the explanation of co-written plays he suggested.

**Done.**
- `docs/MEETINGS.md`: a new entry, and item 2 of meeting 3 now rests on his answer: only the short works are repeated.
- `docs/book/PHASE_B_BOOK.md` 7.3: a paragraph on what the label means for a co-written play.
- `docs/OPEN_QUESTIONS.md` Q26 (b) answered; `docs/STATUS.md`, next actions.

**Verified.** 1,062 tests passed, 4 skipped; `ruff` and `mypy` clean. The body of the book is still 18 pages of the 20
allowed. Documents only: no code, no number of a run, no model call.

**Decided.** The book does not give averaging as the whole reason. #85 and F-07 show that the co-author's chunks hardly
stand out before the mean is taken. Success metric 3 stays failed.

**Next.** Ask him which three works should not be suspicious.

---

## 2026-12-25 — What meeting 3 said about repeating a text, and the book after #108

**Goal.** Correct the record of meeting 3 on repeated texts (#84), and bring two lines of the book up to the
table of #108.

**Done.**
- `docs/MEETINGS.md` (meeting 3, item 2), `docs/DECISIONS.md` I52, `docs/RESULTS.md` F-24 and the book, 4.4 and
  6.10: Prof. Volkovich asked to repeat a text only when it has too few chunks. They said before that he set no
  condition and that repeating only the short texts was our reading.
- `docs/book/PHASE_B_BOOK.md` 7.4: six of the nine are suspicious under all 25 pairs, not five. 7.6: the distance
  that reads every token now leaves printed numbers out.
- `docs/STATUS.md`, next actions: #103 is merged and off the list, and what to show and ask on Sunday is on it.

**Verified.** From `comparison.csv` of `20261224T1235-da895363-s20260731-metrics`: six of the nine under 25 pairs,
three under 24, at most 2 consensus cases, and no separability more than 0.0014 above FWED's. 1,062 tests passed, 4
skipped; `ruff` and `mypy` clean. The body of the book is still 18 pages.

**Decided.** The condition is from Eliran's memory of the meeting, and the notes in #84 do not have it;
`docs/MEETINGS.md` says so. No run changes: the runs at 800 words repeated only the seven works with fewer
than 20 chunks. The number 20 is the team's.

**Next.** On Sunday, ask Prof. Volkovich whether 20 chunks is a good minimum.

---

## 2026-12-25 — #108 after its review: `main` merged in, and three places brought up to the new table

**Goal.** Bring the branch of #108 up to `main` (#103, #110) and make the three corrections its review asked for.

**Done.**
- `main` merged in twice, after #110 and again after #105 and #106, which were merged meanwhile. This file
  conflicted both times, and every entry is kept, newest first. The next-actions list of `docs/STATUS.md`
  conflicted the second time: it is `main`'s list, with #107 in place of the `signal` item, which this branch finishes.
- `docs/RESULTS.md`, F-25, "What it means": since the update two distances are ahead of FWED, `fw_freq_manhattan`
  by 0.0014 and `combined` by 0.0010, and six works are flagged under every pair, not five.
- `docs/designs/M16-distance-and-classifier-comparison.md`, section 3: `signal` leaves out a token that is only
  digits before the windows are cut.
- `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb`, section 7.14: it reads run
  `20261224T1235-da895363-s20260731-metrics`, and points 1, 3 and 4 under the table have the new numbers.

**Verified.** From `comparison.csv` of that run: separability 0.7419, 0.7415 and 0.7405; `fw_freq_manhattan` and
`combined` with Otsu give the nine of F-21; six of the nine are suspicious under all 25 pairs and three under 24.
The code cell of 7.14, run as it is against the committed files, shows that table. `MMLSA_ALLOW_LIVE=0 pytest`:
1,062 passed, 4 skipped, after the second merge. `ruff check .`, `ruff format --check .` and `mypy src` clean.

**Decided.** Nothing new.

**Surprised by.** The update block of F-25 gave the new numbers, and the paragraph that draws the conclusion, two
paragraphs below it, still spoke of "the one distance" ahead and of five works. A finding that gets an update block
needs its closing paragraph read again.

**Next.** The book, once this is merged: "five of the nine" becomes six in 7.4, and the line on printed line
numbers in 7.6 changes (#105).

---

## 2026-12-25 — A recorded check names the verdict it is expected to give (#46)

**Done.** `recording.yaml` takes `expected_verdict`, `pass` unless it says `fail`, and `pytest tests/validation` checks that the
replay gives it again. So the two checks that fail can be recorded, and a green test says the replay agrees, not that
the check passed; the printed line says which. `docs/RUNBOOK.md`. One sentence in F-07 on King Henry VI Part 1.

**Verified.** 1,062 tests, 0 failures, 4 skipped; `mypy` and `ruff` clean. The two checks replayed through
`tests/validation` from the saved answers, with no call and no key: held-out 6 of 8 and mixture 0 of 3, and the tests
pass with `expected_verdict: fail`; held-out marked `pass` fails and names both verdicts. With #105 merged in, the
body of the book is 18 pages, under the 20 allowed.

**Next.** The bundles themselves: each needs the answers of the baseline, about 8,200 files, so where they are kept is
still to be decided (#46).

---

## 2026-12-25 — The book after Miron's review (#104)

**Done.** `docs/book/PHASE_B_BOOK.md`: old spelling is told in the order it happened, expected from the files (Q27) and
measured afterwards (#101); King Henry V's label is said to rest on one scene; 6.10 marks I52 as our reading. The
guide's table says five borderline, not three. `docs/book/figures/draw.py` draws both figures. The 20 runs'
directory has a `CHANGES.md`.

**Verified.** The script gives the committed figures pixel for pixel. The body is 17 pages. 1,061 tests, 0 failures, 4
skipped; `mypy` and `ruff` clean.

**Next.** After #108: section 7.4, and the line numbers in 7.6.

---

## 2026-12-24 — The last two validation checks: mixture and held-out, both fail (#46)

**Goal.** Measure the two checks that waited for clean texts (#69), and say what they change.

**Done.**
- Four live runs against the run of record, $2.48: the mixture as specified, the same with passages of 4,000 and 8,000
  words, and the eight held-out texts. `docs/RESULTS.md` F-07 and F-27. Their small files are committed; the calls and
  rewrites stay with the saved answers.
- The conclusion "separates whole works by other hands" is now "ranks most whole works by other hands high, not all", in
  the book, `README.md` and section 7.12 of the notebook. Section 7.15 of the notebook shows both checks.

**Verified.** Both predictions were written on #46 before the first call. The held-out scores were recomputed from the saved
deltas and agree.

**Decided.** The verdicts are those of the rules fixed on 4 December (I46). The larger passages are reported beside them.

**Surprised by.** The Spanish Tragedy is flagged only because its file is in old spelling. And one rewrite put back lines of
Sonnet 29 that its chunk did not hold: the model knows them by heart.

**Next.** A rule for recording a check that fails, so that `pytest tests/validation` can replay it (#46).

---

## 2026-12-24 — The book at 17 pages, and the results in the README (#104)

**Goal.** Bring the book under the 20 pages the course allows, with the results up to the 20 runs.

**Done.**
- `docs/book/PHASE_B_BOOK.md`: chapters 4 to 7 and 9 rewritten, 11,797 words to 8,881. Chapter 7 holds the run of
  record, the experiments on it, the 20 runs at 800 words (F-26), what raises a score without being style, and the
  conclusions. Chapter 6 gives each decision as problem, decision and reason.
- `docs/book/figures/`: every creation's score in both runs, and how the list settles as runs are added.
- `README.md`: the "Results" part, which was a placeholder.
- `docs/STATUS.md`: next actions.
- The 20 runs published as the release `runs-800-words-2026-12-24`; `docs/REPRODUCIBILITY_GUIDE.md`, `README.md`, F-26 and
  section 7.13 of the notebook point to it.

**Verified.** The release's archive, unpacked into a fresh clone at `8a25ed8` with no key, prints `REPRODUCED byte for
byte`; downloaded again without signing in, it has the same SHA-256. The body is 17 pages at A4, Times New Roman 12, line spacing 1.15, margins 2.54 cm, references not
counted. The final count depends on the Word file. Both figures opened at full size.

**Decided.** The run of record stays the main result of the book and the 20 runs stand beside it, until the
supervisors choose.

**Next.** The AI tools chapter, the links, and the held-out and mixture checks (#69).

---

## 2026-12-24 — Part 7 of the notebook gets through in Colab (#109)

**Goal.** Run all in Colab on Sunday 2026-12-27 without a cell that stops it.

**Done.**
- `src/mmlsa/pipeline/score.py`: the length-weighted mean is added from left to right, not with `sum()`, which
  rounds in another way since Python 3.12.
- Notebook, Part 7: on Python 3.12 and later the replay runs the newest code, not the run's own commit. If a
  file still differs, the cell says so and the rest of the part is shown.
- `docs/RESULTS.md` F-19 and `docs/REPRODUCIBILITY_GUIDE.md` 4.2 say what holds on which version.

**Verified.** Under its own code on Python 3.13.5 the run of record gives `scores.csv DIFFERENT`, as in Colab. With
the fix it is `REPRODUCED byte for byte` on 3.11.15 and 3.13.5, and so are the 20 runs of F-26 on 3.13.5. The new test
fails before the change on 3.13 and passes after it. Every test file: 1,062 tests, 0 failures, 4 skipped; `mypy` and `ruff` clean. The
whole notebook on both versions, no key, live calls off: no cell fails. The same in Colab itself, Python 3.13.18, run there
from the branch without the Drive step: 39 code cells, no error, `REPRODUCED byte for byte`.

**Decided.** Nothing about the method. No label, score or threshold changes.

**Surprised by.** CI ran on Python 3.13 all along and was green: no test compared a run made on one version with a
replay on another.

**Next.** What the book says about "byte for byte" follows in #105.

---

## 2026-12-24 (later) — `signal` leaves printed numbers out, and Q27 gets its numbers

**Goal.** Two things agreed on GitHub today: `signal` should not count a printed line number (#84), and
the spelling check of #101 belongs in Q27, where the question was already open.

**Done.** `src/mmlsa/distance/signal.py`: a token that is only digits is left out before the windows are
cut; `experiment.metrics.signal_skip_numbers` (`src/mmlsa/config.py`, `configs/default.yaml`), on by
default, passed by `experiments/metrics.py`. Tests in `tests/unit/test_distances.py` and
`tests/unit/test_config.py`. `runs/20261224T1235-da895363-s20260731-metrics/`, six files as written. `docs/RESULTS.md`: the update in
F-25. `docs/OPEN_QUESTIONS.md` Q27 and agenda item S of `docs/MEETINGS.md`: the measured effect of old
spelling. `docs/DECISIONS.md` I51 and the design name the option. `docs/STATUS.md`.

**Verified.** The new tests failed before the change and pass after it. `python -m mmlsa experiment
metrics --config configs/full.yaml --baseline 20261216T1757-ff6f0132-s20260731-full` on `2eb9154` with a
clean tree; with `--set experiment.metrics.signal_skip_numbers=false` its `scores.csv` and
`comparison.csv` are byte for byte those of the run committed for F-25. `MMLSA_ALLOW_LIVE=0 pytest`,
`ruff check`, `ruff format --check` and `mypy src` pass.

**Decided.** A configuration key and not a silent change of the definition, so that the first table of
F-25 can still be produced. The book and section 7.14 of the notebook are not touched here: both are
being changed in #105 and #103.

**Surprised by.** The spelling check of #101 was presented as new, and it was not: Q27 had the question
since 2026-12-15, with the team's answer. What was missing was the number, and nobody looked for the
question before computing it. The printed line numbers, by contrast, are in no document before
2026-12-23.

**Next.** #107, the rescoring without speaker labels and stage directions.

---

## 2026-12-24 — Twenty runs at 800 words, and their place in the notebook (#84)

**Goal.** Extend the ten runs of F-24 toward the 30 Prof. Volkovich named, and see whether the list still moves.

**Done.**
- Run `20261224T0913-0686a34e-s20260731-full`, `P` = 800, `M` = 20: 30,113 calls, none failed, $74.70 for all
  20. `docs/RESULTS.md` F-26; its small artifacts and report are committed. The committed configuration has the
  cache folder as `cache`; the run was started with the folder's full path on our computer.
- Every score again with old spelling read as modern, beside the measured one (#101).
- `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb`, section 7.13: the 20 runs, with a picture of how the list
  settles in place of the table.
- `src/mmlsa/reporting/plots.py`: with more than eight runs the run chart draws every run with the same dot. It
  had eight shapes, so with 20 runs one shape stood for up to three of them.

**Verified.** Every test file: 1,061 tests, 0 failures, 4 skipped; `mypy` and `ruff` clean. Runs 1 to 10 give
F-24's scores to the last digit. The whole notebook, on Windows, no key, live calls off: no cell fails, and Part 7
ends with `REPRODUCED byte for byte`. The run chart of the run of record is byte for byte what the old code
draws. Not run in Colab itself.

**Decided.** Nothing about the method. F-21 stays the run of record until the supervisors choose.

**Surprised by.** A Lover's Complaint is above `tau` in exactly the five runs where the model moved text in one and the
same chunk, and in no other. And Areopagitica, by Milton, scores lower than all 49.

**Next.** Show it on Sunday 2026-12-27. Runs 21 to 30, about $38, once it is clear who pays.

---

## 2026-12-24 — The runs at 800 words in the Colab notebook (#100)

**Goal.** Show F-24 from the notebook on Sunday 2026-12-27, not from a file.

**Done.** `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb`: section 7.13 reads the run's committed files and
shows the suspicious creations beside the run of record's labels, the chart of all 49, how the list settles
as runs are added, success metrics 1 and 3, and the foreign texts. The run's id is one constant and the number
of runs is read from the files, so a longer run needs one line and the closing text. Section 7.14 shows
Miron's comparison of distances and classifiers (F-25) the same way.

**Verified.** The whole notebook run from the first cell to the last, on Windows, with no key and live calls
switched off: no cell fails, Part 7 ends with `REPRODUCED byte for byte`, and the numbers of 7.13 are those of
F-24. Not run in Colab itself.

**Decided.** Nothing.

**Surprised by.** King Henry VI Part 1, near `tau` in F-24, is there by its old spelling (#101); the section says so.

**Next.** Open it once in Colab before Sunday.

---

## 2026-12-24 — Twenty more foreign texts, so that `M` can reach 30 (#97)

**Goal.** Prof. Volkovich asked for 30 runs (#84). The pool held nine foreign texts, enough for ten.

**Done.**
- `data/corpus_sources.yaml`, `data/_raw/`, `data/noise_pool/`, `data/manifest.json`: 20 works, 17 plays
  and 3 prose works, each cut to the work itself. None by Fletcher, Middleton or Marlowe.
- `src/mmlsa/pipeline/noise.py`, `corpus/loader.py`, `pipeline/orchestrator.py`: a text declared
  `added_later` is injected only after the earlier ones are used up (`docs/DECISIONS.md` I53).

**Verified.** Every test file: 1,057 tests, 0 failures, 4 skipped; `mypy` and `ruff` clean. The first nine
texts are unchanged byte for byte. `run --dry-run` at `P` = 800, `min_chunks` = 20 and `M` = 30, reading
the cache of the ten runs: 45,161 calls, 15,071 of them already saved, 30,090 new. 15,071 is exactly what
the dry run gave for `M` = 10, so every recorded answer still holds.

**Decided.** I53. After review: the order rule is not written into `docs/SPEC.md`, which the supervisors
approve; it is listed in `docs/RESULTS.md` under deviations, with their approval open.

**Surprised by.** Started at its first act, The White Devil lost that whole act, 3,615 words: with no cast
list in front, the front-matter rule took the first "ACT I" for a contents entry, because "ACT II" begins
with the same characters. It now starts at its cast list, which the rule for cast lists removes. Each of the
17 plays was then checked to have all five acts.

**Next.** Runs 11 to 20 are being made on 2026-12-24. Runs 21 to 30, about $38, once it is clear who pays.

---

## 2026-12-24 — M16: the comparison of record and its finding

**Goal.** Commit the distance and classifier comparison made on the run of record and write its finding
(#59; next action 3 of `docs/STATUS.md`).

**Done.** `runs/20261224T0736-ab79ccb1-s20260731-metrics/`, six files as the command wrote them.
`docs/RESULTS.md` F-25. `docs/PLAN.md`: M16 ticked. `docs/STATUS.md`: the M16 row and next action 3.
`docs/book/PHASE_B_BOOK.md`: the E7 and M16 rows, the scikit-learn row and one paragraph in section 7.

**Verified.** `python -m mmlsa experiment metrics --config configs/full.yaml --baseline
20261216T1757-ff6f0132-s20260731-full` on `2239ae3` with a clean tree: `scores.csv` and
`comparison.csv` are byte for byte those of the comparison of 2026-12-23 made at `24b71aa`, and the
`fwed` and `otsu` row is F-21's. `MMLSA_ALLOW_LIVE=0 pytest`, `ruff check`, `ruff format --check` and
`mypy src` pass.

**Decided.** The comparison was run again from a checkout of `main` and that directory is the one
committed. The directory of 2026-12-23 held the absolute path of the machine it ran on in its
configuration snapshot, and a new run needs no edit to a finished run's files (R9). The finding is
F-25: F-24 is taken by the ten runs at 800 words (#96).

**Surprised by.** `signal` put The Comedy of Errors first of the 49. The cause is the edition and not
the play: its file prints line numbers, a rewrite drops them, and `signal` counts every token. A
distance that reads all tokens picks up whatever an edition prints and a rewrite leaves out; the three
distances that read function words only are untouched. They have a caveat of their own, found the same
day: the winner's second consensus case is King Henry VI Part 1, and it is there by its old spelling,
which a rewrite modernises (#101).

**Next.** Decide in #84 whether `signal` leaves numbers out or the two files lose their line numbers.

---

## 2026-12-23 — Meeting 3's runs: chunks of 800 words, ten runs

**Goal.** Run what Prof. Volkovich asked for at meeting 3 in time for Sunday 2026-12-27 (#84): longer chunks
and more runs, on all 49 creations.

**Done.**
- `chunking.min_chunks` (#90, I52): only the works left with fewer than 20 chunks are written out several
  times, seven of the 49.
- The runs: 3 first, then the extension to 10 from the same cache.
  `20261223T2019-1b9c7c3b-s20260731-full`, 15,085 calls, none failed, $36.79. F-24; its small artifacts and
  report are committed.
- #94 opened: rewrites that move a passage. The labels without those chunks are in F-24, beside the result.
- Merged after Miron's approvals: #60, #74, #75, #77, #79, #81, #83, #90, #92 and #93; Miron merged #61, #87
  and #88. #95 (issue #89) is open for review.

**Verified.** `report --run-id 20261223T2019-1b9c7c3b-s20260731-full` gives the verdicts of F-24. The first
three runs are the same in both run directories, answered from the cache. The full suite, `ruff` and `mypy`
pass on this branch.

**Decided.** The run of record stays F-21 (`P` 400, `M` 3) unless he decides otherwise. No chunk is left out of
the result after its score was seen. The runs started before #90 was reviewed, because of Sunday; Miron
accepted the minimum of 20 the same evening.

**Surprised by.** The labels at the edge depend on the number of runs more than expected: two of the three
creations that joined after 3 runs left again by the tenth. And writing a short text out several times has a
cost of its own: the model moves text at the seams.

**Next.** Show him F-24 on Sunday, and ask whether 10 runs are enough and whether every text should be written
out several times.

---

## 2026-12-19 (later) — Part 7 of the notebook shows the experiments on the run

**Goal.** Part 7 showed the run of record and nothing measured on it afterwards: success metric 2, the
noise check, the Stage 2 sweep and the calibration check were in `runs/` and in `docs/RESULTS.md`
only, so a reader of the notebook saw part of the results (#80).

**Done.** `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb`: sections 7.8 to 7.11, one per experiment,
each a short explanation and a cell that reads the committed directory (`control.json` and
`pairs.csv`; `noise.json`, `noise.csv` and both variants' `scores.csv`; `sensitivity.json` and
`p_sweep.csv`; `calibration.json` and `calibration.csv`) and prints the verdict and its numbers. The
summary became 7.12 and names the four. A version of the repository without the directories prints
that they are missing and goes on. `docs/REPRODUCIBILITY_GUIDE.md` and the book's section 3.7 say
these sections are a display of committed results, not a reproduction.

**Verified.** The four new cells run against the committed directories and print: control pass,
0.0292 against 0.0750, p 6.27e-15, Mode A lower in 191 of 300 passages; noise pass, 0 of 34 clear
creations moved, the three that moved all borderline, median SD 0.0111 against 0.0019; sweep pass,
0 of 3 judged plays moved across `P` = 200 to 600, the first 3 of 5 runs agree with all 5; calibration
pass, 99 of 100, 97 with the same delta all five times. Pointed at a folder without them, each cell
prints the missing directory. `MMLSA_ALLOW_LIVE=0 pytest -q` passes; `ruff check .` and
`ruff format --check .` are clean.

**Decided.** The sections read `REPO_DIR / "runs"`, not the archive: the archive holds the run of
record alone. In Colab, Part 1 checks out `main`, so they show results once #60 is merged.

**Surprised by.** `ruff format` on the notebook reorders the keys of every code cell, which turned a
230-line change into a 415-line one; the cells were written already formatted instead. And
`calibration.json` records its `run_dir` as an absolute path on the machine that made it.

**Next.** Miron reviews #60, #77, #79 and this PR, in that order.

---

## 2026-12-19 — Readable figures for the report, the notebook and the book

**Goal.** The three run figures could not be read: in `sorted_scatter.png` only the ten highest
creations were named, by `creation_id`, and the names at the top overlapped; `run_variance.png` had 49
ids rotated in 6-point type; the histogram's title was "separability 0.74, gap 0.34 sd". They go to the
supervisors in the report, in Part 7 of the notebook and in the book (#78).

**Done.**
- `src/mmlsa/reporting/plots.py`: the score figure and the per-run figure have one row per creation,
  named by its title, highest score first; the figure's height grows with the number of creations, so
  names cannot overlap. `tau` is drawn and labelled, the borderline band shaded, suspicious and
  authentic in two colours with counts in the legend; the per-run figure gives each run its own marker
  shape. The histogram's bins are laid so that `tau` falls on a bin edge, each side in its colour, and
  the bimodality check is written out in words under the plot. `draw_figures` draws all three from the
  `scores.csv` table; `run_figures` redraws them for a finished run from its `scores.csv`,
  `threshold.json` and the borderline band in its `config.snapshot.yaml`.
- `src/mmlsa/pipeline/orchestrator.py`: a run draws its figures with `draw_figures`.
- `src/mmlsa/reporting/report.py`: the report redraws the figures into `reports/<run_id>/figures/`
  instead of copying the run's, marks the consensus cases as diamonds, and adds the per-run figure
  and a caption to each.
- `notebooks/...ipynb` Part 7: the three figures come from `run_figures`, the same as the report's;
  the chart the notebook drew with its own code is gone.
- `reports/20261216T1757-ff6f0132-s20260731-full/`: regenerated with the same two `--include` runs;
  only `report.md` and the three figures changed.
- `docs/book/PHASE_B_BOOK.md`, `docs/REPRODUCIBILITY_GUIDE.md`: the figure's path and a sentence that
  the figures are redrawn, so the tables are what to compare.

**Verified.** `MMLSA_ALLOW_LIVE=0 pytest -q` passes, with four new tests in
`tests/unit/test_reporting.py` (one named row per creation in score order; unscored creations left
out; the figure grows with the number of creations; a finished run is redrawn without touching its
directory). `ruff check`, `ruff format --check` and `mypy src` are clean. The three figures of the run
of record were opened and read.

**Decided.** The run directory stays as it is (R9): the run of record keeps its old figures in
`runs/`, and the readable ones are in `reports/`. Reproduction compares only `scores.csv` and
`threshold.json`, so it is unaffected.

**Surprised by.** The per-run figure shows something the old one hid: run 2's score is the highest of
the three for 47 of the 49 creations. Run 2 injected The Fatal Dowry, and F-08 found that a foreign
text in a run's profile moves every score up; the figure makes that visible at a glance.

**Next.** Miron reviews #78 after #60 and #77.

---

## 2026-12-17 — Appendix 1 filled in, the run of record published, and two small fixes

**Goal.** Move on without spending, while Miron reviews #60: give Appendix 1 the run of record's real
values, and fix the small issues that are ours.

**Done.**
- `docs/REPRODUCIBILITY_GUIDE.md`: a table of the run of record (id, commit `b5defab`, Python, model,
  calls, result, archive size and SHA-256); the commands of sections 2, 4 and 5 now use the real id,
  commit and model; section 5 gives the exact commands and request rate the run was made with; section 7
  describes Part 7 of the notebook; section 8 maps every book result to its command, run id and finding.
  `docs/STATUS.md` next actions updated.
- The run of record published, as `docs/RUNBOOK.md` "Publishing a run" asks: GitHub release
  `run-of-record-2026-12-16`, a tag at `b5defab`, with the archive and its `.sha256`. Its link went into
  Appendix 1, F-19, `README.md` and `docs/STATUS.md`. Before publishing, every file in the archive was
  scanned for an API key and for local paths: none.
- #73 (a report in the checkout marked later runs dirty): `reports` joins `NON_CODE_PATHSPECS`, with two
  tests and I36 updated. PR #74, branch `eliran/73-reports-not-dirty`.
- #70 (`corpus fetch --only` emptied the other sets): the sets not fetched keep their entries from the
  existing manifest; two tests on the mini corpus. PR #75, branch `eliran/70-fetch-only-manifest`.
- #72 left for Miron: it changes `gmm_2` like #71, which he took, so one PR avoids a conflict.

**Verified.** #75: the full suite passes (4 skipped), `ruff check`, `ruff format --check` and `mypy src`
clean; its two new tests fail on `main`. #74: `tests/unit/test_code_version.py` passes and the gates are
clean. Every value added to the guide was read from the run's `manifest.json`, `code_version.json`,
`config.snapshot.yaml`, the archive's `.sha256` file or `docs/RESULTS.md`. The release: both files
downloaded with `curl` and no credentials; the archive is 48,949,581 bytes and its SHA-256 is
`d568d8ca…eb7da`, the archive F-19 replayed; `git ls-remote` shows the tag at `b5defab1`.

**Decided.** The guide writes the run id out in every command rather than keep `<RUN_ID>`: an examiner
copies commands, and the id will not change.

**Surprised by.** The guide's section 8 named `configs/control.yaml` for the control experiment; the
control of record ran on `configs/full.yaml`, the run of record's own configuration.

**Next.** Let Part 7 of the notebook fetch the archive from the release when the account's Drive has
none, so an examiner can run it with nothing set up; then #61 and #69 as Miron finishes them.

---

## 2026-12-16 — The noise check, from the run of record without noise

**Goal.** Run the no-added-noise variant of the run of record, after the team's OK on its dry-run cost
(5,344 new calls, about $7.40), and record the noise check of M14 from it.

**Done.**
- The variant: `20261216T1943-8a6766d3-s20260731-full`, `--set noise.enabled=false`, from the same clean
  checkout of `b5defab` as the run of record, with the generated `reports/` folder moved out first so the
  run records `dirty: false` (#73). 8,060 calls, 2,712 from the cache, 5,348 live, none failed, $6.87.
- The check: `experiment noise`, run `20261216T2008-167df6c8-s20260731-noise`, no model calls. F-08
  written; F-17 given a dated note; the summary table, the book (Sections 7.5, 7.6, 7.8 and 9), Q28,
  agenda item U, `docs/STATUS.md` and `docs/PLAN.md` (M14) brought up to it.
- Both directories' small files committed with `git add -f`; the check's `noise.json` holds a relative
  `run_dir`, as its `CHANGES.md` says.

**Verified.** The check printed `verdict pass: Authentic labels are stable under noise injection.` and
`0 of 34 non-borderline creations changed label (15 borderline left out)`. The ledger's live rows sum to
7,446,483 input and 3,337,601 output tokens.

**Decided.** The variant is compared as the specification states (borderline creations of either run
left out). The three creations that turn suspicious without noise are reported by name beside the
verdict, since all three were borderline in the run of record.

**Surprised by.** The runs without noise are not copies, as F-17 led us to expect. Runs 2 and 3 sent
identical rewrite prompts eleven minutes apart and got identical answers for 85.7 percent of chunks; and
extraction bin 15, an identical prompt, got a different answer at 19:44 than at 17:57, so run 1 (from the
cache) has a different profile from runs 2 and 3. Even so, the spread between runs falls to a sixth of
what it is with noise, which settles the explanation offered in Q28.

**Next.** Fill in Appendix 1 with the run of record's id, archive checksum and expected output, and ask
the team before publishing the archive as a GitHub release.

---

## 2026-12-16 — The run of record repeated on the corrected corpus, and the first experiments on it

**Goal.** Merge the approved fixes, repeat the run of record on the corrected corpus, and run the
control experiment, the calibration check and the Stage 2 sweep on it, each after the team's OK on its
cost.

**Done.**
- Merged to `main` after Miron's approvals, CI green each time: #67 (the model of record as the Gemini
  default), #68 (the replay's header), #57 (the supplied corpus), then #63 (noise texts) and #66 (I50,
  refusals) retargeted to `main`. `main` is `b5defab`. #60 retargeted to `main`.
- The run of record, repeated: `20261216T1757-ff6f0132-s20260731-full`, 8,179 calls, none failed,
  $11.29, from a clean checkout of `b5defab` outside the synced folder. F-21; F-05 marked superseded. Its
  archive (48,949,581 bytes) reproduces byte for byte from a clean checkout with no key (F-19) and is on
  Drive; Part 7 of the notebook points at it.
- The control experiment, `20261216T1839-ff6f0132-s20260731-full`, $0.34: success metric 2 passes (F-06).
- The calibration check, `20261216T1841-ff6f0132-s20260731-calibration`, $0.49: passes (F-22).
- The Stage 2 sweep, `20261216T1848-c53f0f1b-s20260731-sensitivity`, $9.12: F-03, F-04, Q28, agenda U.
- The report regenerated with the control and calibration runs included; the book (abstract, 4.8, 7.6,
  7.7, 7.8, 9), `PLAN.md`, `STATUS.md`, Q9, Q26, Q27 and `MEETINGS.md` (items R, T, U) updated.
- Reviewed #61 (M16) merged locally with `main`; comment posted. Issues #72 (`gmm_2` weights out of
  order) and #73 (a generated report marks later runs dirty) opened.

**Verified.**
- `reproduce` from a clean `b5defab` checkout and the unpacked archive: `REPRODUCED byte for byte`.
- The run of record's `code_version.json`: `b5defab`, `dirty: false`.
- Quality gate on the branch: `MMLSA_ALLOW_LIVE=0 pytest -q` exit 0 (4 skipped), `ruff check .`,
  `ruff format --check .` and `mypy src` clean. `corpus verify`: 71 checks passed.
- Costs from the ledgers' live calls at F-13's prices, entered in the team's cost sheet.

**Decided.**
- The order of the paid experiments: the control experiment and the calibration check first, the sweep
  only after the main results were read, the no-noise variant after a dry run gives its price.
- The sweep was restarted with `--set llm.concurrency=8` after its first start ran at about 45 calls a
  minute: `configs/sensitivity.yaml` inherits `poc.yaml`'s concurrency of 1. The first start's 231
  answers were reused from the cache; its directory is abandoned, not committed.
- `M` stays 3 although the sweep's rule says raise it (Q28): the variation it measures is the profiles',
  not the model's.

**Surprised by.**
1. **The boundary got softer with cleaner texts.** The same nine creations are suspicious and the order
   barely moved (Spearman 0.949 against F-05), but Otsu's split no longer sits in a gap: the bimodality
   flag is raised and ten creations are borderline. The Gaussian mixture agrees on the nine.
2. **Calibration passes for a reason that limits what it says.** 90 of 100 chunks got the same text five
   times. The check cannot show that averaging `M` runs removes the model's randomness, because there is
   almost none; what varies between runs is the profile. The same fact makes the sweep's own rule for
   `M` misfire (87.5 percent of chunks above the bound).
3. **A generated report made every later run "dirty".** The dirty check counts untracked files outside
   `docs` and `tests`, and `report` writes CSV and PNG files under `reports/` (#73). Run a report from a
   different checkout than the runs, or fix #73 first.

**Next.** Mark #60 ready and ask Miron to review it. Then, if the team approves about $7.40, the no-noise
variant (`run --config configs/full.yaml --set noise.enabled=false`, 5,344 new calls by the dry run) and
the noise check against the run of record.

---

## 2026-12-15 (later) — Act on Miron's reviews: the corpus and the noise texts cleaned, the run to be repeated

**Goal.** Answer Miron's reviews of #57 and #60, and review his #51 and #61.

**Done.**
- #57: two new declared steps, `drop_lines` and `drop_blocks` (`src/mmlsa/corpus/loader.py`, recorded in
  the manifest), and their declarations in `data/corpus_sources.yaml`: the poems' by-lines, signatures
  and year lines, Arden of Feversham's 16 notes blocks (1,609 words), the Mucedorus cast list, the end
  of A Midsummer Night's Dream's cast list (`start_at`) and Antony and Cleopatra's 31 scene markers. A
  corpus test fails if a creation names its author. F-18 extended; Q27 (old spelling) and agenda item S.
- #63 (issue #62), stacked on #57: the declared steps now apply to a single Gutenberg download, and
  eight of the nine noise texts are cut to the work itself, 65,960 words in all. F-20.
- #60: back to draft. F-05 marked for repetition; `runs/<id>/CHANGES.md` notes the two rewritten
  paths of the snapshot; Q26 records Miron's layout check. Issues #64 (false refusals) and #65 (the
  replay's report header) opened.
- Reviews: #51 approved (Miron merged it); #61, the M16 design, answered on its three questions
  (`signal` normalised by the longer sequence, selection rule (a) with its caveat, Isolation Forest
  with `contamination="auto"`), and #59 answered to match.

**Verified.** On `eliran/56-supplied-corpus`: `corpus verify`, 71 checks passed; `MMLSA_ALLOW_LIVE=0
pytest -q`, all pass, 4 skipped; `ruff check`, `ruff format --check`, `mypy src` clean. The same on
`eliran/62-clean-noise-texts`. Corpus 1,056,432 words.

**Decided.**
- The run of record is repeated on the corrected corpus; the first run stays committed as the record
  of that run (F-05). The rerun uses repo-relative `cache` and `runs`, so its snapshot needs no edit
  and its archive holds no local path.
- The two old-spelling creations are kept as given, with a no-cost sensitivity check proposed (Q27).
- Arden's last chunk is now two words with no function word; it is kept (I6), and the corpus test
  counts degenerate last chunks apart from full ones.

**Surprised by.** The noise texts were worse than the 49: The Fatal Dowry was 59 percent an editor's
introduction, notes and glossary, and Satiro-Mastix half a German commentary, both naming the target
author. So run 2's foreign text, the highest delta of the 50, was measured mostly on an editor's prose.
And the paid run went ahead of the review that would have caught both; Miron asked that a run of record
wait for the review, and it will.

**Next.** Miron approves #57 and #63; decide #64; then the repeated run of record, after the OK on its
cost.

---

## 2026-12-15 — The run of record on the whole corpus, its report, and its replay in Colab

**Goal.** Meeting 2's third request (I49): results on all 49 creations. Run the run of record (M12),
record it, and make it something the supervisors can watch in Colab without paying for it again.

**Done.**
- The run of record, approved by the team at about $12: `20261215T1019-3e835e18-s20260731-full`, live,
  at `2f3fe70`, 10:19 to 11:23 UTC, 8,371 calls, $11.26. `report` wrote
  `reports/20261215T1019-3e835e18-s20260731-full/`; its small artifacts are committed under
  `runs/20261215T1019-3e835e18-s20260731-full/` with the two absolute paths in the configuration
  snapshot written as `cache` and `runs`.
- `release` packed it with the 8,306 answers it used (50 MB, kept in Drive, not in the repository), and
  `reproduce` replayed it from a clean checkout of its commit: M15's acceptance test.
- The notebook's new Part 7 unpacks that archive, checks it out at the run's commit, runs `reproduce`
  and `report`, and shows the threshold, all 49 scores, a chart of every creation, success metrics 1
  and 3, the noise texts, the agreement with the 2025 study and the apocrypha. The Drive check is
  Part 8. No other cell changed, so the notebook does not collide with #51.
- Recorded: F-05 and F-19, the status summary and the configuration of record in `RESULTS.md`; Q26 and
  agenda item R; M12 done and M15's acceptance in `PLAN.md`; `STATUS.md`.

**Verified.** The run's own report: stability pass, consensus fail 0 of 5, prior study 5/30/4/10.
`reproduce` from a clean checkout at `2f3fe70` with no key and `MMLSA_ALLOW_LIVE=0`: `scores.csv
identical`, `threshold.json identical`, `REPRODUCED byte for byte`, `code_differs: false`, 29 seconds.
Part 7 run on the first computer: the same, "0 new, 8306 from saved copies", and every number it
prints equal to F-05 (`tau` 0.0805, 0 of 35, Spearman 0.936/0.916/0.917, kappa 0.243, AUC 0.905).
`ruff check` and `ruff format --check` clean on the notebook.

**Decided.**
- Part 7 replays with the code of the run's own commit, checked out into a folder of its own, not with
  the newest code. Committing `runs/` and `reports/` counts as a code change to the reproduction check,
  which excludes only docs, tests and notebooks, so a replay at the branch's head would warn.
- The replay report's "65 live" (the replayed failures, counted as live by the manifest) is left as it
  is for now and recorded as an issue: fixing it changes `src/` after the run's commit.
- The archive goes to the project's Drive folder for the notebook. Publishing it for examiners is
  M15's remaining step.

**Surprised by.** A 21-minute network outage on the first computer during the run failed 65 calls with
certificate errors; the rewrite step's retry rounds answered every one of them. Separately, the
refusal check rejected four rewrites that were not refusals: the model gave a character a line opening
with "I cannot", in a passage that did not hold the phrase, so I35's exemption did not apply. And the
level of a run moved more than its order: run 3's mean score is 0.0408 against 0.0637 and 0.0599, while
no label changed.

**Next.** Miron reviews #57, then #58; then show the supervisors Part 7 and ask Q25 and Q26.

---

## 2026-12-15 — Build the distance and classifier comparison (M16, #59).

**Goal.** Implement the design agreed in #61: rescore a finished run's rewrites under several
distances and classifiers, with no model call, and name the pair that separates best.

**Done.**
- `src/mmlsa/config.py`, `configs/default.yaml`: `experiment.metrics` (distances, classifiers,
  `signal_window`, `contamination`).
- `src/mmlsa/distance/frequency.py`, `distance/signal.py`: `fw_freq_cosine`, `fw_freq_manhattan` and
  `signal`, registered beside FWED; `build_distance` forwards options such as `window`.
- `src/mmlsa/pipeline/classify.py`: `kmedoids_2` and `isolation_forest`.
- `src/mmlsa/experiments/metrics.py` and `python -m mmlsa experiment metrics --baseline R`:
  `comparison.csv`, `scores.csv`, `summary.md`, `manifest.json` in a new run directory.
- `docs/DECISIONS.md` I51; the design's sections 3, 5 and 8 corrected to the code.

**Verified.** The changed test files only: `unit/test_config.py`, `test_distances.py`,
`test_fwed.py`, `test_classifiers.py`, `test_otsu.py`, `test_metrics.py`, `test_cli.py`,
`integration/test_metric_comparison.py`, all passing; `ruff check`, `ruff format --check` and `mypy`
clean on the changed files. On the mini corpus the `fwed`–`otsu` row reproduces the run's own `tau` to
1e-12 and its suspicious set.

**Decided.** The Isolation Forest's `tau` sits below the lowest outlier above the median, so the
suspicious set is closed upward even where the forest skipped a score; `monotone` records when it
did. A span within floating error counts as flat in `combined`. Each run of `combined` is normalized
on its own for the `unstable` count. All recorded in I51.

**Surprised by.** Two things. The rule written in the design, the midpoint between the highest
unflagged score and the lowest flagged one, can fail to separate the two groups: the forest may flag a
score and leave a higher one unflagged, and then that midpoint puts a flagged score below `tau`. And
on the mini corpus `fwed` and `fw_freq_manhattan` give identical scores: the fake provider only swaps
function words one for one, and for such rewrites both distances equal the share swapped.

**Next.** Run `experiment metrics` on the F-16 pilot and read `summary.md` by hand, then on the
repeated run of record once it exists.

---

## 2026-12-15 — Switch to the corpus the supervisors supplied at meeting 2

**Goal.** Act on meeting 2 (2026-12-09): work on the corpus files Prof. Volkovich gave us, record what
was asked, and get the run of record ready.

**Done.**
- #53, #55 and #48 merged into `main` (each approved by Miron, CI green); `main` at `9f70faa`.
- Issue #56, branch `eliran/56-supplied-corpus`: the folder committed unchanged as
  `data/supplied/shakespeare/` (51 files, kept byte for byte by `.gitattributes`); `corpus_sources.yaml`
  gains `supplied_dir`, and an entry may name a `supplied_file` with `start_at`, `cut_from` and
  `notes_heading` (`corpus/loader.py` `read_supplied`); licence notices inside a text are removed
  (`corpus/gutenberg.py`); the manifest records each file and its sha256, and `corpus verify` fails if
  one changes. The 49 now read from it; The Sonnets join the held-out set.
- `tests/integration/test_corpus_supplied.py` (19 tests); provenance test and a check that the 49 come
  from the folder.
- Recorded: I48, I49, F-18, Q12 and Q13 resolved, Q25, meeting 2 in `MEETINGS.md`, `DATA.md` sections
  2, 4 and 6, the book (4.8, 6.15, 7.2, 7.7), the notebook's Part 2 text.

**Verified.** `corpus fetch` then `corpus verify`: 71 checks passed. The noise pool, the other seven
held-out texts and the mixture sources are byte-identical to `main` (manifest sha256). Quality gate:
882 passed, 4 skipped; ruff, format and mypy clean. `run --config configs/full.yaml --set
llm.model_id=gemini-3.1-flash-lite --dry-run`: 65 profile calls, 8,199 rewrites, 8,264 calls, 1 saved.

**Decided.**
- Every step on a supplied file is declared for that file, never inferred, and refused unless its line
  matches exactly once as written. Leading spaces count: in the Midsummer file the second play's title,
  flush left, and the same name in its cast list, indented, differ only by them.
- The line numbers The Comedy of Errors and Arden of Feversham print stay, as they did in Arden before:
  a number is never a function word. The critical edition's notes blocks go, because they are an
  editor's words and full of function words.
- Of the two Taming of the Shrew files, the one correcting two misprints is used.
- The Sonnets ("text to classify") go to the held-out set, not into the 49, so they are classified
  against the run of record's threshold without moving it.

**Surprised by.** The folder is not the clean set it looked like. `KING JOHN.txt` holds the whole of The
Merchant of Venice after King John, and the Midsummer Night's Dream file the whole of King Richard II,
so used as given two plays would be counted twice and two creations would carry a second play's
style. The Comedy of Errors comes from a critical edition with 3,058 words of textual notes after its
scenes; with them its function-word share fell 6.5 points, without them 2.1, the rest being its
abbreviated speech prefixes. The corpus mixes editions: King Henry VI Part I is a Folio text and The
Two Noble Kinsmen the 1634 quarto, the very edition the reconstruction had avoided.

**Next.** Miron reviews #56; then the user approves the run of record, about $12 (`STATUS.md`, next
actions 1), and we ask what "calibrate the parameters" means (Q25).

---

## 2026-12-04 — Merge the approved stack, decide the blocking questions, and test the noise.

**Goal.** Stop waiting on the supervisors: merge what Miron approved, settle the questions the run of
record waited on with the proposals already in the repository, and run the Q19 test without noise.

**Done.**
- #35, #39, #41, #43 and #45 merged into `main` bottom-up, each retargeted to `main` first; then #50,
  after merging `main` into its branch (conflicts in `STATUS.md` and `SESSION_LOG.md`, both sides
  kept).
- #52: the team decisions I42 to I47 in `docs/DECISIONS.md` (I28 marked superseded by I44):
  `profile.context_budget_tokens: 76000` in `configs/default.yaml`, the function-word list unchanged,
  `gemini-3.1-flash-lite`, noise as specified with the variant without it beside it, the pass rules,
  and Table 7's fifteen in `data/prior_findings.yaml`, now complete. Q10, Q18 to Q23 marked as decided
  in `docs/OPEN_QUESTIONS.md`, Q24 added; the agenda in `docs/MEETINGS.md` now asks the supervisors to
  confirm; the change of `k` recorded under Deviations in `docs/RESULTS.md`.
- The Q19 test: the five PoC plays with noise off, `M = 3`, recorded as F-17. 520 live calls, $0.66.
- `tests/unit/test_cli.py`: the dry-run test of the window-based budget now sets the budget to `null`
  itself, since the default configuration fixes it.

**Verified.** `MMLSA_ALLOW_LIVE=0 pytest`: 861 passed, 4 skipped; `ruff check`, `ruff format --check`,
`mypy src` clean. CI green on `main` at `58d7534`. In F-17's `calls.jsonl`, all 257 rewrites have the
same `response_sha256` in all three runs under three different cache keys, and the three runs'
`run_<i>_partials.json` and `run_<i>_merged.json` have the same checksums.

**Decided.** The decisions are the team's, made because no meeting was scheduled, and each is marked
as awaiting the supervisors' confirmation. Points the reviews raised that have no settled proposal yet
stay open: Q20's failed chunks, Q21 points 4 and 5, Q22's rule for `M`. Antony and Cleopatra leaves
the prior list: press coverage named it, but only two of Table 7's three methods flag it.

**Surprised by.** Two things. At temperature 0 the model returned exactly the same answers to the
same requests, six days apart, so the run-to-run variation S2 averages over does not exist for this
model and the `M` runs differ only by their noise creation (F-17, Q24). And the run's `manifest.json`
names the commit at the end of the run, not at the start: the checkout moved to `main` while it ran, so
the manifest says `58d7534` while `code_version.json` says `8403f67`. The code is the same here, but
the manifest should take the recorded commit.

**Next.** Approve the cost of the run of record and start it from `main` with a dry run first.

---

## 2026-11-28 (evening) — The profile fix measured on the five pilot plays.

**Goal.** Test Q18's option 1, smaller extraction bins, on the five PoC plays before the supervisors'
meeting, so that the meeting sees a result and not only a proposal (#49; Eliran approved the cost).

**Done.** One live run, `20261128T1834-86d84184-s20260731-poc`: the pilot's configuration with
`profile.context_budget_tokens = 76000`. 990 calls, $1.34, about five minutes. Recorded as F-16;
notes added to Q18 and Q19. The scene-level check of F-15 repeated with the same rule, and a dry run of
the full corpus at the same budget.

**Verified.** The source check passed in all three runs with no one-play example in any merged
profile. The scene mapping, run on F-15's replay, gives F-15's table exactly (0.0459 against 0.0284,
p = 0.036; 0.0264 against 0.0254, p = 0.86), so the comparison with this run is like for like.

**Decided.** The budget was set by the largest creation of the three runs, The Fatal Dowry, not by the
largest PoC play: the specification forbids splitting a creation, so a smaller budget would have failed
in run 2.

**Surprised by.** Every score nearly doubled (`tau` 0.0453 to 0.0872), and the noise pattern of F-15
did not recur: run 1 without noise now falls between the two runs with it. The play-level order is
right, but Fletcher's scenes of Henry VIII still score below Shakespeare's, so the higher score of
Henry VIII does not come from its Fletcher scenes.

**Next.** Bring F-16 to the supervisors with the one-page decision note; Q18 and Q10 still block the
run of record.

---

## 2026-11-28 (later) — Merges, the stack on the new `main`, and the supervisor note.

**Goal.** Merge what Miron approved, carry the rest of the stack onto the new `main`, and prepare the
one-page note of decisions for the supervisors.

**Done.** #30, #33, #37 and #32 merged into `main`, in that order; #21 closed, all its parts
merged. #35 now targets `main`. `main` merged into #35's branch and carried up through #39, #41, #43
and #45 (one conflict, in `docs/RUNBOOK.md`: the replay paragraph now says what is true after #37). A
one-page note of decisions for the supervisors, kept outside the repository. Q23 corrected, agenda
item O reworded, `STATUS.md` next actions brought up to date.

**Verified.** CI green on `main` at `f0541f7`. On the stack: 798 passed on #35 and 861 passed, 4
skipped, on #45; `ruff check`, `ruff format --check` and `mypy src` clean.

**Decided.** The note asks which of the paper's sets the agreement table uses, not for the list
itself, and proposes Table 7's fifteen, the number the approved book cites.

**Surprised by.** Q23 asked the supervisors for a list their own paper already prints, in Tables 4, 7
and 9. The three tables do not agree (14, 15 and a smaller set flagged by both models), which is
what the question should have been about.

**Next.** Miron re-reviews #35, #39, #41, #43 and #45; then complete `data/prior_findings.yaml` from
Table 7.

---

## 2026-11-28 — Act on Miron's reviews of the open pull requests.

**Goal.** Miron reviewed all nine open pull requests on 2026-11-28: #30, #32, #33 and #37 approved;
#35, #39, #41, #43 and #45 with points to fix. Fix every `[fix]` point, and carry every `[decision]`
point to the supervisors' agenda.

**Done.** One commit per pull request, each on its own branch, merged up the stack
(#35 -> #39 -> #41 -> #43 -> #45):
- **#32's points, on #35's branch** (so the approval of #32 stays valid): the control plan now looks
  every request up in the cache and prints how many are already saved, instead of assuming Mode A is
  free (it is free only after a run whose run 1 was plain); a run never reads `experiment.*`, so a
  resume ignores those keys (`RESUMABLE_PREFIXES`), which also covers the keys #35 and #39 add; the
  summary labels the interval two-sided, and a one-sided fail says "Mode A is not significantly lower
  than Mode B".
- **#35:** the mixture check's peak is looked for among full-length chunks; calibration reports how
  many chunks it left out.
- **#39:** every existing run of a sweep is checked against its configuration and code before any
  call, so a change of setup cannot pass for an effect of `P` (and a changed `run.M` gives a message,
  not a missing-file error); an empty label is `unscored`; the profiles are shared across `P` and the
  plan counts them once.
- **#41:** a call that failed in a run is replayed as the same failure, from the run's ledger, so a
  run with an allowed failure reproduces; `reproduce` exits 2 on a provider error; `scores.csv` and
  `threshold.json` are written with LF on every OS; `RELEASE.md` and the README say to check out the
  run's commit, and `reproduce` warns when the code differs; the M15 acceptance line names
  `reproduce`.
- **#43:** the experiment commands name `--config`; the replay line pins `llm.model_id`; the guides
  describe the run of record and the recorded checks as still to come.
- **#45:** `corpus fetch` refuses a local text that changed since the manifest recorded it, unless
  `--force`; a local text that is not UTF-8 is reported, not a traceback.
- `OPEN_QUESTIONS.md` Q20, Q21 and Q22 gained the review's decision points; agenda items L, M and N
  in `MEETINGS.md` say so in one line each.

**Verified.** `MMLSA_ALLOW_LIVE=0 pytest` on the top of the stack: 854 passed, 4 skipped; `ruff
check`, `ruff format --check` and `mypy src` clean.

**Decided.** The resume fix ignores the whole `experiment.` section rather than adding one key, as
the validation checks already do with `FREE_PREFIXES`: a run never reads it, and one key at a time
would break again with every experiment key added. The release fix replays recorded failures rather
than refusing runs that have any: the run of record, at about 7,500 calls, may well have one.

**Surprised by.** The sweep's plan overstated its cost twice over: the profiles are shared across
`P`, and a passage shorter than every `P` is the same chunk at each, so the second `P` finds its
rewrite in the cache too. The plan is now an upper bound, and the test says so.

**Next.** Miron re-reviews #35, #39, #41, #43 and #45. Merge #30, #33, #37 and #32 (approved), in
that order, then the stack from the bottom.

---

## 2026-11-26 (night, after the appendices) — `corpus fetch` and `verify` for one's own texts.

**Goal.** Make the code guide's recipe for another corpus work end to end, as Eliran asked.

**Done.** `corpus fetch` now reads a text declared with `gutenberg_id: null` from its folder, as it
is, and records it in the manifest, where it used to refuse it and write no manifest at all. Both
`fetch` and `verify` now follow the folders the configuration selects (`corpus.dir`,
`noise.pool_dir`, `experiment.heldout.dir`, `experiment.mixture.dir`) and accept `--set`; before,
they always used the default folders under `data/`. `write_text` and `verify` take the folders as an
argument. 5 tests in `tests/integration/test_corpus_local.py`; the code guide's recipe updated.

**Verified.** `MMLSA_ALLOW_LIVE=0 pytest -q`: 831 passed, 4 skipped; ruff check, ruff format
--check and mypy clean. The real corpus is unaffected: its folders are the defaults, and
`corpus verify` still passes 70 checks.

**Decided.** A local text is recorded as it is, not normalized again: the guide asks for normalized
text, and re-normalizing a text someone prepared by hand could change it behind their back.

**Surprised by.** That `fetch` and `verify` ignored the configured folders. Writing the guide's
example, `corpus fetch --config configs/marlowe.yaml` would have written the new author's texts
into `data/corpus/`, beside the 49 creations.

**Next.** Reviews, in stack order, ending with this PR.

## 2026-11-26 (night, last) — The book's two appendices, drafted.

**Goal.** Draft the research track's Appendix 1 (Reproducibility Guide) and Appendix 2 (Research
Code Guide) to the course's deliverables document, which together carry 25% of the book's grade.

**Done.** `docs/REPRODUCIBILITY_GUIDE.md`: requirements, install, a keyless first run with its exact
expected output, replay of the released run with `reproduce` (path A, exact), a live re-run with the
parameters of record (path B, close), what "reproduced" means, Colab, and a table from each book
result to its command and output file. `docs/RESEARCH_CODE_GUIDE.md`: the method, dependencies, the
package module by module, the data flow, the configuration, the rules that keep results valid, and
how to change parameters, run on another author, use or add a model, add a distance, version the
function words and prompts, and add an experiment. Linked from `README.md` and `CLAUDE.md`.

**Verified.** Every command in both guides was run or checked against `--help`: the keyless first
run prints `tau 0.0517` and `suspicious 1 of 3` (`mini_beta`) as stated; `corpus verify` passes 70
checks; function, file and test names match the code. No code changed.

**Decided.** The guides live in `docs/` so the examiner finds them in the repository the book links
to; the book's appendices can be printed from them. `<RUN_ID>` and `<RELEASE_URL>` stay placeholders
until the run of record exists.

**Surprised by.** `corpus verify` needs the manifest that only `corpus fetch` writes, and `fetch`
refuses locally supplied texts, so a corpus of one's own texts cannot be verified. The code guide
says so; a follow-up could let `verify` build the manifest for local texts.

**Next.** After M12: fill in the placeholders, and follow Appendix 1 on a clean clone, as the peer
examiner will.

## 2026-11-26 (night, later) — One end-of-run field for every run.

**Goal.** Remove the surprise the previous entry recorded.
**Done.** `src/mmlsa/experiments/control.py` writes `ended_utc`, as every other run does, instead of
`finished_utc`; `report.py`'s check for a finished experiment now uses `is_complete`. Two tests: a
finished control run reads as finished, and the report lists it with `--include`.
**Verified.** `MMLSA_ALLOW_LIVE=0 pytest -q`: 826 passed, 4 skipped; ruff and mypy clean.
**Decided.** Rename rather than accept both, since no control run has been recorded yet.
**Surprised by.** Nothing.
**Next.** Draft the book's two appendices once the course's deliverables PDF is on this computer.

## 2026-11-26 (evening, later) — The final report, release and reproduce (M15), built offline.

**Goal.** Build M15's tooling so the run of record, once made, turns into a report and a release
that a peer examiner can reproduce, with no further code.

**Done.**
- `data/consensus_cases.yaml`: the five consensus co-authorship cases of success metric 3, each with
  its co-author and a citation. `data/prior_findings.yaml`: the 2025 paper's CNN findings, with the
  5 of its 15 flagged works that are public, marked `complete: false` (Q23).
- `src/mmlsa/reporting/report.py` and `python -m mmlsa report --run-id R [--include R2 ...]`:
  `reports/R/report.md` with the run header, `tau`, sorted scores, success metric 1 (each run
  thresholded on its own scores, under the run's snapshot), success metric 3, the prior-study table
  both ways with kappa only when the list is complete, the noise texts and included experiment
  verdicts; its tables as CSV and the run's figures beside it.
- `src/mmlsa/reporting/release.py`: `release --run-id R` writes `release/R.tar.gz` and a `.sha256`,
  holding the run and exactly the cache entries its ledger used; `reproduce --run-id R` replays the
  run from its snapshot in replay mode and compares `scores.csv` and `threshold.json` byte for byte.
- Mini fixtures for both data files; `.gitignore` gains `release/`.
- Docs: DECISIONS I41, OPEN_QUESTIONS Q23, MEETINGS item O, README (Reproducing, Results), RUNBOOK
  (Publishing a run), PLAN, ARCHITECTURE, TRACEABILITY, STATUS.

**Verified.** 19 new tests (`tests/unit/test_report.py`, `tests/integration/test_report_release.py`)
pass, among them the acceptance test in miniature: a mini run released, unpacked into an empty
folder and reproduced from the archive alone, byte for byte, with every call from the cache.
`MMLSA_ALLOW_LIVE=0 pytest -q`: 824 passed, 4 skipped; ruff check, ruff format --check and mypy
clean.

**Decided.** While the prior list is incomplete, a creation it does not name is unknown, not
authentic: reading the 44 others as authentic would invent up to 10 disagreements (I41).

**Surprised by.** The control experiment's manifest records `finished_utc` where every other run
records `ended_utc`, so `is_complete` reads a finished control run as unfinished. The report
accepts either for experiment runs rather than changing a finished format.

**Next.** Reviews in stack order (#30, #32, #35, the M11 PR, then M15); ask for the full prior list
at the meeting (Q23).

## 2026-11-26 (small hours) — Replay without a key (#36), and Stage 2's sweep (M11), built offline.

**Goal.** Keep going while M10 waits for the supervisors: remove the key from replay, which the peer
examiner needs, and build M11.

**Done.**
- #36, PR #37 from `main`: under `--mode replay`, `build_provider` builds a `ReplayProvider` under the
  live provider's name and resolved model instead of the live client, so a run replays with no key
  and no SDK. The orchestrator and `compare` pass the mode. 7 tests; a RUNBOOK paragraph.
- M11, on top of #35: `src/mmlsa/experiments/sensitivity.py` and `python -m mmlsa experiment
  sensitivity`. One run per `P`, then `stability.csv`, `chunk_cv.csv`, `m_check.csv`, `p_sweep.csv`,
  `sensitivity.json` and `summary.md` (I40). `experiment.sensitivity.exempt` holds the spec's
  borderline set in `configs/default.yaml`. 17 unit and 6 integration tests.
- Docs: DECISIONS I40, OPEN_QUESTIONS Q22, MEETINGS item N, PLAN, EXPERIMENTS, TRACEABILITY, STATUS.

**Verified.** On the M11 branch, `MMLSA_ALLOW_LIVE=0 pytest -q`: 805 passed, 4 skipped; ruff and
mypy clean. On #37's branch, the full suite passed on a clean tree. By hand, a three-`P` sweep on
`configs/mini.yaml` with noise off wrote every table and a verdict.

**Decided.** Run-to-run stability thresholds each run on its own scores, since a label per run needs
a threshold per run; the recommended `M` is the smallest whose labels from the first runs agree with
all of them, unless too many chunks vary (I40).

**Surprised by.** Two things. The spec's exempt set holds Henry VIII and Timon, two of the five PoC
plays, so a sweep on the PoC subset judges only three creations. And "identical inputs" in Stage 2
does not fit the main proposal, whose runs 2 to `M` each inject a different text (Q22).

**Next.** Reviews, in order: #30, #32, #35, the M11 PR; #37 and #33 are independent. Then the
meeting, with Q18, Q10, Q19, Q20, Q21 and Q22.

## 2026-11-26 (after midnight) — The four validation checks (M14), built and tested offline.

**Goal.** M14 while M10 waits for the supervisors: the four checks of `docs/SPEC.md` section 7 as
commands, and `pytest tests/validation -q` as the one command that re-runs them (#34).

**Done.**
- `src/mmlsa/experiments/validation.py`: `run_calibration`, `run_mixture`, `run_heldout` and
  `run_noise`, each against a finished baseline run whose profiles and `tau` it reuses (I39). Each
  writes `<check>.json` (verdict, measured value, condition), `<check>.csv`, `summary.md`,
  `manifest.json`, and for the three that call a model, `calls.jsonl` and the rewrites.
- `python -m mmlsa experiment calibration | mixture | heldout --baseline R` print a plan and run
  only with `--yes`; `experiment noise --with-noise R --without-noise R2` makes no call.
- Config: `experiment.calibration.min_stable_share`, `experiment.mixture.{dir, targets,
  tolerance_chunks}`, `experiment.heldout.dir`; `directories_from_config` now covers the held-out
  and mixture sets. Fixture texts for both in `tests/fixtures/`, written for the repository.
- `tests/validation/`: four tests that replay a bundle in `tests/fixtures/recorded_runs/<check>/`
  and skip until one exists. 22 unit and 16 integration tests, the replay of a bundle included.
- Docs: DECISIONS I39, OPEN_QUESTIONS Q21, MEETINGS item M, PLAN, TRACEABILITY, RUNBOOK
  (running and recording), EXPERIMENTS, TESTING, ARCHITECTURE, STATUS.

**Verified.** `MMLSA_ALLOW_LIVE=0 pytest -q`: 782 passed, 4 skipped (the replay tests); `ruff
check`, `ruff format --check`, `mypy src` clean. By hand on `configs/mini.yaml`: all four commands
ran against a mini baseline, and the mixture check made 2 new calls and took 4 from the cache, the
spliced chunk once per run.

**Decided.** Checks score texts, never profile them, and refuse a configuration that differs from
the baseline in a key that changes an answer (I39). The mixture check replaces words rather than
inserting them, so the chunks it does not touch are the baseline's own. The spec's unnumbered
conditions got interim numbers in config: 0.9 of chunks stable, a peak within one chunk, every
held-out text correct (Q21).

**Surprised by.** A live provider reads its API key when it is built, even in replay mode where it
never sends a request. Replaying a Gemini bundle on CI, which has no key, therefore needs a
placeholder key, which `tests/validation/conftest.py` sets. The same is true of `run --mode replay`
and matters for M15's "clean clone reproduces `scores.csv`".

**Next.** Review #32, then #34. Q21 goes to the meeting with the rest of the agenda.

## 2026-11-26 (late night) — The pilot's saved answers copied to the shared Drive folder.

**Goal.** Point 2 of #21: the pilot's 1,005 saved answers were on the first computer only, so a PoC
run in Colab would have paid for them again.

**Done.**
- Zipped the pilot's `cache` on the first computer, uploaded it to `MyDrive/mmlsa` and unpacked it
  in Colab with `unzip -n`, so nothing already there was overwritten: `cache` went from 26 files to
  1,031. `drive.flush_and_unmount()` finished, and the zip was deleted from Drive.
- Answered on #21; its last point is the mount hint in #33.

**Verified.** Before copying, on `main` at `757d9c6`, against this cache: the PoC plan showed
`already saved 972` and `new calls 0` with `--set llm.model_id=gemini-3.1-flash-lite`, and the run
then stopped at the profile check (#29), as it should for the pilot's profile.

**Surprised by.** Without that `--set`, the same plan found 0 saved answers. With `model_id` null
the provider default `gemini-3.5-flash` goes into the cache key, and that model no longer exists
(#9). Until #9 changes the default, every command that should reuse these answers names the model.

**Next.** Reviews of #30, #32 and #33. Then schedule the meeting (Q1 with Q18, Q10, Q19).

## 2026-11-26 (night) — The control experiment's code (M13), built and tested offline.

**Goal.** Move forward on work that waits for no supervisor answer. M13 had its config and its Mode B
prompt but no code, and nothing in it needs a live call to build.

**Done.** Issue #31, PR #32, built on #30.
- `src/mmlsa/experiments/control.py`: a stratified sample (largest-remainder allocation, one seeded
  `random.Random`), Mode A under the run-1 profile, Mode B under `rewrite_generic.txt` with
  `corpus.author_label`, the same validation and retries in both arms, pairing by chunk, and the
  statistics: paired t, confidence interval, `d_z`, Wilcoxon, achieved power. Artifacts in an
  immutable run directory: `control.json`, `pairs.csv`, `rewrites/mode_a.jsonl` and `mode_b.jsonl`,
  the profile and its source check, `calls.jsonl`, `summary.md`, `manifest.json`.
- `pipeline/rewrite.py`: `build_generic_rewrite_request` and `rewrite_chunks_generic`; the retry loop
  now takes a request builder, so both prompts share it. `rewrite_chunks` is unchanged in behaviour.
- `python -m mmlsa experiment control`, which prints the plan and stops unless `--yes`.
- `experiment.control.alternative` (two-sided by default). `docs/DECISIONS.md` I38,
  `docs/OPEN_QUESTIONS.md` Q20, agenda item L, `docs/TRACEABILITY.md` F8 and success metric 2.
- `tests/integration/test_orchestrator.py`: the resume test from #29 now pins the code version.

**Verified.** `MMLSA_ALLOW_LIVE=0 pytest` 744 passed, with uncommitted changes in the tree; `ruff
check`, `ruff format --check`, `mypy src` clean. 39 new tests: allocation and sampling, the
statistics against hand-worked values and against `scipy.stats.ttest_rel` and `wilcoxon`, power at no
effect equal to alpha, the Mode B request, and the experiment end to end on `configs/mini.yaml` with
the fake provider (statistics recomputed from `pairs.csv` equal `control.json`; a re-run makes 0 live
calls; after a run over the same corpus, only Mode B's calls are new). No live call was made.

**Decided.** Two-sided by default, and a pass also needs a negative mean difference (I38, Q20). The
profile comes from the plain corpus, so Mode A's requests are run 1's and cost nothing after M12.

**Surprised by.** With uncommitted changes in the tree, `main` fails one test locally:
`test_a_run_stopped_by_the_check_resumes_with_warn` (#29) resumes a real run, and #25's check refuses
the resume because the tree is dirty. CI checks out a clean tree, so it stays green there. Each PR
passed alone; only the two together fail.

**Next.** Miron reviews #30, then #32. The meeting, for Q18 and the agenda items to L.

## 2026-11-26 (evening) — Six approved pull requests merged.

**Goal.** Approve Miron's #25 once its fixes were in, then merge every approved pull request in the
order their descriptions ask for.

**Done.**
- #25: approved at `c04f3e0`. All of the earlier review's points are in: code is compared outside
  `NON_CODE_PATHSPECS`, an unreadable `code_version.json` is a `RunError`, the advice follows the
  reason, and untracked code counts as uncommitted.
- Merged in order: #19, #22, #24, #27, #29, #25. #24, #29 and #25 each needed `main` merged into
  their branch first; every conflict was two pull requests adding to the same place, and both sides
  were kept: `docs/DECISIONS.md` now runs I33, I34, I35, I36, I37; `orchestrator.py` imports both
  `ProfileError` and `profile_sources`; `tests/integration/test_orchestrator.py` has both the resume
  tests and the profile-source tests.
- Issues #14, #15, #20, #26 and #28 closed with their pull requests. #21 stays open (below).

**Verified.** On each merged branch before its merge, and on `main` at `757d9c6` after the last one:
`MMLSA_ALLOW_LIVE=0 pytest` 705 passed; `ruff check`, `ruff format --check`, `mypy src` clean. CI
green at `a7e4474` (after #29).

**Decided.** Kept main's newer I34 row (with the horizontal bar and the figure dash) over the older
copy on #24's branch.

**Surprised by.** `gh pr merge` refused #25 right after the push with "cannot be cleanly created":
GitHub had not yet recomputed mergeability. A second attempt a moment later went through.

**Next.** #21 in Colab: run Part 1 once with `CREATE_SHARED_FOLDER = True`, then copy the pilot's
cache into `MyDrive/mmlsa/cache`. Then schedule the meeting (Q1 with Q18, Q10, Q19).

## 2026-11-26 (later) — Reviews answered on #19, #23 and #25; the noise finding on the agenda.

**Goal.** Clear the open pull requests: review Miron's #25, act on his reviews of #19 and #23, and put
his noise question from #4 (point 3) on the agenda.

**Done.**
- #25: posted the review of `eae00c9`, together with the two points of this morning's check that had
  not been posted. Approval once a damaged `code_version.json` gives a `RunError` and the advice in
  the message fits its reason.
- #19: merged `main` into the branch. The notebook's `marked()` now cuts words at
  `SEPARATING_DASHES`, so its highlights match FWED after a dash (Miron's point 1); I34 corrected
  (point 2); the horizontal bar and the figure dash added, with tests (point 3). `400e649`, sent back
  for review.
- #23: the message now tells a reader with a private `mmlsa` folder to rename it first (`2b6c138`).
  Approved and CI green; merged.
- This branch (#27): `docs/OPEN_QUESTIONS.md` Q19, agenda item K, a pointer from F-15, and
  `docs/STATUS.md`.
- #28, #29: the profile check from Q18. `pipeline/profile_sources.py` traces each example a profile
  quotes to the creations it occurs in, writes `profiles/run_<i>_sources.json`, and stops the run
  before Step 3 when at least 3 examples, and at least 75 percent of them, point at one creation
  (`profile.source_check`, I37).

**Verified.**
- #25 at `eae00c9`: 648 tests pass. By hand with `configs/mini.yaml` and the fake provider: a local
  commit that changed only `docs/STATUS.md` made the resume refuse; `{` written into
  `code_version.json` ended in a raw `JSONDecodeError`.
- #19: `marked()` compared with `extract_function_words` on all 58 files of `data/corpus` and
  `data/noise_pool`: 0 mismatches. `pytest` 649 passed; `ruff check`, `ruff format --check`,
  `mypy src` clean.
- I34's new counts, old rule against new on every whitespace token: the original's function-word
  sequence changes in 22 places in the corpus (`arden_of_feversham` 17, `fair_em` 5) and 556 in the
  noise pool (`noise_fatal_dowry` 445).
- #29: 665 tests pass. On the real profiles, all three of the pilot's runs are stopped (9 of 9, 5 of
  5 and 4 of 5 examples from A Yorkshire Tragedy) and every profile M9 saved for the same plays passes
  (at most 12 of 19). The pilot replayed with `--mode replay` and `MMLSA_ALLOW_LIVE=0` stopped after
  its one profile call, with no live call, before 969 planned rewrites.

**Decided.** The profile check's thresholds are "nearly all", not "all": in the pilot's run 3 one
common word (*fights*) occurred only in Henry VIII, so "all" would have let a one-play profile through.
They are set on the eight profiles we have, all of the five PoC plays, and should be checked again on
the first full-corpus run. The two extra dashes went in now rather than later: no file in `data/` contains either,
so no delta of ours moves. #22 and #24 wait for #19, because both carry its first commit; merging
either first would bring the dash rule into `main` without the notebook's matching highlighter.

**Surprised by.** #25 refuses a resume after any new commit, and nearly every merge touches
`docs/STATUS.md` or `docs/SESSION_LOG.md`. With Part 1 pulling `main` every session, almost every
Colab resume would need `--allow-code-change`, which would then stop meaning anything (review point 1).

**Next.** Once Miron approves #19, merge it, then #22 and #24, keeping I34 and I35 both in
`docs/DECISIONS.md`. Then #29 once reviewed.

---

## 2026-11-26 — Why the M10 pilot failed: the profile describes one play.

**Goal.** Record the M10 pilot of 2026-11-24, which ran from `eliran/15-split-on-em-dash` and was
not yet in the repository, and find out why its prediction failed. Review #25.

**Done.** Read the replayed pilot run (`20261124T2009-363c8cee-s20260731-poc`) chunk by chunk:
its profiles, its rewrites, its deltas by scene. Recorded the result as `docs/RESULTS.md` F-15, two
rows in its threats table and a pointer from F-02; the question as `docs/OPEN_QUESTIONS.md` Q18;
agenda item J in `docs/MEETINGS.md`; `docs/STATUS.md` updated. Checked #25 (`eae00c9`) and wrote its
review. Issue #26.

**Verified.**
- On #25 at `eae00c9`: `pytest` 648 passed; `ruff check`, `ruff format --check`, `mypy src` clean.
  An untracked `src/mmlsa/_probe.py` left `_git_dirty` at `False` (review point 1).
- Every number in F-15 was computed from the files of the two pilot run directories: `scores.csv`,
  `deltas/run_*.csv`, `chunks/`, `rewrites/run_*/`, `profiles/run_*_merged.json`, and the two
  `calls.jsonl` ledgers, the pilot's and M9's (`runs/compare-20260829T1247-s20260731`).

**Decided.**
- The scene comparison uses one rule for both plays: a chunk counts for an author when at least three
  quarters of its words fall in that author's scenes (Spedding for Henry VIII, Holdsworth and Jowett
  for Timon). A first pass with hand-picked chunk ranges gave p = 0.009 for Henry VIII; the uniform rule
  gives p = 0.036, and that is the one recorded.
- The rerun with smaller bins is proposed, not run: it changes `k`, which the specification sets, so it
  waits for the supervisors (Q18).

**Surprised by.**
1. **The profile describes only Creation 1.** One call over five plays, and the profile retells A
   Yorkshire Tragedy, down to its plot. Step 3 then planted its examples in the other plays: *yfaith*
   159 times in run 1's rewrites of Hamlet, Macbeth, Henry VIII and Timon. Nothing in `scores.csv` or
   the figures shows this; only reading the profile does. Q15 predicted a failure of this kind from
   M9's enumerating profile, but this is a different shape of it.
2. **A byte-identical request at `temperature = 0` got a different answer.** The pilot's run 1
   extraction call has the same cache key as M9's. August's answer covered all five plays, November's
   only the first. It was a live call only because the pilot used a new cache directory.
3. **Fletcher's scenes changed less than Shakespeare's**, the reverse of the premise. Meaningless
   while the profile describes a third play, but the first check to repeat once it is fixed.

**Next.** Schedule the meeting and put item J first. Meanwhile build the profile check from Q18: list
which creations a profile's quoted examples come from, and stop before Step 3 when they all come from
one.

---

## 2026-11-24 (evening) — The Colab cache verified across sessions; Miron's pull requests reviewed.

**Goal.** Check that a re-run in Colab costs nothing, review Miron's follow-ups to the reviews of
#10, #11 and #13, and leave the board current.

**Done.** Ran the notebook in Colab twice with Drive mounted, deleting the runtime in between
(`docs/RESULTS.md` F-14). Checked #11's follow-up commit on `main` and #13's on its branch, approved
#13, answered #14, and opened #15 on the em dash. `docs/STATUS.md`: quality gates, CI, the
current milestone, next actions.

**Verified.**
- In Colab, the second session's Part 4: `Model answers: 0 new, 7 from saved copies`, `$0.00`,
  deltas equal to the first session's.
- On `main` at `b8916f3`: `MMLSA_ALLOW_LIVE=0 pytest -q` 623 passed; `ruff check`,
  `ruff format --check` and `mypy src` clean. CI green at `b8916f3`.
- On #13 at `330ed89`: Part 1, then cells 29, 31, 33 and 35 alone, ran without an error, and the
  dry run printed about $1.48. `copy_new_files` copied 0 files on a second save, also with
  modification times rounded down to whole seconds as Drive may keep them, and 1 for one new file.

**Decided.** On #14: refuse a resume under a different commit unless `--allow-code-change` is given,
and record the commit and whether the working tree had uncommitted changes when the run starts.
Miron's proposal, with the second half added; open until he answers.

**Surprised by.**
- The morning's Colab run kept its answers on the runtime disk (F-13), so they were paid for again
  tonight: 3 cents here, but the same slip on M12 would cost about 12 dollars.
- `--dry-run` reports every call as new; it never looks in the cache.
- The profile names both plays, although the prompt gives no titles (F-14).
- An em dash with no spaces joins two words into one token (F-14, #15).

**Next.** Push `eliran/4-run-index-cache-key` from the second computer and open its pull request;
it must be merged before M11.

---

## 2026-11-24 — Each of the `M` runs gets its own answers from the model.

**Goal.** Put the run index into the cache key before M11, so that runs on identical inputs are
independent samples rather than run 1's cached answers served again (`docs/STATUS.md` next action 5,
issue #4). Approve Miron's working agreement, issue #5.

**Done.**
- `src/mmlsa/llm/base.py`: `LLMRequest.replicate`, counted from 1. `cache_fields` adds it only from 2
  upward, so replicate 1 hashes exactly as before.
- `src/mmlsa/pipeline/rewrite.py` and `profile.py`: the rewrite, extraction and merge request builders
  take `replicate`; `rewrite_chunks` and `extract_profile` pass their `run_index`. `compare` is
  untouched and stays at replicate 1.
- `tests/unit/test_replicate.py` (11 tests) and one integration test in
  `tests/integration/test_orchestrator.py`.
- `docs/DECISIONS.md` I32, `docs/ARCHITECTURE.md` section 4, `docs/TRACEABILITY.md` N1,
  `docs/STATUS.md`.
- Issue #5 approved and closed on GitHub.

**Verified.**
- Run 1's keys match three golden values computed on `15513b3` before the change.
- With the replicate removed from the key again, 7 of the new tests fail, among them the mini run with
  noise off, where run 2 was served entirely from run 1's entries. With it, all pass, and a second run
  of the same configuration still makes no provider call.
- Quality gate, after rebasing onto `b8916f3` (PR #11 merged): **635 tests pass** on Python 3.11 (623 before, plus 12); `ruff check`,
  `ruff format --check` and `mypy src` clean.

**Decided.** I32: the profile calls carry the index too, because Stage 2a asks for independent runs of
the whole method; leaving replicate 1 out of the hash keeps every paid answer valid. Nothing in
`docs/SPEC.md` conflicts, so no open question.

**Surprised by.** A second content-validation retry is not a new attempt. Retry rounds 1 and 2 send the
same retry prompt at the same replicate, so round 2 is served round 1's failed answer from the cache,
and `rewrite.max_retries: 2` gives one real retry. Not changed here; it needs its own fix.

**Next.** The Gemini provider default (#4, Miron's under #5), then M10's dry run.

---

## 2026-11-24 — Billing is set up on the API project.

**Goal.** Move the project's Gemini key off the free tier, which cannot carry M11 to M14 (F-13).

**Done.** Set up billing on `mmlsa-phase-b` in Google AI Studio: a Cloud billing account on
prepay, the minimum prepayment, auto-reload off, and the Google Cloud credit available to the team
applied to the account. `docs/STATUS.md` key, quota, blocked and next-action lines.

**Verified.** AI Studio shows the key on **Tier 1** and the credit as eligible on the billing
account; the prepayment's invoice is in Cloud Billing, Transactions, *Prepay - AI Studio*.

**Decided.** Prepay rather than postpay, with auto-reload off: when the balance runs out the key
returns HTTP 402 instead of charging further, so no run can overspend by mistake.

**Surprised by.**
- The Google Cloud free trial's 300 dollars does not cover the Gemini API (since March 2026), and a
  free-trial billing account is not eligible for the paid tier. The right path is AI Studio's
  *Set up billing*, not the Cloud console's trial sign-up.
- Promotional credit is spent before the prepaid balance, but a prepaid balance must exist before
  any credit can be drawn.

**Next.** At the meeting, settle Q10 and agenda items B and C; then M10 with `TIER = "paid"`.

---

## 2026-11-24 — The notebook runs live in Colab, and the remaining project is costed from measurement.

**Goal.** Run the notebook in real Google Colab before the next meeting, and work out from our own
counts what the rest of the project costs on Gemini, how many calls it needs, and whether the
project's API access is enough.

**Done.**
- Ran every part of `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` in Colab against the project
  `mmlsa-phase-b`, in a session without Drive mounted.
- Counted the calls of every remaining experiment with `run --dry-run` and each experiment's
  settings, and priced them with a token model fitted to F-11 and F-12.
- Read the project's quotas and tier in Google AI Studio and the current prices on Google's pricing
  page.
- `docs/RESULTS.md` F-13; `docs/STATUS.md` model, key, quota, blocked and next-action lines.
  `docs/OPEN_QUESTIONS.md` Q17.

**Verified.** In Colab: 70 corpus checks pass; Part 4 made 7 live calls on `gemini-3.1-flash-lite`,
76,853 input and 4,268 output tokens; the explained passage scored FWED 0.0899 as on 2026-11-21;
Part 5 replayed with no calls and identical deltas. The token model predicted the live call within
0.5 per cent.

**Decided.** Nothing durable; the model of record and the budget are agenda items B and C. The
costing counts upper bounds and leaves the optional M17 out.

**Surprised by.**
- The free tier for the two flash-lite models is now 500 requests a day, not 20, which makes M10
  feasible without billing.
- `gemini-3.5-flash`, our provider default, has disappeared from both the price list and the
  project's model list.
- The full corpus's profile requests, about 560,000 tokens each, can never pass the free tier's
  250,000 tokens a minute, so the free tier stops at M10 no matter how long one waits.
- M12 plans 8,270 calls, not the 7,500 the documents quote.
- The extracted profile is 316 words, a third of what the earlier estimate assumed.
- Colab returned 503 (busy) eleven times before seven calls succeeded; the retries absorbed it.

**Next.** At the meeting, settle agenda items B and C with the measured 37 to 47 dollars; then either
set up billing or start M10 on the free tier with `llm.model_id=gemini-3.1-flash-lite`.

---

## 2026-11-24 — The notebook acts on Miron's review, and can carry M10.

**Goal.** Apply the notebook findings N1 to N7 of `docs/reviews/2026-11-23-colab-notebook-and-cost.md`
so the notebook is ready for the next meeting and for M10 once a paid key arrives. Set the project
up on a second computer.

**Done.**
- `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb`, Part 1: `TIER = "free" | "paid"` with a `LIMITS`
  table applied to every live command (N1); `PRICES` per model (N3); `RUN_POC`, `POC_RUN_ID` and
  `CACHE_ON_DRIVE`. Setup now runs `git pull --ff-only` on an existing clone and prints the commit (N7).
- The `mmlsa` helper returns what the tool printed; new `limit_settings`, `dollars` and `cost_report`,
  which totals the tokens of the new answers in a run's `calls.jsonl` and prices them (N3).
- Part 6, the proof of concept (N2): `run --config configs/poc.yaml --dry-run` with a token and cost
  estimate using the review's assumptions (C1, C2), a run gated on `RUN_POC` and `TIER = "paid"`, the
  scores, threshold and scatter, the check of the prediction written in `configs/poc.yaml`, and
  `--run-id` to continue a run that Colab cut off. Every `run` passes `llm.model_id=MODEL` (N4).
- Part 7, optional and free: times 200 cache-style writes (temporary file, then rename) on Drive and on
  the Colab disk (N5). With `CACHE_ON_DRIVE = False` the cache lives on the Colab disk and new answers
  are copied to Drive at the end of each live part.
- Part 4 states that it runs `compare`, not the pipeline (N2); Part 5 promises only a free rerun on
  the same account, and names agenda item D for the examiner's path (N6); `PASSAGE` out of range now
  shows the last usable passage with a one-line message (N7).
- `docs/STATUS.md`: CI line, the cost estimate, the notebook row, the second computer.

**Verified.**
- The notebook executed end to end outside Colab with no key: Parts 1 to 3 ran (tau 0.0517,
  `mini_beta` suspicious, as on 2026-11-21), Parts 4 to 6 were skipped with their messages, and the
  Part 6 dry run printed 972 calls and an estimate of 2.9M input and 0.7M output tokens, about
  $1.74 on `gemini-3.1-flash-lite`; the review's C1 counted 3.0M and 0.7M for M10.
- Executed again with the live parts pointed at `FakeProvider`, `TIER = "paid"` and `RUN_POC = True`:
  Part 4 (6/6 usable, the notebook's FWED equal to the recorded delta), Part 5 (0 new answers, same
  numbers), Part 6 (972 planned calls, run complete, scores, threshold, prediction check) and the
  Part 7 timing function all ran. The numbers mean nothing with the stand-in model.
- 617 tests pass on Python 3.11; `ruff check`, `ruff format --check` (which covers the notebook) and
  `mypy src` clean. CI green at `4df8129` on 3.11 and 3.13.

**Decided.** The paid limits in the notebook are 240 requests a minute at concurrency 8, the values
`docs/STATUS.md` already suggested; they still need checking against the project's real paid quota.
Part 6 refuses to run on the free tier rather than pacing ~970 calls across seven weeks.

**Surprised by.** Running Part 3 twice within one minute fails: the run id is stamped to the minute,
so the second run gets the id of the first, complete one, and R9 refuses it. Correct behaviour, but a
second "Run all" in quick succession stops the notebook. Not changed; worth a sentence in the
notebook or a finer timestamp if it bites. Also, the run id's config hash includes the rate limits,
so the same experiment on the free and the paid tier gets different run ids.

**Next.** Show the notebook at the next meeting and record the answers to agenda items A to I in
`docs/DECISIONS.md`. When the paid key arrives, run Part 7 once, then Part 6.

---

## 2026-11-21 — The pipeline runs in Google Colab, as meeting 1 asked.

**Goal.** Act on meeting 1: the supervisors asked for implementation to start and for the project to
run in Google Colab. Make the existing pipeline installable there, and build a notebook to show at the
next meeting.

**Done.**
- `pyproject.toml`: `requires-python = ">=3.11"`, and numpy no longer capped below 2.0
  (`docs/DECISIONS.md` I30, which widens S12).
- `.github/workflows/ci.yml`: the check job runs on Python 3.11 and 3.13.
- `notebooks/run_in_colab.ipynb`: clones and installs the repository in Colab, keeps results and the
  response cache on Google Drive, runs the whole method offline on `configs/mini.yaml`, then a live
  `compare` on *Macbeth* and *Henry VIII* showing the profile, a passage beside its rewrite with the
  changed function words highlighted, and the FWED arithmetic, then the same command again from the
  cache. It drives the CLI rather than re-implementing anything, so what runs in Colab is what the
  tests cover.
- `README.md` (Colab section and badge), `CLAUDE.md` section 4, `docs/MEETINGS.md` (meeting 1 and the
  next agenda), `docs/STATUS.md`, `docs/RESULTS.md` F-12.
- Outside the repository: a Phase B specification, in English and in Hebrew.

**Verified.**
- **617 tests pass on Python 3.13** (numpy 2.5.5, pandas 3.1.1) and **on a fresh 3.11 install**
  (numpy 2.4.6, pandas 3.1.1), which is what CI resolves now that numpy is uncapped. `ruff check`,
  `ruff format --check` and `mypy src` clean.
- The notebook executed end to end on 3.13 with a live key in 2 minutes: 70 corpus checks; the mini
  run's tau 0.0517 with `mini_beta` suspicious, the same as on 3.11; 6 of 6 live rewrites usable; the
  notebook's own FWED, 17 edits over 189 function words = 0.0899, equals the pipeline's recorded
  0.089947; the rerun issued no calls and reproduced every delta.

**Decided.** I30. The notebook paces the free tier itself (`FREE_TIER`) instead of changing
`configs/default.yaml`, because the runs of record are planned on a paid key.

**Surprised by.** Colab's newest runtime is already Python 3.13, not 3.12, and numpy 1.26 has no 3.13
build, so the numpy cap alone would have broken installation. And the free tier caps input tokens at
250,000 a minute: three 503s on a 70,000-token profile request, each retried in full, used the whole
minute's quota (F-12).

**Next.** Show the notebook at the next meeting and record the answers to agenda items A to I in
`docs/DECISIONS.md`.

---

## 2026-08-29 (tenth) — The first real calls, and what only they could tell us.

**Goal.** A key arrived. Close M9: make real calls and produce the measured comparison the milestone
has been waiting on since 2026-08-16.

**Done.**
- Installed the `gemini` extra (`google-genai 2.20.0`) and created `.env`. `uv` needs
  `--link-mode=copy` inside OneDrive; the default hardlink fails with `os error 396`.
- `src/mmlsa/llm/providers/gemini.py`: model table replaced with the current families, every
  `reasoning` value **measured against the service** rather than read off documentation. Default model
  is now `gemini-3.5-flash`.
- `src/mmlsa/pipeline/rewrite.py`: `is_refusal`, anchoring the refusal-marker scan to the opening of a
  response. New `rewrite.validation.refusal_scan_chars`, wired through `config.py`, `compare.py`,
  `orchestrator.py` and `configs/default.yaml`.
- `src/mmlsa/llm/runner.py`, `llm/base.py`, `providers/{fake,replay,_live}.py`: providers carry
  `sends_requests`, and the runner does not rate limit a backend that issues none.
- `configs/default.yaml`: 4 requests per minute at concurrency 1, sized to the measured free tier.
- Four new tests in `tests/unit/test_rewrite_validation.py`. `docs/DECISIONS.md` I27, I28, I29;
  `docs/OPEN_QUESTIONS.md` Q14 partly answered, Q15 and Q16 raised; `docs/RESULTS.md` F-09, F-10, F-11.

**Verified.**
- **617 tests pass in 43 seconds.** `ruff check`, `ruff format --check`, `mypy src` clean. All seven
  configs resolve.
- **M9's acceptance artifact exists:** `runs/compare-20260829T1247-s20260731/summary.md`, two models on
  ten identical chunks. `gemini-3.5-flash` 7/10 usable, delta 0.0516, latency 2814 ms;
  `gemini-3.1-flash-lite` 10/10, delta 0.0323, 3098 ms. Neither needed cleaning on any chunk.
- Re-running the comparison issues nothing new: profile and eight rewrites came back `cached` (R3).
- The refusal fix checked against the two real responses it wrongly rejected: both now accepted, at
  content retention 0.988 and 0.962.

**Decided.**
- **`gemini-3.5-flash` as the model of record, `gemini-3.1-flash-lite` recommended for the runs**
  (I28, F-11). Not on the delta — a lower delta is not a better model — but because it completed every
  chunk, altered layout least, and did not insert words. `gemini-3.5-flash` inserted "yfaith" into a
  passage, which is content the original did not have being measured as style.
- **The refusal scan is anchored to the opening** (I27) rather than the whole response, with the
  window in config and 0 restoring the old behaviour.
- **Rate limiting follows the provider, not the config file** (I29). Fixing it in `configs/mini.yaml`
  would have been a trap in the other direction, since `compare -m gemini:...` selects a live model
  while still reading that file.

**Surprised by.** Four things, and the first two change the plan.

1. **The configured model could not be called at all.** `gemini-2.5-flash` returns 404 to any project
   created after its cutoff — "no longer available to new users". It is still listed by
   `models.list()`, so the catalogue is not the authority on what a key can reach. Every model
   capability in the table is now measured, because the documentation was not load-bearing.

2. **The free tier is 20 requests per day per model**, not just 5 per minute. The per-minute wall was
   loud and immediate; the daily wall arrived quietly, after the day's twentieth call, and it is the
   one that matters. M10 needs ~750 rewrite calls and M12 ~7,500, so the free tier gives about five
   weeks for the former and a year for the latter. **This is now the project's blocking decision**, and
   the answer is probably billing: the whole remaining project is under 20 dollars at flash pricing.

3. **The refusal check was discarding lines of dialogue.** Two chunks came back full-length, in style,
   with content retention above 0.96, and were rejected as refusals — because a character says "I will
   not kiss thee" and, elsewhere, "Keep it, I cannot eat it". The markers were matched as substrings
   anywhere in the response, and they occur in the *original* too, so the check was not reading the
   model at all. The damage is the manner of the loss: chunks were dropped **as a function of their
   content**, so what survived was a biased sample of the creation. 612 offline tests never caught it
   and could not have — we wrote the pathological responses ourselves, and we wrote refusals that look
   like refusals. It took one real play's dialogue.

4. **The mini fixture actively misled.** On it, the model produced a *contrastive* profile — "Creation
   1 employs archaic diction, while Creation 2 modernizes" — and then wrote three versions of every
   passage under headings, blowing every length check with ratios up to 11.6. It looked like a broken
   prompt. On real text, same code, same prompts: single profile, clean rewrites, length ratio within
   1 per cent, zero responses needing cleaning. Three deliberately dissimilar short fixtures are not a
   rehearsal for a single-author corpus. Kept as Q15 anyway, because a `k`-bin of the real corpus could
   in principle provoke the same shape and it would not fail loudly.

**Next.** The billing decision (see `docs/STATUS.md` Next actions). Nothing downstream can start until
it is settled. Then Q10, then M10 with `--dry-run` first.

---

## 2026-08-16 (ninth) — M9's harness: the comparison as an artifact, not an afternoon.

**Goal.** M9's deliverable needs a key. Its *tooling* does not. Build the thing that produces the
acceptance artifact so the milestone is one command when a key arrives.

**Done.**
- `src/mmlsa/pipeline/compare.py` and `mmlsa compare`. Every candidate rewrites the **same**
  deterministically selected chunks; the command writes `summary.md` (the written comparison),
  `comparison.csv`, `summary.json`, `profiles/`, `calls.jsonl`, and `rewrites/` — one file per
  passage with every model's version beneath it.
- `tests/integration/test_compare.py`, 19 tests over the mini corpus with the offline provider.
- `docs/ARCHITECTURE.md` section 8, `docs/TESTING.md` section 7, `docs/PLAN.md` M9, `docs/STATUS.md`.

**Verified.**
- 612 tests pass (was 593). `ruff`, `ruff format`, `mypy` clean. 97 per cent on `compare.py`.
- Run end to end against `configs/mini.yaml` with three candidates, two offline and one live: plan
  printed, `--yes` issued 15 calls, artifacts written, the live candidate recorded as unavailable
  with the install command in its message while the other two were measured.
- Re-running the same comparison issues nothing: every ledger line comes back `cached` (R3).

**Decided.** Three, all about not producing a confident-looking empty table.

- **The sample is round-robin across creations, not a flat draw.** The creations differ in length by
  an order of magnitude, so a flat sample of ten would come almost entirely from the longest one. A
  model that handles verse and prose differently should be visible at M9, not at M12.
- **`compare` prints its plan and issues nothing without `--yes`** — the opposite default from `run`.
  `run` is aimed at a configuration whose cost has already been approved; `compare` multiplies that
  cost by the number of candidates, and profile extraction sends the whole configured corpus to every
  one of them.
- **A candidate that cannot be built is recorded, not raised.** With one key in hand, two candidates
  out of three failing to construct is the normal case, and stopping the comparison would mean the
  one that works is never measured. The failure appears in `summary.md` with the command that fixes
  it.

**Surprised by.** Nothing broke, which is worth writing down for a different reason: the module is
about 220 lines and almost all of it is composition — `select_sample` and the artifact writing are
the only new logic. Chunking, profile extraction, the rewrite request, the four validation checks,
FWED, the cache, the ledger and the runner were all reused as they stand. That the M9 harness could
be assembled rather than written is the return on M3 through M8 having been built as separable
pieces, and it is the strongest evidence so far that the architecture in `docs/ARCHITECTURE.md`
section 3 was worth the cost of the interfaces.

One thing it did make visible: the delta is **not** a quality score, and a table of deltas invites
reading it as one. A model that changes nothing scores near zero, a model that paraphrases freely
scores high, and neither is what the method wants. `summary.md` says so above the table, because the
person reading it at a meeting will not have read this file.

**Next.** Still the key. `pip install -e ".[gemini]"`, `GEMINI_API_KEY` into `.env`, then
`python -m mmlsa compare --config configs/mini.yaml -m gemini:gemini-2.5-flash --chunks 10`.

---

## 2026-08-16 (eighth) — CI had been red since M5, for one reason, and nobody looked.

**Goal.** Check whether CI passed on the M9 push. It had not — and neither had the four pushes
before it.

**Done.**
- `src/mmlsa/settings.py`: `RESERVED_ENV_VARS`, so `MMLSA_ALLOW_LIVE` is not parsed as a config key.
- `tests/unit/test_config.py`: a regression test for it, and one asserting a genuinely unknown
  `MMLSA_` key still raises, so the fix did not weaken I18.
- The documented quality gate is now `MMLSA_ALLOW_LIVE=0 pytest -q` in `CLAUDE.md`,
  `CONTRIBUTING.md` and `STATUS.md`.

**Verified.**
- The failing CI environment reproduced locally in one command:
  `MMLSA_ALLOW_LIVE=0 pytest tests/unit tests/contract tests/integration tests/data` — 30-plus
  failures and 21 errors before the fix, all green after.
- **CI run `31909369972` on `0659e98`: `check` success, `validation` success, every step.** The first
  green run this project has had.
- 593 tests pass locally with the variable set and without it.

**Decided.** The `MMLSA_` prefix serves two purposes — configuration overrides and process control —
and the loader now knows which names are which. Rejecting an unknown key stays the right behaviour
for a typo (I18); a reserved name is not a typo.

**Surprised by.** Three things, and the third is the one that matters.

1. **The bug was in the guard rail, not in the code it guards.** `MMLSA_ALLOW_LIVE` exists to stop
   tests reaching a real provider. Setting it broke every test that builds a configuration, because
   `env_overrides` collects every `MMLSA_*` variable and `canonical_key_path` correctly refuses a key
   that matches no field. Two correct behaviours, one collision.

2. **It was invisible locally by construction.** A developer's shell does not set the variable, so
   the suite ran in an environment CI never uses and CI ran in one no developer ever tested. Both
   were "the test suite passes" and only one of them was true.

3. **Five milestones were reported done on a red CI, and `CONTRIBUTING.md` requires "tests pass in
   CI" as clause 2 of its own definition of done.** `STATUS.md` carried "CI green pending first push"
   from M0 to M9 without anyone re-reading it after the first push happened. The rule this project
   already had — *never report a milestone as done without the command output that proves it* — was
   followed for the local suite and not for the thing the rule names. A gate nobody reads is not a
   gate. Checking CI is now part of the definition of done in prose, not just in principle.

**Next.** Unchanged: a key. `pip install -e ".[gemini]"`, `GEMINI_API_KEY` into `.env`, then the ten
rewrite calls of M9.

---

## 2026-08-16 (seventh) — M9 part one: the three live backends, still without a key.

**Goal.** M9's deliverable is a measured comparison of candidate models, which needs an API key we do
not have. Its prerequisite is code, which we do. Build the three backends the book names so the
milestone can start the moment a key exists, and keep every test offline (R5).

**Done.**
- `src/mmlsa/llm/providers/_live.py`: what the three share — keys from the environment at construction
  only, optional-SDK loading, HTTP-status failure classification, and the refusal of an empty
  completion.
- `src/mmlsa/llm/providers/{gemini,openai,anthropic}.py`, each with a model table.
- Registered all three; `PLANNED` and the "not until M9" error are gone.
- `tests/contract/test_live_providers.py`: 61 tests against stub SDKs registered in `sys.modules`.
- **Three configured-but-dead settings now do something.** `.env` was never loaded by anything, so a
  key placed where `README.md` says to put it would never have been seen; `llm.temperature` never
  reached a request; `llm.timeout_seconds` never reached a client.
- The dry run now plans against the configured model's real context window and names the model.

**Verified.**
- `pytest`: **592 passed** (was 527). `ruff check`, `ruff format --check`, `mypy src` all clean.
  98 per cent coverage on `llm/providers/`, 100 per cent on `_live.py`.
- Importing the registry imports no vendor SDK — checked in a subprocess, since it is a property of a
  fresh interpreter.
- Constructing any live provider without its key raises before any client is built.
- The dry run for the full corpus: 11 profile calls on a one-million-token model, **56** on a
  128,000-token one. Before this session both reported 11.

**Decided.** Three, recorded as `docs/DECISIONS.md` I24, I25 and I26: an empty completion is a
failure rather than an empty rewrite; each provider carries a model-capability table; the SDKs' own
retry loops are switched off because `Runner` owns retrying.

**Surprised by.** Four things, in ascending order of how quietly they would have hurt.

1. **`python-dotenv` was a declared dependency that nothing called.** `README.md` and `STATUS.md` both
   tell a new contributor to put their key in `.env`. Nothing read it. The first live call would have
   failed with "no API key" while the key sat in the file the documentation named — and the obvious
   next move, doubting the key, would have been the wrong one. `find_dotenv(usecwd=True)` matters
   here: the plain `load_dotenv()` searches from the *calling module's* directory, which for an
   installed package is not where the user is standing.

2. **The specification pins a parameter that several current models refuse.** `temperature = 0` is
   named in both `SPEC.md` and `PROMPTS.md`. Several current models — including the Anthropic ones we
   would compare — reject the parameter with a 400 rather than accepting and ignoring it, so a
   spec-faithful request is a failed request. Raised as `docs/OPEN_QUESTIONS.md` Q14 rather than
   absorbed. Worth noting that the book already anticipates the underlying problem in section 8 and
   prescribes the mitigation we are relying on: average over `M` runs, pin the version, log every call.

3. **Reasoning tokens are charged against the output budget.** On the current models `max_tokens`
   bounds the model's own deliberation *and* its answer together. A rewrite call with a 2,048-token
   budget can spend the lot thinking and return an empty string — and it is a successful HTTP 200.
   This is a configuration away from being the next item, which is the one that would really have hurt.

4. **An empty completion would have been the perfect false positive.** An empty rewrite shares no
   function words with its source, so FWED returns 1.0 — the maximum the metric can produce. A refusal,
   a safety block, or the budget exhaustion above would each have pushed a creation toward the
   suspicious set for a reason having nothing to do with its author, with no exception, no warning, and
   a perfectly healthy-looking run directory. That is the same shape as the `FakeProvider` bug in the
   entry below and the front-matter bug two entries below it: **the failures that matter in this
   project are the ones that produce a plausible number rather than an error.** It is now a recorded
   failure and the chunk is excluded.

**Next.** A key. `pip install -e ".[gemini]"`, `GEMINI_API_KEY` into `.env`, then
`python -m mmlsa run --config configs/mini.yaml --dry-run`, then ten rewrite calls read by hand
against `docs/TESTING.md` section 7 — above all, whether the model is quietly modernizing spelling,
which would inflate every delta uniformly and look like a working method while measuring nothing.

---

## 2026-08-15 (sixth) — M8: the orchestrator. The pipeline is finished.

**Goal.** Turn six steps into one command: the `M`-run loop, noise injection, and an immutable run
directory.

**Done.**
- `src/mmlsa/pipeline/noise.py`: deterministic selection of one foreign creation per run.
- `src/mmlsa/pipeline/orchestrator.py`: the run loop, the dry-run planner, and every artifact in
  `docs/ARCHITECTURE.md` section 6.
- `mmlsa run` now actually runs, with `--dry-run` and `--run-id`.
- `tests/unit/test_noise_selection.py`, `tests/integration/test_orchestrator.py`.

**Verified.**
- `pytest`: **527 passed**. `ruff`, `ruff format`, `mypy` all clean. 96 per cent coverage on the
  orchestrator, 100 per cent on noise selection.
- `python -m mmlsa run --config configs/mini.yaml` produces a run directory matching the documented
  layout file for file, including `noise_diagnostics.csv` listing exactly `M - 1` distinct creations.
- Two runs with the same config and seed produce byte-identical `scores.csv` in different
  directories, and the second issues zero provider calls.
- A completed run refuses to be overwritten; an interrupted one resumes.
- **The dry-run planner predicts the call count exactly**, asserted by test. That is what makes it
  safe to approve a wide job from the plan alone.

**Decided.**
- Chunking happens **once**, not once per run. Steps 2 and 4 have no model call and no randomness, so
  the chunks are identical across runs; re-chunking would imply a dependence that does not exist.
- A run is "complete" when its manifest records an end time. A directory without one is an
  interrupted run and may be resumed; one with it is a result and is never touched again.

**Surprised by.** Two things, both found by running the thing rather than by reasoning about it.

1. **`FakeProvider` returned a constant profile, which silently defeated noise injection.** The M7
   entry below predicted that the `M` runs would be identical without noise. They turned out to be
   identical *with* noise too: injecting a foreign creation changed the extraction prompt, so a new
   call was made, but the fake ignored its input and returned the same profile, so every rewrite
   prompt in run 2 was byte-identical to run 1 and hit the cache. The whole `M`-run apparatus ran and
   measured nothing, and the artifacts looked perfectly healthy.

   The fix is one line of intent: derive one figure in the fake profile from the prompt hash. Per-
   creation standard deviations are now non-zero and `test_the_runs_actually_differ` asserts it. The
   general lesson is that a test double which is *deterministic* is not automatically
   *discriminating*, and the difference is invisible until something downstream depends on it.

2. **`configs/poc.yaml` named five creations that do not exist.** It was written before the corpus
   was assembled, using identifiers like `macbeth` where the corpus has `the_tragedy_of_macbeth`. The
   dry run refused it. Had `load_corpus` silently ignored unknown identifiers — the obvious lenient
   choice — the proof of concept would have run on an empty subset and reported a threshold over
   nothing.

**Next.** M9, and it needs an API key. Everything that can be built offline is built.

---

## 2026-08-15 (fifth) — M7: Step 3, rewriting, and the pipeline closes

**Goal.** Build Step 3 and the response handling that protects the measurement, then wire all six
steps together to check the seams fit.

**Done.**
- `src/mmlsa/pipeline/rewrite.py`: cleaning (fences, preamble), the four specified validation checks,
  batched retries, per-creation failure accounting, and `to_chunk_deltas` as the seam into Step 5.
- `src/mmlsa/utils/text.py`: fence stripping, shared with Step 1 rather than duplicated.
- `tests/unit/test_rewrite_validation.py`: one test per pathological response.
- `tests/integration/test_pipeline_end_to_end.py`: all six steps over the mini corpus, no provider.

**Verified.**
- `pytest`: **488 passed**. `ruff check`, `ruff format --check`, `mypy src` all clean. 96 per cent
  coverage on `rewrite.py`.
- Every pathological response named in `docs/TESTING.md` triggers its expected branch: empty,
  whitespace-only, fence-only, four refusal forms, half length, double length, full paraphrase,
  preamble, fence, fence-plus-preamble. And an unchanged copy of the input is **accepted**.
- The mini corpus runs end to end: three creations, two runs, 15 calls, a threshold with
  separability 0.893 and no flags.

**Decided.**
- Content retention is the **overlap coefficient over content-word types**, not Jaccard and not over
  tokens. Types because the question is whether the subject matter survived; overlap rather than
  Jaccard because a rewrite that legitimately adds a few words should not be penalised for the
  addition. Requiring token frequencies to survive would forbid the very rewriting the method asks
  for, since frequencies are the style signal.
- Retries are **batched by round** rather than serial per chunk, so concurrency survives a retry.

**Surprised by.** Two things, one a defect and one a hole in the test strategy.

1. **The preamble pattern in our own specification does not match "here's".** It reads
   `here (is|'s)`, with a space before the group, so it matches "here 's" and misses the contraction
   — which is the commoner of the two openings. Corrected in `docs/SPEC.md`, recorded as
   `DECISIONS.md` I23. What makes this worth dwelling on is the failure mode: an unstripped preamble
   does not raise anything. It is measured as part of the passage and inflates that chunk's delta,
   which is precisely the false positive the validation exists to prevent. A defect in the guard is
   worse than no guard, because it is invisible.

2. **With `FakeProvider` and no noise, the `M` runs are byte-identical by construction.** Same
   corpus gives the same profile, which gives the same rewrite prompts, which hit the cache. The
   end-to-end test duly reports a per-creation standard deviation of exactly zero. That is correct
   behaviour and not a bug, but it means run-to-run variation is currently exercised structurally
   and not numerically. **M8's tests must inject noise**, which is what makes the profile differ
   between runs offline. Noted in `docs/PLAN.md` under M8 so it cannot be forgotten.

Also worth recording: on the mini corpus the direction of the measurement is right. `mini_alpha`,
written with older function-word usage, scores lowest (0.0123); `mini_beta`, the same scene in modern
usage, scores highest (0.0413). `FakeProvider` substitutes modern forms for older ones, so a text
already in the older register needs the least change. That is a sanity signal, not a result.

**Next.** M8: the orchestrator, the `M`-run loop, deterministic noise selection, immutable run
directories, and `mmlsa run` actually running. `docs/PLAN.md` calls this the point at which the
pipeline is finished and everything after it is measurement.

---

## 2026-08-15 (fourth) — M6: Step 1, profile extraction

**Goal.** Build Step 1: take the whole corpus, pack it into as many calls as the context window
allows, extract a partial profile from each, and merge them into one.

**Done.**
- `src/mmlsa/prompts/`: the book's six templates as versioned files, plus rendering, profile
  serialization and the version map that feeds the cache key.
- `src/mmlsa/utils/tokens.py`: token estimation and deterministic first-fit-decreasing packing of
  whole creations.
- `src/mmlsa/pipeline/profile.py`: extraction, the merge call, structured parsing with a free-text
  fallback, and the per-run artifact record.
- `tests/fixtures/mini_corpus/`: three short locally authored texts, plus `mini_sources.yaml`, so
  `configs/mini.yaml` actually resolves. The loader now honours `corpus.dir` and supports texts with
  no Gutenberg origin.

**Verified.**
- `pytest -q`: **435 passed**. `ruff check`, `ruff format --check`, `mypy src` all clean.
- All four M6 criteria: a merged profile with the six keys is produced from the mini corpus under
  `FakeProvider`; packing is identical across invocations and independent of input order; no
  creation is split across calls; every rendered pipeline prompt passes the neutrality scan.
- A built wheel contains all six templates and `versions.json`, so the prompts survive packaging.
- Real corpus: 1,437,851 estimated tokens, `k = 3` calls at a one-million-token window. Recorded as
  `docs/RESULTS.md` F-00b.

**Decided.**
- **Creation identifiers are not rendered into the extraction prompt.** The creations are numbered
  positionally and the packing record maps positions back to identifiers. A title is as much of a
  cue as an author's name, and this is the specific way a neutral template could have leaked.
- **An unparseable profile response falls back to free text rather than failing the run.** The
  book's literal form is free text anyway, so a formatting slip is not worth losing a run over. The
  fallback is logged so it is visible rather than silent.
- **Locally authored fixtures declare `gutenberg_id: null`.** Inventing identifiers for them would
  put numbers that look like provenance into the manifest.

**Surprised by.** The neutrality test found a leak in **our own code**, not in a template.

Two `src/` docstrings named a historical period: one in `utils/tokens.py` explaining why the token
estimate is conservative, one in `distance/tokenize.py` explaining why apostrophes survive. Both were
written as helpful context and both are exactly what R1 forbids, because the claim being defended is
that the method transfers to any author's corpus.

Worse, the forbidden-term list only caught one of them. It listed the three-word form of the period
name, so the two-word form went straight through. The list has been widened. The lesson is that a
guard rail is only as good as its list, and the list needs the *shortest* form of a term, not the
most complete one.

**Next.** M7, Step 3 rewriting: the chunk rewrite worker, preamble stripping, the four validation
checks and the retry policy. The templates exist already; what is missing is the response handling,
and that is where a refusal or a chatty preamble would otherwise become a large delta and manufacture
a false positive.

---

## 2026-08-15 (third) — M5: the LLM layer

**Goal.** Build the provider seam, the cache, the ledger and the runner, so that every later
milestone can be developed and tested without an API key.

**Done.**
- `src/mmlsa/llm/base.py`: `LLMRequest`, `LLMResponse`, the `LLMProvider` protocol, and the error
  taxonomy the runner reasons about (transient, permanent, cache miss).
- `cache.py`: content-addressed store, three modes (`live`, `replay`, `refresh`), atomic writes.
- `ledger.py`: append-only `calls.jsonl` with the full rendered prompt and response, a schema
  validator, and a summarizer.
- `runner.py`: bounded-concurrency execution, a token-bucket rate limiter for both the request and
  the token budget, `tenacity` retries with exponential backoff and full jitter, and deterministic
  result ordering by `(creation_id, chunk_index)`.
- `providers/`: `FakeProvider`, `ReplayProvider`, and a registry. The three live backends are
  deliberately absent until M9 and fail with a message naming that milestone.
- CLI: `mmlsa cache stats` and `mmlsa cache verify`.

**Verified.**
- `pytest -q`: **383 passed**. `ruff check`, `ruff format --check`, `mypy src` all clean.
- Coverage on `src/mmlsa/llm/`: **97 per cent**.
- All six M5 acceptance criteria, individually:
  the contract suite passes for both providers; the same request twice issues one provider call;
  bumping `prompt_schema_version` forces a new call; `replay` mode raises on a miss; every ledger
  line validates and cache hits are logged too; and a run killed after 17 of 40 calls, restarted
  with the same run id, issues exactly 23, with a third invocation issuing none.

**Decided.**
- `prompt_schema_version` lives on the request, not in global configuration (`DECISIONS.md` I21), so
  editing one template invalidates only that template's entries rather than the whole cache.
- The cache key excludes `tag` (`DECISIONS.md` I22). The tag says what a call is for, not what was
  asked, and including it would charge twice for one answer.
- A cache write that loses a race is a success, not an error (`DECISIONS.md` I20).

**Surprised by.** Two things.

1. **Concurrency plus content addressing produces a genuine write race, and Windows fails it.**
   Identical prompts give identical keys by design — the same passage can occur in two creations,
   and every retry re-enters the same key — so parallel workers collide on one entry. The loser of
   the rename gets a `PermissionError`. Found by the ordering test, not in production, because that
   test happened to build jobs whose prompts did not vary by creation. The fix is small: if the
   destination exists afterwards, the write succeeded. The near miss is the interesting part — had
   the test used realistic prompts, this would have surfaced during the first wide run instead.

2. **How much of the design is load-bearing for resumability, and how little of it is code.** There
   is no checkpoint mechanism to test. Resume falls out entirely of consulting the cache before each
   call, which is why `docs/DECISIONS.md` I1 calls it the highest-leverage decision in the codebase.
   The resume tests are the only evidence that the property actually holds, so they are written
   against behaviour (call counts) rather than against implementation.

**Next.** M6, Step 1 profile extraction: token estimation, deterministic bin packing of whole
creations, `k` extraction calls and the merge call. Note that the corpus measures 1.065 million
words, so the multi-call path is the normal one, exactly as `docs/DECISIONS.md` I3 anticipated.

---

## 2026-08-15 (second half) — M2: the corpus

**Goal.** Assemble the 49-creation corpus and the three auxiliary sets, and make their integrity
checkable by a command.

**Done.**
- `data/corpus_sources.yaml`: all 49 creations with Gutenberg identifiers and the paper's own title
  for each, plus a 9-text noise pool, a 7-text held-out set and 3 mixture sources.
- `src/mmlsa/corpus/`: `gutenberg.py` (fetch, strict boilerplate stripping), `normalize.py` (ingest
  normalization and front-matter removal), `loader.py` (sources, disjointness, fetch, load),
  `manifest.py` (build and verify).
- CLI: `mmlsa corpus fetch` and `mmlsa corpus verify`.
- The 49 normalized creations and `data/manifest.json` are committed. Raw downloads are cached under
  `data/_raw/`, which is git-ignored.
- Tests: `test_normalization.py`, `test_manifest_verify.py`, `test_corpus_integrity.py`,
  `test_set_disjointness.py`.

**Verified.**
- `python -m mmlsa corpus verify`: **70 checks passed**, no warnings.
- 49 creations, **1,065,092 words**.
- `pytest -q`: **291 passed**. `ruff check`, `ruff format --check`, `mypy src` all clean.
- Milestone M3's two deferred corpus-wide properties now pass over the real texts: the full-coverage
  round trip at P = 200, 400 and 600, and `delta(x, x) == 0` over all 2,600-odd chunks, with zero
  degenerate chunks. M3 is closed.

**Decided.**
- **Which Gutenberg edition family.** The paper gives titles only. The 1500 series was reconstructed
  as the source because it is the only one containing every unusual entry in the paper's list
  (Pericles, The Rape of Lucrece, The Two Noble Kinsmen, Sir Thomas More, Locrine, Mucedorus). Where
  Gutenberg holds a duplicate, the entry matching the series' modernized format was taken, so an
  original-spelling quarto is not mixed into a modernized corpus. Raised as Q12.
- **Locrine and Mucedorus** are concatenated into one creation to preserve N = 49, matching the
  paper. Raised as Q13.
- **Noise texts must be creation-scale**, 10,000 to 60,000 words, enforced by a test. A noise text is
  added to the corpus *before* profile extraction, so The Faerie Queene at 472,000 words would have
  been a third of the corpus and would have rewritten the profile rather than perturbed it.

**Surprised by.** Four things, and the plan predicted the shape of all of them when it said this was
the milestone most likely to be underestimated.

1. **The paper has no Gutenberg identifiers at all.** `docs/DATA.md` assumed they were in it. They
   are not; it says only that the texts come from Gutenberg. The whole edition mapping had to be
   reconstructed and is now a documented assumption rather than a transcription.

2. **Two identifiers recalled from memory were simply wrong**, and checking every one against the
   Gutenberg catalogue caught both: 18268 is a Bliss Carman poetry collection, not Dekker's
   *Shoemaker's Holiday*, and 60287 is a Finnish novel, not *Gorboduc*. Neither would have failed
   loudly. They would have quietly become "foreign text" in a robustness experiment.

3. **Eyeballing the normalized files by hand found a real bug**, which is exactly what `docs/PLAN.md`
   said to budget time for. The scene lists and cast lists were surviving, because the first
   "ACT I" in these files is a contents entry rather than the play, and the rule was anchoring on
   it. Rewritten to anchor on the cast list, which sits between the contents and the body. It fires
   on 46 of 49; the three it skips are the poems, which have neither. 14,395 words of apparatus
   removed. **No test caught this** — `corpus verify` passed the whole time. Reading the files did.

4. **The corpus is 1.065 million words against a documented estimate of 0.9 to 1.0 million.**
   Measured rather than assumed or tolerated: speaker prefixes are 6.7 percent of it, stage
   directions 2.8, headings 0.6, and the spoken text is 956,416 words, inside the estimate. The
   sanity band was corrected to bound the quantity actually being measured. Recorded as `RESULTS.md`
   F-00, which also gives Q4 the number it previously lacked.

**Next.** M5: the provider protocol, cache, ledger and runner. Read `docs/ARCHITECTURE.md` section 4
first. `FakeProvider` has to produce non-trivial deterministic rewrites, or every downstream delta is
zero and the integration tests prove nothing.

---

## 2026-08-15 — Phase B kickoff: repository, environment, continuity docs

**Goal.** Turn the approved Phase A specification into a working repository and start the build.

**Done.**
- Cloned `eliranmeleh/Multi-Modal-LLM-Style-Analysis` (previously held only `book/` and
  `presentation/`) and copied the Phase B specification kit into it: `CLAUDE.md`, `docs/` (13 files),
  `configs/` (7 files), `pyproject.toml`, `.github/workflows/ci.yml`, `.gitignore`, `.env.example`,
  `LICENSE`, `CITATION.cff`, `CONTRIBUTING.md`.
- Added the continuity documents: `docs/STATUS.md` (live board), this file, and `docs/MEETINGS.md`.
- Provisioned Python 3.11 through `uv` into `.venv`.
- Created the package skeleton `src/mmlsa/` with the Typer entry point.

- Built **M0** (package skeleton, Typer CLI, test layout, CI fixes), **M1** (config model, `extends`
  resolution, config hashing, four-layer precedence, structured logging), **M3** (chunking, the
  function-word tokenizer, FWED with the private-use-area sequence Levenshtein, the distance
  registry, the versioned 127-entry word list) and **M4** (aggregation, exact Otsu, the `skimage`
  cross-check, a Gaussian-mixture fallback, bimodality diagnostics, `scores.csv`, `threshold.json`
  and the three figures).
- 227 tests, written before or alongside each implementation.

**Verified.**
- `docs/SPEC.md` checked line by line against the approved book
  (`Project_Book_Phase_A.docx`, 17 July 2026): sections 4.1, 4.3, 4.6, 4.7, 4.8, 4.9, and the two
  prompt templates in 5.2. No drift found. The spec is a faithful transcription and remains the
  contract.
- `ruff check .`, `ruff format --check .` and `mypy src` all clean.
- `pytest -q`: 227 passed. Coverage 91 percent overall; on the modules where a bug is silent,
  `tokenize` and `score` at 100, `chunking` 95, `fwed` 95, `classify` 92.
- `python -m mmlsa config validate`: all seven shipped configs resolve, including the two-level
  `extends` chains.
- `python -m mmlsa run --config configs/poc.yaml --dry-run` resolves and prints the plan without
  touching data.

**Decided.**
- Python 3.11 is provisioned with `uv` rather than relaxing `requires-python` to admit the machine's
  system 3.12. The book's tools table names 3.11 and examiners read it, so the environment matches the
  document instead of the document being edited to match the machine. Recorded as `DECISIONS.md` I19.
- Provider order: Gemini first, on the free tier, because it has the largest context window (the
  profile step packs whole creations) and the book names it first among the candidates. `llm.provider`
  is one config key, so the eventual model-choice decision at M9 costs nothing to change.
- Override keys are matched against the model's field names case-insensitively (`DECISIONS.md` I18).
  Found by a failing test: `MMLSA_RUN__M` was being lowercased to `run.m`, and the two specified keys
  that are single uppercase letters, `chunking.P` and `run.M`, were therefore unreachable from the
  environment. Unknown override keys now raise instead of being ignored.
- The book's visual bimodality check is also computed numerically (`DECISIONS.md` I17), as Otsu's
  separability and the gap at the split in standard deviations. Both are config keys, not constants.

**Surprised by.** Three things, all recorded rather than patched over.

1. **The function-word list has no wh-adverbs.** `when`, `where`, `why`, `how` are absent from the
   v1 composition in `docs/DATA.md` section 5.1, although `while`, `since` and `then` are present.
   The documentation's own worked example in section 5.3 assumed `when` was in the list and gave
   `3/7 = 0.4286`; the list as specified gives `3/6 = 0.5`. The example was corrected to match the
   list, because 5.1 is the normative text and the list is versioned for exactly this reason.
   Raised as `OPEN_QUESTIONS.md` Q10. **This must be settled before M10** — changing the list changes
   every delta ever computed.

2. **The Otsu cross-check cannot compare the two thresholds numerically**, which is what the spec
   asks for. Both implementations pick the same split but report `tau` at different points inside the
   gap: the exact form at the midpoint, `skimage` at the centre of the last bin below the split. The
   difference is half the gap width, so a *cleaner* separation looks like a *worse* disagreement. The
   check now compares which gap the two split at. Raised as `OPEN_QUESTIONS.md` Q11.

3. **The binned threshold really does move a label.** On a clean two-cluster example, `skimage`
   returns a value fractionally below the largest lower-class score, which pushes that creation into
   the suspicious set. This is direct empirical support for `DECISIONS.md` I2 and is worth a sentence
   in the Phase B report: with 49 points, `nbins` is not a harmless default.

**Next.** M2. Extract the 49 titles and Gutenberg identifiers from `fqaf009.pdf` into
`data/corpus_sources.yaml`, then fetch, normalize and build the manifest. Then close out M3 by
re-running its two corpus-wide properties over the real texts.
