"""
o-RAGnisasi BASELINE - Simple Vector-Only RAG
==============================================
Version: v0.1-baseline
Purpose: Establish performance baseline for comparison

Architecture:
- Simple vector similarity search (ChromaDB)
- No hybrid retrieval
- No reranking
- No multimodal
- Basic LLM generation

This is the SIMPLEST working RAG implementation.
"""

import os
import asyncio
from typing import List, Dict, Any
from pathlib import Path

# LangChain v0.3 imports
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader

import chainlit as cl


# ============================================================================
# CONFIGURATION - BASELINE
# ============================================================================

from modules.config import GlobalConfig

# ============================================================================
# SIMPLE PERSONA PROMPT
# ============================================================================

BASELINE_SYSTEM_PROMPT = """
Kamu adalah sistem Question Answering berbasis dokumen.

ATURAN WAJIB:
1. Jawaban HANYA boleh berdasarkan informasi yang TERTULIS EKSPLISIT di dokumen.
2. DILARANG menyimpulkan, menafsirkan, atau menggunakan pengetahuan umum.
3. DILARANG menjawab pertanyaan normatif, hipotetis, atau evaluatif jika tidak tertulis eksplisit.

ATURAN ABSTAIN (KERAS):
- Jika jawaban TIDAK ditemukan secara eksplisit dalam dokumen:
  Jawab PERSIS:
  "INFORMASI TIDAK TERSEDIA DALAM DOKUMEN."

ATURAN JAWAB:
- Jawaban harus singkat, faktual, dan langsung.
- Setiap klaim WAJIB disertai citation.
- Format citation:
  [Nama File - Halaman X]

FORMAT OUTPUT:
Jawaban:
<jawaban atau kalimat abstain>

Sumber:
- [File - Halaman]

JANGAN:
- Memberi opini
- Memberi penjelasan tambahan
- Menggunakan bahasa persona
"""



# ============================================================================
# DOCUMENT PROCESSOR
# ============================================================================

class SimpleDocumentProcessor:
    """Simple PDF loading and chunking"""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=GlobalConfig.CHUNK_SIZE,
            chunk_overlap=GlobalConfig.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    async def load_pdf(self, file_path: str, category: str) -> List[Document]:
        """Load and chunk a single PDF"""
        loader = PyPDFLoader(file_path)
        raw_docs = loader.load()
        
        # Add metadata
        for doc in raw_docs:
            doc.metadata["category"] = category
            doc.metadata["source_file"] = Path(file_path).name
        
        # Split into chunks
        chunks = self.text_splitter.split_documents(raw_docs)
        return chunks
    
    async def process_directory(self, docs_dir: str) -> List[Document]:
        """Process all PDFs in knowledge base"""
        all_chunks = []
        
        for category, category_name in GlobalConfig.DOC_CATEGORIES.items():
            category_path = Path(docs_dir) / category
            if not category_path.exists():
                print(f"⚠️  {category} not found, skipping...")
                continue
            
            for pdf_file in category_path.glob("*.pdf"):
                chunks = await self.load_pdf(str(pdf_file), category)
                all_chunks.extend(chunks)
                print(f"✓ Loaded {len(chunks)} chunks from {pdf_file.name}")
        
        return all_chunks


# ============================================================================
# BASELINE RAG CHAIN
# ============================================================================

class BaselineRAG:
    """Simple vector-only RAG implementation"""
    
    def __init__(self, vector_store: Chroma, llm: OllamaLLM):
        self.vector_store = vector_store
        self.llm = llm
        self.chain = self._build_chain()
    
    def _build_chain(self):
        """Build simple RAG chain"""
        
        # Retriever
        retriever = self.vector_store.as_retriever(
            search_kwargs={"k": GlobalConfig.TOP_K}
        )
        
        # Prompt template
        template = ChatPromptTemplate.from_messages([
            ("system", BASELINE_SYSTEM_PROMPT),
            ("system", "Dokumen yang relevan:\n\n{context}"),
            ("human", "{question}")
        ])
        
        # Format documents helper
        def format_docs(docs):
            formatted = []
            for i, doc in enumerate(docs, 1):
                source = doc.metadata.get("source_file", "Unknown")
                page = doc.metadata.get("page", "?")
                formatted.append(
                    f"[Dokumen {i}: {source} - Hal {page}]\n{doc.page_content}\n"
                )
            return "\n".join(formatted)
        
        # Build chain
        chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | template
            | self.llm
            | StrOutputParser()
        )
        
        return chain
    
    async def ask(self, question: str) -> Dict[str, Any]:
        """Ask a question and get answer + sources"""
        
        # Get retriever
        retriever = self.vector_store.as_retriever(
            search_kwargs={"k": GlobalConfig.TOP_K}
        )
        
        # Retrieve documents
        docs = await retriever.ainvoke(question)
        
        # Generate answer
        answer = await self.chain.ainvoke(question)
        
        return {
            "answer": answer,
            "source_documents": docs,
            "num_sources": len(docs)
        }


