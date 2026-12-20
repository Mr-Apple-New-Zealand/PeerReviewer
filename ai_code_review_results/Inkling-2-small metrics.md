# AI Model Performance Metrics

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `afe34f0` &nbsp;·&nbsp; **Run:** #242


## Score
Total: 70 Found / 0 Partial / 0 Missed out of 70 issues (100.0% Found)

> **⚠ Spot-check: 1 row(s) rated Found (R3) name a target absent from the review. Adjusted: 69 Found (98.6%).**
>
> *Re-checked on 2026-12-20 with corrected spot-check rules. The run itself credited `R3`; no line of the review raises that defect. See "The spot-check corrections" in SUMMARY.md.*

Scorer grounding: enforce mode, 0 row(s) downgraded for unsupported evidence

## Review Performance
**Model:** `inkling-2-small:cloud`

| Metric | Value |
|--------|-------|
| Total time | 59.2s |
| Model load time | 0.0s |
| Inference time | 59.2s |
| Sampler | temp 0.0, top_p (model default), top_k (model default) |
| Reasoning | system (model default), think (model default) |
| Prompt tokens | 13,594 |
| Output tokens | 36,678 of 40,000 limit |
| Answer / reasoning split | 52,380 chars answer, 74,864 chars reasoning |
| Output speed | 0.0 tok/s |
| Prompt speed | 0.0 tok/s |
| Context window | 65,536 tokens |
| Context utilization | 76.7% |
| Content truncated | No |
| Completed naturally | Yes |

## Scoring Performance
**Model:** `Qwen3-Coder-30B-imatrix:Q3_K_M`

| Metric | Value |
|--------|-------|
| Total time | 47.9s |
| Model load time | 4.1s |
| Prompt tokens | 19,014 |
| Output tokens | 5,202 |
| Output speed | 129.0 tok/s |
| Prompt speed | 5515.5 tok/s |
| Completed naturally | Yes |

## Combined
| Metric | Value |
|--------|-------|
| Review + scoring time | 1m 47s |
