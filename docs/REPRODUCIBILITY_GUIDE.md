# Appendix 1 — Reproducibility Guide

*Capstone Project Phase B, project 26-2-R-6: Multi-Modal LLM Style Analysis.*

This guide is for anyone who wants to reproduce the results reported in the project book: a
supervisor, the peer examiner, or a future researcher. It gives the exact commands, the parameters
they use and the outputs to expect, for the runs that produced the reported numbers.

There are two ways to reproduce the results:

| Path | What it does | Needs | Time | Cost |
|---|---|---|---|---|
| **A. Replay** (recommended) | Re-runs every step of the method from the model answers recorded in the original run, and checks that the scores come out byte for byte the same | Python, the repository, the release archive | minutes | none |
| **B. Live re-run** | Sends every request to the model again | Python, the repository, a paid API key | about 40 minutes for the full corpus on a paid key (the run of record took 36); a free key's daily limit is far below a full run | about $11 at the December 2026 prices |

Path A reproduces the reported numbers exactly. Path B reproduces the method: a language model at
temperature 0 is close to deterministic but not exactly so, so a live re-run gives scores close to,
not identical with, the reported ones. Section 6 explains why that is expected.

**The run of record.** Every number in the book's results chapter comes from this run, or from the
experiments built on it (section 8). It was made on 2026-12-16 (`docs/RESULTS.md` F-21).

| | |
|---|---|
| Run id | `20261216T1757-ff6f0132-s20260731-full` |
| Code | commit `b5defab1cee56123c116ed2f9c87475873872d73`, clean tree (`dirty: false`) |
| Python | 3.11.15, package version 0.1.0 |
| Model | provider `gemini`, model `gemini-3.1-flash-lite`, temperature 0 |
| Calls | 8,179, all live, none failed: 65 for the style profile, 8,114 rewrites |
| Result | `tau` = 0.0487 (`otsu_exact`, bimodality flagged); 9 of the 49 creations suspicious |
| Archive | `20261216T1757-ff6f0132-s20260731-full.tar.gz`, 48,949,581 bytes, SHA-256 `d568d8ca9ffa114cb5afdb73c5bdd21df327794f5ece46fe14dd3b5a056eb7da` |
| Release | [`run-of-record-2026-12-16`](https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis/releases/tag/run-of-record-2026-12-16), tagged at `b5defab`: the archive and its `.sha256` |

**Status.** The run of record and its experiments are made, and every value in this guide is exact.
The archive is published as a GitHub release (2026-12-17), and a copy downloaded from it without
signing in has the SHA-256 above. The replay of section 4 was tested from the same archive on a clean
checkout with no key (F-19).

**The 20 runs at 800 words** (F-26) have a release of their own, [`runs-800-words-2026-12-24`](https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis/releases/tag/runs-800-words-2026-12-24). They stand
beside the run of record and do not replace it. Section 4 replays them in the same way, with this run id
and at this commit:

| | |
|---|---|
| Run id | `20261224T0913-0686a34e-s20260731-full` |
| Code | commit `8a25ed804af267360293f3815be155227019c602`, clean tree |
| Calls | 30,113, none failed. The 65 profile answers of runs 1 to 3 are the run of record's own, read from the cache; the rest were made for these runs |
| Result | `tau` = 0.0533 (`otsu_exact`, bimodality flagged); 12 of the 49 creations suspicious, five of them borderline |
| Archive | `20261224T0913-0686a34e-s20260731-full.tar.gz`, 314,568,074 bytes, SHA-256 `6416c18503c09bef8dd9b9350d9fcfb489a3f90571d63a4df806672bc17bc2b3` |
| Replay | tested from the archive in a fresh clone with no key: byte for byte, in about 2 minutes on a laptop |

---

## 1. Requirements

- **Python 3.11, 3.12 or 3.13.** The reported runs were made on 3.11.
- **Git.**
- About 1 GB of free disk space for the environment and a full run directory.
- Windows, macOS or Linux. Or no installation at all: Google Colab (section 7).
- For path B only, an API key for the model provider (section 5).

No GPU is needed: the model runs at the provider, and everything else is ordinary arithmetic.

## 2. Install

```bash
git clone https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis.git
cd Multi-Modal-LLM-Style-Analysis

python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate

pip install -e ".[dev]"
```

**Check out the run's commit.** To reproduce with the exact source code of the reported run, check
out the commit it was made at before installing: `git checkout b5defab`. `reproduce` (section 4)
warns when the code checked out is not that commit.

**Check the installation.** Both commands must succeed:

```bash
python -m mmlsa --help
python -m mmlsa corpus verify
```

