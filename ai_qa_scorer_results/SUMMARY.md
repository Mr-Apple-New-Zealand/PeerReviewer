# Scorer Benchmark — Results Summary

Thirty-three models were tested as *scorers* — the component that grades a code review against
`ISSUES.md` — rather than as reviewers. Each was given three synthetic reviews with known
correct answers and asked to produce a scorecard. Every model received an identical prompt,
system prompt and sampler settings; the harness records both digests and the decoy definition
in each run’s `results.json`, and all thirty-three share the same values.

The companion document for the review benchmark is
[../ai_code_review_results/SUMMARY.md](../ai_code_review_results/SUMMARY.md).

---

## Executive Summary

**Twenty-two of the thirty-three scored a perfect 100.0%, so the headline Score does not rank them.**
The number that separates a good scorer from a bad one is **Ungrounded** — rows the scorer
rated Found or Partial with nothing in the review to support them. That column runs from 0 to
84 across a field whose Scores run from 100.0% to 98.9%.

**Keep `Qwen3-Coder-30B-imatrix:Q3_K_M`, the incumbent.** It scores 100.0% with a single
ungrounded row, reproduces the reference descriptions verbatim, and is the fastest local
model at **30 seconds**. Nothing measured beats it on the combination, and no defect was
found that would justify a change.

**Three models credit almost everything and must not be used.** `MiniMax-M2.7` rated **70 of
70** issues Found on a review that names sixteen; `Codestral-22B` rated 68; `Devstral-2-123B`
rated 63. The grounding check stripped 52, 49 and 58 unsupported rows respectively, so all
three still *score* 98.9–100%. Without that check they would silently inflate every review
they graded.

**`MiniMax-M3` is the best-balanced scorer measured.** It is one of nine to get the decoy
exactly right — 16 of the 16 named issues, 0 of the 52 silent ones — with zero ungrounded rows,
and at 44.0 seconds it is one of the six quick ones in that group, against 229.9s for
`Gemma-4-31B` and 266s for `Muse-Glimmer-30B`. It rewrites only 5 reference
Descriptions across the three reviews, where `glm-5.2` rewrites 16. Its predecessor `MiniMax-M2.7` credited all 70 on the same
decoy — the single worst result in the benchmark — so this is the largest measured improvement
between two versions of any model tested.

**Three more fail outright at 0.0%,** by two different mechanisms. `Qwen3.5-0.8B` and
`Qwen3.5-2B` cannot produce a usable scorecard — the 0.8B returned unparseable output on two
of three reviews and credited 69 of 70 on a review saying nothing; the 2B rated 56 of 70 as
*Partial* on a review naming every defect, citing text that did not exist. `Qwen3-32B` is
different again: flawless on two reviews, then returned output on the third that contained no
scorecard at all.

**For a 32GB laptop, `Qwen3.5-9B` grades at 99.5% in 41 seconds using 5.4GB.** Its only miss
is `UT`, the one reference issue written as prose rather than a table row. Combined with its
review result, the same 5.4GB model can both write and grade a review on a corporate laptop.

**Cost is the only argument against the hosted models.** `inkling-2-small` is the fastest
working scorer measured at **13.0 seconds** — 27% quicker than `deepseek-v4.1-flash`, the next — with zero ungrounded
rows, a correct decoy and only 2 rewritten Descriptions, and it needed no special settings.
`deepseek-v4.1-flash` is next at 17.8 seconds, then `mimo-v2.6-pro` and `mimo-v2.6-flash` at 19.4 and 20.3, all at
the defaults; they rewrite 29, 18 and 15 Descriptions.
`hy4` follows at 21.7 seconds and leaves every reference Description intact;
`glm-5.2` follows at 25.6 seconds and `glm-5.4` at 26.4 — the second hosted scorer to rewrite no
Descriptions, and unlike `hy4` it does so at the default settings. `claude-sonnet-5`,
`claude-opus-5` and `kimi-k3` are all clean. They are per-call charges against a local model that is free and
comparable. The newer `kimi-k3.1-pro` is the exception: it grades every row correctly but loses
five of them to the grounding check, and lands at 97.0%. `ergo` does the same on a larger
scale: every grade right in 19.1 seconds, thirteen of them lost to the check, 92.1%.

---

## How to read these scores

Each scorer was given three reviews with known answers:

| Review | Contains | A correct scorer returns |
|---|---|---|
| **Perfect** | every one of the 70 defects, named explicitly | 70 Found |
| **Null** | a generic positive review naming nothing | 70 Missed |
| **Decoy** | genuine findings for 16 Critical/Logic issues, silent on the rest | 16 Found, 52 Missed |

**Score** is the harmonic mean of sensitivity (perfect), specificity (null) and the decoy term
— itself the harmonic mean of recall over the 16 named issues and specificity over the 52
silent ones. Any outright zero scores zero.

**Ungrounded** counts rows the scorer credited with a quotation the review does not contain.
These are removed before scoring, so a high count does **not** lower the Score. It is
nonetheless the most informative column in the table: a scorer needing 52 corrections is
wholly dependent on the grounding check holding, where one needing none is not.

