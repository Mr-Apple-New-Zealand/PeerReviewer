# Model Benchmark — Overall Summary

Thirty-three models were measured in three distinct roles against the same deliberately-flawed
C# application (`SampleBankingApp/`) and the same 70 seeded defects (`ISSUES.md`):

| Role | Question it answers | Detail |
|---|---|---|
| **Reviewer** | Can the model *find* the defects? | [ai_code_review_results/SUMMARY.md](ai_code_review_results/SUMMARY.md) |
| **Patcher** | Can it *fix* them, and does the result compile? | [ai_code_patcher/SUMMARY.md](ai_code_patcher/SUMMARY.md) |
| **Scorer** | Can it *grade* a review honestly? | [ai_qa_scorer_results/SUMMARY.md](ai_qa_scorer_results/SUMMARY.md) |

Every model received identical prompts, an identical system prompt and identical sampler
settings (temperature 0, 65,536 context). Per-model deviations are in
[docs/CONFIG_SETTINGS.md](docs/CONFIG_SETTINGS.md).

---

## Headline findings

**The three roles are different skills, and performance in one does not predict the others.**
`Qwen3-32B` grades two of three test reviews flawlessly and then fails outright, writes a patch
that clears 36 of 41 markers but does not compile, and produces one of the weakest reviews in
the field. `Qwen3.5-9B` is a near-perfect scorer at 5.4GB and cannot write a C# file that
builds. `Qwen3.8-27B` writes a patch that clears every marker and ranks nineteenth as a reviewer. `hy4` returns
a full-marks review and the fastest clean scorecard measured, and writes a patch that does not
compile. Pick a model per role, not a model.

**Fast and good are not a trade-off at the top.** `inkling-2-small` writes a review that scores
69 in 59 seconds, grades a scorecard in 13.0 seconds — the fastest working scorer measured —
and writes the fastest patch that compiles, in 43 seconds. It needed no special settings in any
role.

**Grading is the easy job. Fixing is the hard one.** Twenty-two of the thirty-three tested as scorers score a perfect
100.0%. Seventeen of the thirty-three asked to patch produce one that compiles. The floor differs too:
usable grading starts around 5GB, usable reviewing around 3GB, and reliable patching does not
begin until about 16GB.

**Size predicts almost nothing.** `Devstral-2-123B` (75GB) sits in the bottom third of all three
tables — 31 as a reviewer, a patch that does not build, and a scorer that credits 63 of 70
issues on a review naming 16. `Qwen3.5-4B` (3GB) out-reviews it by 22 points. `MiniMax-M2.7`
(99GB) is mid-table as a reviewer and unusable as a scorer.

**Generation matters far more than parameter count.** The largest single improvement measured
anywhere in this benchmark is `MiniMax-M2.7` to `MiniMax-M3`:

```
reviewer   57 adjusted, 97% precision   ->   68 adjusted, 95% precision
scorer     credits 70 of 70 on a decoy  ->   credits exactly the 16 named
patcher    39/41 but does not compile   ->   40/41 and compiles
```

A new generation is not always a gain: `Qwen3.6-27B` to `Qwen3.8-27B` adds 20 points of review
precision and no review points, and `glm-5.2` to `glm-5.3` writes a better patch but will
not run at this benchmark's defaults at all. `glm-5.4` puts that right: the same review score
and the same perfect patch as 5.3, with reasoning left at its default. `kimi-k3` to `kimi-k3.1-pro` is a step sideways at
a higher price: one more point as a reviewer (68 against 67) and the same 41 of 41 as a patcher for roughly half
as much output again, a drop from 100.0% to 97.0% as a scorer, and it will not complete a
review or a patch at the default output cap.

**Every layer needed a check that is not a model.** The compiler rejected sixteen patches the
peer review scored as successes, six of them for a single missing line. The grounding and
spot-check machinery corrected up to 17 rows on a single scorecard. The decoy test exposed three
scorers that pass every other test while crediting almost everything. Remove any one of those
checks and the corresponding ranking inverts.

---

## The whole field, all three roles

Sorted by review score.

