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

*Draft of 16 December 2026. The run of record is in Section 7.6; what is still to be measured is marked `<TBD>`.*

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
replay any run exactly, added a Google Colab notebook, and built the code for every planned
experiment. We compared two Gemini models and ran three five-play pilots. The first failed its
prediction because the style profile described only the first play of its input; this led to an
automatic check and to smaller extraction bins, under which the five plays fell in the predicted order.
The third showed that at temperature 0 the model answers an identical request identically, so the `M`
runs differ only by their injected noise creation. We settled the questions the run of record waited on
as a team and sent them to the supervisors for confirmation.
The run of record on all 49 creations, repeated once the corpus review had corrected the files, places
nine above the threshold, seven of them apocryphal plays, and both injected foreign texts above it;
the boundary is not sharp, but a Gaussian-mixture split gives the same nine. The labels are stable
across the three runs (success metric 1 passes), and rewriting toward the extracted profile changes a
chunk far less than rewriting toward the model's own idea of the author (success metric 2 passes,
p = 6.3e-15). Only one of the five consensus collaborations is flagged (success metric 3 fails), and
the agreement with the prior study is low (Cohen's kappa 0.135). The run reproduces byte for byte from
its recorded answers.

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

Book A plans five stages and four validation checks; our Phase B plan numbers the experiments E1 to
E7. Each has a milestone (Section 4), a configuration file and a command. The prediction is written
down before every run, and every reported number comes from a saved run directory.

| Stage (Book A) | Exp. | Milestone | Question | Decides | State, 28 Nov 2026 |
|---|---|---|---|---|---|
| 1. Proof of concept: Macbeth, Hamlet, Henry VIII, Timon of Athens, A Yorkshire Tragedy | E1 | M10 | Do the scores separate known cases? | The prediction in `configs/poc.yaml` | Pilot run (F-15); run of record waits for the supervisors |
| 2a. Run-to-run stability | E2 | M11 | Do labels hold across runs? | Success metric 1 | Code built, not run |
| 2b. Chunk length, `P` from 200 to 600 | E3 | M11 | Do labels hold across `P`? | Labels stable over `P` | **Pass**: no label moves from 200 to 600 (F-04) |
| 3. Full corpus, all 49 | E4 | M12 | Which creations are suspicious? | Success metric 3; agreement with the prior study | Not started |
| 4. Purification (optional) | | M17 | Only if `tau` is unstable | | Not started |
| 5. Control: profile prompt against "in the author's style", about 300 chunks | E5 | M13 | Does the profile matter, or only the model's memory? | Success metric 2 | Code built, not run |
| Validation checks (Book A 4.9) | E6 | M14 | Calibration, synthetic mixture, held-out texts, noise against no noise | The conditions of Book A 4.9 | Calibration **pass** (F-22), noise **pass** (F-08); mixture and held-out not yet run |
| Comparisons | E7 | M16 | Which distance and classifier separate best? | Reported side by side | Measured: none separates better than FWED (F-25) |

Book A presents FWED and Otsu's method as one option among several, the "multi-modal" view of style in
the project's title; E7 re-scores recorded rewrites at no model cost, and agenda item A asks the
supervisors which alternatives to compare. Negative results are reported as prominently as positive
ones, and nothing is tuned toward agreement with the prior study.

### 2.4 Target audience and applications

- **Literary scholars and digital humanists**: a score reads as the share of function words that had
  to change, traceable to its chunks and to the substitutions made (`you` to `thou`).
- **Stylometry researchers**: an unsupervised baseline on the corpus of the prior study.
- **Researchers who continue the work, the supervisors and the peer examiner**: a package that runs on
  another author's corpus by configuration alone (Appendix 2) and reproduces every reported number by
  replay (Appendix 1).

Potential applications are screening any body of texts attributed to one author for creations by
other hands, locating a foreign passage through its per-chunk distances (which the synthetic mixture
check tests), and teaching stylometry with a measure that needs no machine-learning background.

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
Q1). A source check then stops the run if the profile describes a single creation (Section 6.8).

**Step 2, chunking.** Each creation is cut into consecutive chunks of `P` words (default 400), every
word in exactly one chunk; the last, shorter chunk is kept as it is.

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
foreign creation from a nine-text pool of plays and prose by Webster, Dekker, Greene, Massinger,
Shirley, Dryden, Sidney and More, chosen deterministically by the seed and never accumulated. Noise
texts are creation-sized (10,000 to 60,000 words), so that one intruder perturbs the profile rather
than replaces it. The noise creation is scored only as a diagnostic, excluded from `tau` and from the
suspicious set; a working pipeline should place it above `tau`. Setting `noise.enabled` to false gives
the variant without added noise that Phase B compares.

### 3.5 Cache, ledger, replay and run directories

A request's cache key is a SHA-256 hash of the provider, model, temperature, output limit, response
format, prompts and template version, plus the run index from run 2 and the retry round from the
second retry (Section 6.5). In `live` mode a miss calls the provider and stores the answer; in `replay`
mode a miss is an error, never a request. The ledger, `calls.jsonl`, records every call, cache hits
included, with prompt, response, model version, tokens and time. Hence an interrupted run restarted
with its run id skips every answered call; a repeated or rescored run sends nothing; and, since Steps
2, 4, 5 and 6 are pure functions of the stored answers, a recorded run replays byte for byte with no
key and no network.

A run directory, named `<UTC date>T<HHMM>-<config hash>-s<seed>`, holds the resolved configuration, the
code version it started from, the profiles and their source check, chunks, rewrites, per-chunk deltas,
`scores.csv`, `threshold.json`, the noise diagnostics, three figures and the ledger. A finished run is
never overwritten (the report redraws its figures from the tables into `reports/`), and an interrupted one resumes only under the configuration and code it started
with (Section 6.11).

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
  with Marlowe; the held-out check scores seven reserved texts, three Shakespeare plays outside the 49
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
from the run's archive, at the run's own commit, sends no request, and draws the results of Section
7.6; it then shows the four experiments on the run, the twenty runs at 800 words and the comparison of distances and classifiers, from their committed directories. The notebook drives the command-line interface, so Colab runs exactly what the tests cover.

