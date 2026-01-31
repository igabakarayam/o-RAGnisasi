import time
import re
import pandas as pd
from typing import List, Any, Optional
from dataclasses import dataclass

@dataclass
class EvalSample:
    id: int
    query: str
    category: str
    answerable: bool
    relevant_docs: List[str]
    expected_keywords: List[str]

class RAGMetricEngine:
    # ... (Gunakan kode Metric Engine yang terakhir, hilangkan emoji sesuai request sebelumnya)
    @staticmethod
    def compute_hit_at_k(retrieved_docs, relevant_docs, k):
        if not relevant_docs: return None
        retrieved_clean = [r.split("/")[-1] for r in retrieved_docs]
        hits = [doc for doc in relevant_docs if doc in retrieved_clean[:k]]
        return 1.0 if hits else 0.0

    @staticmethod
    def compute_mrr(retrieved_docs, relevant_docs):
        if not relevant_docs: return None
        retrieved_clean = [r.split("/")[-1] for r in retrieved_docs]
        for i, doc in enumerate(retrieved_clean, start=1):
            if doc in relevant_docs: return 1.0 / i
        return 0.0

    @staticmethod
    def detect_abstention(answer):
        if not answer or not answer.strip(): return True
        abstain_phrases = ["tidak tersedia dalam dokumen", "informasi tidak ditemukan", "maaf", "i don't know"]
        return any(p in answer.lower() for p in abstain_phrases)

    @staticmethod
    def evaluate_epistemic_state(answerable, did_abstain):
        if answerable and not did_abstain: return "Correct Answer"
        if not answerable and did_abstain: return "Correct Abstention"
        if answerable and did_abstain:     return "Missed Opportunity (FN)"
        return "Hallucination (FP)"

    @staticmethod
    def compute_keyword_recall(answer, expected_keywords):
        if not expected_keywords: return 1.0
        found = sum(1 for k in expected_keywords if k.lower() in answer.lower())
        return found / len(expected_keywords)

    @staticmethod
    def check_citation_format(answer):
        return bool(re.search(r'\[.*?\.pdf.*?\]', answer, re.IGNORECASE))

class EvaluationResult:
    def __init__(self, sample: EvalSample, answer: str, retrieved: List[str], latency: float):
        self.id, self.query, self.category = sample.id, sample.query, sample.category
        engine = RAGMetricEngine()
        self.hit_at_3 = engine.compute_hit_at_k(retrieved, sample.relevant_docs, 3)
        self.mrr = engine.compute_mrr(retrieved, sample.relevant_docs)
        self.did_abstain = engine.detect_abstention(answer)
        self.epistemic_status = engine.evaluate_epistemic_state(sample.answerable, self.did_abstain)
        self.is_epistemically_correct = self.epistemic_status in ["Correct Answer", "Correct Abstention"]
        self.keyword_recall = engine.compute_keyword_recall(answer, sample.expected_keywords)
        self.has_citation_format = engine.check_citation_format(answer)
        self.latency, self.answer, self.retrieved = latency, answer, retrieved

    def to_dict(self):
        return {
            "id": self.id, "category": self.category, "epistemic_status": self.epistemic_status,
            "correct": self.is_epistemically_correct, "hit@3": self.hit_at_3, "mrr": self.mrr,
            "keyword_recall": self.keyword_recall, "has_citation": self.has_citation_format,
            "latency_s": self.latency, "llm_answer": self.answer
        }

class RAGEvaluatorV2:
    def __init__(self, name: str):
        self.name = name

    async def evaluate_single(self, rag_system, sample: EvalSample):
        print(f"\n[QUERY ID: {sample.id}] CATEGORY: {sample.category.upper()}")
        print(f"QUERY TEXT: {sample.query}")
        start = time.time()
        response = await rag_system.ask(sample.query)
        latency = time.time() - start
        
        retrieved_docs = [d.metadata.get("source_file", "Unknown") for d in response.get("source_documents", [])]
        result = EvaluationResult(sample, response["answer"], retrieved_docs, latency)
        
        print("-" * 60)
        print(f"RETRIEVAL: {retrieved_docs}")
        print(f"RESPONSE: {response['answer'].strip()}")
        print(f"DIAGNOSTICS: {result.epistemic_status} | Recall: {result.keyword_recall:.2f}")
        return result

    async def evaluate_all(self, rag_system, samples: List[EvalSample]):
        results = [await self.evaluate_single(rag_system, s) for s in samples]
        df = pd.DataFrame([r.to_dict() for r in results])
        print("\nSUMMARY REPORT:")
        print(f"Accuracy: {df['correct'].mean():.2%}")
        return df