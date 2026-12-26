# Naskah & Storyboard Video Demonstrasi — GarudaSearch Semantic

**Mata Kuliah:** Temu Kembali Informasi — Tugas 3 (Modern IR: Semantic Search & Hybrid Search)  
**Kelas:** C — Program Studi Informatika, Universitas Muhammadiyah Malang  
**Pembicara (50:50 bergantian):**
- **Agus Susanto** — NIM `202310370311373` (`6 bagian: A1–A6`, ~355 kata)
- **Boby Yohansyah** — NIM `202310370311374` (`6 bagian: B1–B6`, ~355 kata)

**Target Durasi Video Final:** **±5 menit 45 detik** *(syarat tugas: 5–7 menit)*  
**Gaya Bahasa:** Santai, komunikatif, sopan, mengalir natural (tidak kaku).  
**Gaya Visual Final:** *GarudaSearch Broadcast Studio* (Obsidian `#0b1120` + Merah Garuda `#c81e1e` + Emas `#eab308`, bumper babak modern, bingkai kamera PiP + nameplate NIM, callout angka kunci, zoom animasi fitur website & cuplikan repo/notebook, serta subtitle sinkron).

---

## Panduan Singkat Sebelum Rekam (1 Video per Orang)

1. **Cukup rekam 1 video per orang:** `agus.mp4` (membaca bagian `A1` s.d. `A6` berurutan) dan `boby.mp4` (membaca bagian `B1` s.d. `B6` berurutan).
2. **Jeda antar bagian:** Setelah selesai satu bagian, **diam dan senyum santai ke kamera sekitar 2 detik** sebelum lanjut bagian berikutnya. *(Jika lupa jeda tetap aman, bisa saya potong otomatis — dan kalau salah ucap di tengah satu bagian, jangan stop rekaman: cukup diam 2 detik lalu ulang bagian itu saja!)*
3. **Framing kamera:** Posisi **landscape (mendatar 16:9)**, wajah di tengah frame sejajar mata, beri sedikit ruang di atas kepala.
4. **Teleprompter alami:** Taruh teks naskah di bagian atas layar dekat kamera agar mata terlihat menatap penonton.
5. **Simpan file rekaman** ke folder `video_demo/raw/` sebagai `agus.mp4` dan `boby.mp4`, lalu kabari saya untuk tahap produksi video otomatis!

---

## Peta Alur & Estimasi Durasi

| No | Kode | Pembicara | Topik & Fokus Analisis | Estimasi |
|---:|:---:|---|---|---:|
| 01 | `A1` | **Agus** | Salam, perkenalan Kelas C, pengenalan GarudaSearch | 0:25 |
| 02 | `B1` | **Boby** | Latar belakang Tugas 2 → masalah *vocabulary mismatch* & solusi Tugas 3 | 0:30 |
| 03 | `A2` | **Agus** | Dataset 1.182 → 1.177 berita (2 media) + pembersihan 5 duplikat & struktur repo | 0:30 |
| 04 | `B2` | **Boby** | Cara kerja metode klasik (TF-IDF perbaikan norma penuh & BM25) | 0:28 |
| 05 | `A3` | **Agus** | Cara kerja Semantic Search (chunking 200 kata, 0 terpotong, E5 384D, MaxP) | 0:32 |
| 06 | `B3` | **Boby** | Pengayaan Hybrid Search (RRF `k=60`) + demo live Studio Simulasi RRF | 0:32 |
| 07 | `A4` | **Agus** | **Live Demo Kasus 1:** Query bebas tanpa kata `"kiper"`/`"Audero"` + Radar Kemiripan | 0:32 |
| 08 | `B4` | **Boby** | **Live Demo Kasus 2 (Parafrase Q7):** Semantic menang telak (`D93` Mahasiswa ↔ Kuliah) | 0:30 |
| 09 | `A5` | **Agus** | **Live Demo Kasus 3 (Hybrid Q8):** 5/5 relevan + pelacak lintas kolom Bandingkan | 0:30 |
| 10 | `B5` | **Boby** | **Analisis Kritis (Kasus Q3):** Kejujuran ilmiah saat BM25 mengalahkan Semantic | 0:32 |
| 11 | `A6` | **Agus** | Benchmark 12 Query (pooling 301 qrels, MAP/MRR/Recall, Kata Kunci vs Parafrase) | 0:34 |
| 12 | `B6` | **Boby** | Latensi CPU, kesimpulan objektif, keterbatasan jujur & penutup (+ salam Agus) | 0:32 |
| — | — | — | *Bumper Intro + 3 Bumper Babak + Outro (~18 detik)* | **~5:45** |

