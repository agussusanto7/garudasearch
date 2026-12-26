"""
=============================================================================
 Modul Persiapan Dataset — Tugas 3 IR (Modern IR: Semantic Search)
=============================================================================
 Tahap D.1 pada instruksi Tugas 3:
   1. Muat koleksi dokumen hasil crawling Tugas 1 (dipakai juga di Tugas 2)
   2. Validasi identitas unik (doc_id) dan teks yang dapat diproses
   3. Bersihkan dokumen kosong & duplikat (isi artikel identik)
   4. Siapkan dua representasi teks dari dokumen yang SAMA:
        - text_semantic     : judul + isi asli (untuk model embedding,
                              tanpa stemming/stopword agar konteks utuh)
        - text_preprocessed : judul + isi yang sudah di-preprocess
                              (case folding, stopword, stemming Sastrawi)
                              untuk metode klasik BM25 / TF-IDF
 doc_id asli dari Tugas 1/2 DIPERTAHANKAN (tidak dinomori ulang) agar
 dokumen tetap dapat dilacak ke koleksi sebelumnya.
=============================================================================
"""

import os
import sys
import time
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.preprocessing import preprocess_text

RAW_PATH = os.path.join(BASE_DIR, "data", "dataset_crawling_ir.csv")
CLEAN_PATH = os.path.join(BASE_DIR, "data", "dataset_clean.csv")


def clean_collection(df: pd.DataFrame) -> tuple:
    """
    Bersihkan koleksi dokumen.

    Returns
    -------
    (df_clean, report) : (pd.DataFrame, dict)
        report berisi statistik pembersihan untuk dilaporkan di BAB II.
    """
    report = {"dokumen_awal": len(df)}

    # --- Validasi doc_id unik ---
    report["duplikat_doc_id"] = int(df["doc_id"].duplicated().sum())

    # --- Dokumen kosong (judul/isi null atau hanya spasi) ---
    df = df.copy()
    df["title"] = df["title"].fillna("").astype(str).str.strip()
    df["content"] = df["content"].fillna("").astype(str).str.strip()
    empty_mask = (df["content"] == "") | (df["title"] == "")
    report["dokumen_kosong"] = int(empty_mask.sum())
    df = df[~empty_mask]

    # --- Duplikat: URL sama, atau isi artikel identik (pertahankan yang pertama) ---
    dup_url = df["url"].duplicated(keep="first")
    report["duplikat_url"] = int(dup_url.sum())
    df = df[~dup_url]

    dup_content = df["content"].duplicated(keep="first")
    report["duplikat_isi"] = int(dup_content.sum())
    report["doc_id_duplikat_dibuang"] = df.loc[dup_content, "doc_id"].tolist()
    df = df[~dup_content]

    df = df.reset_index(drop=True)
    report["dokumen_akhir"] = len(df)
    return df, report


def prepare_dataset(raw_path: str = RAW_PATH, output_path: str = CLEAN_PATH) -> pd.DataFrame:
    """Jalankan seluruh tahap persiapan dataset dan simpan ke CSV."""
    print("=" * 60)
    print("PERSIAPAN DATASET (Tahap D.1)")
    print("=" * 60)

    df_raw = pd.read_csv(raw_path, encoding="utf-8-sig")
    print(f"Kolom dataset : {list(df_raw.columns)}")

    df, report = clean_collection(df_raw)
    for k, v in report.items():
        print(f"  {k:<26}: {v}")

    # --- Representasi teks untuk Semantic Search (teks asli) ---
    df["text_semantic"] = df["title"] + ". " + df["content"]

    # --- Representasi teks untuk metode klasik (preprocessed) ---
    print("\nPreprocessing teks untuk BM25/TF-IDF (Sastrawi)...")
    t0 = time.time()
    df["title_preprocessed"] = [preprocess_text(t) for t in df["title"]]
    df["content_preprocessed"] = [preprocess_text(c) for c in df["content"]]
    df["text_preprocessed"] = df["title_preprocessed"] + " " + df["content_preprocessed"]
    print(f"Selesai dalam {time.time() - t0:.1f} detik")

    df["jumlah_kata"] = df["content"].str.split().str.len()
    print("\nStatistik panjang isi (kata): "
          f"rata-rata {df['jumlah_kata'].mean():.0f}, median {df['jumlah_kata'].median():.0f}, "
          f"min {df['jumlah_kata'].min()}, maks {df['jumlah_kata'].max()}")
    print(f"Distribusi sumber: {df['sumber'].value_counts().to_dict()}")

    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"\nDataset bersih disimpan ke: {output_path}  (bentuk: {df.shape})")
    return df


if __name__ == "__main__":
    prepare_dataset()
