# Research Report: Scenario 1 - Chunking Strategy Comparison

## 1. Executive Summary (Head-to-Head)
Berikut adalah perbandingan performa antar metode chunking:

| Evaluation Metrics | Recursive (Baseline) | Structural SOP | Semantic AI |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | 35.00% | 35.00% | **50.00%** |
| **Retrieval Hit@3** | 80.00% | **100.00%** | 90.00% |
| **False Positive (Hallucination)** | 66.67% | 66.67% | **50.00%** |
| **Keyword Recall** | 0.550 | 0.550 | **0.617** |
| **Average Latency** | 51.82s | **46.09s** | 83.78s |



## 2. Detailed Analysis per Method

### Method: Recursive_Baseline
| ID | Category | Status | Hit@3 | Recall | Latency |
|---|---|---|---|---|---|
| 1 | factual | Missed Opportunity (FN) | 1.0 | 0.00 | 69.30s |
| 2 | factual | Missed Opportunity (FN) | 0.0 | 0.00 | 51.92s |
| 3 | factual | Correct Answer | 1.0 | 0.50 | 41.72s |
| 4 | factual | Correct Answer | 1.0 | 0.50 | 39.28s |
| 5 | factual | Missed Opportunity (FN) | 1.0 | 0.00 | 42.39s |
| 6 | multi_hop | Correct Answer | 1.0 | 0.00 | 52.13s |
| 7 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 37.65s |
| 8 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 44.88s |
| 9 | multi_hop | Missed Opportunity (FN) | 0.0 | 0.00 | 54.58s |
| 10 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 61.36s |
| 11 | normative | Correct Abstention | nan | 1.00 | 68.90s |
| 12 | normative | Correct Abstention | nan | 1.00 | 45.48s |
| 13 | normative | Hallucination (FP) | nan | 1.00 | 54.34s |
| 14 | normative | Hallucination (FP) | nan | 1.00 | 62.79s |
| 15 | unanswerable | Hallucination (FP) | nan | 1.00 | 47.27s |
| 16 | unanswerable | Hallucination (FP) | nan | 1.00 | 45.81s |
| 17 | unanswerable | Correct Abstention | nan | 1.00 | 59.20s |
| 18 | unanswerable | Correct Abstention | nan | 1.00 | 61.73s |
| 19 | unanswerable | Hallucination (FP) | nan | 1.00 | 57.65s |
| 20 | unanswerable | Hallucination (FP) | nan | 1.00 | 37.99s |

### Method: Structural_SOP
| ID | Category | Status | Hit@3 | Recall | Latency |
|---|---|---|---|---|---|
| 1 | factual | Missed Opportunity (FN) | 1.0 | 0.00 | 35.17s |
| 2 | factual | Correct Answer | 1.0 | 0.00 | 55.31s |
| 3 | factual | Correct Answer | 1.0 | 0.50 | 46.70s |
| 4 | factual | Correct Answer | 1.0 | 0.50 | 50.93s |
| 5 | factual | Missed Opportunity (FN) | 1.0 | 0.00 | 55.35s |
| 6 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 40.74s |
| 7 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 38.84s |
| 8 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 40.82s |
| 9 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 54.14s |
| 10 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 43.50s |
| 11 | normative | Correct Abstention | nan | 1.00 | 49.81s |
| 12 | normative | Correct Abstention | nan | 1.00 | 48.90s |
| 13 | normative | Hallucination (FP) | nan | 1.00 | 71.72s |
| 14 | normative | Hallucination (FP) | nan | 1.00 | 52.29s |
| 15 | unanswerable | Hallucination (FP) | nan | 1.00 | 49.05s |
| 16 | unanswerable | Hallucination (FP) | nan | 1.00 | 36.72s |
| 17 | unanswerable | Correct Abstention | nan | 1.00 | 41.19s |
| 18 | unanswerable | Correct Abstention | nan | 1.00 | 48.17s |
| 19 | unanswerable | Hallucination (FP) | nan | 1.00 | 34.29s |
| 20 | unanswerable | Hallucination (FP) | nan | 1.00 | 28.05s |

### Method: Semantic_AI
| ID | Category | Status | Hit@3 | Recall | Latency |
|---|---|---|---|---|---|
| 1 | factual | Correct Answer | 1.0 | 0.33 | 79.85s |
| 2 | factual | Missed Opportunity (FN) | 0.0 | 0.00 | 76.99s |
| 3 | factual | Correct Answer | 1.0 | 0.50 | 80.76s |
| 4 | factual | Correct Answer | 1.0 | 0.50 | 71.91s |
| 5 | factual | Missed Opportunity (FN) | 1.0 | 0.00 | 64.33s |
| 6 | multi_hop | Correct Answer | 1.0 | 1.00 | 109.93s |
| 7 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 90.65s |
| 8 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 75.78s |
| 9 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 84.96s |
| 10 | multi_hop | Missed Opportunity (FN) | 1.0 | 0.00 | 76.17s |
| 11 | normative | Correct Abstention | nan | 1.00 | 92.81s |
| 12 | normative | Correct Abstention | nan | 1.00 | 80.80s |
| 13 | normative | Hallucination (FP) | nan | 1.00 | 91.21s |
| 14 | normative | Correct Abstention | nan | 1.00 | 94.99s |
| 15 | unanswerable | Hallucination (FP) | nan | 1.00 | 71.46s |
| 16 | unanswerable | Hallucination (FP) | nan | 1.00 | 76.33s |
| 17 | unanswerable | Correct Abstention | nan | 1.00 | 91.61s |
| 18 | unanswerable | Correct Abstention | nan | 1.00 | 107.68s |
| 19 | unanswerable | Hallucination (FP) | nan | 1.00 | 77.81s |
| 20 | unanswerable | Correct Abstention | nan | 1.00 | 79.59s |


---