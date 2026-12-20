# AI Model Performance Metrics

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `9109360` &nbsp;·&nbsp; **Run:** #224


## Score
Total: 70 Found / 0 Partial / 0 Missed out of 70 issues (100.0% Found)

> **⚠ Spot-check: 3 row(s) rated Found (R3, N3, M1) name a target absent from the review. Adjusted: 67 Found (95.7%).**
>
> *Re-checked on 2026-12-20 with corrected spot-check rules. The run itself credited `R3`, `M1`; no line of the review raises those defects. See "The spot-check corrections" in SUMMARY.md.*

Scorer grounding: enforce mode, 0 row(s) downgraded for unsupported evidence

## Review Performance
**Model:** `kimi-k3:cloud`

| Metric | Value |
|--------|-------|
| Total time | 5m 22s |
| Model load time | 0.0s |
| Inference time | 5m 22s |
| Sampler | temp 0.0, top_p (model default), top_k (model default) |
| Reasoning | system (model default), think (model default) |
| Prompt tokens | 10,619 |
| Output tokens | 28,104 of 40,000 limit |
| Answer / reasoning split | 30,988 chars answer, 82,107 chars reasoning |
| Output speed | 0.0 tok/s |
| Prompt speed | 0.0 tok/s |
| Context window | 65,536 tokens |
| Context utilization | 59.1% |
| Content truncated | No |
| Completed naturally | Yes |

## Scoring Performance
**Model:** `Qwen3-Coder-30B-imatrix:Q3_K_M`

| Metric | Value |
|--------|-------|
| Total time | 37.1s |
| Model load time | 4.4s |
| Prompt tokens | 13,542 |
| Output tokens | 4,396 |
| Output speed | 144.5 tok/s |
| Prompt speed | 5939.9 tok/s |
| Completed naturally | Yes |

## Combined
| Metric | Value |
|--------|-------|
| Review + scoring time | 5m 60s |