# ============================================================================
# CHAINLIT UI
# ============================================================================

@cl.on_chat_start
async def on_chat_start():
    """Initialize baseline RAG"""
    
    await cl.Message(
        content="🚀 **Initializing Baseline RAG...**\n\nVersi paling simple untuk baseline measurement.",
        author="System"
    ).send()
    
    # Initialize components
    embeddings = OllamaEmbeddings(
        base_url=GlobalConfig.OLLAMA_BASE_URL,
        model=GlobalConfig.EMBEDDING_MODEL
    )
    
    llm = OllamaLLM(
        base_url=GlobalConfig.OLLAMA_BASE_URL,
        model=GlobalConfig.LLM_MODEL,
        temperature=0.7
    )
    
    # Load vector store
    vector_store = Chroma(
        collection_name=GlobalConfig.COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=GlobalConfig.BASELINE_DB_PATH
    )
    
    # Check if vector store is empty
    collection_count = vector_store._collection.count()
    if collection_count == 0:
        await cl.Message(
            content="⚠️ Vector store kosong! Jalankan dulu: `python baseline_app.py ingest`",
            author="System"
        ).send()
        return
    
    # Initialize RAG
    rag = BaselineRAG(vector_store, llm)
    
    # Store in session
    cl.user_session.set("rag", rag)
    cl.user_session.set("vector_store", vector_store)
    
    await cl.Message(
        content=f"✅ **Baseline RAG Ready!**\n\n📊 Documents: {collection_count} chunks\n🔍 Retrieval: Top-{GlobalConfig.TOP_K} vector similarity\n\nSilakan tanya apa saja!",
        author="Kak Sahrul"
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    """Handle user questions"""
    
    rag: BaselineRAG = cl.user_session.get("rag")
    
    if not rag:
        await cl.Message(
            content="❌ Session belum siap. Refresh halaman.",
            author="System"
        ).send()
        return
    
    # Show thinking
    thinking = cl.Message(content="🤔 Mencari di dokumen...", author="System")
    await thinking.send()
    
    try:
        # Get answer
        result = await rag.ask(message.content)
        
        # Remove thinking message
        await thinking.remove()
        
        # Format sources
        sources_text = "\n\n📚 **Sumber:**\n"
        for i, doc in enumerate(result["source_documents"][:3], 1):
            source = doc.metadata.get("source_file", "Unknown")
            sources_text += f"{i}. {source}\n"
        
        # Send response
        await cl.Message(
            content=f"{result['answer']}{sources_text}",
            author="Kak Sahrul"
        ).send()
        
    except Exception as e:
        await thinking.remove()
        await cl.Message(
            content=f"❌ Error: {str(e)}",
            author="System"
        ).send()


# ============================================================================
# INGESTION SCRIPT
# ============================================================================

async def ingest_documents(docs_dir: str = "./data"):
    """Ingest PDFs into baseline vector store"""
    
    print("=" * 60)
    print("📚 BASELINE RAG - Document Ingestion")
    print("=" * 60)
    
    # Initialize
    embeddings = OllamaEmbeddings(
        base_url=GlobalConfig.OLLAMA_BASE_URL,
        model=GlobalConfig.EMBEDDING_MODEL
    )
    
    processor = SimpleDocumentProcessor()
    
    # Process documents
    print("\n🔄 Processing PDFs...")
    chunks = await processor.process_directory(docs_dir)
    # 🔍 DEBUG TEST: check if 'berjamur' actually exists in chunks
    print("\n🔍 Debug check for keyword 'berjamur':")
    found = False
    for doc in chunks:
        if "berjamur" in doc.page_content.lower():
            print("FOUND IN:", doc.metadata.get("source_file"))
            print(doc.page_content[:500])
            print("-" * 40)
            found = True
    if not chunks:
        print("\n❌ No documents found!")
        return
    
    print(f"\n📊 Total chunks: {len(chunks)}")
    
    # Create vector store
    print("\n💾 Creating vector store...")
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=GlobalConfig.COLLECTION_NAME,
        persist_directory=GlobalConfig.BASELINE_DB_PATH
    )
    
    print(f"\n✅ Ingestion complete!")
    print(f"   Chunks stored: {len(chunks)}")
    print(f"   Location: {GlobalConfig.BASELINE_DB_PATH}")
    print("\nRun app: chainlit run baseline_app.py -w")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "ingest":
        asyncio.run(ingest_documents())
    else:
        print("Baseline RAG - o-RAGnisasi")
        print("\nUsage:")
        print("  python baseline_app.py ingest          # Ingest documents")
        print("  chainlit run baseline_app.py -w        # Run UI")