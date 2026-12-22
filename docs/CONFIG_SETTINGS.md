# Configuration settings

Per-model settings and footprints for the PeerReviewer benchmark.

## Model footprints

Weights are the on-disk size reported by the Ollama host. Resident is weights
plus the KV cache at `num_ctx: 65536`, computed from each model's own
architecture metadata rather than estimated - the calculation reproduces the two
figures that were measured by hand (`Qwen3.5-9B` and `Muse-Glimmer-30B`) to
within 0.1 GB.

The GGUF column is the source file each Ollama model was built `FROM`; the tag
is what you actually pull and run.


| Model              | Source GGUF                                   | Ollama tag                             | Weights | Resident @64k | Cloud hosted |
| ------------------ | --------------------------------------------- | -------------------------------------- | ------- | ------------- | ------------ |
| `MiniMax-M3`       | n/a - hosted API                              | `minimax-m3:cloud`                     | n/a     | n/a           | yes          |
| `hy4`              | n/a - hosted API                              | `hy4:cloud`                            | n/a     | n/a           | yes          |
| `inkling-2-small`  | n/a - hosted API                              | `inkling-2-small:cloud`                | n/a     | n/a           | yes          |
| `claude-opus-5`    | n/a - hosted API                              | `claude-opus-5`                        | n/a     | n/a           | yes          |
| `kimi-k3.1-pro`    | n/a - hosted API                              | `kimi-k3.1-pro:cloud`                  | n/a     | n/a           | yes          |
| `claude-sonnet-5`  | n/a - hosted API                              | `claude-sonnet-5`                      | n/a     | n/a           | yes          |
| `kimi-k3`          | n/a - hosted API                              | `kimi-k3`                              | n/a     | n/a           | yes          |
| `glm-5.2`          | n/a - hosted API                              | `glm-5.2`                              | n/a     | n/a           | yes          |
| `glm-5.3`          | n/a - hosted API                              | `glm-5.3:cloud`                        | n/a     | n/a           | yes          |
| `glm-5.4`          | n/a - hosted API                              | `glm-5.4:cloud`                        | n/a     | n/a           | yes          |
| `mimo-v2.6-flash`  | n/a - hosted API                              | `mimo-v2.6-flash:cloud`                | n/a     | n/a           | yes          |
| `mimo-v2.6-pro`    | n/a - hosted API                              | `mimo-v2.6-pro:cloud`                  | n/a     | n/a           | yes          |
| `deepseek-v4.1-flash` | n/a - hosted API                           | `deepseek-v4.1-flash:cloud`            | n/a     | n/a           | yes          |
| `mistral-large-4`  | n/a - hosted API                              | `mistral-large-4:cloud`                | n/a     | n/a           | yes          |
| `ergo`             | n/a - hosted API                              | `ergo:cloud`                           | n/a     | n/a           | yes          |
| `Qwen3.5-122B`     | Qwen3.5-122B-A10B-f16-imatrix:Q4_K_S.gguf     | `Qwen3.5-122B-imatrix:Q4_K_S`          | 69.7 GB | 76.1 GB       | no           |
| `Qwen3.6-27B`      | Qwen3.6-27B-f16:Q4_K_S.gguf                   | `Qwen3.6-27B:Q4_K_S`                   | 15.8 GB | 33.3 GB       | no           |
| `Muse-Glimmer-30B` | Muse-Glimmer-30B-imatrix:Q4_K_S               | `Muse-Glimmer-30B-imatrix:Q4_K_S`      | 16.1 GB | **19.6 GB**   | no           |
| `Muse-Glimmer-1.5-30B` | Muse-Glimmer-1.5-30B-f16-imatrix:Q4_K_S.gguf | `Muse-Glimmer-1.5-30B-imatrix:Q4_K_S` | not measured | not measured | no |
| `Qwen3.8-27B`      | Qwen3.8-27B-f16-imatrix:Q4_K_S.gguf           | `Qwen3.8-27B-imatrix:Q4_K_S`           | 15.8 GB | 33.3 GB       | no           |
| `Qwen4-35B-A3B`    | Qwen4-35B-A3B-f16-imatrix:Q4_K_S.gguf         | `Qwen4-35B-A3B-imatrix:Q4_K_S`         | not measured | not measured | no |
| `gpt-oss-120B`     | gpt-oss-120B-f16.gguf                         | `gpt-oss:120b`                         | 65.4 GB | 70.2 GB       | no           |
| `Qwen3-Coder-Next` | Qwen3-Coder-Next-f16-imatrix:Q5_K_S.gguf      | `Qwen3-Coder-Next-imatrix:Q5_K_S`      | 55.0 GB | 61.4 GB       | no           |
| `MiniMax-M2.7`     | MiniMax-M2.7-bf16:Q3_K_S.gguf                 | `MiniMax-M2.7:Q3_K_S`                  | 98.7 GB | 115.3 GB      | no           |
| `Qwen3.5-4B`       | Qwen3.5-4B-f16-imatrix:Q5_K_S.gguf            | `Qwen3.5-4B-imatrix:Q5_K_S`            | 3.0 GB  | 11.6 GB       | no           |
| `Gemma-4-31B`      | Gemma-4-31B-it-f16-imatrix:Q4_K_M.gguf        | `Gemma-4-31B-it-imatrix:Q4_K_M`        | 18.7 GB | **22.7** ¹    | no           |
| `Qwen3.5-9B`       | Qwen3.5-9B-f16-imatrix:Q4_K_S.gguf            | `Qwen3.5-9B-imatrix:Q4_K_S`            | 5.4 GB  | **14.0 GB**   | no           |
| `Qwen3-Coder-30B`  | Qwen3-Coder-30B-imatrix:Q3_K_M                | `Qwen3-Coder-30B-imatrix:Q3_K_M`       | 14.7 GB | 21.2 GB       | no           |
| `Devstral-2-123B`  | Devstral-2-123B-Instruct-2512-f16:Q4_K_M.gguf | `Devstral-2-123B-Instruct-2512:Q4_K_M` | 74.9 GB | 98.5 GB       | no           |
| `Qwen3-32B`        | Qwen3-32B-f16-imatrix:Q4_K_M.gguf             | `Qwen3-32B-imatrix:Q4_K_M`             | 19.8 GB | 36.9 GB       | no           |
| `Qwen3.5-2B`       | Qwen3.5-2B-f16-imatrix:Q4_K_S.gguf            | `Qwen3.5-2B-imatrix:Q4_K_S`            | 1.2 GB  | 4.4 GB        | no           |
| `Codestral-22B`    | Codestral-22B-f16-imatrix:Q4_K_S.gguf         | `Codestral-22B-imatrix:Q4_K_S`         | 12.7 GB | 27.7 GB       | no           |
| `Qwen3.5-0.8B`     | Qwen3.5-0.8B-f16-imatrix:Q4_K_S.gguf          | `Qwen3.5-0.8B-imatrix:Q4_K_S`          | 0.5 GB  | 3.7 GB        | no           |


