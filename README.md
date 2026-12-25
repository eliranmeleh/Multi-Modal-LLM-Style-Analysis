# Multi-Modal LLM Style Analysis

Detecting misattributed creations in a literary corpus through LLM-based style normalization.

Braude College of Engineering, Software Engineering Department. Capstone Project, code 26-2-R-6.
Eliran Melihov and Miron Hanukaiev. Advisors: Dr. Renata Avros and Prof. Zeev Volkovich.

---

## Idea

Ask a large language model to rewrite a passage into the dominant style of a corpus. A passage already
written in that style barely changes. A passage by a different hand must change substantially. The size
of the required change is a measurable stylistic distance, and it separates the two cases.

The pipeline is unsupervised and zero-shot. It needs no corpus of comparison authors, trains no
classifier, and produces a per-creation score that reads in plain stylistic terms: the share of function
words the model had to alter.

The running corpus is the 49 creations attributed to William Shakespeare, chosen so that results can be
compared against published computational stylometry on the same texts. Nothing in the method is specific
to that corpus. No author name is hard-coded anywhere in the source.

## Method

Six steps, executed as `M` independent runs whose per-creation scores are averaged.

| Step | What happens |
|------|--------------|
| 1 | A style profile is extracted from the full corpus by the LLM. The prompt names no author. |
| 2 | Every creation is split into consecutive same-size chunks of `P` words. Full coverage, no sampling. |
| 3 | Each chunk is rewritten under that run's profile, preserving content and changing only style. |
| 4 | A style distance is computed between each chunk and its rewrite. The metric developed with the method is the Function-Word Edit Distance. |
| 5 | Chunk distances are averaged into a per-creation score, then averaged across the `M` runs. The spread across runs is a confidence diagnostic. |
| 6 | A parameter-free one-dimensional threshold splits the scores into authentic and suspicious. |

The Function-Word Edit Distance between a chunk `c` and its rewrite `r`:

```
delta(c, r) = lev( FW(c), FW(r) ) / max( |FW(c)|, |FW(r)| )
```

where `FW(x)` is the ordered sequence of function words in `x`, drawn from a fixed list of approximately
120 modern and Early Modern English forms, and `lev` is the Levenshtein distance between the two
sequences. The value lies in `[0, 1]` and reads directly as the proportion of function-word usage that
had to change.

The distance metric and the threshold method are both treated as one option among several, compared
empirically rather than assumed.

## Run it in Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/eliranmeleh/Multi-Modal-LLM-Style-Analysis/blob/main/notebooks/Multi-Modal-LLM-Style-Analysis.ipynb)

`notebooks/Multi-Modal-LLM-Style-Analysis.ipynb` runs the pipeline in the browser with nothing installed locally:
open it in Colab and choose Runtime → Run all. It downloads this repository, installs it, runs the
whole method end to end on a tiny offline example, then has Gemini rewrite passages of *Macbeth* and
*Henry VIII* and shows each step's output: the style profile, a passage beside its rewrite with the
changed function words highlighted, and the distance. The live part needs a Gemini key in Colab
Secrets under the name `GEMINI_API_KEY`; without one it is skipped. Results and the saved model
answers go to Google Drive (`MyDrive/mmlsa`), so running it again issues no new calls.

## Install

Python 3.11 to 3.13. Development and CI use 3.11; Google Colab runs 3.13.

```bash
git clone https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis.git
cd Multi-Modal-LLM-Style-Analysis

uv venv --python 3.11 .venv                  # or use any Python 3.11 interpreter
uv pip install --python .venv -e ".[dev]"    # or: pip install -e ".[dev]"

cp .env.example .env      # then add an API key for the chosen provider
```

The three provider SDKs are optional extras — install only the one you intend to use:

```bash
pip install -e ".[gemini]"      # google-genai   -> GEMINI_API_KEY
pip install -e ".[openai]"      # openai         -> OPENAI_API_KEY
pip install -e ".[anthropic]"   # anthropic      -> ANTHROPIC_API_KEY
```

Keys are read from the environment only, never from a configuration file. `.env` is loaded from the
working directory by every command, and an exported variable takes precedence over the file.

## Use

```bash
python -m mmlsa corpus fetch                             # download and normalize the corpus
python -m mmlsa corpus verify                            # checksums and integrity

python -m mmlsa run --config configs/poc.yaml --dry-run  # call count and token estimate, no requests
python -m mmlsa run --config configs/poc.yaml            # proof-of-concept subset
python -m mmlsa run --config configs/full.yaml           # full corpus

python -m mmlsa report --run-id <run_id>
```

Run without an API key at all, for development and testing:

```bash
python -m mmlsa run --config configs/mini.yaml --provider fake
```

## Reproducing a published run

Step by step, with the parameters and expected outputs: [`docs/REPRODUCIBILITY_GUIDE.md`](docs/REPRODUCIBILITY_GUIDE.md).
To extend the experiment, change the model or the distance, or run it on another author:
[`docs/RESEARCH_CODE_GUIDE.md`](docs/RESEARCH_CODE_GUIDE.md).

