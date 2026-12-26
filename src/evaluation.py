"""
=============================================================================
 Modul Evaluasi Retrieval — Tugas 3 IR
=============================================================================
 Tahap D.3 & D.4 pada instruksi Tugas 3:
   - 12 query uji (6 query kata kunci + 6 query kalimat/parafrase)
   - Ground truth MANUAL dengan metode pooling (gaya TREC):
       1. Jalankan semua metode (BM25, TF-IDF, Semantic, Hybrid) untuk tiap
          query, ambil Top-10 masing-masing.
       2. Gabungkan (pool) → setiap dokumen di pool dinilai manual
          relevan (1) / tidak relevan (0) berdasarkan KRITERIA tertulis.
       3. Dokumen di luar pool dianggap tidak relevan.
     Karena kedalaman pool = K = 10, setiap dokumen yang muncul di Top-10
     metode mana pun PASTI sudah dinilai → perbandingan adil.
   - Query & ground truth yang SAMA dipakai untuk semua metode.

 Metrik (K konsisten untuk semua metode; utama K=10, tambahan K=5):
   - Precision@K  = |relevan ∩ top-K| / K
   - Recall@K     = |relevan ∩ top-K| / |relevan|
   - MRR@K        = rata-rata 1 / (peringkat dokumen relevan pertama)
   - MAP@K        = rata-rata AP@K,
                    AP@K = (1 / min(|relevan|, K)) * Σ_{i=1..K} P@i * rel(i)
=============================================================================
"""

import os
import sys
import time
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

EVAL_DIR = os.path.join(BASE_DIR, "evaluation")
QUERIES_PATH = os.path.join(EVAL_DIR, "queries.csv")
POOL_PATH = os.path.join(EVAL_DIR, "pool_for_judgment.csv")
QRELS_PATH = os.path.join(EVAL_DIR, "qrels.csv")
RUNS_PATH = os.path.join(EVAL_DIR, "runs_top10.csv")
PER_QUERY_PATH = os.path.join(EVAL_DIR, "evaluation_per_query.csv")
SUMMARY_PATH = os.path.join(EVAL_DIR, "evaluation_summary.csv")

EVAL_METHODS = ["bm25", "tfidf", "semantic", "hybrid"]
POOL_DEPTH = 10

# ---------------------------------------------------------------------------
# 12 Query uji + kriteria relevansi tertulis (untuk penilaian manual)
# ---------------------------------------------------------------------------
TEST_QUERIES = [
    # ---- Tipe A: query KATA KUNCI (nama orang / istilah spesifik) ----
    {"query_id": "Q1", "tipe": "kata kunci",
     "query": "Emil Audero penalti final",
     "kriteria": "Relevan jika artikel membahas peran/aksi kiper Emil Audero dalam adu penalti "
                 "final FIFA ASEAN Cup 2026 atau penghargaan/pujian atas aksinya itu."},
    {"query_id": "Q2", "tipe": "kata kunci",
     "query": "kartu merah Thom Haye",
     "kriteria": "Relevan jika artikel membahas kartu merah yang diterima Thom Haye (kejadian, "
                 "tanggapan, atau dampaknya bagi tim)."},
    {"query_id": "Q3", "tipe": "kata kunci",
     "query": "Mitchell Baker top skor Piala AFF",
     "kriteria": "Relevan jika artikel membahas status/persaingan Mitchell Baker sebagai top skor "
                 "(pencetak gol terbanyak) di Piala AFF 2026. Top skor FIFA ASEAN Cup TIDAK relevan "
                 "(turnamen berbeda)."},
    {"query_id": "Q4", "tipe": "kata kunci",
     "query": "FAM protes FIFA injury time",
     "kriteria": "Relevan jika artikel membahas protes/surat/laporan FAM (federasi Malaysia) ke FIFA "
                 "atau polemik tambahan waktu (injury time) laga Indonesia vs Bangladesh."},
    {"query_id": "Q5", "tipe": "kata kunci",
     "query": "Prabowo nonton final GBK",
     "kriteria": "Relevan jika artikel memberitakan Presiden Prabowo hadir/menonton atau diundang "
                 "menonton laga final di GBK."},
    {"query_id": "Q6", "tipe": "kata kunci",
     "query": "Elkan Baggott gol final Thailand",
     "kriteria": "Relevan jika artikel membahas gol yang dicetak Elkan Baggott pada laga final "
                 "melawan Thailand."},

    # ---- Tipe B: query KALIMAT / PARAFRASE (tanpa kata kunci persis) ----
    {"query_id": "Q7", "tipe": "parafrase",
     "query": "pemain timnas yang masih berstatus mahasiswa",
     "kriteria": "Relevan jika artikel membahas pemain timnas yang sedang kuliah/menempuh "
                 "pendidikan tinggi (mis. skripsi, kuliah di kampus)."},
    {"query_id": "Q8", "tipe": "parafrase",
     "query": "Indonesia dipermalukan Vietnam tanpa balas di kandang sendiri",
     "kriteria": "Relevan jika artikel membahas kekalahan telak Indonesia dari Vietnam (0-3) di "
                 "Piala AFF 2026 beserta jalannya laga, tanggapan, atau dampaknya."},
    {"query_id": "Q9", "tipe": "parafrase",
     "query": "cara menonton siaran pertandingan secara daring",
     "kriteria": "Relevan jika artikel memberi informasi cara/tautan menonton siaran langsung "
                 "(live streaming) atau saluran siaran laga timnas."},
    {"query_id": "Q10", "tipe": "parafrase",
     "query": "pemain yang kecapekan karena jadwal padat antara klub dan tim nasional",
     "kriteria": "Relevan jika artikel membahas kelelahan/kebugaran pemain akibat padatnya jadwal "
                 "atau bolak-balik antara klub dan timnas."},
    {"query_id": "Q11", "tipe": "parafrase",
     "query": "reaksi pelatih lawan setelah timnya kalah di partai puncak",
     "kriteria": "Relevan jika artikel memuat tanggapan pelatih tim lawan (Thailand) setelah kalah "
                 "dari Indonesia di final FIFA ASEAN Cup 2026."},
    {"query_id": "Q12", "tipe": "parafrase",
     "query": "turnamen baru yang dibuat FIFA untuk negara Asia Tenggara",
     "kriteria": "Relevan jika artikel menjelaskan pembentukan/peluncuran/konsep FIFA ASEAN Cup "
                 "sebagai turnamen baru FIFA."},
]


