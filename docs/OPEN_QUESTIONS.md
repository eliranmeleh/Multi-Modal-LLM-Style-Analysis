# OPEN QUESTIONS

Points where the approved specification is silent, ambiguous, or where implementation revealed something
the method did not anticipate. Each entry states the question, the interim behaviour implemented, and who
needs to resolve it.

**Rule:** never resolve one of these silently in code. Implement the interim behaviour, keep the entry
open, and raise it at the next supervisor meeting.

Status values: `open`, `raised`, `resolved`, `deferred to Phase B`.

---

## Q1. Consolidating multiple profile-extraction calls
**Status:** open. **Needs:** supervisors.

The book specifies that if the corpus does not fit the context window, extraction is split into multiple
calls each holding complete creations. It does not say what happens next. Measured corpus size is roughly
1.2 to 1.35 million tokens, so the split is the normal path, not a rare fallback, and two to four partial
profiles will be produced on every run.

**Interim behaviour:** one additional merge call consolidates the partial profiles into a single profile,
using a neutral prompt that forbids introducing unsupported observations. See `docs/PROMPTS.md` section 2.

**Alternatives if the supervisors prefer:** (a) concatenate the partial profiles into the rewrite prompt
without merging, which lengthens every rewrite prompt and risks contradictory instructions;
(b) rewrite each creation under the profile from the bin that contained it, which breaks the "one profile
per run" property. The merge call is recommended over both.

## Q2. Does the injected noise text get scored?
**Status:** open. **Needs:** supervisors. **Low stakes.**

The book injects a foreign creation into the corpus before profiling in runs 2 to `M`. It does not say
whether that text is also chunked, rewritten and scored.

**Interim behaviour:** it is scored and reported as a diagnostic, and it is excluded from the threshold
computation and from the reported suspicious set. It changes no specified quantity and provides free
evidence that the pipeline behaves as intended.

## Q3. Unweighted versus length-weighted chunk mean
**Status:** open. **Needs:** supervisors. **Could affect published numbers.**

The per-creation score is the unweighted mean of chunk deltas. A trailing chunk of, say, 30 words carries
the same weight as a full 400-word chunk while being far noisier. For a 2,100-word creation such as
*A Lover's Complaint*, one short trailing chunk is a fifth of the mean.

**Interim behaviour:** the specified unweighted mean is the headline number. A length-weighted mean is
computed and reported alongside as a sensitivity check.

**Recommendation:** keep the unweighted mean as specified. Report the sensitivity and let the data decide
whether it matters. If the two disagree on any label, raise it immediately.