**Bold** figures were measured directly; the rest are computed.

¹ `Gemma-4-31B` uses sliding-window attention with a 1,024-token window, and its
metadata reports no `head_count_kv`, so the formula above does not apply. Its KV
cache does not grow with context the way the others do, and the real figure will
be well below what a naive calculation gives. It needs measuring by loading the
model and reading `/api/ps`.

**Now measured: 22.68 GB at num_ctx 49152**, with the vision projector imported
(run 52, 2026-09-29). Weights are 18.7 GB and the vision encoder ~1.1 GB, so cache
and overhead come to roughly 2.9 GB — against the ~14 GiB a uniform 60-layer model
would need at that context. The prediction that the real figure would be far below
a naive calculation was right, by a factor of about five. The figure in the table
is at 49152, not the 65536 the rest of the column uses; the difference is small
here because only the global layers hold a context-length cache.

Confirmed from `ollama show` on 2026-09-29: architecture `gemma4`, 30.7B
parameters, **context length 262144** — so no benchmark setting will come near its
trained window. Its capabilities are `completion`, `tools` and `thinking`, and
**not `vision`**. That is fine for the judge role, which never receives images, but
as an analyst it would score 0 on C11, C12 and C13 — 35 of 195 checkpoints. Adding
vision would mean rebuilding with the mmproj projector as a second `FROM` line, the
way the Qwen3-VL Modelfiles do.