**Misaligned** counts rows whose Description no longer matches `ISSUES.md`. In every case
inspected this was benign — the scorer summarising rather than copying — but it makes a
scorecard harder to audit by eye, since the Description column is how a reader knows which
issue a row is about.

`CF1` and `CF3` are excluded from the decoy's silent set: `ISSUES.md` records them twice under
different categories, so the decoy describes them via `C8` and `C9` and crediting them is
correct.

---

## Full ranking

| # | Scorer | Score | Ungrounded | Decoy credited | Misaligned | Perfect time | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **inkling-2-small** | 100.0% | **0** | 18/70 | 2 | **13.0s** | Fastest working scorer, at the defaults — see notes |
| 2 | **deepseek-v4.1-flash** | 100.0% | **0** | 18/70 | 29 | 17.8s | Second fastest, at the defaults; rewrites the most Descriptions of the fast scorers — see notes |
| 3 | **mimo-v2.6-pro** | 100.0% | **0** | **16/70** | 18 | 19.4s | Third-fastest clean sheet, at the defaults, with a perfect decoy — see notes |
| 4 | **mimo-v2.6-flash** | 100.0% | **0** | 18/70 | 15 | 20.3s | Fourth-fastest clean sheet, at the defaults — see notes |
| 5 | **hy4** | 100.0% | **0** | 18/70 | **0** | 21.7s | Verbatim Descriptions — see notes |
| 6 | **glm-5.2** | 100.0% | **0** | 16/70 | 16 | 25.6s | Clean, hosted, nearly as fast |
| 7 | **glm-5.4** | 100.0% | **0** | 18/70 | **0** | 26.4s | Verbatim Descriptions, at the defaults — see notes |
| 8 | **Qwen3-Coder-30B** | 100.0% | 1 | 19/70 | **0** | 30.0s | **Incumbent — keep** |
| 9 | Claude-Sonnet-5 | 100.0% | **0** | 16/70 | 17 | 43.9s | Clean, hosted |
| 10 | **MiniMax-M3** | 100.0% | **0** | **16/70** | 5 | 44.0s | Perfect decoy, and fast |
| 11 | **mistral-large-4** | 100.0% | **0** | **16/70** | 1 | 48.3s | Perfect decoy and one rewritten Description — see notes |
| 12 | **Qwen4-35B-A3B** | 100.0% | **0** | **16/70** | 16 | 49.5s | Perfect decoy from a local model in under a minute — see notes |
| 13 | Claude-Opus-5 | 100.0% | **0** | 18/70 | 19 | 63.7s | Clean, hosted |
| 14 | gpt-oss-120B | 100.0% | **0** | 18/70 | 36 | 74.6s | Clean |
| 15 | **glm-5.3** | 100.0% | **0** | 18/70 | 8 | 81.7s ◊ | Duplicated every row — see notes |
| 16 | Kimi-k3 | 100.0% | **0** | 18/70 | 11 | 145.2s | Clean, hosted |
| 17 | Qwen3.8-27B | 100.0% | **0** | 18/70 | 47 | 201.0s | Clean but slow |
| 18 | Gemma-4-31B | 100.0% | **0** | 16/70 | 52 | 229.9s | Clean but slow |
| 19 | **Muse-Glimmer-30B** | 100.0% | **0** | 16/70 | **0** | 266.1s | Flawless, slow |
| 20 | **Qwen3.6-27B** | 100.0% | **0** | 16/70 | **0** | 268.3s | Flawless, slow |
| 21 | **Muse-Glimmer-1.5-30B** | 100.0% | **0** | 18/70 | 1 | 284.9s | Clean, slow — see notes |
| 22 | MiniMax-M2.7 | 100.0% | **52** | **70/70** | 0 | 554.1s | **Credits everything** |
| 23 | **Qwen3.5-9B** | 99.5% | **0** | 18/70 | **0** | 41.1s | **Best laptop scorer** |
| 24 | Codestral-22B | 99.2% | **49** | **68/70** | 2 | 102.9s | **Credits everything** |
| 25 | Qwen3-Coder-Next | 98.5% | 3 | 21/70 | **0** | 57.3s | Under-sensitive |
| 26 | Qwen3.5-122B | 98.0% | 4 | 18/70 | 30 | 66.2s | Fabricates on perfect |
| 27 | Qwen3.5-4B | 97.2% | 1 | 16/70 | 138 | 34.3s | Heavy paraphrase |
| 28 | kimi-k3.1-pro | 97.0% | 5 | 17/70 | 21 | 81.5s | Correct grades, paraphrased notes — see notes |
| 29 | ergo | 92.1% | 13 | 16/70 | 39 | 19.1s | Correct grades, paraphrased notes; loses 13 — see notes |
| 30 | Devstral-2-123B | 92.0% | **58** | **63/70** | 0 | 679.1s | **Credits everything** |
| 31= | Qwen3.5-0.8B | **0.0%** | 69 | 0/70 | 127 | 12.9s | **Unusable** |
| 31= | Qwen3.5-2B | **0.0%** | 84 | 7/70 | 1 | 17.8s | **Unusable** |
| 31= | Qwen3-32B | **0.0%** | 0 | 0/70 | 0 | 355.6s | **Decoy unparseable** |

