"""
=============================================================================
 Prototipe Web — GarudaSearch Semantic (Tugas 3 Temu Kembali Informasi)
=============================================================================
 Mendukung 2 mode jalan dengan satu codebase yang sama:
   1. Lokal Flask      : python app.py  →  http://127.0.0.1:5000
   2. Streamlit Cloud  : streamlit run streamlit_app.py (in-process bridge)

 Halaman:
   - /            : CARI (Landing + Maskot Garuda + 4 Mini-Lesson + Hasil / Bandingkan)
   - /cara-kerja  : CARA KERJA (Pipeline 6 langkah + Kalkulator RRF interaktif)
   - /evaluasi    : EVALUASI (Dashboard metrik + Audit per-query Q1–Q12)

 Endpoint JSON:
   - /api/search?q=...&method=semantic&top_k=5
   - /api/rrf?q=...&top_k=6
   - /api/corpus
=============================================================================
"""

import os
import sys
import re
import json
import math
import time
import pandas as pd
from flask import Flask, render_template, request, jsonify
from markupsafe import escape, Markup

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.search_engine import SearchEngine, METHODS
from src.evaluation import (
    TEST_QUERIES, SUMMARY_PATH, PER_QUERY_PATH, QRELS_PATH, RUNS_PATH
)
from src.preprocessing import STOPWORDS, preprocess_text

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)

_engine = None
_eval_cache = None
_idf_cache = None

SCORE_LABEL = {
    "semantic": "Cosine",
    "hybrid": "RRF",
    "bm25": "BM25",
    "tfidf": "Cosine",
}

UI_METHODS = [
    ("semantic", "Semantic"),
    ("hybrid", "Hybrid (RRF)"),
    ("bm25", "BM25"),
    ("tfidf", "TF-IDF"),
    ("compare", "Bandingkan"),
]

METHOD_DISPLAY = {
    "semantic": "Semantic Search (E5)",
    "hybrid": "Hybrid Search (RRF)",
    "bm25": "Okapi BM25",
    "tfidf": "TF-IDF (VSM)",
    "compare": "Bandingkan 4 Metode",
}

COMPARE_ORDER = ["tfidf", "bm25", "semantic", "hybrid"]
COMPARE_LABELS = {
    "tfidf": "TF-IDF + Cosine",
    "bm25": "Okapi BM25",
    "semantic": "Semantic (E5)",
    "hybrid": "Hybrid (RRF)",
}


def get_engine() -> SearchEngine:
    global _engine
    if _engine is None:
        _engine = SearchEngine()
    return _engine


def set_engine(eng: SearchEngine):
    """Dipakai oleh streamlit_app.py untuk menyuntikkan SearchEngine dari @st.cache_resource."""
    global _engine
    _engine = eng


def highlight(text: str, query: str) -> Markup:
    """Escape HTML lalu tandai kata query non-stopword (aman dari XSS)."""
    safe = str(escape(text))
    words = [re.escape(w) for w in query.lower().split() if len(w) > 2 and w not in STOPWORDS]
    if words:
        safe = re.sub(
            r"\b(" + "|".join(words) + r")\b",
            r"<mark>\1</mark>",
            safe,
            flags=re.IGNORECASE,
        )
    return Markup(safe)


def is_fragment_req() -> bool:
    return request.headers.get("X-Garuda-Fragment") == "1"


def is_embedded_req() -> bool:
    return request.headers.get("X-Garuda-Embedded") == "1"


def load_idf_samples() -> list:
    """Hitung contoh IDF nyata dari inverted_index.json untuk Mini-Lesson TF-IDF."""
    global _idf_cache
    if _idf_cache is not None:
        return _idf_cache
    idx_data = get_engine().index_data
    N = idx_data["doc_count"]
    idx = idx_data["index"]
    sample_terms = ["indonesia", "thailand", "penalti", "audero", "lelah", "mahasiswa", "skripsi"]
    rows = []
    for t in sample_terms:
        if t in idx:
            df = idx[t]["df"]
            idf = math.log10(N / df)
            rows.append({"term": t, "df": df, "idf": idf})
    max_idf = max((r["idf"] for r in rows), default=1.0) or 1.0
    for r in rows:
        r["pct"] = max(4, round((r["idf"] / max_idf) * 100))
    _idf_cache = rows
    return _idf_cache


