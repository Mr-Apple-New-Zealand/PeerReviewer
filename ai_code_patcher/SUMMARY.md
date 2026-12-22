# AI Code Patcher Benchmark — Results Summary

Thirty-three models were asked to *fix* the 70 seeded defects in `SampleBankingApp/`, rather than
find them. Each received the same source listing and the same issue list, and returned
rewritten files. Every patch was then measured three ways: a peer review scored against
`ISSUES.md`, a direct inspection of the patched source, and a compiler.

The companion documents are [../ai_code_review_results/SUMMARY.md](../ai_code_review_results/SUMMARY.md)
(finding defects) and [../ai_qa_scorer_results/SUMMARY.md](../ai_qa_scorer_results/SUMMARY.md)
(grading reviews).

---

## Executive Summary

**Seventeen of thirty-three produced code that compiles.** That is the finding. Sixteen models
returned patches that a C# compiler rejects — inventing methods that do not exist, deleting a
class while still referencing it, dropping a `using` directive, or in one case emitting a
project file that is not valid XML. A patch that does not build is not a patch, however many
defects it appears to remove.

**Nine models cleared all 41 mechanical markers with a tree that builds:** `Qwen3.8-27B`,
`Qwen3.6-27B`, `claude-opus-5`, `kimi-k3.1-pro`, `kimi-k3`, `glm-5.4`, `glm-5.3`,
`deepseek-v4.1-flash` and `mistral-large-4`. An earlier version of this summary put only the two Qwen models there. Five of
the others had each been marked down on `D8` by a marker that was wrong — see *The `D8`
correction*; `deepseek-v4.1-flash` and `mistral-large-4` were measured after it.

**`mistral-large-4` is the only one of the nine whose patch left the reviewer nothing to name.** Gemma
found 58 seeded defects before the patch and none after: 58 of 58 Resolved. The other eight
leave between one and ten. It took 4m 3s and fits the default output cap.

**`deepseek-v4.1-flash` is the quickest of the nine, by a distance.** It cleared every marker in 1m 39s
at the default settings, inside the default output cap. The next quickest, `glm-5.4`, takes
2m 56s and needs a raised cap; the two local models take ten to twelve minutes.

**The two 27B local models are still the recommendation: `Qwen3.8-27B` and `Qwen3.6-27B`.**
They match the best hosted result and run on hardware you already have. Nothing hosted beat
them on ground truth; seven hosted models equal them.

**`claude-opus-5` is the hosted model that does something the others do not.** It was the only
model to solve two of the hardest defects by *adding* files — an `AuditLogService` and a
`LoginAttemptTracker` — rather than patching around them.

**`MiniMax-M3`, `Muse-Glimmer-1.5-30B` and `inkling-2-small` are next, at 40 of 41 with clean
builds.** M3 leaves `L5` — the missing self-transfer guard, and the only marker in the field
that no other serious patcher missed. The other two leave `R3`, the overly long
`GenerateJwtToken`.

**`glm-5.4` undoes the `glm-5.3` regression.** `glm-5.3` will not run at this benchmark's
defaults, which is a finding in its own right — see below. `glm-5.4` clears the same 41 markers
at the default reasoning setting, on a quarter fewer tokens, in 2m 56s. Both need a raised
output cap.

**`inkling-2-small` is the fast one.** It cleared 40 of 41 markers and compiles, in **43
seconds** — more than twice as quick as `deepseek-v4.1-flash`, the next-fastest patch that builds, and eleven
times quicker than `Muse-Glimmer-30B`, which clears one fewer. It needed no special settings.

**`Muse-Glimmer-1.5-30B` edges its predecessor, but only when told to think.** At
`think: high` it clears 40 of 41 markers and compiles, one more than `Muse-Glimmer-30B` on fewer
tokens. At `think: low` it clears the same 40 and the tree does not build. Left at the
default it reasons at its maximum, which was not attempted.

**`hy4` is the near miss.** It cleared 40 of 41 markers in 41 seconds, faster than anything
that fixed as many — and its tree fails to build on one missing `using`
directive. Like `glm-5.3`, it returns nothing at the defaults.

**`Qwen4-35B-A3B` is the same near miss, from a local model.** It cleared 40 of 41 markers at the
default settings and its tree fails to build on the same missing `using` directive, in the
same file.

**`mimo-v2.6-pro` joins the group one marker short.** It cleared 40 of 41 markers and compiles, at
the default reasoning setting, but spent 83,709 tokens doing it — nearly all of them
reasoning, and more than any other patcher.

**`ergo` is the next most expensive, and gets the same result.** It cleared 40 of 41 markers and
compiles, on 72,592 tokens in 2m 45s. At the default 40,000 it returns nothing, and its patched
tree was too large for the reviewer to read until the reviewer's context was raised.

**`mimo-v2.6-flash` is the fastest patch measured that fixes anything much, and it does not build.** It
cleared 37 of 41 markers in 36 seconds and fails on one line of the lockout code it added.
It too returns nothing at the defaults: it needs `think: false`.

**Model size predicts almost nothing.** `Devstral-2-123B` (75GB) cleared 31 markers in 16
minutes and did not compile. `Qwen3.5-122B` managed 37 and did not compile. Meanwhile
`Muse-Glimmer-30B` cleared 39 and built cleanly. Below about 9B the task collapses entirely:
`Qwen3.5-2B` fixed 9 of 41, and `Qwen3.5-0.8B` returned a change log describing fixes it never
made, several of which describe *re-introducing* the vulnerability.

**Do not rank on the peer review alone.** It disagrees with ground truth often enough to
mislead. `Qwen3-32B` scores 95% on the review delta and fixes 36 of 41 markers with three
compiler errors; `claude-sonnet-5` scores 36% and fixes 38 with one. The review delta is
useful as corroboration and unreliable as a ranking.

---

## How to read these scores

Each model is measured three ways. Only two of them are trustworthy on their own.

