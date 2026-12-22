# Muse-Glimmer-30B against Muse-Glimmer-1.5-30B

A side-by-side of the two models on the PeerReviewer benchmark: the same deliberately flawed C#
application (`SampleBankingApp/`), the same 70 seeded defects (`ISSUES.md`), and the same three
roles. Both were run as the `imatrix:Q4_K_S` quantisation on the same Ollama host.

## Verdict

**1.5 is a much better reviewer, one marker better as a patcher, and level as a scorer.**

| Role | Muse-Glimmer-30B (1.0) | Muse-Glimmer-1.5-30B | Winner |
|---|---|---|---|
| **Reviewer** — finds the defects | 63 of 70, 85% precision, 4m 37s | **69 of 70, 98% precision**, 12m 28s | **1.5**, clearly, at 2.7 times the time |
| **Patcher** — fixes them | 39 of 41 markers, compiles, 8m 0s | 40 of 41 markers, compiles, 6m 12s | 1.5, by one marker — but only at `think: high` |
| **Scorer** — grades a review | 100.0%, 0 ungrounded, 266s | 100.0%, 0 ungrounded, 285s | Level |

- **Switch to 1.5 for reviewing.** Its review is level with the hosted models and is the joint best
  local review measured, with `Qwen4-35B-A3B`, which is six times quicker. 1.0's review needed checking; roughly one claim in seven did not hold.
- **There is little reason to switch for patching, and none for scoring.** 1.5 clears one more
  marker, but it adds a setting that can break the patch if it is wrong. The scorer results are
  the same.
- **1.5 is harder to run.** It needs a pre-release Ollama build, and its memory footprint has
  not been measured, so it is not yet known whether it fits on a 32GB laptop as 1.0 does.

## Reviewer

Each model reviewed the application once at temperature 0, 65,536 context, a 40,000-token output
cap and `think` unset. The review was graded against the 70 seeded defects by
`Qwen3-Coder-30B`, then corrected by automated checks.

| | 1.0 | 1.5 |
|---|---|---|
| Adjusted Found, of 70 | 63 | **69** |
| Raw Found / Partial / Missed | 69 / 0 / 1 | 70 / 0 / 0 |
| Credits removed by the spot-check | 6 (`R3`, `N3`, `D5`, `CF9`, `N4`, `M1`) | 1 (`M1`) |
| Precision (checkable findings verified) | 85% (33 of 39) | **98% (39 of 40)** |
| Grounding downgrades | 1 (`E7`) | 0 |
| Citations past the end of a file | 0 of 110 | 0 of 284 |
| Review length | 15,533 characters | 54,129 characters |
| Reasoning returned | 34,921 characters | 79,697 characters |
| Output tokens, of 40,000 | 10,696 | 29,840 |
| Time | 4m 37s | 12m 28s |
| Rank among 33 reviewers | 18th | joint 2nd |

**Adjusted Found** is the number of defects credited, less those where a check showed the review
never mentioned the subject. **Precision** is the share of independently checkable findings that
survived that check.

What changed is thoroughness. 1.5 wrote a review three and a half times as long, with 284
source citations against 110, and did more than twice the reasoning to get there. The generation
speed is the same for both, about 40 tokens a second, so the extra eight minutes is all extra
output.

The 1.5 sheet was read by hand as well as checked, and the reading agrees with the checks at
69:

- **`M1` was rightly removed.** No row in the review says the fee rate and daily limit are
  constants that belong in configuration.
- **`CF9` holds.** The review says "No appsettings Production json exists". 1.5 writes every
  identifier without punctuation or backticks, so an earlier version of the check could not
  find the string `appsettings.Production` and removed the row.

The 1.0 sheet was not read in the same way, so its 63 rests on the automated checks alone.

**These figures were corrected on 2026-12-20.** Three faults in the spot-check were fixed that
day. 1.5 was first shown at 69, but for the wrong reasons: it had been credited with `M1`, which
it did not find, and denied `CF9`, which it did. Both are now right, so the total is the same
and is what the checks report. 1.0 lost `R3`, the overly long `GenerateJwtToken`, moving from
64 to 63; 1.5's review does say that method carries too many responsibilities. See the reviewer
summary.

1.5 used 75% of the output cap on this codebase. Anything larger needs `num_predict` raised, or
the review will be cut off.

## Patcher

Each model was asked to fix the defects and return the changed files. The patch is judged on two
things that involve no model: **markers**, 41 textual signatures of defects that should be gone,
and a **build** of the patched tree.

| | 1.0 (`think` unset) | 1.5 at `think: low` | 1.5 at `think: high` |
|---|---|---|---|
| Markers cleared, of 41 | 39 | 40 | 40 |
| Defects still present | `E7`, `CF9` | `CF9` | `R3` |
| Build | **compiles** | 1 error, does not compile | **compiles** |
| Peer review: resolved of detectable | 61 of 61 | 54 of 54 | 46 of 54 |
| Output tokens | 18,637 | 7,400 | 14,707 |
| Time | 8m 0s | 3m 21s | 6m 12s |
| Context / output cap | 65,536 / 40,000 | 65,536 / 40,000 | 131,072 / 100,000 |
| Rank among 33 patchers | 15th | — | 11th |

At `think: high`, 1.5 clears one more marker than 1.0 and also builds, on a fifth fewer tokens
and in three quarters of the time. The raised context and cap were a precaution; the run would
have fitted the defaults.