### What the numbers show

**The KV cache, not the weights, decides what fits.** `Muse-Glimmer-30B` and
`Qwen3.8-27B` have almost identical weights - 16.1 GB against 15.8 GB - and
differ by **13.7 GB** resident, because Muse needs 3.5 GB of KV cache at 64k
where Qwen3.8 needs 17.4 GB. That single fact is why Muse-Glimmer is the only
sub-20GB model in the benchmark that produced a patch which compiles.

**Small models are dominated by their cache.** `Qwen3.5-4B` is 3.0 GB of weights
and 11.6 GB resident; `Qwen3.5-0.8B` is 0.5 GB and 3.7 GB. Below about 9B, the
context window costs more than the model does.

**Halving the context roughly halves the gap.** The 27B Qwen models need ~33 GB
at 64k and about 20 GB at 16k. Where a review fits in 16k, that is the difference
between a server and a laptop.

## Sampler settings

Every model received `num_ctx: 65536`, `num_predict: 40000` and `temperature: 0`,
except where a row below says otherwise. `think` is blank where the request
omitted it, so the model's own Modelfile applied.

```text
Model name                           | num_ctx | num_predict | think  | temperature
------------------------------------------------------------------------------------------------------------------
claude-opus-5                        | 65536   | 40000       | blank  | 0          
claude-sonnet-5                      | 65536   | 40000       | blank  | 0          
Codestral-22B-imatrix:Q4_K_S         | 65536   | 40000       | blank  | 0          
deepseek-v4.1-flash:cloud            | 65536   | 40000 ✦     | blank  | 0          
Devstral-2-123B-Instruct-2512:Q4_K_M | 65536   | 40000       | blank  | 0          
Gemma-4-31B-it-imatrix:Q4_K_M        | 65536   | 40000       | blank  | 0          
glm-5.2                              | 65536   | 40000       | blank  | 0        
glm-5.4:cloud                        | 65536   | 100000 §    | blank  | 0          
gpt-oss:120B                         | 65536   | 40000       | blank  | 0          
hy4:cloud                            | 65536   | 100000 †    | false  | 0          
inkling-2-small:cloud                | 65536   | 40000 ‡     | blank  | 0          
Kimi-k3                              | 65536   | 40000       | blank  | 0        
kimi-k3.1-pro:cloud                  | 65536   | 100000 *    | blank  | 0          
mimo-v2.6-flash:cloud                | 65536   | 100000 ¶    | false ¶| 0          
mimo-v2.6-pro:cloud                  | 65536   | 100000 ◈    | blank ◈| 0          
MiniMax-M2.7:Q3_K_S                  | 65536   | 40000       | blank  | 0          
minimax-m3:cloud                     | 65536   | 40000       | blank  | 0          
mistral-large-4:cloud                | 65536   | 40000 ✧     | blank  | 0          
ergo:cloud                           | 65536   | 131072 ✜    | low    | 0          
Muse-Glimmer-30B-imatrix:Q4_K_S      | 65536   | 40000       | blank  | 0          
Muse-Glimmer-1.5-30B-imatrix:Q4_K_S  | 65536 ♦ | 40000 ♦     | blank ♦| 0          
Qwen3-32B-imatrix:Q4_K_M             | 65536   | 40000       | blank  | 0          
Qwen3-Coder-30B-imatrix:Q3_K_M       | 65536   | 40000       | blank  | 0          
Qwen3-Coder-Next-imatrix:Q5_K_S      | 65536   | 40000       | blank  | 0          
Qwen3.5-0.8B-imatrix:Q4_K_S          | 65536   | 40000       | false  | 0          
Qwen3.5-2B-imatrix:Q4_K_S            | 65536   | 40000       | false  | 0          
Qwen3.5-4B-imatrix:Q5_K_S            | 65536   | 40000       | false  | 0          
Qwen3.5-9B-imatrix:Q4_K_S            | 65536   | 40000       | false  | 0          
Qwen3.5-122B-imatrix:Q4_K_S          | 65536   | 40000       | blank  | 0          
Qwen3.6-27B:Q4_K_S                   | 65536   | 40000       | medium | 0          
Qwen3.8-27B-imatrix:Q4_K_S           | 65536   | 40000       | medium | 0          
Qwen4-35B-A3B-imatrix:Q4_K_S         | 65536   | 40000 ✪     | blank  | 0          
```