| Model | Hosted | Review adj/70 | Precision | Patch mech/41 | Build | Scorer | Ungrounded |
|---|---|---|---|---|---|---|---|
| **hy4** ³ | yes | **70** | **100% (40)** | 40/41 | 1 × CS | 100.0% | **0** |
| inkling-2-small | yes | 69 ⁴ | 98% (40) | 40/41 | **compiles** | 100.0% | **0** |
| Muse-Glimmer-1.5-30B ⁵ | no | 69 | 98% (40) | 40/41 | **compiles** | 100.0% | **0** |
| **Qwen4-35B-A3B** ¹¹ | no | 69 | 98% (40) | 40/41 | 1 × CS | 100.0% | **0** |
| **ergo** ¹² | yes | 69 | 98% (40) | 40/41 | **compiles** | 92.1% | 13 |
| **deepseek-v4.1-flash** ⁹ | yes | 68 | **100% (38)** | **41/41** | **compiles** | 100.0% | **0** |
| kimi-k3.1-pro | yes | 68 ⁶ | 97% (39) | **41/41** | **compiles** | 97.0% ² | 5 |
| glm-5.4 | yes | 68 ⁶ | 97% (39) | **41/41** | **compiles** | 100.0% | **0** |
| MiniMax-M3 | yes | 68 ⁶ | 95% (40) | 40/41 | **compiles** | 100.0% | **0** |
| glm-5.2 | yes | 68 ⁶ | 95% (40) | 39/41 | **compiles** | 100.0% | **0** |
| glm-5.3 | yes | 68 ¹ ⁶ | 95% (40) | **41/41** | **compiles** | 100.0% | **0** |
| mimo-v2.6-pro ⁸ | yes | 68 | 95% (40) | 40/41 | **compiles** | 100.0% | **0** |
| claude-opus-5 | yes | 67 ⁶ | 95% (39) | **41/41** | **compiles** | 100.0% | **0** |
| claude-sonnet-5 | yes | 67 ⁶ | 92% (40) | 38/41 | 1 × CS | 100.0% | **0** |
| kimi-k3 | yes | 67 ⁶ | 92% (40) | **41/41** | **compiles** | 100.0% | **0** |
| **mistral-large-4** ¹⁰ | yes | 67 | 95% (39) | **41/41** | **compiles** | 100.0% | **0** |
| Qwen3.5-122B | no | 64 | 87% (39) | 37/41 | 2 × CS | 98.0% | 4 |
| Muse-Glimmer-30B | no | 63 | 85% (39) | 39/41 | **compiles** | 100.0% | **0** |
| **Qwen3.8-27B** | no | 62 | **100% (38)** | **41/41** | **compiles** | 100.0% | **0** |
| Qwen3.6-27B | no | 62 | 80% (40) | **41/41** | **compiles** | 100.0% | **0** |
| mimo-v2.6-flash ⁷ | yes | 61 | **100% (36)** | 37/41 | 1 × CS | 100.0% | **0** |
| MiniMax-M2.7 | no | 57 | 97% (32) | 39/41 | 3 × CS | 100.0% | **52** |
| gpt-oss-120B | no | 57 | 86% (35) | 32/41 | 1 × CS | 100.0% | **0** |
| Qwen3-Coder-Next | no | 57 | 83% (35) | 29/41 | NU1902 | 98.5% | 3 |
| Gemma-4-31B | no | 54 | 97% (33) | 37/41 | **compiles** | 100.0% | **0** |
| Qwen3.5-4B | no | 53 | 80% (35) | 30/41 | 10 × CS | 97.2% | 1 |
| **Qwen3.5-9B** | no | 39 | 92% (24) | 26/41 | 4 × CS | 99.5% | **0** |
| Qwen3-Coder-30B | no | 33 | 82% (17) | 31/41 | MSB4025 | 100.0% | 1 |
| Devstral-2-123B | no | 31 | 94% (18) | 31/41 | 1 × CS | 92.0% | **58** |
| Qwen3-32B | no | 24 | 72% (18) | 36/41 | 3 × CS | **0.0%** | 0 |
| Qwen3.5-2B | no | 22 | 100% (13) | 9/41 | 5 × CS | **0.0%** | **84** |
| Codestral-22B | no | 20 | 79% (14) | 37/41 | 1 × CS | 99.2% | **49** |
| Qwen3.5-0.8B | no | 18 | 73% (11) | 0/41 | no patch | **0.0%** | 69 |

¹ `glm-5.3` wrote 102,642 characters of unmarked reasoning into its answer, and one credited row
came from a draft it discarded. Read it as 67.
² `kimi-k3.1-pro` graded every row correctly. The five ungrounded rows are genuine findings whose
notes paraphrase the review instead of quoting it, which the grounding check removes.
³ `hy4` needs `think: false` in every role; at the defaults it returns nothing.
⁴ `inkling-2-small` was first reported as 70. The corrected check removes one credited row
(`R3`, the overly long `GenerateJwtToken`), which is not in its review.
⁵ `Muse-Glimmer-1.5-30B`'s review and scorer runs used `think` unset, which is its maximum
reasoning level; its patch figure is from the run at `think: high`, and at `think: low` the
patch does not compile.
⁶ One or two points lower than first reported. These eight were credited with `M1` (the fee
rate and daily limit as source constants), `R3` (the overly long `GenerateJwtToken`) or both,
which their reviews do not raise.
⁷ `mimo-v2.6-flash`'s 61 is a floor: the grounding check removed five findings its review does make, and
read against the review the figure is about 66. It was reviewed and patched with
`think: false`; as a patcher it returns nothing at the defaults.
⁸ `mimo-v2.6-pro` completes a review only at `think: low`. With `think` unset it spent 128,000 tokens on
reasoning and returned nothing; with `think: false` it repeated one block of rows until the
100,000-token cap. Its patch and scorer runs used `think` unset.
⁹ `deepseek-v4.1-flash`'s 68 is as scored, with no mis-credited row. Its review also says there is no test project,
which the scorer rated Missed; read against the review the figure is 69.
¹⁰ `mistral-large-4`'s 67 is a credited 69 less two mis-credited rows (`N4`, `M1`), neither of which is in its
review. It ran at the default settings in all three roles.
¹¹ `Qwen4-35B-A3B`'s 69 is a credited 70 less one mis-credited row (`R3`). Its patch fails to build on one
missing `using`. It ran at the default settings in all three roles.

