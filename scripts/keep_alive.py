"""
=============================================================================
 Keep-Alive Monitor — GarudaSearch Semantic (Streamlit Community Cloud)
=============================================================================
 Membuka aplikasi Streamlit menggunakan Chromium headless (Playwright) agar
 koneksi WebSocket Streamlit benar-benar aktif, serta otomatis membangunkan
 aplikasi bila halaman sleep ("Yes, get this app back up!") sedang tampil.

 Dipanggil otomatis setiap 12 jam oleh .github/workflows/keep_alive.yml.
 Dapat juga dijalankan manual:
     python scripts/keep_alive.py https://garudasearch.streamlit.app
=============================================================================
"""

import os
import sys
import time


def wake_and_ping(url: str, timeout_ms: int = 90000) -> int:
    from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout

    t0 = time.perf_counter()
    print(f"[keep-alive] Membuka: {url}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        try:
            resp = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            status = resp.status if resp else 0
            print(f"[keep-alive] HTTP status awal: {status}")

            # Tunggu sebentar agar shell Streamlit merender status (aktif atau tidur)
            page.wait_for_timeout(6000)

            # Jika muncul tombol bangun Streamlit Cloud, klik otomatis
            wake_btn = page.get_by_role("button", name="Yes, get this app back up!")
            if wake_btn.count() > 0 and wake_btn.first.is_visible():
                print("[keep-alive] Aplikasi sedang tidur — mengklik tombol bangunkan...")
                wake_btn.first.click()
                page.wait_for_timeout(15000)

            # Tunggu komponen GarudaSearch (atau root Streamlit) benar-benar hidup
            try:
                page.wait_for_selector(
                    'iframe[title*="garudasearch"], div[data-testid="stAppViewContainer"]',
                    timeout=60000,
                )
                print("[keep-alive] Komponen aplikasi terdeteksi aktif.")
            except PwTimeout:
                print("[keep-alive] Peringatan: selector utama belum muncul dalam 60 detik (mungkin masih cold-boot).")

            # Biarkan WebSocket aktif beberapa detik agar heartbeat tercatat
            page.wait_for_timeout(5000)
            elapsed = time.perf_counter() - t0
            print(f"[keep-alive] Selesai dalam {elapsed:.1f} detik.")
            return 0
        finally:
            context.close()
            browser.close()


def main() -> int:
    url = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("STREAMLIT_APP_URL", "")).strip()
    if not url or "GANTI-DENGAN-URL" in url:
        print("[keep-alive] STREAMLIT_APP_URL belum diisi — dilewati tanpa error.")
        print("Atur variabel repo GitHub: Settings -> Secrets and variables -> Actions -> Variables -> STREAMLIT_APP_URL")
        return 0
    return wake_and_ping(url)


if __name__ == "__main__":
    raise SystemExit(main())