**\* `kimi-k3.1-pro` does not complete at `num_predict: 40000`.** With `think`
blank its reasoning stays on and counts against the output cap. The values that
produced the recorded results, by role:

| Role     | num_predict | What happened at 40000                                       | Tokens used at the raised cap |
| -------- | ----------- | ------------------------------------------------------------ | ----------------------------- |
| Reviewer | 100000      | No review at all: 184,944 characters of reasoning, then `length` | 48,297                    |
| Patcher  | 64000       | Cut off after 7 of 13 files; the fragment does not compile   | 57,789                        |
| Scorer   | 100000      | Not tried                                                    | 10,269 (largest of three)     |

The patcher's 57,789 is 90% of its cap, so a repeat run could truncate; raise it
to 100000 if that happens. Leave the reviewer's temperature field at `0` when
dispatching - the review workflow defaults to 0.3 when it is left blank, and the
first `kimi-k3.1-pro` review went out at that value and had to be repeated.

**† `hy4` needs `think: false`.** With
`think` blank and `num_predict: 40000` the patcher spent all 40,000 tokens on
reasoning and returned no file blocks. Every recorded run therefore used
`think: false`, with `num_predict` raised to 100000 at the same time:

| Role     | think | num_predict | temperature | Tokens used               |
| -------- | ----- | ----------- | ----------- | ------------------------- |
| Reviewer | false | 100000      | 0           | 18,139                    |
| Patcher  | false | 100000      | 0           | 8,419                     |
| Scorer   | false | 100000      | 0           | 4,945 (largest of three)  |

No role came near the default 40,000 once reasoning was off, so the raised cap
was a precaution rather than a requirement; `think: false` is the setting that
matters. The first `hy4` review went out at 0.3, the same blank-field default
that caught `kimi-k3.1-pro`; it was repeated at 0 and the figures above are
from that run.

**‡ `inkling-2-small` runs at the defaults, but the patcher and scorer were given
more room.** The review used the benchmark's 40,000; the other two roles were
dispatched with 100000 as a precaution. `think` was blank in every role, which
leaves reasoning to the model; where it was recorded (review and scorer) it came
back in the separate reasoning field, not in the answer:

| Role     | think | num_predict | temperature | Tokens used               |
| -------- | ----- | ----------- | ----------- | ------------------------- |
| Reviewer | blank | 40000       | 0           | 36,678                    |
| Patcher  | blank | 100000      | 0           | 36,859                    |
| Scorer   | blank | 100000      | 0           | 11,040 (largest of three) |

Every role fitted under 40,000, but the reviewer and patcher only just: both
used 92% of it. Raise `num_predict` to 64000 for those two roles on a repeat run,
because a response cut off at the cap is still scored as though it had finished.