`corpus verify` checks the 49 texts under `data/corpus/` against the checksums in
`data/manifest.json` and must end with every check passing. The texts are part of the repository,
so nothing is downloaded. (`python -m mmlsa corpus fetch` rebuilds them from the supplied files and
from the Project Gutenberg downloads kept in `data/_raw/`, but reproduction does not need it.)

**Optional: run the test suite.** It makes no network call and needs no key:

```bash
MMLSA_ALLOW_LIVE=0 pytest -q        # Windows PowerShell: $env:MMLSA_ALLOW_LIVE="0"; pytest -q
```

## 3. A first run in seconds, with no key

Before the real data, run the whole method once on a three-text example with a built-in offline
model. It exercises every step and every output file:

```bash
python -m mmlsa run --config configs/mini.yaml --provider fake --run-id demo
python -m mmlsa report --run-id demo --config configs/mini.yaml
```

Expected: the first command ends with `tau 0.0517 (otsu_exact)` and `suspicious 1 of 3`, naming
`mini_beta`, and creates `runs/demo/`; the second writes `reports/demo/report.md`. These numbers are
fixed, so a different value means the installation differs from the one the project was tested on.

## 4. Path A: replay the reported run

### 4.1 Get the release

From the release [`run-of-record-2026-12-16`](https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis/releases/tag/run-of-record-2026-12-16), download the archive and its checksum
file into the repository root, then check the archive and unpack it. Below, `RUN_ID` is the run of record's id:

```bash
RUN_ID=20261216T1757-ff6f0132-s20260731-full
sha256sum -c $RUN_ID.tar.gz.sha256          # must print: 20261216T1757-ff6f0132-s20260731-full.tar.gz: OK
tar -xzf $RUN_ID.tar.gz                     # creates runs/$RUN_ID/ and cache/
```

(Windows PowerShell: `Get-FileHash 20261216T1757-ff6f0132-s20260731-full.tar.gz -Algorithm SHA256`
must print `D568D8CA9FFA114CB5AFDB73C5BDD21DF327794F5ECE46FE14DD3B5A056EB7DA`; `tar` is built into
Windows 10 and later.)

The archive holds the finished run directory and exactly the recorded model answers that run used,
one file per request, named by a SHA-256 hash of the request.

### 4.2 Reproduce

```bash
python -m mmlsa reproduce --run-id 20261216T1757-ff6f0132-s20260731-full
```

This reads the run's own configuration from `runs/<run id>/config.snapshot.yaml`, re-runs all six
steps of the method in **replay mode** into a temporary folder, and compares the result with the
released run. Replay mode never contacts a model: every request is answered from `cache/`, and an
answer that is missing is an error (exit code 2), not a request. No API key is needed. A request that
failed in the original run fails again in the replay, as the run's ledger records, so a run with an
allowed failure reproduces too.

**Expected output** (the replay folder differs per machine):

```
replayed run    <temporary folder>/20261216T1757-ff6f0132-s20260731-full
  scores.csv       identical
  threshold.json   identical
record          <temporary folder>/20261216T1757-ff6f0132-s20260731-full.reproduction.json
REPRODUCED      byte for byte
```

One line before these may begin with `WARNING` and say that the code "has local changes". The archive, its
checksum file and `RELEASE.md`, unpacked into the repository, count as such changes. When `git status --short`
lists only these three, the code is the run's own and the warning can be ignored.

`scores.csv` holds every creation's score and label; `threshold.json` holds the threshold `tau` and
its diagnostics. Byte-for-byte equality of both means every number in the book's results tables is
reproduced. The command exits with code 0 when they match and 1 when they do not.

