# TRACEABILITY

Every requirement and every method step in the approved Phase A book, mapped to the module that
implements it and the test that proves it.

Two uses. During development it answers "where does this live" without a search. At submission it is the
artifact that shows the implementation actually covers the specification, which is exactly what the
Phase B report and the defence are asked to demonstrate.

Keep it current. A stale traceability matrix is worse than none, because it asserts coverage that is
not there.

---

## Method steps (book section 4.6)

| Step | Book | Module | Primary tests |
|------|------|--------|---------------|
| 1. Style-profile extraction | 4.6.1 Step 1 | `pipeline/profile.py`, `pipeline/profile_sources.py` (the one-creation check, I37) | `unit/test_prompt_neutrality.py`, `unit/test_profile_sources.py`, `integration/test_pipeline_end_to_end.py`, `integration/test_orchestrator.py` |
| 2. Full-text chunking | 4.6.1 Step 2 | `chunking.py` | `unit/test_chunking.py` |
| 3. LLM rewriting | 4.6.1 Step 3 | `pipeline/rewrite.py` | `unit/test_rewrite_validation.py` |
| 4. Function-Word Edit Distance | 4.6.1 Step 4, 4.6.3 | `distance/fwed.py`, `distance/tokenize.py`; the M16 alternatives `distance/frequency.py`, `distance/signal.py` (I51) | `unit/test_fwed.py`, `unit/test_tokenize.py`, `unit/test_function_words.py`, `unit/test_distances.py` |
| 5. Per-creation aggregation | 4.6.1 Step 5 | `pipeline/score.py` | `unit/test_aggregate.py` |
| 6. Threshold classification | 4.6.1 Step 6 | `pipeline/classify.py`; `kmedoids_2` and `isolation_forest` for M16 (I51) | `unit/test_otsu.py`, `unit/test_classifiers.py` |
| `M` independent runs, noise injection | 4.6.1, 4.9 | `pipeline/orchestrator.py`, `pipeline/noise.py` | `unit/test_noise_selection.py`, `integration/test_pipeline_end_to_end.py` |
| Pseudocode (Figure 2) | 4.6.2 | `pipeline/orchestrator.py` | `integration/test_pipeline_end_to_end.py` |
| Optional purification | 4.6.1, 4.3 Stage 4 | `experiments/purification.py` | deferred, Phase B optional |

## Functional requirements (book section 4.1.1)

| # | Requirement | Module | Test |
|---|-------------|--------|------|
| F1 | Process the canonical 49-creation corpus from Project Gutenberg; since I48 from the reference paper's own files, `data/supplied/shakespeare/` | `corpus/loader.py` (`read_supplied`), `corpus/gutenberg.py`, `corpus/manifest.py` | `data/test_corpus_integrity.py`, `data/test_set_disjointness.py`, `integration/test_corpus_supplied.py` |
| F2 | Extract a generic style profile from the full corpus, whole creations, no Shakespeare cue, split across calls if needed | `pipeline/profile.py` | `unit/test_prompt_neutrality.py` |
| F3 | Partition every creation into consecutive same-size chunks, full coverage, no sampling | `chunking.py` | `unit/test_chunking.py` (round-trip property) |
| F4 | `M` independent runs, noise from run 2, non-cumulative, scores averaged | `pipeline/orchestrator.py`, `pipeline/noise.py` | `unit/test_noise_selection.py` |
| F5 | FWED with about 120 modern and Early Modern function words, symmetric normalization | `distance/fwed.py` | `unit/test_fwed.py` |
| F6 | Classify via Otsu on the averaged scores | `pipeline/classify.py` | `unit/test_otsu.py` |
| F7 | Optional purification bounded by `T_max` | `experiments/purification.py` | deferred |
| F8 | Control experiment, profile prompt versus generic prompt | `experiments/control.py` | `tests/unit/test_control.py`, `tests/integration/test_control_experiment.py`; F-06 in `RESULTS.md` |
| F9 | Sorted scatter with threshold, labelled suspicious list, per-creation standard deviation | `reporting/plots.py`, `reporting/tables.py` | `unit/test_aggregate.py`, visual review |

## Non-functional requirements (book section 4.1.2)

These are the ones most easily claimed and least easily proven. Each has a mechanism, not a promise.

| # | Requirement | Mechanism | Enforced by |
|---|-------------|-----------|-------------|
| N1 | **Reproducibility.** Labels stable across the `M` runs for every non-borderline creation | Averaging over runs; per-creation standard deviation recorded; cache and replay mode; the run index in the cache key, so each run is its own sample (`llm/base.py`, I32) | `RESULTS.md` F-03; `integration/test_resume.py`; a released run replays byte for byte from its archive alone (M15, I41): `integration/test_report_release.py`, and the run of record from its archive (`RESULTS.md` F-19); resume under a changed configuration refused (I31): `integration/test_orchestrator.py`; each run its own sample (I32): `unit/test_replicate.py`, `integration/test_orchestrator.py` |
| N2 | **Generalizability.** Parameters expressed in terms of creation length; no code path hard-codes the author | Author name only in `config.corpus.author_label` and `data/` | `test_no_hardcoded_author.py` |
| N3 | **Interpretability.** Every per-creation score traceable back to its chunk deltas; output readable by non-technical readers | `DistanceResult.detail` stores the edit script (`you -> thou`); `deltas/run_i.csv` keeps every chunk | `unit/test_fwed.py`; report review |
| N4 | **Documentation.** All code, prompts, configuration and result files in a public repository | `src/mmlsa/prompts/*.txt`, `configs/`, committed run summaries | Repository contents |
| N5 | **Modularity.** The LLM provider configurable via a single setting | `LLMProvider` protocol; no concrete provider imported in `pipeline/`; five backends behind one registry, the three live ones each behind an optional extra | `contract/test_provider_contract.py`, `contract/test_live_providers.py`; `integration` provider-swap test |
| N6 | **Auditability.** Every LLM call logged with prompt, response, model version and timestamp, so a run can be reproduced exactly | `llm/ledger.py` writes `calls.jsonl`; `llm/cache.py` content-addresses every call; each live provider records the parameters it actually put on the wire in `response.raw["wire"]`, including any the model refused to accept | `unit/test_ledger.py`, `unit/test_cache.py`, `contract/test_live_providers.py` |
| N7 | **No secret in a file, a log line or a commit.** Keys from the environment only | `llm/providers/_live.py` reads the key at construction and hands it straight to the SDK client without storing it; `.env` is git-ignored and loaded into the environment by the CLI | `contract/test_live_providers.py`; `unit/test_cli.py` dotenv tests; `conftest.py` strips the three key variables before every test |