### 3.8 Testing and quality gates

The tests have five layers: unit tests of every deterministic function against exact values;
integration tests of whole runs and experiments on a three-text corpus with the fake provider;
contract tests of every provider, the live ones against stub SDKs; corpus-integrity tests; and the
validation replays. Property-based tests check FWED's symmetry and range, and full coverage and
`delta(x, x) = 0` hold over every chunk of the real corpus. Guard rails fail the build if an author or
title appears in `src/` or a forbidden term in a pipeline prompt. No test calls a real model. GitHub
Actions runs `ruff`, `mypy` and the tests on Python 3.11 and 3.13 on every push. At the time of
writing (28 November 2026), 861 tests pass on the branch that holds every open pull request, with 4
validation replays skipped until recorded. <TBD: the count on `main` at submission.>

## 4. The research process

### 4.1 Order of work

We followed one rule: build and test everything deterministic before anything touches a model API, so
that the first real run is not the first integration test. Each of the eighteen milestones has an
acceptance criterion and counts as done only when it passes, in CI as well as locally.

| Milestone | Content | State, 28 Nov 2026 |
|---|---|---|
| M0 to M4 | Repository, CLI, CI, configuration; corpus; chunking, FWED; aggregation, exact Otsu | Done |
| M5 to M8 | Provider protocol, cache, ledger, runner; Steps 1 and 3; orchestrator, `M` runs, noise | Done: the pipeline is complete |
| M9 | First real calls; model comparison | Done, 29 August 2026 (F-09 to F-11) |
| M10 | Stage 1, proof of concept | Pilot run on 24 November (F-15); run of record waits for Q18 and Q10 |
| M11 | Stage 2, stability and `P` sweep | Measured; the rule for `M` waits for the supervisors (Q28) |
| M12 | Stage 3, full corpus | Not started |
| M13 | Stage 5, control experiment | Code built, not run |
| M14 | The four validation checks | Calibration and noise measured, both pass; mixture and held-out wait for #69 |
| M15 | Report, release, reproduce | Code built; accepted only on the run of record |
| M16, M17 | Distance and classifier comparison; purification (only if `tau` is unstable) | M16 measured on the run of record (F-25); M17 not started |

### 4.2 An early start, offline (August 2026)

After Book A (version of 17 July 2026), we transcribed its method into a frozen specification and, in
August 2026, ahead of the Phase B semester, built M0 to M8. The corpus took the most judgement: the
reference paper lists the 49 titles but no Gutenberg identifiers, so we reconstructed the edition
family and checked every identifier, and reading the normalized files by hand found a front-matter bug
that no test had caught. By M8 the pipeline ran end to end with a deterministic stand-in model, and
two runs of one configuration gave byte-identical scores.

### 4.3 First real calls and the model comparison (M9)

Book A defers the model choice to the proof of concept. After building a comparison harness, we made
the first live calls on 29 August 2026. They showed four things no offline test could: the configured
model could not be called; the free tier allowed only a few requests; the refusal check discarded
lines of dialogue; and the profile enumerated the creations instead of describing their shared style
(F-09 to F-11). With only a Gemini key, M9 compared two Gemini models rather than three providers
(Section 7.3).

### 4.4 Meeting 1 and the Colab notebook

At the first Phase B meeting (11 November 2026) the supervisors asked us to proceed with the
implementation and to run the project in Google Colab. We added
support for Python 3.12 and 3.13, which Colab runs, and on 21 November delivered a notebook that runs
the method step by step (F-12). Miron's review of it on 23 November shaped the second version, which
separates free and paid limits, prices each live part and can run Stage 1.

### 4.5 Costing and moving to a paid key

On 24 November we ran the notebook end to end in Colab, counted every remaining experiment's calls with
dry runs, and priced them with a token model that predicted the live calls within 0.5 per cent (F-13).
The free tier could carry Stage 1 but not the full corpus, so that day we set up prepaid billing with
automatic top-up off, and agreed that M10 runs on the paid tier only.

### 4.6 The M10 pilot

That evening we ran Stage 1 as a pilot, with the function-word list (Q10), the profile prompt (Q15) and
the em-dash question still open, to learn what a full run would show: 1,005 calls in about six minutes
(F-15). Its prediction failed, and on 26 November its artifacts showed why: the profile described only
A Yorkshire Tragedy, the first play of the input, and every play had been rewritten toward it
(Section 7.5). Nothing in the scores or figures showed this; only reading the profile did. We recorded
the finding, added a check that stops such a run after Step 1, and proposed the remedy to the
supervisors (Q18): smaller extraction bins, so that the merge call keeps only what the plays share. It
changes `k`, the number of extraction calls, which the specification sets. A false-refusal defect the
pilot exposed was fixed, and the pilot recomputed from its saved answers with no new call.

### 4.7 Building ahead while waiting

The run of record waited for the answers to Q18 and Q10, and the second meeting was not scheduled.
Meanwhile we built and tested offline everything that did not depend on them: M11, M13, M14 and M15,
replay without an API key, and the two appendices. Each raised questions the specification leaves
open, which went onto the agenda with an interim behaviour and a recommendation (Q19 to Q23). On 28
November we measured the proposed remedy on the five pilot plays (F-16): every merged profile described
what the plays share, and the plays fell in the predicted order. On 4 December, with still no meeting
scheduled, we adopted the recorded proposals as team decisions (I42 to I47, Section 6.14), sent them to
the supervisors for confirmation, and ran the pilot once more without noise (F-17, Section 7.5).

### 4.8 Meeting 2 and the paper's own corpus

At the second meeting, on 9 December, Prof. Volkovich gave us the folder of texts the 2025 paper
analysed and asked us to work on it, to calibrate the parameters, and to produce results on the whole
corpus first, with corrections and further experiments after (I48, I49, Q25). We read the 51 files one
by one before using them (F-18, Section 6.15): two ran on into a second play, one carried an editor's
textual notes, three opened in a way our cleaning rules missed, and one, "text to classify", was The
Sonnets, which joined the held-out set. The corpus now differs from our reconstruction mostly in
edition, and the question of which editions the paper used (Q12, Q13) is closed.