**§ `glm-5.4` runs with `think` blank, but needs a raised output cap.** Its
reasoning comes back in the separate reasoning field, so it needs none of the
`think: false` that `glm-5.3` does:

| Role     | think | num_predict | temperature | Tokens used               |
| -------- | ----- | ----------- | ----------- | ------------------------- |
| Reviewer | blank | 100000      | 0           | 21,718                    |
| Patcher  | blank | 128000      | 0           | 46,436                    |
| Scorer   | blank | 40000       | 0           | 21,179 (largest of three) |

The patch would not have fitted the default 40,000, so raise `patch_num_predict`;
64000 would have been enough on this run and 128000 is what was used. The
scorer's largest response fits 40,000 but is 88% of the scorer workflow's own
default of 24,000, so keep `num_predict` at 40000 or above there too. The
review fitted the default 40,000; its raised cap was a precaution.

**¶ `mimo-v2.6-flash` needs `think: false` as a patcher, and only as a patcher.** With
`think` blank and `num_predict: 100000` the patcher spent all 100,000 tokens on
reasoning and returned an empty answer. It was not short of room: after a real
plan, the reasoning repeats one passage about 1,430 times, so a larger cap would
not help. The scorer ran cleanly with `think` blank:

| Role     | think | num_predict | temperature | Tokens used               |
| -------- | ----- | ----------- | ----------- | ------------------------- |
| Reviewer | false | 100000      | 0           | 9,586 (recorded)          |
| Patcher  | blank | 100000      | 0           | 100,000, no patch         |
| Patcher  | false | 100000      | 0           | 9,083 (recorded)          |
| Scorer   | blank | 24000       | 0           | 6,538 (largest of three)  |

The patch fitted the default 40,000 with room to spare once reasoning was off.
The review was run with `think: false` as a precaution after the patch failure;
it was not tried with `think` blank, so it is not known whether that role needs
the setting. Both the review and the patch fitted the default 40,000.

**◈ `mimo-v2.6-pro` patches with `think` blank but needs a raised output cap, and reviews
only at `think: low`.** Its reasoning is long: the patch used 84% of a 100,000
cap, almost all of it reasoning, so raise `num_predict` to 128000 on a repeat
run. The review took three attempts:

| Role     | think | num_predict | temperature | Tokens used                                    |
| -------- | ----- | ----------- | ----------- | ---------------------------------------------- |
| Patcher  | blank | 100000      | 0           | 83,709 (recorded)                              |
| Scorer   | blank | 24000       | 0           | 5,732 (largest of three)                       |
| Reviewer | blank | 128000      | 0           | 128,000, all reasoning, no review              |
| Reviewer | false | 100000      | 0           | 100,000, cut off repeating one block of rows   |
| Reviewer | low   | 128000      | 0           | 21,744 (recorded)                              |

The `think: false` review wrote eight of its ten sections and then repeated 18
rows about 100 times until the cap, so its scorecard is not recorded. That run
finished green: check `done_reason`, not the job status. At `think: low` the
review finished naturally and fitted the default 40,000.

**✦ `deepseek-v4.1-flash` runs at the defaults.** `think` was blank in all three roles and
its reasoning came back in the separate reasoning field. The reviewer and
patcher were given 100000 as a precaution and did not need it:

| Role     | think | num_predict | temperature | Tokens used               |
| -------- | ----- | ----------- | ----------- | ------------------------- |
| Reviewer | blank | 100000      | 0           | 20,344                    |
| Patcher  | blank | 100000      | 0           | 32,531                    |
| Scorer   | blank | 24000       | 0           | 6,412 (largest of three)  |

The patch used 81% of the default 40,000, so raise `num_predict` to 64000 on a
repeat run. The tag must end in `:cloud`: without the
suffix the workflow sends the request to the on-prem server, which returns a
404, and the run still finishes green with ERROR in every column.

