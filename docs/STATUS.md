# STATUS

**The live board. Read this first in every session; update it before ending one.**

This file answers three questions and nothing else: where we are, what is next, what is blocked.
History belongs in `docs/SESSION_LOG.md`, not here. Findings belong in `docs/RESULTS.md`.

---

## At a glance

| | |
|---|---|
| **Last updated** | 2026-12-15 |
| **Phase** | B — implementation |
| **Current milestone** | **M12, to be repeated.** The first run of record (2026-12-15, `RESULTS.md` F-05: 9 of 49 suspicious, metric 1 passes, metric 3 fails 0 of 5, Q26) reproduces byte for byte from its archive (F-19) and Part 7 of the notebook replays it in Colab. But Miron's review of #57 then found words in seven creations that are not the works' (by-lines naming the author, Arden's editor's notes; fixed, F-18), and the noise texts were up to 59 percent editors' matter (fixed in #63, F-20). So the run is repeated on the corrected corpus once #57 and #63 are approved and #64 (false refusals) is decided, at about $11 with the team's OK on the cost. Then M13 and M14 on it as the baseline. **Meeting 2, 2026-12-09:** Prof. Volkovich gave us the reference paper's own corpus files and asked us to work on them (I48), to calibrate the parameters (Q25, our reading: the Stage 2 sweep), and to produce results on the whole corpus first, corrections and further experiments after (I49). The corpus is switched to those files (#56, F-18). The pilots F-15 to F-17 ran on the earlier reconstruction; their findings about the method stand, their scores do not carry over |
| **Pipeline state** | **The pipeline is finished and it has now run against a real provider.** All six steps, `M` times, with noise injection, into an immutable run directory. On 2026-08-29 it made its first live calls and produced real deltas on real text. **It runs in Google Colab** through `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` (I30). |
| **Quality gates** | `ruff check`, `ruff format --check`, `mypy src` all clean; **882 tests pass, 4 skipped**, on Python 3.11 (branch `eliran/56-supplied-corpus` on `main` at `9f70faa`, 2026-12-15) |
| **CI** | **green at `9f70faa`** (`main` after #53, #55 and #48, merged 2026-12-15). The check job runs on Python 3.11 and 3.13 |
| **Corpus** | 49 creations, **1,058,194 words, read from the files the supervisors supplied** (`data/supplied/shakespeare/`, I48); `corpus verify` passes 71 checks. The held-out set adds The Sonnets, supplied as "text to classify" (F-18) |
| **LLM provider** | `gemini`, `openai` and `anthropic` implemented and registered, each behind its own optional extra. **Model of record `gemini-3.1-flash-lite`** (I44, a team decision of 2026-12-04). `gemini-3.5-flash`, chosen in I28 and still the provider default in `gemini.py`, **no longer exists** (`RESULTS.md` F-13), so every live command must name its model until the default changes. Swapping is one config key |
| **API key present** | **yes**, Gemini, project `mmlsa-phase-b`: in `.env` on the first computer and in Colab Secrets as `GEMINI_API_KEY`; none on the second computer. **Billing is set up since 2026-11-24**: paid Tier 1, prepay with auto-reload off, so the key stops rather than charging when the balance runs out. Google Cloud credit claimed on the billing account covers the measured cost of the remaining project |
| **Quota** | **paid Tier 1** since 2026-11-24, about 4,000 requests a minute and 4 million input tokens a minute for `gemini-3.1-flash-lite` (F-13). The free-tier figures it replaces are in F-12 and F-13. `configs/default.yaml` still asks for 4 per minute at concurrency 1; the notebook's `TIER = "paid"` raises that to 240 and 8. The offline backends are not throttled at all (`DECISIONS.md` I29) |
| **Blocked on** | **Nothing technical.** The run of record is done ($11.26). Each experiment after it waits for the team's approval of its cost (F-13's estimates, about $1.23 for the control experiment). The supervisors have not confirmed I42 to I47, and Q25 and Q26 wait for them |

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
| M10 | Stage 1, proof of concept | **three pilots, no run of record yet.** F-15 failed (one-play profile), F-16 passed the ranking with the bins of I42, F-17 measured the model without noise. The run of record waits for the approval of its cost |
| M11 | Stage 2, reproducibility and sensitivity | **code built, not run**: `experiment sensitivity` runs one run per `P`, then writes the stability, `P`-sweep and `M` tables and a verdict; tested on `configs/mini.yaml`. Merged 2026-12-04; waits for the run of record |
| M12 | Stage 3, full corpus run | **ran 2026-12-15, to be repeated.** Run `20261215T1019-3e835e18-s20260731-full`, $11.26: `tau` 0.0805, 9 suspicious, metric 1 pass, metric 3 fail (Q26), kappa 0.243 against the 2025 study (F-05, #60, draft). It predates the corpus fixes of #57 and #63, so it is repeated on the corrected corpus; the first run stays recorded |
| M13 | Stage 5, control experiment | **code built, not run** (#31, #32): `python -m mmlsa experiment control` runs end to end on `configs/mini.yaml` with the fake provider. Done only after a real run, which waits for the run of record (Q18 and Q20 decided in I42 and I46) |
| M14 | Validation test suite | **code built, not recorded** (#34): `experiment calibration`, `mixture`, `heldout` and `noise` run end to end on `configs/mini.yaml` with the fake provider, against a finished baseline run; `pytest tests/validation -q` replays recorded bundles and skips until one exists. Done only after the bundles are recorded from the run of record, which waits for M12 and Q21 |
| M15 | Reporting and finalization | **acceptance test passed 2026-12-15** (F-19): a clean checkout of `2f3fe70` plus the archive reproduces the run of record byte for byte with no key. Left: the results in `README.md`, the archive published for examiners, the final open-questions sweep. Before that, **code built**: `report --run-id R` writes `reports/R/report.md` (success metrics 1 and 3, the prior-study table, noise texts, included experiment verdicts); `release` packs a run with exactly the cache entries it used; `reproduce` replays it and compares `scores.csv` and `threshold.json` byte for byte, tested from an unpacked archive on `configs/mini.yaml`. Accepted only on the run of record (M12). The prior list holds 5 of 15 works (Q23) |
| M16 | Distance-metric comparison (optional) | not started |
| M17 | Iterative purification (optional) | not started |

**Phase 0 is complete and Phase 1 is underway.** The ordering principle in `docs/PLAN.md` worked as
intended: the measurement code was built and tested before anything touched a provider, and the LLM
layer was then built and tested without one either. Everything so far runs offline with no API key —
including the three live adapters, whose SDKs are stubbed in the tests.

What works end to end today: load the corpus, chunk it, send every chunk through the cache, the rate
limiter and the runner, measure the distance, aggregate, threshold, classify and plot. On 2026-12-15 it
did so for the whole corpus with 8,371 real requests (the run of record, F-05), and the run replays
from its saved answers byte for byte (F-19).

## What exists now

| Path | What it does |
|---|---|
| `src/mmlsa/config.py`, `settings.py` | Pydantic model, `extends` resolution, config hashing, four-layer precedence |
| `src/mmlsa/chunking.py` | Step 2, full coverage, trailing chunk kept |
| `src/mmlsa/distance/` | Step 4: tokenizer, FWED, registry |
| `src/mmlsa/pipeline/score.py` | Step 5, mean over chunks then over runs, failure accounting |
| `src/mmlsa/pipeline/classify.py` | Step 6, exact Otsu, skimage cross-check, GMM fallback, bimodality diagnostics |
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
| `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` | The pipeline in Google Colab: install, the whole method offline on `configs/mini.yaml`, then a live `compare` on Macbeth and Henry VIII with each step's output, then the same command again from the cache; Part 6 runs `configs/poc.yaml` (M10) behind a dry run, a cost estimate and `RUN_POC`; Part 7 replays the run of record from its archive at the run's own commit and draws its results (F-19); Part 8 times the cache on Drive. A free or paid `TIER` sets the request limits of every live command, and each live part prints its tokens and cost. Asked for at meeting 1; not a `docs/PLAN.md` milestone |

## Next actions

In order. Keep this list short; three to five items.

1. **Corpus fixes approved and merged:** #57 (the supplied corpus, with the review fixes) and #63 (the
   noise texts cut to the works). Decide and fix #64, the false refusals, since it changes which chunks
   are scored.
2. **Repeat the run of record** on the corrected corpus, about $11 after the team's OK on the cost, with
   repo-relative `cache` and `runs` so its snapshot needs no edit. Then update #60 with the new run, its
   report, archive and the notebook's `RECORD_RUN_ID`, and mark it ready.
3. **Show the supervisors the run of record** (Part 7 in Colab) and ask Q25, Q26 and Q27 (agenda items
   Q, R and S in `docs/MEETINGS.md`).
4. **The control experiment (M13)** on the new run, after the team approves its cost (about $1.23),
   then the validation checks and their bundles (#46); M16 by Miron (#61, design reviewed).
5. **Finish M15:** the results in `README.md`, the archive where an examiner can reach it, the final
   open-questions sweep; #65 (the replay's report header) and **#9** (the provider default).

## Blocked / waiting on

| Item | Waiting on | Since |
|---|---|---|
| Supervisor confirmation of the profile merge call | next meeting; `docs/OPEN_QUESTIONS.md` Q1 | 2026-08-15 |
| ~~The exact Gutenberg editions the reference paper used~~ | **answered 2026-12-09**: the supervisors gave us the paper's own files (I48, F-18); `docs/OPEN_QUESTIONS.md` Q12 resolved | 2026-08-15 |
| **`temperature = 0` cannot be sent to several current models** | next meeting; `docs/OPEN_QUESTIONS.md` Q14. **Partly answered 2026-08-29:** every reachable Gemini model accepts it, so the configuration of record does transmit the specified value | 2026-08-16 |
| **Whether the extraction prompt should require a single unified profile** | next meeting; `docs/OPEN_QUESTIONS.md` Q15. `docs/PROMPTS.md` is frozen, so this needs their word rather than an edit | 2026-08-29 |
| ~~Billing on the API project~~ | **done 2026-11-24**: Tier 1, prepay, auto-reload off. What the college reimburses is still agenda item C | 2026-08-29 |
| **How Step 1 is run, so that the profile describes the whole corpus** | next meeting; `docs/OPEN_QUESTIONS.md` Q18, agenda item J. Blocks M10: the pilot's profile described one play (F-15) | 2026-11-26 |
| **Whether the noise step raises every delta** | next meeting; `docs/OPEN_QUESTIONS.md` Q19, agenda item K. In the pilot, run 1 without noise scored about half of runs 2 and 3 (F-15) | 2026-11-26 |
| **How success metric 3's failure is read, and whether the chunk-level comparison is reported beside it** | next meeting; `docs/OPEN_QUESTIONS.md` Q26, agenda item R | 2026-12-15 |
| **The repeated run of record** | Miron's approval of #57 and #63, a decision on #64, and the team's OK on the cost (about $11) | 2026-12-15 |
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
