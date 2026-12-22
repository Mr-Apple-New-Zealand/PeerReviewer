# AI Code Review Benchmark — Results Summary

Thirty-three models were asked to review the same deliberately-flawed C# application
(`SampleBankingApp/`) and their reviews were scored against 70 known, seeded defects
recorded in `ISSUES.md`. Every model received an identical prompt, an identical system
prompt, and identical sampler settings. Full per-model settings are in
[docs/CONFIG_SETTINGS.md](../docs/CONFIG_SETTINGS.md); the Ollama build definitions are in
[modelfiles/](../modelfiles/).

---

## Executive Summary

**One model returned a clean 70 of 70: `hy4`.** Every issue credited, all 40 checkable findings
verified, all 375 source citations valid, no mis-credited rows, no grounding downgrades. It is
the only full-marks sheet in the field that survives every integrity check untouched, and it
took 1m 56s on 18,139 output tokens. It must be run with `think: false`; at the defaults it
returns nothing.

**`inkling-2-small` is one row behind, at 69, in 59 seconds** — the fastest of the leaders, on
431 citations, all valid. It was first reported as 70. The row it lost is `R3`: the review says
`GenerateJwtToken` is untested, never that it is too long, which is the same mis-credit that
cost `hy4`'s first run.

**Sixteen models found essentially everything: `hy4` at 70, `inkling-2-small`,
`Muse-Glimmer-1.5-30B`, `Qwen4-35B-A3B` and `ergo` at 69, `kimi-k3.1-pro`, `glm-5.4`, `MiniMax-M3`, `glm-5.2`, `glm-5.3`, `mimo-v2.6-pro` and `deepseek-v4.1-flash` at
68, then `claude-opus-5`, `claude-sonnet-5`, `kimi-k3` and `mistral-large-4` at 67.** The fifteen behind the leader are
separated by nothing meaningful — a row or two each. Fourteen of the sixteen are hosted services; the
other two are local models.

**Most scores here are lower than first reported.** Ten spot-check rows were crediting findings
the reviews never made, because the method or constant they look for is routinely named for
other reasons. The rules were corrected on 2026-12-20 and every archived review re-checked: 32
credited rows were removed across 22 models, `MiniMax-M3` went from a clean 70 to 68, and only
`hy4` kept full marks. See *The spot-check corrections* under Methodology.

**`Muse-Glimmer-1.5-30B` is the first local model to review as well as the hosted ones.** It
scored 69 adjusted at 98% precision on 40 checkable findings, with 284 citations all valid —
six points and thirteen points of precision above its predecessor, and five points above
every other local model measured at the time. The price is time: 12m 28s, the slowest of
the sixteen leaders by five minutes, and it needs a pre-release Ollama build to run at all.

**`Qwen4-35B-A3B` is the second local model at 69, and it gets there in 2m 1s.** 70 credited, less
`R3`, at 98% precision with all 358 citations valid, at the default settings. That is the
same score as `Muse-Glimmer-1.5-30B` in a sixth of the time. Its patch, though, does not build.

**`ergo` reaches 69 as well, at the one setting that lets it finish.** 70 credited, less `R3`, at
98% precision with all 408 citations valid. It needed `think: low` and its maximum output of
131,072 tokens, and used 114,717 of them; at any smaller budget tried it returned nothing or a
fragment.

**The headline result is that Claude Sonnet 5 matched Claude Opus 5.** Both scored 67
adjusted; Sonnet used fewer output tokens (19,751 vs 23,932) and finished in 2m53s against
4m20s. At roughly 40% of Opus's price this is the clear value choice for hosted review, and
there is no evidence in this benchmark for paying the Opus premium on this task.

**`deepseek-v4.1-flash` scores 68 without losing a row.** Every one of its 38 checkable findings verified
and all 200 citations are valid, at the default settings, in 74 seconds. It is the only
model above 62 besides `hy4` with no mis-credited row.

**`mimo-v2.6-flash` is the fastest review measured, at 44 seconds, and its 61 is a floor.** Every one of
its 36 checkable findings verified, but the scorer could not ground five findings the review
plainly makes, and on an earlier attempt it lost thirteen. Read against the review, the
figure is about 66. It was run with `think: false`.

**`Qwen3.8-27B` is still the local model with nothing to take back.** It scored 62, below
`Muse-Glimmer-1.5-30B` and `Qwen4-35B-A3B` at 69, `Qwen3.5-122B` at 64 and `Muse-Glimmer-30B` at 63, and level with
`Qwen3.6-27B`. It is one of only four models in the entire fleet, with `hy4`, `deepseek-v4.1-flash` and `mimo-v2.6-flash`, to achieve **100%
precision on a full-size sample**: every one of the 38 findings we could independently verify
was genuinely supported by its review. `Qwen3.6-27B` was credited with all 70 and lost eight of
them to the checks. It also finishes a review without a pre-release Ollama build, which
`Muse-Glimmer-1.5-30B` cannot.

**For a 32GB corporate laptop, run `Qwen3.5-9B`.** It scored 39 — well short of the leaders —
at 92% precision on 24 checkable findings, it needs about 14GB with a 64k context, and it
completes a full review in **42 seconds**. If more RAM is genuinely free, `Muse-Glimmer-30B`
adds more than half as many findings again (63) for around 20GB, though at 85% precision you
should expect to verify its claims.

**Size does not predict quality.** `Devstral-2-123B` (75GB) scored 31 — less than
`Qwen3.5-4B` (3GB) at 53. `MiniMax-M2.7` (99GB) scored 57, below a 27B model. Three of the
four bottom-ranked models are among the largest tested. Architecture, training and output
discipline mattered far more than parameter count.

---

## How to read these scores

**Adjusted Found** is the headline number: issues the model was credited with finding, minus
those where an automated check proved the review never mentioned the subject. It runs 0–70.

**Precision** is the share of *independently checkable* findings that survived verification,
with the sample size in brackets. `100% (38)` is much stronger evidence than `100% (13)` —
the second is measured on a third as many rows. A model can score well on Adjusted Found
while having low precision, and that combination means the score is inflated.

The scorer is itself a model (`Qwen3-Coder-30B` at temperature 0) and it has a consistent
bias: it rarely records a clean "Missed", preferring to credit the nearest plausible sentence.
Eight automated checks were built to catch this, but they cannot detect a quotation that is
genuine yet attached to the wrong issue. **Where a sheet shows zero Partial ratings, treat
Adjusted Found as an upper bound.** Manual inspection of several such sheets found a further
6–9 points of over-crediting each; those cases are called out in the notes below.

---

## Full ranking

