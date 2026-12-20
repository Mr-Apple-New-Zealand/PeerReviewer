# AI Model Performance Metrics

> **Branch:** `main` &nbsp;·&nbsp; **Commit:** `541b2b0` &nbsp;·&nbsp; **Run:** #243


## Score
Total: 70 Found / 0 Partial / 0 Missed out of 70 issues (100.0% Found)

> **⚠ Spot-check: 1 row(s) rated Found (M1) name a target absent from the review. Adjusted: 69 Found (98.6%).**
>
> *Re-checked on 2026-12-20 with corrected spot-check rules. The run itself credited `M1`; no line of the review raises that defect. It also flagged `CF9` as a mis-credit; the review does raise it, in words without punctuation, and the check now allows for that. See "The spot-check corrections" in SUMMARY.md.*

Scorer grounding: enforce mode, 0 row(s) downgraded for unsupported evidence

## Review Performance
**Model:** `Muse-Glimmer-1.5-30B-imatrix:Q4_K_S`

| Metric | Value |
|--------|-------|
| Total time | 12m 28s |
| Model load time | 4.5s |
| Inference time | 12m 23s |
| Sampler | temp 0.0, top_p (model default), top_k (model default) |
| Reasoning | system (model default), think (model default) |
| Prompt tokens | 10,605 |
| Output tokens | 29,840 of 40,000 limit |
| Answer / reasoning split | 54,129 chars answer, 79,697 chars reasoning |
| Output speed | 40.3 tok/s |
| Prompt speed | 3198.2 tok/s |
| Context window | 65,536 tokens |
| Context utilization | 61.7% |
| Content truncated | No |
| Completed naturally | Yes |

## Scoring Performance
**Model:** `Qwen3-Coder-30B-imatrix:Q3_K_M`

| Metric | Value |
|--------|-------|
| Total time | 43.2s |
| Model load time | 3.5s |
| Prompt tokens | 17,654 |
| Output tokens | 4,963 |
| Output speed | 134.5 tok/s |
| Prompt speed | 6546.4 tok/s |
| Completed naturally | Yes |

## Combined
| Metric | Value |
|--------|-------|
| Review + scoring time | 13m 11s |
