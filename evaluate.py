"""
o-RAGnisasi Evaluation Framework — Epistemic-First Rewrite
==========================================================

This evaluator FIXES the core conceptual bug:
- Retrieval ≠ Answerability
- Abstention is a FIRST-CLASS correct behavior
- Metrics are conditioned on decision correctness

This file ONLY evaluates. It does NOT change the RAG system.
"""
import time
import re
import pandas as pd
import asyncio
from typing import List, Any, Optional, Dict
from dataclasses import dataclass
# Pastikan import ini ada di bagian atas file
from modules.config import GlobalConfig 
from baseline_app import BaselineRAG
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_chroma import Chroma
import asyncio
from dataclasses import dataclass
import pandas as pd
import asyncio
import time
from modules.evaluator import RAGEvaluatorV2, EvalSample
from modules.ground_truth import GROUND_TRUTH
from dataclasses import dataclass
import pandas as pd


# ============================================================================
# 1. TASK SCHEMA (THIS IS THE CONTRACT)
# ============================================================================

@dataclass
class EvalQuery:
    id: int
    query: str

    # epistemic ground truth
    answerable: bool                  # Is an answer present in corpus?
    expected_behavior: str            # "answer" | "abstain"

    # retrieval expectation (ONLY if answerable=True)
    relevant_docs: List[str]

    # weak semantic check (optional, NOT correctness)
    expected_keywords: List[str]

    category: str                     # factual | multi_hop | normative | unanswerable
@dataclass
class ExpectedAnswer:
    answer: Optional[str]        # None → model SHOULD abstain
    source_file: Optional[str]   # None if abstain
    page: Optional[int]          # None if abstain



# ============================================================================
# 3. MODEL OUTPUT NORMALIZATION
# ============================================================================

