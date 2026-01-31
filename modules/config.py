# modules/config.py
import os
from pathlib import Path

# Mendefinisikan Root (Internal, tidak perlu diakses luar)
_ROOT = Path(__file__).parent.parent

class GlobalConfig:
    # --- PATHS ---
    ROOT_DIR = _ROOT
    DATA_DIR = _ROOT / "data"
    VECTOR_STORE_DIR = _ROOT / "vector_stores"
    
    # --- MODELS ---
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    LLM_MODEL = "llama3.2" 
    EMBEDDING_MODEL = "nomic-embed-text"
    
    # --- VECTOR DB ---
    COLLECTION_NAME = "o_ragnisasi_baseline"
    BASELINE_DB_PATH = str(_ROOT / "vector_stores" / "baseline_db")
    
    # --- RETRIEVAL SETTINGS ---
    CHUNK_SIZE =  1000
    CHUNK_OVERLAP = 150 #biasanya 15%-10% dari chunk size
    TOP_K = 5

    DOC_CATEGORIES = {
        "brand_guidelines": "Brand Guidelines",
        "sop_eksternal": "SOP Eksternal",
        "lessons_learned": "Lessons Learned"
    }