def load_eval_bundle() -> dict:
    """Muat & siapkan seluruh data evaluasi nyata dari folder evaluation/ (sekali saja)."""
    global _eval_cache
    if _eval_cache is not None:
        return _eval_cache

    df_docs = get_engine().df
    summary_df = pd.read_csv(SUMMARY_PATH, encoding="utf-8-sig")
    pq_df = pd.read_csv(PER_QUERY_PATH, encoding="utf-8-sig")
    qrels_df = pd.read_csv(QRELS_PATH, encoding="utf-8-sig")
    runs_df = pd.read_csv(RUNS_PATH, encoding="utf-8-sig")

    lat_map = runs_df.groupby("method")["latency_ms"].mean().to_dict()
    label_map = {
        "hybrid": "Hybrid (RRF)",
        "semantic": "Semantic (E5)",
        "bm25": "Okapi BM25",
        "tfidf": "TF-IDF (VSM)",
    }

    # Urutkan ringkasan dari MAP@10 tertinggi
    summary_rows = []
    for m in ["hybrid", "semantic", "bm25", "tfidf"]:
        sub = summary_df[summary_df["method"] == m]
        if sub.empty:
            continue
        r = sub.iloc[0].to_dict()
        r["label"] = label_map[m]
        r["latency_ms"] = float(lat_map.get(m, 0.0))
        summary_rows.append(r)

    # Map penilaian manual (qid, doc_id) -> (relevan, alasan)
    qrel_lookup = {}
    for row in qrels_df.itertuples(index=False):
        qrel_lookup[(str(row.query_id), str(row.doc_id))] = (
            int(row.relevan),
            "" if pd.isna(row.alasan) else str(row.alasan),
        )

    rel_counts = (
        qrels_df[qrels_df["relevan"].astype(int) == 1]
        .groupby("query_id")
        .size()
        .to_dict()
    )

    audit = {}
    query_table = []
    for q in TEST_QUERIES:
        qid = q["query_id"]
        methods_top5 = {}
        dots = {}
        map10 = {}
        for m in ["bm25", "tfidf", "semantic", "hybrid"]:
            sub_runs = (
                runs_df[(runs_df["query_id"] == qid) & (runs_df["method"] == m)]
                .sort_values("rank")
                .head(5)
            )
            items = []
            dot_arr = []
            for rr in sub_runs.itertuples(index=False):
                did = str(rr.doc_id)
                rel, alasan = qrel_lookup.get((qid, did), (0, ""))
                title = str(df_docs.at[did, "title"]) if did in df_docs.index else did
                url = str(df_docs.at[did, "url"]) if did in df_docs.index else "#"
                items.append({
                    "rank": int(rr.rank),
                    "doc_id": did,
                    "title": title,
                    "url": url,
                    "relevan": rel,
                    "alasan": alasan,
                })
                dot_arr.append(rel)
            methods_top5[m] = items
            dots[m] = dot_arr
            pq_sub = pq_df[(pq_df["query_id"] == qid) & (pq_df["method"] == m)]
            map10[m] = float(pq_sub.iloc[0]["MAP@10"]) if not pq_sub.empty else 0.0

        n_rel = int(rel_counts.get(qid, 0))
        audit[qid] = {"n_relevan": n_rel, "methods": methods_top5}
        query_table.append({
            "query_id": qid,
            "query": q["query"],
            "tipe": q["tipe"],
            "n_relevan": n_rel,
            "dots": dots,
            "map10": map10,
        })

    payload = {
        "queries": TEST_QUERIES,
        "per_query": pq_df.to_dict("records"),
        "audit": audit,
    }

    _eval_cache = {
        "summary_rows": summary_rows,
        "query_table": query_table,
        "eval_payload_json": json.dumps(payload, ensure_ascii=False),
    }
    return _eval_cache


def run_single_search(query: str, method: str, top_k: int, explain: bool = True) -> tuple:
    t0 = time.perf_counter()
    results = get_engine().search(query, method=method, top_k=top_k, explain=explain)
    ms = (time.perf_counter() - t0) * 1000.0
    if explain:
        for r in results:
            r["snippet_html"] = highlight(r["snippet"], query)
    return results, ms