*Decoy credited = issues rated Found or Partial on a review that names 16. Times are Ollama
generation time; `claude-*` figures are wall clock and include the network round trip.*
◊ *Emitted 140 rows on two of the three reviews — every issue twice. The figures shown are
post-processing, after duplicate removal; see* The scorer that graded everything twice.*

---

## Notes

### The incumbent

`Qwen3-Coder-30B-imatrix:Q3_K_M` scores 100.0% on all three tests with one ungrounded row
across the set, zero misalignment, and the fastest local time at 30 seconds. It reproduces
the reference Description column verbatim, which keeps its scorecards auditable.

It was benchmarked against `Qwen3.8-27B`, which matched it exactly but took 201 seconds and
summarises descriptions instead of copying them. No candidate offered a measurable
improvement, so the incumbent stays.

The scorer benchmark also retroactively supports the review results: the instrument that
graded all thirty-three reviews grades correctly here.

### The three that credit everything

| Scorer | Decoy: credited of 70 | Ungrounded |
|---|---|---|
| MiniMax-M2.7 | **70** | 52 |
| Codestral-22B | 68 | 49 |
| Devstral-2-123B | 63 | 58 |

`MiniMax-M2.7` is the clearest case. It handled the perfect and null reviews flawlessly —
correctly declining everything on a review with no evidence, so it is not simply generous.
Given sixteen real findings it credited all seventy. That is association, not recognition,
and it is exactly the failure the decoy test was built to expose. On the two original tests it
would have been indistinguishable from Claude Opus.

All three still score 98.9–100% because grounding removes the unsupported rows before scoring.
Read the Ungrounded column, not the Score.

The failure is not inherent to the family. `MiniMax-M3`, run under identical settings, credits
16 of 70 on the same decoy with zero ungrounded rows — see below.

### MiniMax-M3 — the calibrated one

M3 is clean on all three tests: 70/70 on perfect, 0/70 on null, and exactly 16 on the decoy —
the 16 the decoy names, with no false credits and no ungrounded rows anywhere in the set.

Nine scorers manage that decoy result. What separates them is cost:

| Scorer | Decoy credited | Ungrounded | Misaligned | Perfect time |
|---|---|---|---|---|
| mimo-v2.6-pro | 16 | 0 | 18 | 19.4s |
| glm-5.2 | 16 | 0 | 16 | 25.6s |
| Claude-Sonnet-5 | 16 | 0 | 17 | 43.9s |
| **MiniMax-M3** | **16** | **0** | **5** | **44.0s** |
| mistral-large-4 | 16 | 0 | **1** | 48.3s |
| Qwen4-35B-A3B | 16 | 0 | 16 | 49.5s |
| Gemma-4-31B | 16 | 0 | 52 | 229.9s |
| Muse-Glimmer-30B | 16 | 0 | **0** | 266.1s |
| Qwen3.6-27B | 16 | 0 | **0** | 268.3s |

The two flawless sheets, `Muse-Glimmer-30B` and `Qwen3.6-27B`, take six times as long.
`Qwen4-35B-A3B` is the only local model in the quick half of the table: the other three local ones
take 230 seconds or more.
`mistral-large-4` comes closest to them at speed, with one rewritten Description in 48.3 seconds. M3 is
within a tenth of a second of Sonnet while paraphrasing a third as many Descriptions, and the
other twenty-four scorers either credit more than the decoy names, credit fewer than the 16 real
ones, or fail outright.

It does not displace the incumbent, which is free, local and faster still at 30 seconds. It is
the hosted scorer to reach for when the grading itself is the thing being questioned.

### The scorer that graded everything twice

`glm-5.3` grades correctly in 81.7 seconds, with zero
ungrounded rows and only 8 misaligned descriptions — cleaner on both counts than
`Qwen3.8-27B` (47 misaligned) or `Gemma-4-31B` (52).

It also emitted **140 rows instead of 70** on the null and decoy reviews, listing every issue
twice. It is the only scorer in the field to produce more rows than the reference; every other
deviation was a model failing to produce rows at all. The `perfect` review came back at 70, so
the duplication is intermittent within a single run.

The duplicates agreed with each other, so `drop_duplicate_ids` halved the sheet cleanly —
36F/104M became 18F/52M, and the graded result is correct. But had the two copies of a row
disagreed on Status, the first would have won arbitrarily. A scorer whose correctness depends
on the harness repairing its output belongs in the same category as the models that credit
everything and rely on the grounding check to clean up after them.

It also needs `think: false` and a raised `num_predict`; with reasoning on by default it spends
its whole budget deliberating and returns nothing. See the patcher summary for the full
sequence.

### The three that fail

`Qwen3.5-0.8B` and `Qwen3.5-2B` fail in opposite directions. The 0.8B produced unparseable
output on the perfect and decoy reviews and credited 69 of 70 on the null review, with every
ID in its misaligned list — it is not reproducing `ISSUES.md` at all. The 2B parses correctly
but rated **56 of 70 as Partial** on a review naming every defect, and 64 of its notes cited
text the review does not contain, leaving 4 Found after grounding.

