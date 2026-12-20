# AI Model Performance Metrics

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `6ce8065` &nbsp;·&nbsp; **Run:** #245


## Score
Total: 61 Found / 0 Partial / 9 Missed out of 70 issues (87.1% Found)

> Zero Partial ratings — spot-check found no mis-credits, but worth a second look.

Scorer grounding: enforce mode, 9 row(s) downgraded for unsupported evidence (C6, L5, R3, N4, N5, M1, M3, M4, CF8)

## Review Performance
**Model:** `mimo-v2.6-flash:cloud`

| Metric | Value |
|--------|-------|
| Total time | 44.2s |
| Model load time | 0.0s |
| Inference time | 44.2s |
| Sampler | temp 0.0, top_p (model default), top_k (model default) |
| Reasoning | system (model default), think False |
| Prompt tokens | 11,097 |
| Output tokens | 9,586 of 100,000 limit |
| Answer / reasoning split | 37,113 chars answer, 0 chars reasoning |
| Output speed | 0.0 tok/s |
| Prompt speed | 0.0 tok/s |
| Context window | 65,536 tokens |
| Context utilization | 31.6% |
| Content truncated | No |
| Completed naturally | Yes |

## Scoring Performance
**Model:** `Qwen3-Coder-30B-imatrix:Q3_K_M`

| Metric | Value |
|--------|-------|
| Total time | 40.9s |
| Model load time | 4.0s |
| Prompt tokens | 14,938 |
| Output tokens | 4,954 |
| Output speed | 142.8 tok/s |
| Prompt speed | 6933.0 tok/s |
| Completed naturally | Yes |

## Combined
| Metric | Value |
|--------|-------|
| Review + scoring time | 1m 25s |
