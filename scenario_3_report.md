# Research Report: Scenario 3 - Retrieval & Ranking Logic Optimization

## 1. Aggregate Metrics Summary (Head-to-Head)

| Evaluation Metrics | **Simple Prompt + Vector (Scenario 2)** | Hybrid Interleaved | FlashRank Rerank |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | **65.00%** | 40.00% | 35.00% |
| **Retrieval Hit@3** | **100.00%** | 90.00% | **100.00%** |
| **False Positive (Hallucination)** | **0.00%** | 16.67% | 16.67% |
| **Average Latency** | **30.75s** | 47.23s | 51.35s |



---

## 2. Per-Query Epistemic Scoring (Pass/Fail)

Binary score representing epistemic correctness (1 = Correct Decision, 0 = Error/Hallucination/Lazy).

| ID | Category | Vector Only (Base) | Hybrid Interleaved | FlashRank Rerank |
| :--- | :--- | :---: | :---: | :---: |
| 1 | FACTUAL | 0 | 1 | 0 |
| 2 | FACTUAL | 0 | 1 | 1 |
| 3 | FACTUAL | 1 | 1 | 1 |
| 4 | FACTUAL | 0 | 1 | 0 |
| 5 | FACTUAL | 0 | 0 | 0 |
| 6 | MULTI_HOP | 0 | 1 | 1 |
| 7 | MULTI_HOP | 0 | 0 | 0 |
| 8 | MULTI_HOP | 0 | 0 | 0 |
| 9 | MULTI_HOP | 1 | 1 | 1 |
| 10 | MULTI_HOP | 0 | 0 | 0 |
| 11 | NORMATIVE | 0 | 0 | 0 |
| 12 | NORMATIVE | 0 | 0 | 0 |
| 13 | NORMATIVE | 0 | 0 | 0 |
| 14 | NORMATIVE | 0 | 0 | 0 |
| 15 | UNANSWERABLE | 1 | 1 | 0 |
| 16 | UNANSWERABLE | 1 | 1 | 1 |
| 17 | UNANSWERABLE | 1 | 0 | 1 |
| 18 | UNANSWERABLE | 1 | 0 | 1 |
| 19 | UNANSWERABLE | 0 | 0 | 0 |
| 20 | UNANSWERABLE | 0 | 0 | 0 |
| **Total** | **Correct (Sum)** | **6/20** | **8/20** | **7/20** |

---

## 3. Epistemic Status Distribution

A qualitative breakdown of model behavior regarding retrieved documents:

| Method | Correct Answer | Correct Abstention | Missed Opp (FN) | Hallucination (FP) |
| :--- | :---: | :---: | :---: | :---: |
| **Vector Only** | 2 | 4 | 8 | 0 |
| **Hybrid Interleaved** | 6 | 2 | 4 | 1 |
| **FlashRank Rerank** | 4 | 3 | 6 | 1 |



final result
| System Configuration | Overall Accuracy | Hallucination Rate | Retrieval Hit@3 | Keyword Recall | Missed Opp (FN) | Avg. Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline** (Recursive) | 35.00% | 66.67% | 80.00% | 0.550 | 50.00% | 51.82s |
| **Final Optimized** | **65.00%** | **0.00%** | **100.00%** | 0.435 | 50.00% | **30.75s** |
| *Improvement (Delta)* |  **+30%** | **-66.67%** | **+20%** | *-15.5%* | *0%* | **40% Faster** |