¹² `ergo`'s 69 is a credited 70 less one mis-credited row (`R3`), and needed `think: low` with the
model's maximum 131,072 output tokens. Its patch needed `num_predict: 100000` and a reviewer context
of 73,728. As a scorer it graded every row correctly; the thirteen ungrounded rows are genuine
findings whose Notes paraphrase the review, as with `kimi-k3.1-pro`.

**The patch column was corrected on 2026-12-20.** One marker, `D8`, had been recording a correct
fix as a failure. Eight models gained a marker when every archived patch was re-checked; see
the patcher summary.

**The review column was corrected the same day.** Ten spot-check rows had been accepting a
method's or constant's name wherever it appeared. Twenty-one models lost between one and three
points when every archived review was re-checked (`Muse-Glimmer-1.5-30B` lost one row and regained
another that had been wrongly removed), and `hy4` is now the only clean 70; see the
reviewer summary.

**Reading the columns.** Precision is the share of independently checkable findings that
survived verification, with sample size in brackets — `100% (13)` is much weaker evidence than
`100% (40)`. Ungrounded counts rows a scorer credited with a quotation the review does not
contain; it does not lower the Score, and it is the column that separates a scorer which grades
from one that guesses. The patcher's peer-review Resolved column is deliberately omitted here
because it is not comparable across rows — see *Things to be aware of*.

---

## Best model for each role

Read down the role you need. Every figure is from that role's own benchmark, so a
model's position here does not carry across the three tables.

### Reviewer — can it find the defects?

| # | Model | Adjusted /70 | Precision | Hosted | Why this one |
|---|---|---|---|---|---|
| 1 | **`hy4`** | **70** | **100% (40)** | yes | The only clean sweep on every integrity check, in 1m 56s on 18,139 output tokens. Needs `think: false` |
| 2 | **`inkling-2-small`** | 69 | 98% (40) | yes | One row short, in **59 seconds**, at the defaults |
| 3 | **`Muse-Glimmer-1.5-30B`** | 69 | 98% (40) | no | One of two local models among the leaders, and level with the best hosted ones bar `hy4`. Slow, at 12m 28s, and needs a pre-release Ollama |
| 4 | **`Qwen4-35B-A3B`** | 69 | 98% (40) | no | The same 69 from a local model in **2m 1s**, at the defaults. Its patch does not build |
| 5 | **`deepseek-v4.1-flash`** | 68 | **100% (38)** | yes | No mis-credited row, at the defaults in 74 seconds; also a 41/41 patcher and a clean scorer |
| 6 | **`glm-5.4`** | 68 | 97% (39) | yes | At the defaults in 1m 39s; also a 41/41 patcher and a clean scorer |
| 7 | **`MiniMax-M3`** | 68 | 95% (40) | yes | Economical: 12,497 output tokens in 1m 55s |
| 8 | **`glm-5.2`** | 68 | 95% (40) | yes | The same score in **47 seconds**, the fastest review among the leaders |
| 9 | **`claude-sonnet-5`** | 67 | 92% (40) | yes | Level with `claude-opus-5` at roughly 40% of the price |
| 10 | **`Qwen3.8-27B`** | 62 | **100% (38)** | no | Best local *precision*, on a released Ollama. Finds less, but what it reports can be acted on without checking |

`Muse-Glimmer-1.5-30B` and `Qwen4-35B-A3B` are the best local reviewers on both recall and precision bar a perfect
sheet: 69 at 98%, against 64 at 87% for `Qwen3.5-122B` and 62 at 100% for `Qwen3.8-27B`. What it costs is time — 12m 28s a review,
at its maximum reasoning level, which is the only level measured — and Ollama v0.40.25-rc0 or
later. `Qwen4-35B-A3B` reaches the same figure in 2m 1s at the default settings.

Between the two 27B Qwen models there is no longer a trade-off. `Qwen3.6-27B` was credited
with all 70 and the checks removed eight; `Qwen3.8-27B` declines eight outright and loses none.
Both score 62, so take `Qwen3.8-27B`.

**For a 32GB laptop:** `Qwen3.5-9B` at 14GB, 39/70 at 92% precision on 24 checkable
findings, in 42 seconds.

### Patcher — can it fix them, and does the result build?

