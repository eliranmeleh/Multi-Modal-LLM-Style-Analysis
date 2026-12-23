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
| **Current milestone** | M12 — Stage 3, the run of record. **Meeting 2, 2026-12-09:** Prof. Volkovich gave us the reference paper's own corpus files and asked us to work on them (I48), to calibrate the parameters (Q25, our reading: the Stage 2 sweep), and to produce results on the whole corpus first, corrections and further experiments after (I49). The corpus is switched to those files (#56, F-18). The pilots F-15 to F-17 ran on the earlier reconstruction; their findings about the method stand, their scores do not carry over |
| **Pipeline state** | **The pipeline is finished and it has now run against a real provider.** All six steps, `M` times, with noise injection, into an immutable run directory. On 2026-08-29 it made its first live calls and produced real deltas on real text. **It runs in Google Colab** through `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` (I30). |
| **Quality gates** | `ruff check`, `ruff format --check`, `mypy src` all clean; **882 tests pass, 4 skipped**, on Python 3.11 (branch `eliran/56-supplied-corpus` on `main` at `9f70faa`, 2026-12-15) |
| **CI** | **green at `9f70faa`** (`main` after #53, #55 and #48, merged 2026-12-15). The check job runs on Python 3.11 and 3.13 |
| **Corpus** | 49 creations, **1,058,194 words, read from the files the supervisors supplied** (`data/supplied/shakespeare/`, I48); `corpus verify` passes 71 checks. The held-out set adds The Sonnets, supplied as "text to classify" (F-18) |
| **LLM provider** | `gemini`, `openai` and `anthropic` implemented and registered, each behind its own optional extra. **Model of record `gemini-3.1-flash-lite`** (I44, a team decision of 2026-12-04). `gemini-3.5-flash`, chosen in I28 and still the provider default in `gemini.py`, **no longer exists** (`RESULTS.md` F-13), so every live command must name its model until the default changes. Swapping is one config key |
| **API key present** | **yes**, Gemini, project `mmlsa-phase-b`: in `.env` on the first computer and in Colab Secrets as `GEMINI_API_KEY`; none on the second computer. **Billing is set up since 2026-11-24**: paid Tier 1, prepay with auto-reload off, so the key stops rather than charging when the balance runs out. Google Cloud credit claimed on the billing account covers the measured cost of the remaining project |
| **Quota** | **paid Tier 1** since 2026-11-24, about 4,000 requests a minute and 4 million input tokens a minute for `gemini-3.1-flash-lite` (F-13). The free-tier figures it replaces are in F-12 and F-13. `configs/default.yaml` still asks for 4 per minute at concurrency 1; the notebook's `TIER = "paid"` raises that to 240 and 8. The offline backends are not throttled at all (`DECISIONS.md` I29) |
| **Blocked on** | **Nothing technical.** The run of record waits for the team's approval of its cost: **8,263 new calls, about $12** for the full-corpus run (dry run of 2026-12-15 on the new corpus; F-13's prices), and **$37 to $47 with every experiment after it** (F-13). The saved answers of the pilots do not apply to the new texts. The supervisors have not confirmed I42 to I47; I49 runs with them as they stand |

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
| M12 | Stage 3, full corpus run | not started |
| M13 | Stage 5, control experiment | **code built, not run** (#31, #32): `python -m mmlsa experiment control` runs end to end on `configs/mini.yaml` with the fake provider. Done only after a real run, which waits for the run of record (Q18 and Q20 decided in I42 and I46) |
| M14 | Validation test suite | **code built, not recorded** (#34): `experiment calibration`, `mixture`, `heldout` and `noise` run end to end on `configs/mini.yaml` with the fake provider, against a finished baseline run; `pytest tests/validation -q` replays recorded bundles and skips until one exists. Done only after the bundles are recorded from the run of record, which waits for M12 and Q21 |
| M15 | Reporting and finalization | **code built, not accepted**: `report --run-id R` writes `reports/R/report.md` (success metrics 1 and 3, the prior-study table, noise texts, included experiment verdicts); `release` packs a run with exactly the cache entries it used; `reproduce` replays it and compares `scores.csv` and `threshold.json` byte for byte, tested from an unpacked archive on `configs/mini.yaml`. Accepted only on the run of record (M12). The prior list holds 5 of 15 works (Q23) |
| M16 | Distance-metric comparison (optional) | **code built, not run on the run of record** (#59, I51): `experiment metrics --baseline R` rescores a finished run under five distances and five classifiers with no call, tested on `configs/mini.yaml`. The comparison of record waits for the repeated run of record |
| M17 | Iterative purification (optional) | not started |

**Phase 0 is complete and Phase 1 is underway.** The ordering principle in `docs/PLAN.md` worked as
intended: the measurement code was built and tested before anything touched a provider, and the LLM
layer was then built and tested without one either. Everything so far runs offline with no API key —
including the three live adapters, whose SDKs are stubbed in the tests.

What works end to end today: load the corpus, chunk it, send every chunk through the cache, the rate
limiter and the runner, measure the distance, aggregate, threshold, classify and plot. What has never
happened is a single real request. Until one does, no claim about the method is evidence.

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
| `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` | The pipeline in Google Colab: install, the whole method offline on `configs/mini.yaml`, then a live `compare` on Macbeth and Henry VIII with each step's output, then the same command again from the cache; Part 6 runs `configs/poc.yaml` (M10) behind a dry run, a cost estimate and `RUN_POC`; Part 7 times the cache on Drive. A free or paid `TIER` sets the request limits of every live command, and each live part prints its tokens and cost. Asked for at meeting 1; not a `docs/PLAN.md` milestone |

## Next actions

In order. Keep this list short; three to five items.

1. **Merge #56 (the supplied corpus) after Miron's review**, then **approve and start the run of record
   (M12)** on it, as asked at meeting 2 (I49). `run --config configs/full.yaml --set
   llm.model_id=gemini-3.1-flash-lite --dry-run` first: 65 profile calls and 8,199 rewrites, 8,263 of
   them new, about $12. Use the paid limits (240 requests a minute, concurrency 8). Run 1 is also the
   variant without noise (I45, F-17).
2. **Confirm what "calibrate the parameters" means** (Q25). Our reading is the Stage 2 sweep
   (`configs/sensitivity.yaml`, about $11 on the five proof-of-concept plays); if it picks a `P` other
   than 400, the run of record is repeated at that `P`.
3. **After the run of record:** `report`, the control experiment, then the checks with `--baseline
   <run id>` and their bundles (#46), The Sonnets among the held-out texts; fill `<RUN_ID>` and
   `<RELEASE_URL>` in the two guides and the results in the book. Q21 points 4 and 5 and Q22's second
   point should be settled before the checks are recorded.
4. **#9: make `gemini-3.1-flash-lite` the provider default** (Miron), so commands stop needing
   `--set llm.model_id=...`.
5. **Review #51** (Miron, the notebook's resume under the run's commit).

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