---

## BAGIAN 1 — MASTER SCRIPT & STORYBOARD VISUAL (Urutan Video Final)

> *[00:00–00:04] **BUMPER INTRO GARUDA BROADCAST:** Animasi sayap emblem Garuda Merah-Emas menyala di atas garis taktis lapangan obsidian → muncul judul `GARUDASEARCH SEMANTIC · TUGAS 3 TEMU KEMBALI INFORMASI` → transisi wipe bersih ke halaman utama web.*

### Segmen 01 (`A1`) — AGUS | Opening & Pengenalan Prototipe (~25 detik)
- **Visual & Animasi:** Halaman `Eksplorasi` GarudaSearch tampil penuh. Kamera Agus muncul di pojok kanan atas dengan nameplate `AGUS SUSANTO · 202310370311373 · KELAS C`. Kursor mengarah ke Emblem Garuda Geometris (efek 3D tilt + klik → ticker fakta IR muncul, sinar konstelasi vektor berdenyut halus).
- **Ucapan Agus:**
  > "Assalamualaikum warahmatullahi wabarakatuh. Halo semuanya, perkenalkan saya Agus Susanto dengan NIM akhir 373 dari Kelas C, bersama rekan saya Boby Yohansyah dengan NIM akhir 374. Di video kali ini, kami mau mendemokan hasil Tugas 3 Temu Kembali Informasi kami, yaitu **GarudaSearch Semantic** — sistem pencarian berita Timnas Indonesia yang memadukan pendekatan klasik dan modern."

### Segmen 02 (`B1`) — BOBY | Masalah Vocabulary Mismatch & Solusi Tugas 3 (~30 detik)
- **Visual & Animasi:** Kamera berganti ke Boby (`BOBY YOHANSYAH · 202310370311374 · KELAS C`). Layar scroll mulus ke **Bento Card 01 (Semantic Vector Arena)** → klik toggle **`Lexical`** (`Match: 0 kata`) lalu klik **`Vektor E5`** (`cos ≈ 0.854`, spotlight animasi membandingkan `"mahasiswa"` ↔ `"Kuliah Finance di Georgetown"`).
- **Ucapan Boby:**
  > "Assalamualaikum warahmatullahi wabarakatuh. Nah, di Tugas 2 kemarin, sistem kita sebenarnya sudah bisa mencari berita pakai metode klasik seperti TF-IDF dan Okapi BM25. Tapi, metode klasik itu mengandalkan kecocokan kata persis. Jadi kalau pengguna ngetik 'penjaga gawang' sementara beritanya pakai kata 'kiper', atau cari 'mahasiswa' tapi artikelnya menulis 'kuliah', hasilnya bisa meleset. Makanya di Tugas 3 ini, kami tambahkan **Semantic Search berbasis embedding** dan pengayaan **Hybrid Search**."

> *[BUMPER BABAK 01 — 3 detik]: `BABAK 01 · DATASET & ARSITEKTUR PIPELINE`*

### Segmen 03 (`A2`) — AGUS | Dataset 1.177 Berita & Pembersihan (~30 detik)
- **Visual & Animasi:** Tampilkan cuplikan struktur project/repo & halaman `Arsitektur & RRF` (`STAGE 01` & `STAGE 02`) + *callout motion graphic* `1.182 → 1.177 Berita (detik.com 623 · bola.com 554)` dan `5 Duplikat Template Dibuang`.
- **Ucapan Agus:**
  > "Untuk koleksinya, kami pakai ulang data hasil crawling Tugas 1 tentang Timnas Indonesia di ajang FIFA ASEAN Cup dan Piala AFF 2026 dari dua media, yaitu detik.com dan bola.com. Dari 1.182 artikel awal, setelah dicek ada 5 artikel dengan isi identik — semuanya artikel template *Link Live Streaming* — jadi kami buang hingga tersisa **1.177 berita bersih** dengan ID dokumen asli yang tetap dipertahankan. Dari dokumen yang sama, kami siapkan teks yang di-stemming Sastrawi untuk metode klasik, dan teks utuh untuk Semantic Search."

