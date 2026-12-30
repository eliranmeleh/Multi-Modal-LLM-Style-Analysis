<FIGURE: Braude College of Engineering logo>

**Braude College of Engineering, Software Engineering Department**

# Capstone Project Phase B

## Multi-Modal LLM Style Analysis

### Detecting Misattributed Creations in the Shakespeare Corpus through LLM-Based Style Normalization

| | |
|---|---|
| **Project code** | 26-2-R-6 (course 61999, Research track) |
| **Students** | Eliran Melihov, Miron Hanukaiev |
| **Supervisors** | Dr. Renata Avros, Prof. Zeev Volkovich |
| **Git repository** | https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis |

The repository holds Book A (`book/Project_Book_Phase_A.pdf`), this Book B (`docs/book/`), the
poster (<LINK: poster>) and the demo video (<LINK: demo video>), together with the code, the corpus,
the configurations and the recorded runs.

*Draft of 30 December 2026. The results are in Section 7; what is still open is marked `<TBD>`.*

---

## Contents

1. [Abstract, background and problem definition](#1-abstract-background-and-problem-definition)
2. [General description of the research](#2-general-description-of-the-research)
3. [The implemented solution](#3-the-implemented-solution)
4. [The research process](#4-the-research-process)
5. [Tools and technologies](#5-tools-and-technologies)
6. [Challenges, decisions and reasons](#6-challenges-decisions-and-reasons)
7. [Results and conclusions](#7-results-and-conclusions)
8. [Lessons learned](#8-lessons-learned)
9. [Meeting the research metrics](#9-meeting-the-research-metrics)
10. [Use of AI tools](#10-use-of-ai-tools)
11. [References](#11-references)
12. [Appendices](#12-appendices)

---

## 1. Abstract, background and problem definition

### 1.1 Abstract

Whether every creation attributed to William Shakespeare is his alone has been debated for over a
century. Computational stylometry has approached the question mainly with trained classifiers, which
need a pool of comparison authors and return scores a literary scholar cannot inspect. This project
develops a complementary method that is unsupervised and zero-shot. A large language model (LLM) reads
the whole corpus and writes a style profile without being told whose corpus it is (Step 1). Every
creation is cut into chunks of `P` words (Step 2), which the LLM rewrites to match the profile while
keeping their content (Step 3). The Function-Word Edit Distance (FWED) between a chunk and its rewrite
measures how much its style had to change (Step 4). The distances are averaged per creation and over
`M` independent runs, of which runs 2 to `M` each add one foreign "noise" creation to the profiled
corpus (Step 5), and an exact form of Otsu's threshold splits the scores into authentic and suspicious
(Step 6). The running corpus is the 49 creations studied by Volkovich and Avros (2025).

In Phase B we implemented the method as a tested Python package that stores every model answer and can
replay any run exactly, with a Google Colab notebook that shows it step by step. In the run of record on all
49 creations, nine score above the threshold, seven of them apocryphal plays, and so do both injected
foreign texts. The labels are stable across the runs (success metric 1 passes), and rewriting toward the
extracted profile changes a chunk far less than rewriting toward the model's own idea of the author
(success metric 2 passes, p = 6.3e-15). Only one of the five consensus collaborations is flagged (success
metric 3 fails), and agreement with the prior study is low (Cohen's kappa 0.135). Twenty further runs with
chunks of 800 words keep the same nine and add three creations at the edge of the threshold; there the
stability metric fails, by one short poem. Of the four validation checks, calibration and noise robustness pass and
the other two fail: six of eight reserved texts are classified correctly, and passages of Marlowe spliced into a work
raise its score without making it suspicious. The method therefore ranks most whole works by other hands high,
not all, and does not find a co-author's share within a play. The
gap at the threshold is narrow, so the result reads best as a ranking with a clear top group. Old
spelling, as we expected from the files, and a scene in French and moved passages, which we found by
reading the rewrites, also raise a score; none of them changes the nine.
The run of record reproduces byte for byte from its recorded answers.

### 1.2 Background

Since shortly after Shakespeare's death, scholars have asked whether the creations attributed to him
are his alone. Hypotheses range from other sole authors (Francis Bacon, Christopher Marlowe, Edward de
Vere) to collaboration with John Fletcher, Thomas Middleton or Marlowe. Collaboration is now part of
mainstream attribution: the New Oxford Shakespeare of 2016 credits Marlowe as co-author of the Henry
VI plays (Taylor and Egan, 2017).

Computational stylometry measures features of writing, such as function-word frequencies, sentence
lengths and n-grams, to identify an author's habits. Mosteller and Wallace (1964) established the
field with their analysis of the disputed Federalist Papers, and Stamatatos (2009) surveys its modern
methods. Function words (articles, pronouns, auxiliaries, prepositions, conjunctions) are especially
informative: they carry little content, writers use them without deliberate choice, and their
patterns differ between individuals.

### 1.3 Problem definition

Computational work on the question has relied on classifiers: from the Impostors method (Koppel and
Winter, 2014), which asks whether a disputed text is consistently closer to the target author than to
a pool of "impostor" texts by other authors, to the Deep Impostor method of Volkovich and Avros (2025)
on the same 49-creation corpus that we use. These methods work, but they share three limits:

1. They need an external corpus of comparison authors, assembled anew for every target author.
2. They train one or many classifiers (over a hundred in the Deep Impostor study), so they are not
   zero-shot.
3. Their scores are opaque: they cannot tell a literary scholar, in stylistic terms, why a creation
   was flagged.

**The problem.** Given a corpus `W` of `N` creations attributed to one author, most of them assumed
authentic, produce for each creation a continuous score in `[0, 1]`, a label (authentic or
suspicious) and a confidence diagnostic, and for the corpus a threshold `tau`, the suspicious set and
a sorted scatter plot of all `N` scores. The procedure must be unsupervised and zero-shot: no
impostor texts, no training, and no author name, period or dialect cue in any prompt or in the code.
In the running case `N = 49`.

### 1.4 Related work

**Function words.** From Mosteller and Wallace (1964) onward, function-word statistics have been
central to attribution (Stamatatos, 2009). Our metric stays in that tradition but measures change
rather than frequency: how many of a passage's function words a model had to alter.

**Deep Impostor.** Volkovich and Avros (2025) split each creation into 50-word batches, train a CNN or
a fine-tuned BERT (Devlin et al., 2019) to discriminate between pairs of impostors, turn each creation
into a signal of classifier outputs, and compare, score and partition the signals with dynamic time
warping, Isolation Forest and K-medoids clustering. The CNN variant flags 15 of the 49 creations,
including the co-authorship cases of Henry VI and Timon of Athens; 8 of them are flagged by the BERT
variant as well (their Table 9).

**LLMs and authorship.** Huang et al. (2024) use an LLM for zero-shot authorship verification with
explanations; Miralles-González et al. (2025) measure style transferability from an LLM's
log-probabilities, without rewriting. Closest to our approach, Icard et al. (2026) have three LLMs
rewrite French literary texts in the style of Proust, Céline and Yourcenar and treat the embedding
dispersion between original and rewrite as a stylistic distance. We differ in using an interpretable
function-word distance and in targeting a corpus that may contain texts by other hands. The known risk
is memorization: the corpus is almost certainly in every major model's training data, so a model may
reproduce what it remembers instead of following the profile; the control experiment tests this.

**Thresholds.** Isolation Forest (Liu et al., 2008), used in the prior study, assumes rare outliers;
here the suspicious creations are roughly 30 per cent of the corpus, a second population. For a
one-dimensional score with two groups, Otsu's method (Otsu, 1979) chooses the threshold that maximizes
the between-class variance, with no free parameter.

## 2. General description of the research

### 2.1 Research question

*Can a large language model, used as a style-normalization engine and given no author name, no
comparison authors and no training, separate the creations that a corpus's dominant author wrote
alone from those written wholly or partly by other hands, with a score that reads in plain stylistic
terms?*

A passage already in the corpus's dominant style should change little when a model rewrites it into
that style, and a passage by another hand should change more; the size of the change, measured on
function words, is the score. Three success metrics, fixed in Book A before any measurement, turn the
question into checks (Section 9): labels reproducible across independent runs; a profile that
contributes beyond the model's memorized idea of the author; and at least four of the five firmest
consensus co-authorship cases classified suspicious.

### 2.2 Goals

The goals are those of Book A: an unsupervised, zero-shot authorship-anomaly detection pipeline driven
by LLM-based style normalization; results that literary scholars can read, traceable to each chunk and
to the words that changed; a benchmark against published stylometry on the same corpus, reporting
agreement and disagreement in both directions; a method that transfers to any author's corpus, with
nothing author-specific in the code; and an open-source, reproducible implementation.

### 2.3 The experiments

Book A plans five stages and four validation checks, which our plan numbers E1 to E7. Each has a
configuration file and a command, and every reported number comes from a saved run directory.

| Stage (Book A) | Exp. | Question | Decides | State, 30 Dec 2026 |
|---|---|---|---|---|
| 1. Proof of concept, five plays | E1 | Do the scores separate known cases? | The prediction in `configs/poc.yaml` | Three pilots (7.2) |
| 2a, 2b. Stability; chunk length `P` | E2, E3 | Do labels hold across runs and across `P`? | Success metric 1 | Measured (7.3 to 7.5) |
| 3. Full corpus, all 49 | E4 | Which creations are suspicious? | Success metric 3; agreement with the prior study | Measured (7.3, 7.5) |
| 4. Purification (optional) | | Only if `tau` is unstable | | Not started |
| 5. Control: profile against "in the author's style" | E5 | Does the profile matter, or only the model's memory? | Success metric 2 | Measured (7.4) |
| Validation checks (Book A 4.9) | E6 | Calibration, noise, held-out texts, synthetic mixture | The conditions of Book A 4.9 | Measured (7.4) |
| Comparisons | E7 | Which distance and classifier separate best? | Reported side by side | Measured (7.4, 7.5) |

Book A presents FWED and Otsu's method as one option among several, the "multi-modal" view of style in
the project's title, which E7 tests on recorded rewrites at no model cost. Negative results are reported
as prominently as positive ones, and nothing is tuned toward agreement with the prior study.

### 2.4 Target audience and applications

- **Literary scholars and digital humanists**: a score reads as the share of function words that had
  to change, traceable to its chunks and to the substitutions made (`you` to `thou`).
- **Stylometry researchers**: an unsupervised baseline on the corpus of the prior study.
- **Researchers who continue the work, the supervisors and the peer examiner**: a package that runs on
  another author's corpus by configuration alone (Appendix 2) and reproduces every reported number by
  replay (Appendix 1).

Potential applications are screening any body of texts attributed to one author for creations by
other hands, as a ranking to be read by an expert, and teaching stylometry with a measure that needs no machine-learning background.

## 3. The implemented solution

### 3.1 Overview

The method is a Python package, `mmlsa`, with one command-line program. Steps 1 and 3 call the
language model; Steps 2, 4, 5 and 6 are deterministic and tested against exact values. Every model call
goes through one runner, which consults a content-addressed cache before calling a provider and records
the call in a ledger, and every run writes an immutable directory.

```
configs/<experiment>.yaml --> Config (validated, inherited, hashed into the run id)
                                  |
                       orchestrator: for run i = 1 .. M
                          corpus W  (+ one noise creation if i >= 2)
                          Step 1  profile extraction ---> Runner --> cache --> provider
                                  profile source check (stops the run if one creation dominates)
                          Step 2  chunking into P-word chunks (once per job, no model call)
                          Step 3  rewrite every chunk ---> Runner --> cache --> provider
                                  cleaning, validation, bounded retries
                          Step 4  FWED(original, rewrite) for every chunk (no model call)
                       Step 5  mean over chunks, then over the M runs; spread across runs
                       Step 6  exact Otsu threshold, cross-check, bimodality, borderline band
                                  |
                       runs/<run_id>/  snapshot, profiles, chunks, rewrites, deltas,
                                       scores.csv, threshold.json, figures, calls.jsonl
```

### 3.2 Code structure

| Part of `src/mmlsa/` | Responsibility (Appendix 2 gives the detail) |
|---|---|
| `cli.py`, `config.py`, `settings.py` | Commands; configuration with inheritance, overrides and a hash |
| `corpus/` | Gutenberg download or supplied file, cleaning, checksummed manifest |
| `chunking.py`, `distance/` | Step 2; Step 4 (tokenizer, FWED, metric registry) |
| `pipeline/` | Steps 1, 3, 5 and 6, the profile source check, noise selection, the orchestrator |
| `llm/` | Provider protocol, cache, ledger, runner; Gemini, OpenAI, Anthropic, fake and replay providers |
| `prompts/` | Book A's prompt templates, versioned |
| `experiments/`, `reporting/` | Control, validation checks, sweep; tables, figures, report, release, reproduction |

### 3.3 The six steps as implemented

**Step 1, style profile.** The extraction prompt is Book A's, verbatim, plus a request for a JSON
object whose six keys mirror its six bullets (vocabulary, pronouns, verb forms, sentence structure,
punctuation, other). Creations appear as "Creation 1", "Creation 2" and so on, without titles, since a
title is as much a cue as an author's name. Whole creations are packed deterministically into as few
calls as fit in 70 per cent of the model's context window; when more than one is needed, a merge call
keeps only the patterns the partial profiles share, an addition Book A leaves implicit (open question
Q1). A source check then stops the run if the profile describes a single creation (Section 6.6).

**Step 2, chunking.** Each creation is cut into consecutive chunks of `P` words (default 400), every
word in exactly one chunk; the last, shorter chunk is kept as it is. With `chunking.min_chunks` set, a work
too short to give that many chunks is chunked as if written out several times in a row (Section 6.10).

**Step 3, rewriting.** The rewrite prompt is Book A's, verbatim, with the profile rendered as labelled
lines in a fixed order. After a conversational preamble and code fences are removed, a rewrite is
accepted only if it is non-empty, does not open with a refusal absent from the passage itself, has
0.60 to 1.60 times the original's word count, and keeps at least half of the original's content-word
types. A
failure is retried up to twice; a chunk that still fails is left out of its creation's mean and
counted, and a creation with more than 2 per cent failed chunks is marked unreliable. A rewrite
identical to the original is valid and scores 0.

**Step 4, Function-Word Edit Distance.**

```
delta(c, r) = lev( FW(c), FW(r) ) / max( |FW(c)|, |FW(r)| )
```

`FW(x)` keeps, in order, the words of `x` found on a fixed, versioned list of 127 modern and Early
Modern English function words (articles, pronouns with `thou` and `thee`, relatives and
demonstratives, forms of *be*, *have* and *do* with `hath` and `doth`, modals, prepositions,
conjunctions, negations, quantifiers). The text is first Unicode-normalized and case-folded, dashes
between words become spaces, and punctuation is stripped from token edges except apostrophes (`'tis`
survives). `lev` is the Levenshtein distance between the token sequences, computed with
`python-Levenshtein` over an injective mapping of function words to private-use Unicode characters and
checked against a pure-Python reference. "Do you know what he does when the night comes?" rewritten as
"Dost thou know what he doth when the night comes?" has three substitutions among six function words:
`delta = 0.5`.

**Step 5, aggregation.** A creation's run score `s_i(w)` is the mean of its chunk deltas; its final
score is the mean over the `M` runs, and their sample standard deviation is its confidence diagnostic.
A length-weighted mean is reported beside it as a sensitivity check (Q3).

**Step 6, threshold.** In the exact form of Otsu's method, the between-class variance
`w0 * w1 * (mu0 - mu1)^2` is evaluated at each of the `N - 1` splits of the sorted scores, and `tau` is
the midpoint of the best gap; a score above `tau` is suspicious. The binned `scikit-image` threshold
runs alongside as a cross-check. Book A's visual check, that `tau` falls in a visible gap, is computed
as Otsu's separability and the gap width in standard deviations; failing either flags the run, with a
two-component Gaussian mixture as the fallback. Creations within 0.01 of `tau`, or whose spread across
runs crosses it, are reported as borderline.

### 3.4 Independent runs and noise injection

Run 1 profiles the plain corpus. Each of runs 2 to `M` (default `M = 3`) adds exactly one different
foreign creation from a pool of 29 plays and prose works by other authors, among them Webster, Dekker,
Greene, Massinger, Dryden and Sidney, chosen deterministically by the seed and never accumulated. Noise
texts are creation-sized (10,000 to 60,000 words), so that one intruder perturbs the profile rather
than replaces it. The noise creation is scored only as a diagnostic, excluded from `tau` and from the
suspicious set; a working pipeline should place it above `tau`. Setting `noise.enabled` to false gives
the variant without added noise that Phase B compares.

### 3.5 Cache, ledger, replay and run directories

A request's cache key is a SHA-256 hash of the provider, model, temperature, output limit, response
format, prompts and template version, plus the run index from run 2 and the retry round from the
second retry (Section 6.4). In `live` mode a miss calls the provider and stores the answer; in `replay`
mode a miss is an error, never a request. The ledger, `calls.jsonl`, records every call, cache hits
included, with prompt, response, model version, tokens and time. Hence an interrupted run restarted
with its run id skips every answered call; a repeated or rescored run sends nothing; and, since Steps
2, 4, 5 and 6 are pure functions of the stored answers, a recorded run replays byte for byte with no
key and no network.

A run directory, named `<UTC date>T<HHMM>-<config hash>-s<seed>`, holds the resolved configuration, the
code version it started from, the profiles and their source check, chunks, rewrites, per-chunk deltas,
`scores.csv`, `threshold.json`, the noise diagnostics, three figures and the ledger. A finished run is
never overwritten (the report redraws its figures from the tables into `reports/`), and an interrupted one resumes only under the configuration and code it started
with (Section 6.7).

### 3.6 Experiment and reporting code

Every experiment command prints its planned calls and tokens and makes no call without `--yes`.

- `compare` (M9): the same chunks rewritten by each candidate model.
- `experiment control` (M13): about 300 stratified chunks rewritten under the run-1 profile (Mode A)
  and under "rewrite in `<author>`'s style" (Mode B), validated identically, with the statistics of
  success metric 2 (Section 9). The author's name comes from the configuration; Mode B is the only
  prompt in the system that contains it.
- `experiment sensitivity` (M11): one run per `P`, each of the `M` runs thresholded on its own scores,
  stability and `P`-sweep tables, and a recommended `M`.
- `experiment calibration | mixture | heldout | noise` (M14): the four checks, reusing a finished run's
  profiles and `tau`. The mixture check replaces 800 consecutive words in three authentic creations
  with Marlowe; the held-out check scores eight reserved texts, four works by Shakespeare outside the 49
  and four works by Jonson, Kyd, Marlowe and Bacon; the noise check compares runs with and without
  noise. `pytest tests/validation -q` replays every recorded check in one command, as Book A promises.
- `report`, `release`, `reproduce` (M15): the final report, judged against consensus cases and prior
  findings that the pipeline never reads; an archive holding exactly the cached answers a run used;
  and a replay that compares `scores.csv` and `threshold.json` byte for byte.

### 3.7 The Colab notebook

`notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` installs the repository in Google Colab, verifies the
corpus, runs the method offline on a three-text example, then makes a live comparison on Macbeth and
Henry VIII that shows the profile, a passage beside its rewrite with the changed function words
highlighted, and the FWED arithmetic; it repeats this from the cache at no cost and can run Stage 1.
The key stays in Colab Secrets and the answers on Google Drive. Its Part 7 replays the run of record
from the run's archive, at the run's own commit, with no request to the model, and then shows the
experiments of Sections 7.4 and 7.5 from their committed files.

### 3.8 Testing and quality gates

The tests have five layers: unit tests of every deterministic function against exact values;
integration tests of whole runs and experiments on a three-text corpus with the fake provider;
contract tests of every provider, the live ones against stub SDKs; corpus-integrity tests; and the
validation replays. Property-based tests check FWED's symmetry and range, and full coverage and
`delta(x, x) = 0` hold over every chunk of the real corpus. Guard rails fail the build if an author or
title appears in `src/` or a forbidden term in a pipeline prompt. No test calls a real model. GitHub
Actions runs `ruff`, `mypy` and the tests on Python 3.11 and 3.13 on every push. <TBD: the number of tests on `main` at submission.>

## 4. The research process

### 4.1 Order of work

We followed one rule: build and test everything deterministic before anything touches a model API, so
that the first real run is not the first integration test. Each milestone has an acceptance criterion
and counts as done only when it passes, in CI as well as locally.

| Milestone | Content | State, 30 Dec 2026 |
|---|---|---|
| M0 to M8 | Repository, configuration, corpus, chunking, FWED, Otsu; providers, cache, ledger; Steps 1 and 3; `M` runs with noise | Done, August 2026 |
| M9 | First real calls; model comparison | Done, 29 August (F-09 to F-11) |
| M10 | Stage 1, proof of concept | Three pilots (F-15 to F-17) |
| M11 | Stage 2, stability and `P` sweep | Measured (F-03, F-04); extended to 800 words and 20 runs (F-24, F-26) |
| M12 | Stage 3, full corpus | The run of record, 16 December (F-21) |
| M13, M14 | Control experiment; four validation checks | Control, calibration and noise pass (F-06, F-22, F-08); held-out and mixture fail (F-27, F-07) |
| M15 | Report, release, reproduce | The run of record reproduces byte for byte (F-19) |
| M16, M17 | Distances and classifiers; purification (only if `tau` is unstable) | M16 measured (F-25, F-30); M17 not started |

### 4.2 From an offline pipeline to the first pilot (August to November)

After Book A we transcribed its method into a frozen specification and built M0 to M8 ahead of the
semester. By M8 the pipeline ran end to end with a deterministic stand-in model, and two runs of one
configuration gave byte-identical scores. The first live calls, on 29 August, showed four things no
offline test could: the configured model could not be called, the free tier allowed only a few requests,
the refusal check discarded lines of dialogue, and the profile enumerated the creations instead of
describing their shared style.

At the first Phase B meeting (11 November) the supervisors asked us to proceed with the implementation
and to run it in Google Colab. We delivered a notebook on 21 November, priced every remaining
experiment from dry runs with a token model that predicted the live calls within 0.5 per cent (F-13), and
moved to a prepaid key with automatic top-up off. On 24 November we ran Stage 1 as a pilot. Its
prediction failed, and its artifacts showed why: the profile described only A Yorkshire Tragedy, the
first play of the input, and every play had been rewritten toward it. Nothing in the scores or figures
showed this; only reading the profile did. We recorded the finding, added a check that stops such a run
after Step 1, and measured a remedy, smaller extraction bins, on the same five plays (F-16). On 4
December, with no meeting scheduled, we adopted the recorded proposals as team decisions (I42 to I47)
and sent them to the supervisors for confirmation. No answer is recorded, so they stand as team decisions.

### 4.3 The paper's own corpus and the run of record (December)

At the second meeting, on 9 December, Prof. Volkovich gave us the files the 2025 paper analysed and
asked for results on the whole corpus first, with corrections after (I48, I49). We read the 51 files one
by one before using them (Section 6.9). The first run of record followed on 15 December. The review of
the corpus, finished only afterwards, then found the author's name in three poems' by-lines, an editor's
notes inside Arden of Feversham, and foreign texts that were up to 59 per cent editors' matter. We
corrected the files through reviewed pull requests, agreed that a paid run waits for review, and
repeated the run on 16 December (F-21). The control experiment, the calibration check, the noise check
and the Stage 2 sweep were made around it (F-03, F-04, F-06, F-08, F-22).

### 4.4 More runs and longer chunks (from 23 December)

At the third meeting Prof. Volkovich found three runs too few, and odd that the labels did not depend on
the chunk length. He asked for chunks of 800 words, for any text that this leaves with too few chunks
to be written out several times, and for 30 runs. We made ten runs that evening and had 20 by
the next day, each with a different foreign text, which required adding 20 texts to the noise pool
without changing the runs already recorded (I52, I53). Section 7.5 gives the result.

### 4.5 How we worked as a team

Every task is an issue with its own branch, and every change reaches `main` through a pull request that
the other student reviews; review points are numbered and marked as a fix, a joint decision or a
question. Decisions are recorded with their reason in `docs/DECISIONS.md`, findings with their run ids in
`docs/RESULTS.md`, and each working session ends with a log entry recording what surprised us.
<TBD at submission: how many pull requests were merged, each reviewed by the other student.>

## 5. Tools and technologies

| Tool | Use in the project |
|---|---|
| Python 3.11 (3.12, 3.13 supported), `uv` | Implementation language and environment; 3.11 is Book A's version, 3.13 what Colab runs |
| Typer, Pydantic, PyYAML | The command line, `python -m mmlsa`; the validated, hashed configuration |
| NumPy, pandas, SciPy | Aggregation, tables, statistics (paired t-test, Wilcoxon signed-rank) |
| python-Levenshtein | The edit distance inside FWED |
| scikit-image, scikit-learn | The binned Otsu cross-check; Gaussian mixture, K-medoids and Isolation Forest for the comparison (I51) |
| Matplotlib, Seaborn | Figures |
| Google Gemini API | The pipeline's LLM, `gemini-3.1-flash-lite`; the OpenAI and Anthropic adapters are tested against stub SDKs only |
| pytest, hypothesis, ruff, mypy | Tests, including property-based ones; linting, formatting and type checking |
| Git, GitHub, GitHub Actions | Issues, reviewed pull requests, CI on every push, release archives |
| Google Colab and Drive | The notebook environment; durable storage for saved answers |

## 6. Challenges, decisions and reasons

Each item gives the problem, the decision and the reason. Identifiers refer to `docs/DECISIONS.md` (I),
`docs/OPEN_QUESTIONS.md` (Q) and `docs/RESULTS.md` (F).

**6.1 Models that disappear or reason.** *Problem:* the configured model, `gemini-2.5-flash`, answered
the first live call with "no longer available to new users", and its replacement later vanished too
(F-09, F-13). Several models reject `temperature = 0`, and on models that reason before answering, a
rewrite can spend its whole output budget on reasoning and return nothing (Q14, Q16). *Decision:* choose
from what the account can reach, keep a table of measured model capabilities, hold reasoning at the
lowest value, and treat an empty answer as a failure (I24, I25, I28). *Reason:* an empty rewrite would
score the maximum distance and push its creation toward "suspicious" without any error.

**6.2 The Otsu cross-check compared the wrong thing.** *Problem:* the specification flags a run when the
exact and binned Otsu thresholds differ. Both pick the same split, but one reports the middle of the gap
and the other its lower edge, so the cleaner the separation, the larger the "disagreement" (Q11).
*Decision:* exact Otsu is the classifier, and the cross-check asks whether both split at the same gap
(I2). *Reason:* with 49 scores the number of bins is a hidden parameter.

**6.3 What counts as a function word.** *Problem:* the specified list lacks the wh-adverbs and elided
forms such as `'tis` (Q10); and "There—on" with an em dash stayed one token, which hid `on` from FWED
(F-14). *Decision:* keep the list exactly as specified, as a versioned file (I43), and read dashes
between words as spaces (I34). *Reason:* the list is the measuring instrument, and changing it after
seeing results would be tuning; the dash rule corrects a difference of typography, not of style.

**6.4 Repeated runs that were not repeated.** *Problem:* the cache key lacked the run index, so `M` runs
on identical inputs were served run 1's answers, and the variation the method averages over was zero by
construction. *Decision:* the run index joins the key from run 2 upward (I32), and the retry round
likewise (I33). *Reason:* each run must be an independent sample; leaving run 1's key unchanged kept
every answer already paid for valid.

**6.5 Lines of dialogue taken for refusals.** *Problem:* the refusal check matched markers such as "I
cannot", and plays are full of them, so chunks were discarded according to their content (F-10, #64).
*Decision:* a marker counts only when it declines the task, as in "I cannot rewrite this passage" (I50).
*Reason:* measured on every stored rewrite of the first run of record and every sentence of the corpus
that holds a marker, the rule rejects no dialogue and still catches every refusal form we know. Our own
612 offline tests had missed this, because we had written the test refusals ourselves.

**6.6 A profile of one play.** *Problem:* in the pilot one extraction call over five plays returned a
profile of the first play alone, and Step 3 rewrote every play toward it (F-15). *Decision:* pack at most
76,000 tokens, one to three creations, into an extraction call, so that the merge call keeps only what
they share (I42); and trace the examples each profile quotes to the creations they occur in, stopping
the run before Step 3 if they point at one creation (I37). *Reason:* the failure is invisible in the
scores, and one call decides the profile of a whole run.

**6.7 The same request, a different answer.** *Problem:* the pilot's first extraction request was byte
for byte the one sent three months earlier at `temperature = 0`, yet the answer differed (F-15); and a
resume could continue a run under a changed configuration or code. *Decision:* reproducibility rests on
recorded answers: a release packs the exact answers a run used and `reproduce` replays them (I41); a
resume under another configuration is refused, and under another commit unless it is allowed and recorded
(I31, I36). *Reason:* a hosted model may change behind the same name, and every number must come from one
configuration and one version of the code.

**6.8 Guards that did not guard.** *Problem:* CI was red for one reason through five milestones reported
as done; the fake model ignored the injected noise; and corpus verification passed while cast lists
survived normalization. *Decision:* a green CI is part of the definition of done, the fake model varies
with its input, and the normalized texts were read by hand. *Reason:* the failures that matter here
produce a plausible number, not an error.

**6.9 A corpus folder that needed reading.** *Problem:* the paper's own files were not all clean: two ran
on into a second play the folder also holds separately, one carried some 3,000 words of an editor's
notes, and three opened in ways our rules did not recognise (F-18). *Decision:* commit the folder byte
for byte, and declare for each file that needs it the line where its work begins or ends; the build
refuses any such line not found exactly once. *Reason:* the files are the record of what we were given,
and a declared cut can be checked by a reader where a guessed one could not.

**6.10 Longer chunks and short works.** *Problem:* at 800 words seven works give fewer than 20 chunks,
and A Lover's Complaint only four. *Decision:* a work that gives fewer than 20 chunks is chunked as if
written out several times in a row, and no other work is repeated (I52). Prof. Volkovich asked to repeat
a text only when it has too few chunks; the minimum of 20 is ours. *Reason:* repeating all 49 would
double the cost for works that have enough chunks. The price is a new artifact: where one copy ends and
the next begins the model sometimes moves text, which FWED reads as a large change (#94).

**6.11 What an edition prints.** *Problem:* the supplied files of King Henry VI Part 1 and The Two Noble
Kinsmen are in old spelling. A rewrite modernises "hee" to "he", which FWED counts as a function word
that appeared. We expected this from the files, before the run of record (Q27). *Decision:* keep the files,
and report the scores with the old forms read as modern beside the measured ones. *Reason:* with modern
copies the corpus would no longer be the prior study's files (I48), and a spelling table adds a step that
Book A's distance does not have. *Measured afterwards* (#101): the suspicious creations do not change, but
King Henry VI Part 1 falls from rank 12 to 36, so what looked like a co-authored play close to `tau` was its
spelling. Q27 is still open with the supervisors.

**6.12 Paying for calls.** *Problem:* the free tier could carry Stage 1 but not the corpus, and a Colab
session that kept its answers on the runtime's own disk lost them, so they had to be bought again (F-13,
F-14). *Decision:* a prepaid key with automatic top-up off, a cache on durable storage, and a dry run
with a price before every paid run. *Reason:* a rerun must cost nothing, and a prepaid key stops instead
of overspending.

## 7. Results and conclusions

Every number below comes from `docs/RESULTS.md` and names its finding (F). A score is reproducible from
the run's recorded answers at no cost (Appendix 1).

### 7.1 The corpus and the model

Since 9 December the 49 creations are the reference paper's own files (I48), 1,056,432 words. They differ
from our earlier reconstruction mostly in edition: the median creation's share of function words moved by
0.09 percentage points (F-18).

Two models rewrote the same ten chunks (F-11). Read by hand, both change function words and pronouns and
leave content words alone ("You speak like a green girl" becomes "Thou speakest like a green girl"), and
both move the text toward the profile's archaic forms rather than modernizing it, the direction the method
needs. `gemini-3.5-flash` turned prose into verse and inserted words that were not there, which FWED would
count as style; `gemini-3.1-flash-lite` kept the layout and inserted nothing, and became the model of
record on those grounds, not for its lower mean delta (0.032 against 0.052).

### 7.2 The pilots

Three pilots ran the five proof-of-concept plays. The prediction, written before the first, was that
Macbeth and Hamlet come out authentic and the other three suspicious.

| Pilot | A Yorkshire Tragedy | Henry VIII | Timon of Athens | Macbeth | Hamlet | `tau` |
|---|---|---|---|---|---|---|
| First (F-15) | **0.0565** | 0.0340 | 0.0266 | 0.0288 | 0.0284 | 0.0453 |
| Smaller extraction bins (F-16) | **0.1071** | 0.0674 | 0.0585 | 0.0382 | 0.0366 | 0.0872 |

*Bold: suspicious.* The first pilot fails its prediction, and Timon of Athens scores lowest of all. The
profile, extracted in one call, described A Yorkshire Tragedy alone: the example words it quotes occur 3
times in the original chunks of the other four plays and 218 times in their rewrites. The scores measured
the distance from one play, not from a corpus norm. With smaller extraction bins no merged profile quotes an
example found in one play only, and the five plays fall in the predicted order, though a threshold set on
five scores still separates A Yorkshire Tragedy alone. The third pilot ran without noise (F-17): all three
runs returned the same profile and the same 257 rewrites, so at temperature 0 the runs differ by their
noise creation and not by the model.

### 7.3 The run of record

Run `20261216T1757-ff6f0132-s20260731-full`, 16 December 2026 (F-21): `gemini-3.1-flash-lite` at
temperature 0, `P = 400`, `M = 3`, with The Fatal Dowry injected in run 2 and James the Fourth in run 3;
8,179 calls, none failed, $11.29. No chunk was lost.

**Nine creations are suspicious,** with `tau` = 0.0487: The London Prodigal (0.0867), The Puritan Widow
(0.0864), A Yorkshire Tragedy (0.0845), The Two Noble Kinsmen (0.0703), Sir John Oldcastle (0.0660), Thomas
Lord Cromwell (0.0636), The Merry Wives of Windsor (0.0634), The Merry Devil of Edmonton (0.0562) and King
Henry VIII (0.0518), the last two borderline. Seven of the nine are among the 12 creations the corpus lists
as apocryphal, whose scores are higher than the other 37's (Mann-Whitney, one-sided, AUC 0.903, p = 1.7e-5);
this was not planned in advance. Both injected foreign texts are above `tau`.

**The boundary is not sharp.** The gap at the split, between King Henry VIII and Troilus and Cressida
(0.0456), is 0.34 standard deviations, under the 0.5 we require, so the bimodality check raised a flag.
The Gaussian-mixture fallback gives the same nine. Figure 1 shows all 49 scores.

**Success metric 1, stable labels: pass.** With each run thresholded on its own scores, none of the 30
judged creations changes label, and 44 of all 49 keep one. The runs rank the creations alike (Spearman 0.86),
while their levels differ: a run's level moves with its profile and its noise text.

**Success metric 3, the consensus cases: fail, 1 of 5.** King Henry VIII is suspicious (rank 9); King Henry
VI Part 1 (12), Timon of Athens (22), King Henry VI Part 2 (37) and Part 3 (42) are not. The mean over
chunks does not hide a co-author's share in the last three: under the upper quartile and the 90th percentile
of the chunk deltas they stay at ranks 24 to 43, and no aggregate we tried finds more than 2 of the 5.
Compared scene by scene, Fletcher's scenes of King Henry VIII do not score higher than Shakespeare's
(p = 0.55), and Middleton's of Timon of Athens do (p = 0.007), but a difference that large is common when
the author labels are shifted along the play, so it is a hint and no more (run
`20261228T0947-9582b457-s20260731-aggregates`, #85).

**What the label means for a co-written play.** The method gives a creation one score and one label, and a
co-written play is only partly Shakespeare's. His chunks pull the mean down, so the play can come out authentic
although another author wrote part of it; Prof. Volkovich reads the result this way. That is only part of the
reason. The co-author's text stands out too little even before it is averaged with the rest: Fletcher's scenes do
not score higher, and Marlowe's chunks placed inside other works average below `tau` in every test (7.4). For such
a play, "authentic" means that the difference found was too small, not that Shakespeare wrote all of it.

**Against Volkovich and Avros (2025),** who flag fifteen: both suspicious 4, both authentic 29, only ours 5,
only theirs 11. 33 of 49 labels agree; Cohen's kappa is 0.135.

![Figure 1. Every creation's score in the run of record (left) and in the 20 runs at 800 words (right), as a distance from that run's threshold. Filled: suspicious. The bar spans the runs' own scores.](figures/fig1_scores.png)

*Figure 1. Every creation's score, as a percentage above or below its run's `tau`: the run of record on the
left, the 20 runs at 800 words on the right (Section 7.5). Filled dots are suspicious.*

### 7.4 Experiments on the run of record

| Question | Result | Finding |
|---|---|---|
| Does the profile matter, or only the model's memory? | 300 chunks rewritten twice: mean delta 0.0292 under the profile, 0.0750 under "write like the author". Paired difference -0.0458 (95% CI -0.0567 to -0.0348), two-sided p = 6.3e-15, `d_z` = -0.47. **Success metric 2: pass** | F-06 |
| Does the model repeat itself? | 100 chunks rewritten five times under one profile: 99 vary by at most 0.15 (90 required). **Pass** | F-22 |
| Do labels hold without noise? | None of the 34 non-borderline creations changes label. **Pass.** The median spread between runs falls from 0.0111 to 0.0019, so the noise text causes most of it | F-08 |
| Are texts the profile never saw labelled correctly? | 6 of 8 reserved texts. All four by Shakespeare are authentic. Volpone is flagged (+5%), The Spanish Tragedy too, but only by its old spelling (without it -13%). The Jew of Malta (-19%) and Bacon's Advancement of Learning (-50%) are missed. **Fail** | F-27 |
| Does a foreign passage show inside a work? | 800 words of Marlowe in three works: none rises above `tau`, and the highest chunk is at the passage in 1 of 3. **Fail.** With 800 to 8,000 words Marlowe's chunks score higher than the rest in 8 of 9 texts, and below `tau` in all | F-07 |
| Do labels depend on `P` or `M`? | On five plays, no label moves across `P` from 200 to 600 or across five runs. Scores fall as chunks grow, so they compare only at one `P` | F-03, F-04 |
| Would another distance or classifier do better? | 25 pairs, five distances by five classifiers. None separates the scores better than FWED by more than 0.0014, none finds more than 2 of the 5 consensus cases, and six of the nine are suspicious under all 25 | F-25 |
| Can the run be reproduced? | From a clean checkout and the archived answers, with no key, `scores.csv` and `threshold.json` come out byte for byte | F-19 |

### 7.5 Longer chunks and more runs

On 23 December Prof. Volkovich asked for chunks of 800 words and for more runs, naming 30. Twenty are done
(F-26): run `20261224T0913-0686a34e-s20260731-full`, `P = 800`, each run after the first with a different
foreign creation, and seven short works written out several times to reach 20 chunks (Section 6.10); 30,113
calls, none failed, $74.70.

**Twelve creations are suspicious,** with `tau` = 0.0533: the same nine, and Pericles (12 per cent above
`tau`), King Henry V (8) and Arden of Feversham (5). These three are borderline here and were borderline at
400 words. 46 of 49 labels are those of the run of record, and the ranks correlate at 0.90 (Spearman).

**The list settles at the seventh run** (Figure 2) and is the same at every step up to the twentieth. One run
is not enough: taken alone, the 20 runs flag between 9 and 24 creations. Eight of the nine are suspicious in
all 20, and King Henry VIII in 19.

![Figure 2. The creations flagged when the scores are averaged over the first run, the first two, and so on. Filled: suspicious.](figures/fig2_runs.png)

*Figure 2. The suspicious creations when only the first runs are averaged, from 1 to 20.*

| Check | Result at 800 words, 20 runs |
|---|---|
| Success metric 1 | **Fail.** 1 of 19 judged creations changes label, A Lover's Complaint, a poem of 2,500 words written out six times. In five runs, and in those only, the model moved text in one chunk where a copy ends and the next begins (7.6); without that chunk the poem is below `tau` in all five |
| Success metric 3 | **Fail, 1 of 5**, King Henry VIII. The others are at ranks 16, 31, 43 and 47 |
| Foreign texts | 14 of 19 above `tau`. All for Love, below it, was written in imitation of Shakespeare's style, and Areopagitica, prose by Milton, scores lower than any of the 49: a low score does not show that a text is Shakespeare's |
| Prior study | Both suspicious 6, both authentic 28, only ours 6, only theirs 9; kappa 0.24 |
| Other distances | One that ignores word order keeps the nine and Pericles, drops King Henry V and Arden of Feversham and adds The Comedy of Errors; A Lover's Complaint is then below `tau` in all 20 runs. A distance over all words finds 3 of the 5 consensus cases, but by flagging 22 works, and a random 22 would do so with probability 0.40 (F-30) |

So Prof. Volkovich was right that the labels should react to the chunk length: they do, at the edge only. Until
the supervisors choose, the run at 400 words stays the run of record.

### 7.6 What raises a score without being style

Four causes raise a score and are not an author's hand. None changes the nine creations of the run of record.
We expected old spelling from the files (Q27); the others showed when we read the chunks and compared distances.

- **Moved text.** In 0.25 per cent of the chunks at 800 words the rewrite keeps the function words and
  changes the order of two passages. FWED compares sequences, so such a chunk scores up to 0.87 (#94).
- **Another language.** King Henry V has a scene in French, which the model translates. Without that chunk
  the play falls below `tau`. So it does when its last chunk, 13 words that count as much as a full chunk, is
  weighted by its length (F-28). At 800 words its label rests on two single chunks.
- **Old spelling.** King Henry VI Part 1 falls from rank 16 to 34 at 800 words once "hee" and similar forms are
  read as the modern word, and no label changes (Section 6.11).
- **Printed line numbers.** They do not touch FWED, but raised two plays under a distance that reads every
  token, so that distance now leaves numbers out (F-25).

**The age of a text's English** also moves its score. The rewrite turns `you` into `thou` and `has` into `hath`, so a text
with newer forms has more to change: across the 49 the score correlates with their share in the original at 0.64
(Spearman, 800 words). This is not what makes the ranking. The share alone hardly separates nine apocryphal plays
from the 29 undisputed works (AUC 0.55); the score does (0.97), and with the share taken out it still does (0.98).
It matters near `tau`, where Fair Em and Locrine / Mucedorus, with their older forms, end below it in the borderline band (F-29).

### 7.7 Threats to validity

| Threat | Status |
|---|---|
| Profile contamination: the profile is drawn from a corpus that may contain the texts sought | Stated limitation of the single-round method (Book A) |
| Memorization of the corpus by the model | The model names the plays it is shown (F-14) and once put back lines of a sonnet that its chunk did not hold (F-27); measured by the control experiment (F-06) |
| Answers that change over time | A byte-identical request changed its answer within three months (F-15), and 14 per cent of rewrites within minutes (F-08), so results are reproduced from recorded answers |
| Uniform modernization inflating every delta | Not observed in general: the models archaize (F-11). Observed for the two files in old spelling, as expected (Q27, #101) |
| A profile that describes one creation | Observed (F-15); checked before Step 3, and removed by smaller extraction bins (F-16) |
| Genre and date | Not held fixed: 49 scores share one threshold. The score follows the share of newer word forms, but not only that (F-29) |
| No clear gap between two groups | Observed in every run on the 49, so the labels near `tau` are reported as borderline |

### 7.8 Conclusions

1. **The method ranks most whole works by other hands high, not all.** The top of the ranking is mostly apocryphal plays, and
   it holds after a correction of the corpus, at two chunk lengths, over 20 runs and under 25 ways of
   measuring. Of the reserved texts it misses Marlowe and Bacon, so "authentic" does not mean "by Shakespeare".
   The distance it measures is to the extracted profile, not to the model's memory of the author.
2. **It does not find shared authorship within a play.** Success metric 3 fails in every configuration we
   tried: 1 of the 5 consensus collaborations with our method, and never the 4 required with another distance. Where
   another distance finds more, an edition's spelling or a list of 22 works or more explains it.
3. **It is best read as a ranking with a clear top group.** The gap at `tau` is narrow, so a label near it
   depends on the chunk length and the number of runs.
4. **Agreement with the prior study is low** (kappa 0.24 at best). Both read the same files, so the
   editions are not the reason.
5. **The failures that mattered gave plausible numbers.** A profile of one play, a scene in French and a
   moved passage were all found by reading what the model wrote; no check on the scores named them.
6. **Reproducibility has to rest on recorded answers,** because a hosted model changes behind the same name.

## 8. Lessons learned

**What worked.**

- **Deterministic first.** With the core built and tested before any API call, every surprise of the
  first live runs was about the model, not our arithmetic.
- **One cache in front of every call.** It gave resumability, free reruns and exact replay through a
  single mechanism; after the refusal fix the whole pilot was recomputed with no new call.
- **Writing findings down as they happen**, with run ids, predictions written before the run, and
  negative results recorded as prominently as positive ones. When an early conclusion proved wrong, the
  record shows the correction (F-09, item 4).
- **Reviewed pull requests.** Reading each other's diffs caught real problems before they reached
  `main`, such as a resume rule that would have made its override flag meaningless, and a mixture check
  that could hardly pass on full-length plays (Q21).

**What we would change, and why.**

- **Read the intermediate artifacts first.** The pilot's failure was visible only in the profile. The
  failures that matter here produce plausible numbers, not errors, so every new kind of run should start
  by reading what the model wrote.
- **Test with real material earlier.** Tests built from our own examples could not expose false
  refusals in dialogue, and a three-text fixture misled us about how the model behaves on real text. A
  few live calls on real chunks belong early in the plan.
- **Settle method questions before building ahead.** The function-word question was open from August and
  blocked the run of record until we decided it ourselves on 4 December. A fixed meeting cadence would
  have settled it sooner.
- **Review the data before paying for a run.** The first run of record was made before the review of the
  corpus was finished, and had to be repeated.
- **Ask whether an unexpected score is style at all.** A scene in French and a moved passage each raised
  a play's score, and we found them by reading its chunks. Old spelling did too, and there reading the files
  first told us what to expect (Section 7.6).
- **Treat the provider as changing.** Pin models, measure capabilities instead of trusting
  documentation, and keep saved answers on durable storage from the first call.
- **Check CI, not only the local run.** Five milestones were reported done on a red CI because the two
  environments differed in one variable.

## 9. Meeting the research metrics

The metrics were fixed in Book A before any measurement, and the pass rules of the statistics and checks on
4 December, before any was recorded (I46).

| Success metric (Book A 4.8) | Result | Verdict |
|---|---|---|
| **1. Reproducibility.** Labels stable across the `M` runs for every non-borderline creation; at least 40 of 49 | Run of record: 0 of 30 judged creations changed label, 44 of 49 keep one (F-21). 20 runs at 800 words: 1 of 19 judged creations changed label, A Lover's Complaint, and 27 of 49 keep one (F-26) | **Pass** on the run of record; **fail** at 800 words |
| **2. Profile contribution.** Mode A delta significantly lower than Mode B, paired t-test at `alpha = 0.05` | 300 pairs, mean difference -0.0458, 95% CI -0.0567 to -0.0348, two-sided p = 6.3e-15 (F-06) | **Pass** |
| **3. Agreement with consensus.** At least 4 of Henry VIII, Henry VI Parts 1 to 3 and Timon of Athens classified suspicious | 1 of 5, King Henry VIII, in the run of record and in the 20 runs; at most 2 of 5 under 25 pairs of distance and classifier, and 3 at 800 words with 22 works flagged (F-21, F-25, F-26, F-30) | **Fail** |

Book A words metric 1 as "at least 40 of 49", although only six named creations may vary, which implies 43;
the run of record meets both.

Of the four validation checks of Book A 4.9, calibration (F-22) and noise robustness (F-08) are measured and
pass. Held-out generalization (F-27, 6 of 8 texts, 8 required) and the synthetic mixture (F-07, 0 of 3 works flagged) fail.
We wrote down that we expected both to fail before the first call.

**Was the goal met?** The pipeline is unsupervised, zero-shot, readable down to the changed words and
reproducible byte for byte, and it puts most whole works by other hands at the top of the ranking. It does
not do what metric 3 asked of it, to mark a play as suspicious because another author wrote part of it.

## 10. Use of AI tools

<To be written by the team: which tools were used and briefly how each helped.>

## 11. References

Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional
transformers for language understanding. In *Proceedings of NAACL-HLT 2019* (pp. 4171–4186).

Holdsworth. <TBD: full reference for the Middleton scenes of Timon of Athens used in F-15.>

Huang, B., Chen, C., & Shu, K. (2024). Can large language models identify authorship? *Findings of
the Association for Computational Linguistics: EMNLP 2024*, 445–460.

Icard, B., Sainero, L., Breton, A., Zve, E., & Ganascia, J.-G. (2026). Measuring embedding
sensitivity to authorial style in French: Comparing literary texts with language model rewritings.
arXiv preprint arXiv:2605.10606.

Jowett, J. (Ed.) (2004). *The Life of Timon of Athens*. Oxford University Press (The Oxford
Shakespeare).

Koppel, M., & Winter, Y. (2014). Determining if two documents are written by the same author.
*Journal of the Association for Information Science and Technology*, 65(1), 178–187.

Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. In *2008 Eighth IEEE International
Conference on Data Mining* (pp. 413–422). IEEE.

Miralles-González, P., Huertas-Tato, J., Martín, A., & Camacho, D. (2025). LLM one-shot style
transfer for authorship attribution and verification. arXiv preprint arXiv:2510.13302.

Mosteller, F., & Wallace, D. L. (1964). *Inference and disputed authorship: The Federalist*.
Addison-Wesley.

Otsu, N. (1979). A threshold selection method from gray-level histograms. *IEEE Transactions on
Systems, Man, and Cybernetics*, 9(1), 62–66.

Spedding, J. (1850). Who wrote Shakspere's Henry VIII? *The Gentleman's Magazine*, 34, 115–123.

Stamatatos, E. (2009). A survey of modern authorship attribution methods. *Journal of the American
Society for Information Science and Technology*, 60(3), 538–556.

Taylor, G., & Egan, G. (Eds.) (2017). *The New Oxford Shakespeare: Authorship Companion*. Oxford
University Press.

Volkovich, Z., & Avros, R. (2025). Comprehension of the Shakespeare authorship question through deep
impostors approach. *Digital Scholarship in the Humanities*, 40(1), 308–328.
https://doi.org/10.1093/llc/fqaf009

## 12. Appendices

- **Appendix 1, Reproducibility Guide:** `docs/REPRODUCIBILITY_GUIDE.md` in the repository: the exact
  commands, parameters and expected outputs for reproducing every reported number.
- **Appendix 2, Research Code Guide:** `docs/RESEARCH_CODE_GUIDE.md` in the repository: the structure
  of the code, its dependencies, and how to change parameters, the corpus, the model or the distance.