| # | Model | Adjusted | Raw F/P/M | Precision | Fabricated cites | Notes |
|---|---|---|---|---|---|---|
| 1 | **hy4** | **70** | 70/0/0 | **100% (40)** | 0 / 375 | Clean sweep; needs `think: false` — see notes |
| 2= | **inkling-2-small** | **69** | 70/0/0 | 98% (40) | 0 / 431 | Fastest leader, at 59s — see notes |
| 2= | **Muse-Glimmer-1.5-30B** | **69** | 70/0/0 | 98% (40) | 0 / 284 | Level with `Qwen4-35B-A3B` as best local; slowest leader at 12m 28s — see notes |
| 2= | **Qwen4-35B-A3B** | **69** | 70/0/0 | 98% (40) | 0 / 358 | Local; 2m 1s at the defaults, the fastest local leader — see notes |
| 2= | **ergo** | **69** | 70/0/0 | 98% (40) | 0 / 408 | Completes only at `think: low` with 131,072 output tokens — see notes |
| 6= | **deepseek-v4.1-flash** | **68** | 68/0/2 | **100% (38)** | 0 / 200 | No mis-credited rows; at the defaults in 74s — see notes |
| 6= | **kimi-k3.1-pro** | **68** | 69/1/0 | 97% (39) | 0 / 399 | Needs a 100,000-token output cap — see notes |
| 6= | **glm-5.4** | **68** | 69/0/1 | 97% (39) | 0 / 194 | One row (`M1`) removed — see notes |
| 6= | **MiniMax-M3** | **68** | 70/0/0 | 95% (40) | 0 / 214 | Two rows (`R3`, `M1`) removed — see notes |
| 6= | **glm-5.2** | **68** | 70/0/0 | 95% (40) | 0 / 154 | Cloud-hosted; 47s, the fastest of the leaders |
| 6= | **glm-5.3** | **68** | 70/0/0 | 95% (40) | 0 / 66 | Reasoning inlined in the review; reads as 67 — see notes |
| 6= | **mimo-v2.6-pro** | **68** | 70/0/0 | 95% (40) | 0 / 250 | Completes only at `think: low`; two rows (`R3`, `M1`) removed — see notes |
| 13= | **claude-opus-5** | **67** | 69/0/1 | 95% (39) | 0 / 374 | Two rows (`R3`, `M1`) removed |
| 13= | **claude-sonnet-5** | **67** | 70/0/0 | 92% (40) | 0 / 201 | Matches Opus at lower cost |
| 13= | **kimi-k3** | **67** | 70/0/0 | 92% (40) | 0 / 312 | Cloud-hosted |
| 13= | **mistral-large-4** | **67** | 69/0/1 | 95% (39) | 0 / 292 | Two rows (`N4`, `M1`) removed; at the defaults in 3m 6s — see notes |
| 17 | Qwen3.5-122B | 64 | 69/0/1 | 87% (39) | 0 / 141 | Reading found further over-credits |
| 18 | Muse-Glimmer-30B | 63 | 69/0/1 | 85% (39) | 0 / 110 | Strong for its RAM footprint |
| 19= | **Qwen3.8-27B** | 62 | 62/0/8 | **100% (38)** | 0 / 220 | **Only local model with a clean sheet — see notes** |
| 19= | Qwen3.6-27B | 62 | 70/0/0 | 80% (40) | 0 / 72 | Eight credited rows removed; reading found more |
| 21 | mimo-v2.6-flash | 61 | 61/0/9 | **100% (36)** | 0 / 250 | Fastest review, at 44s; five genuine findings lost to grounding — see notes |
| 22= | MiniMax-M2.7 | 57 | 58/7/5 | 97% (32) | 0 / 176 | 99GB for a mid-table result |
| 22= | gpt-oss-120B | 57 | 62/0/8 | 86% (35) | 1 / 55 | |
| 22= | Qwen3-Coder-Next | 57 | 63/0/7 | 83% (35) | 0 / 126 | Reading found further over-credits |
| 25 | Gemma-4-31B | 54 | 55/3/12 | 97% (33) | 0 / 87 | Honest scoring, few false claims |
| 26 | Qwen3.5-4B | 53 | 60/9/1 | 80% (35) | 0 / 285 | Remarkable for 3GB |
| 27 | **Qwen3.5-9B** | 39 | 41/28/1 | 92% (24) | 1 / 97 | **Best laptop model — see notes** |
| 28 | Qwen3-Coder-30B | 33 | 36/27/7 | 82% (17) | 0 / 1039 | Truncated; 90% of rows were test filler |
| 29 | Devstral-2-123B | 31 | 32/28/10 | 94% (18) | 0 / 63 | 75GB, shallowest review of any model |
| 30 | Qwen3-32B | 24 | 29/11/30 | 72% (18) | 0 / 44 | 2 rows scored against the wrong issue |
| 31 | Qwen3.5-2B | 22 | 22/36/12 | 100% (13) | 0 / 143 | Thin but honest |
| 32 | Codestral-22B | 20 | 23/46/1 | 79% (14) | 0 / 79 | Under-credited on reading |
| 33 | Qwen3.5-0.8B | 18 | 21/10/39 | 73% (11) | **4 / 902** | Hit token limit at 14m41s |

*Fabricated cites = review references to source lines that do not exist in the file.*

---

## Model notes

### MiniMax-M3 — 70 credited, 68 after the corrections

70 Found, 0 Partial, 0 Missed, less two spot-check mis-credits: 68 adjusted, 38 of 40 checkable
findings verified, 0 grounding downgrades, 0 self-declared absences, 0 misaligned rows and 0 of
214 citations pointing past the end of a file.

**Until 2026-12-20 this was reported as a clean 70.** Two rows went when the spot-check rules
were corrected:

- **`M1`**, the fee rate and daily limit held as source constants. The review mentions neither
  constant anywhere. The scorer credited the row on the `0.05m` deposit interest rate, and the
  old check passed it on a source citation, not on anything the review said.
- **`R3`**, the overly long `GenerateJwtToken`. The review names the method once, in a test
  suggestion about the `exp` claim, and never says it does too much.

Nine sheets were credited with 70 raw. Only `hy4`'s keeps all 70 on the checks — see its note.

It is also efficient about it. 12,497 output tokens against a 40,000 ceiling, 35% context
utilisation, `done_reason: stop`, and 1m 55s end to end — under half of `claude-opus-5`'s 4m
20s for one more issue. Its reasoning came back in the separate reasoning field (22,382
characters of it, against 29,504 characters of answer), so unlike `glm-5.3` nothing downstream
graded its working-out as review text.

The usual caveat on a zero-Partial sheet applies: the scorer recorded no Partials at all, so 68
is an upper bound and manual reading could still find over-credits at the margins.

The jump from `MiniMax-M2.7` is the largest generational gain measured here — 57 to 68 as a
reviewer. Precision is 95% on 40 rows, against 97% on 32.

### hy4 — the clean 70

70 Found, 0 Partial, 0 Missed, and the automated checks take nothing back: 40 of 40 checkable
findings verified, 0 grounding downgrades, 0 misaligned rows and 0 of 375 citations past the end
of a file. It finished naturally on 18,139 output tokens in 1m 56s — a second behind
`MiniMax-M3`, on 45% more output.

