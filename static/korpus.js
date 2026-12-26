/* ============================================================================
   korpus.js — Garuda Vector Field & Tactical Similarity Radar (HTML5 2D Canvas)
   Dua mode visualisasi orisinal 60 FPS:
     1. VectorFieldCanvas (#vector-canvas di Hero):
        Jaringan konstelasi vektor 384D dari korpus 1.177 berita Timnas.
        - Idle: node artikel mengambang lembut dengan garis koneksi taktis.
        - Pointer: magnetisasi lembut & garis radar mengikuti kursor.
        - Mengetik query: memindai 1.177 judul live; node yang cocok menyala
          Merah-Emas dan menembakkan sinar vektor ke pusat emblem Garuda!
     2. SimilarityRadar (#radar-canvas di sidebar Hasil Pencarian):
        Memetakan Query di titik pusat dan dokumen hasil Top-K di cincin radar
        berdasarkan skornya. Hover kartu hasil → menyorot sinar & denyut radar!
   ============================================================================ */
(function () {
  "use strict";

  const METHOD_HEX = {
    bm25:     "#2563eb",
    tfidf:    "#ea580c",
    semantic: "#0d9488",
    hybrid:   "#c81e1e",
    compare:  "#eab308",
  };

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* ==========================================================================
     1. HERO VECTOR CONSTELLATION CANVAS
     ========================================================================== */
  class VectorFieldCanvas {
    constructor() {
      this.canvas = null;
      this.ctx = null;
      this.host = null;
      this.corpus = [];
      this.nodes = [];
      this.matchCount = 0;
      this.pulse = 0;
      this.pointer = { x: -999, y: -999, active: false };
      this.width = 0;
      this.height = 0;
      this.dpr = 1;
      this.raf = null;
      this.visible = true;
      this.calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      this.ro = null;
      this.io = null;
    }

    setCorpus(list) {
      if (Array.isArray(list) && list.length) {
        this.corpus = list.map((d) => ({ id: d.id, t: d.t, tl: d.t.toLowerCase(), s: d.s }));
      }
    }

    attach(canvas) {
      this.detach();
      if (!canvas) return;
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.host = canvas.parentElement;
      this.resize();
      this.seedNodes();

      if (window.ResizeObserver && this.host) {
        this.ro = new ResizeObserver(() => {
          this.resize();
          this.seedNodes();
          this.draw(performance.now());
        });
        this.ro.observe(this.host);
      }

      if (window.IntersectionObserver) {
        this.io = new IntersectionObserver((entries) => {
          this.visible = entries[0] ? entries[0].isIntersecting : true;
          if (this.visible && !this.calm) this.start();
        }, { threshold: 0.02 });
        this.io.observe(canvas);
      }

      if (this.calm) this.draw(0);
      else this.start();
    }

    detach() {
      if (this.raf) cancelAnimationFrame(this.raf);
      this.raf = null;
      if (this.ro) this.ro.disconnect();
      if (this.io) this.io.disconnect();
      this.ro = null; this.io = null;
      this.canvas = null; this.ctx = null; this.host = null;
    }

    resize() {
      if (!this.canvas || !this.host) return;
      const r = this.host.getBoundingClientRect();
      this.width = Math.max(1, Math.round(r.width));
      this.height = Math.max(1, Math.round(r.height));
      this.dpr = Math.min(window.devicePixelRatio || 1, 1.75);
      this.canvas.width = Math.round(this.width * this.dpr);
      this.canvas.height = Math.round(this.height * this.dpr);
    }

    seedNodes() {
      const count = this.width < 680 ? 34 : 68;
      const rand = mulberry32(2026);
      this.nodes = [];
      for (let i = 0; i < count; i++) {
        // Distribusikan dominan di sisi kiri & kanan hero agar teks tengah tetap lapang
        let x = rand() * this.width;
        if (i % 3 !== 0) {
          x = (i % 2 === 0) ? (rand() * this.width * 0.28) : (this.width * 0.72 + rand() * this.width * 0.28);
        }
        const y = 24 + rand() * Math.max(80, this.height - 48);
        this.nodes.push({
          x, y,
          bx: x, by: y,
          vx: (rand() - 0.5) * 0.35,
          vy: (rand() - 0.5) * 0.35,
          r: 2.2 + rand() * 2.4,
          phase: rand() * Math.PI * 2,
          matched: false,
          glow: 0,
        });
      }
    }

    setPointer(clientX, clientY) {
      if (!this.host) return;
      const r = this.host.getBoundingClientRect();
      const x = clientX - r.left;
      const y = clientY - r.top;
      this.pointer.x = x;
      this.pointer.y = y;
      this.pointer.active = x >= 0 && x <= r.width && y >= 0 && y <= r.height;
    }

    triggerBurst() {
      this.pulse = 1;
    }

    matchQuery(query) {
      const words = (query || "").toLowerCase().trim().split(/\s+/).filter((w) => w.length >= 2);
      if (!words.length) {
        this.matchCount = 0;
        this.nodes.forEach((n) => { n.matched = false; });
        return { total: 0, sample: null };
      }
      let total = 0;
      let sample = null;
      for (let i = 0; i < this.corpus.length; i++) {
        const tl = this.corpus[i].tl;
        let ok = true;
        for (let j = 0; j < words.length; j++) {
          if (tl.indexOf(words[j]) === -1) { ok = false; break; }
        }
        if (ok) {
          total++;
          if (!sample) sample = this.corpus[i];
        }
      }
      this.matchCount = total;
      const lit = Math.min(this.nodes.length, Math.max(total > 0 ? 6 : 0, Math.round((total / 60) * this.nodes.length)));
      this.nodes.forEach((n, idx) => {
        n.matched = idx < lit;
      });
      this.pulse = total > 0 ? 0.8 : 0.35;
      return { total, sample };
    }

    start() {
      if (this.raf) return;
      const loop = (t) => {
        if (!this.visible || !this.canvas) { this.raf = null; return; }
        this.step(t);
        this.draw(t);
        this.raf = requestAnimationFrame(loop);
      };
      this.raf = requestAnimationFrame(loop);
    }

    step(t) {
      this.pulse = Math.max(0, this.pulse - 0.018);
      for (let i = 0; i < this.nodes.length; i++) {
        const n = this.nodes[i];
        n.x += n.vx + Math.sin(t * 0.0007 + n.phase) * 0.14;
        n.y += n.vy + Math.cos(t * 0.0006 + n.phase) * 0.14;
        // Tarikan pegas sangat lembut kembali ke area asal
        n.x += (n.bx - n.x) * 0.004;
        n.y += (n.by - n.y) * 0.004;
        const targetGlow = n.matched ? 1 : 0;
        n.glow += (targetGlow - n.glow) * 0.12;
      }
    }

    draw(t) {
      const ctx = this.ctx;
      if (!ctx) return;
      ctx.save();
      ctx.scale(this.dpr, this.dpr);
      ctx.clearRect(0, 0, this.width, this.height);

      const cx = this.width / 2;
      const cy = 96;

      // Cincin radar lapangan halus di sekitar emblem Garuda
      ctx.strokeStyle = "rgba(200, 30, 30, 0.06)";
      ctx.lineWidth = 1;
      [110, 210, 330].forEach((rad) => {
        ctx.beginPath();
        ctx.arc(cx, cy, rad + this.pulse * 22, 0, Math.PI * 2);
        ctx.stroke();
      });

      // Koneksi konstelasi antar node berdekatan
      const maxDist = 128;
      for (let i = 0; i < this.nodes.length; i++) {
        const a = this.nodes[i];
        for (let j = i + 1; j < this.nodes.length; j++) {
          const b = this.nodes[j];
          const d = Math.hypot(a.x - b.x, a.y - b.y);
          if (d < maxDist) {
            const alpha = (1 - d / maxDist) * (a.matched && b.matched ? 0.3 : 0.1);
            ctx.strokeStyle = (a.matched && b.matched)
              ? `rgba(200, 30, 30, ${alpha.toFixed(3)})`
              : `rgba(100, 116, 139, ${alpha.toFixed(3)})`;
            ctx.lineWidth = (a.matched && b.matched) ? 1.3 : 0.9;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
          }
        }

        // Sinar vektor ke emblem Garuda saat mengetik query yang cocok
        if (a.glow > 0.15) {
          ctx.strokeStyle = `rgba(234, 179, 8, ${(a.glow * 0.26).toFixed(3)})`;
          ctx.lineWidth = 1.2;
          ctx.beginPath();
          ctx.moveTo(a.x, a.y);
          ctx.lineTo(cx, cy);
          ctx.stroke();
        }

        // Koneksi halus ke kursor
        if (this.pointer.active) {
          const dp = Math.hypot(a.x - this.pointer.x, a.y - this.pointer.y);
          if (dp < 140) {
            ctx.strokeStyle = `rgba(200, 30, 30, ${((1 - dp / 140) * 0.25).toFixed(3)})`;
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(this.pointer.x, this.pointer.y);
            ctx.stroke();
          }
        }
      }

      // Gambar setiap node artikel
      for (let i = 0; i < this.nodes.length; i++) {
        const n = this.nodes[i];
        if (n.glow > 0.1) {
          ctx.beginPath();
          ctx.arc(n.x, n.y, n.r + 5 * n.glow, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(234, 179, 8, ${(n.glow * 0.24).toFixed(3)})`;
          ctx.fill();
        }
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.r + n.glow * 1.4, 0, Math.PI * 2);
        ctx.fillStyle = n.glow > 0.35
          ? "#c81e1e"
          : (i % 5 === 0 ? "rgba(200, 30, 30, 0.35)" : "rgba(100, 116, 139, 0.32)");
        ctx.fill();
      }
      ctx.restore();
    }
  }

  /* ==========================================================================
     2. TACTICAL SIMILARITY RADAR (SIDEBAR HASIL PENCARIAN)
     ========================================================================== */
  class SimilarityRadar {
    constructor() {
      this.canvas = null;
      this.ctx = null;
      this.points = [];
      this.method = "semantic";
      this.activeId = null;
      this.sweep = 0;
      this.raf = null;
      this.calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    }

    attach(canvas, points, method) {
      this.detach();
      if (!canvas) return;
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.method = method || "semantic";
      this.activeId = null;

      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      this.w = Math.max(200, Math.round(rect.width));
      this.h = Math.max(200, Math.round(rect.height));
      canvas.width = Math.round(this.w * dpr);
      canvas.height = Math.round(this.h * dpr);
      this.dpr = dpr;

      const scores = points.map((p) => p.score);
      const maxS = Math.max(...scores, 0.0001);
      const minS = Math.min(...scores, 0);
      const span = Math.max(maxS - minS, 0.0001);

      const cx = this.w / 2;
      const cy = this.h / 2;
      const maxR = Math.min(cx, cy) - 24;

      this.points = points.map((p, idx) => {
        // Semakin tinggi skor → semakin dekat ke pusat Query!
        const norm = points.length > 1 ? (p.score - minS) / span : 1;
        const dist = maxR * (0.30 + (1 - norm) * 0.62);
        const angle = (idx / Math.max(points.length, 1)) * Math.PI * 2 - Math.PI / 2 + 0.25;
        return {
          id: p.id,
          rank: p.rank,
          score: p.score,
          title: p.title,
          x: cx + Math.cos(angle) * dist,
          y: cy + Math.sin(angle) * dist,
          r: Math.max(5.5, 9 - idx * 0.35),
        };
      });

      if (this.calm) this.draw();
      else this.start();
    }

    detach() {
      if (this.raf) cancelAnimationFrame(this.raf);
      this.raf = null;
      this.canvas = null;
      this.ctx = null;
    }

    highlight(docId) {
      this.activeId = docId;
      if (this.calm) this.draw();
    }

    start() {
      const tick = () => {
        if (!this.canvas) { this.raf = null; return; }
        this.sweep = (this.sweep + 0.015) % (Math.PI * 2);
        this.draw();
        this.raf = requestAnimationFrame(tick);
      };
      this.raf = requestAnimationFrame(tick);
    }

    draw() {
      const ctx = this.ctx;
      if (!ctx) return;
      ctx.save();
      ctx.scale(this.dpr, this.dpr);
      ctx.clearRect(0, 0, this.w, this.h);

      const cx = this.w / 2;
      const cy = this.h / 2;
      const maxR = Math.min(cx, cy) - 18;
      const col = METHOD_HEX[this.method] || "#0d9488";

      // Cincin radar konsentris + crosshair
      ctx.strokeStyle = "rgba(148, 163, 184, 0.16)";
      ctx.lineWidth = 1;
      [0.33, 0.66, 1].forEach((f) => {
        ctx.beginPath();
        ctx.arc(cx, cy, maxR * f, 0, Math.PI * 2);
        ctx.stroke();
      });
      ctx.beginPath();
      ctx.moveTo(cx - maxR, cy); ctx.lineTo(cx + maxR, cy);
      ctx.moveTo(cx, cy - maxR); ctx.lineTo(cx, cy + maxR);
      ctx.stroke();

      // Sapuan radar lembut
      if (!this.calm) {
        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(this.sweep);
        const grad = ctx.createLinearGradient(0, 0, maxR, 0);
        grad.addColorStop(0, "rgba(234, 179, 8, 0.25)");
        grad.addColorStop(1, "rgba(234, 179, 8, 0)");
        ctx.strokeStyle = grad;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.lineTo(maxR, 0);
        ctx.stroke();
        ctx.restore();
      }

      // Garis jarak & titik dokumen Top-K
      this.points.forEach((p) => {
        const isHit = p.id === this.activeId;
        ctx.strokeStyle = isHit ? "#fbbf24" : "rgba(148, 163, 184, 0.22)";
        ctx.lineWidth = isHit ? 2 : 1;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(p.x, p.y);
        ctx.stroke();

        if (isHit) {
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.r + 7, 0, Math.PI * 2);
          ctx.fillStyle = "rgba(251, 191, 36, 0.26)";
          ctx.fill();
        }

        ctx.beginPath();
        ctx.arc(p.x, p.y, isHit ? p.r + 2 : p.r, 0, Math.PI * 2);
        ctx.fillStyle = isHit ? "#fbbf24" : col;
        ctx.fill();
        ctx.lineWidth = 1.5;
        ctx.strokeStyle = "#0b1120";
        ctx.stroke();

        ctx.fillStyle = "#ffffff";
        ctx.font = "700 9px 'JetBrains Mono', monospace";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(String(p.rank), p.x, p.y + 0.5);
      });

      // Titik Pusat = Query
      ctx.beginPath();
      ctx.arc(cx, cy, 11, 0, Math.PI * 2);
      ctx.fillStyle = "#c81e1e";
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = "#fbbf24";
      ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.font = "700 9px 'JetBrains Mono', monospace";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("Q", cx, cy + 0.5);

      ctx.restore();
    }
  }

  window.GarudaVectorField = new VectorFieldCanvas();
  window.GarudaRadar = new SimilarityRadar();
})();