**Mechanical (`n/41`)** — direct inspection of the patched source for each seeded defect that
has an unambiguous textual marker. No model is involved, so it is unaffected by review recall
or scorer behaviour. It proves the *shape* of a bug is gone, not that the replacement works.
The 41 markers cover 40 distinct defects: `A6` and `RL2` both test `GetOpenConnection`, which
`ISSUES.md` itself records twice under different categories. Every figure here was re-computed
on 2026-12-20 from the archived patched trees, after the `D8` marker was corrected.

**Build** — the patched tree is compiled and compared against the pristine one, so only newly
introduced errors count. `n × CS` means C# compiler errors. `MSB4025` means the project file
would not load at all. `NU1902` means the code compiled but the build failed on package policy.

**Resolved (`x/y`)** — defects the peer reviewer could name before the patch and cannot name
after, out of the number it genuinely detected beforehand. Rows the scorer credited without
support in the review are excluded from both sides. Report it as the **ratio**, never the raw
count: the baseline ceiling ranged from 51 to 64 across runs, so an unadjusted 34 could be
55% or 59% depending on which day it ran.

---

## Full ranking

Ordered by whether the patch builds, then by mechanical coverage. Rows with the same build
verdict and marker count are tied; their order within a tie is not a ranking.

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

† Its patched tree was large enough to truncate the reviewer's input, so 98% is an upper bound.
‡ Reviewed by Muse-Glimmer, not Gemma — the figure is not comparable (see Limitations). Applies
to `Gemma-4-31B`, which cannot review its own patch, and to `MiniMax-M3`.
¶ Its C# compiles; it set `TreatWarningsAsErrors` and tripped over a pre-existing package
advisory it never touched.
◊ Required `think: false` and `num_predict: 128000`; it will not run at this benchmark's
defaults. See *The glm-5.2 → 5.3 regression*.
△ Ran with `think` unset and `num_predict: 128000`. Its 46,436 tokens would not have fitted the
default 40,000. See *glm-5.4*.
§ Required `num_predict: 64000`; at the default 40,000 the patch is cut off after 7 of 13
files. See *kimi-k3.1-pro*.
‖ Required `think: false`; at the defaults it spends the whole 40,000-token budget on reasoning
and returns no patch. See *hy4*.
☆ Ran with `think` unset and `num_predict: 100000`, and used 84% of it. It would not have fitted
the default 40,000. See *mimo-v2.6-pro*.
⊗ Ran with `think` unset and `num_predict: 100000`; at the default 40,000 it spends the whole
budget on reasoning and returns no patch, with or without `think: false`. The reviewer ran at a
73,728 context, because the patched tree did not fit at 65,536. See *ergo*.
⊕ Required `think: false`; at the defaults it spent all 100,000 tokens on reasoning, most of it
one repeated loop, and returned no patch. See *mimo-v2.6-flash*.
※ The post-patch scorecard was cut off: the pinned scorer stopped on its 24,000-token cap, where
it normally needs about 4,100, so the post-patch counts — and Resolved with them — are not
reliable. Its mechanical and build results do not involve the scorer. See *inkling-2-small*.
♦ Required `think: high`, with `num_predict: 100000` and a 131,072 context. At `think: low` the
patch clears the same 40 markers and does not compile. See *Muse-Glimmer-1.5-30B*.

---

## Model notes

### The `D8` correction

`D8` is the daily transaction limit: `IsWithinDailyLimit` is defined in `TransactionService`
and never called. There are two valid fixes — call it from `Transfer`, or delete it.

Until 2026-12-20 the marker flagged `D8` whenever the method's name appeared in the file, so it
recognised only the deletion. A patch that did the better thing, and enforced the limit, was
recorded as leaving the defect in place. The marker now passes when the method is either gone
or called from somewhere other than its own declaration, anywhere in the tree.

Every archived patched tree was re-checked with the corrected marker. Nothing but `D8` moved,
and eight models gained it:

| Model | Was | Now | Still present |
|---|---|---|---|
| `claude-opus-5` | 40/41 | **41/41** | none |
| `kimi-k3.1-pro` | 40/41 | **41/41** | none |
| `kimi-k3` | 40/41 | **41/41** | none |
| `glm-5.3` | 40/41 | **41/41** | none |
| `Muse-Glimmer-1.5-30B` | 39/41 | 40/41 | `R3` |
| `inkling-2-small` | 39/41 | 40/41 | `R3` |
| `hy4` | 39/41 | 40/41 | `R3` |
| `claude-sonnet-5` | 37/41 | 38/41 | `A6`, `R3`, `RL2` |

All eight patches contain `if (!IsWithinDailyLimit(fromUserId))` inside `Transfer`. The five
that still fail `D8` — `Devstral-2-123B`, `gpt-oss-120B`, `Qwen3.5-9B`, `Qwen3.5-4B` and
`Qwen3.5-2B` — define the method and never call it, so the marker is right about them. No build
verdict changed, because the build check never involved the marker.

Two conclusions in earlier versions of this summary were artefacts of the marker and have been
withdrawn: that only the two Qwen 27B models cleared every marker, and that `D8` was one of the
defects the field found hardest.

### The two 27B leaders

`Qwen3.8-27B` and `Qwen3.6-27B` are the only *local* models to clear all 41 markers with a tree
that builds. They spend the most effort of any local model — 17,000 and 21,600 output tokens
over roughly ten minutes — and it shows in the completeness.

One caveat on Qwen3.8-27B. It does not reproduce its own patch: five runs produced 36,091
bytes and one produced 37,687, and the build verdict flipped from failing to passing between
them. Its entry here is the passing run. Qwen3.6-27B produced a byte-identical patch on every
run, days apart, and is the more predictable of the two.

### MiniMax-M3 — 40/41, and the only model to miss `L5`