The sheet was read as well as checked, because an earlier run did not survive reading. The row
that failed then holds now: for `R3`, the overly long `GenerateJwtToken`, the review says the
method "carries secret loading, key creation, claim construction, token creation, and
serialization responsibilities" and proposes splitting it into three helpers — the seeded
defect, stated outright. `N3` is likewise direct: the review quotes
`int.Parse(_config["Email:SmtpPort"] ?? "25")` and separately flags the hardcoded fallback
port. Only the rows that looked doubtful were read, so the usual caveat on a zero-Partial
sheet still applies: 70 is an upper bound.

One row is arguable and was left as Found. For `D5` the review says `BuildHtmlTemplate` "is
called by `SendWelcomeEmailHtml` line 88. No change required", and on the next row that
`SendWelcomeEmailHtml` has no caller. Both facts that make the method dead transitively are
there; the conclusion is not drawn.

**The earlier run is worth knowing about.** It went out at temperature 0.3 — the workflow's
default when the field is left blank — and also scored 70/0/0, on 14,276 tokens in 1m 18s. That
review never said `GenerateJwtToken` was too long; `R3` was credited because the method name
appeared elsewhere, and the sheet read as 69. So the two runs differ by one genuine finding,
and by a third in length. The figures here are from the run at 0.

It was run with `think: false` and a 100,000-token output cap. With reasoning left on it spent
an entire 40,000-token budget deliberating in the patch benchmark and returned nothing, so the
review was not attempted at the defaults. With reasoning off, 18,139 tokens would have fitted
the default cap.

### inkling-2-small — the fastest leader, at 69

70 Found, 0 Partial, 0 Missed, less one spot-check mis-credit: 69 adjusted, 39 of 40 checkable
findings verified, 0 grounding downgrades, 0 misaligned rows and 0 of 431 citations past the
end of a file — the most citations of any leader. It finished naturally in **59 seconds**, half
the time of `MiniMax-M3` and `hy4`, and ran at the benchmark's own settings: temperature 0,
`think` unset and the default 40,000-token cap. Its reasoning, 74,864 characters of it, came
back in the separate reasoning field, and the review was checked for inlined drafting of the
`glm-5.3` kind; there is none.

The row removed, and the others that were read:

- **`R3`, credited Found, is removed by the corrected check** — the overly long
  `GenerateJwtToken`. The review mentions the method once, to say it is *untested*; it never
  says the method is too long or should be split. It is the same mis-credit that cost `hy4`'s
  first run. Until 2026-12-20 the check passed it and the sheet was reported as 70.
- **`N7`, credited Found** — no null check on the request body. The review flags a missing null
  check on a controller input, but it is `SearchUsers`' `query` string, not the `UpdateUser`
  request body the defect is about. That is closer to Partial; held strictly, the sheet reads
  as 68.
- **`R2` and `N3` hold.** `R2` is credited on a note about a trailing separator, but the review
  separately says "String concatenation inside a loop in `JoinWithSeparator` — O(n²)", which is
  the seeded defect; `N3`'s inline `"25"` fallback port is flagged on its own row.

**Watch the output cap.** It used 36,678 of its 40,000 output tokens — 92%, the closest any
leader came to the ceiling without hitting it. A slightly longer answer would have been cut off,
and a truncated review reads as a finished one. Raise `num_predict` before relying on it.

### The seven at 68 and the four at 67

`kimi-k3.1-pro` and `glm-5.4` lose one row, `M1`, from a raw 69. `MiniMax-M3`, `glm-5.2`,
`glm-5.3` and `mimo-v2.6-pro` lose two from a raw 70, one of them `R3`. `claude-opus-5` loses `R3` and `M1` from a
raw 69, and `claude-sonnet-5` and `kimi-k3` lose three from a raw 70: `R3`, `M1` and one other.
None of the nine has a misaligned row or a citation past the end of a file. The difference
between 68 and 67 is noise.

`deepseek-v4.1-flash` is the seventh at 68 and the only one that lost nothing: it was credited with 68 and
the spot-check removed no row. Unlike most of the group it raises `M1` in terms — see its
note.

`mistral-large-4` is the fourth at 67. It loses `R3` to the grounding check and `N4` and `M1` to the
spot-check, from a raw 70; all three are genuine misses — see its note.

**`R3` is the row that thins the field.** Twelve of the sixteen leaders were credited with it, and
only `hy4` and `Muse-Glimmer-1.5-30B` say that `GenerateJwtToken` does too much. The other ten
name the method for a null check, the 30-day expiry or a missing test.

`glm-5.2` deserves a specific mention for speed — 47 seconds for a 68-point review, against
5m22s for `kimi-k3` a point lower.

### kimi-k3.1-pro — 68, but not at the default output cap

69 Found, 1 Partial, 0 Missed, less one spot-check mis-credit: 68 adjusted, 38 of 39 checkable
findings verified, 0 grounding downgrades, 0 misaligned rows and 0 of 399 citations past the
end of a file — the most citations of any leader bar `inkling-2-small`. It is the only sheet
among the leaders on which the scorer recorded a Partial at all.

The row removed is `M1`: the review names `MaxTransactionsPerDay` only to say the limit is never
enforced, and the scorer credited the row on the `1000000` deposit cap.

Two further rows are flagged, and on reading neither moves the score:

- **`R3`, rated Partial** — the overly long `GenerateJwtToken`. The corrected spot-check marks the
  Partial as unsupported. The method name does appear in the review, but only for
  a null-forgiving secret access and repeated configuration keys. The review lists seven other
  methods as doing too much and this is not one of them, so Partial is if anything generous.
- **`N1`, rated Found** — flagged as self-hedged, giving the sheet a "plausible floor" of 67.
  The hedge detector matched the phrase "but does not" in the scorer's note, and that phrase is
  the review's own description of the defect (`jwtSecret!` "does not prevent" a null reaching
  `GetBytes`), not a concession. The review also raises `N1` at its seeded location,
  `AuthService.cs` line 70. Read it as 68, not 67.

**It returns nothing at the benchmark's 40,000-token cap.** With `think` unset, which leaves
reasoning on, the first attempt produced 184,944 characters of reasoning, `done_reason:
length`, and zero characters of answer. At a 100,000 cap it finished naturally on 48,297
tokens in 7m 22s, with 167,458 characters of reasoning against 48,753 of answer. The reasoning
came back in the separate field, so unlike `glm-5.3` none of it was graded as review text.

Against `kimi-k3` it buys one point, 68 against 67, for 72% more output tokens (48,297
against 28,104) and 37% more time (7m 22s against 5m 22s), and `kimi-k3` completes inside the
default cap. It is the slowest of the fourteen hosted leaders.

An earlier run at temperature 0.3 — the workflow's default when the field is left blank —
scored the same 69/1/0 with the same Partial. The figures here are from the run at 0.

### glm-5.3 — a leading review inside a working notebook

It scores with the leaders: 70/0/0 raw, 68 adjusted on two mis-credits (`N4` and `R3`), 66
citations all in range, no grounding downgrades. It is also the only review in the field that
is mostly not a review.

