"""
=============================================================================
 Modul Mesin Pencari (Search Engine) — Tugas 3 IR
=============================================================================
 Mengintegrasikan metode klasik (Tugas 2) dan modern (Tugas 3):
   - bm25     : Okapi BM25 (k1=1.2, b=0.75)          [klasik, dari Tugas 2]
   - tfidf    : TF-IDF + Cosine Similarity (VSM)     [klasik, dari Tugas 2]
   - semantic : Semantic Search (multilingual-e5-small + cosine) [modern]
   - hybrid   : RRF(BM25, Semantic), k=60            [pengayaan]
 Semua metode memakai koleksi dokumen yang SAMA (data/dataset_clean.csv).
=============================================================================
"""

import os
import sys
import re
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.indexing import load_index
from src.bm25 import bm25_search
from src.tfidf_retrieval import tfidf_search
from src.semantic_search import SemanticSearcher
from src.hybrid_search import reciprocal_rank_fusion, RRF_K

DATA_PATH = os.path.join(BASE_DIR, "data", "dataset_clean.csv")
INDEX_PATH = os.path.join(BASE_DIR, "index", "inverted_index.json")

METHODS = {
    "semantic": "Semantic Search (E5 + Cosine)",
    "hybrid": "Hybrid Search (RRF BM25 + Semantic)",
    "bm25": "Okapi BM25",
    "tfidf": "TF-IDF + Cosine (VSM)",
}

# Kedalaman daftar kandidat tiap metode sebelum digabung RRF
HYBRID_DEPTH = 100


