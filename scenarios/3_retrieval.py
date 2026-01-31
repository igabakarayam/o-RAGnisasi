import asyncio
import pandas as pd
import sys
from pathlib import Path

ROOT_PATH = Path(__file__).parent.parent
sys.path.append(str(ROOT_PATH))

from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from flashrank import Ranker, RerankRequest

from modules.config import GlobalConfig
from modules.evaluator import RAGEvaluatorV2
from modules.ground_truth import GROUND_TRUTH

# ============================================================================
# 1. REFACTORED TOOLS (FIXING THE BIASES)
# ============================================================================

class SimpleEnsembleRetriever:
    """
    FIXED: Using Interleaving (Round Robin) for fair Hybrid Fusion.
    """
    def __init__(self, vector_retriever, keyword_retriever, top_k=5):
        self.vector_retriever = vector_retriever
        self.keyword_retriever = keyword_retriever
        self.top_k = top_k

    async def ainvoke(self, query: str):
        # Ambil kandidat (standardize k)
        vec_docs = await self.vector_retriever.ainvoke(query)
        key_docs = await self.keyword_retriever.ainvoke(query)
        
        # Interleaving logic: v1, k1, v2, k2...
        combined = []
        for v, k in zip(vec_docs, key_docs):
            combined.append(v)
            combined.append(k)
        
        # Deduplicate by content AND source (Robust)
        seen = set()
        final = []
        for d in combined:
            identifier = (d.page_content, d.metadata.get('source_file'))
            if identifier not in seen:
                final.append(d)
                seen.add(identifier)
        
        return final[:self.top_k]

class CustomRerankRetriever:
    """
    FIXED: Proper Cross-Encoder Reranking.
    """
    def __init__(self, base_retriever, top_n=5):
        self.base_retriever = base_retriever
        self.ranker = Ranker(model_name="ms-marco-MiniLM-L-12-v2")
        self.top_n = top_n

    async def ainvoke(self, query: str):
        docs = await self.base_retriever.ainvoke(query)
        passages = [{"id": i, "text": d.page_content, "meta": d.metadata} for i, d in enumerate(docs)]
        
        results = self.ranker.rerank(RerankRequest(query=query, passages=passages))
        
        return [Document(page_content=r["text"], metadata=r["meta"]) for r in results[:self.top_n]]

# ============================================================================
# 2. RAG PIPELINE
# ============================================================================

class CustomRetrieverRAG:
    def __init__(self, retriever, llm, system_prompt):
        self.retriever = retriever
        self.llm_chain = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("system", "Context:\n\n{context}"),
            ("human", "{question}")
        ]) | llm | StrOutputParser()

    async def ask(self, question: str):
        docs = await self.retriever.ainvoke(question)
        context = "\n\n".join([f"[{d.metadata.get('source_file')}] {d.page_content}" for d in docs])
        answer = await self.llm_chain.ainvoke({"context": context, "question": question})
        return {"answer": answer, "source_documents": docs}

# ============================================================================
# 3. FAIR EVALUATION RUNNER
# ============================================================================

async def main():
    print("🚀 SCENARIO 3 REFACTORED: FAIR RETRIEVAL COMPARISON")
    
    # Standardize K
    INITIAL_K = 10 # Semua ambil 10 di awal
    FINAL_K = 5    # Semua kasih 5 ke LLM
    
    db_path = str(GlobalConfig.VECTOR_STORE_DIR / "markdown_db")
    embeddings = OllamaEmbeddings(base_url=GlobalConfig.OLLAMA_BASE_URL, model=GlobalConfig.EMBEDDING_MODEL)
    llm = OllamaLLM(base_url=GlobalConfig.OLLAMA_BASE_URL, model=GlobalConfig.LLM_MODEL, temperature=0.0)
    
    vector_store = Chroma(collection_name="coll_structural_sop", embedding_function=embeddings, persist_directory=db_path)
    raw_data = vector_store.get()
    langchain_docs = [Document(page_content=t, metadata=m) for t, m in zip(raw_data["documents"], raw_data["metadatas"])]

    # 1. Vector Only
    v_retriever = vector_store.as_retriever(search_kwargs={"k": FINAL_K})

    # 2. Hybrid (Fixed Interleaving)
    v_retriever_for_hybrid = vector_store.as_retriever(search_kwargs={"k": INITIAL_K})
    b_retriever = BM25Retriever.from_documents(langchain_docs)
    b_retriever.k = INITIAL_K
    hybrid_retriever = SimpleEnsembleRetriever(v_retriever_for_hybrid, b_retriever, top_k=FINAL_K)

    # 3. Rerank (Standardized candidates)
    rerank_retriever = CustomRerankRetriever(v_retriever_for_hybrid, top_n=FINAL_K)

    methods = [
        {"name": "Vector_Only", "retriever": v_retriever},
        {"name": "Hybrid_Interleaved", "retriever": hybrid_retriever},
        {"name": "FlashRank_Rerank", "retriever": rerank_retriever}
    ]

    summary = []
    PROMPT_SIMPLE = "Jawab HANYA berdasarkan dokumen. Jika tidak ada, jawab: 'INFORMASI TIDAK TERSEDIA DALAM DOKUMEN.' Format: Jawaban dan Sumber [File]."

    for m in methods:
        print(f"\n🔍 Evaluating: {m['name']}")
        rag = CustomRetrieverRAG(m['retriever'], llm, PROMPT_SIMPLE)
        report_df = await RAGEvaluatorV2(name=m['name']).evaluate_all(rag, GROUND_TRUTH)
        ans_df = report_df[report_df['category'] != 'unanswerable']
        summary.append({
            "Method": m['name'],
            "Acc": f"{report_df['correct'].mean():.2%}",
            "Hit@3": f"{ans_df['hit@3'].mean():.2%}",
            "Latency": f"{report_df['latency_s'].mean():.2f}s"
        })

    print("\n" + "="*50 + "\n", pd.DataFrame(summary).to_string(index=False))

if __name__ == "__main__":
    asyncio.run(main())