`glm-5.3:cloud` writes its reasoning into the answer. With `think: false` it produced 139,263
characters, of which **102,642 — 74% — are working-out**: two complete draft passes over all
ten categories, a line-number verification list, and then `Alright. Writing final answer.`
before the report proper. The report is the last 35,501 characters.

The harness did not strip it. `strip_thinking` matches `<think>…</think>`, and this output
carries a closing `</think>` with **no opening tag**, so the regex found nothing to remove.
Everything downstream — the scorer, the evidence spot-check, the citation count — read all
three passes as the review.

Re-running the spot-check against the final report alone:

```
watchlist rows                     40
  target in the final report       38
  only in the discarded drafts      1   N3 (SmtpPort)
  absent from both                  1   N4 (already deducted)
```

So the contamination is real but small: one row, `N3`, is credited on a sentence the model
wrote and then dropped. **Read it as 67, not 68** — which still places it among the leaders.

`M1` was tested against the final report when the check was corrected on 2026-12-20, and it
holds: the report says the 1.5% fee rate "is a source constant rather than a configurable
business value". `R3` was tested the same way and does not hold: the report names
`GenerateJwtToken` only for a null check and a missing test. This model has no scorecard file
in this directory, so both corrections are recorded here only.

Two operating notes. It needs `think: false` and a raised `num_predict`; at the benchmark
defaults it spends its whole budget reasoning and returns nothing, and an earlier attempt at
`num_predict: 40000` stopped mid-row in section 8 while still scoring 70/70 — the same
inlined reasoning hid the truncation from every check. This run finished at 34,275 tokens
against a 128,000 limit with `done_reason: stop`. And at 3m 12s it is four times slower than
`glm-5.2` for the same score, because three quarters of what it generates is discarded.

### glm-5.4 — the same 68, without the notebook

69 Found, 0 Partial, 1 Missed, less one spot-check mis-credit: 68 adjusted, 38 of 39 checkable
findings verified, 0 misaligned rows and 0 of 194 citations past the end of a file. The one
grounding downgrade is the miss itself — the scorer first credited `R3` and the check removed
it. It finished naturally on 21,718 output tokens in 1m 39s.

Against its predecessors:

| | glm-5.4 | glm-5.3 | glm-5.2 |
|---|---|---|---|
| Adjusted Found | 68 | 68 | 68 |
| Raw F/P/M | 69/0/1 | 70/0/0 | 70/0/0 |
| Precision | 97% (39) | 95% (40) | 95% (40) |
| Citations | 0 / 194 | 0 / 66 | 0 / 154 |
| Time | 1m 39s | 3m 12s | 47s |
| `think` | unset | must be `false` | unset |

**Both of `glm-5.3`'s faults are gone.** It ran with `think` unset, and its reasoning — 59,946
characters — came back in the separate reasoning field. The review was read for inlined
drafting of the 5.3 kind and there is none: it opens at section 1 and runs through the ten
categories. So unlike 5.3's, this score covers only what the model concluded.

Reading the doubtful rows agrees with the checks on two, and questions a third:

- **`R3`, rated Missed, is a genuine miss.** `GenerateJwtToken` appears once, in the dead-code
  inventory. The review never says the method is too long. The corrected
  spot-check agrees.
- **`M1`, credited Found, is not in the review, and the corrected check now removes it.** No
  row says the transaction fee rate or the daily limit are source constants that belong in
  configuration. The spot-check first passed it because `MaxTransactionsPerDay` appears in a
  logic-error row about the unenforced limit. This sheet and `Muse-Glimmer-1.5-30B`'s are
  where that gap was noticed — see *The spot-check corrections*.
- **`N7`, credited Found, is weak.** The defect is a missing null check on the request body.
  The review flags null *fields* on `LoginRequest` and a null `query` string, not a null body,
  and the scorer's note cites an unrelated row. That is closer to Partial; held strictly, the
  sheet reads as 67.
- **`N3`, `R2`, `CF9` and `UT` hold.** `N3`'s inline fallback port `"25"` is flagged on its own
  row, and the missing `appsettings.Production.json` and test project are stated outright.

It was given a 100,000-token output cap as a precaution after its patch ran to 46,436 tokens.
The cap was not needed here: 21,718 would have fitted the default 40,000.

As a reviewer it is a tidier `glm-5.3`, not a better one — the same score in half the time, on
two-thirds of the tokens, with no special settings. `glm-5.2` still returns the same 68 in 47
seconds.

### ergo — 69, on 114,717 tokens, at the only setting that finishes

`ergo` is credited with all 70 and keeps 69. Precision is 98% on 40 checkable findings, all
408 source citations are valid, and the grounding check downgraded nothing. The review is
complete — ten sections, ending with the missing tests — and stopped naturally after 4m 19s.

**The row it lost is `R3`, and the loss is genuine.** The review names `GenerateJwtToken`
four times — for the 30-day expiry, an unguarded configuration key, an unchecked `user` and
missing tests — and never as doing too much; the method does not appear in its anti-patterns
section. It is the same mis-credit that cost `inkling-2-small` and `Qwen4-35B-A3B`.

**It raises the rows that usually go.** `M1` is there in terms: "`TransactionFeeRate` is a
named constant but remains a hardcoded business rate in source", and the same of
`MaxTransactionsPerDay`. `N4` is there too — `SendWelcomeEmail` calls `username.ToUpper()`
without a null guard — and the tests section opens with "No test project or test source files
are present in the supplied source tree".

**It took four runs, and the working one is at the model's ceiling.**

| `think` | `num_predict` | Outcome |
|---|---|---|
| unset | 100,000 | 100,000 tokens, all reasoning; empty answer |
| `low` | 100,000 | 100,000 tokens; cut off inside the first section (3,477 characters) |
| `low` | 160,000 | Rejected by the provider: the model's maximum output is 131,072 |
| `low` | 131,072 | 114,717 tokens; complete review, 65,955 characters |

The model returns only headings for its reasoning — under 2,000 characters — so the tokens it
spends cannot be read, and a 66,000-character answer accounts for a minority of 114,717. The
run used 88% of the largest budget the model accepts. Nothing here says a larger codebase
would fit, and there is no setting left to raise.

**It is one of three hosted reviews at 69 or better, and the slowest of them.**
`inkling-2-small` gets the same score in 59 seconds at the defaults, and `hy4` gets 70 in
1m 56s on 18,139 tokens.

Across the three roles: 69 as a reviewer; 40 of 41 markers and a tree that builds as a
patcher, on 72,592 tokens; and as a scorer every grade right, with thirteen lost to the
grounding check.

### Qwen4-35B-A3B — 69 from a local model in two minutes

`Qwen4-35B-A3B` is credited with all 70 and keeps 69. Precision is 98% on 40 checkable findings, all
358 source citations are valid, and the grounding check downgraded nothing. It took 2m 1s on
16,079 output tokens at the default settings — temperature 0, `think` unset, 65,536 context
and the 40,000-token cap, of which it used 40%. Its reasoning, 9,940 characters, came back in
the separate reasoning field.