**✜ `ergo` needs a different setting in each role, and reviews only at its ceiling.**
The settings that produced a valid result:

| Role     | think | num_predict | temperature | Tokens used               |
| -------- | ----- | ----------- | ----------- | ------------------------- |
| Reviewer | low   | 131072      | 0           | 114,717                   |
| Patcher  | blank | 100000      | 0           | 72,592                    |
| Scorer   | blank | 24000       | 0           | 11,359 (largest of three) |

At `patch_num_predict: 40000` it spends all 40,000 tokens on reasoning and returns
an empty answer. `patch_think: false` does not help: it generates the same 40,000
tokens and only the reasoning file disappears. Its patched tree is large enough
(58,316 characters against 33,798) that the pinned reviewer cannot be shown all
of it at 65,536 with 40,000 reserved for output, and the harness then stops
before the post-patch review. Set the patch workflow's `reviewer_num_ctx` input to
73728; it applies to the baseline review as well. The reviewer needs roughly
one more token of context per 2.5 characters of source. As a scorer it runs at
the defaults; its score (92.1%) is held down by paraphrased Notes, which no
setting here changes.

As a reviewer it completes only at `think: low` with `num_predict: 131072`, which
is the model's maximum output: the provider rejects anything larger with HTTP
400. With `think` blank at 100000 it returns nothing, and at `low` with 100000 the
review is cut off in its first section. The patcher also needs
`reviewer_num_ctx: 73728` on the patch workflow, as described above.

**✧ `mistral-large-4` runs at the defaults.** `think` was blank in all three roles and
its reasoning came back in the separate reasoning field. The patcher was given
100000 as a precaution and did not need it:

| Role     | think | num_predict | temperature | Tokens used               |
| -------- | ----- | ----------- | ----------- | ------------------------- |
| Reviewer | blank | 40000       | 0           | 21,406                    |
| Patcher  | blank | 100000      | 0           | 25,936                    |
| Scorer   | blank | 24000       | 0           | 15,245 (largest of three) |

The patch used 65% of the default 40,000, the review 54%, and the scorer's decoy
response 64% of its 24,000. The tag must end in `:cloud`.

**✪ `Qwen4-35B-A3B` ran at the defaults, with little headroom as a patcher.** `think`
was blank in all three roles, which is the model's `high` level, and its
reasoning came back in the separate reasoning field:

| Role     | think | num_predict | temperature | Tokens used               |
| -------- | ----- | ----------- | ----------- | ------------------------- |
| Reviewer | blank | 40000       | 0           | 16,079                    |
| Patcher  | blank | 40000       | 0           | 34,441                    |
| Scorer   | blank | 24000       | 0           | 5,095 (largest of three)  |

The patch used 86% of the 40,000 cap. For a local model the cap comes out of
`num_ctx`, so raise both together. Its other reasoning levels are xhigh, low and
off, and how Ollama's `think` values map onto them has not been tested. Its
weights and resident size have not been measured: read
`/api/ps` after a run. See `modelfiles/Modelfile.Qwen4-35B-A3B`.

**♦ `Muse-Glimmer-1.5-30B`'s result depends on its `think` level, and blank is not
off.** Ollama's `glimmer-1.5` renderer turns `think` into the number the model
was trained on: `low` = 8, `medium` = 32, `high` = 256, and **blank = 512, the
maximum**. That mapping is from Ollama's source. The row above is the review
run; the patcher and scorer were run differently:

| Role     | think | num_ctx | num_predict | Tokens used | Result                              |
| -------- | ----- | ------- | ----------- | ----------- | ----------------------------------- |
| Reviewer | blank | 65536   | 40000       | 29,840      | 69 adjusted, 12m 28s (recorded)     |
| Patcher  | low   | 65536   | 40000       | 7,400       | 40/41, does not compile             |
| Patcher  | high  | 131072  | 100000      | 14,707      | 40/41, compiles (recorded)          |
| Scorer   | blank | 131072  | 100000      | 12,705 (largest of three) | 100.0%, 0 ungrounded (recorded) |

