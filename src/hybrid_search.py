"""
=============================================================================
 Modul Hybrid Search — Reciprocal Rank Fusion (Tugas 3 IR, Pengayaan Opsi 1)
=============================================================================
 Menggabungkan peringkat dua metode yang berbeda sifat:
   - BM25            (lexical: unggul untuk nama orang / istilah persis)
   - Semantic Search (embedding: unggul untuk parafrase / sinonim)

 Reciprocal Rank Fusion (Cormack, Clarke & Buettcher, 2009):

        RRF(d) = Σ_i  1 / (k + rank_i(d))

   - rank_i(d) : peringkat dokumen d pada metode ke-i (mulai dari 1)
   - k         : konstanta peredam (default 60, nilai yang umum dipakai)
   - Dokumen yang tidak muncul di daftar suatu metode tidak mendapat
     kontribusi dari metode tersebut.

 Kelebihan RRF: hanya memakai PERINGKAT, sehingga tidak perlu menormalisasi
 skor BM25 (tak terbatas, mis. 12.4) dan skor cosine (0–1) yang skalanya
 berbeda.
=============================================================================
"""

RRF_K = 60


def reciprocal_rank_fusion(rankings: dict, k: int = RRF_K, top_k: int = 10) -> list:
    """
    Gabungkan beberapa daftar peringkat dengan RRF.

    Parameters
    ----------
    rankings : dict
        {nama_metode: [doc_id peringkat 1, doc_id peringkat 2, ...]}
    k : int
        Konstanta RRF.
    top_k : int
        Jumlah dokumen hasil gabungan yang dikembalikan.

    Returns
    -------
    list of (doc_id, rrf_score, ranks)
        ranks = {nama_metode: peringkat atau None} — berguna untuk menjelaskan
        mengapa dokumen muncul di hasil Hybrid.
    """
    scores, ranks = {}, {}
    for method, doc_ids in rankings.items():
        for rank, doc_id in enumerate(doc_ids, 1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
            ranks.setdefault(doc_id, {m: None for m in rankings})[method] = rank

    fused = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
    return [(doc_id, score, ranks[doc_id]) for doc_id, score in fused[:top_k]]


if __name__ == "__main__":
    # Contoh perhitungan manual (sesuai contoh di laporan)
    demo = {
        "bm25":     ["D35", "D12", "D7"],
        "semantic": ["D12", "D99", "D35"],
    }
    print("Contoh RRF (k=60):")
    for doc_id, score, r in reciprocal_rank_fusion(demo):
        print(f"  {doc_id}: RRF={score:.5f}  peringkat={r}")