Every LLM call is content-addressed and logged. A recorded run can be replayed exactly, offline and with
no API calls and no key. Download a release archive and its `.sha256` from the repository's GitHub
releases. There are two: [`runs-800-words-2026-12-24`](https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis/releases/tag/runs-800-words-2026-12-24) holds
the 20 runs at 800 words, and the run of record is the release
[`run-of-record-2026-12-16`](https://github.com/eliranmeleh/Multi-Modal-LLM-Style-Analysis/releases/tag/run-of-record-2026-12-16). Its `RELEASE.md` names the commit the run was made at; check it out first, so the replay runs
the same code. Then unpack the archive in the repository root (it holds `runs/<run_id>/` and exactly
the cached answers that run used), and run:

```bash
git checkout <commit from RELEASE.md>
python -m mmlsa reproduce --run-id <run_id>
```

This re-runs the run from its own configuration snapshot in replay mode, into a scratch folder, and
compares `scores.csv` and `threshold.json` byte for byte with the released run. It prints `REPRODUCED`
or exits with code 1, and warns when the code checked out is not the run's commit. An answer missing
from the cache is an error (exit code 2), never a request; a call that failed in the original run
fails again in the replay, as its ledger records.
`python -m mmlsa run --config configs/full.yaml --mode replay` does the same run without the comparison.

Each run writes an immutable directory under `runs/` containing the resolved configuration, the extracted
profiles, per-chunk distances, per-creation scores, the threshold, the figures, and a complete ledger of
every call with its prompt, response, model version and timestamp.

## Results

The run of record, 16 December 2026: all 49 creations, chunks of 400 words, three runs, `gemini-3.1-flash-lite`
at temperature 0. The full report is
[`reports/20261216T1757-ff6f0132-s20260731-full/report.md`](reports/20261216T1757-ff6f0132-s20260731-full/report.md),
and every finding, with its run id, is in [`docs/RESULTS.md`](docs/RESULTS.md).

![Every creation's score as a distance from the threshold, at 400 and at 800 words](docs/book/figures/fig1_scores.png)

**Suspicious, highest score first:** The London Prodigal, The Puritan Widow, A Yorkshire Tragedy, The Two Noble
Kinsmen, Sir John Oldcastle, Thomas Lord Cromwell, The Merry Wives of Windsor, The Merry Devil of Edmonton and
King Henry VIII. Seven of the nine are plays usually counted as apocryphal.

| Success metric, fixed before any measurement | Result | Verdict |
|---|---|---|
| Labels are stable across the runs | 0 of 30 judged creations change label | pass |
| The extracted profile matters, beyond the model's own idea of the author | mean distance 0.029 with it, 0.075 without; p = 6.3e-15 | pass |
| At least 4 of 5 known collaborations are flagged | 1 of 5 | **fail** |

Of the four validation checks two pass (a passage rewritten again gets the same score; labels hold without the foreign
texts) and two fail: 6 of 8 reserved texts are classified correctly, and a passage of Marlowe put into a work raises
its score without making it suspicious.

**What it means.** The method ranks most whole works by other hands high, not all: it misses Marlowe and Bacon among the
reserved texts, so "authentic" does not mean "by Shakespeare". It does not find a co-author's share within a play. The gap at the threshold is narrow, so the result reads best as a ranking with a clear top group.

**Longer chunks and more runs.** At Prof. Volkovich's request all 49 were run again with chunks of 800 words
and 20 runs. The same nine stay suspicious, and three join them at the edge of the threshold: Pericles, King
Henry V and Arden of Feversham. From the seventh run on the list does not change. The stability metric fails
there, because of one short poem (1 of 19 judged creations), and still only 1 of the 5 known collaborations is
flagged.

`python -m mmlsa report --run-id <run_id>` writes the report of any run: every score against the threshold, the
suspicious set, the success metrics and the agreement with the published findings on the same corpus.

## Repository layout

```
src/mmlsa/       pipeline, distance metrics, LLM providers, reporting
configs/         run configurations
data/            corpora, function-word list, manifests
docs/            specification, architecture, data, prompts, plan, experiments, testing, decisions
notebooks/       Multi-Modal-LLM-Style-Analysis.ipynb, the pipeline step by step in Google Colab
tests/           unit, contract, integration, data-integrity and validation suites
runs/            run artifacts
book/            the Phase A project book (submission document)
presentation/    the Phase A final presentation
```

Start with `docs/SPEC.md` for the method and `docs/ARCHITECTURE.md` for the code.
`docs/STATUS.md` says where the implementation currently stands.

## Related work

Volkovich, Z., and Avros, R. (2025). Comprehension of the Shakespeare authorship question through deep
impostors approach. *Digital Scholarship in the Humanities*, 40(1), 308–328.
https://doi.org/10.1093/llc/fqaf009

This project continues that line of research on the same corpus, exploring an unsupervised, LLM-based
alternative to the trained-classifier approach.

## Licence

MIT. Corpus texts are public domain, sourced from Project Gutenberg; see
`data/corpus/LICENSE_SOURCES.md`.