The blank review run finished naturally with 79,697 characters of reasoning
returned in the separate reasoning field, and used 75% of the default cap, so
raise `num_predict` for anything larger than the benchmark codebase. A lower
`think` level was not tried for review or scoring.

The scorer's raised cap and context were a precaution and were not needed: its
largest response fitted the scorer's default 24,000. In the scorer workflow,
write the model as `Muse-Glimmer-1.5-30B-imatrix:Q4_K_S=none` to be sure no
`think` field is sent.

The patcher's `high` run fitted the default 40,000 cap with room to spare, so
the raised cap and context were a precaution; the two were raised together
because a larger `num_predict` alone shrinks the harness's input budget at
65536. Set the level with the workflow's `patch_think`. `patch_reasoning`
writes the word into the system prompt instead, which suppresses the
renderer's number.

It needs Ollama v0.40.25-rc0 or later and `RENDERER glimmer-1.5` /
`PARSER glimmer` in the Modelfile. The GGUF's file name must not contain a
colon on that Ollama version - see `modelfiles/Modelfile.Muse-Glimmer-1.5-30B`.



# Jira ticket analyst config details

Every row below is what a run actually used, not a suggestion. Results are in
[TICKET_ANALYST_RESULTS.md](TICKET_ANALYST_RESULTS.md); the per-material
recommendations are in its "Which model for which job" section.

**Temperature is per track, not per fleet**: the Instruct cards ask 0.7 and the
Thinking cards 1.0, and a single value cannot suit both. Thinking builds run at
**1.0** - at 0.3 they loop until `num_predict` runs out and return empty content,
which cost the 8B 9 of 54 cases and the 32B 3 of 54. Instruct builds run at
**0.3**, though that is now known to be wrong below 8B: the 4B-Instruct truncated
on 4 of 54 runs and the 2B-Instruct on 7 of 54. Use 0.7 for any new small Instruct
build. `--compare` ranks runs at different temperatures side by side and shows the
value in its own column.

**The `think` column is the Ollama reasoning level**, passed as `model=value` in
the workflow's `model` input. It is not the same thing for every model - see the
notes under the table.

```text
Model name                              | num_ctx | num_predict | temperature | think  | repeats
Qwen3.8-27B-imatrix-vision:Q4_K_S *1    | 65536   | 40960       | 1.0         | medium | 3
Qwen3.8-27B-imatrix-vision:Q4_K_S *1    | 65536   | 40960       | 1.0         | low    | 3
Muse-Glimmer-30B-imatrix:Q4_K_S         | 49152   | 16384       | 1.0         | n/a *2 | 3
Gemma-4-31B-it-imatrix:Q4_K_M           | 49152   | 16384       | 1.0         | blank  | 3
Qwen3-VL-32B-Thinking:Q5_K_M            | 49152   | 16384       | 1.0         | blank  | 3
Qwen3-VL-8B-Thinking-imatrix:Q4_K_M     | 49152   | 16384       | 1.0         | blank  | 3
Qwen3-VL-4B-Thinking-imatrix:Q5_K_M     | 49152   | 16384       | 1.0         | blank  | 3
Qwen3-VL-2B-Thinking-imatrix:Q5_K_S     | 49152   | 16384       | 1.0         | blank  | 3
Qwen3-VL-32B-Instruct-imatrix:Q4_K_M    | 32768   | 8192        | 0.3         | n/a    | 3
Qwen3-VL-8B-Instruct-imatrix:Q3_K_M     | 32768   | 8192        | 0.3         | n/a    | 3
Qwen3-VL-4B-Instruct-imatrix:Q4_K_M     | 32768   | 8192        | 0.3 *3      | n/a    | 3
Qwen3-VL-2B-Instruct-imatrix:Q4_K_M     | 32768   | 8192        | 0.3 *3      | n/a    | 3
Qwen2.5-VL-72B-Instruct:Q4_K_S          | 32768   | 8192        | 0.3         | n/a    | 3
Qwen2.5-VL-32B-Instruct:Q5_K_M          | 32768   | 8192        | 0.3         | n/a    | 3
Qwen2.5-VL-7B-Instruct-imatrix:Q4_K_S   | 32768   | 8192        | 0.3         | n/a    | 3
Qwen2.5-VL-3B-Instruct-imatrix:Q4_K_M   | 32768   | 8192        | 0.3         | n/a    | 3
Falcon-H1-Tiny-90M-Instruct:Q4_K_S      | 24576   | 2048        | 0.3         | n/a    | 3
claude-sonnet-5                         | n/a     | 8192        | not sent    | n/a    | 3
```

