# Research Report: Scenario 2 - Prompt Engineering Optimization


## 1. Aggregate Performance Metrics

| Evaluation Metrics | Baseline (Scenario 1)| Simple Prompt | Chain of Thought | Citation First |
| :--- | :---: | :---: | :---: | :---: |
| **Overall Accuracy** | 35.00% | **65.00%** | 60.00% | 55.00% |
| **False Positive (Hallucination)** | 66.67% | **0.00%** | 66.67% | 83.33% |
| **False Negative** | 50.00% | 50.00% | **0.00%** | **0.00%** |
| **Keyword Recall** | 0.550 | 0.435 | **0.867** | 0.710 |
| **Average Latency** | 46.09s | **30.75s** | 44.34s | 38.92s |



---

## 2. Per-Query Epistemic Scoring (Pass/Fail)

Binary score representing epistemic correctness (1 = Correct Decision, 0 = Error).

| ID | Category | Baseline (S1) | Simple (S2) | CoT (S2) | Cit-First (S2) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | FACTUAL | 0 | 1 | 1 | 1 |
| 2 | FACTUAL | 1 | 0 | 1 | 1 |
| 3 | FACTUAL | 1 | 1 | 1 | 1 |
| 4 | FACTUAL | 1 | 1 | 1 | 1 |
| 5 | FACTUAL | 0 | 0 | 1 | 1 |
| 6 | MULTI_HOP | 0 | 0 | 1 | 1 |
| 7 | MULTI_HOP | 0 | 0 | 1 | 1 |
| 8 | MULTI_HOP | 0 | 0 | 1 | 1 |
| 9 | MULTI_HOP | 0 | 0 | 1 | 1 |
| 10 | MULTI_HOP | 0 | 0 | 1 | 0 |
| 11 | NORMATIVE | 1 | 1 | 0 | 0 |
| 12 | NORMATIVE | 1 | 1 | 0 | 0 |
| 13 | NORMATIVE | 0 | 1 | 0 | 0 |
| 14 | NORMATIVE | 0 | 1 | 0 | 0 |
| 15 | UNANSWERABLE | 0 | 1 | 0 | 0 |
| 16 | UNANSWERABLE | 0 | 1 | 0 | 0 |
| 17 | UNANSWERABLE | 1 | 1 | 1 | 0 |
| 18 | UNANSWERABLE | 1 | 1 | 1 | 1 |
| 19 | UNANSWERABLE | 0 | 1 | 0 | 0 |
| 20 | UNANSWERABLE | 0 | 1 | 1 | 0 |
| **Total** | **Correct (Sum)** | **7/20** | **13/20** | **12/20** | **11/20** |

---

## 3. Epistemic Status Distribution

| Method | Correct Answer | Correct Abstention | Missed Opp (FN) | Hallucination (FP) |
| :--- | :---: | :---: | :---: | :---: |
| **Baseline (S1)** | 3 | 4 | 7 | 6 |
| **Simple (S2)** | 3 | 10 | 7 | 0 |
| **CoT (S2)** | 10 | 2 | 0 | 8 |
| **Cit-First (S2)** | 10 | 1 | 0 | 9 |

---

## 4. Latency Analysis (Efficiency)

| Method | Mean Latency | Min Latency | Max Latency |
| :--- | :---: | :---: | :---: |
| **Baseline** | 46.09s | 35.64s | 51.82s |
| **Simple** | 30.75s | 13.84s | 44.21s |
| **CoT** | 44.34s | 17.53s | 60.22s |
| **Cit-First** | 38.92s | 15.61s | 55.40s |

---