### Segmen 04 (`B2`) — BOBY | Metode Klasik Pembanding & Perbaikan TF-IDF (~28 detik)
- **Visual & Animasi:** Sorot `STAGE 03` (`5.321 Term`) lalu tampilkan animasi **Bento Card 02** (geser *BM25 Saturation Slider* dari `1×` ke `6×` memperlihatkan kurva saturasi + bar IDF nyata `indonesia 0.02` hingga `skripsi 3.07`) dengan callout `Perbaikan VSM: ‖d‖ Penuh`.
- **Ucapan Boby:**
  > "Untuk pembanding klasiknya, kami bangun ulang inverted index dari gabungan judul dan isi yang memuat 5.321 kata unik. Di **TF-IDF**, kami juga perbaiki bug normalisasi dari Tugas 2 supaya panjang vektor dokumen dihitung dari seluruh kata di artikel, bukan hanya kata query. Sedangkan di **Okapi BM25** dengan k1 satu koma dua dan b nol koma tujuh lima, pengulangan kata yang terlalu banyak diredam sekaligus panjang dokumennya dinormalkan."

### Segmen 05 (`A3`) — AGUS | Arsitektur Semantic Search (Chunking, E5 & MaxP) (~32 detik)
- **Visual & Animasi:** Sorot `STAGE 04` & `STAGE 05` di halaman `Arsitektur & RRF` + *animated diagram callout*: `200 kata / overlap 50 → 1.885 Chunk (Maks 492 Token · 0 Terpotong)` → `intfloat/multilingual-e5-small (384 Dimensi) → Cosine MaxP`.
- **Ucapan Agus:**
  > "Sekarang masuk ke inti Tugas 3, yaitu **Semantic Search**. Karena panjang artikel berita bisa mencapai 1.400 kata sementara batas model hanya 512 token, tiap berita kami pecah pakai *sliding window* 200 kata dengan overlap 50 kata, dan judulnya selalu disisipkan di awal potongan. Hasilnya ada **1.885 potongan** dan nol potongan yang terpotong batas token. Semuanya diubah jadi vektor 384 dimensi memakai model **multilingual-e5-small** dengan prefix *passage* dan *query*, lalu skor dokumen diambil dari potongan termiripnya atau **MaxP**."

### Segmen 06 (`B3`) — BOBY | Pengayaan Hybrid Search (RRF) & Live Simulator (~32 detik)
- **Visual & Animasi:** Scroll ke **Studio Simulasi RRF Broadcast** (`#rrf-studio`, latar obsidian). Klik preset **`Q10 · Pemain Kelelahan`** → daftar Top-6 muncul live dengan animasi **batang proporsi biru (BM25) vs toska (Semantic)** → zoom halus pada dokumen `#3 D554` (`BM25 #9 + Semantic #10 → Hybrid #3`).
- **Ucapan Boby:**
  > "Untuk pengayaannya, kami memilih **Hybrid Search dengan Reciprocal Rank Fusion** atau RRF memakai konstanta k sama dengan 60. Kelebihannya, RRF hanya menggabungkan peringkat dari 100 kandidat teratas BM25 dan Semantic tanpa perlu repot menyamakan skala skor keduanya. Seperti yang terlihat di simulator ini untuk query pemain kelelahan, artikel soal Calvin Verdonk cuma ada di peringkat 9 BM25 dan peringkat 10 Semantic, tapi karena konsisten muncul di keduanya, RRF langsung mengangkatnya ke peringkat 3."

> *[BUMPER BABAK 02 — 3 detik]: `BABAK 02 · LIVE DEMO & ANALISIS STUDI KASUS`*

### Segmen 07 (`A4`) — AGUS | Live Demo Kasus 1: Semantic Search + Radar Kemiripan (~32 detik)
- **Visual & Animasi:** Kembali ke `Eksplorasi`. Ketik huruf per huruf `"penjaga gawang yang menjadi pahlawan saat adu penalti"` (konstelasi vektor menyala emas-merah & ticker bereaksi!) → klik **Telusuri** (`Semantic`) → hasil Top-5 tampil → kursor hover kartu **`#1 D199`** (*Emil Audero Gagalkan Penalti Thailand*) sehingga titik `1` menyala emas di **Radar Kemiripan Taktis** + spotlight ke kotak **Kalimat Terdekat** dan **Inspeksi Query**.
- **Ucapan Agus:**
  > "Oke, langsung kita demokan di GarudaSearch. Pertama saya ketik kalimat bebas: *'penjaga gawang yang menjadi pahlawan saat adu penalti'*. Perhatikan, saya tidak menulis kata 'kiper' atau nama pemain sama sekali. Begitu kita cari dengan **Semantic**, artikel Emil Audero menggagalkan penalti Thailand langsung muncul di peringkat 1. Di sebelah kanan, **Radar Kemiripan** memetakan jarak skor dokumen terhadap titik query, dan di bawah judul ada **kalimat terdekat secara vektor** biar pengguna paham alasan artikelnya ketemu."

