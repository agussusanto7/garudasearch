"""
=============================================================================
 Modul Semantic Search berbasis Embedding — Tugas 3 IR
=============================================================================
 Tahap D.2 pada instruksi Tugas 3:
   1. Ubah setiap dokumen menjadi embedding (vektor) dengan model Transformer
   2. Ubah query menjadi embedding dengan model yang SAMA
   3. Hitung cosine similarity embedding query vs embedding dokumen
   4. Urutkan dokumen berdasarkan skor kemiripan tertinggi (Top-K)

 Model  : intfloat/multilingual-e5-small (Sentence Transformers)
          - multilingual (mendukung Bahasa Indonesia), dilatih khusus untuk
            retrieval (pasangan query–passage), 384 dimensi, ~118M parameter
          - konvensi E5: query diberi awalan "query: ", dokumen "passage: "
 Chunking: dokumen panjang dipecah menjadi potongan ±200 kata (overlap 50
          kata) agar tidak terpotong oleh batas 512 token model. Judul
          disertakan di setiap potongan. Skor dokumen = skor potongan
          tertinggi (MaxP / max-passage aggregation).

 Catatan: sistem TIDAK "memahami makna" seperti manusia; sistem menghitung
 kedekatan representasi vektor yang dipelajari model dari data latih.
=============================================================================
"""

import os
import sys
import re
import json
import time
import numpy as np
import pandas as pd

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

MODEL_NAME = "intfloat/multilingual-e5-small"
QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "
CHUNK_WORDS = 200
CHUNK_OVERLAP = 50

EMB_DIR = os.path.join(BASE_DIR, "embeddings")
EMB_PATH = os.path.join(EMB_DIR, "chunk_embeddings.npy")
CHUNKS_PATH = os.path.join(EMB_DIR, "chunks.csv")
INFO_PATH = os.path.join(EMB_DIR, "embedding_info.json")
DATA_PATH = os.path.join(BASE_DIR, "data", "dataset_clean.csv")


# ---------------------------------------------------------------------------
# Chunking dokumen
# ---------------------------------------------------------------------------

def chunk_document(title: str, content: str,
                   chunk_words: int = CHUNK_WORDS,
                   overlap: int = CHUNK_OVERLAP) -> list:
    """
    Pecah isi dokumen menjadi potongan berjendela (sliding window) per kata.
    Setiap potongan diawali judul agar konteks topik tetap terbawa.
    Dokumen <= chunk_words kata menghasilkan 1 potongan saja.
    """
    words = str(content).split()
    step = chunk_words - overlap
    chunks = []
    for start in range(0, max(len(words), 1), step):
        piece = " ".join(words[start:start + chunk_words])
        chunks.append(f"{title}. {piece}")
        if start + chunk_words >= len(words):
            break
    return chunks


def build_chunk_table(df: pd.DataFrame) -> pd.DataFrame:
    """Bangun tabel potongan: chunk_id, doc_id, chunk_no, text."""
    rows = []
    for row in df.itertuples():
        for i, text in enumerate(chunk_document(row.title, row.content)):
            rows.append({"chunk_id": len(rows), "doc_id": row.doc_id,
                         "chunk_no": i, "text": text})
    return pd.DataFrame(rows)


def split_sentences(text: str) -> list:
    """Pisahkan teks menjadi kalimat (untuk pembuatan snippet penjelas)."""
    sents = re.split(r"(?<=[.!?])\s+", str(text))
    return [s.strip() for s in sents if len(s.split()) >= 4]


# ---------------------------------------------------------------------------
# Cosine similarity (eksplisit sesuai rumus)
# ---------------------------------------------------------------------------

def cosine_similarity_matrix(query_vec: np.ndarray, doc_matrix: np.ndarray) -> np.ndarray:
    """
    cos(q, d) = (q · d) / (||q|| * ||d||)
    Dihitung untuk satu vektor query terhadap seluruh baris doc_matrix.
    """
    q_norm = np.linalg.norm(query_vec)
    d_norm = np.linalg.norm(doc_matrix, axis=1)
    denom = np.clip(q_norm * d_norm, 1e-12, None)
    return (doc_matrix @ query_vec) / denom


# ---------------------------------------------------------------------------
# Mesin Semantic Search
# ---------------------------------------------------------------------------