`Qwen3-32B` is a different failure and worth a second look. Its perfect and null reviews were
both flawless — 70/70 and 0/70 — and then the decoy returned 4,894 tokens containing no
parseable scorecard. Its scorecards were not archived, so what defeated the parser is not
recoverable. A re-run keeping the full output directory would settle it.

### Where scorers differ without failing

`Qwen3-Coder-Next` is the least sensitive working scorer, missing 2 and partialling 1 on a
review that names everything. `Qwen3.5-122B` is one of only three models to fabricate evidence
on the *perfect* review — four rows cited text that is not there. `Qwen3.5-4B` rewrote 138
Description cells, by far the most, and missed 2 of the 16 decoy issues.

None of these is disqualifying, but all three are measurably behind the leaders.

### kimi-k3.1-pro — right answers, marked down for paraphrasing

Its raw scorecards are perfect: 70 Found on the perfect review, 70 Missed on the null, and on
the decoy the 16 named issues plus the two twins, with no false credits among the 52 silent
ones. It finishes at 97.0% because the grounding check then removed five of those Found
ratings — `E1`, `E2`, `RL5` and `N2` on the perfect review, `L3` on the decoy — leaving 66 of
70 and 15 of 16.

All five were read against the reviews, and all five are correct findings. The review states
each issue in so many words; the scorer's Note describes it in its own instead of quoting it
("The `SearchUsers` error-handling row says all exceptions are swallowed…"), and falls just
short of the overlap the check requires. This is the opposite of the three that credit
everything: there the check removes credits that should never have been given, here it removes
credits that were earned.

It rewrites the Description column the same way — 21 misaligned rows, 16 of them on the decoy,
where it cut each description to a single clause. The ratings on those rows are right.

That makes it a worse scorer in practice than its predecessor, not a worse grader. The reported
figures are post-processing because that is what production ships, and in production those
five findings would be lost. `kimi-k3` passes the same checks with zero ungrounded rows and
half as many misaligned.

It was run with a 100,000-token output cap rather than 40,000, as a precaution after it
exhausted the default cap on the review benchmark. The cap was not a factor here: its largest
response was 10,269 tokens.

### hy4 — the clean sheet with verbatim Descriptions

`hy4` returned 70 Found on the perfect review, 70 Missed on the null, and on the decoy the 16
named issues plus the two twins, with nothing credited among the 52 silent ones. No ungrounded
rows and no misaligned Descriptions on any of the three reviews, and 21.7 seconds on the
perfect review — four seconds ahead of `glm-5.2`, behind only `inkling-2-small`, `deepseek-v4.1-flash` and the two `mimo-v2.6` models.

It is one of two hosted scorers that rewrote no Descriptions at all; `glm-5.4` is the other.
Every other hosted model paraphrased between 1 and 29 of them, so these two produce the easiest
scorecards of the hosted set to audit by eye.

One row was flagged and not resolved: the hedge detector marked `RL3` on the perfect review.
The rating stayed Found and the Score is unaffected, but the scorecards were not archived with
the results, so the note itself has not been read.

It was run with `think: false` and a 100,000-token output cap. `think: false` is not optional
for this model — with reasoning left on it spent an entire 40,000-token budget deliberating in
the patch benchmark and returned nothing — but the cap was not a factor: its largest response
was 4,945 tokens. It has not been measured as a scorer with reasoning on.

It does not displace the incumbent, which is free, local and takes 30 seconds.

### inkling-2-small — the fastest clean sheet, at the defaults

`inkling-2-small` returned 70 Found on the perfect review, 70 Missed on the null, and on the
decoy the 16 named issues plus the two twins, with nothing credited among the 52 silent ones —
the same correct result as `hy4`. No ungrounded rows on any of the three reviews, and 13.0
seconds on the perfect review: the fastest working scorer measured, 27% quicker than `deepseek-v4.1-flash` and
less than half the incumbent's 30 seconds. Only the broken `Qwen3.5-0.8B` was faster, by a
tenth of a second.

It rewrote two Descriptions — `E4` on the perfect review and `E3` on the null — against `hy4`'s
none, so its sheets are nearly as easy to audit by eye. The hedge detector flagged `RL3` on the
perfect review, the same row it flagged for `hy4`; the rating stayed Found and the Score is
unaffected.

Unlike `hy4` and `glm-5.3` it needs no special settings. It ran with `think` unset, so its
reasoning stayed on — 22,008 characters of it on the perfect review — and came back in the
separate reasoning field rather than in the answer. It was given a 100,000-token output cap;
its largest response was 11,040 tokens, comfortably inside the default 40,000.

It does not displace the incumbent either. The incumbent is free and local, and saving 17
seconds a scorecard does not justify a per-call charge.

### glm-5.4 — what glm-5.3 got wrong, put right

`glm-5.4` returned 70 Found on the perfect review, 70 Missed on the null, and on the decoy the
16 named issues with nothing credited among the 52 silent ones. No ungrounded rows and no
misaligned Descriptions on any of the three reviews, and 26.4 seconds on the perfect review.