M3 rewrote 13 files, compiles clean, and clears 40 of the 41 markers including all four of the
defects the field found hardest — `CF9`, `R3`, `E7` and `A6`/`RL2`. It is the only patcher
above `Qwen3.5-2B` to leave `L5`, the missing self-transfer guard in `Transfer`. Every other
model in the top seventeen fixed `L5`. Adding a `fromUserId == toUserId` check is a
one-line fix, so this reads as an oversight rather than a capability limit.

At 41,834 output tokens in 5m 30s it is the sixth-heaviest patch in the sweep, behind
`glm-5.3`, `kimi-k3.1-pro`, `claude-sonnet-5`, `glm-5.4` and `claude-opus-5`, and it finished naturally against a 64,000
ceiling — no truncation, and 22,000 tokens of headroom.

**Its Resolved figure is not comparable.** This run was peer-reviewed by `Muse-Glimmer-30B`
rather than the pinned `Gemma-4-31B`, the same substitution that makes `Gemma-4-31B`'s own row
incomparable. Muse resolves far fewer issues than Gemma on identical patches (31 against 56 on
one fixed tree) and has been observed to invert the ranking outright, so the 31/61 shown above
should not be read against any other row. Its mechanical and build results are unaffected —
neither involves a reviewer. Re-running M3 under Gemma would settle it.

Also worth noting against its predecessor: `MiniMax-M2.7` cleared 39 markers but did not
compile, because it replaced MD5 with a call to a `HashAlgorithmNames` type that does not
exist. M3 clears more and builds.

### Where the hosted models landed

`claude-opus-5` is the only model to fix defects by adding well-structured new files rather
than patching in place, which is why it cleared both `A1` (mutable static audit log) and `E7`
(no rate limiting) where most models left them. It also produced the largest patched tree in
the sweep, which is what pushed the reviewer past its input budget.

`claude-sonnet-5` emitted 55,820 output tokens, the most of any model — it would have been
silently truncated under the original 40,000-token ceiling. Its patch is sound on markers
(38/41) and fails on a single missing `using System.Net.Mail;`.

`kimi-k3` and `glm-5.2` both build cleanly with high coverage, and glm-5.2, at 2m 16s, is the
third fastest of the seventeen that compile, after `inkling-2-small` and `deepseek-v4.1-flash`.

### kimi-k3.1-pro — the same patch as kimi-k3, for half as much again

`kimi-k3.1-pro` rewrote the same 13 files as `kimi-k3`, compiles clean, and clears the same 41
of 41 markers. On ground truth the two are indistinguishable.

Its Resolved figure is higher — 60/61 against 54/61 — and that gap should not be read as an
improvement. Both runs started from 61 detectable defects under the same pinned reviewer; the
whole difference is six rows Gemma rated Partial after `kimi-k3`'s patch and none after this
one. Six points is inside the 7-point spread that repeat runs of a single patcher produce
under Gemma (see Limitations).

What did change is the cost: 57,789 output tokens in 10m 35s against 38,927 in 6m 33s — 48%
more tokens and 62% longer.

**It will not complete at the default output ceiling.** The first attempt, at
`num_predict: 40000`, stopped on `length` with 7 of 13 files written and `AuthService.cs` cut
off mid-method. The text that arrived was 22,480 bytes — a small fraction of 40,000 tokens —
so most of the budget was spent before the answer began; the likely cause is reasoning, which
`think` unset leaves on, though the thinking output was not captured to confirm it. That
fragment scored 24 resolved with three compiler errors, all in `UserService.cs` and
`TransactionService.cs`: the model had changed `DatabaseHelper`'s method signatures and was
cut off before reaching the callers. At 64,000 it finished naturally, at 90% of the ceiling.

### hy4 — 40 of 41 in 41 seconds, and one missing `using`

`hy4` rewrote 13 files in 40.8 seconds on 8,419 output tokens. Only `mimo-v2.6-flash`, `Qwen3.5-2B` and
`Qwen3.5-0.8B` were quicker; the first cleared 37 markers, the other two 9 and none. It cleared 40 of 41, leaving
only `R3` — `GenerateJwtToken` is still one long method — which is the defect the field found
hardest.

**It does not compile.** `TransactionService.cs` line 143 catches `SmtpException`, and the file
has no `using System.Net.Mail;` — one `CS0246`, the only new error the compiler reported. It is
the same one-line failure as `claude-sonnet-5`, and it puts a patch that would otherwise sit
beside `MiniMax-M3`, `Muse-Glimmer-1.5-30B` and `inkling-2-small` below the line.

Its Resolved figure is 38 of 62, or 61%: Gemma could name 62 defects before the patch and 24
after. That is level with `MiniMax-M2.7`, which cleared 39 markers and also failed to
build.

**It will not run at the defaults.** The first attempt, with `think` unset and
`num_predict: 40000`, spent all 40,000 tokens on reasoning, stopped on `length`, and returned
no file blocks at all. With `think: false` it finished naturally on 8,419 tokens — a fifth of
the default cap. The recorded run also raised `num_predict` to 100,000, which turned out not to
be needed.

### Qwen4-35B-A3B — 40 of 41 at the defaults, and the same missing `using`

`Qwen4-35B-A3B` rewrote 12 files in 4m 14s on 34,441 output tokens. It cleared 40 of 41 markers,
leaving only `CF9`: it did not create `appsettings.Production.json`.

**It does not compile.** `TransactionService.cs` line 195 catches `SmtpException` around the
transfer notification, and the file has no `using System.Net.Mail;` — one `CS0246`, the only
new error the compiler reported. It is the same one-line failure, in the same file, as `hy4`,
and it puts a patch that would otherwise sit beside `MiniMax-M3`, `Muse-Glimmer-1.5-30B`,
`inkling-2-small` and `mimo-v2.6-pro` below the line.