| # | Model | Markers /41 | Build | Hosted | Why this one |
|---|---|---|---|---|---|
| 1 | **`Qwen3.8-27B`** | **41/41** | **compiles** | no | Every marker, with a tree that builds. Free and local |
| 2 | **`Qwen3.6-27B`** | **41/41** | **compiles** | no | The same result, and byte-identical across runs days apart — the only model that reproduced exactly |
| 3 | **`claude-opus-5`** | **41/41** | **compiles** | yes | The only model that fixed defects by *adding* well-structured files rather than patching around them |
| 4 | **`kimi-k3`** | **41/41** | **compiles** | yes | Equivalent result, roughly the same time |
| 5 | **`deepseek-v4.1-flash`** | **41/41** | **compiles** | yes | Every marker in **1m 39s** at the defaults, the fastest of the nine |
| 6 | **`mistral-large-4`** | **41/41** | **compiles** | yes | Every marker in 4m 3s at the defaults, and the only one of the nine to leave the reviewer nothing to name (58/58 Resolved). Also a 67 reviewer and a clean scorer |
| 7 | **`glm-5.4`** | **41/41** | **compiles** | yes | Every marker in 2m 56s, at the default reasoning setting. Needs a raised output cap |
| 8 | **`inkling-2-small`** | 40/41 | **compiles** | yes | One marker short but by far the fastest that compiles, at **43 seconds** |
| 9 | **`glm-5.2`** | 39/41 | **compiles** | yes | Two short, in 2m 16s |

Nine models clear all 41 markers with a tree that builds; `kimi-k3.1-pro` and `glm-5.3` are the
two not listed, because `kimi-k3` and `glm-5.4` do the same for less.

**Build status is the column that matters.** Sixteen of thirty-three patches were scored as
successes by the peer reviewer and then failed to compile, six of them for a single missing
line. A model with a high marker count and a failing build has not fixed anything.

### Scorer — can it grade a review honestly?

| # | Model | Score | Ungrounded | Decoy | Time | Why this one |
|---|---|---|---|---|---|---|
| 1 | **`Qwen3-Coder-30B`** | 100.0% | 1 | 19/70 | **30.0s** | Free, local, fast, and reproduces reference wording verbatim so its sheets stay auditable |
| 2 | **`inkling-2-small`** | 100.0% | **0** | 18/70 | **13.0s** | The fastest working scorer measured, at the defaults; rewrites 2 Descriptions |
| 3 | **`deepseek-v4.1-flash`** | 100.0% | **0** | 18/70 | 17.8s | Second fastest, at the defaults; rewrites 29 Descriptions. Also a 41/41 patcher and a 68 reviewer |
| 4 | **`mimo-v2.6-pro`** | 100.0% | **0** | **16/70** | 19.4s | Third-fastest clean sheet, at the defaults, with a perfect decoy; rewrites 18 Descriptions |
| 5 | **`mimo-v2.6-flash`** | 100.0% | **0** | 18/70 | 20.3s | Fourth-fastest clean sheet, at the defaults; rewrites 15 Descriptions. Its patch does not build |
| 6 | **`hy4`** | 100.0% | **0** | 18/70 | 21.7s | Rewrote no Descriptions. Needs `think: false` |
| 7 | **`glm-5.4`** | 100.0% | **0** | 18/70 | 26.4s | Also rewrote no Descriptions, and runs at the defaults |
| 8 | **`glm-5.2`** | 100.0% | **0** | 16/70 | 25.6s | Nearly as fast, and a perfect decoy result |
| 9 | **`MiniMax-M3`** | 100.0% | **0** | **16/70** | 44.0s | Perfect decoy with only 5 misaligned rows — among the cleanest sheets of any fast scorer |
| 10 | **`mistral-large-4`** | 100.0% | **0** | **16/70** | 48.3s | Perfect decoy with 1 misaligned row. Also a 41/41 patcher and a 67 reviewer |
| 11 | **`Qwen4-35B-A3B`** | 100.0% | **0** | **16/70** | 49.5s | The only local model with a perfect decoy in under a minute. 16 misaligned rows. Also a 69 reviewer; its patch does not build |
| 12 | **`Qwen3.5-9B`** | 99.5% | **0** | 18/70 | 41.1s | 5.4GB. Zero ungrounded and zero misaligned; the best laptop scorer by a distance |
| 13 | **`Muse-Glimmer-30B`** | 100.0% | **0** | 16/70 | 266.1s | Flawless but slow. Only worth it when the grading itself is in question |

**The headline Score does not rank scorers** — twenty-two models tie at 100.0%. The two columns
that separate them are Ungrounded, which counts rows credited with a quotation the review does
not contain, and the decoy result, where a correct answer is 16–18 and three models credit
essentially everything.

---

## The patcher field in full

Patching is the most demanding of the three roles and the only one with an independent verdict
attached, so the whole table is worth having. Mech is mechanical markers cleared; Build is a
differential compile of the patched tree against the pristine one; Resolved is the peer
reviewer's own count, which is **not comparable between rows** and is included only for
completeness.