**Update, 2026-12-28: they disagree at 800 words** (F-28, #112). In the run of record both give the same nine. After twenty
runs at `P` = 800 King Henry V is suspicious under the unweighted mean only, because of a last chunk of 13 words. After ten
runs three more creations are suspicious under the weighted mean only.

- **For the weighted mean:** a chunk counts by its length, so 13 words are not one vote of 35. It has no parameter to choose
  and uses nothing about who wrote a text, and the rule above was fixed before the result.
- **Against it:** it changes Step 5 of the approved method, and its list settles later as runs are added: from the
  eighteenth run on, where the unweighted list settles at the seventh.

**The question for Prof. Volkovich:** which of the two is the score? Until he answers the unweighted mean stays, the run of
record stays as it is, and both are reported. A change would be written under "Deviations from the specification" in
`docs/RESULTS.md`.

## Q4. Handling of dramatis personae and speaker prefixes
**Status:** open. **Needs:** team decision, then record it. **Affects every number.**

Play texts contain speaker names, stage directions and a dramatis personae block. These are editorial
artifacts as much as authorial text, and they differ between Gutenberg editions.

**Interim behaviour:** keep the text as printed, including speaker prefixes and stage directions, applied
identically to every text, and record the choice in the manifest.

**Reasoning:** speaker prefixes are stylistically inert for function-word analysis, whereas selective
removal heuristics tend to behave inconsistently across texts and introduce a new error source. The one
real risk is that the LLM rewrites a stage direction oddly. Inspect a sample during M10 and revisit.

**Update, 2026-12-28:** what removing speaker labels, headings and stage directions from the chunk and from
its rewrite, after the run, does to the scores of the run of record is measured in Q26 (#107): the same nine
and `tau` from 0.0487 to 0.0496, with 16 scores moving by more than 2 percent. The model still read them, so
this does not say what a run on texts without them would give.

## Q5. Do the poems belong in the same distribution as the plays?
**Status:** open. **Needs:** supervisors.

The corpus mixes dramatic verse, narrative poems and sonnets. Genre affects function-word usage
independently of authorship, so a poem could score high for reasons that have nothing to do with who
wrote it. Note that *Venus and Adonis* and *A Lover's Complaint* appear among the prior study's flagged
set, which is consistent with a genre effect rather than an authorship effect.

**Interim behaviour:** treat all 49 uniformly, exactly as specified, and additionally report scores broken
down by genre so the effect is visible rather than hidden.

**This is a genuine methodological risk worth raising early.** It is also a strong Phase B discussion
point, because it applies equally to the prior study.

## Q6. What counts as "the model version" for pinning?
**Status:** open. **Needs:** team decision at M9.

Providers alias model names to changing snapshots. A run pinned to a floating alias is not reproducible
even in principle.

**Interim behaviour:** record both the requested `model_id` and whatever version string the provider
returns, and prefer explicitly dated snapshot identifiers wherever the provider offers them. If the
returned version changes mid-run, flag the run.

## Q7. Threshold stability under a changing corpus
**Status:** deferred to Phase B.

`tau` is computed from the 49 scores, so it moves if the corpus changes. This makes cross-corpus
comparison of absolute scores meaningless, though within-corpus classification is unaffected. Relevant
only if the generalization claim is demonstrated on a second author's corpus.

## Q8. Sample size for the control experiment
**Status:** open. **Needs:** team decision at M13.

The book does not fix how many chunks the control experiment covers. Too few and the paired t-test lacks
power; all of them doubles the run.

**Interim behaviour:** a stratified sample of roughly 300 chunks, drawn across creations proportionally to
chunk count with a fixed seed. Report the achieved power alongside the p-value.

## Q9. Reporting when Otsu and the visible gap disagree
**Status:** open.

The book requires a visual sanity check: `tau` should fall in a visible gap in the sorted scatter.
It does not define what to do when it does not.

**Interim behaviour:** compute a bimodality diagnostic, flag the run, produce the histogram, and report
the Gaussian-mixture threshold alongside. Do not silently substitute one for the other; report both and
say which was used and why.

**It happened, 2026-12-16.** The run of record on the corrected corpus (`RESULTS.md` F-21) raised the
flag: the gap at Otsu's split is 0.34 standard deviations, under the 0.5 of I17, and ten creations are
borderline. Otsu gives `tau` = 0.0487, the Gaussian mixture 0.0503, and **both give the same nine
suspicious creations**; the scikit-image cross-check would add Troilus and Cressida. The labels are
reported as Otsu's, the specified method, with the mixture's beside them. **Question for the
supervisors:** is that the reading they want when the two agree, and which do they want reported when
they do not?

## Q10. The function-word list has no wh-adverbs and no elided forms
**Status:** decided by the team on 2026-12-04, **`DECISIONS.md` I43: the list stays as specified**, sent to the supervisors for confirmation. **Affects every number, and is expensive to change later.**

Implementing the tokenizer surfaced two gaps in the v1 list specified in `docs/DATA.md` section 5.1.

**No wh-adverbs.** `when`, `where`, `why` and `how` are absent, although the neighbouring
subordinators `while`, `since`, `though` and `although` are present, and `then` is present. This is
visible in the documentation's own worked example (section 5.3), which shows `when` inside `FW(x)`
and arrives at `3/7 = 0.4286`. With the list actually specified, `when` is dropped, the sequences are
six long, and the same example gives `3/6 = 0.5`. The example was corrected to match the list; the
list was **not** changed to match the example, because section 5.1 is the normative text.

**No elided forms.** `'tis`, `th'`, `ne'er` and similar Early Modern elisions are not entries, so
they are dropped from every sequence. The tokenizer still preserves apostrophes, which matters
regardless: stripping them would turn `it's` into `its`, which *is* an entry, and would silently
count a contraction as a possessive pronoun.

**Interim behaviour:** the list is implemented exactly as section 5.1 specifies, 127 entries. Nothing
was added. The list is versioned precisely so that this decision can be revisited deliberately rather
than drifted into.

**What is at stake.** Function words are the whole measurement. Adding four wh-adverbs would change
every delta ever computed, so this has to be settled *before* the run of record, not after. Against
adding them: the list is meant to be a fixed instrument, not tuned. For adding them: their absence
looks like an oversight rather than a choice, and wh-adverbs are standard in stylometric function-word
lists from Mosteller and Wallace onward.

**Recommendation:** raise at the next meeting. If they are to be added, do it as `en_core_v2.txt`
before M10, and record the change in `docs/DECISIONS.md`.

## Q11. The Otsu cross-check cannot compare the two thresholds numerically
**Status:** open. **Needs:** nothing blocking; recorded so the report states it accurately.

`docs/SPEC.md` section 3, Step 6 says to run `skimage.filters.threshold_otsu` alongside the exact
form and to flag the run "if they disagree by more than `classify.otsu_agreement_tol` (default
0.005)". Implementing that revealed the comparison does not mean what it appears to.

The two implementations choose the **same split**. They report `tau` at different points inside the
gap:

- the exact form returns the midpoint, `(s_k* + s_k*+1) / 2`;
- `skimage` returns the centre of the last histogram bin below the split, which converges to just
  under `max(lower class)` as the bin count grows.

On a clean two-cluster example (eight scores near 0.05, five near 0.20) the exact form gives 0.1225
and `skimage` gives 0.0549. The difference is **half the gap width**, so the tolerance would fire
hardest on the best-separated data — exactly backwards. Comparing the induced partitions instead
does not work either: `skimage`'s value sits fractionally below the largest lower-class score, so
that one creation flips to suspicious on every run, by construction rather than by evidence.

**Interim behaviour:** agreement is judged on **which gap** the two methods split at. The run is
flagged when the `skimage` threshold falls outside the exact split's gap by more than
`classify.otsu_agreement_tol`, which is the specified key at its specified magnitude doing a job the
number can actually support. The raw difference, the gap offset and the partition comparison are all
recorded in `threshold.json` regardless, so nothing is hidden.

**Worth noting in the report:** this is direct empirical support for `docs/DECISIONS.md` I2. The
binned threshold does not merely differ cosmetically; on this example it moves a creation across the
boundary. With 49 points, `nbins` really is a hidden hyperparameter that can change a label.

## Q14. `temperature = 0` is specified, and several current models reject the parameter
**Status:** open. **Needs:** supervisors, for the record. **Raised:** 2026-08-16, wiring the live providers.

`docs/SPEC.md` Step 3 and `docs/PROMPTS.md` section 4 both fix the generation parameters:
`temperature = 0`, model version pinned, no top-p or penalty tuning. That was the right instruction
when the book was written, and it is still the right intent.

It is no longer universally expressible. Several of the current frontier models — including the
Anthropic models this project would compare, and the OpenAI reasoning families — **reject** a
`temperature` parameter with a 400 rather than accepting and ignoring it. On those models a
spec-faithful request is a failed request, and the specified value cannot be transmitted at all.

**Interim behaviour.** Each provider's model table records whether the parameter is accepted. Where it
is, the specified value is sent unchanged. Where it is not, the request is made without it and the
ledger records `temperature_requested` alongside `temperature_sent: false`, so nobody reading
`calls.jsonl` can mistake "sampling was pinned" for "sampling was left at the provider's default".
The cache key is unaffected either way: it holds the temperature that was *asked for*, and whether it
can be sent is a function of the model identifier, which the key already contains.

**Why it matters, and why it is smaller than it looks.** The book already anticipates the underlying
problem: `docs/SPEC.md` section 8 notes that even at `temperature = 0` provider APIs are not bit-exact
reproducible, and prescribes the mitigation — average over `M` runs, pin the model version, log every
call. All three of those hold here. What changes is that on some models the determinism argument rests
entirely on that mitigation rather than partly on the parameter. The `M`-run standard deviations
measured at M11 are the evidence either way, and they will be measured per model.

**Recommendation.** Note it in the Phase B book as an implementation constraint discovered during
integration, and let the M9 comparison include run-to-run stability as one of its criteria. If a model
that accepts `temperature` proves as good at the rewrite task as one that does not, that is a reason to
prefer it, and M9 is where that would be visible.

**Partly answered, 2026-08-29, by measurement.** On the models this project can actually reach,
`temperature = 0` is accepted by **all** of them: `gemini-3.7-flash`, `gemini-3.6-flash`,
`gemini-3.5-flash`, `gemini-3.5-flash-lite` and `gemini-3.1-flash-lite` each took the parameter
without complaint (run `compare-20260829T1216-s20260731` and the probes preceding it). So for the
configuration of record the specified value **is** transmitted, and the question narrows to the other
two providers, which remain unkeyed. The reasoning budget turned out to be the parameter that actually
varies: see Q16.

## Q15. The style profile can come back contrastive rather than generic
**Status:** open. **Needs:** supervisors. **Raised:** 2026-08-29, first live run.

Step 1 is specified to produce *one* style profile describing the corpus. On the three-text mini
fixture, the model instead produced a **comparison**: "Creation 1 employs archaic, poetic diction,
while Creation 2 modernizes these terms; Creation 3 shifts to a specialized mercantile register."
Step 3, handed that profile, then wrote three separate rewrites of each passage under three headings,
and every chunk was rejected as `too_long` — length ratios up to 11.6.

**It happens on real text as well, and this was initially recorded the other way round.** The first
version of this entry said the real corpus produced a single profile, on the evidence that its
*rewrites* were clean. The rewrites were clean; the profiles were not. Both models, on the five PoC
creations in `compare-20260829T1247-s20260731`, enumerate the creations: "Creation 1 uses earthy,
domestic, and often bawdy language ... Creation 2 and 4 utilize formal, courtly, and political
lexicon." Nine such references from `gemini-3.5-flash`, twelve from `gemini-3.1-flash-lite`.

**Why it matters more than the fixture's noisy failure.** On the fixture, Step 3 acted on the
enumeration and wrote three versions of every passage, so every chunk was rejected and the problem was
impossible to miss. On real text Step 3 produced one clean rewrite per chunk and the problem is
invisible in every artifact except the profile itself. The method's premise is that each chunk is
measured against a single generic norm. A profile that says what each creation does separately invites
the model to rewrite a chunk toward *its own* creation's described style, which is rewriting the text
toward itself: deltas shrink and the signal flattens. The PoC means, 0.0323 and 0.0516, are consistent
with that, though ten chunks without ground truth establish nothing either way.

**How to tell.** M10 has known-authentic and known-suspicious creations. If the enumeration is
suppressing the signal, the two groups will fail to separate even on the firmest consensus cases. That
makes M10 the test, but it also means M10 could fail for this reason rather than because the method
does not work — which is why this should be settled first.

**Recommendation.** Add one sentence to the extraction prompt requiring a single unified profile, and
check the profile artifacts at M10 before trusting the run. Since `docs/PROMPTS.md` is part of the
frozen specification, this needs a supervisor's agreement rather than an edit.

## Q16. Reasoning tokens cannot be switched off on every candidate model
**Status:** open, low urgency. **Needs:** noting in the Phase B book. **Raised:** 2026-08-29.

The specification fixes the sampling parameters but predates models that deliberate before answering.
Measured against the service: `gemini-3.5-flash` and `gemini-3.1-flash-lite` accept a thinking budget
of zero and honour it; `gemini-3.6-flash` and `gemini-3.5-flash-lite` **reject** a zero budget with a
400, and `gemini-3.6-flash` then spends roughly 100 output tokens per call thinking regardless.

Those tokens come out of `max_output_tokens`, so on a model that cannot be quieted, part of every
rewrite's budget is spent on deliberation the method does not want, and an exhausted budget returns an
empty completion — which `docs/DECISIONS.md` I24 turns into a recorded failure rather than a delta of
1.0. This is one of the reasons `gemini-3.5-flash` was chosen as the model of record (I28).

## Q17. The full corpus's profile requests do not fit the free tier
**Status:** open, matters only if the project stays on the free tier. **Needs:** the budget decision,
agenda item C. **Raised:** 2026-11-24.

Step 1 packs the corpus into bins of up to 70 per cent of the model's context window. For the full
corpus that is three requests of about 560,000 tokens each (`docs/RESULTS.md` F-13). The free tier
allows 250,000 input tokens a minute per model, so such a request is refused however long the run
waits, and M11 to M14 cannot run there.

`profile.context_budget_tokens` could cap the bins at, say, 200,000 tokens, but that raises `k`, the
number of partial profiles, which is part of the method and changes the profile the merge call sees.

**Recommendation.** Set up billing (Tier 1 allows 4 million tokens a minute) and leave `k` as the
specification sets it. Change the budget only if the supervisors prefer the free tier and accept the
different `k`.

## Q18. One extraction call over many plays returns a profile of the first play only
**Status:** decided by the team on 2026-12-04, **`DECISIONS.md` I42: option 1, a budget of 76,000 tokens**, sent to the supervisors for confirmation. **Raised:** 2026-11-26, from
the M10 pilot (`docs/RESULTS.md` F-15).

Step 1 packs the corpus into as few calls as the context window allows. On the five PoC plays that is
one call of about 160,000 tokens, and in all three runs of the pilot the profile that came back
described only Creation 1, A Yorkshire Tragedy: every example it quotes that belongs to a single play
comes from that play, and Step 3 then wrote those examples into Hamlet, Macbeth, Henry VIII and Timon.
The scores measure distance from A Yorkshire Tragedy, not from a generic norm, so the pilot did not
test the method. The full corpus is three calls of about 560,000 tokens (F-13), so M12 would get three
partial profiles that may each describe one play.

**Options.**

1. **Smaller bins, so the merge call does its job.** `profile.context_budget_tokens` caps each
   extraction call; at roughly the size of the largest play, every call sees one or two plays, and the
   specified merge prompt ("Keep only patterns that are consistent across the analyses") drops what
   belongs to one of them. A configuration value, no change to code or prompts. It raises `k`, which
   the specification sets through the context window (Q17).
2. **One sentence in the extraction prompt**, as in Q15, asking for a profile of what the creations
   share. Changes `docs/PROMPTS.md`, which is frozen.
3. **A seeded shuffle of the creation order per run.** Spreads the bias over the plays but does not
   remove it; on its own, not recommended.

**Recommendation.** Option 1, measured first on the five PoC plays at a cost of about $1.40. Whatever
is chosen, the run should also report which creations a profile's quoted examples come from, so a
one-play profile is caught before Step 3 spends anything; that check needs no supervisor and can be
built now.

**Measured 2026-11-28 (F-16).** Option 1, with `profile.context_budget_tokens = 76000`, on the five PoC
plays: every merged profile describes what the plays share and quotes no one-play example, and the
three expected-suspicious creations score above the two expected-authentic ones. Within Henry VIII
and Timon the co-authors' scenes do not stand out yet. At full scale it means 20 or 21 extraction calls
per run instead of 3, at almost no extra cost. The decision, which changes `k`, is still the
supervisors'.

## Q19. Without the injected noise creation, every play scored about half as much
**Status:** decided by the team on 2026-12-04, **`DECISIONS.md` I45: noise as specified, the variant without it reported beside it**, sent to the supervisors for confirmation.
**Raised:** 2026-11-24 by Miron in #4, from the M10 pilot (`docs/RESULTS.md` F-15). **Measured
2026-12-04 (F-17):** without noise all three runs return the same answers, so the noise is the only
thing that differs between runs; it moves the scores up or down depending on the foreign creation.

In the pilot, run 1 has no injected noise creation and runs 2 and 3 have one each. Every play scored
about half as much in run 1 (mean 0.0237, against 0.0429 and 0.0380). If one foreign play among the
creations the profile is drawn from raises every delta, the noise step shifts every score, not only
the noise creation's. That bears on the noise injection of the main proposal, and on the variant
without added noise that `docs/PLAN.md` M14 already plans for comparison.

The pilot cannot settle it. With one run per condition and a different profile in each run (Q18), the
noise cannot be told apart from the run-to-run difference in the profile.

**Recommendation.** Once Q18 is settled, run the five PoC plays with noise off as well as on, `M = 3`
each, and compare the per-play means. That is the M14 comparison at the size of the pilot, about the
pilot's cost of $1.40. If every play still scores lower without noise, the question for the
supervisors is whether the noise step stays as specified, with the variant without noise reported
beside it.

**Not reproduced on 2026-11-28 (F-16).** With smaller extraction bins, run 1 without noise scored
0.0558 on average, between run 2 (0.0848, The Fatal Dowry) and run 3 (0.0440, James the Fourth). One
foreign play does not simply raise every score; the question stays open.

## Q20. One-sided or two-sided test in the control experiment
**Status:** decided by the team on 2026-12-04, **`DECISIONS.md` I46: two-sided**, sent to the supervisors for confirmation. The second point below, on the
chunks one arm failed, is still open. **Raised:** 2026-11-26 in #31, while building M13.

Success metric 2 (`docs/SPEC.md` section 6) asks that Mode A's delta be "statistically significantly
lower" than Mode B's, by paired t-test at `alpha = 0.05`. The hypothesis has a direction, which argues
for a one-sided test; the usual reporting convention is two-sided, which is the stricter of the two
and halves no p-value.

**Interim behaviour** (`DECISIONS.md` I38): two-sided, and a pass also requires a negative mean
difference. Both p-values are always reported, so the choice can change after the run without a new
call. `experiment.control.alternative: less` switches the verdict to the one-sided p-value.

**Recommendation.** Keep two-sided. A reader cannot suspect that the sides were chosen after seeing
the data, and with about 300 pairs the difference between the two decides only a borderline result.

**A second point for the same meeting (Miron's review of #32, point 1).** A chunk enters the test
only when both arms produced a valid rewrite. Validation rejects a rewrite on its length and on how
much of the passage it keeps, both tied to the size of the delta, so the chunks left out are the most
rewritten ones, and the test can be biased without anyone seeing it. The counts per arm are already
in `control.json` and `summary.md`, and each failed rewrite's reason in `pairs.csv`. Proposal: also a
McNemar test on the failures, which asks whether one arm fails more often than the other.

## Q21. The pass conditions the validation checks leave unnumbered
**Status:** points 1 to 3 decided by the team on 2026-12-04, **`DECISIONS.md` I46: the interim
values**, sent to the supervisors for confirmation. **Points 4 and 5 are still open.** **Raised:**
2026-11-26 in #34, while building M14.

`docs/SPEC.md` section 7 states each condition in words. Three need a number or a rule before a check
can return pass or fail, and each is now a config key with an interim value:

1. **Calibration**, "small on the large majority of test chunks": a chunk is stable when its CV is at
   most `experiment.calibration.max_cv` (0.15, already in the config), and the check passes when at
   least `min_stable_share` of the measured chunks are stable. Interim: **0.9**.
2. **Synthetic mixture**, "deltas peak at the spliced positions": the chunk with the highest mean
   delta lies within `tolerance_chunks` of the splice. Interim: **1**, as `docs/TESTING.md` section 5
   says. Which creations receive a splice: interim, the baseline's lowest-scoring clearly authentic
   ones (`targets: null`), so that a flag is the splice's doing.
3. **Held-out**, "correct classification": interim, **every** reserved text, with a borderline result
   reported but counted by its label.

**Recommendation.** Keep the three interim values, and fix them before the first recorded check, so
that no number is chosen after seeing the result.

**Two problems found in review (Miron's review of #34, points 1 and 2).** Both are about whether the
check, as specified, can give a meaningful answer on the full corpus.

4. **The mixture check can hardly pass at corpus scale.** `splice_words: 800` touches at most 3 of
   the 30 to 75 chunks of a creation, so even a large delta on those chunks moves the creation's mean
   by under about 0.04. The default targets are also the creations furthest below `tau`. A fail
   would then say nothing about the method. Options: size the splice relative to the target's length,
   choose short targets, or state the condition at chunk level (the peak alone).
5. **The calibration remedy cannot work.** The check measures the CV of a single rewrite per chunk,
   which does not depend on `run.M`, yet the spec's remedy for a fail is to raise `run.M`. Raising
   `M` can never make it pass. Options: measure the CV of the `M`-averaged delta, or change the
   remedy.

## Q22. "Identical inputs" in Stage 2 and the injected noise
**Status:** decided by the team on 2026-12-04, **`DECISIONS.md` I45: success metric 1 is judged with noise, as specified, and
the reading without noise is reported beside it**, sent to the supervisors for confirmation. The second point below, the rule
that recommends `M`, is still open; see also Q24. **Raised:** 2026-11-26 while building M11.

Stage 2(a) asks for "`M` independent runs on identical inputs". Under the main proposal runs 2 to
`M` each inject a different foreign creation, so their inputs are not identical, and the pilot
already showed that the injection moves every score (F-15, Q19). Measured with noise on, (a) mixes
the model's own variation with the effect of the noise; with noise off, it measures only the model.

**Interim behaviour** (`DECISIONS.md` I40): the sweep uses the configuration as given, noise on, and
its summary says which it was. `--set noise.enabled=false` gives the other reading at the same cost.

**Recommendation.** Report both: with noise off, (a) is the reproducibility the book means; with
noise on, it is the stability of the method as specified. Decide which one success metric 1 is
judged on before the sweep runs.

**A second point for the same meeting (Miron's review of #38, point 3).** The `M` recommendation
ignores the verdict, so a summary can show "Verdict: fail" next to "M = 3", while the spec says to
raise `M` when condition (a) fails. And the rule decides on raising `M` from the per-chunk CV of a
single rewrite, which does not shrink as `M` grows (the same problem as Q21, point 5). Proposal: let
the rule look at the stability of the mean over runs, the quantity `M` actually improves, and say
"raise M" whenever (a) fails.

## Q23. The prior study's full list of flagged works
**Status:** decided by the team on 2026-12-04, **`DECISIONS.md` I47: Table 7's fifteen**, sent to the supervisors for confirmation. `data/prior_findings.yaml` is
complete. **Raised:** 2026-11-26 while building M15.

The book commits to an agreement table against the prior study on the same corpus (Volkovich and
Avros 2025, *Digital Scholarship in the Humanities* 40(1)), whose CNN model flagged 15 works. Only 5
of them are named in public sources: A Yorkshire Tragedy, Arden of Faversham, The Merry Wives of
Windsor, Antony and Cleopatra and A Midsummer Night's Dream. The other 10 are in the paper's results,
which this repository does not hold.

**Interim behaviour** (`DECISIONS.md` I41): `data/prior_findings.yaml` lists the five and is marked
`complete: false`. The report compares only those five and says so; the other creations are reported
as unknown rather than authentic, and no kappa is computed.

**Recommendation.** Ask the supervisors, who wrote the paper, for the full list of 15 by creation,
ideally with the per-creation scores, then set `complete: true`. No code change is needed.

**Corrected 2026-11-28: the list is in the paper.** The premise above is wrong: the paper we hold
(`fqaf009.pdf`, DOI 10.1093/llc/fqaf009) names every flagged work. Its Table 4 puts 14 creations in
the first cluster; Table 7 compares three summarizing methods, all three of which flag the same 15
(A Lover's Complaint, A Midsummer Night's Dream, A Yorkshire Tragedy, Arden of Feversham, King Henry
V, King Henry VI Parts I and III, King John, Locrine and Mucedorus, The Comedy of Errors, Timon of
Athens, The London Prodigal, The Merry Wives of Windsor, The Puritan Widow, Venus and Adonis), with
Henry VI Part II, Antony and Cleopatra and The Winter's Tale flagged by some; Table 9 lists the works
both the CNN and the BERT model flag. So `data/prior_findings.yaml` can be completed from the paper.
What is left for the supervisors is which of these sets the agreement table uses. Proposal: Table 7's
fifteen, the number the approved book cites.

## Q24. The model does not vary at temperature 0: what are the `M` runs for?
**Status:** open. **Needs:** supervisors. **Raised:** 2026-12-04, from the third pilot
(`docs/RESULTS.md` F-17).

Phase A specified `M` runs, averaged, to cancel the model's run-to-run variation (S2), and expected
that variation to exist ("the LLM adds noise by itself", meeting 11). Measured on the five PoC plays
with noise off, `gemini-3.1-flash-lite` at temperature 0 returned the same profile and the same 257
rewrites in all three runs, byte for byte, six days apart. So:

1. Under the main proposal, runs 2 to `M` differ from run 1 only by the injected noise creation, and
   the mean over runs is a mean over noise creations. That is still the method as specified (S3).
2. The variant without noise needs one run: its scores are run 1's.
3. Stage 2(a) with noise off, and the calibration check as specified, measure a variation that is zero
   by construction for this model. They pass, and tell the reader nothing.

**Interim behaviour:** none needed; nothing in the code assumes the model varies. I45 keeps the noise
as specified and reports run 1 as the variant without noise.

**Recommendation.** Say in the book that the model is deterministic at temperature 0, as measured, and
present the `M` runs as a test of robustness to a foreign creation, which is what they are. Report
Stage 2(a) with noise, and state that without noise it is exact. Whether `M` should then be larger, to
sample more noise creations, is the supervisors' call.

## Q25. "Calibrate the parameters": which parameters, and calibrated against what?
**Status:** resolved 2026-12-23, meeting 3. **Raised:** 2026-12-09, meeting 2. **Resolution:** Prof.
Volkovich means trying other values of the parameters and seeing what the result does. He named two to
start with: more runs, and chunks of 800 words (`docs/MEETINGS.md`, #84). The text below is the question
as it stood.

Asked for in those words at the meeting. The method's parameters are symbols with pilot defaults
(S8): `P`, the chunk length (400 words); `M`, the number of runs (3); and since I42 the extraction
budget (76,000 tokens). `alpha` belongs to the control experiment and `T_max` to the optional
purification.

**Our reading.** Stage 2 (M11) as the book specifies it: sweep `P` over 200 to 600, compare `M` = 3
and 5, and keep the values at which the labels stop changing. The code is built and tested
(`python -m mmlsa experiment sensitivity --config configs/sensitivity.yaml`, I40). It runs on the five
proof-of-concept plays, because each `P` changes every chunk and so costs a run of its own.

**Other readings.** (a) The validation check called calibration (100 chunks rewritten 5 times, their
coefficient of variation): a check, not a tuning, and with this model at temperature 0 it measures a
variation of zero (F-17, Q24). (b) Tuning the parameters until the consensus cases separate best: that
would use known labels, which the unsupervised method avoids, and the same cases could then not also
test it (success metric 3). (c) The threshold, which Otsu sets with no free parameter (I2).

**Interim behaviour:** none; the sweep is ready and not run.

**Recommendation.** Confirm our reading. If the sweep picks a `P` other than 400, the run of record is
repeated at that `P`.

## Q26. Success metric 3 failed: may the consensus cases be examined chunk by chunk?
**Status:** (b) answered 2026-12-27; (a) open. **Raised:** 2026-12-15, the run of record (`RESULTS.md` F-05).

**Update, 2026-12-27: Prof. Volkovich accepts the result as a limit that the report explains**
(`docs/MEETINGS.md`). In his reading a co-written play averages out as not suspicious because part of it is
Shakespeare's. The checks below and F-07 support that only in part, and the book gives both (7.3). Success
metric 3 stays as Book A fixed it, and failed.

**Update, 2026-12-16: the repeated run of record (F-21) gives 1 of 5.** King Henry VIII is now above
`tau`, rank 9 and borderline (0.0518 against `tau` = 0.0487); King Henry VI Part 1 is rank 12 and
borderline, Timon of Athens 22, King Henry VI Parts 2 and 3 rank 37 and 42. The metric still fails, and
the text below describes the first run.

**Update, 2026-12-23: averaging is not what hides three of the five.** Five aggregates of the chunk
deltas were compared on the repeated run (#85): the mean, the median, the upper quartile, the 90th
percentile and the share of chunks above a chunk-level threshold. None passes the metric; the best
gives 2 of 5, adding King Henry VI Part 1. Timon of Athens and King Henry VI Parts 2 and 3 stay
between ranks 20 and 43 under all of them, so they hold few high chunks. The mean is kept: choosing an
aggregate because it gains a consensus case would use the labels the metric tests. What is left of (a)
is the check by scene.

**Update, 2026-12-28: the check by scene is measured** (F-21, update of 2026-12-28; `experiment
aggregates`, I54, run `20261228T0947-9582b457-s20260731-aggregates`). On the run of record Fletcher's scenes of King Henry VIII score below the rest (0.0476
against 0.0534, p = 0.55), and Middleton's scenes of Timon of Athens above it (0.0389 against 0.0306,
p = 0.007). When the author labels are moved along the play, 76 percent of the positions give a
difference at least that large for Timon of Athens. So the co-author's scenes do not stand out in the
one play, and are a hint and no more in the other.

The run of record classifies none of the five consensus cases as suspicious: 0 of 5, where success
metric 3 requires at least 4. King Henry VIII comes nearest, rank 10 of 49 and borderline (0.0716
against `tau` = 0.0805); the three parts of King Henry VI rank 21, 38 and 45 and Timon of Athens 31.
The same run puts 8 of the 12 apocryphal creations, and both injected foreign texts, above `tau`.
So the method separates whole works by another hand, and does not separate plays in which
Shakespeare wrote a large share.

The specification scores a creation by the mean of its chunks (Step 5), so a co-author's chunks are
averaged with Shakespeare's. The run's chunk deltas are committed (`runs/<run_id>/deltas/`), so
whether the chunks in the scenes tradition gives to the co-author score higher than the rest can be
measured with no model call. The pilots measured it (F-15, F-16) with scenes mapped after Spedding
(1850) and Holdsworth and Jowett: Fletcher's chunks of King Henry VIII scored **below**
Shakespeare's, and Middleton's chunks of Timon of Athens did not stand apart. Both pilots had a
profile of one play, so the check has not yet been made with a profile of the whole corpus.

**Two questions.** (a) May the chunk-level comparison be reported beside success metric 3, as an
analysis the specification does not include, without changing how the metric is judged? (b) Is
success metric 3, as the book words it, the measure the supervisors want for partial collaboration,
or do they read the result as the method's limit at the level of a whole creation?

**Is it the edition's layout rather than the author?** (Review of #60, Miron Hanukaiev.) Across the 49,
the score follows the edition's layout: Spearman 0.56 with the share of lines that hold only a speaker's
name, and 0.45 with the share of words in bracketed stage directions. The ten files of one edition
series, which set both that way, are most of the apocrypha and score higher than the other 39, so
across creations layout and authorship cannot be told apart. Within each play, where the author does
not change, the effect is small: Spearman 0.15 between a chunk's delta and the share of its words in
stage directions, headings or speaker labels (0.28 in the ten files), and those words are almost as
common in both groups (9.1 against 8.1 percent). Removing the effect at that slope leaves the same
nine creations on top. That was an estimate from a slope; the rescoring below measures what counting
those words adds.

**Update, 2026-12-28: the rescoring is measured** (#107). From the saved rewrites of the repeated run of
record (F-21), with no model call, every chunk was scored again under `fwed` with speaker labels,
headings and stage directions removed from the chunk and from its rewrite. `tau` moves from 0.0487 to
0.0496, the nine suspicious creations are the same nine, and the two rankings of the 49 correlate at
0.99 (Spearman). The nine hold, with `tau` at 0.0496 or 0.0497, under the two other settings tried.
16 creations move by more than 2 percent, 12 down and 4 up; the other 33 move by 2 percent or less,
and the median of the 49 changes is +0.1 percent. The largest is Love's Labour's Lost, 20 percent
down, where the rewrite shortens a speaker's label. The consensus cases stay at 1 of 5. Counted again
on this run with the rules of #107, the score correlates with the share of lines that hold only a
speaker's label at 0.63 and with the share of words in brackets at 0.43 (the 0.56 and 0.45 above are
from the review of #60); with the layout removed from both sides they are 0.65 and 0.42. So the score
does not follow the layout because the layout words are counted: it follows it as much when they are
gone. What this does not show is whether a file's layout changes how the model rewrites the speech
around it, which would need new calls. Not done: the twenty runs at 800 words. The rules, their limits
and the reasons found for five of the 16 are on #107; the script is not in the repository.

**Interim behaviour:** success metric 3 is reported as failed, with the ranks above. Nothing is
re-tuned to make it pass: tuning toward the consensus cases would use the labels the metric tests.

**Recommendation.** (a) Yes: run the chunk-level comparison on the run of record, at no cost, and
report it in a finding of its own. (b) Report the failure as it is, with the reading above, in the
book's results and discussion.

---

## Q27. Two creations are in old spelling: keep them, modernise them, or normalise spelling?
**Status:** open. **Needs:** supervisors. **Raised:** 2026-12-15, review of #57 (Miron Hanukaiev).

The supplied King Henry VI Part I is the First Folio text ("Actus Primus. Scoena Prima") and The Two
Noble Kinsmen Tucker Brooke's 1908 text of the 1634 quarto. The other 47 are in modern spelling. The
function-word list is modern, so `haue`, `vpon`, `vnto`, `doe` and `wee` are not counted: 4.0 percent
of Henry VI Part I's function words and 1.7 percent of Kinsmen's, against a median of 0.02 percent
(`docs/RESULTS.md` F-18). A rewrite that modernises them inserts function words that were never
removed, and raises the delta of exactly the two works the prior study counts as collaborations. The
method could then agree with it partly because of spelling.

**Options.** (a) Modern-spelling copies of the two plays: the cleanest measurement, but the corpus is no
longer exactly the prior study's files (I48), and the agreement table compares unlike texts for two
works. (b) A spelling table applied to both the original and the rewrite before Step 4 (`vpon` to
`upon`): the files stay as given, but it adds a step to the distance the book does not have. (c) Keep
the files, and report the effect: the two plays' deltas with and without (b), computed from the same
rewrites, at no API cost.

**Interim behaviour:** (c), the files as given. The team agreed on (c) in the review of #57
(2026-12-16), and extended it to the four noise texts in old spelling (review of #63); the run of
record (F-21) was made that way.

**Update, 2026-12-24: the effect is measured (#101).** Option (c)'s report, from the saved rewrites of
the run of record with no model call: with 23 old forms read as the modern word in the chunk and in its
rewrite, King Henry VI Part I falls from 0.0440 to 0.0245, rank 12 to 36, and The Two Noble Kinsmen from
0.0703 to 0.0639, rank 4 to 5. `tau` stays 0.0487 and the nine suspicious creations are the same nine; no
other creation moves by more than 2 percent. Of the noise texts, James the Fourth falls from 0.0740 to
0.0537 and The Fatal Dowry from 0.1162 to 0.0941, both still above `tau`. So the spelling does not
change the method's result, but King Henry VI Part I is close to `tau` only because of it, and the
distance and classifier comparison counted it as a second consensus case for that reason (`docs/RESULTS.md`
F-25). The runs at 800 words report both scores for every creation and noise text (F-26).

**Recommendation.** (c) in the run of record, with (b) reported beside it as a sensitivity check, since
it needs no new call. If the supervisors prefer (a), the two plays are replaced and the run repeated.

---

## Q28. Most chunks vary between runs: raise `M`, as Book A's rule says, or keep `M` = 3?
**Status:** open. **Needs:** supervisors. **Raised:** 2026-12-16, Stage 2 sweep (`docs/RESULTS.md` F-03).

Book A's Stage 2 says that if the coefficient of variation is large on a non-trivial fraction of chunks,
`M` is raised and the sweep repeated. In the sweep, 87.5 percent of the chunks at `P` = 400 have a CV
above 0.15 across five runs, so the rule says raise `M`. But the calibration check (F-22) shows that
under one profile the model returns the same rewrite almost every time: 90 of 100 chunks got the same
text five times. The variation between runs comes from each run's profile, extracted with a different
foreign creation in the corpus. More runs add more profiles; a chunk's CV would not fall. Meanwhile no
creation's label moves, in three runs on the full corpus (F-21) or in five on the subset (F-03), and the
first three runs give the same labels as all five.

**Options.** (a) Keep `M` = 3 and report the chunk CV with this explanation. (b) Raise `M` to 5 or more
on the full corpus, as the rule reads: about $3.80 per added run, $7.50 for `M` = 5, and the CV is
not expected to change.
(c) Measure the rule against the variation it was written for: the CV of a chunk across repeated
rewrites under one profile, which is F-22's, and passes.

**Interim behaviour:** (a). The run of record stays at `M` = 3.

**Recommendation.** (a), with (c) as its justification: the rule's purpose, averaging away the model's
own randomness, is met because that randomness is almost absent at temperature 0.

**Update, 2026-12-16: the run without noise (F-08) measures the explanation.** With the foreign texts
removed, the median spread of a creation's score over the three runs falls from 0.0111 to 0.0019,
about a sixth, and no non-borderline label changes. The variation the rule reacts to is mostly the noise
injection, as stated above. The model's own share is small but not zero: 85.7 percent of identical
rewrite prompts got identical answers. The recommendation stands.

---

## Resolved

*(Move entries here with the date and the resolution.)*

## Q12. The reference paper gives titles, not Gutenberg identifiers
**Status:** resolved 2026-12-09. **Resolution:** Prof. Volkovich gave us the paper's own files at meeting
2, and the corpus is now read from them (`DECISIONS.md` I48, `RESULTS.md` F-18). They are not the 1500
series: most come from Gutenberg's older complete-works file, and the corpus mixes modernized and
old-spelling editions (King Henry VI Part I is a Folio text, The Two Noble Kinsmen the 1634 quarto).

`docs/DATA.md` section 2 instructs us to take "the exact list of 49 titles and their Gutenberg
identifiers from the reference paper". The paper's Table 4 lists all 49 titles. It gives **no
identifiers**, only the statement that the texts come from Project Gutenberg.

This matters because Gutenberg holds four largely parallel Shakespeare series (the 1100s, 1500s,
1700s and 2200s) plus duplicates within them, and the editions differ in ways that change function
words directly: modernized against original spelling, `you` against `thou`.

**Interim behaviour.** The 1500 series was reconstructed as the source, on the evidence that it is the
only one containing every unusual member of the paper's list: Pericles, The Rape of Lucrece, The Two
Noble Kinsmen, Sir Thomas More, Locrine and Mucedorus. The other series are missing several of these.
It supplies 39 of the 49; the remaining ten have a single Gutenberg edition each. Within the series,
where Gutenberg holds a genuine duplicate, the entry whose format matches the rest of the series was
taken, so that one original-spelling quarto is not mixed into a modernized corpus. Every identifier
was checked against the Gutenberg catalogue, and the reasoning is written into
`data/corpus_sources.yaml`.

**Why this is a real risk.** Success metric 3 and the agreement report both compare our labels against
theirs. If they used a different edition family, some part of any disagreement is editorial rather than
methodological, and we would have no way to tell which.

**Recommendation.** Ask the supervisors, who are the paper's authors, for the exact identifiers or the
files themselves. This is a five-minute question that removes a permanent caveat from the report.

## Q13. Locrine and Mucedorus are one creation in the paper and two on Gutenberg
**Status:** resolved 2026-12-09. **Resolution:** the paper's own file holds the two plays as one text,
`Locrine Mucedorus by Shakespeare.txt`, so the creation is read from it as one, as the paper did
(`DECISIONS.md` I48). The observation below about a mixed creation still holds.

The paper's Table 4 lists a single creation, "LOCRINE MUCEDORUS BY SHAKESPEARE". These are two
separate apocryphal plays, and Gutenberg holds them as two texts (1548 and 1545). Treating them
separately would give 50 creations, not the 49 the book and the paper both specify.

**Interim behaviour.** The two are concatenated into one creation, `locrine_mucedorus`, preserving
N = 49. It is the only text in the corpus assembled from more than one file, and the manifest records
both source identifiers.

**Why it is worth raising.** A creation that is really two plays by possibly different hands has a
mixed style by construction, so its per-creation mean is an average over two populations. It is also
noteworthy that this entry is one of the few the reference paper's own methods disagreed about: cluster
2 in their Table 4, but flagged by all three summarization methods in their Table 7. A merged text is a
plausible explanation for that instability, and saying so is a genuine observation about the prior work.

Not yet moved: Q10, Q18, Q19, Q20 (first point), Q21 (points 1 to 3), Q22 (first point) and Q23 were
decided by the team on 2026-12-04 (`DECISIONS.md` I42 to I47) and stay above, marked as decided,
until the supervisors confirm them.
