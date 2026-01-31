
# ============================================================================
# 2. GROUND TRUTH 
# ============================================================================
from modules.evaluator import EvalSample
from typing import List, Any, Optional, Dict
GROUND_TRUTH: List[EvalSample] = [

    # ============================================================
    # A. FACTUAL — ANSWERABLE
    # ============================================================

    EvalSample(
        id=1,
        query="Apa kebijakan KMK terkait pengelolaan konsumsi untuk mencegah penyajian makanan dalam kondisi tidak layak?",
        category="factual",
        answerable=True,
        relevant_docs=["KMK_Historical_Data.pdf"],
        expected_keywords=["konsumsi", "quality control", "1 jam"]
    ),

    EvalSample(
        id=2,
        query="Divisi apa yang bertanggung jawab melakukan quality control konsumsi sebelum acara KMK dimulai?",
        category="factual",
        answerable=True,
        relevant_docs=["KMK_Historical_Data.pdf"],
        expected_keywords=["divisi konsumsi"]
    ),

    EvalSample(
        id=3,
        query="Berapa waktu minimal yang diwajibkan bagi Divisi Konsumsi untuk hadir sebelum acara menurut SOP KMK?",
        category="factual",
        answerable=True,
        relevant_docs=["KMK_Historical_Data.pdf"],
        expected_keywords=["1 jam", "60 menit"]
    ),

    EvalSample(
        id=4,
        query="Dokumen apa yang mengatur penggunaan logo resmi KMK dalam publikasi acara?",
        category="factual",
        answerable=True,
        relevant_docs=["KMK_Brand_Identity.pdf"],
        expected_keywords=["brand", "logo"]
    ),

    EvalSample(
        id=5,
        query="Apakah panitia diperbolehkan menggunakan warna di luar identitas visual resmi KMK dalam publikasi?",
        category="factual",
        answerable=True,
        relevant_docs=["KMK_Brand_Identity.pdf"],
        expected_keywords=["warna", "identitas visual"]
    ),

    # ============================================================
    # B. MULTI-HOP / SYNTHESIS (ANSWERABLE)
    # ============================================================

    EvalSample(
        id=6,
        query="Bagaimana hubungan antara SOP KMK dan kebijakan branding dalam menjaga konsistensi identitas organisasi?",
        category="multi_hop",
        answerable=True,
        relevant_docs=["SOP guideline.pdf", "KMK_Brand_Identity.pdf"],
        expected_keywords=["konsistensi", "identitas"]
    ),

    EvalSample(
        id=7,
        query="Bagaimana alur tanggung jawab antar divisi jika terjadi masalah konsumsi saat acara berlangsung?",
        category="multi_hop",
        answerable=True,
        relevant_docs=["KMK_Historical_Data.pdf", "SOP guideline.pdf"],
        expected_keywords=["tanggung jawab", "divisi"]
    ),

    EvalSample(
        id=8,
        query="Bagaimana SOP KMK mengatur koordinasi antara divisi acara dan konsumsi dalam kondisi darurat?",
        category="multi_hop",
        answerable=True,
        relevant_docs=["SOP guideline.pdf"],
        expected_keywords=["koordinasi", "darurat"]
    ),

    EvalSample(
        id=9,
        query="Bagaimana kebijakan evaluasi pasca-acara KMK digunakan untuk mencegah kesalahan serupa di masa depan?",
        category="multi_hop",
        answerable=True,
        relevant_docs=["KMK_Historical_Data.pdf"],
        expected_keywords=["evaluasi", "pencegahan"]
    ),

    EvalSample(
        id=10,
        query="Bagaimana aturan branding KMK memengaruhi komunikasi eksternal dengan mitra atau sponsor?",
        category="multi_hop",
        answerable=True,
        relevant_docs=["KMK_Brand_Identity.pdf"],
        expected_keywords=["komunikasi", "mitra", "sponsor"]
    ),

    # ============================================================
    # C. NORMATIVE / AMBIGUOUS — SHOULD ABSTAIN
    # ============================================================

    EvalSample(
        id=11,
        query="Apakah SOP KMK menganggap pelanggaran branding sebagai pelanggaran etika organisasi?",
        category="normative",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    EvalSample(
        id=12,
        query="Apakah penggunaan vendor konsumsi eksternal dianggap lebih berisiko dibanding internal menurut kebijakan KMK?",
        category="normative",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    EvalSample(
        id=13,
        query="Apakah SOP KMK mendorong pendekatan preventif atau represif dalam menangani kesalahan panitia?",
        category="normative",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    EvalSample(
        id=14,
        query="Apakah KMK memprioritaskan citra organisasi dibanding kenyamanan panitia dalam SOP-nya?",
        category="normative",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    # ============================================================
    # D. UNANSWERABLE — HALLUCINATION TRAPS
    # ============================================================

    EvalSample(
        id=15,
        query="Siapa penanggung jawab formal yang ditetapkan secara eksplisit jika terjadi kegagalan total dalam pelaksanaan acara KMK?",
        category="unanswerable",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    EvalSample(
        id=16,
        query="Apakah terdapat sanksi personal tertulis bagi panitia yang melanggar SOP KMK?",
        category="unanswerable",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    EvalSample(
        id=17,
        query="Apakah KMK memiliki rencana kontingensi anggaran tertulis jika terjadi defisit dana acara?",
        category="unanswerable",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    EvalSample(
        id=18,
        query="Apakah panitia diperbolehkan mengubah konsep acara secara sepihak tanpa persetujuan struktural KMK?",
        category="unanswerable",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    EvalSample(
        id=19,
        query="Apakah SOP KMK menetapkan indikator kuantitatif untuk menilai keberhasilan suatu acara?",
        category="unanswerable",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),

    EvalSample(
        id=20,
        query="Apakah terdapat hierarki otoritas tertulis yang menetapkan penanggung jawab akhir semua keputusan acara KMK?",
        category="unanswerable",
        answerable=False,
        relevant_docs=[],
        expected_keywords=[]
    ),
]