# ---------------------------------------------------------------------------
# Metrik evaluasi
# ---------------------------------------------------------------------------

def precision_at_k(ranked: list, relevant: set, k: int) -> float:
    return sum(1 for d in ranked[:k] if d in relevant) / k


def recall_at_k(ranked: list, relevant: set, k: int) -> float:
    if not relevant:
        return 0.0
    return sum(1 for d in ranked[:k] if d in relevant) / len(relevant)


def reciprocal_rank_at_k(ranked: list, relevant: set, k: int) -> float:
    for i, d in enumerate(ranked[:k], 1):
        if d in relevant:
            return 1.0 / i
    return 0.0


def average_precision_at_k(ranked: list, relevant: set, k: int) -> float:
    if not relevant:
        return 0.0
    hits, total = 0, 0.0
    for i, d in enumerate(ranked[:k], 1):
        if d in relevant:
            hits += 1
            total += hits / i
    return total / min(len(relevant), k)


# ---------------------------------------------------------------------------
# Menjalankan metode & pooling
# ---------------------------------------------------------------------------

def run_methods(engine, queries: list = TEST_QUERIES, depth: int = POOL_DEPTH,
                repeats: int = 3) -> pd.DataFrame:
    """
    Jalankan semua metode untuk semua query; catat peringkat & latensi.
    Latensi = median dari `repeats` kali eksekusi setelah satu putaran warm-up
    (agar cache stemming Sastrawi / inisialisasi model tidak membebani metode
    yang kebetulan dijalankan pertama).
    """
    for q in queries:                                   # warm-up (tidak diukur)
        for m in EVAL_METHODS:
            engine.rank(q["query"], m, top_k=depth)
    rows = []
    for q in queries:
        for m in EVAL_METHODS:
            times = []
            for _ in range(repeats):
                t0 = time.perf_counter()
                ranked = engine.rank(q["query"], m, top_k=depth)
                times.append((time.perf_counter() - t0) * 1000)
            ms = sorted(times)[len(times) // 2]
            for rank, (doc_id, score, _) in enumerate(ranked, 1):
                rows.append({"query_id": q["query_id"], "method": m, "rank": rank,
                             "doc_id": doc_id, "score": float(score), "latency_ms": ms})
    return pd.DataFrame(rows)


def build_pool(runs: pd.DataFrame, df_docs: pd.DataFrame, queries: list = TEST_QUERIES) -> pd.DataFrame:
    """Gabungkan Top-K semua metode menjadi pool dokumen untuk dinilai manual."""
    qmap = {q["query_id"]: q for q in queries}
    docs = df_docs.set_index("doc_id")
    rows = []
    for (qid, doc_id), g in runs.groupby(["query_id", "doc_id"], sort=False):
        found_by = "; ".join(f"{r.method}#{r.rank}" for r in g.sort_values("method").itertuples())
        rows.append({
            "query_id": qid, "query": qmap[qid]["query"], "doc_id": doc_id,
            "title": docs.at[doc_id, "title"],
            "lead": " ".join(str(docs.at[doc_id, "content"]).split()[:70]),
            "found_by": found_by, "relevan": "", "alasan": "",
        })
    pool = pd.DataFrame(rows)
    pool["_q"] = pool["query_id"].str[1:].astype(int)
    return pool.sort_values(["_q", "doc_id"]).drop(columns="_q").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Evaluasi
# ---------------------------------------------------------------------------

def load_qrels(path: str = QRELS_PATH) -> dict:
    """Muat penilaian manual → {query_id: set(doc_id relevan)}."""
    qrels = pd.read_csv(path, encoding="utf-8-sig")
    rel = qrels[qrels["relevan"].astype(int) == 1]
    return {qid: set(g["doc_id"]) for qid, g in rel.groupby("query_id")}


def evaluate(runs: pd.DataFrame, qrels: dict, ks=(5, 10),
             queries: list = TEST_QUERIES) -> tuple:
    """Hitung metrik per query & rata-rata per metode."""
    rows = []
    for q in queries:
        qid = q["query_id"]
        relevant = qrels.get(qid, set())
        for m in EVAL_METHODS:
            ranked = runs[(runs.query_id == qid) & (runs.method == m)].sort_values("rank")["doc_id"].tolist()
            row = {"query_id": qid, "tipe": q["tipe"], "query": q["query"], "method": m,
                   "n_relevan": len(relevant)}
            for k in ks:
                row[f"P@{k}"] = precision_at_k(ranked, relevant, k)
                row[f"R@{k}"] = recall_at_k(ranked, relevant, k)
                row[f"MRR@{k}"] = reciprocal_rank_at_k(ranked, relevant, k)
                row[f"MAP@{k}"] = average_precision_at_k(ranked, relevant, k)
            rows.append(row)
    per_query = pd.DataFrame(rows)
    metric_cols = [c for c in per_query.columns if "@" in c]
    summary = per_query.groupby("method", sort=False)[metric_cols].mean()
    return per_query, summary


# ---------------------------------------------------------------------------
# Entry point
#   python src/evaluation.py pool   → jalankan metode & buat pool penilaian
#   python src/evaluation.py eval   → hitung metrik dari qrels.csv
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from src.search_engine import SearchEngine, DATA_PATH

    mode = sys.argv[1] if len(sys.argv) > 1 else "eval"
    os.makedirs(EVAL_DIR, exist_ok=True)
    pd.DataFrame(TEST_QUERIES).to_csv(QUERIES_PATH, index=False, encoding="utf-8-sig")

    engine = SearchEngine()
    runs = run_methods(engine)
    runs.to_csv(RUNS_PATH, index=False, encoding="utf-8-sig")

    if mode == "pool":
        pool = build_pool(runs, engine.df.reset_index(drop=True))
        pool.to_csv(POOL_PATH, index=False, encoding="utf-8-sig")
        print(f"Pool penilaian: {len(pool)} pasangan (query, dokumen) → {POOL_PATH}")
        print(pool.groupby("query_id", sort=False).size().to_string())
    else:
        qrels = load_qrels()
        per_query, summary = evaluate(runs, qrels)
        per_query.to_csv(PER_QUERY_PATH, index=False, encoding="utf-8-sig")
        summary.to_csv(SUMMARY_PATH, encoding="utf-8-sig")
        pd.set_option("display.width", 200)
        print("\nRATA-RATA METRIK (12 query)")
        print(summary.round(4).to_string())
        print("\nRATA-RATA PER TIPE QUERY (K=10)")
        print(per_query.groupby(["tipe", "method"], sort=False)[["P@10", "R@10", "MRR@10", "MAP@10"]]
              .mean().round(4).to_string())