## Notes on the analyst settings

**\*1 Qwen3.8-27B needs `=medium` or `=low` explicitly, and the tag matters.**
Two rows because both were measured and they are different tools, not a better and
a worse setting: `=medium` wins on logs (82.0) and Sentry (56.5), `=low` wins on
screenshots (81.0) and makes a third fewer unsupported claims. Neither is
optional - this model's `reasoning_effort` **defaults to xhigh**, and
`JUDGE_DEFAULTS` only supplies `medium` when it is the *judge*. On the analyst path
`--think` defaults to blank, so left alone it reasons at xhigh and returns empty
content.

Note also that the analyst tag is **`Qwen3.8-27B-imatrix-vision:Q4_K_S`**, which is
a separate build from the judge of record `Qwen3.8-27B-imatrix:Q4_K_S`. Same base
weights; the analyst build has the mmproj vision projector and the judge build does
not. Do not overwrite the judge tag - seventeen ranked results depend on it. And do
not grade this model with the default judge: that is the same model, so use
`judge: claude-sonnet-5` and expect the run to land under "Not ranked".

**\*2 Muse-Glimmer ignores the `think` setting entirely.** Its card controls
reasoning with a `Reasoning strength: low|medium|high|xhigh` line in the *system
prompt*, which `Modelfile.Muse-Glimmer-30B` sets to `low`. Passing
`Muse-Glimmer-30B-imatrix:Q4_K_S=low` in the workflow is not an error and not a
setting - it is a no-op. To change it, edit the Modelfile and re-create the tag.

**\*3 0.3 is too low for these two and the figure is known.** The 4B-Instruct hit
`num_predict` on 4 of 54 runs, costing about 0.21 quality points; the 2B-Instruct
on 7 of 54, costing 1.5-2 points of its 25.3. Neither was re-run because both sit
far below the leaders, but a new Instruct build under 8B should use the card's 0.7.

**`num_ctx` is constrained, not chosen.** The largest case (C08) is ~17,700 tokens
and the pre-flight check requires `num_ctx - num_predict - 500` above that, so
32768/16384 fails outright. That is why the Thinking track runs 49152 and
Qwen3.8-27B runs 65536 against its 40960 budget. Going higher costs KV cache for no
benefit at these case sizes - except on Muse, where the cache is so small
(0.69 GiB at 49152) that context is nearly free.

## The judge

Hardcoded to **`Qwen3.8-27B-imatrix:Q4_K_S`** with `think=medium` and
`num_predict 40960`, supplied by `JUDGE_DEFAULTS` when the workflow's `judge`
input is blank. Without `think=medium` it reasons at xhigh and returns empty
content. It runs about **+2 generous** against `claude-sonnet-5` on every model
measured, including its own output, so the ranked scores are a couple of points
high in absolute terms while their relative ordering holds.

A Claude judge instead takes `num_predict` as its `max_tokens` and defaults to
**32768** (`CLAUDE_JUDGE_NUM_PREDICT`). The earlier fixed 16,000 was not enough for
C17 and silently lost two of three repeats.