**The row it lost is `R3`, and the loss is genuine.** The review names `GenerateJwtToken` for
an unchecked configuration key, the 30-day expiry and missing tests, never as too long. The
scorer credited the row on the expiry line. It is the same mis-credit that cost
`inkling-2-small` and most of the group at 68.

**It raises the rows that usually go.** `M1` is in the review in terms:
"`TransactionFeeRate = 0.015m` is a hard-coded 1.5% fee that should be configurable", and
the same of `MaxTransactionsPerDay`. `N4` is there too — `SendWelcomeEmail` calls
`username.ToUpper()` with no null check — and the review opens its tests section with "No
test project exists in the repository".

**Against the other local leader the difference is time.** `Muse-Glimmer-1.5-30B` reaches the same
69 at the same 98% in 12m 28s on 29,840 tokens; this takes 2m 1s on 16,079. `Muse-Glimmer-1.5-30B` does say
`GenerateJwtToken` does too much, which this review does not; it loses a different row.

One thing was noticed and not pursued: the dead-code section includes a "Step 1 — complete
method inventory" passage, so some working-out is inlined in the answer, in the manner of
`glm-5.3` though far shorter. No check flagged it and no row depends on it.

**The review is its strongest role.** As a scorer it is clean with a perfect decoy; as a
patcher it clears 40 of 41 markers and fails to build for one missing `using`.

### mistral-large-4 — 67, and every row it lost is a real miss

`mistral-large-4` is credited with 69 of 70 and keeps 67. Precision is 95% on 39 checkable findings and
all 292 source citations are valid. It took 3m 6s on 21,406 output tokens at the default
settings, with `think` unset; its reasoning, about 48,000 characters, came back in the
separate reasoning field.

The three rows it does not hold were each read against the review, and none is in it:

- **`R3`.** The review names `GenerateJwtToken` only for its missing tests, never as too
  long. The grounding check removed the credit.
- **`N4`.** `ToUpper` does not appear in the review. Its null-reference findings cover
  `IsValidUsername`, the request body and the email configuration keys, not the `username`
  passed to `SendWelcomeEmail`.
- **`M1`.** The magic-number section lists sixteen literals and neither `TransactionFeeRate`
  nor `MaxTransactionsPerDay` is among them. The scorer credited the row on the `1000000`
  deposit cap, which is `M2`.

So unlike `mimo-v2.6-flash`, whose recorded figure is a floor, this 67 is the figure: the
checks took nothing the review says.

**It reviews a little below where it patches.** As a patcher it is the only model to clear
every marker, build, and leave the reviewer nothing to name; as a reviewer it sits with
`claude-opus-5`, `claude-sonnet-5` and `kimi-k3`, a point behind the group at 68.

### deepseek-v4.1-flash — 68 with nothing taken back

`deepseek-v4.1-flash` is credited with 68 of 70 and keeps all of them. Precision is 100% on 38 checkable
findings, all 200 source citations are valid, and the spot-check removed no row. It took 73.9
seconds on 20,344 output tokens, with `think` unset; its reasoning, about 38,000 characters,
came back in the separate reasoning field. It needed no special settings.

**It raises `M1` in terms, where most of the models around it do not.** Several of the leaders
were credited with `M1` and lost it, because their reviews name the fee rate and the daily limit
without saying where they belong. This one says "`TransactionFeeRate = 0.015m` is a hardcoded fee rate that belongs
in configuration", and the same of `MaxTransactionsPerDay`.

The two rows it is not credited with:

- **`R3` is a genuine miss.** The review names `GenerateJwtToken` only for its missing tests.
  The scorer rated it Partial and the grounding check, correctly, took that away.
- **`UT` is in the review and was scored Missed.** Its last section opens "No test project
  (`*.Tests.csproj`, xUnit/NUnit/MSTest) exists in the solution". The scorer rated the row
  Missed all the same, and the spot-check flagged it as under-credited. Read against the
  review the figure is 69.

The recorded figure is the 68 as scored. With `hy4` it is one of two sheets above 62 with no
mis-credited row, and unlike `hy4` it runs at the defaults.

### mimo-v2.6-pro — 68, at the one reasoning setting that completes

`mimo-v2.6-pro` is credited with all 70 and keeps 68: the spot-check removes `R3` and `M1`, the same two
rows `MiniMax-M3` and `claude-opus-5` lost. The review names `GenerateJwtToken` for its 30-day
expiry, its weak secret and its missing tests, and never says it is too long; it mentions
`TransactionFeeRate` and `MaxTransactionsPerDay` in passing and never says they belong in
configuration. Precision is 95% on 40 checkable findings, all 250 citations are valid, and no
row was downgraded by the grounding check. It took 71.7 seconds on 21,744 output tokens — the
second-fastest of the seven at 68, behind `glm-5.2`.

**It is the third attempt, and the only one that produced a review.**

| `think` | `num_predict` | What came back |
|---|---|---|
| unset | 128,000 | Nothing. All 128,000 tokens went on reasoning — 502,940 characters — and the answer never started |
| `false` | 100,000 | Eight of ten sections, then one block of 18 rows repeated about 100 times until the cap |
| `low` | 128,000 | A complete review in ten sections, finished naturally (recorded) |

The `think: false` run finished green and produced a scorecard reading 64, but the review was
cut off, the sheet had 69 rows and its Configuration rows were scored against the wrong issues,
so it is not recorded. At `low` the reasoning ran to 31,266 characters and came back in the
separate reasoning field.

A reviewer that returns nothing at the defaults and loops with reasoning off needs its setting
pinned and its `done_reason` checked on every run. The score is a leader's; the behaviour is
not one to leave unattended. As a patcher the same model runs with `think` unset, so the
setting is specific to this role.

### Muse-Glimmer-1.5-30B — the first local model among the leaders

(Written before `Qwen4-35B-A3B` was measured; that model has since matched this score. See its note.)

70 Found, 0 Partial, 0 Missed, less one spot-check mis-credit: 69 adjusted, 39 of 40 checkable
findings verified, 0 grounding downgrades, 0 misaligned rows and 0 of 284 citations past the
end of a file. It finished naturally on 29,840 output tokens, at the benchmark's own settings:
temperature 0, `think` unset, 65,536 context and the default 40,000-token cap. Its reasoning,
79,697 characters of it, came back in the separate reasoning field, and the review was checked
for inlined drafting of the `glm-5.3` kind; there is none.

Against `Muse-Glimmer-30B` it is a different class of result:

| | Muse-Glimmer-1.5-30B | Muse-Glimmer-30B |
|---|---|---|
| Adjusted Found | **69** | 63 |
| Raw F/P/M | 70/0/0 | 69/0/1 |
| Precision | 98% (40) | 85% (39) |
| Grounding downgrades | 0 | 1 |
| Citations past end of file | 0 / 284 | 0 / 110 |
| Output tokens | 29,840 | 10,696 |
| Time | 12m 28s | 4m 37s |

Reading the doubtful rows agrees with the checks:

- **`M1`, flagged as a mis-credit, is one.** No row says the transaction fee rate or the
  daily transaction limit are source constants that belong in configuration. The scorer
  credited it on a row about rounding to 2 decimal places.
- **`CF9` holds, and was wrongly removed at first.** The review says "No appsettings Production
  json exists in the file list". This model writes every identifier without punctuation or
  backticks (`ex Message`, `string Join`, `Rows index 0`) — there is not a single backtick in
  the review — so the spot-check could not find the dotted string `appsettings.Production`.
  Since 2026-12-20 the check also compares targets with punctuation reduced to spaces.
- **`R3`, `N3`, `R2`, `N7` and `UT` hold.** For `R3` the review says `GenerateJwtToken`
  "carries key creation, claim building and token creation responsibilities" and proposes a
  three-way split; `N3`'s inline fallback port 25 is flagged on its own row; `N7` names the
  `UpdateUser` request body.

Only the rows that
looked doubtful were read, so the usual caveat on a zero-Partial sheet still applies.

**It is the slowest of the leaders.** 12m 28s against 7m 22s for `kimi-k3.1-pro`, the next
slowest, and under two minutes for `hy4` and `inkling-2-small`. It used 75% of the output cap, so a longer
codebase would need `num_predict` raised.

**`think` unset means maximum reasoning on this model.** According to Ollama's source, its
renderer maps a blank `think` to the highest of the four levels. A lower level would be
faster, but it was not tried for review, and in the patch benchmark the level changed the
result: at `low` the patch did not compile, at `high` it did. Treat the score as the figure
for maximum reasoning only.

It needs Ollama v0.40.25-rc0 or later — see
[docs/CONFIG_SETTINGS.md](../docs/CONFIG_SETTINGS.md). Its memory footprint has not been
measured, so it is absent from the laptop table below.

### mimo-v2.6-flash — the fastest review, and a score the scorer could not hold

`mimo-v2.6-flash` returned its review in 44.2 seconds on 9,586 output tokens — quicker than `glm-5.2`'s 47
seconds and the fastest review measured. It is credited with 61 of 70, with no Partial ratings,
100% precision on 36 checkable findings and 250 source citations, none of them beyond the end
of a file. It was run with `think: false` and a 100,000-token cap, because its patch at the
default reasoning setting looped and returned nothing; the review was not tried with `think`
unset.

**The 61 is a floor.** The grounding check downgraded nine rows to Missed because the scorer's
Note could not be matched to a sentence in the review. Five of those findings are in the
review in plain terms:

| Row | What the review says |
|---|---|
| `C6` | three rows: `Transfer` and `Deposit` interpolate values into UPDATE statements |
| `L5` | "`Transfer` has no self-transfer check — `fromUserId == toUserId` produces a net loss of the fee" |
| `N5` | "`IsValidEmail` calls `email.Length` before any null check", and the same for `IsValidUsername` |
| `M3` | `"notifications@company.com"` and `"support@company.com"` hardcoded |
| `CF8` | "`Newtonsoft.Json` `12.0.3` is outdated" |

The other four (`R3`, `N4`, `M1`, `M4`) are not in the review. Read against the review the
figure is about 66, which would put it above `Qwen3.5-122B` instead of just below the two 27B
models.

**The first attempt lost far more.** The same run was dispatched twice. The first attempt was
credited with 51: nineteen rows were downgraded, and thirteen of them — `C4`, `C6`, `C7`, `C9`,
`CF3`, `E4`, `E6`, `RL1`, `RL3`, `RL5`, `N7`, `M3` and `UT` — are in that review. The two reviews
differ in wording, so this is two samples and not one text scored twice, but both land at about 65
once the lost rows are counted. The recorded result is the second attempt.

The likely cause is how the review is written. It is unusually granular — one issue is often
split across several table rows, `C6` across three and the `Login` resource leak across five —
so a scorer Note that summarises them overlaps no single sentence well enough to pass. That
has not been confirmed against the scorer's raw Notes, which the run does not keep. It is the
opposite of the scorer's usual fault: here the checks removed credit the review had earned.

### Qwen3.8-27B — the local model with a clean sheet

62 findings, and **every checkable one verified**. No fabricated citations across 220 source
references, no unsupported Partial ratings, no misaligned rows, no self-hedged claims. It is
the only local model that produced a clean sheet on every integrity check.

`Muse-Glimmer-1.5-30B` finds seven more at 98% precision and is the stronger reviewer; what it
costs is time — 12m 28s — and a pre-release Ollama build. `Muse-Glimmer-30B` ranks one
point above Qwen3.8 at 85% precision, and `Qwen3.6-27B` is level with it at 80%. Manual
inspection of the Qwen3.6 sheet had already put its realistic figure near 56; the corrected
checks have since removed three of those rows. **If you need a local model whose findings can be acted on without
verification, and that runs on a released Ollama, Qwen3.8-27B is the choice.**

Note that Qwen3.6 and Qwen3.8 are architecturally identical here (27.3B parameters, 65
layers, 15.8GB); they differ in training and chat template.

### Qwen3.5-9B — the laptop recommendation

92% precision across 24 checkable findings, one stray citation in 97, a complete ten-section
review in **42 seconds using 3,875 output tokens**. It finds substantially less than the
leaders — 39 against 68 — and most of what it is credited with holds.

Until 2026-12-20 it was shown at 41 with 100% precision. The two rows removed are `D6` and
`D8`: the review names `SendWelcomeEmailHtml` and `IsWithinDailyLimit` only for an undisposed
`MailMessage` and a missing test, and the scorer credited both as dead-code findings. Those are
the scorer's errors; the model did not invent anything.

It carries 28 Partial ratings of which 12 have no supporting text, so its true "Missed" count
is higher than the sheet states. That is a scorer artefact rather than a model failure.

**Important:** this model must be run with `think: false`. With reasoning enabled at
temperature 0 it consumed the entire 40,000-token budget on internal reasoning and returned
no review at all, twice in succession. The same applies to the 0.8B, 2B and 4B.

### Qwen3.5-4B — the surprise

53 adjusted from a 3GB model, a point behind `Gemma-4-31B`, four behind `MiniMax-M2.7` (99GB) and 22 ahead of
`Devstral-2-123B` (75GB). 285 source citations, none fabricated. Precision at 80% is middling
so its claims need checking, but as a demonstration that small models can do real work on
this task it is the standout result.

### Where large models disappointed

`Devstral-2-123B` (75GB) produced 7,588 characters and stopped naturally after 1,916 output
tokens — a shallower review than models a twentieth its size. Its precision is 94%, but on
only 18 checkable rows, so the sample is weak. It reviewed at file granularity rather than
per-defect, which is a legitimate style but cannot distinguish between the seeded issues.

`Qwen3-Coder-30B` hit the token ceiling with 1,059 rows covering just 91 distinct source
locations — **91% redundancy**. 957 of those rows were unit-test suggestions, one per method
per imaginable scenario, which consumed the entire budget before the review could finish.