@app.route("/")
def page_cari():
    query = request.args.get("q", "").strip()
    method = request.args.get("method", "semantic").lower()
    # Kompatibilitas URL lama (?compare=1)
    if request.args.get("compare") == "1":
        method = "compare"
    valid_methods = set(METHODS.keys()) | {"compare"}
    if method not in valid_methods:
        method = "semantic"

    try:
        top_k = max(1, min(int(request.args.get("top_k", 5)), 50))
    except ValueError:
        top_k = 5

    fragment = is_fragment_req()
    embedded = is_embedded_req()
    corpus_json = None
    if not fragment:
        corpus_json = json.dumps(get_engine().get_corpus_index(), ensure_ascii=False)

    ctx = {
        "active_page": "cari",
        "page_title": f"{query} — GarudaSearch Semantic" if query else "GarudaSearch Semantic — Pencarian Berita Timnas Indonesia",
        "is_fragment": fragment,
        "is_embedded": embedded,
        "footer_wave_top": "#ffffff",
        "corpus_json": corpus_json,
        "query": query,
        "method": method,
        "method_label": METHOD_DISPLAY[method],
        "top_k": top_k,
        "ui_methods": UI_METHODS,
        "score_label": SCORE_LABEL,
        "test_queries": TEST_QUERIES,
        "idf_samples": load_idf_samples() if not query else [],
        "eval_preview": load_eval_bundle()["summary_rows"] if not query else [],
        "results": [],
        "elapsed_ms": 0.0,
        "is_zero": False,
        "highlighted_count": 0,
        "compare_order": COMPARE_ORDER,
        "compare_labels": COMPARE_LABELS,
        "compare_results": {},
        "compare_timings": {},
        "doc_occurrences": {},
        "query_tokens": preprocess_text(query).split() if query else [],
    }

    if query and method == "compare":
        t_all = time.perf_counter()
        occ = {}
        cmp_k = min(top_k, 10)
        for m in COMPARE_ORDER:
            res, ms = run_single_search(query, m, cmp_k, explain=False)
            ctx["compare_results"][m] = res
            ctx["compare_timings"][m] = ms
            for item in res:
                occ[item["doc_id"]] = occ.get(item["doc_id"], 0) + 1
        ctx["elapsed_ms"] = (time.perf_counter() - t_all) * 1000.0
        ctx["doc_occurrences"] = occ
        ctx["highlighted_count"] = len(occ)
        ctx["is_zero"] = len(occ) == 0
    elif query:
        res, ms = run_single_search(query, method, top_k, explain=True)
        ctx["results"] = res
        ctx["elapsed_ms"] = ms
        ctx["highlighted_count"] = len(res)
        ctx["is_zero"] = len(res) == 0

    return render_template("cari.html", **ctx)


@app.route("/arsitektur")
@app.route("/cara-kerja")
def page_cara_kerja():
    rrf_query = request.args.get("q", "").strip() or "Emil Audero penalti final"
    rrf_initial = get_engine().explain_rrf(rrf_query, top_k=6)
    fragment = is_fragment_req()
    return render_template(
        "cara_kerja.html",
        active_page="cara_kerja",
        page_title="Arsitektur & Simulasi RRF — GarudaSearch",
        is_fragment=fragment,
        is_embedded=is_embedded_req(),
        corpus_json=None,
        rrf_query=rrf_query,
        rrf_initial=rrf_initial,
    )


@app.route("/benchmark")
@app.route("/evaluasi")
def page_evaluasi():
    bundle = load_eval_bundle()
    fragment = is_fragment_req()
    return render_template(
        "evaluasi.html",
        active_page="evaluasi",
        page_title="Benchmark 12 Query — GarudaSearch",
        is_fragment=fragment,
        is_embedded=is_embedded_req(),
        corpus_json=None,
        eval_queries=TEST_QUERIES,
        **bundle,
    )


@app.route("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    method = request.args.get("method", "semantic").lower()
    if not query:
        return jsonify({"status": "error", "message": "Parameter 'q' wajib diisi"}), 400
    if method not in METHODS:
        return jsonify({"status": "error", "message": f"method harus salah satu dari {list(METHODS)}"}), 400
    try:
        top_k = max(1, min(int(request.args.get("top_k", 5)), 50))
    except ValueError:
        top_k = 5
    results = get_engine().search(query, method=method, top_k=top_k)
    return jsonify({
        "status": "success",
        "query": query,
        "method": method,
        "total": len(results),
        "results": results,
    })


@app.route("/api/rrf")
def api_rrf():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"status": "error", "message": "Parameter 'q' wajib diisi"}), 400
    try:
        top_k = max(1, min(int(request.args.get("top_k", 6)), 20))
    except ValueError:
        top_k = 6
    results = get_engine().explain_rrf(query, top_k=top_k)
    return jsonify({"status": "success", "query": query, "k": 60, "results": results})


@app.route("/api/corpus")
def api_corpus():
    return jsonify(get_engine().get_corpus_index())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("Menjalankan GarudaSearch Semantic (Tugas 3)...")
    get_engine()
    app.run(host="127.0.0.1", port=5000, debug=False)
