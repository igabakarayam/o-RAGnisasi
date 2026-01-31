# o-RAGnisasi: Epistemic-First RAG Evaluation Framework

**o-RAGnisasi** is a research-driven evaluation framework for local Retrieval-Augmented Generation (RAG) systems. It focuses on **Epistemic Safety**: the ability of an AI system to recognize the boundaries of its own knowledge—knowing when to answer and, more importantly, when to abstain.

Developed as an AI/ML research portfolio, this project uses Indonesian Organizational SOPs as a domain to test the limits of small-scale LLMs (Llama 3.2 3B) in a resource-constrained local environment.

---

## The Research Philosophy
Standard RAG evaluation often focuses on "vibe-based" correctness. o-RAGnisasi introduces a three-layer epistemic audit:
1.  **Retrieval Integrity:** Ensuring the "eyes" of the system find the right needles in the haystack.
2.  **Epistemic Decisioning:** Measuring the "honesty" of the model (Abstention vs. Hallucination).
3.  **Context Connectivity:** Testing the model's ability to synthesize information across fragmented documents.

---

## Technical Stack
- **LLM:** Llama 3.2 (3B Parameters) via **Ollama**
- **Embeddings:** `nomic-embed-text`
- **Orchestration:** LangChain v0.3
- **Vector Store:** ChromaDB
- **Hardware Context:** Local Execution (AMD Ryzen 7, 16GB RAM)

---

## 3 Scenarios of Optimization

The project followed an iterative research roadmap, where each scenario solved a problem identified in the previous phase.

### Phase 1: Data Engineering (Chunking Strategy)
**Problem:** *Context Fragmentation*. Standard splitting cut through sentences, making the LLM "blind" to the hierarchy of SOPs.
-   **Experiment:** Compared **Recursive** (blind), **Structural** (header-aware), and **Semantic** (AI-driven) chunking.
-   **Finding:** Structural Chunking at 1000 tokens provided a 100% Retrieval Hit Rate, but the model remained "lazy" (High False Negatives).

### Phase 2: Cognitive Alignment (Prompt Engineering)
**Problem:** *Hallucination vs. Laziness*. Model either refused to answer even with data (Lazy) or made up facts when data was missing (Hallucinatory).
-   **Experiment:** Compared 4 strategies: **Baseline**, **Simple**, **Chain of Thought (CoT)**, and **Citation-First**.
-   **Finding:** A **"Complexity Paradox"** was discovered. For 3B models, complex prompts (CoT/Citation) increased hallucinations by 80%. The **Simple Prompt** achieved **0% Hallucination**, becoming the gold standard for honesty.

### Phase 3: Retrieval Logic (Hybrid & Ranking)
**Problem:** *Semantic Fog*. Pure vector search generalized technical terms, causing the LLM to miss specific technical details.
-   **Experiment:** Compared **Vector Only**, **Hybrid Interleaved** (BM25 + Vector), and **FlashRank Reranking**.
-   **Finding:** **Hybrid Interleaved** (with Round-Robin fusion) increased accuracy by 10% without increasing hallucinations. Cross-language rerankers (English-trained) were found to actively degrade performance on Indonesian documents.

---

## Final Results Summary

| Configuration | Epistemic Accuracy | Hallucination Rate | Retrieval Hit@3 | Avg Latency |
| :--- | :---: | :---: | :---: | :---: |
| **Initial Baseline** | 35.00% | 66.67% | 80.00% | 51.82s |
| **Optimized System** | **40.00%** | **16.67%** | **90.00%** | **47.23s** |

**The Winning Architecture:** 
> **Structural Chunking (1000 char) + Simple Instruction Prompt (Temp 0.0) + Hybrid Interleaved Retrieval.**

---

## Project Structure
```text
o-RAGnisasi/
├── data/                   # Raw PDF SOP Documents
├── modules/                # Core Research Engines
│   ├── config.py              # Centralized System Configuration
│   ├── evaluator.py           # Custom Epistemic Metric Engine
│   └── ground_truth.py        # Curated Dataset of 20 Evaluation Queries
├── scenarios/              # Experimental Scripts
│   ├── 1_chunking.py          # Data splitting experiments
│   ├── 2_prompting.py         # Cognitive/Prompting experiments
│   └── 3_retrieval.py         # Retrieval & Ranking optimization
├── vector_stores/          # Persisted ChromaDB instances
├── baseline_app.py            # Reference RAG Implementation
└── evaluate.py                # System-wide Evaluation Runner
```

---

## Quick Start

### 1. Prerequisites
Install Ollama and pull required models:
```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 2. Environment Setup
```bash
python -m venv venv
source venv/bin/activate  # .\venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 3. Run Experiments
Execute the research scenarios in order:
```bash
python scenarios/1_chunking.py
python scenarios/2_prompting.py
python scenarios/3_retrieval.py
```

---

## Key Engineering Insights
-   **Small Model Constraints:** LLMs with <7B parameters are highly sensitive to "Instruction Noise." Minimizing prompt complexity is key to safety.
-   **Custom Implementations:** Due to modularity shifts in LangChain v0.3, this project features custom implementations of **Interleaved Hybrid Fusion** and **Standardized Candidate Reranking** to ensure evaluation fairness.
-   **Language Bias:** Reranking models trained on English datasets (e.g., MS MARCO) can be counter-productive for Indonesian RAG systems.

---
*Developed by Abimanyu — AI/ML Research Portfolio for Apple Developer Academy 2025.*