Its Resolved figure is 59 of 63, or 94%: Gemma could name 63 defects before the patch and
four after. The post-patch scorecard credited ten; six (`D1`, `D6`, `D9`, `D11`, `D2`, `CF8`)
were excluded as credited on evidence the review does not contain. Those exclusions were not
checked by reading the review. Like `Qwen3-32B`'s 95%, it is a high ratio on a patch that
does not build.

**It ran at the defaults, with little room to spare.** `think` was unset, which the model
card gives as its `high` level, and the reasoning — about 98,000 characters — came back in the
separate reasoning field. The response finished naturally on 34,441 tokens, 86% of the
40,000 cap. For a local model the cap comes out of the 65,536 context, so raising it means
raising `num_ctx` as well.

This is one run. `Qwen3.8-27B`'s build verdict changed between two runs of the same settings,
so a repeat could pass; as measured, it fails.

### mistral-large-4 — every marker, and nothing left for the reviewer to name

`mistral-large-4` rewrote 13 files in 4m 3s on 25,936 output tokens, and the patched tree compiles with
no new errors. It cleared all 41 markers, including the ones the field most often leaves: it
created `appsettings.Production.json` (`CF9`), split `GenerateJwtToken` (`R3`), added login
lockout (`E7`) and removed the connection-leaking helper (`A6` / `RL2`).

**Its Resolved figure is 58 of 58, the only 100% among the nine that clear every marker.**
Gemma named 58 seeded defects before the patch and none after. The baseline scorecard credited
62; four rows (`N3`, `N4`, `D2`, `CF7`) were excluded as credited on evidence the review does
not contain. `Muse-Glimmer-30B` also reached 100%, on 61 of 61, but with two markers unfixed.

**The post-patch zero is a real one.** The evidence spot-check flagged five post-patch rows as
possibly under-credited (`C5`, `E7`, `L3`, `E1`, `A1`) because the review still mentions
`SearchUsers`, lockout and `_auditLog`. It mentions them as different problems in the new
code, not as the seeded defects.

**The patch is not free of new problems.** The post-patch review raises several things that
are not on the seeded list, so they do not count against the score. One is a side effect of
the fix: `_auditLog` was changed from a static field to an instance field of a scoped service,
so the log is discarded at the end of every request. The others were there before: `GetUser`
and `GetAuditLog` have no ownership or role check, and the connection string still logs in
as `sa`.

**It needed no special settings.** It ran with `think` unset and did not loop; its reasoning,
about 78,000 characters, came back in the separate reasoning field. The run was given a
100,000-token cap as a precaution and used 25,936, so it fits the default 40,000 with room
to spare.

### deepseek-v4.1-flash — every marker in 1m 39s, at the defaults

`deepseek-v4.1-flash` rewrote 13 files in 99 seconds on 32,531 output tokens, and the patched tree compiles
with no new errors. It cleared all 41 markers, including the two the field most often leaves:
it created `appsettings.Production.json` (`CF9`) and split `GenerateJwtToken` into helpers
(`R3`).

Its Resolved figure is 51 of 54, or 94%: Gemma could name 54 defects before the patch and
three after.

**It is the fastest of the nine that clear everything and build.** `glm-5.4` is next at
2m 56s, then `mistral-large-4` at 4m 3s; the two local Qwen models take 9m 52s and 12m 9s. Of all
seventeen patches that build, only `inkling-2-small` is quicker, at 43 seconds for one marker
fewer.

**It needed no special settings.** It ran with `think` unset and did not loop; its reasoning,
about 107,000 characters, came back in the separate reasoning field. The run was given a
100,000-token cap as a precaution and used 32,531, so it fits the default 40,000 — one of
three hosted models at 41 of 41 that do, with `kimi-k3` and `mistral-large-4`.

### ergo — 40 of 41 and it builds, once both budgets were raised

`ergo` rewrote 13 files in 2m 45s on 72,592 output tokens and compiles clean, with no new
errors. It cleared 40 of 41 markers, leaving `R3`.

**`R3` is a near miss.** The marker fails any `GenerateJwtToken` longer than 12 lines. The
patch did split it — `BuildClaims`, `GetTokenExpiry` and `CreateSigningCredentials` are new
helpers — and what remains is about 18 lines.

**It took four runs to get a measurement.** At the default 40,000-token cap it generated
exactly 40,000 tokens, all reasoning, and returned an empty answer. `think: false` changed
nothing but the reasoning file: the same 40,000 tokens in the same 92 seconds, still no
answer, so the setting hides this model's reasoning without stopping it. At 100,000 with
`think` unset it finished naturally on 72,592. The model returns only headings for its
reasoning ("Drafting the transaction service", "Reviewing error handling"), under 1,000
characters in all, so what the tokens were spent on cannot be read. Only `mimo-v2.6-pro`
used more.

**The third run produced this same patch and could not be graded.** The harness's listing
of the patched tree was 58,316 characters against 33,798 for the original, and at the
reviewer's 65,536 context with 40,000 reserved for output only 55,625 could be shown. The
harness refuses to review a truncated listing, so the run stopped. The patch workflow now
has a `reviewer_num_ctx` input, and the fourth run set it to 73,728. The patch response was
byte-identical between the two runs. Both reviews in the measured run, baseline and
post-patch, were made at 73,728; every other row in the table was reviewed at 65,536.

Its Resolved figure is 54 of 57, or 95%. The post-patch scorecard credited three issues, and
two of them look like the scorer's mistake rather than the patch's: `C10` and `C11` are the
unguarded `PUT` and `DELETE` on `/api/user/{id}`, and the evidence quoted for them is the
review's complaint about `GetUser` and `GetAuditLog`. The patched `DELETE` carries
`[Authorize(Roles = "Admin,SuperAdmin")]` and both markers read as fixed. The third is `UT`,
the missing test project, which the patch did not add. Two Partials (`E5`, `E7`) were
excluded as unsupported, and one baseline row (`N4`) as mis-credited.