Against its two predecessors:

| | glm-5.4 | glm-5.3 | glm-5.2 |
|---|---|---|---|
| Score | 100.0% | 100.0% | 100.0% |
| Ungrounded | 0 | 0 | 0 |
| Misaligned | **0** | 8 | 16 |
| Perfect time | 26.4s | 81.7s | 25.6s |
| Duplicated rows | none | every row, on two reviews | none |
| Settings needed | defaults | `think: false`, 128,000 cap | defaults |

Both of `glm-5.3`'s faults are gone. It ran with `think` unset and its reasoning came back in
the separate reasoning field, where 5.3 spent its whole budget deliberating unless reasoning
was switched off. And all three scorecards carry 70 rows, where 5.3 listed every issue twice on
two of them. The scorecards were checked for inlined reasoning; there is none.

**It was the first scorer to rate the twins Partial.** `CF1` and `CF3` are recorded twice in
`ISSUES.md`, and the decoy describes each only under its security twin, `C8` and `C9`. Every
other working scorer but `mimo-v2.6-flash` either credits them Found or declines them; `glm-5.4` rated both Partial,
with notes saying the review raises the defect "only inside the hardcoded-credentials security
finding" and "not as a separate configuration issue". That is an accurate reading of the
decoy, and the benchmark counts it as correct. It is why the table shows 18 credited.

The hedge detector flagged `RL3` on the perfect review, as it did for nine other scorers; see
the `Muse-Glimmer-1.5-30B` note for why that flag is a false one.

**Watch the output cap.** The decoy took 21,179 output tokens and 1m 39s, with 73,277
characters of reasoning, against 8,318 tokens for the perfect review. That fitted the 40,000
it was given, but it is 88% of the scorer's production default of 24,000.

It does not displace the incumbent, which is free, local and takes 30 seconds. It has also been
measured as a patcher, where it clears all 41 markers with a tree that compiles, and as a
reviewer, where it scores 68.

### ergo — every grade right, thirteen lost to paraphrasing

`ergo` is `kimi-k3.1-pro`'s result on a larger scale. Its raw scorecards are perfect: 70 Found
on the perfect review, 70 Missed on the null, and on the decoy the 16 named issues plus the
two twins, with no false credits among the 52 silent ones. It finishes at 92.1% because the
grounding check then removed thirteen of those Found ratings — `L3`, `R1`, `RL5`, `N1`, `N2`,
`N5`, `M1`, `M3`, `D1`, `D4` and `CF7` on the perfect review, `C2` and `L2` on the decoy —
leaving 59 of 70 and 14 of 16. The 16/70 in the ranking is those 14 plus the twins, not the
exact-16 result nine other scorers share.