### Segmen 08 (`B4`) — BOBY | Live Demo Kasus 2: Parafrase Q7 di Arena Bandingkan (~30 detik)
- **Visual & Animasi:** Ketik query **Q7** (`"pemain timnas yang masih berstatus mahasiswa"`) → pilih mode **`Bandingkan`** → keempat kolom (`TF-IDF`, `BM25`, `Semantic`, `Hybrid`) muncul berdampingan → zoom pada kolom **Semantic #1 `D93`** (*Mitchell Baker... Ternyata Kuliah Finance di AS*) dengan callout `"Tanpa kata 'mahasiswa' → Semantic #1 · BM25 di luar Top-10"`.
- **Ucapan Boby:**
  > "Sekarang kita uji contoh parafrase lain di mode **Bandingkan 4 Metode**, yaitu query Q7: *'pemain timnas yang masih berstatus mahasiswa'*. Menarik sekali, di kolom **Semantic** peringkat pertamanya langsung artikel Mitchell Baker yang ternyata kuliah Finance di Amerika Serikat. Padahal di isi artikelnya tidak ada kata 'mahasiswa' sama sekali — yang dipakai kata 'kuliah' dan 'Georgetown University'. Di BM25 dan TF-IDF, artikel ini bahkan tidak masuk 10 besar."

### Segmen 09 (`A5`) — AGUS | Live Demo Kasus 3: Hybrid Menang di Q8 + Pelacak Lintas Kolom (~30 detik)
- **Visual & Animasi:** Uji query **Q8** (`"Indonesia dipermalukan Vietnam tanpa balas di kandang sendiri"`) di mode **`Bandingkan`** → klik tombol **`Ada di 3 metode`** / **`Ada di 4 metode`** pada `D519` (*Indonesia Digebuk Vietnam*) sehingga pelacak lintas kolom menyorot kartu di beberapa kolom → pindah sebentar ke tab **`Hybrid`** (animasi FLIP menggeser kartu!) memperlihatkan 5 dari 5 hasil relevan + tag peringkat asal `BM25` & `Semantic`.
- **Ucapan Agus:**
  > "Lanjut ke query Q8 tentang kekalahan Indonesia dari Vietnam tanpa balas di kandang. Di BM25, dua peringkat teratasnya malah meleset ke laga lain karena kebetulan punya kata dasar yang sama. Sebaliknya, Semantic menangkap parafrase seperti 'dihajar' dan 'digebuk'. Nah, ketika kita pakai **Hybrid RRF** dan kita lacak lintas kolom, dokumen yang kuat di kedua metode naik ke puncak — hasilnya 5 dari 5 berita teratas di Hybrid semuanya relevan."