The post-patch review also names things that are not seeded issues: no ownership or role
check on `Refund`, `GetUser` and `GetAuditLog`, and `UpdateUser` and `DeleteUser` catching
the base `Exception`, which the original controller also did. Whether the others predate
the patch was not checked.

The baseline review in this run read 58 Found, 0 Partial and 12 Missed; the same reviewer on
the same unpatched code read 50, 16 and 4 in the run that failed an hour earlier at the
smaller context. The Resolved ratio uses the run's own baseline, so that movement is inside
the figure above.

### mimo-v2.6-pro — 40 of 41 and it builds, on 83,709 tokens

`mimo-v2.6-pro` rewrote 12 files and the patched tree compiles with no new errors. It cleared 40 of 41
markers, leaving only `CF9` — no `appsettings.Production.json`. Unlike `Muse-Glimmer-1.5-30B`
and `inkling-2-small`, which build at the same 40, it did fix `R3`, splitting `GenerateJwtToken` into helpers.

Its Resolved figure is 46 of 53, or 87%: Gemma could name 53 defects before the patch and
seven after, all of them rated Partial.

**It ran at the default reasoning setting, and only just fitted.** With `think` unset it took
5m 26s and 83,709 output tokens against a 100,000 cap. The patch itself is about 41,000
characters; the rest, some 335,000 characters, is reasoning — real working, file by file,
with no repeated loop. It is the largest output of any patcher measured, ahead of `glm-5.3`'s
63,652, and at the default 40,000 it would have been cut off. Give it `num_predict: 128000` on
a repeat run.

That is the reverse of `mimo-v2.6-flash`, which loops in its reasoning at the same setting and returns
nothing, and which needs `think: false` to produce a patch that then fails to build.

### mimo-v2.6-flash — 37 of 41 in 36 seconds, and one tuple that lost its names

`mimo-v2.6-flash` rewrote 14 files in 36.3 seconds on 9,083 output tokens — quicker than `hy4` and
`inkling-2-small`, and the fastest patch measured that fixes more than a handful of defects. It
cleared 37 of 41 markers. The four it left are `A6` and `RL2` (the connection-leaking
`GetOpenConnection` is still exported), `R3` (`GenerateJwtToken` is still one long method) and
`CF9` (no `appsettings.Production.json`).

**It does not compile.** To fix `E7` it added a login lockout to `AuthController.cs`, keyed on a
dictionary of `(int Count, DateTime? LockedUntil)` tuples. Line 46 reads an entry with a
conditional whose fallback is an unnamed `(0, (DateTime?)null)`, so the result has no element
names, and line 47 then reads `state.Count` from it — one `CS0019`, the only new error the
compiler reported. It is a one-line failure of the same kind as `hy4`'s and `claude-sonnet-5`'s
missing `using`, and it puts the patch below the line beside `Codestral-22B` and
`Qwen3.5-122B`, which cleared the same 37.

Its Resolved figure is 52 of 53, or 98%: Gemma could name 53 defects before the patch and one
after, the missing tests. That is the highest ratio of any patch that fails to build, and it
is the clearest case in the table of why the ratio cannot be read without the build verdict.

**It will not run at the defaults.** The first attempt, with `think` unset and
`num_predict: 100000`, spent all 100,000 tokens on reasoning, stopped on `length`, and returned
an empty answer. The first third of that reasoning is a real plan, file by file; the rest is
one passage repeated about 1,430 times — "OK, I'm going to write all the files now. No more
deliberation." A larger cap would not have helped. With `think: false` it finished naturally
on 9,083 tokens. As a scorer the same model ran cleanly with `think` unset, so the setting is
needed for this role and not for that one.

### Muse-Glimmer-1.5-30B — one marker ahead of 1.0, if it is given room to reason

Two runs, identical except for the reasoning level:

| | `Muse-Glimmer-30B` (`think` unset) | 1.5 at `think: low` | 1.5 at `think: high` |
|---|---|---|---|
| Markers | 39/41 | 40/41 | 40/41 |
| Still present | `E7`, `CF9` | `CF9` | `R3` |
| Build | compiles | 1 × CS | **compiles** |
| Resolved | 61/61 | 54/54 | 46/54 |
| Output tokens | 18,637 | 7,400 | 14,707 |
| Reasoning returned | not recorded | 1,823 chars | 31,475 chars |
| Time | 8m 0s | 3m 21s | 6m 12s |

The entry in the table is the `high` run. It rewrote 13 files, finished naturally at 14,707
tokens against a 100,000 cap, and builds with no new errors. On the two measures that involve
no reviewer it edges `Muse-Glimmer-30B` — 40 markers against 39, and a clean build — on a fifth
fewer tokens. It fixes different things: it is the only one of the three runs to create
`appsettings.Production.json` (`CF9`) and it adds the rate limiting 1.0 left out (`E7`), but it
leaves `GenerateJwtToken` as one long method (`R3`), which 1.0 does not.

**At `think: low` the same model writes a patch that does not build.** `TransactionService.cs`
line 54 uses `SmtpException` with no `using System.Net.Mail;` — one `CS0103`, and the same
one-line slip that sank `hy4` and `claude-sonnet-5`. The `high` run does not make it. That is
two runs, so it shows that the reasoning level can decide the build, not how often it does.

Its Resolved figure is lower than its predecessor's — 46 of 54 against 61 of 61 — because Gemma
could still name 8 defects after the `high` patch and none after the other two. The 15-point
gap is larger than the 7 points repeat runs produce, but the two models were measured against
different baselines (54 and 61 detectable), and the `low` run scored a perfect 54 of 54 on a
tree that does not compile. Read the markers and the build.