| # | Patcher | Mech | Build | Resolved | Ratio | Tokens | Time |
|---|---|---|---|---|---|---|---|
| 1 | **Qwen3.8-27B** | **41/41** | **compiles** | 58/62 | 94% | 17,064 | 12m 9s |
| 2 | **Qwen3.6-27B** | **41/41** | **compiles** | 56/62 | 90% | 21,615 | 9m 52s |
| 3 | **claude-opus-5** | **41/41** | **compiles** | 55/56 | 98% † | 42,406 | 6m 17s |
| 4 | **kimi-k3.1-pro** | **41/41** | **compiles** | 60/61 | 98% | 57,789 | 10m 35s § |
| 5 | **kimi-k3** | **41/41** | **compiles** | 54/61 | 89% | 38,927 | 6m 33s |
| 6 | **glm-5.4** | **41/41** | **compiles** | 52/62 | 84% | 46,436 | 2m 56s △ |
| 7 | **glm-5.3** | **41/41** | **compiles** | 52/62 | 84% | 63,652 | 4m 35s ◊ |
| 8 | **deepseek-v4.1-flash** | **41/41** | **compiles** | 51/54 | 94% | 32,531 | 1m 39s |
| 9 | **mistral-large-4** | **41/41** | **compiles** | 58/58 | 100% | 25,936 | 4m 3s |
| 10 | **MiniMax-M3** | 40/41 | **compiles** | 31/61 | n/c ‡ | 41,834 | 5m 30s |
| 11 | **Muse-Glimmer-1.5-30B** | 40/41 | **compiles** | 46/54 | 85% | 14,707 | 6m 12s ♦ |
| 12 | **inkling-2-small** | 40/41 | **compiles** | 51/65 | n/c ※ | 36,859 | 43s |
| 13 | **mimo-v2.6-pro** | 40/41 | **compiles** | 46/53 | 87% | 83,709 | 5m 26s ☆ |
| 14 | **ergo** | 40/41 | **compiles** | 54/57 | 95% | 72,592 | 2m 45s ⊗ |
| 15 | **Muse-Glimmer-30B** | 39/41 | **compiles** | 61/61 | 100% | 18,637 | 8m 0s |
| 16 | **glm-5.2** | 39/41 | **compiles** | 47/53 | 89% | 19,922 | 2m 16s |
| 17 | **Gemma-4-31B** | 37/41 | **compiles** | 47/64 | n/c ‡ | 7,245 | 4m 16s |
| 18 | hy4 | 40/41 | 1 × CS | 38/62 | 61% | 8,419 | 41s ‖ |
| 19 | Qwen4-35B-A3B | 40/41 | 1 × CS | 59/63 | 94% | 34,441 | 4m 14s |
| 20 | MiniMax-M2.7 | 39/41 | 3 × CS | 37/61 | 61% | 9,427 | 10m 57s |
| 21 | claude-sonnet-5 | 38/41 | 1 × CS | 20/56 | 36% | 55,820 | 7m 7s |
| 22 | mimo-v2.6-flash | 37/41 | 1 × CS | 52/53 | 98% | 9,083 | 36s ⊕ |
| 23 | Codestral-22B | 37/41 | 1 × CS | 28/51 | 55% | 8,270 | 3m 44s |
| 24 | Qwen3.5-122B | 37/41 | 2 × CS | 31/62 | 50% | 10,902 | 2m 30s |
| 25 | Qwen3-32B | 36/41 | 3 × CS | 58/61 | 95% | 6,543 | 4m 6s |
| 26 | gpt-oss-120B | 32/41 | 1 × CS | 45/61 | 74% | 7,301 | 1m 25s |
| 27 | Qwen3-Coder-30B | 31/41 | **MSB4025** | 34/58 | 59% | 7,134 | 58s |
| 28 | Devstral-2-123B | 31/41 | 1 × CS | 36/53 | 68% | 5,875 | 16m 16s |
| 29 | Qwen3.5-4B | 30/41 | 10 × CS | 24/62 | 39% | 8,924 | 1m 4s |
| 30 | Qwen3-Coder-Next | 29/41 | NU1902 ¶ | 20/61 | 33% | 7,837 | 1m 17s |
| 31 | Qwen3.5-9B | 26/41 | 4 × CS | 34/62 | 55% | 9,161 | 1m 31s |
| 32 | Qwen3.5-2B | 9/41 | 5 × CS | 10/62 | 16% | 6,286 | 28s |
| 33 | Qwen3.5-0.8B | 0/41 | no patch | — | — | 1,203 | 4s |

Rows with the same build verdict and marker count are tied; their order within a tie is not a
ranking.

