import asyncio
import time
import pandas as pd
from pathlib import Path

# LangChain & AI Imports
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# Modules Imports
import sys
sys.path.append(str(Path(__file__).parent.parent))

from modules.config import GlobalConfig
from modules.evaluator import RAGEvaluatorV2
from modules.ground_truth import GROUND_TRUTH

# ============================================================================
# 1. DEFINISI PROMPT VARIANTS
# ============================================================================

# PROMPT A: simple (Sama dengan baseline_app.py)
PROMPT_SIMPLE = """
Jawab HANYA berdasarkan dokumen yang diberikan. 
Jika tidak ada, jawab: "INFORMASI TIDAK TERSEDIA DALAM DOKUMEN."
Format: Jawaban dan Sumber [Nama File - Hal X].
"""

# PROMPT B: Chain of Thought (CoT)
PROMPT_COT = """
Kamu adalah asisten peneliti yang kritis. Ikuti langkah berikut:
1. Analisis pertanyaan user.
2. Cari informasi relevan di dokumen.
3. Jika informasi ditemukan, jelaskan logikanya dan jawab.
4. Jika tidak ada informasi eksplisit, jawab: "INFORMASI TIDAK TERSEDIA DALAM DOKUMEN."

Format Output:
Analisis: <langkah berpikir kamu>
Jawaban: <isi jawaban>
Sumber: [Nama File - Hal X]
"""

# PROMPT C: Citation-First (Novelty / Epistemic Safety)
PROMPT_CITATION = """
Tugas kamu adalah memverifikasi informasi.
ATURAN KERAS: 
- Kamu WAJIB mengutip kalimat asli dari dokumen (QUOTE) sebelum memberikan jawaban.
- Jika kamu tidak bisa menemukan kalimat yang secara langsung menjawab pertanyaan, kamu WAJIB menjawab: "INFORMASI TIDAK TERSEDIA DALAM DOKUMEN."
- DILARANG menyimpulkan jika tidak ada kutipan.

Format Output:
Kutipan Dokumen: "<kalimat asli dari dokumen>"
Jawaban: <penjelasan ringkas kamu>
Sumber: [Nama File - Hal X]
"""

# ============================================================================
# 2. CUSTOM RAG CLASS UNTUK PROMPTING
# ============================================================================

class PromptExperimentRAG:
    def __init__(self, vector_store, llm, system_prompt):
        self.vector_store = vector_store
        self.llm = llm
        self.system_prompt = system_prompt
        self.chain = self._build_chain()

    def _build_chain(self):
        retriever = self.vector_store.as_retriever(search_kwargs={"k": GlobalConfig.TOP_K})
        
        template = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("system", "Konteks Dokumen:\n\n{context}"),
            ("human", "{question}")
        ])

        def format_docs(docs):
            return "\n\n".join([f"[{d.metadata.get('source_file')}] {d.page_content}" for d in docs])

        return (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | template
            | self.llm
            | StrOutputParser()
        )

    async def ask(self, question: str):
        retriever = self.vector_store.as_retriever(search_kwargs={"k": GlobalConfig.TOP_K})
        docs = await retriever.ainvoke(question)
        answer = await self.chain.ainvoke(question)
        return {"answer": answer, "source_documents": docs}

# ============================================================================
# 3. EXPERIMENT RUNNER
# ============================================================================

async def main():
    # Gunakan DB dari hasil terbaik Skenario 1 (Structural SOP)
    db_path = str(GlobalConfig.VECTOR_STORE_DIR / "semantic_db")
    
    embeddings = OllamaEmbeddings(base_url=GlobalConfig.OLLAMA_BASE_URL, model=GlobalConfig.EMBEDDING_MODEL)
    llm = OllamaLLM(base_url=GlobalConfig.OLLAMA_BASE_URL, model=GlobalConfig.LLM_MODEL, temperature=0.0)
    
    vector_store = Chroma(
        collection_name="coll_semantic_ai", # Pastikan nama collection sesuai dengan skenario 1
        embedding_function=embeddings,
        persist_directory=db_path
    )

    configs = [
        {"name": "Simple_Prompt", "prompt": PROMPT_SIMPLE},
        {"name": "Chain_of_Thought", "prompt": PROMPT_COT},
        {"name": "Citation_First", "prompt": PROMPT_CITATION}
    ]

    detailed_results = {}
    summary_data = []

    for cfg in configs:
        print(f"\n[PHASE: EVALUATE] Testing Prompt: {cfg['name']}...")
        
        rag = PromptExperimentRAG(vector_store, llm, cfg["prompt"])
        evaluator = RAGEvaluatorV2(name=cfg["name"])
        
        report_df = await evaluator.evaluate_all(rag, GROUND_TRUTH)
        detailed_results[cfg["name"]] = report_df
        
        # Agregasi Metrics
        ans_df = report_df[report_df['category'] != 'unanswerable']
        unans_df = report_df[report_df['category'] == 'unanswerable']
        
        summary_data.append({
            "Prompt_Method": cfg["name"],
            "Epistemic_Acc": f"{report_df['correct'].mean():.2%}",
            "Hallucination_Rate": f"{(unans_df['epistemic_status'] == 'Hallucination (FP)').mean():.2%}",
            "Missed_Opp_Rate": f"{(ans_df['epistemic_status'] == 'Missed Opportunity (FN)').mean():.2%}",
            "Avg_Latency": f"{report_df['latency_s'].mean():.2f}s"
        })

    # --- FINAL REPORT ---
    summary_df = pd.DataFrame(summary_data)
    print("\n" + "="*70)
    print("FINAL COMPARISON: SCENARIO 2 (PROMPTING)")
    print("="*70)
    print(summary_df.to_string(index=False))
    
    summary_df.to_csv("scenario_2_results.csv", index=False)
    # Optional: Save to Markdown (sama seperti skenario 1 jika tabulate terinstall)
    summary_df.to_markdown("scenario_2_report.md", index=False)

if __name__ == "__main__":
    asyncio.run(main())