class SemanticSearcher:
    """Semantic Search: embedding dokumen (per potongan) + cosine similarity."""

    def __init__(self, model_name: str = MODEL_NAME, device: str = "cpu"):
        from sentence_transformers import SentenceTransformer
        self.model_name = model_name
        self.model = SentenceTransformer(model_name, device=device)
        self.chunks = None
        self.embeddings = None

    # --- Encoding ---------------------------------------------------------
    def encode_passages(self, texts: list, batch_size: int = 32,
                        show_progress: bool = True) -> np.ndarray:
        import torch
        with torch.inference_mode():
            return self.model.encode([PASSAGE_PREFIX + t for t in texts],
                                     batch_size=batch_size,
                                     normalize_embeddings=True,
                                     convert_to_numpy=True,
                                     show_progress_bar=show_progress)

    def encode_query(self, query: str) -> np.ndarray:
        import torch
        with torch.inference_mode():
            return self.model.encode(QUERY_PREFIX + query,
                                     normalize_embeddings=True,
                                     convert_to_numpy=True)

    # --- Build & load index embedding --------------------------------------
    def build(self, df: pd.DataFrame, save: bool = True) -> dict:
        """Hitung embedding seluruh potongan dokumen lalu simpan ke disk."""
        import torch
        import transformers
        import sentence_transformers

        self.chunks = build_chunk_table(df)
        tokenizer = self.model.tokenizer
        max_len = self.model.max_seq_length
        n_tokens = [len(tokenizer.encode(PASSAGE_PREFIX + t)) for t in self.chunks["text"]]
        truncated = int(sum(n > max_len for n in n_tokens))

        print(f"Model            : {self.model_name}")
        print(f"Dokumen          : {df['doc_id'].nunique()}")
        print(f"Potongan (chunk) : {len(self.chunks)}")
        print(f"Token per chunk  : rata-rata {np.mean(n_tokens):.0f}, maks {max(n_tokens)} "
              f"(batas model {max_len}; terpotong: {truncated})")

        t0 = time.time()
        self.embeddings = self.encode_passages(self.chunks["text"].tolist())
        elapsed = time.time() - t0
        print(f"Embedding selesai: {elapsed:.1f} detik | dimensi {self.embeddings.shape[1]}")

        info = {
            "model_name": self.model_name,
            "model_source": f"https://huggingface.co/{self.model_name}",
            "embedding_dim": int(self.embeddings.shape[1]),
            "max_seq_length": int(max_len),
            "query_prefix": QUERY_PREFIX,
            "passage_prefix": PASSAGE_PREFIX,
            "chunk_words": CHUNK_WORDS,
            "chunk_overlap": CHUNK_OVERLAP,
            "aggregation": "MaxP (skor dokumen = skor potongan tertinggi)",
            "normalize_embeddings": True,
            "n_documents": int(df["doc_id"].nunique()),
            "n_chunks": int(len(self.chunks)),
            "mean_tokens_per_chunk": float(np.mean(n_tokens)),
            "max_tokens_per_chunk": int(max(n_tokens)),
            "chunks_truncated": truncated,
            "encode_seconds": round(elapsed, 2),
            "device": str(self.model.device),
            "versions": {
                "sentence_transformers": sentence_transformers.__version__,
                "transformers": transformers.__version__,
                "torch": torch.__version__,
            },
        }
        if save:
            os.makedirs(EMB_DIR, exist_ok=True)
            np.save(EMB_PATH, self.embeddings)
            self.chunks.to_csv(CHUNKS_PATH, index=False, encoding="utf-8-sig")
            with open(INFO_PATH, "w", encoding="utf-8") as f:
                json.dump(info, f, ensure_ascii=False, indent=2)
            print(f"Disimpan: {EMB_PATH}, {CHUNKS_PATH}, {INFO_PATH}")
        return info

    def load(self):
        """Muat embedding & tabel potongan yang sudah dihitung sebelumnya."""
        self.embeddings = np.load(EMB_PATH)
        self.chunks = pd.read_csv(CHUNKS_PATH, encoding="utf-8-sig")
        return self

    # --- Pencarian ---------------------------------------------------------
    def search(self, query: str, top_k: int = 10) -> list:
        """
        Cari dokumen paling mirip secara semantik.

        Returns
        -------
        list of (doc_id, score, best_chunk_text)
            Terurut dari skor cosine tertinggi; satu entri per dokumen.
        """
        if not query.strip():
            return []
        q_vec = self.encode_query(query)
        sims = cosine_similarity_matrix(q_vec, self.embeddings)

        # MaxP: ambil potongan terbaik untuk setiap dokumen
        order = np.argsort(-sims)
        seen, results = set(), []
        for idx in order:
            doc_id = self.chunks.at[idx, "doc_id"]
            if doc_id in seen:
                continue
            seen.add(doc_id)
            results.append((doc_id, float(sims[idx]), self.chunks.at[idx, "text"]))
            if len(results) >= top_k:
                break
        return results

    def best_sentence(self, query: str, text: str, q_vec: np.ndarray = None) -> tuple:
        """
        Cari kalimat dalam teks yang embedding-nya paling dekat dengan query.
        Dipakai HANYA untuk tampilan (snippet penjelas), bukan untuk ranking.
        """
        sents = split_sentences(text)
        if not sents:
            return str(text)[:250], 0.0
        if q_vec is None:
            q_vec = self.encode_query(query)
        s_vecs = self.encode_passages(sents, show_progress=False)
        sims = cosine_similarity_matrix(q_vec, s_vecs)
        i = int(np.argmax(sims))
        return sents[i], float(sims[i])


# ---------------------------------------------------------------------------
# Entry point — bangun embedding + demo
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.exists(DATA_PATH):
        print("ERROR: Jalankan src/data_preparation.py terlebih dahulu!")
        sys.exit(1)

    df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")
    searcher = SemanticSearcher()

    if not os.path.exists(EMB_PATH) or "--rebuild" in sys.argv:
        print("=" * 60)
        print("MEMBANGUN EMBEDDING DOKUMEN")
        print("=" * 60)
        searcher.build(df)
    else:
        searcher.load()

    titles = df.set_index("doc_id")["title"]
    query = "penjaga gawang yang menjadi pahlawan saat adu penalti"
    print("\n" + "=" * 60)
    print(f"DEMO SEMANTIC SEARCH — Query: '{query}'")
    print("=" * 60)
    for rank, (doc_id, score, _) in enumerate(searcher.search(query, top_k=5), 1):
        print(f"[{rank}] {doc_id} | cos={score:.4f} | {titles[doc_id]}")