`Qwen3.5-0.8B` is not usable for this task. It ran for 14m41s, hit the token limit, and
**four of its citations point past the end of the file they name**. Its 18 points should not
be treated as a real score.

`Qwen3-32B` is the only model whose scorecard contains rows scored against the wrong
reference issue (`RL2`, `A6`), so even its low figure carries an asterisk.

---

## Running on a 32GB corporate laptop

A Windows 11 laptop running Chrome, Teams and Outlook typically has **20GB or less actually
free**. The figures below are model weights plus KV cache at the benchmark's 64k context.

| Model | Weights | KV @64k | Total @64k | Fits in 20GB? | Adjusted | Precision |
|---|---|---|---|---|---|---|
| **Qwen3.5-9B** | 5.4 GB | 8.6 GB | **14.0 GB** | **Yes, comfortably** | 39 | 92% (24) |
| Qwen3.5-4B | 3.0 GB | 8.6 GB | 11.6 GB | Yes, comfortably | 53 | 80% (35) |
| Qwen3.5-2B | 1.2 GB | 3.2 GB | 4.4 GB | Yes, trivially | 22 | 100% (13) |
| **Muse-Glimmer-30B** | 16.1 GB | 3.5 GB | **19.6 GB** | **Yes, tight** | 63 | 85% (39) |
| Gemma-4-31B | 18.7 GB | small ¹ | ~20 GB | Marginal | 54 | 97% (33) |
| Qwen3-Coder-30B | 14.7 GB | 6.4 GB | 21.1 GB | Marginal | 33 | 82% (17) |
| Codestral-22B | 12.7 GB | 15.0 GB | 27.7 GB | No | 20 | 79% (14) |
| Qwen3.8-27B | 15.8 GB | 17.4 GB | 33.2 GB | No ² | 62 | 100% (38) |
| Qwen3.6-27B | 15.8 GB | 17.4 GB | 33.2 GB | No ² | 62 | 80% (40) |
| Qwen3-32B | 19.8 GB | 17.2 GB | 37.0 GB | No | 24 | 72% (18) |
| Qwen3.5-0.8B | 0.5 GB | 3.2 GB | 3.7 GB | Yes — but see notes | 18 | 73% (11) |

¹ Gemma-4 uses sliding-window attention (window 1024), which caps KV independently of context
length. Its KV is far smaller than 60 layers would suggest but is not derivable from the
published metadata.

² Reducing context to 16k brings both 27B models to roughly 20GB and they become marginally
viable. The benchmark prompt is only about 10k tokens, so 16k is sufficient for this workload
— but it leaves no headroom for larger codebases.

### Laptop recommendation

**Default choice: `Qwen3.5-9B`.** 14GB total, 42-second reviews, and 92% precision, the
highest on a usable sample of any model that fits comfortably. It finds less than the big
models, but most of what it is credited with holds, which matters far more when nobody is
checking its output. It leaves 6GB of headroom on a 20GB budget, so it will
co-exist with a normal corporate desktop load.

**If you can free 20GB: `Muse-Glimmer-30B`.** 63 adjusted is a 62% improvement in findings
over the 9B and puts it eighteenth overall, ahead of every other laptop-viable option. Its
unusually small KV cache (3.5GB, from 2 KV heads) is what makes a 16GB model fit where 27B
models do not. The trade-off is 85% precision — roughly one claim in seven will not hold up,
so treat its output as a list of leads rather than confirmed defects.

**If you want the 27B quality: reduce context to 16k.** `Qwen3.8-27B` at 16k needs about
20GB and delivers 62 findings at 100% precision. This is the best quality-per-gigabyte
available on a 32GB machine, but with no headroom for anything larger than the benchmark
codebase.

**Not yet placed: `Muse-Glimmer-1.5-30B`.** It scored 69 at 98% precision, but its weights and
resident memory have not been measured, so it is not in the table above. It is the same size
class as `Muse-Glimmer-30B`; if it fits the same 20GB it would be the best laptop reviewer by
a wide margin, at 12m 28s a review.

**Avoid on a laptop:** `Codestral-22B` and `Qwen3-32B` need more than 27GB while scoring in
the low twenties. `Qwen3.5-0.8B` fits in 4GB but fabricates source locations and should not
be used.

---

## Methodology

- **Task:** review `SampleBankingApp/` and report defects in ten fixed categories.
- **Ground truth:** 70 seeded issues in `ISSUES.md`, spanning SQL injection, broken access
  control, logic errors, resource leaks, null-safety, dead code, anti-patterns, configuration
  problems and missing tests.
- **Scoring:** each review is graded by `Qwen3-Coder-30B-imatrix:Q3_K_M` at temperature 0
  against `ISSUES.md`, producing Found / Partial / Missed per issue with a supporting quote.
- **Settings:** all models ran at temperature 0, 65,536 context, 40,000 max output tokens,
  with an identical system prompt. The exceptions are `glm-5.3` (128,000 output tokens),
  `kimi-k3.1-pro` (100,000 output tokens) and `hy4` (100,000 output tokens and `think: false`).
  `Muse-Glimmer-1.5-30B` ran at the standard settings, where `think` unset is its maximum
  reasoning level. `glm-5.4` was given 100,000 output tokens with `think` unset and used 21,718.
  `mimo-v2.6-flash` was given 100,000 output tokens with `think: false` and used 9,586.
  `mimo-v2.6-pro` was given 128,000 output tokens with `think: low` and used 21,744.
  `deepseek-v4.1-flash` was given 100,000 output tokens with `think` unset and used 20,344.
  `mistral-large-4` ran at the default 40,000 output tokens with `think` unset and used 21,406.
  `Qwen4-35B-A3B` ran at the default 40,000 output tokens with `think` unset and used 16,079.
  `ergo` was given 131,072 output tokens, the model's maximum, with `think: low` and used 114,717.
  Per-model `think` settings and any deviations are recorded
  in [docs/CONFIG_SETTINGS.md](../docs/CONFIG_SETTINGS.md), and every scorecard reprints the
  exact values used for that run.
- **Model definitions:** Ollama build files for the local models are in
  [modelfiles/](../modelfiles/). Model identity was verified against `general.basename` in
  the GGUF metadata rather than trusting tag names.

### Automated integrity checks

Each scorecard is validated by eight checks before its score is reported:

| Check | Catches |
|---|---|
| Duplicate ID removal | The same issue scored twice |
| Unknown ID rejection | Rows invented by the scorer that are not in `ISSUES.md` |
| Row alignment | Rows scored against a different issue after a renumbering |
| Note grounding | Supporting quotes that do not appear in the review |
| Self-declared absence | Rows credited whose own note says the review never mentioned it |
| Evidence spot-check | 40 rows whose subject can be verified by name **or by source location**; ten of them need one line carrying both the subject and the defect |
| Unsupported Partials | Partial credit for issues with no supporting text |
| Citation validity | Review references to source lines that do not exist |

### The spot-check corrections

The spot-check asks whether a credited row's subject appears in the review. For most rows the
subject is a string a review only writes when it is reporting that defect. For ten rows it is
not, and on 2026-12-20 those ten were given a stricter rule: one line of the review must carry
both the subject and wording for that defect, and a test suggestion does not count.