### Segmen 10 (`B5`) — BOBY | Analisis Kritis Jujur: Saat BM25 Mengalahkan Semantic (Q3) (~32 detik)
- **Visual & Animasi:** Klik tab **`Benchmark`** → scroll ke **Heatmap 12 Query** → klik langsung baris **`Q3`** (*Mitchell Baker top skor Piala AFF*) → panel Audit Qrels 2×2 muncul → zoom ke perbandingan **BM25 (`3/5` relevan di #1–#3)** vs **Semantic (`#1 D685` Top Skor FIFA ASEAN Cup — ditandai tidak relevan `–`)** + callout `"Turnamen Berbeda: Piala AFF ≠ FIFA ASEAN Cup"`.
- **Ucapan Boby:**
  > "Tapi penting banget dicatat: **Semantic Search tidak selalu lebih baik**. Coba kita lihat audit query **Q3**, *'Mitchell Baker top skor Piala AFF'*. Di sini justru **BM25 jauh lebih akurat**, menempatkan tiga berita top skor Piala AFF di peringkat 1 sampai 3. Sementara Semantic malah meletakkan berita top skor **FIFA ASEAN Cup** di peringkat pertama. Kenapa? Karena bagi vektor embedding, 'Piala AFF' dan 'FIFA ASEAN Cup' sama-sama turnamen Asia Tenggara sehingga vektornya sangat berdekatan, sedangkan pencocokan kata persis BM25 bisa membedakannya."

> *[BUMPER BABAK 03 — 3 detik]: `BABAK 03 · BENCHMARK 12 QUERY & KESIMPULAN`*

### Segmen 11 (`A6`) — AGUS | Evaluasi Kuantitatif 12 Query (Kata Kunci vs Parafrase) (~34 detik)
- **Visual & Animasi:** Scroll ke atas halaman **`Benchmark`**. Sorot 4 KPI Hero Tiles (`MAP@10 0.811`, `MRR@10 1.000`, `Recall@10 0.774`, `Latensi 15.3 ms`). Di Interactive Scoreboard, klik toggle **`Kata Kunci`** (tampak BM25 tertinggi `0.776`) lalu klik toggle **`Parafrase`** (tampak Semantic `0.707` melesat jauh di atas BM25 `0.573` dan Hybrid tertinggi `0.856`)!
- **Ucapan Agus:**
  > "Untuk evaluasi menyeluruh, kami uji 12 query — enam kata kunci dan enam parafrase — dengan metode pooling Top-10 yang menghasilkan 301 penilaian relevansi manual dan 106 dokumen relevan. Pada K sama dengan 10, urutan MAP-nya adalah **Hybrid tertinggi di 0,811** dengan **MRR sempurna 1,000**, disusul Semantic 0,712 dengan Recall tertinggi 0,774, lalu BM25 0,674, dan TF-IDF 0,478. Polanya sangat jelas: kalau kita filter ke query **kata kunci**, BM25 paling unggul di 0,776; tapi begitu masuk ke **parafrase**, Semantic dan Hybrid melesat jauh meninggalkan metode klasik."

### Segmen 12 (`B6`) — BOBY | Latensi, Keterbatasan Jujur & Penutup (~32 detik)
- **Visual & Animasi:** Buka tabel lengkap & latensi di `Benchmark` (`BM25 0,7 ms`, `TF-IDF 0,6 ms`, `Semantic 12,3 ms`, `Hybrid 15,3 ms` di CPU) → kembali ke halaman `Eksplorasi` GarudaSearch dengan tampilan emblem Garuda berkilau → tampilkan *outro card* berisi nama kelompok, NIM, dan link repo/aplikasi.
- **Ucapan Boby:**
  > "Dari sisi kecepatan di CPU, BM25 dan TF-IDF selesai di bawah 1 milidetik, sedangkan Semantic sekitar 12 milidetik dan Hybrid 15 milidetik — tetap sangat responsif. Kesimpulannya, tidak ada satu metode yang selalu unggul di semua kondisi, dan perlu diingat sistem ini menghitung kedekatan vektor, bukan memahami makna seperti manusia. Evaluasi kami juga masih terbatas pada 12 query dan satu model embedding. Sekian demonstrasi GarudaSearch Semantic dari kami berdua, mohon maaf jika ada kekurangan. Terima kasih, wassalamualaikum warahmatullahi wabarakatuh."

*(Opsional: di 3 detik terakhir, wajah Agus bisa muncul berdampingan / bergantian sebentar ikut mengangguk dan mengucapkan "Wassalamualaikum warahmatullahi wabarakatuh!" untuk penutup kompak berdua!)*

---

## BAGIAN 2 — LEMBAR TELEPROMPTER KHUSUS **AGUS SUSANTO** (`agus.mp4`)

> **Instruksi Agus:** Rekam **1 video utuh** dari `A1` sampai `A6`. Di setiap tulisan **`[JEDA DIAM 2 DETIK]`**, diam santai sambil tersenyum 2 detik ke kamera. Kalau ada yang salah ucap, diam 2 detik lalu ulang bagian itu saja — tidak perlu stop kamera!

### `A1` — Opening
> Assalamualaikum warahmatullahi wabarakatuh. Halo semuanya, perkenalkan saya Agus Susanto dengan NIM akhir 373 dari Kelas C, bersama rekan saya Boby Yohansyah dengan NIM akhir 374. Di video kali ini, kami mau mendemokan hasil Tugas 3 Temu Kembali Informasi kami, yaitu GarudaSearch Semantic — sistem pencarian berita Timnas Indonesia yang memadukan pendekatan klasik dan modern.

**`[JEDA DIAM 2 DETIK]`**

### `A2` — Dataset & Pembersihan
> Untuk koleksinya, kami pakai ulang data hasil crawling Tugas 1 tentang Timnas Indonesia di ajang FIFA ASEAN Cup dan Piala AFF 2026 dari dua media, yaitu detik.com dan bola.com. Dari 1.182 artikel awal, setelah dicek ada 5 artikel dengan isi identik — semuanya artikel template Link Live Streaming — jadi kami buang hingga tersisa 1.177 berita bersih dengan ID dokumen asli yang tetap dipertahankan. Dari dokumen yang sama, kami siapkan teks yang di-stemming Sastrawi untuk metode klasik, dan teks utuh untuk Semantic Search.

**`[JEDA DIAM 2 DETIK]`**

### `A3` — Cara Kerja Semantic Search
> Sekarang masuk ke inti Tugas 3, yaitu Semantic Search. Karena panjang artikel berita bisa mencapai 1.400 kata sementara batas model hanya 512 token, tiap berita kami pecah pakai sliding window 200 kata dengan overlap 50 kata, dan judulnya selalu disisipkan di awal potongan. Hasilnya ada 1.885 potongan dan nol potongan yang terpotong batas token. Semuanya diubah jadi vektor 384 dimensi memakai model multilingual-e5-small dengan prefix passage dan query, lalu skor dokumen diambil dari potongan termiripnya atau MaxP.

**`[JEDA DIAM 2 DETIK]`**

### `A4` — Live Demo Kasus 1 (Semantic + Radar)
> Oke, langsung kita demokan di GarudaSearch. Pertama saya ketik kalimat bebas: 'penjaga gawang yang menjadi pahlawan saat adu penalti'. Perhatikan, saya tidak menulis kata 'kiper' atau nama pemain sama sekali. Begitu kita cari dengan Semantic, artikel Emil Audero menggagalkan penalti Thailand langsung muncul di peringkat 1. Di sebelah kanan, Radar Kemiripan memetakan jarak skor dokumen terhadap titik query, dan di bawah judul ada kalimat terdekat secara vektor biar pengguna paham alasan artikelnya ketemu.

**`[JEDA DIAM 2 DETIK]`**

### `A5` — Live Demo Kasus 3 (Hybrid Q8 + Pelacak)
> Lanjut ke query Q8 tentang kekalahan Indonesia dari Vietnam tanpa balas di kandang. Di BM25, dua peringkat teratasnya malah meleset ke laga lain karena kebetulan punya kata dasar yang sama. Sebaliknya, Semantic menangkap parafrase seperti 'dihajar' dan 'digebuk'. Nah, ketika kita pakai Hybrid RRF dan kita lacak lintas kolom, dokumen yang kuat di kedua metode naik ke puncak — hasilnya 5 dari 5 berita teratas di Hybrid semuanya relevan.

**`[JEDA DIAM 2 DETIK]`**

### `A6` — Evaluasi 12 Query (Kata Kunci vs Parafrase)
> Untuk evaluasi menyeluruh, kami uji 12 query — enam kata kunci dan enam parafrase — dengan metode pooling Top-10 yang menghasilkan 301 penilaian relevansi manual dan 106 dokumen relevan. Pada K sama dengan 10, urutan MAP-nya adalah Hybrid tertinggi di 0,811 dengan MRR sempurna 1,000, disusul Semantic 0,712 dengan Recall tertinggi 0,774, lalu BM25 0,674, dan TF-IDF 0,478. Polanya sangat jelas: kalau kita filter ke query kata kunci, BM25 paling unggul di 0,776; tapi begitu masuk ke parafrase, Semantic dan Hybrid melesat jauh meninggalkan metode klasik.

**`[JEDA DIAM 2 DETIK]`** *(Opsional tambah salam penutup singkat: "Terima kasih, wassalamualaikum warahmatullahi wabarakatuh." lalu selesai!)*

---

## BAGIAN 3 — LEMBAR TELEPROMPTER KHUSUS **BOBY YOHANSYAH** (`boby.mp4`)

> **Instruksi Boby:** Rekam **1 video utuh** dari `B1` sampai `B6`. Di setiap tulisan **`[JEDA DIAM 2 DETIK]`**, diam santai sambil tersenyum 2 detik ke kamera. Kalau ada yang salah ucap, diam 2 detik lalu ulang bagian itu saja — tidak perlu stop kamera!

### `B1` — Masalah Vocabulary Mismatch
> Assalamualaikum warahmatullahi wabarakatuh. Nah, di Tugas 2 kemarin, sistem kita sebenarnya sudah bisa mencari berita pakai metode klasik seperti TF-IDF dan Okapi BM25. Tapi, metode klasik itu mengandalkan kecocokan kata persis. Jadi kalau pengguna ngetik 'penjaga gawang' sementara beritanya pakai kata 'kiper', atau cari 'mahasiswa' tapi artikelnya menulis 'kuliah', hasilnya bisa meleset. Makanya di Tugas 3 ini, kami tambahkan Semantic Search berbasis embedding dan pengayaan Hybrid Search.

**`[JEDA DIAM 2 DETIK]`**

### `B2` — Metode Klasik Pembanding
> Untuk pembanding klasiknya, kami bangun ulang inverted index dari gabungan judul dan isi yang memuat 5.321 kata unik. Di TF-IDF, kami juga perbaiki bug normalisasi dari Tugas 2 supaya panjang vektor dokumen dihitung dari seluruh kata di artikel, bukan hanya kata query. Sedangkan di Okapi BM25 dengan k1 satu koma dua dan b nol koma tujuh lima, pengulangan kata yang terlalu banyak diredam sekaligus panjang dokumennya dinormalkan.

**`[JEDA DIAM 2 DETIK]`**

### `B3` — Pengayaan Hybrid Search (RRF)
> Untuk pengayaannya, kami memilih Hybrid Search dengan Reciprocal Rank Fusion atau RRF memakai konstanta k sama dengan 60. Kelebihannya, RRF hanya menggabungkan peringkat dari 100 kandidat teratas BM25 dan Semantic tanpa perlu repot menyamakan skala skor keduanya. Seperti yang terlihat di simulator ini untuk query pemain kelelahan, artikel soal Calvin Verdonk cuma ada di peringkat 9 BM25 dan peringkat 10 Semantic, tapi karena konsisten muncul di keduanya, RRF langsung mengangkatnya ke peringkat 3.

**`[JEDA DIAM 2 DETIK]`**

### `B4` — Live Demo Kasus 2 (Parafrase Q7)
> Sekarang kita uji contoh parafrase lain di mode Bandingkan 4 Metode, yaitu query Q7: 'pemain timnas yang masih berstatus mahasiswa'. Menarik sekali, di kolom Semantic peringkat pertamanya langsung artikel Mitchell Baker yang ternyata kuliah Finance di Amerika Serikat. Padahal di isi artikelnya tidak ada kata 'mahasiswa' sama sekali — yang dipakai kata 'kuliah' dan 'Georgetown University'. Di BM25 dan TF-IDF, artikel ini bahkan tidak masuk 10 besar.

**`[JEDA DIAM 2 DETIK]`**

### `B5` — Analisis Kritis (Kasus Q3: BM25 Mengalahkan Semantic)
> Tapi penting banget dicatat: Semantic Search tidak selalu lebih baik. Coba kita lihat audit query Q3, 'Mitchell Baker top skor Piala AFF'. Di sini justru BM25 jauh lebih akurat, menempatkan tiga berita top skor Piala AFF di peringkat 1 sampai 3. Sementara Semantic malah meletakkan berita top skor FIFA ASEAN Cup di peringkat pertama. Kenapa? Karena bagi vektor embedding, 'Piala AFF' dan 'FIFA ASEAN Cup' sama-sama turnamen Asia Tenggara sehingga vektornya sangat berdekatan, sedangkan pencocokan kata persis BM25 bisa membedakannya.

**`[JEDA DIAM 2 DETIK]`**

### `B6` — Latensi, Keterbatasan & Penutup
> Dari sisi kecepatan di CPU, BM25 dan TF-IDF selesai di bawah 1 milidetik, sedangkan Semantic sekitar 12 milidetik dan Hybrid 15 milidetik — tetap sangat responsif. Kesimpulannya, tidak ada satu metode yang selalu unggul di semua kondisi, dan perlu diingat sistem ini menghitung kedekatan vektor, bukan memahami makna seperti manusia. Evaluasi kami juga masih terbatas pada 12 query dan satu model embedding. Sekian demonstrasi GarudaSearch Semantic dari kami berdua, mohon maaf jika ada kekurangan. Terima kasih, wassalamualaikum warahmatullahi wabarakatuh.

**`[SELESAI — SENYUM 2 DETIK LALU STOP REKAM]`**
