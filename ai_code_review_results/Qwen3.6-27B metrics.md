# AI Model Performance Metrics

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `67ece22` &nbsp;·&nbsp; **Run:** #211


## Score
Total: 70 Found / 0 Partial / 0 Missed out of 70 issues (100.0% Found)

> **⚠ Spot-check: 8 row(s) rated Found (R3, N3, D3, D6, D9, D10, CF9, N4) name a target absent from the review. Adjusted: 62 Found (88.6%).**
>
> *Re-checked on 2026-12-20 with corrected spot-check rules. The run itself credited `R3`, `D3`, `D6`; no line of the review raises those defects. See "The spot-check corrections" in SUMMARY.md.*

Scorer grounding: enforce mode, 0 row(s) downgraded for unsupported evidence

## Review Performance
**Model:** `Qwen3.6-27B:Q4_K_S`

| Metric | Value |
|--------|-------|
| Total time | 3m 15s |
| Model load time | 5.1s |
| Inference time | 3m 10s |
| Sampler | temp 0.0, top_p (model default), top_k (model default) |
| Reasoning | system (model default), think medium |
| Prompt tokens | 11,860 |
| Output tokens | 7,149 of 40,000 limit |
| Answer / reasoning split | 17,329 chars answer, 11,913 chars reasoning |
| Output speed | 38.5 tok/s |
| Prompt speed | 2524.4 tok/s |
| Context window | 65,536 tokens |
| Context utilization | 29.0% |
| Content truncated | No |
| Completed naturally | Yes |

## Scoring Performance
**Model:** `Qwen3-Coder-30B-imatrix:Q3_K_M`

| Metric | Value |
|--------|-------|
| Total time | 34.2s |
| Model load time | 4.1s |
| Prompt tokens | 9,373 |
| Output tokens | 4,478 |
| Output speed | 157.3 tok/s |
| Prompt speed | 6170.3 tok/s |
| Completed naturally | Yes |

## Combined
| Metric | Value |
|--------|-------|
| Review + scoring time | 3m 50s |
