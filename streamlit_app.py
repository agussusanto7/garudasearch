"""
=============================================================================
 Entry Point Streamlit Cloud — GarudaSearch Semantic (Tugas 3 IR)
=============================================================================
 Membungkus aplikasi web Flask (app.py) ke dalam satu Streamlit Bidirectional
 Component fullscreen tanpa merusak animasi kanvas, maskot Garuda SVG, FLIP,
 maupun mode lokal (`python app.py` / `run_app.bat`).

 Menjalankan lokal:
     streamlit run streamlit_app.py

 Deploy online (Streamlit Community Cloud):
     Main file path → streamlit_app.py
=============================================================================
"""

import os
import re
import sys
import torch
import streamlit as st
import streamlit.components.v1 as components

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Optimasi hemat memori & CPU untuk Streamlit Community Cloud (limit ~1 GB RAM)
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
try:
    torch.set_num_threads(min(2, os.cpu_count() or 1))
except Exception:
    pass

st.set_page_config(
    page_title="GarudaSearch Semantic — Pencarian Berita Timnas Indonesia",
    page_icon="🦅",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Sembunyikan chrome bawaan Streamlit & buat iframe komponen mengisi 100% viewport
st.markdown(
    """
    <style>
      #MainMenu, header[data-testid="stHeader"], footer,
      div[data-testid="stToolbar"], div[data-testid="stDecoration"],
      div[data-testid="stStatusWidget"] {
        display: none !important;
      }
      html, body, .stApp, section.main, div[data-testid="stAppViewContainer"],
      div.block-container {
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        background: #f8fafc !important;
      }
      iframe[title*="garudasearch"],
      div[data-testid="stCustomComponentV1"] iframe {
        position: fixed !important;
        inset: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        border: 0 !important;
        z-index: 99999 !important;
        display: block !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

COMPONENT_DIR = os.path.join(BASE_DIR, "streamlit_component")
_garuda_component = components.declare_component("garudasearch", path=COMPONENT_DIR)


@st.cache_resource(show_spinner="Memuat GarudaSearch Semantic (1.177 berita & model E5)...")
def load_flask_runtime():
    """Muat SearchEngine & Flask app 1 kali saja di memori (shared lintas user)."""
    import app as flask_module
    from src.search_engine import SearchEngine

    engine = SearchEngine()
    flask_module.set_engine(engine)
    flask_module.load_idf_samples()
    flask_module.load_eval_bundle()
    return flask_module.app


@st.cache_data
def load_static_assets() -> dict:
    """Baca CSS & JS statis sekali lalu kirim inline ke komponen agar bebas 404/CORS."""
    def _read(rel_path: str) -> str:
        with open(os.path.join(BASE_DIR, rel_path), "r", encoding="utf-8") as f:
            return f.read()

    return {
        "css": _read(os.path.join("static", "style.css")),
        "korpus_js": _read(os.path.join("static", "korpus.js")),
        "app_js": _read(os.path.join("static", "app.js")),
    }


def extract_body_html(full_html: str) -> str:
    """Ambil isi di dalam <body>...</body> untuk di-mount ke iframe komponen."""
    m = re.search(r"<body[^>]*>([\s\S]*?)</body>", full_html, flags=re.IGNORECASE)
    return m.group(1) if m else full_html


@st.cache_data
def render_boot_html(_flask_app) -> str:
    """Render halaman awal '/' sekali (termasuk corpus JSON 1.177 berita)."""
    with _flask_app.test_client() as client:
        resp = client.get("/", headers={"X-Garuda-Embedded": "1"})
        return extract_body_html(resp.get_data(as_text=True))


def handle_rpc(flask_app, req: dict) -> dict:
    """Jalankan route Flask in-process untuk permintaan navigasi / pencarian / API."""
    req_id = int(req.get("req_id", 0))
    url = str(req.get("url", "/"))
    expect_json = bool(req.get("expect_json", False))

    # Hindari eksekusi ulang jika Streamlit rerun membawa req_id yang sama
    cached = st.session_state.get("_last_rpc")
    if cached and cached.get("req_id") == req_id:
        return cached

    # Pastikan hanya route lokal internal yang bisa dipanggil
    if not url.startswith("/"):
        url = "/"

    headers = {"X-Garuda-Embedded": "1"}
    if not expect_json:
        headers["X-Garuda-Fragment"] = "1"

    with flask_app.test_client() as client:
        resp = client.get(url, headers=headers)
        body = resp.get_data(as_text=True)
        status = int(resp.status_code)

    result = {
        "req_id": req_id,
        "status": status,
        "expect_json": expect_json,
        "body": body,
    }
    st.session_state["_last_rpc"] = result
    return result


def main():
    flask_app = load_flask_runtime()
    assets = load_static_assets()
    boot_html = render_boot_html(flask_app)

    # Ambil event RPC sebelumnya (jika ada) dari session state
    pending_rpc = st.session_state.get("_rpc_response")

    event = _garuda_component(
        boot_html=boot_html,
        css_text=assets["css"],
        korpus_js=assets["korpus_js"],
        app_js=assets["app_js"],
        rpc=pending_rpc,
        key="garudasearch_ui",
        default=None,
    )

    if isinstance(event, dict) and event.get("req_id"):
        req_id = int(event["req_id"])
        last_sent = pending_rpc.get("req_id") if isinstance(pending_rpc, dict) else 0
        if req_id != last_sent:
            st.session_state["_rpc_response"] = handle_rpc(flask_app, event)
            st.rerun()


if __name__ == "__main__":
    main()