The run of record followed on 15 December, once the team had approved its cost from a dry run (8,264
calls, about $12; it came to $11.26). It took an hour at the paid tier's limits. A network outage on the
computer that ran it failed 65 calls midway; the retry rounds of Step 3 sent each again, and every one
was answered. We packed the run with the answers it used and replayed it from a
clean checkout with no key, which reproduced it byte for byte, and added the replay to the notebook so
the supervisors can watch the whole run in Colab without paying for it again (Section 7.6, F-19).

That run had gone ahead before the review of the corpus was finished. The review then found the
author's name in three poems' by-lines, an editor's notes inside Arden of Feversham, and foreign texts
that were up to 59 percent editors' matter (F-18, F-20), and a validation rule that rejected four
rewrites as refusals when a character said "I cannot" (I50). We fixed all of it through reviewed pull
requests, agreed that a paid run waits for review, and repeated the run of record on 16 December: 8,179
calls, none failed, $11.29 (Section 7.6, F-21). The same evening we ran the control experiment ($0.34)
and the calibration check ($0.49) against it.

### 4.9 How we worked as a team

Since 24 November we follow a written agreement: every task is an issue with its own branch; every
change reaches `main` through a pull request that the other student reviews; review points are
numbered and marked as a fix, a joint decision or a question; and decisions are recorded where they are
made, a supervisor's in `docs/DECISIONS.md` the same day. <TBD at submission: how many pull requests
were merged, each reviewed by the other student, and how many review points they raised.> Findings enter
`docs/RESULTS.md` with their run ids as they happen, and each working session ends with a log entry
recording what surprised us.

## 5. Tools and technologies

| Tool | Use in the project |
|---|---|
| Python 3.11 (3.12, 3.13 supported) | Implementation language; 3.11 is Book A's version and the development baseline, 3.13 what Colab runs |
| `uv` | Provisions Python 3.11 and the virtual environment |
| Typer | The command-line interface, `python -m mmlsa` |
| Pydantic, pydantic-settings, PyYAML | The validated, hashed configuration with inheritance and overrides |
| python-dotenv | Reads API keys from a local `.env`; keys never reach a file the program writes |
| NumPy, pandas, SciPy | Aggregation, tables, statistics (paired t-test, Wilcoxon signed-rank) |
| python-Levenshtein | The edit distance inside FWED |
| scikit-image | The binned Otsu threshold, as a cross-check |
| scikit-learn | The Gaussian-mixture fallback. The comparison classifiers Book A lists for it (K-medoids, Isolation Forest) are implemented for the comparison of M16 (I51) |
| Matplotlib, Seaborn | Sorted scatter plot, histogram, run-variance figure |
| tenacity, tqdm, structlog | Retries with backoff, progress bars, structured logs |
| Google Gemini API (`google-genai`) | The pipeline LLM; `gemini-3.1-flash-lite` is the proposed model of record |
| OpenAI and Anthropic SDKs | Adapters implemented and tested against stub SDKs; not yet used with a key |
| pytest, pytest-cov, hypothesis | All test layers, including property-based tests |
| ruff, mypy | Linting, formatting, static type checking |
| Git, GitHub, GitHub Actions | Version control, issues and reviewed pull requests, CI on Python 3.11 and 3.13, release archives |
| Google Colab, Google Drive, Google AI Studio | Notebook environment; durable storage for results and saved answers; API key, quota and billing |
| Project Gutenberg | Source of the foreign texts; the editions behind the corpus files the supervisors supplied |

## 6. Challenges, decisions and reasons

Each item gives the problem, the decision and the reason. Identifiers refer to `docs/DECISIONS.md` (I),
`docs/OPEN_QUESTIONS.md` (Q) and `docs/RESULTS.md` (F).

**6.1 The configured model did not exist.** *Problem:* the configured model, `gemini-2.5-flash`,
answered the first live call with "no longer available to new users", though the provider's model list
still showed it (F-09); its replacement, `gemini-3.5-flash`, later vanished from the price list and
from our project's model list (F-13). *Decision:* choose from what the account can actually reach,
measure each model's behaviour rather than trust documentation (I28), and name the model in every live
command. *Reason:* the cache key contains the model, so a command that falls back to a retired default
neither runs nor finds its saved answers.

**6.2 Temperature and the model's own reasoning.** *Problem:* the specification fixes
`temperature = 0`, but several current models reject the parameter (Q14); and on models that reason
before answering, reasoning is charged to the output budget, so a rewrite can spend it all and return
nothing (Q16). *Decision:* each provider keeps a table of model capabilities, sends the temperature
where accepted and records its absence where not, and holds reasoning at the lowest permitted value
(I25); an empty answer is a failure, never a rewrite (I24). *Reason:* an empty rewrite would score the
maximum distance, 1.0, and push its creation toward "suspicious" without any error. Every reachable
Gemini model accepts `temperature = 0`.

**6.3 The Otsu cross-check compared the wrong thing.** *Problem:* the specification flags a run when the
exact and binned Otsu thresholds differ beyond a tolerance. Both pick the same split, but the exact
form reports the middle of the gap and the binned form a point just below the lower class's largest
score, so the cleaner the separation, the larger the "disagreement" (Q11). *Decision:* exact Otsu is
the classifier (I2); the cross-check asks whether both split at the same gap, and every value is
recorded. *Reason:* with 49 scores the bin count is a hidden parameter, and on a clean test example
the binned threshold moved one creation across the boundary.

**6.4 A gap in the function-word list.** *Problem:* the specified list lacks the wh-adverbs (`when`,
`where`, `why`, `how`) and elided forms such as `'tis`, while neighbours like `while` and `then` are
present (Q10). *Decision:* implement the list exactly as specified, version it, and ask the supervisors
before any run of record; a change would become a new file, `en_core_v2.txt`. *Reason:* the list is the
measuring instrument. Changing it changes every delta, and changing it after seeing results would be
tuning.