**On Python 3.12 or later, one column needs newer code.** The two released runs were made on Python 3.11.
Since 3.12 the built-in `sum()` rounds in another way, and under the runs' own code that moves the last digit
of `score_length_weighted`, a diagnostic column no label uses: `scores.csv` then reads `DIFFERENT`. Either
replay on Python 3.11, or use the newest code in place of the run's commit: it adds in the same way on
every version (#109) and prints a warning that the code is not the run's own. Part 7 of the notebook does this
in Colab.

The same replay without the comparison, writing a normal run directory, is below. Name the model:
the cache is keyed by it, and the default in the code may differ from the model of the run.

```bash
python -m mmlsa run --config configs/full.yaml --set llm.model_id=gemini-3.1-flash-lite --mode replay
```

### 4.3 Regenerate the report

```bash
python -m mmlsa report --run-id 20261216T1757-ff6f0132-s20260731-full --config configs/full.yaml
```

This writes `reports/20261216T1757-ff6f0132-s20260731-full/`: `report.md` with the tables of the
book's results chapter, the same tables as CSV, and the figures. It sends no request. The report
made from the original run is committed in that folder, so the two can be compared file by file.
The figures are redrawn from the run's `scores.csv` and `threshold.json` each time the report is
written, so compare the tables; the images depend on the plotting library's version.
Section 8 maps each part to the book.

The two figures of the book are drawn from the committed run directories, with no archive and no key:
`python docs/book/figures/draw.py`.

## 5. Path B: re-run live

### 5.1 The key

Create a file `.env` in the repository root (copy `.env.example`) containing

```
GEMINI_API_KEY=<your key>
```

and install the provider's client: `pip install -e ".[gemini]"`. The key is read from the
environment only. It is never written to any file the program creates.

### 5.2 The parameters of the run of record

All parameters live in one configuration file, `configs/full.yaml`, which inherits every value it
does not set from `configs/default.yaml`. The values that define the reported run:

| Parameter | Key | Value |
|---|---|---|
| Corpus | `corpus.include_ids` | all 49 creations in `data/corpus/`, 1,056,432 words |
| Chunk length `P` | `chunking.P` | 400 words |
| Independent runs `M` | `run.M` | 3 |
| Noise injection | `noise.enabled` | on: run 1 plain, runs 2 and 3 each add one foreign text from `data/noise_pool/`, chosen by the seed: The Fatal Dowry in run 2, James the Fourth in run 3 |
| Model | `llm.provider`, `llm.model_id` | `gemini`, `gemini-3.1-flash-lite` |
| Request rate | `llm.requests_per_minute`, `llm.concurrency` | 240 and 8; they change how fast requests are sent, not what is sent |
| Temperature | `llm.temperature` | 0.0 |
| Distance | `distance.metric` | `fwed`, function words from `data/function_words/en_core_v1.txt` |
| Threshold | `classify.method` | `otsu_exact`, borderline band 0.01 |
| Seed | `run.seed` | 20260731 |

The authoritative record is the run's own `config.snapshot.yaml`, which holds every resolved value,
defaults included. If it differs from this table, the snapshot is right.

### 5.3 Run

Always look at the plan first. `--dry-run` prints the number of calls and the estimated tokens and
sends nothing:

```bash
python -m mmlsa run --config configs/full.yaml --set llm.requests_per_minute=240 --dry-run
python -m mmlsa run --config configs/full.yaml --set llm.requests_per_minute=240
```

These are the commands the run of record was made with. `configs/full.yaml` sets the model and a
concurrency of 8; `llm.requests_per_minute=240` suits a paid key, and without it the default, sized
for a free tier, is far slower. The dry run plans 8,166 calls (with retries, the run of record made
8,179). The command prints the run id and the threshold when it finishes, and writes
`runs/<new run id>/` with the files in section 8.

An interrupted run is resumed with the same command plus `--run-id <run id>`. Requests already
answered are read from `cache/` and are not paid for again.

## 6. What "reproduced" means here

- **Replay (path A) is exact.** The deterministic steps (chunking, distance, averaging, threshold)
  are pure functions of the recorded model answers, so the same answers give the same bytes.
  This is checked automatically by `tests/integration/test_report_release.py`, which releases a run,
  unpacks it into an empty folder and reproduces it from the archive alone.
- **A live re-run (path B) is close, not identical.** Even at temperature 0, a hosted model may
  return a slightly different text for the same request, and providers update models behind a
  name. Expect individual scores to move a little. What should hold is what the book claims: the
  same creations on each side of the threshold, apart from those it reports as borderline. The
  stability of labels across independent runs is what the Stage 2 experiment (section 8) measures.
- **Caching makes repeated runs free.** Every answer is stored under a hash of its request, so
  running the same command again costs nothing and returns the same result.

## 7. In Google Colab, with nothing installed

Open `notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` from the repository's README ("Open in
Colab") and choose Runtime → Run all. It clones the repository, installs it, runs section 3's
offline example, and, with a key stored in Colab Secrets as `GEMINI_API_KEY`, makes a small live
run and shows each step's output. Without a key the live part is skipped.

Part 7 of the notebook is path A in Colab, from any Google account. It reads the archive from
`MyDrive/mmlsa/release/` when the account's Drive has it, and otherwise downloads it from the
release to Colab's temporary disk. Either way it checks the SHA-256 against the published one,
checks out commit `b5defab` into a folder of its own, runs `reproduce` and `report`, and draws the
results. It needs no key and sends no model request. Only if the archive cannot be had at all, with no
internet for instance, does it show the results committed in the repository instead, which is a
display, not a reproduction. Sections 7.8 to 7.11 then show the four experiments made on the run:
the control experiment, the noise check, the Stage 2 sweep and the calibration check. They are read
from the experiments' directories in `runs/`, so they too are a display of committed results. So are
section 7.13, the twenty runs at 800 words asked for at the meeting of 2026-12-23 (`docs/RESULTS.md` F-26),
and section 7.14, the comparison with other distances and classifiers (F-25).

## 8. Outputs, and where they appear in the book

A run directory `runs/<run id>/`:

| File | Contents |
|---|---|
| `manifest.json` | run id, code commit, provider and model, seed, start and end time, call and token counts |
| `config.snapshot.yaml` | every parameter of the run, resolved |
| `profiles/run_<i>_merged.json` | the style profile extracted in run `i` |
| `chunks/<creation>.jsonl` | the 400-word chunks of each creation |
| `rewrites/run_<i>/<creation>.jsonl` | each chunk's rewrite in run `i` |
| `deltas/run_<i>.csv` | the distance of every chunk in run `i` |
| `scores.csv` | per creation: the score of each run, their mean and standard deviation, the label, borderline flag |
| `threshold.json` | `tau`, the method, and the bimodality diagnostics |
| `noise_diagnostics.csv` | the score of each injected foreign text, which should lie above `tau` |
| `figures/` | `sorted_scatter.png`, `histogram.png`, `run_variance.png` |
| `calls.jsonl` | every model request and response, with the model version the provider reported, tokens, latency and time |

The report `reports/20261216T1757-ff6f0132-s20260731-full/report.md` and the experiments. Below,
`RECORD` is the run of record, `20261216T1757-ff6f0132-s20260731-full`; every command is
`python -m mmlsa ...` and was run at commit `b5defab` with `--set llm.requests_per_minute=240` added
to each one that calls the model.

| Book result | Command | Output | Run | Result (`docs/RESULTS.md`) |
|---|---|---|---|---|
| Scores, threshold, suspicious set | `run --config configs/full.yaml` | `scores.csv`, `threshold.json`, `figures/` | `RECORD` | `tau` 0.0487, 9 of 49 suspicious (F-21) |
| Success metric 1: stable labels | `report --run-id RECORD` | report section "Success metric 1" | `RECORD` | pass (F-21) |
| Stability across runs and `P` | `experiment sensitivity --config configs/sensitivity.yaml --set llm.concurrency=8 --yes` | the sweep's `summary.md` | `20261216T1848-c53f0f1b-s20260731-sensitivity` | no label moves across 5 runs or `P` 200 to 600 (F-03, F-04) |
| Success metric 2: the profile matters | `experiment control --config configs/full.yaml --yes` | `control.json`, `summary.md` | `20261216T1839-ff6f0132-s20260731-full` | pass, two-sided p = 6.3e-15 (F-06) |
| Success metric 3: consensus cases | `report --run-id RECORD` | report section "Success metric 3" | `RECORD` | fail, 1 of 5 (F-21, Q26) |
| Agreement with the prior study | `report --run-id RECORD` | report section and `prior_agreement.csv` | `RECORD` | kappa 0.135 (F-21) |
| Calibration check | `experiment calibration --config configs/full.yaml --baseline RECORD --yes` | `calibration.json`, `summary.md` | `20261216T1841-ff6f0132-s20260731-calibration` | pass, 99 of 100 chunks (F-22) |
| Mixture check | `experiment mixture --config configs/full.yaml --baseline RECORD --yes`; the larger passages add `--set experiment.mixture.splice_words=4000` or `8000` | `mixture.json`, `mixture_chunks.csv`, `summary.md` | `20261224T1129-f08a83cc-s20260731-mixture`; `20261224T1130-7f973c56-s20260731-mixture`, `20261224T1131-8c18ac5c-s20260731-mixture` | fail, 0 of 3 flagged, 1 of 3 located (F-07) |
| Held-out check | `experiment heldout --config configs/full.yaml --baseline RECORD --yes` | `heldout.json`, `summary.md` | `20261224T1130-f08a83cc-s20260731-heldout` | fail, 6 of 8 (F-27) |
| Noise robustness | `run --config configs/full.yaml --set noise.enabled=false`, then `experiment noise --config configs/full.yaml --with-noise RECORD --without-noise 20261216T1943-8a6766d3-s20260731-full` | `noise.json`, `summary.md` | `20261216T1943-8a6766d3-s20260731-full`, `20261216T2008-167df6c8-s20260731-noise` | pass, 0 of 34 labels change (F-08) |

Every experiment command prints its plan (calls and tokens) and stops unless `--yes` is given.
Each experiment writes its own run directory under `runs/`; their small files are committed there,
so every number in the table can be read without running anything. Once the checks are recorded
as bundles, they will sit under `tests/fixtures/recorded_runs/` and replay with
`pytest tests/validation -q` (#46); until then those tests are skipped.