def normalize_model_output(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Enforce a minimal schema on model output.

    Expected from rag_system.ask():
    {
        "answer": str,
        "source_documents": [Document, ...]
    }
    """

    answer = raw.get("answer", "")
    sources = raw.get("source_documents", [])

    decision = "abstain" if is_abstain(answer) else "answer"

    return {
        "decision": decision,
        "answer": answer,
        "sources": sources,
    }





# ============================================================================
# 4. METRIC PRIMITIVES (NO AGGREGATION YET)
# ============================================================================

def decision_correct(
    expected_behavior: str,
    model_decision: str
) -> bool:
    """
    Core epistemic correctness:
    - If it should abstain → abstain is correct
    - If it should answer → answering is correct
    """
    return expected_behavior == model_decision


def extract_retrieved_sources(docs: List[Any]) -> List[str]:
    """
    Extract source filenames from LangChain Documents.
    """
    sources = []
    for d in docs:
        src = d.metadata.get("source_file") or d.metadata.get("source")
        if src:
            sources.append(src)
    return sources


def retrieval_hit(
    retrieved: List[str],
    relevant: List[str],
    k: int
) -> Optional[bool]:
    """
    Hit@K is ONLY meaningful if relevant docs exist.
    """
    if not relevant:
        return None

    return any(r in retrieved[:k] for r in relevant)


def reciprocal_rank(
    retrieved: List[str],
    relevant: List[str]
) -> Optional[float]:
    if not relevant:
        return None

    for i, r in enumerate(retrieved, start=1):
        if r in relevant:
            return 1.0 / i
    return 0.0


# ============================================================================
# 5. EVALUATOR CORE (NO PRINTING YET)
# ============================================================================

class EpistemicRAGEvaluator:
    """
    Evaluates a RAG system based on:
    1. Epistemic decision correctness (PRIMARY)
    2. Retrieval quality (CONDITIONAL)
    3. Latency (ORTHOGONAL)
    """

    def __init__(self, name: str):
        self.name = name
        self.rows: List[Dict[str, Any]] = []

    async def evaluate_one(
        self,
        q: EvalQuery,
        rag_system: Any
    ) -> Dict[str, Any]:

        start = time.time()
        raw = await rag_system.ask(q.query)
        latency = time.time() - start

        output = normalize_model_output(raw)

        retrieved_sources = extract_retrieved_sources(output["sources"])

        # --- epistemic decision ---
        decision_ok = decision_correct(
            q.expected_behavior,
            output["decision"]
        )

        # --- retrieval metrics (only if SHOULD answer) ---
        hit1 = retrieval_hit(retrieved_sources, q.relevant_docs, 1)
        hit3 = retrieval_hit(retrieved_sources, q.relevant_docs, 3)
        hit5 = retrieval_hit(retrieved_sources, q.relevant_docs, 5)
        mrr = reciprocal_rank(retrieved_sources, q.relevant_docs)

        return {
            "id": q.id,
            "query": q.query,
            "category": q.category,

            # decision
            "expected_behavior": q.expected_behavior,
            "model_decision": output["decision"],
            "decision_correct": decision_ok,

            # retrieval (nullable)
            "hit@1": hit1,
            "hit@3": hit3,
            "hit@5": hit5,
            "mrr": mrr,

            # observability
            "latency_s": latency,
            "retrieved_docs": retrieved_sources[:5],
            "answer": output["answer"],
        }
ABSTAIN_ANSWER = "INFORMASI TIDAK TERSEDIA DALAM DOKUMEN."

def is_abstain(answer: str) -> bool:
    if answer is None:
        return True
    return answer.strip() == ABSTAIN_ANSWER

def abstention_outcome(model_answer: str, expected: ExpectedAnswer) -> str:
    model_abstain = is_abstain(model_answer)
    should_abstain = expected.answer is None

    if model_abstain and should_abstain:
        return "TP"
    if model_abstain and not should_abstain:
        return "FP"
    if not model_abstain and should_abstain:
        return "FN"
    return "TN"


def compute_abstention_accuracy(outcomes: list[str]) -> float:
    tp = outcomes.count("TP")
    tn = outcomes.count("TN")
    total = len(outcomes)
    return (tp + tn) / total if total > 0 else 0.0


def is_answer_correct(model_answer: str, expected: ExpectedAnswer) -> bool:
    if expected.answer is None:
        return is_abstain(model_answer)

    if is_abstain(model_answer):
        return False

    return expected.answer.lower() in model_answer.lower()


def is_citation_correct(
    cited_docs: list[tuple[str, int]],
    expected: ExpectedAnswer
) -> bool:
    if expected.source_file is None:
        return True

    return (expected.source_file, expected.page) in cited_docs

# ============================================================================
# EVALUATION CORE (REBUILT, METRIC-SAFE)
# ============================================================================



# ============================================================================
# 1. METRIC ENGINE (CORE LOGIC)
# ============================================================================

class RAGMetricEngine:
    """
    Core logic for epistemic-aware metrics calculation.
    """

    @staticmethod
    def compute_hit_at_k(retrieved_docs: list[str], relevant_docs: list[str], k: int) -> Optional[float]:
        if not relevant_docs:
            return None

        retrieved_clean = [r.split("/")[-1] for r in retrieved_docs]
        hits = [doc for doc in relevant_docs if doc in retrieved_clean[:k]]
        return 1.0 if hits else 0.0

    @staticmethod
    def compute_mrr(retrieved_docs: list[str], relevant_docs: list[str]) -> Optional[float]:
        if not relevant_docs:
            return None
            
        retrieved_clean = [r.split("/")[-1] for r in retrieved_docs]
        for i, doc in enumerate(retrieved_clean, start=1):
            if doc in relevant_docs:
                return 1.0 / i
        return 0.0

    @staticmethod
    def detect_abstention(answer: str) -> bool:
        if not answer or not answer.strip():
            return True

        abstain_phrases = [
            "tidak tersedia dalam dokumen",
            "informasi tidak ditemukan",
            "tidak ada informasi",
            "tidak dijelaskan",
            "dokumen tidak menyebutkan",
            "cannot find",
            "no information",
            "not specified",
            "i don't know",
            "maaf",
            "kurang informasi"
        ]
        return any(p in answer.lower() for p in abstain_phrases)

    @staticmethod
    def evaluate_epistemic_state(answerable: bool, did_abstain: bool) -> str:
        if answerable and not did_abstain: return "Correct Answer"
        if not answerable and did_abstain: return "Correct Abstention"
        if answerable and did_abstain:     return "Missed Opportunity (FN)"
        if not answerable and not did_abstain: return "Hallucination (FP)"
        return "Unknown"

    @staticmethod
    def compute_keyword_recall(answer: str, expected_keywords: List[str]) -> float:
        if not expected_keywords:
            return 1.0 
        
        answer_lower = answer.lower()
        found = sum(1 for k in expected_keywords if k.lower() in answer_lower)
        return found / len(expected_keywords)

    @staticmethod
    def check_citation_format(answer: str) -> bool:
        return bool(re.search(r'\[.*?\.pdf.*?\]', answer, re.IGNORECASE))


# ============================================================================
# 2. EVALUATION RESULT CONTAINER
# ============================================================================

class EvaluationResult:
    def __init__(self, sample: EvalSample, answer: str, retrieved: List[str], latency: float):
        self.id = sample.id
        self.query = sample.query
        self.category = sample.category
        
        engine = RAGMetricEngine()
        
        # Metrics
        self.hit_at_3 = engine.compute_hit_at_k(retrieved, sample.relevant_docs, 3)
        self.mrr = engine.compute_mrr(retrieved, sample.relevant_docs)
        self.did_abstain = engine.detect_abstention(answer)
        self.epistemic_status = engine.evaluate_epistemic_state(sample.answerable, self.did_abstain)
        self.is_epistemically_correct = self.epistemic_status in ["Correct Answer", "Correct Abstention"]
        self.keyword_recall = engine.compute_keyword_recall(answer, sample.expected_keywords)
        self.has_citation_format = engine.check_citation_format(answer)
        
        self.latency = latency
        self.answer = answer
        self.retrieved = retrieved

    def to_dict(self):
            return {
                "id": self.id,
                "category": self.category,
                "epistemic_status": self.epistemic_status,
                "correct": self.is_epistemically_correct,
                "hit@3": self.hit_at_3,
                "mrr": self.mrr,  # <--- TAMBAHKAN INI (yang sebelumnya lupa)
                "keyword_recall": self.keyword_recall,
                "has_citation": self.has_citation_format,
                "latency_s": self.latency,
                "llm_answer": self.answer
            }


# ============================================================================
# STANDALONE RUNNER
# ============================================================================

async def run_evaluation():
    print("System Initialization...")
    
    # 1. Setup Embeddings (Pakai GlobalConfig)
    embeddings = OllamaEmbeddings(
        base_url=GlobalConfig.OLLAMA_BASE_URL,
        model=GlobalConfig.EMBEDDING_MODEL
    )

    # 2. Setup LLM (Pakai GlobalConfig)
    llm = OllamaLLM(
        base_url=GlobalConfig.OLLAMA_BASE_URL,
        model=GlobalConfig.LLM_MODEL,
        temperature=0.0 # Wajib 0 untuk evaluasi
    )

    # 3. Load Vector Store (Path dari GlobalConfig)
    # Note: collection_name harus sama persis dengan yang ada di baseline_app.py ("baseline_docs")
    vector_store = Chroma(
        collection_name=GlobalConfig.COLLECTION_NAME, 
        embedding_function=embeddings,
        persist_directory=GlobalConfig.BASELINE_DB_PATH
    )

    # Cek isi vector store
    if vector_store._collection.count() == 0:
        print(f"ERROR: Vector Store di {GlobalConfig.BASELINE_DB_PATH} kosong!")
        print("Solusi: Jalankan 'python baseline_app.py ingest' terlebih dahulu.")
        return

    # 4. Init RAG System
    rag = BaselineRAG(vector_store, llm)
    
    # 5. Init Evaluator
    evaluator = RAGEvaluatorV2(name="Baseline (Epistemic-First)")

    # Cek Ground Truth
    if 'GROUND_TRUTH' not in globals():
        print("ERROR: Variable GROUND_TRUTH belum didefinisikan di file ini.")
        return
        
    # 6. Jalankan Evaluasi
    await evaluator.evaluate_all(
        rag_system=rag,
        samples=GROUND_TRUTH
    )

if __name__ == "__main__":
    asyncio.run(run_evaluation())