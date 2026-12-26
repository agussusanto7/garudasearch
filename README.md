<div align="center">

# 🦅 GarudaSearch Semantic — Modern Information Retrieval Studio

**Semantic Search & Hybrid Search (RRF) pada Korpus 1.177 Berita Timnas Indonesia**  
*Tugas 3 Mata Kuliah Temu Kembali Informasi (Information Retrieval) — Kelas C*  
*Program Studi Informatika · Fakultas Teknik · Universitas Muhammadiyah Malang (2026/2027)*

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-CPU-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![Sentence Transformers](https://img.shields.io/badge/Embedding-multilingual--e5--small-0D9488?style=for-the-badge)
![Flask](https://img.shields.io/badge/Flask-3.1-0F172A?style=for-the-badge&logo=flask&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Live-C81E1E?style=for-the-badge&logo=streamlit&logoColor=white)

<br />

[![🚀 Buka Live Demo GarudaSearch](https://img.shields.io/badge/%F0%9F%9A%80%20BUKA%20LIVE%20DEMO-garudasearch.streamlit.app-C81E1E?style=for-the-badge&logo=streamlit&logoColor=white)](https://garudasearch.streamlit.app/)

**Link Aplikasi Online:** https://garudasearch.streamlit.app/

**Kelompok Penyusun:**  
**Agus Susanto** (`202310370311373`) · **Boby Yohansyah** (`202310370311374`)

</div>

<p align="center">
  <a href="https://garudasearch.streamlit.app/" target="_blank">
    <img src="report_assets/prototype_home.png" alt="GarudaSearch Semantic — Halaman Utama & Interactive Retrieval Lab" width="100%" />
  </a>
</p>

---

## 📖 Ringkasan Project

**GarudaSearch Semantic** merupakan kelanjutan dari **Tugas 1** (Crawling berita Timnas Indonesia dari `detik.com` & `bola.com`) dan **Tugas 2** (Retrieval Klasik: Boolean, TF-IDF/VSM, dan Okapi BM25).

Pada **Tugas 3**, sistem ditingkatkan menggunakan pendekatan **Modern Information Retrieval** berbasis embedding **Sentence Transformers** untuk mengatasi keterbatasan *vocabulary mismatch* pada pencarian lexical, lalu dibandingkan secara adil terhadap **Okapi BM25** dan **TF-IDF (VSM)** memakai **koleksi, 12 query uji, dan 301 penilaian relevansi manual (`qrels`) yang sama**. Sebagai pengayaan (**Opsi 1**), ditambahkan **Hybrid Search** menggunakan **Reciprocal Rank Fusion (RRF)**.

| Komponen | Spesifikasi |
|---|---|
| **Koleksi Dokumen** | 1.177 berita bersih (`detik.com`: 623 · `bola.com`: 554) topik FIFA ASEAN Cup 2026 & Piala AFF 2026 *(5 duplikat template dibuang dari 1.182 awal)* |
| **Model Embedding** | [`intfloat/multilingual-e5-small`](https://huggingface.co/intfloat/multilingual-e5-small) — 384 dimensi, multibahasa, batas 512 token, inferensi CPU |
| **Chunking & Agregasi** | Sliding window **200 kata** (overlap 50 kata) + judul di tiap potongan → **1.885 chunk** (maks. 492 token; **0 terpotong**); skor dokumen = **MaxP** |
| **Kemiripan** | Cosine Similarity eksplisit atas vektor ternormalisasi (`query: ` / `passage: `) |
| **Metode Klasik** | Okapi BM25 (`k1 = 1,2`; `b = 0,75`) & TF-IDF + Cosine VSM *(normalisasi norma dokumen penuh ‖d‖ diperbaiki)* · 5.321 term unik |
| **Pengayaan (Opsi 1)** | **Hybrid Search** — Reciprocal Rank Fusion `RRF(BM25, Semantic)`, `k = 60`, kedalaman kandidat 100 |
| **Evaluasi** | 12 query (6 kata kunci + 6 parafrase), pooling Top-10, 301 penilaian manual (106 relevan), metrik `P@K`, `R@K`, `MRR@K`, `MAP@K` (`K = 5` & `10`) |
| **Prototipe Web** | 3 halaman interaktif (**Eksplorasi**, **Arsitektur & RRF**, **Benchmark**), kompatibel **Flask lokal** & **Streamlit Community Cloud** |

---

## 🖼️ Galeri Prototipe GarudaSearch Studio

Antarmuka dibangun dengan tema orisinal **Modern Sports-Editorial & Semantic Vector Studio** (Emblem Geometris Garuda 3D-tilt, Kanvas Konstelasi Vektor 384D saat mengetik, Radar Kemiripan Taktis, Bento Lab interaktif, Studio Simulasi RRF, dan Heatmap Evaluasi klik-langsung).

| 🔍 Semantic Search + Radar Kemiripan & Kalimat Penjelas | 🔀 Hybrid Search (RRF) + Peringkat Asal BM25 & Semantic |
| :---: | :---: |
| ![Hasil Semantic Search](report_assets/prototype_semantic.png) | ![Hasil Hybrid Search](report_assets/prototype_hybrid.png) |
| *Query bebas tanpa kata `"kiper"`/`"Audero"` → Emil Audero (`D199`) langsung `#1`, lengkap dengan Radar Kemiripan & kalimat terdekat secara vektor.* | *Query parafrase `Q8` (Indonesia vs Vietnam) → 5/5 hasil teratas relevan beserta peringkat asal BM25 & Semantic.* |

| ⚖️ Arena Bandingkan 4 Metode + Pelacak Lintas Kolom | 🏗️ Arsitektur 6 Stage & Studio Simulasi RRF Live |
| :---: | :---: |
| ![Arena Bandingkan 4 Metode](report_assets/prototype_compare.png) | ![Halaman Arsitektur dan RRF](report_assets/prototype_arsitektur.png) |
| *Query `Q7` (`mahasiswa`): Semantic mengangkat `D93` (kuliah di AS) ke `#1` sementara BM25/TF-IDF meleset; klik `"Ada di X metode"` untuk melacak lintas kolom.* | *Alur 6 tahap pipeline + simulator RRF interaktif yang menampilkan batang proporsi kontribusi BM25 vs Semantic secara real-time.* |

<details>
<summary><strong>📊 Lihat Screenshot Halaman Benchmark 12 Query & Audit Qrels Interaktif</strong></summary>
<br />
<p align="center">
  <img src="report_assets/prototype_benchmark.png" alt="Halaman Benchmark 12 Query" width="95%" />
</p>
</details>

---

## 📊 Hasil Evaluasi & Analisis (K = 10, 12 Query)

| Metode | P@10 | R@10 | MRR@10 | MAP@10 | MAP@10 Kata Kunci (`Q1–Q6`) | MAP@10 Parafrase (`Q7–Q12`) | Latensi (CPU) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Okapi BM25** | 0,575 | 0,706 | 0,903 | 0,674 | **0,776** | 0,573 | 0,7 ms |
| **TF-IDF (VSM)** | 0,475 | 0,565 | 0,788 | 0,478 | 0,564 | 0,392 | **0,6 ms** |
| **Semantic (E5)** | 0,592 | **0,774** | 0,917 | 0,712 | 0,716 | 0,707 | 12,3 ms |
| **Hybrid (RRF)** | **0,625** | 0,761 | **1,000** | **0,811** | 0,765 | **0,856** | 15,3 ms |

- **Query kata kunci (`Q1–Q6`):** BM25 unggul tipis (`MAP@10 0,776`) karena pencocokan istilah persis sangat efektif membedakan entitas serupa (mis. `Q3` *Piala AFF* vs *FIFA ASEAN Cup*).
- **Query parafrase (`Q7–Q12`):** Semantic (`0,707`) unggul jauh di atas BM25 (`0,573`), dan **Hybrid RRF** mencapai puncak tertinggi (`0,856`).
- **Kesimpulan objektif:** Tidak ada satu metode yang *selalu* lebih baik pada setiap query; kesimpulan hanya berlaku untuk koleksi dan 12 query yang diuji.

| Perbandingan Metrik (K = 10) | MAP@10 per Tipe Query |
| :---: | :---: |
| ![Grafik Evaluasi K=10](report_assets/chart_eval_k10.png) | ![Grafik MAP per Tipe Query](report_assets/chart_map_per_type.png) |

<details>
<summary><strong>📈 Lihat Grafik Tambahan (Heatmap per Query, Latensi CPU, Distribusi Panjang Dokumen)</strong></summary>
<br />

| Heatmap MAP@10 per Query | Latensi Pencarian (CPU) & Panjang Dokumen |
| :---: | :---: |
| ![Heatmap MAP per Query](report_assets/chart_map_per_query.png) | ![Latensi Pencarian](report_assets/chart_latency.png)<br><br>![Distribusi Panjang Dokumen](report_assets/chart_doc_length.png) |

</details>

---

## 📂 Struktur Direktori

```text
Tugas 3/
├── app.py                                        # Aplikasi web Flask (3 halaman + REST API JSON)
├── streamlit_app.py                              # Entrypoint deploy Streamlit Community Cloud (fullscreen bridge)
├── streamlit_component/index.html                # Jembatan RPC bidirectional Streamlit ↔ Flask
├── .streamlit/config.toml                        # Konfigurasi tema & server Streamlit
├── templates/                                    # Template Jinja2 (base, cari, cara_kerja, evaluasi, _garuda)
├── static/                                       # style.css, korpus.js (Vector Field & Radar), app.js
├── run_app.bat                                   # Launcher double-click lokal Windows
├── requirements.txt                              # Dependensi Python (PyTorch CPU-only + Streamlit + Flask)
├── data/
│   ├── dataset_crawling_ir.csv                   # Koleksi mentah hasil Tugas 1 (1.182 dokumen)
│   └── dataset_clean.csv                         # Setelah buang 5 duplikat (1.177) + teks semantic & preprocessed
├── index/
│   └── inverted_index.json                       # Inverted index judul+isi (5.321 term unik)
├── embeddings/
│   ├── chunk_embeddings.npy                      # 1.885 × 384 embedding float32
│   ├── chunks.csv                                # Teks tiap potongan (chunk_id, doc_id, chunk_no)
│   └── embedding_info.json                       # Metadata model, token stats, versi pustaka
├── src/
│   ├── data_preparation.py                       # D.1 pembersihan dataset & 2 representasi teks
│   ├── semantic_search.py                        # D.2 chunking, embedding E5, cosine MaxP, kalimat penjelas
│   ├── hybrid_search.py                          # E. Reciprocal Rank Fusion (k = 60)
│   ├── search_engine.py                          # Controller 4 metode, explain_rrf(), & CLI interaktif
│   ├── evaluation.py                             # 12 query, pooling Top-10, P@K / R@K / MRR / MAP
│   ├── visualization.py                          # Generator grafik laporan (colorblind-safe)
│   ├── bm25.py, indexing.py, preprocessing.py    # Metode klasik dari Tugas 2
│   └── tfidf_retrieval.py                        # TF-IDF VSM (normalisasi ‖d‖ diperbaiki)
├── evaluation/                                   # queries.csv, qrels.csv, runs_top10.csv, summary & per-query
├── report_assets/                                # 6 screenshot prototipe + 5 grafik evaluasi PNG
├── Tugas3_Semantic_Search_Modern_IR.ipynb        # Notebook eksperimen lengkap (seluruh sel sudah dijalankan)
├── Laporan_Tugas3_Semantic_Search_Modern_IR.pdf  # Laporan akhir lengkap (BAB I–VI, Daftar Pustaka, Lampiran)
└── Laporan_Tugas3_Semantic_Search_Modern_IR.docx # Versi Word laporan
```

---

## ⚙️ Instalasi & Menjalankan

Disarankan menggunakan **Python 3.11** dengan virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> Model embedding `intfloat/multilingual-e5-small` (±470 MB) diunduh otomatis dari Hugging Face saat pertama kali dijalankan dan langsung di-cache lokal.

### 1. Menjalankan Prototipe Web (Artefak Sudah Tersedia)
- **Double-click (Windows):** jalankan `run_app.bat` → otomatis membuka `http://127.0.0.1:5000`.
- **Mode Flask lokal:**
  ```bash
  python app.py
  ```
- **Mode Streamlit lokal (sama persis dengan versi Cloud):**
  ```bash
  streamlit run streamlit_app.py
  ```
- **Mode CLI & Evaluasi:**
  ```bash
  python src/search_engine.py        # CLI interaktif (:method semantic|hybrid|bm25|tfidf, :top N)
  python src/evaluation.py eval      # Hitung ulang metrik dari evaluation/qrels.csv
  ```

### 2. Deploy Online ke Streamlit Community Cloud
1. Push repository ini ke GitHub (file `.gitignore` sudah mengecualikan `.venv/` dan file video sementara).
2. Buka [share.streamlit.io](https://share.streamlit.io) → **Create app** → pilih repository & branch `main`.
3. Isi **Main file path:** `streamlit_app.py`, lalu di **Advanced settings** pilih **Python `3.11`**.
4. Klik **Deploy** — `requirements.txt` sudah dikonfigurasi memakai **PyTorch CPU-only** agar ringan dan lancar di kontainer Streamlit Cloud.

### 3. Build Ulang Pipeline dari Awal *(Opsional)*
```bash
python src/data_preparation.py       # 1. Pembersihan + preprocessing Sastrawi (±5 menit)
python src/indexing.py               # 2. Inverted index BM25 / TF-IDF
python src/semantic_search.py --rebuild  # 3. Embedding 1.885 chunk (±3,5 menit CPU)
python src/evaluation.py pool        # 4. (Opsional) Bangun ulang pool penilaian Top-10
```

---

## 🔌 REST API JSON

Saat `app.py` berjalan, tersedia 3 endpoint JSON:
- `GET /api/search?q=Emil+Audero+penalti+final&method=hybrid&top_k=5` — hasil Top-K, skor, peringkat asal, dan kalimat penjelas.
- `GET /api/rrf?q=Emil+Audero+penalti+final&top_k=6` — rincian kontribusi pecahan `1/(60 + rank)` BM25 vs Semantic.
- `GET /api/corpus` — daftar ringkas 1.177 judul korpus untuk visualisasi medan vektor.

---

## 📝 Catatan Metodologi

- **Ground truth manual (pooling gaya TREC):** Top-10 dari keempat metode digabung lalu setiap pasangan `(query, dokumen)` dinilai relevan (`1`) / tidak (`0`) berdasarkan kriteria tertulis di `evaluation/queries.csv`. Total **301 penilaian** (**106 relevan**).
- **Perbaikan TF-IDF (VSM):** Pada Tugas 2, `‖d‖` hanya dihitung dari term query; di Tugas 3 `‖d‖` dihitung dari seluruh term dokumen sesuai definisi VSM (MAP@10 naik dari ±0,35 ke 0,478).
- **Interpretasi skor cosine E5:** Skor terkumpul di rentang sempit (±0,80–0,92); yang bermakna adalah **urutan peringkat**, bukan angka absolut.
- Sistem **tidak "memahami" makna seperti manusia** — ia menghitung kedekatan representasi vektor di ruang 384 dimensi.

## 📚 Referensi
- Sentence Transformers — Semantic Search: https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html
- Sentence Transformers — Retrieve & Re-Rank: https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html
- Wang, L. dkk. (2024). *Multilingual E5 Text Embeddings: A Technical Report*. arXiv:2402.05672.
- Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). *Reciprocal Rank Fusion outperforms Condorcet and individual rank learning methods*. SIGIR.
- Robertson, S., & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond*.
