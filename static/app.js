/* ============================================================================
   app.js — Controller GarudaSearch Studio (Sports-Editorial & Semantic IR)
   - 3D Cursor Tilt pada Emblem Garuda Geometris + Live Vector Constellation
   - Tactical Similarity Radar interaksi hover kartu hasil
   - FLIP Live Rank-Reordering saat ganti metode
   - Bento Labs (Semantic Vector Toggle, BM25 Slider, Hybrid Q10 Shuffler)
   - Studio Kalkulator RRF Broadcast (proporsi bar BM25 vs Semantic)
   - Clickable 12-Query Evaluation Heatmap → Audit Qrels Top-5
   - Transport universal Flask fetch() & Streamlit Bidirectional Bridge
   ============================================================================ */
(function () {
  "use strict";

  const CALM = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const field = window.GarudaVectorField;
  const radar = window.GarudaRadar;

  const INSIGHTS = [
    "Hybrid RRF mencatat MRR@10 sempurna (1,000) di seluruh 12 query uji.",
    "1.177 berita dipecah jadi 1.885 potongan (200 kata, overlap 50) — 0 terpotong batas 512 token.",
    "Query kata kunci dikuasai BM25 (MAP@10 0,776); query parafrase dikuasai Semantic & Hybrid.",
    "Model intfloat/multilingual-e5-small memetakan kalimat ke vektor 384 dimensi di CPU.",
    "Hover kartu hasil pencarian untuk menyorot posisi dokumennya pada Radar Kemiripan!"
  ];

  let insightIdx = 0;
  let lastPointerClick = false;
  let navBusy = false;

  /* --------------------------------------------------------------------------
     1. TRANSPORT UNIVERSAL (Flask & Streamlit Embedded Bridge)
     -------------------------------------------------------------------------- */
  async function garudaFetch(url, expectJson = false) {
    if (window.__GARUDA_BRIDGE__ && typeof window.__GARUDA_BRIDGE__.fetch === "function") {
      return window.__GARUDA_BRIDGE__.fetch(url, expectJson);
    }
    const headers = expectJson ? { Accept: "application/json" } : { "X-Garuda-Fragment": "1" };
    const res = await fetch(url, { headers });
    if (!res.ok) throw new Error("HTTP " + res.status);
    return expectJson ? res.json() : res.text();
  }

  function isEmbedded() {
    return !!window.__GARUDA_BRIDGE__;
  }

  function scrollTopNow() {
    const sc = document.getElementById("garuda-mount");
    if (sc) sc.scrollTop = 0;
    else window.scrollTo({ top: 0, behavior: "instant" });
  }

  function escapeHtml(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    }[c]));
  }

  /* --------------------------------------------------------------------------
     2. FLIP LIVE RANK-REORDERING
     -------------------------------------------------------------------------- */
  function captureCards() {
    const cards = new Map();
    document.querySelectorAll(".res-card[data-doc]").forEach((el) => {
      cards.set(el.dataset.doc, {
        rect: el.getBoundingClientRect(),
        clone: el.cloneNode(true),
      });
    });
    return cards;
  }

  function playCardFlip(prevCards) {
    if (CALM || !prevCards || !prevCards.size) return;
    const currIds = new Set();
    let enterIdx = 0;

    document.querySelectorAll(".res-card[data-doc]").forEach((el) => {
      const id = el.dataset.doc;
      currIds.add(id);
      const old = prevCards.get(id);
      if (old) {
        const dy = old.rect.top - el.getBoundingClientRect().top;
        if (Math.abs(dy) > 2) {
          el.animate(
            [{ transform: `translateY(${dy}px)` }, { transform: "none" }],
            { duration: 480, easing: "cubic-bezier(0.22, 1, 0.36, 1)" }
          );
        }
      } else {
        el.animate(
          [{ opacity: 0, transform: "translateY(14px)" }, { opacity: 1, transform: "none" }],
          { duration: 300, delay: enterIdx * 35, easing: "cubic-bezier(0.22, 1, 0.36, 1)", fill: "both" }
        );
        enterIdx++;
      }
    });

    prevCards.forEach((old, id) => {
      if (currIds.has(id)) return;
      const g = old.clone;
      g.classList.add("ghost");
      g.setAttribute("aria-hidden", "true");
      g.style.left = old.rect.left + "px";
      g.style.top = old.rect.top + "px";
      g.style.width = old.rect.width + "px";
      document.body.appendChild(g);
      const anim = g.animate(
        [{ opacity: 0.7, transform: "scale(1)" }, { opacity: 0, transform: "scale(0.97)" }],
        { duration: 190, easing: "ease-out" }
      );
      anim.onfinish = () => g.remove();
    });
  }

  /* --------------------------------------------------------------------------
     3. NAVIGASI SPA & SUBMIT FORM
     -------------------------------------------------------------------------- */
  function updateActiveNav(path) {
    document.querySelectorAll(".nav-pills a").forEach((a) => {
      const key = a.dataset.nav;
      const active =
        (key === "cari" && (path === "/" || path === "")) ||
        (key === "arsitektur" && (path.startsWith("/arsitektur") || path.startsWith("/cara-kerja"))) ||
        (key === "benchmark" && (path.startsWith("/benchmark") || path.startsWith("/evaluasi")));
      a.classList.toggle("is-active", active);
      if (active) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
  }

  async function navigateTo(url, opts = {}) {
    if (navBusy) return;
    navBusy = true;
    const isSearchSwap = !!opts.isSearch;
    const prevCards = isSearchSwap ? captureCards() : null;

    try {
      const submitBtn = document.querySelector("#search-form button[type='submit']");
      if (isSearchSwap && submitBtn) {
        submitBtn.classList.add("is-loading");
        const lbl = submitBtn.querySelector(".btn-lbl");
        if (lbl) lbl.textContent = "Memindai…";
      }

      if (opts.burst && !CALM) {
        field.triggerBurst();
        const crest = document.getElementById("garuda-crest");
        if (crest) {
          crest.classList.remove("is-pulse");
          void crest.offsetWidth;
          crest.classList.add("is-pulse");
        }
      }

      const html = await garudaFetch(url, false);
      const parsed = new DOMParser().parseFromString(html, "text/html");
      const nextMain = parsed.querySelector("#page-main");
      const currMain = document.querySelector("#page-main");
      if (!nextMain || !currMain) {
        if (!isEmbedded()) window.location.href = url;
        return;
      }

      const wasLanding = document.querySelector("#page-main")?.dataset.hasQuery !== "1";

      const apply = () => {
        field.detach();
        radar.detach();
        currMain.replaceWith(nextMain);
        const u = new URL(url, window.location.origin);
        updateActiveNav(u.pathname);
        if (!isEmbedded() && !opts.fromPopState) {
          history.pushState({ url }, "", u.pathname + u.search + u.hash);
        }
        mountPage();
        if (isSearchSwap) {
          if (wasLanding || nextMain.dataset.method === "compare") {
            scrollTopNow();
          } else {
            playCardFlip(prevCards);
          }
        } else if (u.hash) {
          const target = document.querySelector(u.hash);
          if (target) target.scrollIntoView({ behavior: CALM ? "auto" : "smooth" });
          else scrollTopNow();
        } else {
          scrollTopNow();
        }
      };

      if (!isSearchSwap && !CALM && document.startViewTransition) {
        document.startViewTransition(apply);
      } else {
        apply();
      }
    } catch (err) {
      console.error("Navigasi gagal:", err);
      if (!isEmbedded()) window.location.href = url;
    } finally {
      navBusy = false;
    }
  }

  function submitSearchForm(form, burst) {
    const fd = new FormData(form);
    const params = new URLSearchParams();
    const q = (fd.get("q") || "").toString().trim();
    const method = (fd.get("method") || "semantic").toString();
    const topK = (fd.get("top_k") || "5").toString();
    if (q) params.set("q", q);
    if (method) params.set("method", method);
    if (topK) params.set("top_k", topK);
    navigateTo("/?" + params.toString(), { isSearch: true, burst: burst && !!q });
  }

  /* --------------------------------------------------------------------------
     4. MOUNT HALAMAN EKSPLORASI (HERO + RADAR + BENTO LABS)
     -------------------------------------------------------------------------- */
  function mountCorpusData() {
    const el = document.getElementById("corpus-json");
    if (el && !window.__GARUDA_CORPUS__) {
      try { window.__GARUDA_CORPUS__ = JSON.parse(el.textContent); } catch (e) {}
    }
    if (window.__GARUDA_CORPUS__) {
      field.setCorpus(window.__GARUDA_CORPUS__);
    } else if (!isEmbedded()) {
      garudaFetch("/api/corpus", true).then((list) => {
        window.__GARUDA_CORPUS__ = list;
        field.setCorpus(list);
      }).catch(() => {});
    }
  }

  function mountSearchPage() {
    const main = document.getElementById("page-main");
    const hasQuery = main && main.dataset.hasQuery === "1";
    const method = (main && main.dataset.method) || "semantic";

    // A. Hero Vector Field & 3D Tilt Garuda Emblem
    const vecCanvas = document.getElementById("vector-canvas");
    if (vecCanvas) {
      field.attach(vecCanvas);
    }

    const crest = document.getElementById("garuda-crest");
    const ticker = document.getElementById("hero-ticker");
    if (crest) {
      crest.addEventListener("click", () => {
        field.triggerBurst();
        if (!CALM) {
          crest.classList.remove("is-pulse");
          void crest.offsetWidth;
          crest.classList.add("is-pulse");
        }
        if (ticker) {
          ticker.classList.remove("is-hot");
          ticker.innerHTML = `<span class="tag-accent">Fakta IR</span> · ${escapeHtml(INSIGHTS[insightIdx % INSIGHTS.length])}`;
          insightIdx++;
        }
      });
    }

    // B. Results Similarity Radar Canvas
    const radarCanvas = document.getElementById("radar-canvas");
    const radarCaption = document.getElementById("radar-caption");
    if (radarCanvas) {
      const pts = Array.from(document.querySelectorAll(".res-card[data-doc]")).map((el) => ({
        id: el.dataset.doc,
        rank: parseInt(el.dataset.rank || "1", 10),
        score: parseFloat(el.dataset.score || "0"),
        title: el.dataset.title || el.dataset.doc,
      }));
      radar.attach(radarCanvas, pts, method);

      document.querySelectorAll(".res-card[data-doc]").forEach((card) => {
        card.addEventListener("pointerenter", () => {
          radar.highlight(card.dataset.doc);
          if (radarCaption) {
            radarCaption.innerHTML = `<strong style="color:#fbbf24">#${card.dataset.rank} [${card.dataset.doc}]</strong> — ${escapeHtml(card.dataset.title)}`;
          }
        });
        card.addEventListener("pointerleave", () => {
          radar.highlight(null);
          if (radarCaption) {
            radarCaption.textContent = "Arahkan kursor ke kartu berita untuk menyorot jaraknya terhadap titik Query (Q).";
          }
        });
      });
    }

    // C. Form Pencarian & Live Vector Highlight
    const form = document.getElementById("search-form");
    const input = document.getElementById("q-input");
    const clearBtn = document.getElementById("q-clear");

    if (input && clearBtn) {
      const syncClear = () => clearBtn.classList.toggle("is-visible", input.value.length > 0);
      syncClear();
      clearBtn.addEventListener("click", () => {
        input.value = "";
        syncClear();
        input.focus();
        if (!hasQuery) {
          field.matchQuery("");
          if (ticker) {
            ticker.classList.remove("is-hot");
            ticker.innerHTML = `<span class="tag-accent">Siap</span> · 1.177 berita Timnas Indonesia terindeks dalam ruang 384 dimensi`;
          }
        }
      });

      input.addEventListener("input", () => {
        syncClear();
        if (!hasQuery && ticker) {
          const res = field.matchQuery(input.value);
          if (!input.value.trim()) {
            ticker.classList.remove("is-hot");
            ticker.innerHTML = `<span class="tag-accent">Siap</span> · 1.177 berita Timnas Indonesia terindeks dalam ruang 384 dimensi`;
          } else if (res.total > 0) {
            ticker.classList.add("is-hot");
            const snip = res.sample ? res.sample.t.slice(0, 56) + (res.sample.t.length > 56 ? "…" : "") : "";
            ticker.innerHTML = `<span class="tag-accent">${res.total} judul cocok</span> · mis. “${escapeHtml(snip)}”`;
          } else {
            ticker.classList.remove("is-hot");
            ticker.innerHTML = `<span class="tag-accent">0 judul persis</span> · Semantic &amp; Hybrid tetap bisa mencari berdasarkan makna`;
          }
        }
      });
    }

    if (form) {
      form.addEventListener("submit", (e) => {
        e.preventDefault();
        submitSearchForm(form, !hasQuery);
      });

      form.querySelectorAll("input[type='radio']").forEach((radio) => {
        const pill = radio.closest(".seg-pill");
        if (pill) pill.addEventListener("pointerdown", () => { lastPointerClick = true; });
        radio.addEventListener("keydown", () => { lastPointerClick = false; });
        radio.addEventListener("change", () => {
          if (radio.name === "method" && main) {
            main.className = main.className.replace(/\bmethod-\w+\b/g, "").trim() + " method-" + radio.value;
            main.dataset.method = radio.value;
          }
          if (hasQuery && lastPointerClick) {
            submitSearchForm(form, false);
          }
        });
      });
    }

    // D. Cross-Column Compare Tracker
    const arena = document.querySelector(".arena-grid");
    if (arena) {
      let activeDoc = null;
      arena.addEventListener("click", (e) => {
        const btn = e.target.closest(".track-btn");
        if (!btn) return;
        const docId = btn.dataset.trackDoc;
        activeDoc = activeDoc === docId ? null : docId;
        arena.classList.toggle("has-track", !!activeDoc);
        arena.querySelectorAll(".cmp-card").forEach((c) => {
          const hit = activeDoc && c.dataset.doc === activeDoc;
          c.classList.toggle("is-tracked", !!hit);
          const b = c.querySelector(".track-btn");
          if (b) b.classList.toggle("is-active", !!hit);
        });
      });
    }

    mountBentoLabs();
  }

  /* --------------------------------------------------------------------------
     5. BENTO LABS INTERAKTIF (Landing)
     -------------------------------------------------------------------------- */
  function mountBentoLabs() {
    // Scroll-triggered IDF bars
    const bars = document.querySelectorAll("[data-grow]");
    if (bars.length) {
      if (CALM || !window.IntersectionObserver) {
        bars.forEach((b) => b.classList.add("is-grown"));
      } else {
        const io = new IntersectionObserver((entries) => {
          entries.forEach((en) => {
            if (en.isIntersecting) {
              en.target.classList.add("is-grown");
              io.unobserve(en.target);
            }
          });
        }, { threshold: 0.2 });
        bars.forEach((b) => io.observe(b));
      }
    }

    // Bento 1: Semantic Vector Space Toggle
    const vecLab = document.getElementById("bento-semantic");
    if (vecLab) {
      const arena = vecLab.querySelector(".vec-arena");
      const scoreEl = vecLab.querySelector(".vec-score");
      const subEl = vecLab.querySelector(".vec-sub");
      const noteEl = vecLab.querySelector(".vec-note");
      vecLab.querySelectorAll("[data-vec-mode]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const isLex = btn.dataset.vecMode === "lex";
          arena.classList.toggle("is-lex", isLex);
          scoreEl.textContent = isLex ? "Match: 0 kata" : "cos ≈ 0.854";
          if (subEl) subEl.textContent = isLex ? "BM25 / TF-IDF" : "E5 MaxP";
          noteEl.textContent = isLex
            ? "BM25/TF-IDF tidak menemukan kata 'mahasiswa' pada artikel D93 sehingga meleset dari Top-10."
            : "Vektor E5 (384D) menempatkan 'berstatus mahasiswa' dekat dengan 'kuliah di Georgetown University' → Rank #1.";
          vecLab.querySelectorAll("[data-vec-mode]").forEach((b) => {
            const on = b === btn;
            b.classList.toggle("btn-gold", on);
            b.classList.toggle("btn-outline", !on);
          });
        });
      });
    }

    // Bento 2: BM25 TF Saturation Slider
    const bmSlider = document.getElementById("bm25-slider");
    const bmReadout = document.getElementById("bm25-readout");
    const bmFill = document.getElementById("bm25-sat-fill");
    if (bmSlider && bmReadout && bmFill) {
      const updateBm = () => {
        const tf = parseInt(bmSlider.value, 10);
        const k1 = 1.2;
        const sat = (tf * (k1 + 1)) / (tf + k1);
        const pct = Math.round((sat / (k1 + 1)) * 100);
        bmFill.style.width = pct + "%";
        bmReadout.innerHTML = `tf = <strong>${tf}×</strong> → faktor saturasi BM25 = <strong>${sat.toFixed(2)}</strong> / ${(k1 + 1).toFixed(1)} (${pct}%)`;
      };
      bmSlider.addEventListener("input", updateBm);
      updateBm();
    }

    // Bento 3: Hybrid Q10 Live Rank Shuffler
    const shuf = document.getElementById("bento-hybrid");
    if (shuf) {
      const DATA = {
        bm25: [
          { id: "D5",   rel: true,  t: "Bolak-balik Persija-Timnas, Rizky Ridho Kelelahan", sub: "BM25 #1" },
          { id: "D987", rel: false, t: "Bawa-Bawa Persib, Media Vietnam Tuding AFC…", sub: "BM25 #2 · tidak relevan" },
          { id: "D601", rel: true,  t: "Taktik Pemain Timnas Atur Stamina Jadwal Padat", sub: "BM25 #3" },
          { id: "D554", rel: true,  t: "Cara Verdonk Atasi Perbedaan Waktu Jakarta–Lille", sub: "BM25 #9" },
        ],
        semantic: [
          { id: "D601", rel: true,  t: "Taktik Pemain Timnas Atur Stamina Jadwal Padat", sub: "Semantic #1" },
          { id: "D317", rel: false, t: "Daftar 23 Pemain Timnas di FIFA ASEAN Cup", sub: "Semantic #2 · tidak relevan" },
          { id: "D5",   rel: true,  t: "Bolak-balik Persija-Timnas, Rizky Ridho Kelelahan", sub: "Semantic #4" },
          { id: "D554", rel: true,  t: "Cara Verdonk Atasi Perbedaan Waktu Jakarta–Lille", sub: "Semantic #10" },
        ],
        hybrid: [
          { id: "D601", rel: true,  t: "Taktik Pemain Timnas Atur Stamina Jadwal Padat", sub: "BM25 #3 + Sem #1 → #1" },
          { id: "D5",   rel: true,  t: "Bolak-balik Persija-Timnas, Rizky Ridho Kelelahan", sub: "BM25 #1 + Sem #4 → #2" },
          { id: "D554", rel: true,  t: "Cara Verdonk Atasi Perbedaan Waktu Jakarta–Lille", sub: "BM25 #9 + Sem #10 → #3!" },
          { id: "D317", rel: false, t: "Daftar 23 Pemain Timnas di FIFA ASEAN Cup", sub: "Hanya di Semantic #2" },
        ],
      };
      const listEl = shuf.querySelector(".shuf-list");
      const render = (mode) => {
        const prev = new Map();
        listEl.querySelectorAll("[data-sid]").forEach((el) => prev.set(el.dataset.sid, el.getBoundingClientRect()));
        shuf.className = shuf.className.replace(/\bmethod-\w+\b/g, "").trim() + " method-" + mode;
        listEl.innerHTML = DATA[mode].map((it, idx) => `
          <div class="shuf-item ${it.rel ? "is-rel" : ""}" data-sid="${it.id}">
            <span class="rank-chip">#${idx + 1}</span>
            <div style="flex:1;min-width:0">
              <div style="font-weight:700;color:var(--slate-900)">${it.t}</div>
              <div class="mono" style="font-size:0.72rem;color:var(--slate-500)">${it.id} · ${it.sub} ${it.rel ? "✓" : ""}</div>
            </div>
          </div>`).join("");
        if (!CALM) {
          listEl.querySelectorAll("[data-sid]").forEach((el) => {
            const old = prev.get(el.dataset.sid);
            if (!old) return;
            const dy = old.top - el.getBoundingClientRect().top;
            if (Math.abs(dy) > 2) {
              el.animate([{ transform: `translateY(${dy}px)` }, { transform: "none" }],
                { duration: 400, easing: "cubic-bezier(0.22, 1, 0.36, 1)" });
            }
          });
        }
        shuf.querySelectorAll("[data-shuf-mode]").forEach((b) => {
          const on = b.dataset.shufMode === mode;
          b.classList.toggle("btn-dark", on);
          b.classList.toggle("btn-outline", !on);
        });
      };
      shuf.querySelectorAll("[data-shuf-mode]").forEach((b) =>
        b.addEventListener("click", () => render(b.dataset.shufMode))
      );
      render("hybrid");
    }
  }

  /* --------------------------------------------------------------------------
     6. STUDIO KALKULATOR RRF (Halaman ARSITEKTUR & RRF)
     -------------------------------------------------------------------------- */
  function mountRrfStudio() {
    const form = document.getElementById("rrf-form");
    const out = document.getElementById("rrf-output");
    if (!form || !out) return;

    const run = async (q) => {
      if (!q.trim()) return;
      out.innerHTML = `<p style="color:#94a3b8">Menghitung kontribusi BM25 &amp; Semantic (k=60)…</p>`;
      try {
        const data = await garudaFetch("/api/rrf?q=" + encodeURIComponent(q) + "&top_k=6", true);
        if (!data.results || !data.results.length) {
          out.innerHTML = `<p style="color:#fbbf24">Tidak ada kandidat yang ditemukan untuk query ini.</p>`;
          return;
        }
        out.innerHTML = data.results.map((r) => {
          const tot = Math.max(r.score, 0.00001);
          const pctB = Math.round((r.bm25_contrib / tot) * 100);
          const pctS = 100 - pctB;
          const bTag = r.bm25_rank
            ? `<span class="rrf-badge rb-bm25">BM25 #${r.bm25_rank} · 1/${60 + r.bm25_rank} = ${r.bm25_contrib.toFixed(4)}</span>`
            : `<span class="rrf-badge" style="background:rgba(255,255,255,.07);color:#94a3b8">BM25 > 100 (0)</span>`;
          const sTag = r.semantic_rank
            ? `<span class="rrf-badge rb-sem">Semantic #${r.semantic_rank} · 1/${60 + r.semantic_rank} = ${r.semantic_contrib.toFixed(4)}</span>`
            : `<span class="rrf-badge" style="background:rgba(255,255,255,.07);color:#94a3b8">Semantic > 100 (0)</span>`;
          return `
            <div class="rrf-row">
              <div class="rrf-top">
                <a href="${r.url}" target="_blank" rel="noopener" style="font-weight:700;color:#fff;text-decoration:none">
                  <span class="mono" style="color:#fbbf24">#${r.rank}</span> [${r.doc_id}] ${escapeHtml(r.title)}
                </a>
                <span class="rrf-badge rb-tot">RRF ${r.score.toFixed(5)}</span>
              </div>
              <div class="rrf-bar-split" title="Proporsi kontribusi BM25 (${pctB}%) vs Semantic (${pctS}%)">
                <div class="rrf-seg-bm25" style="width:${pctB}%"></div>
                <div class="rrf-seg-sem" style="width:${pctS}%"></div>
              </div>
              <div class="rrf-formula">${bTag} <span style="color:#94a3b8">+</span> ${sTag}</div>
            </div>`;
        }).join("");
      } catch (err) {
        out.innerHTML = `<p style="color:#f87171">Gagal memuat simulasi RRF.</p>`;
      }
    };

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      run(form.querySelector("input[name='q']").value);
    });
    form.querySelectorAll("[data-rrf-sample]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const q = btn.dataset.rrfSample;
        form.querySelector("input[name='q']").value = q;
        run(q);
      });
    });
  }

  /* --------------------------------------------------------------------------
     7. BENCHMARK DASHBOARD + CLICKABLE 12-QUERY HEATMAP (Halaman BENCHMARK)
     -------------------------------------------------------------------------- */
  function mountBenchmark() {
    const rawEl = document.getElementById("eval-data-json");
    if (!rawEl) return;
    let payload;
    try { payload = JSON.parse(rawEl.textContent); } catch (e) { return; }

    const ORDER = ["hybrid", "semantic", "bm25", "tfidf"];
    const LABELS = {
      hybrid: "Hybrid (RRF)",
      semantic: "Semantic (E5)",
      bm25: "Okapi BM25",
      tfidf: "TF-IDF (VSM)",
    };

    let state = { metric: "MAP", tipe: "semua", k: "10" };
    const barsEl = document.getElementById("eval-bars");
    const titleEl = document.getElementById("eval-bars-title");

    const renderBars = () => {
      const col = `${state.metric}@${state.k}`;
      const rows = payload.per_query.filter((r) => state.tipe === "semua" || r.tipe === state.tipe);
      const avgs = {};
      ORDER.forEach((m) => {
        const sub = rows.filter((r) => r.method === m);
        avgs[m] = sub.length ? sub.reduce((s, x) => s + x[col], 0) / sub.length : 0;
      });
      const best = Math.max(...Object.values(avgs));
      const scope = state.tipe === "semua" ? "Semua 12 Query"
        : (state.tipe === "kata kunci" ? "Query Kata Kunci (Q1–Q6)" : "Query Parafrase (Q7–Q12)");
      if (titleEl) titleEl.textContent = `${col} Rata-Rata · ${scope}`;

      barsEl.innerHTML = ORDER.map((m) => {
        const v = avgs[m];
        const pct = Math.round(v * 100);
        const top = Math.abs(v - best) < 1e-6;
        return `
          <div class="eval-bar-row method-${m}">
            <div style="font-weight:700;color:var(--slate-900)">${LABELS[m]}${top ? ' <span style="color:var(--crimson)">★</span>' : ""}</div>
            <div class="eval-track"><div class="eval-fill" style="--w:${pct}%"></div></div>
            <div class="mono" style="font-weight:700;text-align:right;color:var(--m-deep)">${v.toFixed(3)}</div>
          </div>`;
      }).join("");
    };

    document.querySelectorAll("[data-eval-key]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state[btn.dataset.evalKey] = btn.dataset.evalVal;
        document.querySelectorAll(`[data-eval-key='${btn.dataset.evalKey}']`).forEach((b) => {
          const on = b.dataset.evalVal === btn.dataset.evalVal;
          b.classList.toggle("btn-dark", on);
          b.classList.toggle("btn-outline", !on);
        });
        renderBars();
      });
    });
    renderBars();

    // Clickable Heatmap → Audit Qrels Panel
    const auditCrit = document.getElementById("audit-criteria");
    const auditGrid = document.getElementById("audit-grid");
    const hmRows = document.querySelectorAll(".hm-row[data-qid]");

    const renderAudit = (qid) => {
      const qInfo = payload.queries.find((q) => q.query_id === qid);
      if (!qInfo || !auditGrid) return;
      const qAudit = payload.audit[qid] || {};
      hmRows.forEach((tr) => tr.classList.toggle("is-selected", tr.dataset.qid === qid));

      auditCrit.innerHTML = `
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px">
          <div>
            <span class="doc-id-pill" style="background:var(--crimson);color:#fff">${qInfo.query_id}</span>
            <span class="doc-id-pill">${qInfo.tipe}</span>
            <strong style="margin-left:6px">“${escapeHtml(qInfo.query)}”</strong>
          </div>
          <a class="btn btn-outline btn-sm" href="/?q=${encodeURIComponent(qInfo.query)}&method=compare&top_k=5">Uji langsung di Bandingkan →</a>
        </div>
        <p style="margin-top:8px;font-size:0.86rem;color:var(--slate-500)">
          <strong>Kriteria relevansi:</strong> ${escapeHtml(qInfo.kriteria)} · <strong>Relevan di pool:</strong> ${qAudit.n_relevan || 0} dokumen.
        </p>`;

      auditGrid.innerHTML = ["hybrid", "semantic", "bm25", "tfidf"].map((m) => {
        const items = (qAudit.methods && qAudit.methods[m]) || [];
        const hits = items.filter((x) => x.relevan === 1).length;
        const rowsHtml = items.map((x) => `
          <div class="audit-item">
            <span class="rel-badge ${x.relevan ? "rel-1" : "rel-0"}">${x.relevan ? "✓" : "–"}</span>
            <div style="flex:1;min-width:0">
              <a href="${x.url}" target="_blank" rel="noopener" style="font-weight:700;text-decoration:none;color:var(--slate-900)">
                <span class="mono" style="color:var(--slate-500)">#${x.rank} ${x.doc_id}</span> ${escapeHtml(x.title)}
              </a>
              ${x.alasan ? `<div style="font-size:0.76rem;color:var(--slate-500)">${escapeHtml(x.alasan)}</div>` : ""}
            </div>
          </div>`).join("");
        return `
          <div class="audit-card method-${m}">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
              <strong style="color:var(--m-deep)">${LABELS[m]}</strong>
              <span class="mono" style="font-size:0.78rem;font-weight:700;color:var(--slate-500)">${hits}/${items.length} relevan</span>
            </div>
            ${rowsHtml}
          </div>`;
      }).join("");
    };

    hmRows.forEach((tr) => {
      tr.addEventListener("click", (e) => {
        if (e.target.closest("a")) return;
        renderAudit(tr.dataset.qid);
      });
    });
    if (hmRows.length) renderAudit("Q7");
  }

  function mountPage() {
    mountCorpusData();
    mountSearchPage();
    mountRrfStudio();
    mountBenchmark();
  }

  /* --------------------------------------------------------------------------
     8. GLOBAL EVENTS (3D Tilt Crest, Pointer Constellation, SPA Links)
     -------------------------------------------------------------------------- */
  document.addEventListener("pointermove", (e) => {
    if (CALM) return;
    field.setPointer(e.clientX, e.clientY);
    const crest = document.getElementById("garuda-crest");
    if (crest) {
      const r = crest.getBoundingClientRect();
      const dx = (e.clientX - (r.left + r.width / 2)) / 240;
      const dy = (e.clientY - (r.top + r.height / 2)) / 240;
      const rx = Math.max(-10, Math.min(10, -dy * 10));
      const ry = Math.max(-12, Math.min(12, dx * 12));
      crest.style.transform = `rotateX(${rx.toFixed(1)}deg) rotateY(${ry.toFixed(1)}deg)`;
    }
  }, { passive: true });

  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a) return;
    if (a.target === "_blank" || a.hasAttribute("download") || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const href = a.getAttribute("href");
    if (!href || href.startsWith("#") || href.startsWith("http://") || href.startsWith("https://") || href.startsWith("mailto:")) return;
    e.preventDefault();
    navigateTo(href, { isSearch: href.startsWith("/?"), burst: false });
  });

  window.addEventListener("popstate", () => {
    if (!isEmbedded()) {
      navigateTo(window.location.pathname + window.location.search, { fromPopState: true });
    }
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountPage);
  } else {
    mountPage();
  }

  window.GarudaApp = { mountPage, navigateTo };
})();