class SearchEngine:
    """Mesin pencari yang menggabungkan metode klasik dan Semantic Search."""

    def __init__(self, data_path: str = DATA_PATH, index_path: str = INDEX_PATH,
                 semantic: SemanticSearcher = None):
        print("Memuat dataset, inverted index, dan embedding...")
        self.df = pd.read_csv(data_path, encoding="utf-8-sig").set_index("doc_id", drop=False)
        self.index_data = load_index(index_path)
        # model embedding bisa dipakai ulang (mis. dari notebook) agar tidak dimuat dua kali
        self.semantic = semantic if semantic is not None else SemanticSearcher().load()
        self._corpus_index = None
        print("Search Engine siap digunakan!")

    def get_corpus_index(self) -> list:
        """Daftar ringkas 1.177 dokumen untuk visualisasi kanvas & live matching."""
        if self._corpus_index is None:
            self._corpus_index = [
                {
                    "id": str(row.doc_id),
                    "t": str(row.title),
                    "s": "d" if str(row.sumber) == "detik.com" else "b",
                }
                for row in self.df.itertuples(index=False)
            ]
        return self._corpus_index

    def explain_rrf(self, query: str, top_k: int = 8) -> list:
        """Hitung rincian komponen RRF (peringkat & pecahan 1/(k+rank)) per dokumen."""
        if not query.strip():
            return []
        bm25_raw = bm25_search(query, self.index_data, top_k=HYBRID_DEPTH)
        sem_raw = self.semantic.search(query, top_k=HYBRID_DEPTH)
        bm25_scores = {d: float(s) for d, s in bm25_raw}
        sem_scores = {d: float(s) for d, s, _ in sem_raw}
        fused = reciprocal_rank_fusion(
            {"bm25": [d for d, _ in bm25_raw], "semantic": [d for d, _, _ in sem_raw]},
            k=RRF_K,
            top_k=top_k,
        )
        out = []
        for rank, (doc_id, score, ranks) in enumerate(fused, 1):
            row = self.df.loc[doc_id]
            rb = ranks.get("bm25")
            rs = ranks.get("semantic")
            cb = (1.0 / (RRF_K + rb)) if rb else 0.0
            cs = (1.0 / (RRF_K + rs)) if rs else 0.0
            out.append({
                "rank": rank,
                "doc_id": doc_id,
                "title": row["title"],
                "url": row["url"],
                "sumber": row["sumber"],
                "score": round(float(score), 5),
                "bm25_rank": rb,
                "semantic_rank": rs,
                "bm25_contrib": round(cb, 5),
                "semantic_contrib": round(cs, 5),
                "bm25_score": round(bm25_scores[doc_id], 3) if doc_id in bm25_scores else None,
                "semantic_score": round(sem_scores[doc_id], 4) if doc_id in sem_scores else None,
            })
        return out

    # --- Daftar peringkat mentah (dipakai juga oleh evaluasi) -------------
    def rank(self, query: str, method: str, top_k: int = 10) -> list:
        """
        Kembalikan list of (doc_id, score, extra) untuk satu metode.
        extra: teks potongan terbaik (semantic) / peringkat per metode (hybrid).
        """
        method = method.lower()
        if method == "bm25":
            return [(d, s, None) for d, s in bm25_search(query, self.index_data, top_k=top_k)]
        if method == "tfidf":
            return [(d, s, None) for d, s in tfidf_search(query, self.index_data, top_k=top_k)]
        if method == "semantic":
            return self.semantic.search(query, top_k=top_k)
        if method == "hybrid":
            bm25_ids = [d for d, _ in bm25_search(query, self.index_data, top_k=HYBRID_DEPTH)]
            sem_ids = [d for d, _, _ in self.semantic.search(query, top_k=HYBRID_DEPTH)]
            return reciprocal_rank_fusion({"bm25": bm25_ids, "semantic": sem_ids},
                                          k=RRF_K, top_k=top_k)
        raise ValueError(f"Metode tidak dikenali: {method}. Pilih: {list(METHODS)}")

    # --- Snippet ----------------------------------------------------------
    @staticmethod
    def keyword_snippet(text: str, query: str, length: int = 260) -> str:
        """Snippet lexical: kalimat pertama yang memuat kata dari query."""
        words = [w.lower() for w in query.split() if len(w) > 2]
        for s in re.split(r"(?<=[.!?])\s+", str(text)):
            if any(w in s.lower() for w in words):
                return s[:length].strip()
        return str(text)[:length].strip()

    # --- Pencarian lengkap untuk antarmuka --------------------------------
    def search(self, query: str, method: str = "semantic", top_k: int = 5,
               explain: bool = True) -> list:
        """
        Lakukan pencarian dan susun hasil yang siap ditampilkan.

        Untuk semantic/hybrid, snippet = kalimat yang embedding-nya paling
        dekat dengan query (membantu pengguna memahami alasan dokumen
        ditemukan, walau tidak ada kata yang sama persis).
        """
        if not query.strip():
            return []
        method = method.lower()
        q_vec = self.semantic.encode_query(query) if (method in ("semantic", "hybrid") and explain) else None
        results = []
        for rank, (doc_id, score, extra) in enumerate(self.rank(query, method, top_k), 1):
            row = self.df.loc[doc_id]
            item = {
                "rank": rank,
                "doc_id": doc_id,
                "title": row["title"],
                "url": row["url"],
                "sumber": row["sumber"],
                "score": round(float(score), 4),
                "ranks": extra if method == "hybrid" else None,
            }
            if method in ("semantic", "hybrid") and explain:
                sent, sim = self.semantic.best_sentence(query, row["content"], q_vec=q_vec)
                item["snippet"], item["snippet_sim"] = sent, round(sim, 4)
            else:
                item["snippet"], item["snippet_sim"] = self.keyword_snippet(row["content"], query), None
            results.append(item)
        return results


# ---------------------------------------------------------------------------
# CLI Interaktif
# ---------------------------------------------------------------------------
def interactive_cli():
    sys.stdout.reconfigure(encoding="utf-8")
    engine = SearchEngine()
    method, top_k = "semantic", 5
    print("\nPerintah: ':method semantic|hybrid|bm25|tfidf', ':top N', 'exit'")
    while True:
        try:
            q = input(f"\n[{method} | Top-{top_k}] Query: ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if q.lower() in ("exit", "keluar", "q"):
            break
        if q.startswith(":method "):
            m = q.split()[1].lower()
            method = m if m in METHODS else method
            print(f"Metode: {method}")
            continue
        if q.startswith(":top "):
            top_k = int(q.split()[1])
            continue
        if not q:
            continue
        for r in engine.search(q, method, top_k):
            print(f"[{r['rank']}] {r['doc_id']} | skor {r['score']} | {r['title']}")
            print(f"     {r['snippet'][:200]}")
    print("Sampai jumpa!")


if __name__ == "__main__":
    interactive_cli()