## Success metrics (book section 4.8)

| # | Metric | Implementation | Recorded in |
|---|--------|----------------|-------------|
| 1 | Reproducibility of labels across runs | `experiments/sensitivity.py` (I40, Q22); per run in `reporting/report.py` (I41) | `tests/unit/test_sensitivity.py`, `tests/integration/test_sensitivity_sweep.py`, `tests/integration/test_report_release.py`; `RESULTS.md` F-03, F-05 (the run of record: pass) |
| 2 | Profile contribution, paired t-test at `alpha = 0.05` | `experiments/control.py` (I38, Q20) | `tests/unit/test_control.py`; `RESULTS.md` F-06 |
| 3 | Agreement with consensus, at least 4 of 5 | `reporting/report.py` `consensus_agreement` against `data/consensus_cases.yaml` (I41) | `tests/unit/test_report.py`; `RESULTS.md` F-05 |

## Testing process (book section 4.9)

| Test | Implementation | Automated test |
|------|----------------|----------------|
| Reproducibility / calibration | `experiments/validation.py` `run_calibration` (I39, Q21) | `validation/test_calibration.py` |
| Synthetic mixture | `experiments/validation.py` `run_mixture` | `validation/test_mixture.py` |
| Held-out generalization | `experiments/validation.py` `run_heldout` | `validation/test_heldout.py` |
| Noise robustness (main proposal) | `pipeline/noise.py`; `experiments/validation.py` `run_noise` | `validation/test_noise_robustness.py` |

The book states that each test is an automated suite so that future researchers can re-run the
verification with a single command. That command is `pytest tests/validation -q`. It replays each
check from a recorded bundle in `tests/fixtures/recorded_runs/<check>/` and skips a check not yet
recorded. The mechanics, the replay included, are tested offline in
`tests/unit/test_validation_checks.py` and `tests/integration/test_validation_checks.py`.

## Research process (book section 4.3)

| Stage | Config | Milestone | Result |
|-------|--------|-----------|--------|
| 1. Proof of concept | `configs/poc.yaml` | M10 | `RESULTS.md` F-02 |
| 2. Reproducibility and sensitivity | `configs/sensitivity.yaml` | M11 | F-03, F-04 |
| 3. Full corpus run | `configs/full.yaml` | M12 | F-05 |
| 4. Optional refinement | `configs/purification.yaml` | M17 | conditional |
| 5. Control experiment and comparison | `configs/control.yaml` | M13 | F-06 |
| Distance and classifier comparison (I51) | any finished run, `experiment metrics` | M16 | `experiments/metrics.py`; `unit/test_metrics.py`, `integration/test_metric_comparison.py`, `unit/test_cli.py` |
| Other aggregates and the check by scene (I54) | any finished run, `experiment aggregates` | #85 | `experiments/aggregates.py`, `experiments/scenes.py`; `unit/test_aggregates.py`, `unit/test_scenes.py`, `integration/test_aggregates_command.py` |

## Risks (book section 4.10)

| Risk | Mitigation in code | Where |
|------|--------------------|-------|
| LLM memorization inflates accuracy | Control experiment; held-out corpus fallback | `experiments/control.py`, `experiments/heldout.py` |
| Run-to-run LLM variance | Averaging over `M` runs; pinned model version; logged seeds | `pipeline/orchestrator.py`, `manifest.json` |
| Distribution not bimodal | Bimodality diagnostic; Gaussian-mixture fallback | `pipeline/classify.py` |
| Contaminated profile (single round) | Stated limitation; optional Phase-B purification | `docs/SPEC.md` section 8 |
| Disagreement with prior results | Reported as a finding, both directions | `reporting/report.py` `prior_agreement` against `data/prior_findings.yaml`, Table 7's fifteen (I41, I47); `RESULTS.md` F-05 |

## Tools table (book section 4.5)

Every tool named in the approved book appears in `pyproject.toml`. If a tool listed there ends up unused,
say so in the Phase B report rather than leaving a silent discrepancy between the book and the code.

| Book entry | Where used |
|------------|------------|
| Python 3.11 | `pyproject.toml` `requires-python` |
| Pipeline LLM (Gemini 2.5 / GPT-class / Claude) | `llm/providers/` |
| python-Levenshtein | `distance/fwed.py` |
| scikit-image | `pipeline/classify.py`, Otsu cross-check |
| scikit-learn | `pipeline/classify.py` Gaussian-mixture fallback; comparison classifiers |
| NumPy / Pandas | throughout |
| Matplotlib / Seaborn | `reporting/plots.py` |
| Project Gutenberg | `corpus/gutenberg.py`, `data/corpus_sources.yaml`; the editions behind `data/supplied/shakespeare/` |
| Git / GitHub | repository, releases, CI |