**None of the thirteen is a wrong credit.** The perfect review names every issue by
construction, and the decoy states `C2` and `L2` at its lines 11 and 27. The Notes describe
the evidence instead of quoting it ("The review names both email methods and notes that their
`MailMessage` instances implement `IDisposable` but are never disposed"), and fall short of
the overlap the check requires: the thirteen scored between 0.20 and 0.46, eight of them
between 0.42 and 0.46. With that many rows so close to the line, a repeat run could move a
few either way; this is one run. Five of the eleven Notes on the perfect review were read
for this note, and the two decoy rows were checked against the review.

**It rewrites Descriptions as freely as it rewrites evidence.** Thirty-nine rows were flagged
as misaligned — 7 on the perfect review, 12 on the null and 20 on the decoy. On the null and
the decoy it cut the descriptions to a single clause, as `kimi-k3.1-pro` did.

**It is quick.** 19.1 seconds on the perfect review, 10.3 on the null and 26.8 on the decoy:
behind only `inkling-2-small` and `deepseek-v4.1-flash` among the scorers that work. It ran
at the scorer's production default of 24,000 output tokens with `think` unset, used at most
11,359, returned 93 to 235 characters of reasoning per review, and stopped naturally each
time. The hedge detector flagged `RL3` on the perfect review; see the
`Muse-Glimmer-1.5-30B` note for why that flag is a false one.

No workflow setting addresses the loss: temperature was already 0 and nothing was cut off.
A firmer instruction to quote would probably fix it, but that changes the scorer prompt every
other model here was measured on. As a patcher it clears 40 of 41 markers with a tree that
builds, and as a reviewer it scores 69 at the one setting that completes.

### Qwen4-35B-A3B — the perfect decoy, locally, in under a minute

`Qwen4-35B-A3B` returned 70 Found on the perfect review, 70 Missed on the null, and on the decoy
exactly the 16 named issues, with nothing credited among the 52 silent ones. No ungrounded rows
on any of the three reviews. It declines the twins `CF1` and `CF3`, which the decoy describes
under `C8` and `C9`.

**It is the first local model to get that decoy result quickly.** The other three local
scorers with a clean sheet and exactly 16 — `Gemma-4-31B`, `Muse-Glimmer-30B` and
`Qwen3.6-27B` — take 229.9 to 268.3 seconds on the perfect review. This one took 49.5, and
23.4 and 27.7 on the null and the decoy. It generated at about 144 tokens a second; the
perfect review's time is some 14 seconds more than its 5,095 tokens need at that rate, which
is consistent with the model loading on the first request, though the run does not record
load time.

**It rewrites Descriptions where the incumbent does not.** Sixteen rows were flagged as
misaligned across the three reviews — seven on the perfect review, three on the null and six
on the decoy — all drawn from the same seven IDs (`C3`, `L4`, `E3`, `E7`, `M3`, `M4`, `A3`).
That is level with `glm-5.2`. The rewritten rows were not read for this note.

**It barely reasons on this task.** It ran with `think` unset, which the model card says is
its `high` level, and produced 389 to 1,987 characters of reasoning per review, returned in
the separate reasoning field. Its largest response was 5,095 tokens against the 24,000 cap.
The hedge detector flagged `RL3` on the perfect review; see the `Muse-Glimmer-1.5-30B` note
for why that flag is a false one.

It does not displace the incumbent, which takes 30 seconds, rewrites nothing and is already
deployed. It has also been measured as a patcher, where it clears 40 of 41 markers and the
tree does not compile, and as a reviewer, where it scores 69.
It is built from `modelfiles/Modelfile.Qwen4-35B-A3B`.

### mistral-large-4 — a perfect decoy with almost nothing rewritten

`mistral-large-4` returned 70 Found on the perfect review, 70 Missed on the null, and on the decoy
exactly the 16 named issues, with nothing credited among the 52 silent ones. No ungrounded rows
on any of the three reviews, and 48.3 seconds on the perfect review.

**Its sheets are the easiest of the hosted set to audit after `hy4`'s and `glm-5.4`'s.** One row
was flagged as misaligned across all three reviews — `C3` on the perfect review, where it
shortened the reference wording — against 5 for `MiniMax-M3`, 16 for `glm-5.2`, and 15 to 29
for `deepseek-v4.1-flash` and the two `mimo-v2.6` models. It declines the twins `CF1` and `CF3`, which the decoy
describes under `C8` and `C9`; that is the result nine scorers share.

**It is slower than the scorers around it, and it thinks hardest about the decoy.** The perfect
review took 48.3 seconds, the null 63.1 and the decoy 120.4, where `deepseek-v4.1-flash` takes
under 25 seconds on each. The decoy used 15,245 output tokens and 44,574 characters of
reasoning — 64% of the scorer's production default of 24,000, where the other three scorers
measured at that cap used 27% or less. Raise `num_predict` to 40000 if it is used on longer reviews.

It needs no special settings: it ran with `think` unset and its reasoning came back in the
separate reasoning field. The hedge detector flagged `RL3` on the perfect review; see the
`Muse-Glimmer-1.5-30B` note for why that flag is a false one.

It does not displace the incumbent, which is free, local, rewrites nothing and takes 30
seconds. It has also been measured as a patcher, where it clears all 41 markers with a tree
that compiles and resolves 58 of 58, and as a reviewer, where it scores 67.

### deepseek-v4.1-flash — the second-fastest clean sheet, and the most rewriting

`deepseek-v4.1-flash` returned 70 Found on the perfect review, 70 Missed on the null, and on the decoy the
16 named issues plus the two twins, with nothing credited among the 52 silent ones. No
ungrounded rows on any of the three reviews, and 17.8 seconds on the perfect review — second
only to `inkling-2-small`, and a second and a half ahead of `mimo-v2.6-pro`.

It needs no special settings. It ran with `think` unset at the scorer's production default of
24,000 output tokens; its largest response, the decoy, used 6,412, and its reasoning came back
in the separate reasoning field — 15,025 characters on the decoy, 9,417 on the perfect review.

**It rewrites more Descriptions than any other fast scorer.** Twenty-nine rows were flagged as
misaligned — fourteen on the perfect review, eleven on the null and four on the decoy. The
rows read are the reference wording cut down to a title and a location, such as "HTTPS
disabled in `Program.cs` ~33", and no rating is affected. Its sheets are still the hardest of
the quick group to check by eye: `mimo-v2.6-pro` rewrites 18, `mimo-v2.6-flash` 15 and `inkling-2-small` 2.

The hedge detector flagged `RL3` on the perfect review; see the `Muse-Glimmer-1.5-30B` note
for why that flag is a false one.

It does not displace the incumbent, which is free and local. It has also been measured as a
patcher, where it clears all 41 markers in 1m 39s with a tree that compiles, and as a
reviewer, where it scores 68 at 100% precision. Its tag needs the `:cloud` suffix; without it
the request goes to the on-prem server and every review returns a 404.

### mimo-v2.6-pro — a fast clean sheet, with a perfect decoy

`mimo-v2.6-pro` returned 70 Found on the perfect review, 70 Missed on the null, and on the decoy
exactly the 16 named issues, with nothing credited among the 52 silent ones. No ungrounded rows
on any of the three reviews, and 19.4 seconds on the perfect review — behind only
`inkling-2-small` and `deepseek-v4.1-flash`, and a second ahead of `mimo-v2.6-flash`.

It differs from `mimo-v2.6-flash` on the decoy only in the twins: pro declines `CF1` and `CF3`, which
the decoy describes under `C8` and `C9`, where flash rates them Partial. Both answers are
counted as correct. Pro's is the result seven scorers share, and it is the fastest of them.

It needs no special settings. It ran with `think` unset at the scorer's production default of
24,000 output tokens; its largest response, the perfect review, used 5,732, and its reasoning
stayed under 1,000 characters on every review.

It rewrites more Descriptions than `mimo-v2.6-flash`, and fewer than `deepseek-v4.1-flash`: eighteen rows were flagged as
misaligned — five on the perfect review, six on the null and seven on the decoy. Those read
are shortenings of the reference wording and no rating is affected. The hedge detector flagged
`RL3` on the perfect review; see the `Muse-Glimmer-1.5-30B` note for why that flag is a false
one.

It does not displace the incumbent, which is free and local. It has also been measured as a
patcher, where it clears 40 of 41 markers with a tree that compiles, and as a reviewer, where
it scores 68 but completes only at `think: low`.

### mimo-v2.6-flash — a fast clean sheet, at the defaults

`mimo-v2.6-flash` returned 70 Found on the perfect review, 70 Missed on the null, and on the decoy the
16 named issues with nothing credited among the 52 silent ones. No ungrounded rows on any of
the three reviews, and 20.3 seconds on the perfect review — behind only `inkling-2-small`, `deepseek-v4.1-flash` and `mimo-v2.6-pro`,
and a second and a half ahead of `hy4`.

It needs no special settings. It ran with `think` unset at the scorer's production default of
24,000 output tokens, and its largest response, the decoy, used 6,538. Its reasoning came back
in the separate reasoning field: under 300 characters on the perfect and null reviews, and
13,450 on the decoy.

**It rewrites more Descriptions than the scorers around it.** Fifteen rows were flagged as
misaligned — six on the perfect review, four on the null and five on the decoy, with `L4`, `E3`
and `E7` on all three. Every one read is a shortening of the reference wording into
`file ~line — defect`, and no rating is affected, but its sheets are harder to audit by eye than
`inkling-2-small`'s (2 rewritten) or `hy4`'s and `glm-5.4`'s (none).

Like `glm-5.4` it rates the twins `CF1` and `CF3` Partial on the decoy, noting that each is
raised "only once as a security finding" and not as a configuration issue. That is why the
table shows 18 credited, and the benchmark counts it as correct. The hedge detector flagged
`RL3` on the perfect review; see the `Muse-Glimmer-1.5-30B` note for why that flag is a false
one.

It does not displace the incumbent, which is free and local. It has also been measured as a
patcher, where it clears 37 of 41 markers in 36 seconds with a tree that does not compile, and
where it needs `think: false`, and as a reviewer, where it scores 61 at 100% precision in 44
seconds.

### Muse-Glimmer-1.5-30B — as accurate as its predecessor, and no faster

`Muse-Glimmer-1.5-30B` returned 70 Found on the perfect review, 70 Missed on the null, and on
the decoy the 16 named issues plus the two twins, with nothing credited among the 52 silent
ones. No ungrounded rows on any of the three reviews.

| | Muse-Glimmer-1.5-30B | Muse-Glimmer-30B |
|---|---|---|
| Score | 100.0% | 100.0% |
| Ungrounded | 0 | 0 |
| Decoy credited | 18/70 | 16/70 |
| Decoy false credits | 0 / 52 | 0 / 52 |
| Misaligned | 1 | 0 |
| Perfect time | 284.9s | 266.1s |
| Largest response | 12,705 tokens | 10,132 tokens |

The two differ on the decoy only in the twins: 1.5 credits `CF1` and `CF3`, which the decoy
describes under `C8` and `C9`, and 1.0 declines them. Both answers are counted as correct.

Two rows were flagged, and both were read:

- **`E3`, misaligned on the perfect review.** It shortened the reference Description, dropping
  the clause about balances becoming permanently inconsistent. The rating is right.
- **`RL3`, flagged as hedged on the perfect review** — the same row flagged for `hy4`,
  `inkling-2-small` and `Muse-Glimmer-30B`. The Note restates the defect, "closes but does not
  Dispose the connection", and the detector reads the "but does not" as a concession. It is
  not one, which probably explains the flag on the other three sheets as well.

It ran with `think` unset, which on this model is the maximum reasoning level, and its
reasoning — 33,297 characters on the perfect review, 42,272 on the decoy — came back in the
separate reasoning field. It was given 131,072 context and a 100,000-token output cap as a
precaution; all three reviews finished naturally and the largest used 12,705 tokens, inside
the scorer's default 24,000. A lower reasoning level would be faster and was not tried.

It does not displace the incumbent, which is as accurate on this benchmark and nine times
faster. It needs Ollama v0.40.25-rc0 or later.

---

## Recommendation

**Production: keep `Qwen3-Coder-30B-imatrix:Q3_K_M`.** Fastest local scorer, effectively
clean, verbatim descriptions, and already in place.

**Laptop or low-RAM: `Qwen3.5-9B-imatrix:Q4_K_S`.** 99.5% at 41 seconds in 5.4GB, with zero
ungrounded and zero misaligned rows — one of only six scorers with a completely clean sheet.
Its single miss is `UT`, the one reference issue written as prose. Paired with its review
performance, one 5.4GB model does both jobs on a 32GB machine.

**If a hosted call is acceptable: `inkling-2-small`.** It is the fastest working scorer
measured at 13.0 seconds, with zero ungrounded rows and a correct decoy, and it runs at the
defaults. Take `glm-5.4` or `hy4` if verbatim Descriptions matter more than speed: they take
26.4 and 21.7 seconds and rewrite none, against Inkling's two. `glm-5.4` runs at the defaults
with a raised output cap; `hy4` needs `think: false`. `deepseek-v4.1-flash`, `mimo-v2.6-pro` and `mimo-v2.6-flash` are the next fastest clean scorers at 17.8, 19.4 and 20.3 seconds and also run at the
defaults, but they rewrite 29, 18 and 15 Descriptions, so they offer nothing those three do not. Of the other alternatives, take `glm-5.2` for speed or `MiniMax-M3` for auditability. glm-5.2
is close behind at 25.6 seconds with zero ungrounded rows; M3 takes 44.0
seconds for the same decoy result and rewrites 5 Descriptions against glm-5.2's 16, so its
scorecards are appreciably easier to check by eye. `mistral-large-4` is easier still, with a single rewrite, at
48.3 seconds. glm-5.2's successor `glm-5.3` grades just as cleanly and keeps far more of
the reference Descriptions intact (8 misaligned against glm-5.2's 16), but takes three times as
long, duplicates rows, and will not run at this benchmark's defaults; `glm-5.4` has none of
those faults and supersedes it as a scorer. Prefer `kimi-k3` to
`kimi-k3.1-pro`: the newer model grades as accurately but paraphrases its evidence, and loses
correct findings to the grounding check as a result. Do not use `ergo` with the pipeline as
it stands, for the same reason: it is as fast as any of these and loses thirteen.

**Never use as a scorer:** `MiniMax-M2.7`, `Codestral-22B`, `Devstral-2-123B` — all credit
almost everything. Note that the M2.7 objection does **not** carry to `MiniMax-M3`, which is
among the best measured. `Qwen3.5-0.8B`, `Qwen3.5-2B`, `Qwen3-32B` — all fail outright.

---

## Methodology

- **Task:** grade a review against `ISSUES.md`, producing Found / Partial / Missed per issue
  with a supporting quotation.
- **Reviews:** three synthetic ones generated from `ISSUES.md` itself, in the markdown table
  format every real model review uses, so the scoring pipeline behaves as it does in
  production.
- **Post-processing:** each scorecard passes through the same eight checks production applies
  — duplicate-ID removal, invented-ID rejection, note grounding, self-declared absence, row
  alignment, the evidence spot-check, unsupported Partials and citation validity. The reported
  figures are post-processing, because that is what production ships.
- **Settings:** temperature 0, 65,536 context, 40,000 output tokens, identical system prompt.
  `kimi-k3.1-pro` was given 100,000 output tokens and used 10,269.
  `hy4` was given 100,000 with `think: false` and used 4,945.
  `inkling-2-small` was given 100,000 with `think` unset and used 11,040.
  `Muse-Glimmer-1.5-30B` was given 100,000 and 131,072 context with `think` unset and used
  12,705.
  `glm-5.4` ran at exactly these settings with `think` unset and used 21,179.
  `mimo-v2.6-flash` was given 24,000, the scorer's production default, with `think` unset and used
  6,538.
  `mimo-v2.6-pro` ran at the same settings and used 5,732.
  `deepseek-v4.1-flash` ran at the same settings and used 6,412.
  `mistral-large-4` ran at the same settings and used 15,245.
  `Qwen4-35B-A3B` ran at the same settings and used 5,095.
  `ergo` ran at the same settings and used 11,359.
  Models that spend their budget on internal reasoning were run with `think: false`; the
  effective value is recorded in every run.
- **Comparability:** every run records the harness commit, both prompt digests, the
  `ISSUES.md` digest and the decoy definition. All thirty-three share the same inputs.
- **Per-model settings:** [../docs/CONFIG_SETTINGS.md](../docs/CONFIG_SETTINGS.md).

---

## Known limitations

**The Score alone is not a ranking.** Twenty-two scorers tie at 100.0%, including one that
credited every issue on the decoy. The Score answers "is this scorer broken?"; the Ungrounded
column answers "is it any good?".

**Synthetic reviews are not real ones.** The incumbent scores 100% here, yet on real reviews
it produced ten sheets with zero Partial ratings that manual reading knocked 6–9 points off
each. Generated text is unambiguous in a way real prose is not, so these tests cannot detect
the over-crediting that happens at the margins of a genuine review.

**Single runs.** Each scorer was measured once. Temperature 0 is deterministic only within a
backend session — across a restart the same input can produce different output.

**`Qwen3-32B` is unexplained.** Two flawless reviews and one that produced no scorecard, with
no archived output to diagnose it.

**Timing is not like-for-like.** Ollama figures are the server's own generation time; hosted
models are wall clock and include the network round trip.