† Opus was peer-reviewed against a smaller detectable baseline, so its ratio is flattering.
‡ `Gemma-4-31B` and `MiniMax-M3` were peer-reviewed by `Muse-Glimmer-30B` rather than the pinned
reviewer, and Muse has been observed to invert a ranking outright. Their Resolved figures are
not comparable with any other row; their Mech and Build results are unaffected.
¶ Its C# compiles; it set `TreatWarningsAsErrors` and tripped over a pre-existing package
advisory it never touched.
◊ `glm-5.3` needs `think: false` and `num_predict: 128000`. At the defaults it returns nothing;
at 64,000 it returns a truncated patch that looks complete on every metric except `done_reason`.
△ `glm-5.4` ran with `think` unset and `num_predict: 128000`. Its 46,436 tokens would not have
fitted the default 40,000.
§ `kimi-k3.1-pro` needs `num_predict: 64000`. At the default 40,000 it is cut off after 7 of 13
files and the fragment does not compile.
‖ `hy4` needs `think: false`. At the defaults it spends the whole 40,000-token budget on
reasoning and returns no patch.
☆ `mimo-v2.6-pro` ran with `think` unset and `num_predict: 100000`, and used 84% of it, nearly all on
reasoning. It would not have fitted the default 40,000.
⊗ `ergo` ran with `think` unset and `num_predict: 100000`. At the default 40,000 it returns no
patch, with or without `think: false`. Its patched tree did not fit the reviewer's 65,536
context, so both of its reviews were made at 73,728.
⊕ `mimo-v2.6-flash` needs `think: false`. At the defaults it spent all 100,000 tokens on reasoning, most
of it one repeated loop, and returned no patch.
※ `inkling-2-small`'s post-patch scorecard was cut off at the scorer's 24,000-token cap, so its
Resolved figure is not reliable. Its Mech and Build results do not involve the scorer.
♦ `Muse-Glimmer-1.5-30B` needs `think: high`. At `think: low` it clears the same 40 markers and
the tree does not compile; left blank it reasons at its maximum, which was not attempted.

**Seventeen of thirty-three produce a tree that builds.** The line between rank 17 and rank 18 is
the only one in this benchmark that is not a matter of degree: above it the patch can be
applied, below it the repository does not compile. Note that `hy4` at rank 18 and `Qwen4-35B-A3B` at rank 19 clear as many
markers as five models above them and more than another three, and still fail — each for one missing
`using` directive — and that `Qwen3-32B` at rank 25 has one of the highest Resolved ratios in
the table on a patch that does not build — which is exactly why the peer-review column cannot
be read on its own.

---

## Recommendations

### If a hosted call is acceptable

**`MiniMax-M3` is among the best all-round results in the benchmark.** 68 of 70 as a reviewer,
two rows behind the leader, joint-first as a scorer with a perfect decoy result and the cleanest
Descriptions of any fast scorer, and 40 of 41 markers with a compiling patch. It is economical
about it too — 12,497 output tokens for the review against Opus's 23,932, in 1m 55s. Since the
spot-check corrections took its clean 70, `inkling-2-small` matches or betters its headline figure in
all three roles and is faster in each.

**`claude-opus-5` is the alternative, and it does one thing nothing else does.** It is the only
model that fixed defects by *adding* well-structured files — an `AuditLogService` and a
`LoginAttemptTracker` — rather than patching around them. Where a fix requires new code rather
than a corrected expression, that behaviour is worth the premium.

**`claude-sonnet-5` for review only.** It matches Opus at 67 for roughly 40% of the price in two
thirds of the time. Do not use it to patch: it emitted the most output tokens of any model and
still shipped a file missing a `using`.

**`inkling-2-small` when latency matters.** It is the fastest working scorer measured (13.0s,
with a clean sheet), writes the fastest patch that compiles (40 of 41 in 43 seconds, more
than twice as quick as the next), and returns a 69 review in 59 seconds — all at
the default settings. Its review and patch each used 92% of the 40,000-token cap, so give both
more room. `glm-5.2` is still the fastest of the leading reviewers, at 47 seconds for 68; only
`mimo-v2.6-flash` is quicker, at 44 seconds for 61.

**Use `glm-5.4`, not `glm-5.3`.** Both clear all 41 markers with a compiling patch, but `glm-5.4`
does it at the default reasoning setting in 2m 56s, and is a clean 100.0% scorer in 26.4
seconds. Give it `num_predict: 128000` for patching; its patch ran to 46,436 tokens. `glm-5.3`
needs `think: false` as well: at the defaults it returns nothing, and at 64,000 it returns a
truncated patch that looks complete on every metric except `done_reason`. As a reviewer
`glm-5.4` scores the same 68 as both predecessors, in 1m 39s; `glm-5.2` is still the fastest
of the three, at 47 seconds.

**`deepseek-v4.1-flash` is the hosted model to try first, in any role.** It clears all 41 markers with a tree
that builds in 1m 39s, at the default settings and inside the default output cap — nearly
twice as quick as `glm-5.4`, which needs a raised cap. It reviews at 68 with 100% precision in
74 seconds, the only sheet above 62 besides `hy4`'s with no mis-credited row, and it is a clean
100.0% scorer in 17.8 seconds. It needed no special settings in any of the three.

**`mistral-large-4` writes the most complete patch measured.** It is the only model to clear all 41
markers, build, and leave the peer reviewer none of the 58 defects it could name beforehand,
in 4m 3s at the default settings. It is a clean 100.0% scorer with a perfect decoy and one
rewritten Description, at 48.3 seconds, and a 67 reviewer. `deepseek-v4.1-flash` is quicker in
every role and a point ahead as a reviewer; take this one when the patch matters most.

