"""
=============================================================================
 Modul TF-IDF Retrieval & Vector Space Model (Tugas 2 IR)
 [Dipakai ulang dari Tugas 2 untuk Tugas 3 — dengan PERBAIKAN normalisasi cosine]
   Perbaikan Tugas 3: pada versi Tugas 2, panjang vektor dokumen |d| hanya
   dihitung dari term yang ada di query, sehingga normalisasi panjang dokumen
   tidak terjadi. Kini |d| dihitung dari SELURUH term dokumen (dihitung sekali
   lalu di-cache), sesuai definisi Vector Space Model.
=============================================================================
 Implementasi:
   - TF (Term Frequency)   : 1 + log10(tf) jika tf > 0, else 0
   - IDF (Inverse Doc Freq) : log10(N / df)
   - TF-IDF                : tf_weight * idf
   - Vector Space Model    : dokumen & query direpresentasikan sebagai vektor
   - Cosine Similarity     : cos(q, d) = (q · d) / (|q| * |d|)
=============================================================================
"""

import os
import sys
import math
from collections import Counter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.indexing import load_index
from src.preprocessing import preprocess_text


def compute_tf(term: str, doc_tokens: list) -> float:
    """
    TF weight menggunakan log-normalisasi:
        w(t,d) = 1 + log10(tf)   jika tf > 0
                 0                jika tf = 0
    """
    tf = doc_tokens.count(term) if isinstance(doc_tokens, list) else 0
    if tf > 0:
        return 1 + math.log10(tf)
    return 0.0


def compute_idf(df_term: int, N: int) -> float:
    """
    IDF menggunakan log:
        idf(t) = log10(N / df)
    """
    if df_term <= 0 or N <= 0:
        return 0.0
    return math.log10(N / df_term)


def compute_tfidf(tf_weight: float, idf: float) -> float:
    """TF-IDF = tf_weight * idf."""
    return tf_weight * idf


def cosine_similarity(vec_a: dict, vec_b: dict) -> float:
    """
    Cosine similarity antara dua vektor (dict: term → weight).

        cos(a, b) = Σ(a_i * b_i) / (|a| * |b|)
    """
    # Dot product (hanya term yang ada di kedua vektor)
    common_terms = set(vec_a.keys()) & set(vec_b.keys())
    dot = sum(vec_a[t] * vec_b[t] for t in common_terms)

    # Magnitudes
    mag_a = math.sqrt(sum(v ** 2 for v in vec_a.values()))
    mag_b = math.sqrt(sum(v ** 2 for v in vec_b.values()))

    if mag_a == 0 or mag_b == 0:
        return 0.0

    return dot / (mag_a * mag_b)


def compute_doc_norms(index_data: dict) -> dict:
    """
    Hitung panjang (norma Euclid) vektor TF-IDF setiap dokumen atas SELURUH term:
        |d| = sqrt( Σ_t ( (1 + log10 tf(t,d)) * log10(N / df(t)) )^2 )
    Hasil di-cache di index_data["_doc_norms"] agar hanya dihitung sekali.
    """
    if "_doc_norms" in index_data:
        return index_data["_doc_norms"]
    N = index_data["doc_count"]
    sq = {}
    for term, data in index_data["index"].items():
        idf = compute_idf(data["df"], N)
        for p in data["postings"]:
            w = (1 + math.log10(p["tf"])) * idf
            sq[p["doc_id"]] = sq.get(p["doc_id"], 0.0) + w * w
    index_data["_doc_norms"] = {d: math.sqrt(v) for d, v in sq.items()}
    return index_data["_doc_norms"]


def tfidf_search(query: str, index_data: dict, top_k: int = 10) -> list:
    """
    Pencarian menggunakan TF-IDF + Cosine Similarity (Vector Space Model).

        cos(q, d) = Σ_t w(t,q) * w(t,d) / ( |q| * |d| )

    |d| memakai seluruh term dokumen (lihat compute_doc_norms).

    Returns
    -------
    list of (doc_id, score)
        Daftar dokumen terurut berdasarkan skor cosine similarity.
    """
    N = index_data["doc_count"]
    idx = index_data["index"]
    doc_norms = compute_doc_norms(index_data)

    # --- Preprocess query & bangun vektor query (TF-IDF) ---
    query_tokens = preprocess_text(query).split()
    if not query_tokens:
        return []
    query_tf = Counter(query_tokens)
    query_vector = {}
    for term, tf in query_tf.items():
        if term in idx:
            query_vector[term] = (1 + math.log10(tf)) * compute_idf(idx[term]["df"], N)
    q_norm = math.sqrt(sum(v ** 2 for v in query_vector.values()))
    if q_norm == 0:
        return []

    # --- Akumulasi dot product q · d lewat postings list ---
    dots = {}
    for term, w_q in query_vector.items():
        idf = compute_idf(idx[term]["df"], N)
        for p in idx[term]["postings"]:
            w_d = (1 + math.log10(p["tf"])) * idf
            dots[p["doc_id"]] = dots.get(p["doc_id"], 0.0) + w_q * w_d

    scores = [(d, dot / (q_norm * doc_norms[d])) for d, dot in dots.items() if dot > 0]
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:top_k]


# ---------------------------------------------------------------------------
# Entry point — demo
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import pandas as pd

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    index_path = os.path.join(BASE_DIR, "index", "inverted_index.json")
    data_path  = os.path.join(BASE_DIR, "data", "dataset_clean.csv")

    if not os.path.exists(index_path):
        print("ERROR: Jalankan indexing.py terlebih dahulu!")
    else:
        index_data = load_index(index_path)
        df = pd.read_csv(data_path, encoding="utf-8-sig")

        print("=" * 60)
        print("TF-IDF + COSINE SIMILARITY RETRIEVAL")
        print("=" * 60)

        query = "Indonesia juara ASEAN Cup"
        print(f"\nQuery: '{query}'")
        results = tfidf_search(query, index_data, top_k=10)

        for rank, (doc_id, score) in enumerate(results, 1):
            row = df[df["doc_id"] == doc_id].iloc[0]
            print(f"\n  [{rank}] {row['title']}")
            print(f"      Skor  : {score:.4f}")
            print(f"      URL   : {row['url']}")
            print(f"      Snippet: {row['content'][:100]}...")