**Set `think` deliberately; blank is not off.** Ollama's renderer for this model turns
`think` into a number in the system prompt — 8 for `low`, 32 for `medium`, 256 for `high` — and
uses 512, the maximum, when the field is blank. That mapping was read from Ollama's source. A
blank patch run was not attempted, so it is not known whether maximum reasoning patches better
than `high`. Blank does not empty the output the way it did for `glm-5.3`, `kimi-k3.1-pro` and
`hy4`: this model's review and scorer runs both completed at blank, the review on 29,840 of
40,000 tokens. Set the level through the workflow's `patch_think`, not `patch_reasoning`: the
second writes the word "high" into the system prompt, which suppresses the number the model
expects.

Two operating notes. It needs Ollama v0.40.25-rc0 or later, the first build with a renderer for
1.5, and `RENDERER glimmer-1.5` / `PARSER glimmer` set explicitly in the Modelfile. And its
memory footprint has not been measured, so it is not in the laptop table below; whether it
fits in 20GB as `Muse-Glimmer-30B` does is not known.

### inkling-2-small — 40 of 41 in 43 seconds, and it builds

`inkling-2-small` rewrote 13 files in 43.1 seconds on 36,859 output tokens and compiles clean,
with no new errors. It cleared 40 of 41 markers, leaving the same one as `hy4`: `R3`,
`GenerateJwtToken` still one long method. Of the seventeen patches that build it is by some
distance the quickest — `deepseek-v4.1-flash` took 1m 39s, `glm-5.2` 2m 16s and `glm-5.4` 2m 56s.

It is not a short patch produced quickly. It runs to 36,859 tokens, and it arrived at 855
tokens a second. It ran with `think` unset, which leaves
reasoning to the model, and finished naturally. It was given a 100,000-token cap; 36,859 would have fitted
the default 40,000, at 92% of it.

**Its Resolved figure is not usable.** Gemma reviewed the patched tree normally — 5,253 output
tokens, a natural stop — but the pinned scorer then ran to its 24,000-token cap grading that
review, against about 4,100 on every other run, and stopped on `length`. It is the only
truncated scorecard in the sweep. The 51/65 it produced (1 Found, 24 Partial, 45 Missed after the
patch) may count rows the scorer never reached as Missed, which would inflate Resolved, and the
raw output was not kept to tell. Re-scoring the archived review would settle it.

### The glm-5.2 → 5.3 regression

`glm-5.3` writes a better patch than `glm-5.2` — 41 of 41 markers against 39, both compiling —
and it took four attempts to get a valid measurement out of it. Every failure was a
configuration trap that `glm-5.2` did not have:

| `num_predict` | emitted | stop | outcome |
|---|---|---|---|
| 40,000 | 40,000 | `length` | thinking on by default; no file blocks at all |
| 64,000 | — | — | input starved by the harness's own budget arithmetic |
| 64,000 | 64,000 | `length` | 10 of 14 files; scored 38/41 on a truncated patch |
| **128,000** | **63,652** | `stop` | **12 of 14 files, 41/41, compiles** |

Two settings are mandatory and neither is the default. **`think: false`** — 5.3 has reasoning
on by default and spends the entire output budget on it, returning nothing in the answer
field. **`num_predict: 128000`** — it emits ~63,700 tokens for this task against glm-5.2's
19,922, better than three times as much for two extra markers.

The third row is worth dwelling on. At 64,000 it produced a patch that scored **38/41 with a
clean build** and looked like a respectable mid-table result. Two of those three "still present"
markers, `C8` and `CF9`, live in `appsettings.json` and `appsettings.Production.json` — files
the response never reached. The model had not failed them; the patch was cut off first. Only
`done_reason: length` distinguished that run from a complete one, and it was recorded where a
summary would not look. The harness now carries `delta.patch_truncated` and leads the summary
with a warning, because a truncated patch reads as a finished one on every other figure.

`glm-5.3` at 63,652 tokens is also uncomfortably close to the 64,000 that truncated the
previous attempt — same model, same settings, same prompt. Keep the ceiling at 128,000.

### glm-5.4 — the regression undone

`glm-5.4` rewrote 13 files, including a new `appsettings.Production.json`, compiles clean and
clears all 41 markers. It finished naturally on 46,436 output tokens in 2m 56s.

| | glm-5.4 | glm-5.3 | glm-5.2 |
|---|---|---|---|
| Markers | **41/41** | **41/41** | 39/41 |
| Build | compiles | compiles | compiles |
| Resolved | 52/62 (84%) | 52/62 (84%) | 47/53 (89%) |
| Output tokens | 46,436 | 63,652 | 19,922 |
| Time | 2m 56s | 4m 35s | 2m 16s |
| `think` | unset | must be `false` | unset |
| `num_predict` used | 128,000 | 128,000 | 40,000 |

It ran with `think` unset on the first attempt, where `glm-5.3` took four. Its reasoning —
172,646 characters, four times the length of the answer — came back in the separate reasoning
field, and the response holds only file blocks and a change summary. That is the same behaviour
it showed as a scorer, and it removes the trap that made 5.3 awkward.

**It still needs a raised output cap.** 46,436 tokens is over the default 40,000, so at the
defaults it would have been cut off the way `kimi-k3.1-pro` was. It was given 128,000 and used
36% of it; 64,000 would have been enough on this run.

Its Resolved figure equals 5.3's to the row — 52 of 62 — under the same pinned reviewer and
scorer. Of the seventeen patches that build, only `inkling-2-small`, `deepseek-v4.1-flash`, `glm-5.2` and `ergo` are quicker,
and of those only `deepseek-v4.1-flash` clears every marker.

### The compiler is the discriminator

Sixteen models emitted code a compiler rejects, and the failures are strikingly similar. The
most common is rewriting one file and breaking a reference from another:

| model | what broke |
|---|---|
| Qwen3-32B | deleted `UpdateUserRequest` while rewriting `UserController.cs` |
| Devstral-2-123B | removed the `_auditLog` field, left a use of it |
| Codestral-22B | rewrote `Models/User.cs`; `TransactionService` can no longer find `User` |
| gpt-oss-120B | replaced string concatenation with `StringBuilder`, no `using System.Text;` |
| hy4 | caught `SmtpException` in `TransactionService.cs`, no `using System.Net.Mail;` |
| Qwen4-35B-A3B | the same: caught `SmtpException` in `TransactionService.cs`, no `using System.Net.Mail;` |
| mimo-v2.6-flash | read `state.Count` from a tuple whose element names a conditional had dropped |
| MiniMax-M2.7 | replaced MD5 with a call to `HashAlgorithmNames`, which does not exist |
| Qwen3-Coder-30B | emitted a `.csproj` that is not valid XML — nothing compiles at all |

`Qwen3.5-4B` produced ten errors from one pass, referencing constants and fields it never
declared. `Qwen3.5-9B` rewrote call sites to use `ExecuteNonQuery(sql, params)` and
`BeginTransaction()` without adding either to `DatabaseHelper` — the intent was right and the
change half-applied, which is worse than not attempting it.

### The bottom of the field

`Qwen3.5-2B` fixed 9 of 41 in 28 seconds, leaving every SQL injection, the MD5 hashing, the
committed password and both authorization gaps. `Qwen3.5-0.8B` produced no code at all: 1,203
tokens of change log claiming twenty-plus fixes, several of which describe re-introducing the
defect — *"Enabled CORS policy using `AllowAnyOrigin()`"*, *"Updated package reference to
Newtonsoft.Json 12.0.3 (known vulnerability)"*. It is not a model that tried and failed; it is
one that reported success without attempting the work.

### What the field found hardest

Across the thirty-two models that produced a patch:

| defect | survived | |
|---|---|---|
| `R3` | 17/32 | `GenerateJwtToken` left as one long method |
| `CF9` | 16/32 | no `appsettings.Production.json` created |
| `E7` | 12/32 | no rate limiting or account lockout |
| `A6` / `RL2` | 11/32 | connection-leaking `GetOpenConnection` retained |

The pattern is consistent: models fix what is visibly wrong in a line of code and skip what
requires adding something that is not there. Every one of these four needs new code rather
than a corrected expression.

`D8`, the unenforced daily limit, used to sit in this table at 12 of 24. With the marker
corrected it survives in 5 of 32, all of them patches that also fail to build.

---

## Running on a 32GB corporate laptop

Assume ~20GB usable after Chrome, Teams and Outlook. Weights and KV figures are from the
review benchmark's measurements at 64k context.

| Model | Weights | Total @64k | Fits in 20GB? | Mech | Build |
|---|---|---|---|---|---|
| **Muse-Glimmer-30B** | 16.1 GB | **19.6 GB** | **Yes, tight** | **39/41** | **compiles** |
| Gemma-4-31B | 18.7 GB | ~20 GB | Marginal | 37/41 | compiles |
| Qwen3-Coder-30B | 14.7 GB | 21.1 GB | Marginal | 31/41 | MSB4025 |
| Qwen3.5-4B | 3.0 GB | 11.6 GB | Yes, comfortably | 30/41 | 10 × CS |
| Qwen3.5-9B | 5.4 GB | 14.0 GB | Yes, comfortably | 26/41 | 4 × CS |
| Qwen3.5-2B | 1.2 GB | 4.4 GB | Yes, trivially | 9/41 | 5 × CS |
| Qwen3.8-27B / Qwen3.6-27B | 15.8 GB | 33.2 GB | No | 41/41 | compiles |

**On a 32GB laptop, use `Muse-Glimmer-30B`.** It is the only model that both fits and produces
code that compiles — 39 of 41 markers, leaving `E7` and `CF9`. It is tight at 19.6GB, so close
what you can spare.

**Below that, patching is not viable.** Neither `Qwen3.5-9B` nor `Qwen3.5-4B` produced a tree
that builds, and both left a quarter to a third of the defects in place. They are respectable
*reviewers* at that size — `Qwen3.5-9B` is the laptop recommendation in the review benchmark —
but writing correct C# is a different task and the gap is stark.

**If you can reach a server, use it.** The 27B models need 33GB and are the only local option
that clears every marker.

---

## Recommendation

**Production, local: `Qwen3.8-27B-imatrix:Q4_K_S` or `Qwen3.6-27B:Q4_K_S`.** All 41 markers,
clean builds, ~10 minutes. Prefer Qwen3.6 if reproducibility matters — it produces an
identical patch every run, where Qwen3.8 does not.

**Laptop: `Muse-Glimmer-30B-imatrix:Q4_K_S`.** The only sub-20GB model whose output compiles.

**If a hosted call is acceptable: `claude-opus-5`.** All 41 with a clean build, and the only
model that added new files where the fix required them. `kimi-k3`, `glm-5.4` and `glm-5.3`
match it on markers for less money. Prefer `glm-5.4` to `glm-5.3`: it is quicker, lighter and
runs with `think` unset, where 5.3 returns nothing usable without `think: false`. Budget
`num_predict: 128000` for either. `MiniMax-M3` is one marker behind them, and its peer-review
figure was measured against a different reviewer and cannot be compared with the rest of the
table. `kimi-k3.1-pro` clears all 41 too, but prefer `kimi-k3`: the same markers for two-thirds
of the tokens, and it completes at the default ceiling where 3.1-pro needs `num_predict: 64000`.

**When the turnaround matters: `inkling-2-small`.** 40 of 41 with a clean build in 43 seconds,
at the default settings — one marker behind the leaders, in under a tenth of the 27B models' time.

**Never use for patching:** `Qwen3.5-2B` and `Qwen3.5-0.8B` — one fixes almost nothing, the
other fabricates having done so.

**Always run the build check.** Seven of the sixteen failures cost one line — a missing `using`,
a dropped field, a tuple that lost its names. Without a compiler in the loop, all sixteen would have been scored as
successful patches, and five of them would have ranked in the top half.

---

## Methodology