**The two fix different things.** 1.5 creates `appsettings.Production.json` (`CF9`) and adds
login rate limiting (`E7`), both of which 1.0 left out. 1.0 clears the marker for the overly
long `GenerateJwtToken` (`R3`), which 1.5 leaves in place. Both deal with the unenforced daily
transaction limit (`D8`).

**These figures were corrected on 2026-12-20.** An earlier version of this document showed 1.5
at 39 of 41 and said it left the daily limit unenforced. That came from a faulty `D8` marker;
1.5's patch calls `IsWithinDailyLimit` from `Transfer`. See the patcher summary.

**At `think: low`, 1.5 writes a patch that does not build.** `TransactionService.cs` uses
`SmtpException` without `using System.Net.Mail;`. This is one run at each level, so it shows
that the reasoning level can decide the build, not how often it does. 1.0 was not run at more
than one level, so it is not known whether it has the same sensitivity.

**The peer-review figures do not rank the two.** They were measured against different baselines
(61 detectable defects for 1.0, 54 for 1.5), and the 1.5 run that scored a perfect 54 of 54 is
the one that does not compile. Read the markers and the build.

## Scorer

Each model graded three synthetic reviews with known answers: one naming all 70 defects, one
naming none, and a decoy naming 16.

| | 1.0 | 1.5 |
|---|---|---|
| Score | 100.0% | 100.0% |
| Perfect review: Found of 70 | 70 | 70 |
| Null review: Missed of 70 | 70 | 70 |
| Decoy: named issues found, of 16 | 16 | 16 |
| Decoy: false credits, of 52 | 0 | 0 |
| Decoy: credited in total | 16 | 18 |
| Ungrounded rows | 0 | 0 |
| Misaligned rows | 0 | 1 |
| Time on the perfect review | 266.1s | 284.9s |
| Largest response | 10,132 tokens | 12,705 tokens |
| Rank among 33 scorers | 19th | 21st |

Both are flawless on accuracy. The two differences are cosmetic:

- **Decoy 18 against 16.** `ISSUES.md` records two defects twice under different categories.
  1.5 credits both copies and 1.0 credits one; the benchmark counts either as correct.
- **One misaligned row.** On `E3`, 1.5 shortened the reference description. The grade is right.

Neither is a reason to use either model as the scorer. `Qwen3-Coder-30B`, the incumbent, is as
accurate on this benchmark in 30 seconds.

1.5 ran with 131,072 context and a 100,000-token cap as a precaution. It did not need them.

## Running them

| | 1.0 | 1.5 |
|---|---|---|
| Ollama version | Ran on the release in use before the upgrade | **v0.40.25-rc0 or later** (pre-release) |
| Modelfile | `Modelfile.Muse-Glimmer-30B` | Needs `RENDERER glimmer-1.5` and `PARSER glimmer` |
| GGUF file name | No problem encountered | Must not contain a colon on that Ollama version |
| Weights on disk | 16.1 GB | Not measured |
| Resident at 64k context | 19.6 GB, measured | Not measured |
| Fits a 32GB laptop (about 20GB free) | Yes, tight | Not known |
| Generation speed | About 40 tokens/s | About 40 tokens/s |

**Reasoning level is the setting to watch on 1.5.** Ollama's renderer turns `think` into a
number the model was trained on: `low` is 8, `medium` 32, `high` 256, and **blank is 512, the
maximum**. That mapping was read from Ollama's source, not measured. The review and scorer
results above are at blank; the patch result is at `high`.

In the patch workflow, set the level with `patch_think`. `patch_reasoning` writes the word into
the system prompt instead, which suppresses the number the model expects.

## What this does not tell you

- **Each result is a single run.** Temperature 0 is deterministic only within one backend
  session; elsewhere in this benchmark the same input has produced materially different output
  across a server restart. Differences of under about five points are ties. The review gap,
  six points and thirteen points of precision, is larger than that.
- **The reasoning levels are not matched.** 1.0 ran at its default in every role. 1.5 ran at
  its maximum for review and scoring and at `high` for patching. How 1.5 reviews at a lower,
  faster level has not been measured.
- **1.5's memory footprint is unmeasured.** 1.0's small footprint is the main reason to pick it
  on a laptop. Until 1.5 is loaded and measured, that advantage cannot be assumed to carry over.
- **Vision was not tested.** 1.5 was built with a vision projector. Nothing here exercises it,
  and whether it loads correctly has not been checked.
- **1.5 has not been run on the Jira ticket analyst benchmark**, where 1.0 has results. See
  [TICKET_ANALYST_RESULTS.md](TICKET_ANALYST_RESULTS.md).
- **One codebase, seeded defects.** These results describe one C# web API with planted bugs.

## Sources

- Review: [../ai_code_review_results/SUMMARY.md](../ai_code_review_results/SUMMARY.md), and the
  `Muse-Glimmer-30B` and `Muse-Glimmer-1.5-30B` files beside it.
- Patch: [../ai_code_patcher/SUMMARY.md](../ai_code_patcher/SUMMARY.md). The `think: low` run's
  files are not in the repository; its figures are from workflow run 50540542017.
- Scorer: [../ai_qa_scorer_results/SUMMARY.md](../ai_qa_scorer_results/SUMMARY.md).
- Settings: [CONFIG_SETTINGS.md](CONFIG_SETTINGS.md).
- All roles together: [../OVERALL_SUMMARY.md](../OVERALL_SUMMARY.md).