| Row | Defect | Why the name alone was not enough | Rows removed |
|---|---|---|---|
| `R3` | `GenerateJwtToken` is too long | The method is named for a null check, the 30-day expiry and missing tests | 11 |
| `M1` | Fee rate and daily limit as source constants | `MaxTransactionsPerDay` is named whenever a review says the limit is never enforced | 7 |
| `D6` | `SendWelcomeEmailHtml` is never called | Named for an undisposed `MailMessage` | 4 |
| `D8` | `IsWithinDailyLimit` is never called | Named for missing tests and for doing too much | 3 |
| `N2` | Unchecked `Rows[0]` in `Transfer` | `Rows[0]` is unchecked in four other places | 2 |
| `D3` | `TableExists` is never called | A citation of the next method's `[Obsolete]` line resolved to it | 1 |
| `C7` | SQL injection in `RecordTransaction` | Named for its exception handling | 1 |
| `L3` | Pagination off-by-one | `GetUsersPage` is named for magic numbers and tests | 1 |
| `D2` | Unreachable code in `ValidateToken` | Named as an unused method | 1 |
| `A5` | `IsBlank` reimplements the BCL | Named as an unused method | 1 |

Every archived review was re-checked. 32 credited rows were removed across 22 models:

| Model | First reported | Now | Rows removed |
|---|---|---|---|
| `inkling-2-small` | 70 | 69 | `R3` |
| `MiniMax-M3` | 70 | 68 | `R3`, `M1` |
| `glm-5.2` | 69 | 68 | `R3` |
| `glm-5.3` | 69 | 68 | `R3` |
| `kimi-k3.1-pro` | 69 | 68 | `M1` |
| `glm-5.4` | 69 | 68 | `M1` |
| `Muse-Glimmer-1.5-30B` | 69 | 69 | `M1` removed; `CF9` restored — see below |
| `claude-opus-5` | 69 | 67 | `R3`, `M1` |
| `claude-sonnet-5` | 69 | 67 | `R3`, `M1` |
| `kimi-k3` | 69 | 67 | `R3`, `M1` |
| `Qwen3.5-122B` | 66 | 64 | `R3`, `A5` |
| `Muse-Glimmer-30B` | 64 | 63 | `R3` |
| `Qwen3.6-27B` | 65 | 62 | `R3`, `D3`, `D6` |
| `gpt-oss-120B` | 58 | 57 | `R3` |
| `Qwen3-Coder-Next` | 58 | 57 | `D6` |
| `Qwen3.5-4B` | 55 | 53 | `D6`, `D8` |
| `Qwen3.5-9B` | 41 | 39 | `D6`, `D8` |
| `Qwen3-Coder-30B` | 34 | 33 | `D8` |
| `Devstral-2-123B` | 32 | 31 | `N2` |
| `Qwen3-32B` | 25 | 24 | `N2` |
| `Codestral-22B` | 22 | 20 | `L3`, `D2` |
| `Qwen3.5-0.8B` | 19 | 18 | `C7` |

`hy4`, `Qwen3.8-27B`, `MiniMax-M2.7`, `Gemma-4-31B` and `Qwen3.5-2B` are unchanged.

**How they were found.** `M1` was caught by reading the `glm-5.4` and `Muse-Glimmer-1.5-30B`
sheets against their verdicts. The other 39 rows were then audited: every credited row was
tested for a line carrying both subject and defect, and each of the roughly 60 that failed was
read against its review. Twenty wrong credits came out of that reading. Four more (`R3` on
`claude-opus-5` and `MiniMax-M3`, `D6` on `Qwen3-Coder-Next` and `Qwen3.5-4B`) surfaced only
when the final rules ran, because the audit's wording test had been looser; each was read
before it was accepted. `glm-5.3` has no scorecard in this directory, so its final report was
tested directly.

**Three arguable rows were left credited.** `D5` on `hy4` (see its note); `D2` on `Qwen3.5-4B`
and `Qwen3.5-9B`, which say `ValidateToken` "returns true without validating" and stop short of
the unreachable code; and `D11` on `Qwen3-Coder-Next`, which notes that
`JoinWithSeparatorFixed` exists without saying it is unused.

**One false alarm was found and fixed.** All 40 rows the check flagged as mis-credits were
read as well. One was wrong: `CF9` on `Muse-Glimmer-1.5-30B`, which writes identifiers without
punctuation. Targets are now also compared with punctuation reduced to spaces. That restored
the row and changed no other verdict on any sheet.

The affected scorecards and metrics files carry a dated note. Their `Partial` and `Missed`
verdicts were regenerated with the same rules, which changes no score.

---

## Known limitations

**The scorer is the weakest component.** It is a model, not a parser, and it consistently
prefers crediting a near-miss over recording a clean Missed. Twenty-two of the thirty-three sheets
contain zero Partial ratings, which is not credible on a 70-issue task. The automated checks recover
much of this — they made 15 to 17 corrections on some sheets — but they verify that evidence
*exists*, not that it is *relevant*. Manual reading of several sheets found a further 6–9
over-credits each.

**The grounding check can remove findings a review does make.** It compares the scorer's Note
with the review's sentences, so it fails when the Note summarises several of them. `mimo-v2.6-flash` lost
five genuine findings that way on its recorded run and thirteen on an earlier attempt — see
its note. No other sheet has been read for this, so it is not known how many carry the same
loss.

**A check can be wrong, and ten were.** Ten of the 40 spot-check rows credited findings the
reviews never made, and they stood until sheets were read against them — see *The spot-check
corrections*. The audit read every credited row that failed a stricter test, not every row that
passed one, so a wrong credit can survive where a line happens to carry the right wording. The
30 reference issues with no watchlist entry are not spot-checked at all.

**Scoring is not perfectly reproducible.** Temperature 0 makes a model deterministic only
within a single backend session. Across a server restart the same input can produce different
output; one model scored 67 on one run and 22 on the next from an identical review. Treat
differences of fewer than about five points as ties.

**Precision samples vary in size.** The spot-check can verify between 11 and 40 findings
depending on which issues a model claimed. A 100% score on 13 rows is far weaker evidence
than the same score on 40, and the sample size is shown throughout for that reason.

**Single runs.** Each model was measured once. Given the variance above, the ranking is
reliable in its broad bands — leaders, strong mid-table, weak — but not to the individual
place.

**Inlined reasoning is graded as review text.** The harness strips `<think>…</think>` blocks,
which requires both tags. `glm-5.3` emitted 102,642 characters of drafting with a closing tag
and no opening one, and every downstream check read it as the review. Where a model reasons in
the open, the score covers what it considered as well as what it concluded — see the `glm-5.3`
note. The reviews were not otherwise inspected for this, so it is not known whether any other
sheet is affected.

**One benchmark, one codebase.** These results describe performance on a single C# web API
with deliberately seeded defects. They should not be read as a general ranking of model
capability.
