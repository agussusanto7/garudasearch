"""
=============================================================================
 Modul Visualisasi — Tugas 3 IR
=============================================================================
 Grafik statis (PNG) untuk notebook & laporan.
 Warna metode TETAP di semua grafik (warna mengikuti entitas, bukan peringkat):
   BM25 = biru, TF-IDF = oranye, Semantic = aqua, Hybrid = kuning
 (slot 1–4 palet kategorikal tervalidasi colorblind-safe untuk latar putih).
 Nilai angka disajikan juga dalam tabel di notebook/laporan.
=============================================================================
"""

import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

METHOD_ORDER = ["bm25", "tfidf", "semantic", "hybrid"]
METHOD_LABEL = {"bm25": "BM25", "tfidf": "TF-IDF", "semantic": "Semantic", "hybrid": "Hybrid (RRF)"}
METHOD_COLOR = {"bm25": "#257de0", "tfidf": "#f47230", "semantic": "#00b894", "hybrid": "#f2a600"}

TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e6e6e6"
AXIS = "#bdbdbd"
NEUTRAL = "#7a7a7a"
SEQ_BLUE = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]


def setup_style():
    matplotlib.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
        "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold",
        "axes.titlecolor": TEXT_PRIMARY, "axes.labelcolor": TEXT_SECONDARY,
        "axes.edgecolor": AXIS, "axes.spines.top": False, "axes.spines.right": False,
        "xtick.color": TEXT_SECONDARY, "ytick.color": TEXT_SECONDARY,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.axisbelow": True, "legend.frameon": False,
    })


def _grouped_bars(ax, groups: list, values: dict, width: float = 0.19):
    """values: {method: [nilai per grup]} — batang tipis dengan celah putih 2px."""
    x = np.arange(len(groups))
    n = len(METHOD_ORDER)
    for i, m in enumerate(METHOD_ORDER):
        offs = (i - (n - 1) / 2) * width
        ax.bar(x + offs, values[m], width, color=METHOD_COLOR[m], label=METHOD_LABEL[m],
               edgecolor="white", linewidth=1.5)
    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    return x


def plot_metric_bars(summary, metrics: list, path: str, title: str):
    """Grouped bar: metrik (sumbu x) × metode (warna)."""
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    vals = {m: [summary.loc[m, k] for k in metrics] for m in METHOD_ORDER}
    _grouped_bars(ax, metrics, vals)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Nilai rata-rata (12 query)")
    ax.set_title(title, loc="left")
    ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, 1.0), fontsize=9)
    ax.set_ylim(0, 1.18)
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    fig.savefig(path)
    return fig


def plot_type_bars(per_query, path: str, metric: str = "MAP@10"):
    """Grouped bar: tipe query × metode untuk satu metrik."""
    g = per_query.groupby(["tipe", "method"])[metric].mean()
    groups = ["kata kunci", "parafrase"]
    vals = {m: [g.loc[(t, m)] for t in groups] for m in METHOD_ORDER}
    fig, ax = plt.subplots(figsize=(7, 4))
    _grouped_bars(ax, ["Query kata kunci (Q1–Q6)", "Query parafrase (Q7–Q12)"], vals, width=0.18)
    ax.set_ylabel(f"{metric} rata-rata")
    ax.set_title(f"{metric} per tipe query", loc="left")
    ax.legend(ncol=4, loc="upper left", fontsize=9)
    ax.set_ylim(0, 1.18)
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    fig.savefig(path)
    return fig


def plot_per_query_heatmap(per_query, path: str, metric: str = "MAP@10"):
    """Heatmap sekuensial (satu hue biru) query × metode, sel diberi angka."""
    pv = per_query.pivot(index="query_id", columns="method", values=metric)[METHOD_ORDER]
    order = sorted(pv.index, key=lambda q: int(q[1:]))
    pv = pv.loc[order]
    types = per_query.drop_duplicates("query_id").set_index("query_id")["tipe"]
    cmap = LinearSegmentedColormap.from_list("seq_blue", SEQ_BLUE)
    fig, ax = plt.subplots(figsize=(6.4, 6.2))
    ax.grid(False)
    im = ax.imshow(pv.values, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(pv.shape[0]):
        for j in range(pv.shape[1]):
            v = pv.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9,
                    color="white" if v >= 0.55 else TEXT_PRIMARY)
    ax.set_xticks(range(len(METHOD_ORDER)))
    ax.set_xticklabels([METHOD_LABEL[m] for m in METHOD_ORDER])
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{q} ({'parafrase' if types[q] == 'parafrase' else 'kata kunci'})" for q in order])
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-0.5, pv.shape[1]), minor=True)
    ax.set_yticks(np.arange(-0.5, pv.shape[0]), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    ax.axhline(5.5, color="white", linewidth=5)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.03)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=TEXT_SECONDARY, length=0)
    ax.set_title(f"{metric} per query", loc="left", pad=28)
    fig.savefig(path)
    return fig


def plot_latency(lat_ms: dict, path: str):
    """Bar horizontal latensi rata-rata per metode (ms)."""
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID)
    ys = np.arange(len(METHOD_ORDER))[::-1]
    for y, m in zip(ys, METHOD_ORDER):
        ax.barh(y, lat_ms[m], height=0.5, color=METHOD_COLOR[m], edgecolor="white", linewidth=1.5)
        ax.text(lat_ms[m], y, f"  {lat_ms[m]:.1f} ms", va="center", color=TEXT_PRIMARY, fontsize=9)
    ax.set_yticks(ys)
    ax.set_yticklabels([METHOD_LABEL[m] for m in METHOD_ORDER])
    ax.set_xlabel("Latensi rata-rata per query (ms, CPU)")
    ax.set_xlim(0, max(lat_ms.values()) * 1.25)
    ax.set_title("Latensi pencarian per metode", loc="left")
    fig.savefig(path)
    return fig


def plot_doc_length(word_counts, path: str):
    """Histogram panjang isi dokumen (kata) + garis batas 1 potongan (200 kata)."""
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.hist(word_counts, bins=40, color=NEUTRAL, edgecolor="white", linewidth=1)
    ax.axvline(200, color=TEXT_PRIMARY, linewidth=1.2, linestyle="--")
    ax.text(215, ax.get_ylim()[1] * 0.92, "batas 1 potongan (200 kata)", color=TEXT_PRIMARY, fontsize=9)
    ax.set_xlabel("Jumlah kata isi artikel")
    ax.set_ylabel("Jumlah dokumen")
    ax.set_title("Distribusi panjang dokumen (n = %d)" % len(word_counts), loc="left")
    fig.savefig(path)
    return fig