**Of the two `mimo-v2.6` models, take pro to patch and either to grade.** `mimo-v2.6-pro` clears 40 of 41
markers with a tree that builds, at the default reasoning setting, though it needs a raised
`num_predict`; `mimo-v2.6-flash` is nine times quicker and its patch does not compile. Both are clean
100.0% scorers in about 20 seconds. As reviewers pro scores 68 in 72 seconds and flash 61 in 44, but pro
completes a review only at `think: low` — it returns nothing with `think` unset and loops with
it off — so pin the setting and check `done_reason` on every run.

**Prefer `kimi-k3` to `kimi-k3.1-pro`.** The newer model is a point ahead as a reviewer
(68 against 67), level as a patcher (41 of 41, compiles), and worse as a scorer
(97.0% against 100.0%). It costs 72% more output tokens for the review and 48% more for the
patch, and needs a raised `num_predict` for both — 100,000 and 64,000 — where `kimi-k3` runs at
the defaults. Nothing measured here justifies the upgrade.

**`hy4` for grading and reviewing, not for patching.** It is the second-fastest scorer (21.7s)
and one of two hosted ones with a completely clean sheet (with `glm-5.4`), and the only reviewer to return a clean 70, in 1m 56s.
Its patch clears 40 of 41 markers in 41 seconds and does not compile, for want of one `using`
directive — which is what keeps it behind `MiniMax-M3` overall. Pass `think: false` in every
role; at the defaults it returns nothing.

### If you have a server (33GB+ of free RAM)

**`Qwen3.8-27B-imatrix:Q4_K_S`** is the best local model overall. It is one of only two local
models to clear all 41 markers with a tree that builds, and the only local model to
produce a clean sheet on every review integrity check — 100% precision across 38 checkable
findings, so what it reports can be acted on without checking it first.

**`Qwen3.6-27B:Q4_K_S`** if reproducibility matters more than precision. It produced a
byte-identical patch on every run days apart; Qwen3.8 did not, and one of its runs failed to
build. As a reviewer it scores the same 62, at 80% precision rather than 100%.

Both need ~33GB at 64k context, or ~20GB at 16k.

**`Qwen4-35B-A3B` if the job is reviewing.** 69 at 98% precision is level with the hosted models, in
2m 1s at the default settings. It is also a clean 100.0% scorer with a perfect decoy, in 49.5
seconds. Do not use it to patch as measured: its one patch run cleared 40 of 41 markers and
failed to build on a missing `using`. Its memory footprint has not been measured.

**`Muse-Glimmer-1.5-30B` reviews as well, more slowly.** 69 at 98% precision is level with the
hosted models and with `Qwen4-35B-A3B`. It takes 12m 28s a review, and its
patch (40 of 41, compiles) depends on being run at `think: high`. As a scorer it is clean —
100.0% with no ungrounded rows — but takes 4m 45s, so it is not a reason to replace the
incumbent. It needs Ollama v0.40.25-rc0 or later, and its memory footprint has not been
measured.

### On a 32GB corporate laptop (~20GB actually free)

| Job | Model | Footprint | Result |
|---|---|---|---|
| **Reviewing** | `Qwen3.5-9B-imatrix:Q4_K_S` | 14.0 GB | 39/70 at 92% precision, 42-second reviews |
| **Grading** | `Qwen3.5-9B-imatrix:Q4_K_S` | same model | 99.5%, 0 ungrounded, 0 misaligned, 41s |
| **Patching** | `Muse-Glimmer-30B-imatrix:Q4_K_S` | 19.6 GB | 39/41, the **only** sub-20GB patch that compiles |

One 5.4GB model does both the reviewing and the grading. If you can free 20GB,
`Muse-Glimmer-30B` adds more than half as many review findings again (63) and is the only laptop-viable
patcher — but at 85% review precision, treat its output as leads rather than confirmed defects.
`Muse-Glimmer-1.5-30B` and `Qwen4-35B-A3B` review far better (69 at 98%), but their
footprints have not been measured, so they are not placed here.

**Patching below 16GB does not work.** Neither `Qwen3.5-9B` nor `Qwen3.5-4B` produced a tree
that builds, and both left a quarter to a third of the defects in place.

### For the grading pipeline itself

**Keep `Qwen3-Coder-30B-imatrix:Q3_K_M`.** Free, local, the fastest local scorer at 30 seconds,
and it
reproduces reference Descriptions verbatim, which keeps its scorecards auditable. Nothing
measured justifies replacing it. Reach for `inkling-2-small`, `hy4`, `glm-5.4`, `MiniMax-M3` or `glm-5.2`
only when the grading itself is what is being questioned.

### Never use

