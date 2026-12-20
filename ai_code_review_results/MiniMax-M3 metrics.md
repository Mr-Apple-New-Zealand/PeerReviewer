# AI Model Performance Metrics

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `8d031ac` &nbsp;·&nbsp; **Run:** #235


## Score
Total: 70 Found / 0 Partial / 0 Missed out of 70 issues (100.0% Found)

> **⚠ Spot-check: 2 row(s) rated Found (R3, M1) name a target absent from the review. Adjusted: 68 Found (97.1%).**
>
> *Re-checked on 2026-12-20 with corrected spot-check rules. The run itself credited `R3`, `M1`; no line of the review raises those defects. See "The spot-check corrections" in SUMMARY.md.*

Scorer grounding: enforce mode, 0 row(s) downgraded for unsupported evidence

## Review Performance
**Model:** `minimax-m3:cloud`

| Metric | Value |
|--------|-------|
| Total time | 1m 55s |
| Model load time | 0.0s |
| Inference time | 1m 55s |
| Sampler | temp 0.0, top_p (model default), top_k (model default) |
| Reasoning | system (model default), think (model default) |
| Prompt tokens | 10,688 |
| Output tokens | 12,497 of 40,000 limit |
| Answer / reasoning split | 29,504 chars answer, 22,382 chars reasoning |
| Output speed | 0.0 tok/s |
| Prompt speed | 0.0 tok/s |
| Context window | 65,536 tokens |
| Context utilization | 35.4% |
| Content truncated | No |
| Completed naturally | Yes |

## Scoring Performance
**Model:** `Qwen3-Coder-30B-imatrix:Q3_K_M`

| Metric | Value |
|--------|-------|
| Total time | 41.5s |
| Model load time | 4.6s |
| Prompt tokens | 12,783 |
| Output tokens | 5,053 |
| Output speed | 145.5 tok/s |
| Prompt speed | 6023.4 tok/s |
| Completed naturally | Yes |

## Combined
| Metric | Value |
|--------|-------|
| Review + scoring time | 2m 37s |