- **Task:** given the full source and `ISSUES.md`, return rewritten files fixing the seeded
  defects, as `### File: <path>` blocks.
- **Peer review:** every patch was reviewed by `Gemma-4-31B-it-imatrix:Q4_K_M` at temperature
  0 and scored by `Qwen3-Coder-30B-imatrix:Q3_K_M`, both pinned for the whole sweep. The one
  exception is Gemma's own patch, which cannot be reviewed by itself.
- **Mechanical verification:** 41 markers checked directly against the patched source, no
  model involved. Covers 40 distinct defects of the 69 in `ISSUES.md`.
- **Build check:** both trees compiled with `dotnet build`; only errors absent from the
  pristine tree are attributed to the patcher. `NU1605` is suppressed — the sample project has
  a pre-existing package downgrade, and an unresolved restore stops compilation before any C#
  diagnostic appears.
- **Settings:** temperature 0, 65,536 context, 40,000 output tokens for local models; 64,000
  for the Anthropic models, `MiniMax-M3` and `kimi-k3.1-pro`; 128,000 for `glm-5.3` and
  `glm-5.4`; 100,000
  with `think: false` for `hy4` and `mimo-v2.6-flash`; 100,000 for `inkling-2-small`, `mimo-v2.6-pro`, `deepseek-v4.1-flash` and `mistral-large-4`; 100,000 with `think: high` and a
  131,072 context for `Muse-Glimmer-1.5-30B`. Recorded per run in `config`.
- **Per-model settings:** [../docs/CONFIG_SETTINGS.md](../docs/CONFIG_SETTINGS.md) and the
  `modelfiles/` directory.
- **Provenance:** every run records its harness commit, all three prompt digests and the
  `ISSUES.md` digest. Runs span commits `83ba9c8`–`03b8bac`; the changes in that range affect
  reporting, diagnostics and input budgeting, not scoring, apart from the `D8` marker
  correction, which was re-applied to every earlier patch.
- **Re-check:** the `D8` marker was corrected on 2026-12-20 and every archived patched tree was
  re-verified with the corrected `patch_checks.py`. The mechanical figures here are from that
  pass; the per-model `patch_summary` files that changed carry a note saying so.

---

## Known limitations

**The peer review delta is noisy, and the reviewer dominates it.** One fixed patch
(Qwen3.6-27B, byte-identical across runs) was reviewed by three models:

```
Qwen3.8-27B reviewer   resolved 26      Muse-Glimmer   resolved 31      Gemma   resolved 56
```

Worse than the spread, Muse-Glimmer *inverted* the ranking — it scored a 37/41 patch 25 points
above a 41/41 one. That is why the sweep pinned Gemma throughout, and why the two rows reviewed
by Muse — `Gemma-4-31B`, which cannot review itself, and `MiniMax-M3` — carry no comparable
figure. Six repeat runs of one patcher under Gemma gave 53–60, so differences under about 7
points are not meaningful.

**The baseline ceiling drifted from 51 to 64** across runs, with the same reviewer on the same
pristine tree. The ratio column corrects for it; the raw count does not.

**A marker can be wrong, and was.** `D8` marked eight correct fixes as failures for the whole of
the original sweep, because it tested for a name rather than for the defect. It was found only
because one patch was read against its verdict. The other forty markers were not audited in the
same way. `R3`, `C11`, `A5` and `CF7` had already been rewritten for the same kind of fault, so
this is the fifth, and it should not be assumed to be the last.

**A marker proves a bug's shape is gone, not that the replacement is correct.** MiniMax-M2.7
and Muse-Glimmer both cleared 39 of 41, but MiniMax's replacement for the MD5 hashing calls a
type that does not exist. The build check is what separates them.

**`Qwen3-Coder-30B` was scored by itself.** It is the pinned scorer and also a patcher. The
scorer sees only the review and `ISSUES.md`, never the code, so the conflict is weaker than
reviewer-as-patcher — but it is not zero.

**Opus's review delta was measured on a truncated view.** Its patched tree exceeded the
reviewer's input budget, the only run where that happened. Its 98% is an upper bound; its
mechanical and build results are unaffected.

**The output ceiling silently invalidates a run.** A patcher cut off mid-response still
returns parseable file blocks, so the harness applies them and scores a fragment as though it
were finished — and a defect in a file the model never reached is recorded as unfixed.
`claude-opus-5`, `glm-5.3` and `kimi-k3.1-pro` all hit this, and `kimi-k3` came within 1,073
tokens of it. Every run now records `delta.patch_truncated`, but seven of the thirty-three
needed a raised `num_predict` to produce a valid measurement at all, and the right ceiling is not knowable in
advance.

**The scorer can be cut off too, and nothing flags it.** `delta.patch_truncated` covers the
patcher only. `inkling-2-small`'s post-patch scorecard stopped on the scorer's 24,000-token cap
and was reported as an ordinary result; the truncation shows only in
`post_patch.scoring.done_reason`. Its Resolved figure is marked not comparable for that reason.

**One model's build verdict depends on its reasoning level.** `Muse-Glimmer-1.5-30B` compiles at
`think: high` and fails at `think: low`, on otherwise identical runs. Every other model here was
measured at one reasoning setting, so it is not known how many of the sixteen failures would
pass, or of the seventeen passes fail, at another.

**Four models needed non-default settings to run.** `glm-5.3`, `hy4`, `mimo-v2.6-flash` and `Gemma-4-31B` all have
reasoning enabled by default and spend their entire output budget on it, returning nothing in
the answer field; all four need `think: false`. `think` unset does not mean off — it means the
model decides. Per-model settings are in
[../docs/CONFIG_SETTINGS.md](../docs/CONFIG_SETTINGS.md).

**Single runs.** Every model was patched once. Temperature 0 is deterministic only within a
backend session — Qwen3.8-27B produced two materially different patches across restarts, one
of which compiled and one of which did not.