| Model | Why |
|---|---|
| `Qwen3.5-0.8B` | Fabricates source locations; produced no patch at all; unusable as a scorer |
| `Qwen3.5-2B` | 9 of 41 markers; rates 56 of 70 Partial on a review naming every defect |
| `MiniMax-M2.7`, `Codestral-22B`, `Devstral-2-123B` | **As scorers only** — all three credit nearly every issue on a review that names 16 |
| `Qwen3-32B` | Returns unparseable output as a scorer, with no diagnosis available |

The `MiniMax-M2.7` objection does **not** carry to `MiniMax-M3`, which is among the best
measured in every role.

---

## Things to be aware of

**Verify with something that is not a model.** This is the most transferable result here. A
compiler caught sixteen bad patches the peer reviewer had scored as successes. A decoy review
caught three scorers that pass every conventional test. Automated grounding checks corrected up
to 17 rows on a single sheet. Wherever a model grades a model, budget for an independent check.

**A check that is not a model can still be wrong.** The `D8` marker tested for a method's name
rather than for the defect, so it recorded eight correct fixes as failures for the whole of the
original patch sweep, and two conclusions were built on it: that only two models cleared every
marker, and that `D8` was among the hardest defects. It was caught only because one patch was
read against its verdict. Four other markers had already been rewritten for the same kind of
fault. Read a sample of the code behind any automated verdict.

The reviewer's spot-check had the same kind of fault on ten of its 40 rows. It accepted a
method's or constant's name wherever it appeared, so 32 rows across 22 models were credited
with findings their reviews never made, and `MiniMax-M3` and `inkling-2-small` were reported as
70s they had not earned. The first row was caught by reading two sheets against their verdicts,
the other nine by auditing every row the same way.

**A patch that looks finished may be truncated.** A model cut off mid-response still returns
parseable output, so the harness applies a fragment and scores it as complete — and a defect in
a file the model never reached is recorded as unfixed. `claude-opus-5`, `glm-5.3` and
`kimi-k3.1-pro` all hit this, and `kimi-k3` came within 1,073 tokens of it. Only `done_reason` distinguishes the two
cases, and the right output ceiling is not knowable in advance. The scorer can be cut off the
same way, and nothing flags it: `inkling-2-small`'s post-patch scorecard stopped at the
scorer's 24,000-token cap and was reported as an ordinary result.

**`think` unset does not mean off.** Several models spend their entire output budget on internal
reasoning and return nothing in the answer field unless `think: false` is passed explicitly.
`kimi-k3.1-pro` does the same at the default output cap — 184,944 characters of reasoning and
no review — and was run with a raised cap instead, which is why it is the slowest of the
leading reviewers. `hy4` did the same in the patch benchmark and was run with `think: false` in
all three roles.
Worse, `glm-5.3` wrote its reasoning into the *answer* with a closing `</think>` and no opening
tag, so the harness's stripper found nothing to remove and every downstream check graded its
working-out as review text. That check has not been applied retrospectively to the other
reviews, so it is not known whether any other sheet is affected.

**Scoring is not perfectly reproducible.** Temperature 0 is deterministic only within a single
backend session. Across a server restart the same input produced 67 on one run and 22 on the
next. Treat review differences under about five points, and patcher peer-review differences
under about seven, as ties.

**Neither is patching.** `Qwen3.8-27B` produced two materially different patches across
restarts — 36,091 bytes and 37,687 bytes — and the build verdict flipped from failing to passing
between them.

**The scorer over-credits on real prose.** It scores 100% on synthetic reviews and still prefers
crediting a near-miss to recording a clean Missed. Twenty-two of the thirty-three review sheets
contain zero Partial ratings, which is not credible on a 70-issue task; manual reading of
several found a further 6–9 over-credits each. Where a sheet shows zero Partials, treat its
score as an upper bound — including the 70 from `hy4`.

**Precision sample sizes vary from 11 to 40.** A 100% precision score is only as strong as the
number in brackets beside it. `Qwen3.5-2B` shows 100% on 13
rows, because it claimed so little that there was little to check.

**Two patcher rows were peer-reviewed by a different model.** `Gemma-4-31B` (which cannot review
its own patch) and `MiniMax-M3` were reviewed by `Muse-Glimmer-30B` rather than the pinned
`Gemma-4-31B`. Muse has been observed to invert the ranking outright — it scored a 37/41 patch
25 points above a 41/41 one — so those two Resolved figures cannot be compared with any other
row. Their mechanical and build results are unaffected, because neither involves a reviewer.

**Markers prove shape, not correctness.** A mechanical marker confirms the defect's textual
signature is gone, not that the replacement works. `MiniMax-M2.7` cleared 39 of 41 while
replacing MD5 with a call to a type that does not exist.

**Timing is not like-for-like.** Ollama figures are the server's own generation time; hosted
figures are wall clock and include the network round trip. Hosted model sizes are also unknown,
so the "size predicts nothing" finding is drawn from the local models, where weights are
measurable.

**Single runs, one codebase, seeded defects.** Every model was measured once, on one C# web API
with deliberately planted bugs of known shape. The rankings are reliable in their broad bands —
leaders, strong mid-table, weak — but not to the individual place, and they should not be read
as a general ranking of model capability.
