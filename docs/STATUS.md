# STATUS

**The live board. Read this first in every session; update it before ending one.**

This file answers three questions and nothing else: where we are, what is next, what is blocked.
History belongs in `docs/SESSION_LOG.md`, not here. Findings belong in `docs/RESULTS.md`.

---

## At a glance

| | |
|---|---|
| **Last updated** | 2026-12-30 |
| **Phase** | B — implementation |
| **Current milestone** | **M12 done; the experiments on it under way.** The run of record was repeated on the corrected corpus on 2026-12-16 (`RESULTS.md` F-21, $11.29: 9 of 49 suspicious, `tau` 0.0487 under the bimodality flag with the Gaussian-mixture split giving the same nine, metric 1 passes, metric 3 fails 1 of 5). It reproduces byte for byte from its archive with no key (F-19), the archive is on Drive and published as a GitHub release, and Part 7 of the notebook points at it. On it: the control experiment passes (F-06, success metric 2), the calibration check passes (F-22, with the model's near-determinism stated), the Stage 2 sweep holds every label across runs and chunk lengths (F-03, F-04; the rule for `M` is Q28), and the noise check passes against the no-noise variant (F-08, $6.87: 0 of 34 non-borderline labels change; the noise is most of the spread between runs). Left: M16 (#61), the held-out and mixture checks after #69, and M15's finishing. The first run of record (2026-12-15, F-05) stays recorded; the pilots F-15 to F-17 ran on the earlier corpus reconstruction and their scores do not carry over |
| **Pipeline state** | **The pipeline is finished and it has now run against a real provider.** All six steps, `M` times, with noise injection, into an immutable run directory. On 2026-08-29 it made its first live calls and produced real deltas on real text. **It runs in Google Colab** through `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` (I30). |
| **Quality gates** | `ruff check`, `ruff format --check`, `mypy src` all clean; the test suite passes with 4 skipped, on Python 3.11 (branch `eliran/58-run-of-record` on `main` at `b5defab`, 2026-12-16) |
| **CI** | **green at `b5defab`** (`main` after #67, #68, #57, #63 and #66, merged 2026-12-16). The check job runs on Python 3.11 and 3.13 |
| **Corpus** | 49 creations, **1,056,432 words, read from the files the supervisors supplied** (`data/supplied/shakespeare/`, I48) with the corrections of F-18; the two noise texts cut to the works (F-20). `corpus verify` passes 71 checks. The held-out set adds The Sonnets, supplied as "text to classify" (F-18) |
| **LLM provider** | `gemini`, `openai` and `anthropic` implemented and registered, each behind its own optional extra. **Model of record `gemini-3.1-flash-lite`** (I44, a team decision of 2026-12-04). It is the provider default in `gemini.py` and pinned in the run configs since #67 (2026-12-16); `gemini-3.5-flash`, chosen in I28, no longer exists (`RESULTS.md` F-13). Swapping is one config key |
| **API key present** | **yes**, Gemini, project `mmlsa-phase-b`: in `.env` on the first computer and in Colab Secrets as `GEMINI_API_KEY`; none on the second computer. **Billing is set up since 2026-11-24**: paid Tier 1, prepay with auto-reload off, so the key stops rather than charging when the balance runs out. Google Cloud credit claimed on the billing account covers the measured cost of the remaining project |
| **Quota** | **paid Tier 1** since 2026-11-24, about 4,000 requests a minute and 4 million input tokens a minute for `gemini-3.1-flash-lite` (F-13). The free-tier figures it replaces are in F-12 and F-13. `configs/default.yaml` still asks for 4 per minute at concurrency 1; the notebook's `TIER = "paid"` raises that to 240 and 8. The offline backends are not throttled at all (`DECISIONS.md` I29) |
| **Blocked on** | **Nothing technical.** The supervisors have not confirmed I42 to I47, and Q9, Q25, Q26, Q27 and Q28 wait for them |

## Milestone board

Mirrors `docs/PLAN.md`. That file holds the acceptance criteria; this is the glance view.

| | Milestone | State |
|---|---|---|
| M0 | Repository skeleton | **done.** CI is green as of `0659e98` — the first green run in the project's history; every push from M5 to M9 was red for a single cause, see the session log for 2026-08-16 |
| M1 | Config and logging | **done** |
| M2 | Corpus acquisition and normalization | **done** |
| M3 | Chunking, tokenizer and FWED | **done**, including the corpus-wide properties |
| M4 | Aggregation and exact Otsu | **done** |
| M5 | Provider protocol, cache, ledger, runner | **done** |
| M6 | Step 1, profile extraction | **done** |
| M7 | Step 3, rewriting | **done** |
| M8 | Orchestrator, `M` runs, noise injection | **done** |
| M9 | First real call, provider comparison | **done, 2026-08-29.** Two models compared on ten identical chunks; `summary.md` in `runs/compare-20260829T1247-s20260731` is the artifact. `RESULTS.md` F-09, F-10, F-11. One provider only, which F-11 states as a limit |
| M10 | Stage 1, proof of concept | **three pilots.** F-15 failed (one-play profile), F-16 passed the ranking with the bins of I42, F-17 measured the model without noise. The run of record (M12) ran on what they taught |
| M11 | Stage 2, reproducibility and sensitivity | **measured 2026-12-16, acceptance waits for Q28.** Sweep `20261216T1848-c53f0f1b-s20260731-sensitivity`, $9.12: no label moves across five runs or across `P` from 200 to 600 (F-03, F-04), but 87.5 percent of chunks exceed the CV bound, which by Book A's rule means raise `M`; the variation comes from the runs' profiles (F-22), so we recommend `M` = 3. **2026-12-23, asked for at meeting 3:** `P` = 800 and `M` = 10 on all 49, run `20261223T2019-1b9c7c3b-s20260731-full`, $36.79: the same nine stay suspicious, three borderline creations join, success metric 1 fails on one short poem (F-24). **2026-12-24:** the same with `M` = 20, run `20261224T0913-0686a34e-s20260731-full`, $74.70 for all 20: the same 12, unchanged from the seventh run on (F-26). Runs 21 to 30, about $38, wait for a decision |
| M12 | Stage 3, full corpus run | **done 2026-12-16.** Run `20261216T1757-ff6f0132-s20260731-full` on the corrected corpus, $11.29: `tau` 0.0487 (flagged, GMM agrees), 9 suspicious, metric 1 pass, metric 3 fail 1 of 5 (Q26), kappa 0.135 against the 2025 study (F-21, #60). The first run of 2026-12-15 (F-05) stays recorded, superseded |
| M13 | Stage 5, control experiment | **done 2026-12-16.** Run `20261216T1839-ff6f0132-s20260731-full`, 300 pairs: the profile's rewrites change the text less than the generic prompt's, two-sided p = 6.3e-15; **success metric 2 passes** (F-06) |
| M14 | Validation test suite | **calibration measured 2026-12-16** (run `20261216T1841-ff6f0132-s20260731-calibration`, F-22: pass, 99 of 100 chunks, mostly identical rewrites). **Noise measured 2026-12-16** (run `20261216T2008-167df6c8-s20260731-noise`, F-08: pass, 0 of 34). **Mixture and held-out measured 2026-12-24, $2.48: both fail** (F-07, 0 of 3 flagged; F-27, 6 of 8), as we wrote on #46 before the first call. The replayed bundles (#46) are not yet recorded; `pytest tests/validation` fails on a check that fails, so a failing check needs a rule first |
| M15 | Reporting and finalization | **acceptance test passed again 2026-12-16** (F-19): a clean checkout of `b5defab` plus the new archive (sha256 `d568d8ca…`) reproduces the repeated run of record byte for byte with no key; the archive is on Drive for Part 7 and **published 2026-12-17** as the GitHub release `run-of-record-2026-12-16`, and Appendix 1 gives its every value. Left: the results in `README.md`, the final open-questions sweep. The prior list holds 5 of 15 works (Q23) |
| M16 | Distance-metric comparison (optional) | **done 2026-12-24.** Run `20261224T0736-ab79ccb1-s20260731-metrics` rescores the run of record under five distances and five classifiers, no call (F-25): no distance separates better than FWED by more than 0.0014, the winner by the rule is `fw_freq_manhattan` with Isolation Forest at 2 of 5 consensus cases, and no pair passes success metric 3. Since run `20261224T1235-da895363-s20260731-metrics` `signal` leaves printed numbers out (#84, the update in F-25), and the winner's second consensus case comes from the old spelling of King Henry VI Part 1 (#101). The same on the twenty runs at 800 words, run `20261230T1338-2b2604a2-s20260731-metrics` (F-30): the nine stay without word order, and no pair passes success metric 3 |
| M17 | Iterative purification (optional) | not started |

**Phase 0 is complete and Phase 1 is underway.** The ordering principle in `docs/PLAN.md` worked as
intended: the measurement code was built and tested before anything touched a provider, and the LLM
layer was then built and tested without one either. Everything so far runs offline with no API key —
including the three live adapters, whose SDKs are stubbed in the tests.

What works end to end today: load the corpus, chunk it, send every chunk through the cache, the rate
limiter and the runner, measure the distance, aggregate, threshold, classify and plot. On 2026-12-16 it
did so for the corrected corpus with 8,179 real requests and none failed (the run of record, F-21),
and the run replays from its saved answers byte for byte (F-19).

## What exists now

| Path | What it does |
|---|---|
| `src/mmlsa/config.py`, `settings.py` | Pydantic model, `extends` resolution, config hashing, four-layer precedence |
| `src/mmlsa/chunking.py` | Step 2, full coverage, trailing chunk kept |
| `src/mmlsa/distance/` | Step 4: tokenizer, FWED, registry; the M16 frequency and signal distances |
| `src/mmlsa/pipeline/score.py` | Step 5, mean over chunks then over runs, failure accounting |
| `src/mmlsa/pipeline/classify.py` | Step 6, exact Otsu, skimage cross-check, GMM fallback, bimodality diagnostics; K-medoids and Isolation Forest for M16 |
| `src/mmlsa/reporting/` | `scores.csv`, `threshold.json`, sorted scatter, histogram, run variance |
| `src/mmlsa/corpus/` | Gutenberg fetching, boilerplate stripping, normalization, manifest and verification |
| `data/corpus/` | The 49 normalized creations, committed |
| `data/manifest.json` | Checksums, word counts, provenance, and what normalization removed per text |
| `src/mmlsa/llm/` | Provider protocol, content-addressed cache, append-only ledger, bounded-concurrency runner, `FakeProvider` and `ReplayProvider` |
| `src/mmlsa/llm/providers/_live.py` | What the three live backends share: keys from the environment only, optional-SDK loading, failure classification, and the refusal of an empty completion |
| `src/mmlsa/llm/providers/{gemini,openai,anthropic}.py` | The three backends named in the book, each with a model table recording context window, whether `temperature` can be sent, and how to hold reasoning down |
| `tests/contract/test_live_providers.py` | All three exercised against stub SDKs: 61 tests, no network |
| `src/mmlsa/pipeline/compare.py` | M9's harness: every candidate rewrites the same chunks; writes `summary.md`, `comparison.csv`, side-by-side `rewrites/`, `profiles/` and `calls.jsonl` |
| `src/mmlsa/prompts/` | The book's prompt templates verbatim, versioned; rendering and profile serialization |
| `src/mmlsa/pipeline/profile.py` | Step 1: token estimation, deterministic packing, `k` calls, the merge call |
| `src/mmlsa/pipeline/rewrite.py` | Step 3: cleaning, the four validation checks, batched retries, failure accounting |
| `tests/fixtures/mini_corpus/` | Three short locally authored texts driving `configs/mini.yaml` |
| `src/mmlsa/pipeline/orchestrator.py` | The `M`-run loop, run directory lifecycle, dry-run planner |
| `src/mmlsa/pipeline/noise.py` | Deterministic per-run selection of one foreign creation |
| `tests/integration/test_pipeline_end_to_end.py` | All six steps over the mini corpus, no provider |
| `tests/integration/test_orchestrator.py` | The whole run through the real configuration path |
| `data/function_words/en_core_v1.txt` | The versioned 127-entry list |
| `src/mmlsa/experiments/control.py` | M13: a stratified sample rewritten under the profile (Mode A) and under the generic prompt (Mode B); paired t-test, confidence interval, `d_z`, Wilcoxon, achieved power; `control.json`, `pairs.csv`, both arms' rewrites, `summary.md` (I38) |
| `src/mmlsa/experiments/aggregates.py`, `scenes.py` | #85: a finished run's chunk deltas under the median, upper quantiles and the share of high chunks beside the mean, and the co-author's scenes against the rest inside a play; no call, from the committed files of the run; `aggregates.csv`, `scores.csv`, `scenes.csv`, `scene_chunks.csv`, `summary.md` (I54) |
| `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` | The pipeline in Google Colab: install, the whole method offline on `configs/mini.yaml`, then a live `compare` on Macbeth and Henry VIII with each step's output, then the same command again from the cache; Part 6 runs `configs/poc.yaml` (M10) behind a dry run, a cost estimate and `RUN_POC`; Part 7 replays the run of record from its archive at the run's own commit and draws its results (F-19), then shows the four experiments on it, the twenty runs at 800 words (F-26, section 7.13) and the distance and classifier comparison (F-25, section 7.14) from their committed files; Part 8 times the cache on Drive. A free or paid `TIER` sets the request limits of every live command, and each live part prints its tokens and cost. Asked for at meeting 1; not a `docs/PLAN.md` milestone |

## Next actions

In order. Keep this list short; three to five items.

1. **Ask Prof. Volkovich what the notes of 2026-12-27 leave open** (`docs/MEETINGS.md`): whether he named three works
   that should not be suspicious, and which, whether 20 chunks is a good minimum (I52), whether runs 21 to 30 are still
   wanted and who pays, whether chunks are weighted by their length (Q3, F-28), and Q9, Q27 and Q28. Show him F-28 and F-29 together (items V, W). **The next thing to vary is the extraction prompt, if he agrees** (item X, #120): the plan and what counts as better are in `docs/designs/extraction-prompt.md`, about $13, not approved.
2. **Finish the book.** The body is at 18 pages of the 20 allowed, with the results up to F-30, and the
   results are in `README.md`. Left: the AI tools chapter, the book as Word and PDF, the video, the links on the title page, and the
   numbers that exist only at submission (#117). The poster is in `poster/`, built by `docs/poster/build.py`.
3. **#107:** rescore the run of record with speaker labels and stage directions removed from both sides, with no model call (Q26).
4. **The replay bundles of the validation checks** (#46): agreed, they go into one release archive and not into the
   repository. Left: publish it.
5. **Finish M15.**

## Blocked / waiting on

| Item | Waiting on | Since |
|---|---|---|
| Supervisor confirmation of the profile merge call | next meeting; `docs/OPEN_QUESTIONS.md` Q1 | 2026-08-15 |
| ~~The exact Gutenberg editions the reference paper used~~ | **answered 2026-12-09**: the supervisors gave us the paper's own files (I48, F-18); `docs/OPEN_QUESTIONS.md` Q12 resolved | 2026-08-15 |
| **`temperature = 0` cannot be sent to several current models** | next meeting; `docs/OPEN_QUESTIONS.md` Q14. **Partly answered 2026-08-29:** every reachable Gemini model accepts it, so the configuration of record does transmit the specified value | 2026-08-16 |
| **Whether the extraction prompt should require a single unified profile** | next meeting; `docs/OPEN_QUESTIONS.md` Q15. `docs/PROMPTS.md` is frozen, so this needs their word rather than an edit | 2026-08-29 |
| ~~Billing on the API project~~ | **done 2026-11-24**: Tier 1, prepay, auto-reload off. What the college reimburses is still agenda item C | 2026-08-29 |
| **How Step 1 is run, so that the profile describes the whole corpus** | next meeting; `docs/OPEN_QUESTIONS.md` Q18, agenda item J. Blocks M10: the pilot's profile described one play (F-15) | 2026-11-26 |
| **Whether the noise step raises every delta** | next meeting; `docs/OPEN_QUESTIONS.md` Q19, agenda item K. In the pilot, run 1 without noise scored about half of runs 2 and 3 (F-15); on the full corpus 43 of 49 creations score lower without noise, median ratio 0.85 (F-08) | 2026-11-26 |
| **How success metric 3's failure is read, and whether the chunk-level comparison is reported beside it** | **answered in part 2026-12-27:** the report explains it as a limit. Still open: the comparison by scene beside the metric; `docs/OPEN_QUESTIONS.md` Q26 | 2026-12-15 |
| ~~The repeated run of record~~ | **done 2026-12-16** (F-21) | 2026-12-15 |
| **Whether Otsu's flagged split stands, or the Gaussian-mixture split is reported beside it** | next meeting; `docs/OPEN_QUESTIONS.md` Q9, agenda item T. On the run of record both give the same nine (F-21) | 2026-12-16 |
| **Whether `M` is raised because most chunks vary between runs** | next meeting; `docs/OPEN_QUESTIONS.md` Q28, agenda item U. Interim: `M` = 3 | 2026-12-16 |
| ~~The no-noise variant~~ | **done 2026-12-16** (F-08, $6.87; the noise check passes) | 2026-12-16 |
| ~~The held-out and mixture checks~~ | **done 2026-12-24** (F-07, F-27; both fail) | 2026-12-16 |
| **Two creations in old spelling: keep, modernise, or normalise** | next meeting; `docs/OPEN_QUESTIONS.md` Q27, agenda item S. Interim: kept as given (lands with #57) | 2026-12-15 |
| **The supervisors' answers to agenda items A to K** | next meeting, **not yet scheduled**; `docs/MEETINGS.md` | 2026-11-21 |

## Environment

Facts that are easy to lose between sessions.

| | |
|---|---|
| Repository | `.../Desktop/Study/sem7/proj/Multi-Modal-LLM-Style-Analysis` (inside OneDrive), and on a second computer `.../Desktop/renatazeev/Multi-Modal-LLM-Style-Analysis` (outside it) |
| Remote | `https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis` |
| Python | 3.11.15, provisioned by `uv` into `.venv`: the development baseline. 3.12 and 3.13 are supported too (I30) |
| Colab | `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb`, opened from the badge in `README.md`. Key in Colab Secrets as `GEMINI_API_KEY`; results in Google Drive under `MyDrive/mmlsa` |
| Setup | `uv venv --python 3.11 .venv` then `uv pip install --python .venv -e ".[dev]"` |
| Run anything | `.venv/Scripts/python.exe -m mmlsa --help` (Windows) |
| Quality gate | `MMLSA_ALLOW_LIVE=0 pytest -q && ruff check . && ruff format --check . && mypy src` |

**Set `MMLSA_ALLOW_LIVE=0` when running the gate.** CI sets it on every run and a developer's shell
usually does not, so the suite exercises a different environment locally than it does on CI. That gap
hid a real bug for four pushes; see `docs/SESSION_LOG.md` 2026-08-16 (eighth).
| Secrets | `.env`, git-ignored, created from `.env.example`. Loaded from the **working directory** by every `mmlsa` command; an exported variable wins over the file |
| Provider SDKs | optional extras: `pip install -e ".[gemini]"`, `".[openai]"`, `".[anthropic]"`. None is needed to run the offline pipeline |

**Two local quirks worth remembering.**

*OneDrive.* The repository sits inside a synced folder. `pytest`'s cache is disabled in
`pyproject.toml` because OneDrive intermittently blocks its atomic rename. Before the first wide run,
point `llm.cache_dir` at a path outside OneDrive: a full run writes roughly 7,500 small cache files
and syncing them is pure waste.

*Python.* `uv` supplies 3.11 because the approved book's tools table names it. `requires-python` was
widened on purpose in I30, so that Colab can install the package; keep developing on 3.11, which CI
also checks. A version error locally still means the wrong interpreter: activate the venv.

## Conventions for keeping this file honest

- A milestone moves to **done** only when its acceptance criterion in `docs/PLAN.md` demonstrably
  passes, not when the code exists. M3 above is the worked example of saying so.
- If something is half-finished, say so here in one line rather than leaving it implied.
- Never record a measurement here. Measurements go to `docs/RESULTS.md` with the run id that produced
  them.