**6.5 Repeated runs that were not repeated.** *Problem:* the cache key lacked the run index, so `M` runs
on identical inputs were served run 1's answers and the run-to-run variation the method averages over
was zero by construction; likewise a second content-validation retry was served the first retry's
failed answer. *Decision:* the run index joins the key from run 2 upward (I32), the retry round from
round 2 upward (I33). *Reason:* each run must be an independent sample; leaving run 1 and the first
retry unchanged kept every answer already paid for valid.

**6.6 Lines of dialogue taken for refusals.** *Problem:* the refusal check matched markers such as "I
cannot" anywhere in a response, and plays are full of them: "I will not kiss thee" (F-10). Anchoring the
check to the opening of the response (I27) was not enough, because a rewrite opens as its passage does:
in the pilot every rejected rewrite was the passage's own words, and Macbeth lost chunks in every run.
*Decision:* a marker counts only when the original passage does not contain it (I35). *Reason:* chunks
were discarded according to their content, which biases a creation's sample. As F-10 notes, 612
offline tests could not catch this, because we had written the test refusals ourselves. The first run
of record found a third form: a chunk that opens mid-line with "cannot forgive", whose rewrite restored
the "I" (#64). *Decision:* a marker counts only when the task follows it closely in the same sentence,
"I cannot rewrite this passage" (I50). *Reason:* measured on every stored rewrite of that run and every
sentence of the corpus that holds a marker, the rule rejects no dialogue and still catches every
refusal form we know.

**6.7 An em dash that hid a function word.** *Problem:* the original "There - on my conscience" came
back as "There—on my conscience"; splitting on whitespace kept "There—on" as one token, so `on` left
the rewrite's sequence and FWED counted an edit that is no change of style (F-14). *Decision:* the
distance tokenizer treats em and en dashes, the horizontal bar, the figure dash and runs of two or more
hyphens as spaces, keeps a single hyphen, and leaves chunking unchanged (I34). *Reason:* the corpus
writes dashes as spaced hyphens and the model as em dashes, so the old rule raised deltas mostly on the
model's side.

**6.8 A profile of one play.** *Problem:* in the pilot, one extraction call over five plays returned a
profile of the first play alone, and Step 3 rewrote every play toward it (F-15). *Decision:* after
Step 1 every run traces the examples its profile quotes to the creations they occur in, and stops
before Step 3 if at least three examples, and at least 75 per cent of them, point at one creation (I37);
the remedy is with the supervisors (Q18). *Reason:* the failure is invisible in the scores, and one call
decides the profile of a whole run. These thresholds stop all three pilot profiles and pass every
profile saved at M9.

**6.9 The same request, a different answer.** *Problem:* the pilot's first extraction request was byte
for byte the one M9 had sent three months earlier at `temperature = 0`, yet the answer differed (F-15).
*Decision:* reproducibility rests on recorded answers, not on resending requests: a release packs the
exact cached answers a run used, and `reproduce` replays them and compares the outputs byte for byte
(I41). *Reason:* a hosted model may change behind the same name.

**6.10 Paying twice in Colab.** *Problem:* a morning Colab session kept its answers on the runtime's own
disk, so when the runtime ended they were lost and had to be bought again (F-14). *Decision:* the cache
lives on Google Drive, or is copied there after every live part, and a shared Drive folder now holds
the pilot's saved answers. *Reason:* a rerun must cost nothing; the same slip on the full corpus would
repeat 8,270 calls (F-13).

**6.11 Resuming under changed configuration or code.** *Problem:* a resume accepted any configuration
and overwrote the snapshot, so a run continued under another model or chunk length would average two
experiments into one set of scores with no trace; and Colab pulls the newest code every session.
*Decision:* a resume is refused if any key other than those that pace or place requests has changed
(I31), or if the code differs from the commit recorded at the start, unless `--allow-code-change` is
given and recorded (I36). *Reason:* every number must come from one configuration and
one version of the code.

**6.12 The limits of the free tier.** *Problem:* the free tier allowed 5 requests a minute and a small
daily quota on the model of August (F-09, F-11), and 15 a minute on `gemini-3.1-flash-lite`, the model
the notebook uses (F-13); it also caps input tokens per minute, which a retried profile request exhausted
(F-12); the full corpus's profile requests can never pass it (F-13). *Decision:* pace the free tier in
the notebook only, and move to a paid key with prepayment and automatic top-up off. *Reason:* the
remaining experiments need 27,000 to 35,000 calls (F-13), and a prepaid key stops instead of
overspending.

**6.13 Guards that did not guard.** *Problem:* CI was red for one reason through five milestones
reported as done; the fake model ignored the injected noise, so every run got the same answers; and
corpus verification passed while cast lists survived normalization. *Decision:* a green CI is part of
the definition of done, the fake model varies with its input, and the normalized texts were read by
hand. *Reason:* the failures that matter here produce a plausible number, not an error.

**6.14 Deciding without a meeting.** *Problem:* from 26 November the run of record waited on questions
only the supervisors could settle (Q10, Q18 to Q23), and no meeting was scheduled. *Decision:* on 4
December we adopted the proposals already on record as team decisions (I42 to I47), marked each as
awaiting their confirmation, and sent them to the supervisors. *Reason:* each proposal had been measured
or argued in the repository, a change after the run costs one rerun (about $40), and waiting cost the
semester's time.

**6.15 A corpus folder that needed reading.** *Problem:* the paper's own files, which replaced our
reconstruction (I48), were not all clean: `KING JOHN.txt` went on into the whole of The Merchant of
Venice and the Midsummer Night's Dream file into King Richard II, both plays the folder also holds
separately; The Comedy of Errors came from a critical edition with some 3,000 words of textual notes
after its scenes; three files opened in ways our front-matter rules did not recognise. Used as given,
two creations would have carried a second play's style and two plays would have been counted twice.
*Decision:* commit the folder byte for byte, and declare for each file that needs it the line where
its work begins, where another work begins, or how its notes open; the build refuses any such line
that is not found exactly once, and the manifest records every step with the words it removed (F-18).
*Reason:* the files are the record of what the supervisors gave us, so they stay unchanged, and a
declared cut can be checked by a reader where a guessed one could not.

## 7. Results and conclusions

### 7.1 What is measured so far

Every number below comes from `docs/RESULTS.md` and names its finding or run. Sections 7.2 to 7.5 come
before the run of record: the model comparison covers ten chunks, the Colab runs a few passages, and
the pilots ran five plays of the earlier reconstruction of the corpus. Section 7.6 is the run of
record.

### 7.2 The corpus

Since 9 December the 49 creations are the reference paper's own files (I48); they measure 1,058,194
words and differ from our earlier reconstruction mostly in edition: the median creation's share of
function words moved by 0.09 points (F-18). The reconstruction measured 1,065,092 words, above the
specification's estimate of 0.9 to 1.0 million; speaker prefixes, stage directions and headings, kept
identically for every text, were 10.2 per cent of it, and the spoken text alone, 956,416 words, matched
the estimate (F-00). Packing whole creations under
70 per cent of a one-million-token window needs three extraction calls (F-00b).

### 7.3 Model comparison, M9

Run `compare-20260829T1247-s20260731`: ten identical chunks, drawn round-robin from the five Stage 1
creations, rewritten by two models (F-11).

| Model | Usable | Mean delta (sd) | Length ratio | Content retention | Needed cleaning | Latency (ms) |
|---|---|---|---|---|---|---|
| `gemini-3.5-flash` | 7 of 10 | 0.0516 (0.0460) | 1.009 | 0.954 | 0 | 2814 |
| `gemini-3.1-flash-lite` | 10 of 10 | 0.0323 (0.0327) | 1.001 | 0.958 | 0 | 3098 |

The three missing chunks were lost to the free tier's daily quota, not to the model. Read by hand, both
models change function words and pronouns and leave content words alone ("You speak like a green girl"
becomes "Thou speakest like a green girl"), and both move the text toward the profile's archaic forms
rather than modernizing it, the direction the method needs. `gemini-3.5-flash` turned prose into verse
and inserted words that were not there ("yfaith"), which FWED would count as style;
`gemini-3.1-flash-lite` kept the layout and inserted nothing. We recommend `gemini-3.1-flash-lite` on
those grounds, not for its lower delta, since a lower delta is not a better model; ten chunks and one
provider are thin evidence. One problem surfaced here: the profiles enumerated the creations
("Creation 1 uses earthy, domestic, and often bawdy language ...") instead of describing their shared
style (F-09, Q15).

### 7.4 Running in Colab

The notebook runs end to end in Colab (F-13). The passage it explains scored FWED 17 / 189 = 0.0899,
equal to the pipeline's recorded delta; its live part used 76,853 input and 4,268 output tokens; and
the profile was 316 words, about a third of our earlier estimate. Run again in a new session with Drive
mounted, it made 0 new calls, took all 7 answers from the cache and reproduced every delta (mean
0.0867, sd 0.0453, 6 of 6 rewrites usable; F-14). The profile also named its two creations, "Henry VIII"
and "Macbeth", though the prompt gives no titles: the model recognizes the texts, the memorization risk
that the control experiment measures (F-14).

### 7.5 The M10 pilot

Runs `20261124T1848-9ca6d014-s20260731-poc` (live: 1,005 calls, 1,738,992 input and 610,981 output
tokens) and `20261124T2009-363c8cee-s20260731-poc` (its answers replayed after the refusal fix, with no
new call), on `gemini-3.1-flash-lite`, `M = 3`, `P = 400`, noise on (F-15). The prediction, written in
`configs/poc.yaml` before the run: Macbeth and Hamlet authentic, the other three suspicious.

| Creation | Expected | `score_mean` | `s_1` | `s_2` | `s_3` | Label |
|---|---|---|---|---|---|---|
| A Yorkshire Tragedy | suspicious | 0.0565 | 0.0435 | 0.0705 | 0.0557 | suspicious |
| Henry VIII | suspicious | 0.0340 | 0.0201 | 0.0396 | 0.0423 | authentic |
| Macbeth | authentic | 0.0288 | 0.0178 | 0.0354 | 0.0333 | authentic |
| Hamlet | authentic | 0.0284 | 0.0198 | 0.0336 | 0.0318 | authentic |
| Timon of Athens | suspicious | 0.0266 | 0.0173 | 0.0354 | 0.0271 | authentic |

`tau = 0.0453` (exact Otsu; the bimodality check passed). Both injected noise plays scored above `tau`:
The Fatal Dowry 0.1150 (run 2), James the Fourth 0.0685 (run 3). **The prediction fails**: one of three
suspicious creations was found, and Timon of Athens scored lowest of all.

**Why.** In every run the whole input fitted one extraction call, so there was no merge call, and A
Yorkshire Tragedy, first in identifier order, was always Creation 1. Every example the profile quotes
that occurs in only one play comes from A Yorkshire Tragedy, its prose retells that play, and Step 3
followed it: the example words occur 3 times in the original chunks of the other four plays and 218
times in their run-1 rewrites, *yfaith* alone 159 times (F-15). The scores therefore measure distance
from A Yorkshire Tragedy, not from a corpus norm. At M9 the profile covered every creation separately;
here it covered one.

**Three further observations, none of them a conclusion.** First, the same extraction request at
`temperature = 0` gave a profile of all five plays in August and of one play in November (Section 6.9).
Second, run 1, without noise, scored about half of runs 2 and 3 for every play (mean 0.0237 against
0.0429 and 0.0380); with one run per condition and a different profile in each, the noise cannot be told
apart from profile variation (Q19). Third, mapping chunks to scenes (Henry VIII after Spedding, 1850;
Timon after Holdsworth and Jowett, 2004) gave:

| Play | Shakespeare scenes | Co-author scenes | Mann-Whitney, two-sided |
|---|---|---|---|
| Henry VIII | 0.0459 (19 chunks) | Fletcher 0.0284 (31 chunks) | p = 0.036 |
| Timon of Athens | 0.0264 (32 chunks) | Middleton 0.0254 (16 chunks) | p = 0.86 |

Fletcher's scenes changed less than Shakespeare's, the reverse of the method's premise. Neighbouring
chunks are not independent, so the p-values overstate the certainty, and with the profile describing a
third play the comparison says nothing yet about the method. It is the first check to repeat once the
profile is fixed.

**Second pilot: smaller extraction bins (F-16).** Run `20261128T1834-86d84184-s20260731-poc`, the same
configuration with `profile.context_budget_tokens = 76000`, so that Step 1 makes two or three extraction
calls per run and the merge call keeps what they share (990 calls, $1.34). No merged profile quotes an
example found in one play only.

| Creation | Expected | `score_mean` | `s_1` | `s_2` | `s_3` | Label |
|---|---|---|---|---|---|---|
| A Yorkshire Tragedy | suspicious | 0.1071 | 0.1090 | 0.1344 | 0.0779 | suspicious |
| Henry VIII | suspicious | 0.0674 | 0.0587 | 0.0929 | 0.0506 | authentic |
| Timon of Athens | suspicious | 0.0585 | 0.0399 | 0.1056 | 0.0300 | authentic |
| Macbeth | authentic | 0.0382 | 0.0372 | 0.0414 | 0.0360 | authentic |
| Hamlet | authentic | 0.0366 | 0.0344 | 0.0499 | 0.0254 | authentic |

`tau = 0.0872`. The three expected-suspicious plays now score above the two expected-authentic ones, the
order the prediction implies, though the threshold, set on five scores, separates A Yorkshire Tragedy
alone. Within the co-authored plays the co-author's scenes still do not stand out: Henry VIII,
Shakespeare 0.0808 against Fletcher 0.0633 (p = 0.36); Timon, Shakespeare 0.0526 against Middleton
0.0613 (p = 0.26). Shakespeare's own scenes of Henry VIII score twice Macbeth's, so the ranking may come
from something other than authorship, such as genre or date.

**Third pilot: no noise (F-17).** Run `20261204T2018-17b6bebb-s20260731-poc`, the second pilot's
configuration with noise off (520 new calls, $0.66). All three runs returned the same profile and the
same 257 rewrites, byte for byte, and run 1's answers were six days older than the others. At
temperature 0 this model adds no variation of its own: without noise the `M` runs are copies, and in
the main proposal they differ only by their noise creation, which moved the mean of the five plays from
0.0558 without noise to 0.0848 with The Fatal Dowry and 0.0440 with James the Fourth. F-15's halving
without noise did not recur (Q19), and the variant without noise is simply run 1 (I45, Q24). On the
whole corpus the copies turned out close but not exact (F-08, Section 7.6).

### 7.6 Results of the run of record

Run `20261216T1757-ff6f0132-s20260731-full`, made once, live, on 16 December 2026 at commit `b5defab`,
under the decisions of 4 December (I42 to I47), on the prior study's own files (I48) as corrected after
review (F-18, F-20), and with the refusal rule of I50. Its numbers come from `python -m mmlsa report`
(`reports/20261216T1757-ff6f0132-s20260731-full/report.md`) and are recorded in `docs/RESULTS.md` F-21.

**Why it was run twice.** The first run of record, on 15 December (F-05), was made before the review of
the corpus finished. The review then found the author's name in the by-lines of three poems, an
editor's notes inside Arden of Feversham, and foreign texts that were up to 59 percent editors' matter.
We corrected the files, agreed as a team that a paid run waits for review, and ran it again. The first
run stays on record; its result and the second's are compared in F-21.

**Configuration.** `gemini-3.1-flash-lite` at temperature 0; `P = 400`; `M = 3`, with The Fatal Dowry
injected in run 2 and The Scottish History of James the Fourth in run 3; seed 20260731; the 127-word
list `en_core_v1`; FWED; exact Otsu. 8,179 calls, none failed; 14,924,801 input and 5,040,930 output
tokens, $11.29. Thirteen rewrites were rejected by validation and accepted when sent again; no chunk
was lost.

**The threshold.** `tau` = 0.0487. This time **the bimodality check raised a flag**: the gap at the
split, between King Henry VIII (0.0518) and Troilus and Cressida (0.0456), is 0.34 standard deviations,
under the 0.5 we require (I17), and ten creations are borderline. Following Q9, the Gaussian-mixture
split was computed beside Otsu's: it gives `tau` = 0.0503 and the same nine suspicious creations. Nine
creations are suspicious: The London Prodigal (0.0867), The Puritan Widow (0.0864), A Yorkshire Tragedy
(0.0845), The Two Noble Kinsmen (0.0703), Sir John Oldcastle (0.0660), Thomas Lord Cromwell (0.0636),
The Merry Wives of Windsor (0.0634), The Merry Devil of Edmonton (0.0562) and King Henry VIII (0.0518),
the last two borderline. The lowest score is Romeo and Juliet's (0.0157). The table of all 49, with each
run's score, is in the report and in Part 7 of the notebook.

<FIGURE: every creation's score with the range of its three runs and `tau`,
`reports/20261216T1757-ff6f0132-s20260731-full/figures/sorted_scatter.png`, also drawn by Part 7 of
the notebook.>

**The injected texts.** The Fatal Dowry scored 0.1162, second of the 50 creations of run 2, and James
the Fourth 0.0740, third of 50 in run 3. Both are above `tau`.

**Success metric 1: pass.** Each run thresholded on its own scores: 0 of the 30 judged creations
changed label. Over all 49, 44 keep one label in the three runs; the five that do not are all
borderline. The runs rank the creations alike (Spearman 0.864, 0.865 and 0.859), while their levels
differ (mean score 0.0296, 0.0508 and 0.0315): the spread across runs is mostly a shift of a whole run,
which follows its profile and noise text.

**Success metric 2: pass.** The control experiment (F-06) rewrote 300 stratified chunks twice: under the
extracted profile (Mode A) and under a generic instruction to write like the author (Mode B). The mean
delta is 0.0292 under the profile and 0.0750 under the generic instruction; the paired difference is
-0.0458 (95% CI -0.0567 to -0.0348), t = -8.22 with 299 degrees of freedom, two-sided p = 6.3e-15,
`d_z` = -0.47, Wilcoxon two-sided p = 3.2e-20, achieved power 1.00. No chunk was lost in either arm.
The profile carries information the model does not supply from its own idea of the author.

**Success metric 3: fail, 1 of 5.** King Henry VIII 0.0518 (rank 9 of 49, suspicious and borderline),
King Henry VI Part 1 0.0440 (12, borderline), Timon of Athens 0.0331 (22), King Henry VI Part 2 0.0242
(37) and Part 3 0.0216 (42). A creation's score is the mean of its chunks, so we asked whether the mean
hides a co-author's share. For three of the five it does not: under the upper quartile and the 90th
percentile of the chunk deltas, which look only at a creation's highest chunks, Timon of Athens and
King Henry VI Parts 2 and 3 stay at ranks 24 to 43. No aggregate we tried passes the metric; the best
gives 2 of 5. Whether the chunks of the scenes tradition gives to the co-author score higher can be
measured from the recorded chunk deltas with no new call; that is outside the specification and is put
to the supervisors (Q26).

**Agreement with Volkovich and Avros (2025)**, against their fifteen (Table 7, I47): both suspicious 4,
both authentic 29, only ours 5 (King Henry VIII, Sir John Oldcastle, Thomas Lord Cromwell, The Merry
Devil of Edmonton, The Two Noble Kinsmen), only theirs 11. 33 of 49 agree; Cohen's kappa 0.135, lower
than the first run's 0.243, mainly because Arden of Feversham fell below `tau` once its editor's notes
were removed.

**An observation not planned in advance.** `data/corpus_sources.yaml` marks 12 creations apocryphal.
Seven of the nine suspicious creations are among them, and their scores are higher than the other 37's
(Mann-Whitney U, one-sided, AUC 0.903, p = 1.7e-5). This describes the result; it is not a success
metric.

**Against the first run.** The two runs rank the 49 alike (Spearman 0.949), and eight of the nine
suspicious creations are the same. King Henry VIII crossed `tau` upward and Arden of Feversham downward.
Every score is lower in the second run, so the scale of the scores belongs to a run; the order is what
carries over.

**Calibration (F-22).** 100 chunks rewritten five times under one profile: 99 have a coefficient of
variation of at most 0.15 (the check requires 90), so the check passes. For 90 of the 100 the five
answers are the same text: at temperature 0 the model is close to deterministic (F-17).

**Stage 2 (F-03, F-04).** On the five proof-of-concept creations, `M` = 5 at each `P` from 200 to 600
($9.12): no creation changes label across the five runs, and none across the five chunk lengths. The
order holds from 300 to 600 words; at 200 Hamlet rises past Timon of Athens, still below `tau`. Scores
fall as chunks grow, so scores compare only at one `P`. The chunks vary more than the creations: 87.5
percent have a coefficient of variation above 0.15 across the five runs, which by Book A's rule means
raising `M`. The calibration check shows why: under one profile the model repeats itself, so the
variation between runs is the variation between their profiles, each extracted with a different foreign
creation. More runs would not shrink it. We keep `M` = 3 and have put the rule to the supervisors (Q28).

**Reproduction.** The run's directory and the 8,179 answers it used were packed into an archive. From
a clean checkout of `b5defab`, with no key, `reproduce` regenerated `scores.csv` and `threshold.json`
byte for byte (F-19), which is the acceptance test of M15.

**Noise (F-08).** The run of record was repeated with noise injection off; run 1 and the unchanged
extraction bins came from the cache, and the rest cost $6.87. No creation outside the borderline band
changed label (0 of 34; 15 borderline left out), so the noise check passes. Without noise `tau` is
0.0424 and 12 creations are suspicious: the nine of the run of record and three of its borderline
creations, King Henry V, King Henry VI Part 1 and Locrine / Mucedorus. The median spread of a
creation's score over the three runs falls from 0.0111 to 0.0019. The noise is therefore the main
source of the variation between runs, which supports keeping `M` = 3 (Q28). What remains is the
model: two identical sets of 2,663 rewrite prompts, sent eleven minutes apart, got the same answer for
85.7 percent of the chunks, and one of the 20 extraction requests changed its answer within two hours.

**Other distances and classifiers (E7, F-25).** The run's saved rewrites were scored again, with no
model call, under FWED and four other distances, each split by five classifiers, 25 pairs in all. No distance
separates the scores better than FWED by more than 0.0014 in Otsu's ratio, and the one that does flags
the same nine creations under Otsu. No pair classifies more than 2 of the 5 consensus cases, so success
metric 3 fails under all of them; where a pair reaches 2, the second is King Henry VI Part 1, whose
edition is in old spelling that a rewrite modernises (#101). Five of the nine are suspicious under all 25 pairs. One of the
distances, `signal`, reads every token and not only function words: it ranks The Comedy of Errors
first because that edition prints line numbers, which a rewrite drops, so its rows are read with that
caveat.

- <TBD: the chunk-level comparison of the co-authors' scenes, if the supervisors agree (Q26).>
- <TBD: the held-out and mixture checks, each measured value beside its condition (#69).>
- <TBD: scores split by genre, plays against poems (Q5).>

### 7.7 Threats to validity

| Threat | Status |
|---|---|
| Profile contamination: the profile is drawn from a corpus that may contain the texts sought | Stated limitation of the single-round method (Book A) |
| Memorization of the corpus by the model | The model names the plays it is shown (F-14); measured by the control experiment |
| Run-to-run stochasticity, even at `temperature = 0` | Not observed within a week: identical requests got identical answers six days apart (F-17), so the `M` runs differ only by their noise creation. Between August and November a byte-identical request did change its answer (F-15), so results are reproduced from recorded answers |
| Long-context rewrite fidelity | `P` kept in the faithful range. The Stage 2 sweep finds the labels unchanged from 200 to 600 words (F-04) |
| Uniform modernization inflating every delta | Checked at M9, not observed: the models archaize (F-11) |
| A profile that enumerates the creations or describes one of them | Observed (F-09, F-15); checked before Step 3 (I37); smaller extraction bins removed it in the pilot (F-16, I42) |
| Genre (plays against poems), or editions differing from the prior study's | Genre split to be reported (Q5); editions removed as a cause: the corpus is the prior study's own files (F-18, I48) |
| Non-bimodal score distribution | Observed in the run of record: Otsu's `tau` is not in a visible gap. The Gaussian-mixture split gives the same nine (F-21, Q9) |

### 7.8 Conclusions so far

1. The method is implemented as specified, every step tested and every model answer recorded; a
   recorded run replays byte for byte, which is tested end to end on a small corpus.
2. On real text the rewrites are clean and move function words toward the profile, so FWED reads the
   change the method intends to measure (F-11).
3. The weak point is Step 1. Twice the profile failed to describe the corpus's shared style, by
   enumerating the creations (F-09) or by describing one (F-15), and nothing downstream showed it; such
   a run now stops before Step 3. With smaller extraction bins the merged profile describes what the
   plays share, and the five pilot plays fall in the predicted order (F-16). The co-authors' scenes do
   not yet stand out, and Shakespeare's own scenes of Henry VIII score twice Macbeth's, so the ranking
   may come from something other than authorship.
4. Hosted models change behind the same name: two models we configured became unavailable, and a
   byte-identical request gave a different profile three months apart. Reproducibility must rest on
   recorded answers, which is how the project is built.
5. At temperature 0 the model answers identical requests identically most of the time, not always:
   on five plays all 257 rewrites held for a week (F-17); on the whole corpus 85.7 percent of the
   rewrites and 19 of the 20 extraction requests did (F-08). The averaging over `M` runs is therefore
   mostly over the injected noise creations, which is where most of the spread between runs comes
   from.
6. The run of record separates whole works by other hands: the highest scores belong to apocryphal
   plays, both injected foreign texts land above `tau`, and correcting the corpus left the order almost
   unchanged. It flags only one of the five collaborations in which Shakespeare wrote much of the play,
   so success metric 3 fails, and averaging a creation's chunks does not explain it for three of the
   four it misses: their highest chunks are not high either (Q26). The
   labels are stable across the runs, while the level of a run moves with its profile and noise text.
   The boundary between the groups is not sharp, so the result reads best as a ranking with a clear
   top group. The agreement with the prior study is low.
7. The profile matters: the control experiment shows that the distance the method measures is to the
   corpus as the profile describes it, not to the model's memorized picture of the author (F-06).
   The labels hold across five runs and across chunk lengths from 200 to 600 words (F-03, F-04).
   Without the foreign texts no clear label moves, and the spread between runs falls to a sixth: the
   noise check passes, and most of the variation between runs is the noise, not the model (F-08).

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
- **Settle method questions before building ahead.** The function-word question (Q10) was open from
  August and, with Q18, blocked the run of record until we decided both ourselves on 4 December. A
  fixed meeting cadence, as agenda item I proposes, would have settled them sooner.
- **Treat the provider as changing.** Pin models, measure capabilities instead of trusting
  documentation, and keep saved answers on durable storage from the first call.
- **Check CI, not only the local run.** Five milestones were reported done on a red CI because the two
  environments differed in one variable.

## 9. Meeting the research metrics

| Success metric (Book A 4.8) | How it is measured | Status, 16 Dec 2026 | Final verdict |
|---|---|---|---|
| **1. Reproducibility.** Labels stable across the `M` runs for every non-borderline creation; only the six named borderline creations may vary, so at least 40 of 49 | Each of the `M` runs of the run of record thresholded on its own scores (`report`); Stage 2 adds the sweep over `P` | Measured on the run of record (F-21): 0 of 30 judged creations changed label; 44 of 49 keep one label, the five others all borderline. Judged with noise injection (I45). Stage 2: no label moves across five runs or `P` from 200 to 600 (F-03, F-04) | **Pass** |
| **2. Profile contribution.** Mode A delta significantly lower than Mode B delta, paired t-test by chunk at `alpha = 0.05` | `experiment control`: about 300 stratified chunks; paired t-test, confidence interval, Cohen's `d_z`, Wilcoxon, achieved power | Measured (F-06): 300 pairs, none lost; mean difference -0.0458, 95% CI -0.0567 to -0.0348, two-sided p = 6.3e-15, `d_z` -0.47 (I46: two-sided) | **Pass** |
| **3. Agreement with consensus.** At least 4 of Henry VIII, Henry VI Parts 1 to 3 and Timon of Athens classified suspicious | `report` against `data/consensus_cases.yaml`, which the pipeline never reads | Measured on the run of record (F-21): 1 of 5, King Henry VIII, rank 9 of 49 and borderline; the others rank 12 to 42. The first run (F-05) gave 0 of 5 | **Fail**; the reading is put to the supervisors (Q26) |

Book A states metric 1 as "at least 40 of 49". If only the six named borderline creations may vary,
the bar it implies is 43; we keep Book A's number as the metric and report the result against both.
The run of record meets both: 44 of 49.

Of the four validation checks of Book A 4.9, two are measured and pass: calibration (F-22: 99 of 100
chunks at a coefficient of variation of at most 0.15, against 90 required) and noise robustness (F-08:
0 of 34 non-borderline creations change label without noise). The held-out and mixture checks are
built but not yet measured. The numbers behind their
worded conditions were fixed on 4 December (I46), before any check is recorded, so that no threshold is
chosen after seeing its result; two of the checks still need changing before they can say anything
(Q21 points 4 and 5). <TBD: the verdict of each check, from Section 7.6.>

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
