import io
import os
import tempfile
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import streamlit as st
from FASE2 import analizar_cercha, TOL

st.set_page_config(
    page_title="Ingeniería Civil · UCACUE — Vigas y Cerchas",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "modulo_activo" not in st.session_state:
    st.session_state.modulo_activo = "Fase 2: Cálculo de cerchas"

if "vista_cercha" not in st.session_state:
    st.session_state.vista_cercha = "Equilibrio"

SVG_CATEDRAL = """
<svg viewBox="0 0 220 155" width="100%" height="120" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#E5E7EB" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
  <path d="M24 145 L24 56 L36 32 L48 56 L48 145 Z"/>
  <path d="M28 56 L44 56 M28 76 L44 76 M28 96 L44 96"/>
  <path d="M31 145 L31 116 A5 5 0 0 1 41 116 L41 145"/>
  <path d="M56 145 L56 88 A54 54 0 0 1 164 88 L164 145"/>
  <path d="M74 145 L74 96 A36 36 0 0 1 146 96 L146 145"/>
  <path d="M98 34 L122 34 M110 20 L110 48"/>
  <path d="M92 52 A18 18 0 0 1 128 52 L128 62 L92 62 Z"/>
  <path d="M64 145 L64 118 A8 8 0 0 1 80 118 L80 145"/>
  <path d="M88 145 L88 118 A8 8 0 0 1 104 118 L104 145"/>
  <path d="M116 145 L116 118 A8 8 0 0 1 132 118 L132 145"/>
  <path d="M140 145 L140 118 A8 8 0 0 1 156 118 L156 145"/>
  <path d="M172 145 L172 56 L184 32 L196 56 L196 145 Z"/>
  <path d="M176 56 L192 56 M176 76 L192 76 M176 96 L192 96"/>
  <path d="M179 145 L179 116 A5 5 0 0 1 189 116 L189 145"/>
  <line x1="12" y1="145" x2="208" y2="145" stroke-width="2"/>
</svg>
"""

SVG_CERCHA_ICON = """
<svg viewBox="0 0 80 54" width="64" height="44" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linejoin="round">
  <polygon points="8,42 40,10 72,42"/>
  <line x1="24" y1="26" x2="24" y2="42"/>
  <line x1="40" y1="10" x2="40" y2="42"/>
  <line x1="56" y1="26" x2="56" y2="42"/>
  <line x1="24" y1="26" x2="40" y2="42"/>
  <line x1="56" y1="26" x2="40" y2="42"/>
  <polygon points="8,42 3,50 13,50" fill="#FFFFFF" fill-opacity="0.25"/>
  <polygon points="72,42 67,50 77,50" fill="#FFFFFF" fill-opacity="0.25"/>
</svg>
"""

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, .stApp, [data-testid="stAppViewContainer"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #F4F5F7 !important;
        color: #1E1E1E !important;
    }

    [data-testid="stHeader"] {
        background-color: #FFFFFF !important;
        border-bottom: 1px solid #E5E7EB !important;
    }

    .block-container {
        padding-top: 0.9rem !important;
        padding-bottom: 2rem !important;
        max-width: 98% !important;
    }

    [data-testid="stSidebar"] {
        background-color: #181B20 !important;
        border-right: 1px solid #2A2F3A !important;
        min-width: 250px !important;
        max-width: 275px !important;
    }
    [data-testid="stSidebar"] * {
        color: #E5E7EB !important;
    }

    .ucacue-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 2px 2px 12px 2px;
        border-bottom: 1px solid #2A2F3A;
        margin-bottom: 10px;
    }
    .ucacue-mark {
        background: linear-gradient(135deg, #E53935, #991B1B);
        color: #FFFFFF !important;
        font-weight: 800;
        font-size: 1.05rem;
        padding: 7px 10px;
        border-radius: 10px;
    }
    .ucacue-title {
        font-size: 0.84rem;
        font-weight: 700;
        line-height: 1.2;
        color: #FFFFFF !important;
    }

    .sidebar-label {
        font-size: 0.74rem;
        font-weight: 700;
        color: #9CA3AF !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin: 10px 0 5px 4px;
    }

    [data-testid="stSidebar"] .stButton button {
        width: 100%;
        text-align: left !important;
        justify-content: flex-start !important;
        background-color: #20252E !important;
        color: #F3F4F6 !important;
        border: 1px solid #2E3542 !important;
        border-radius: 7px !important;
        padding: 0.44rem 0.7rem !important;
        font-weight: 600 !important;
        font-size: 0.84rem !important;
        margin-bottom: 4px;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background-color: #B91C1C !important;
        border-color: #EF4444 !important;
        color: #FFFFFF !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        background-color: #222732 !important;
        border: 1px dashed #EF4444 !important;
        color: #F3F4F6 !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background-color: #DC2626 !important;
        color: #FFFFFF !important;
        border: none !important;
    }

    .sidebar-footer-motto {
        text-align: center;
        font-style: italic;
        color: #E5E7EB !important;
        font-size: 0.86rem;
        margin-top: 4px;
        line-height: 1.3;
    }

    .top-utility-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 0.42rem 0.9rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
    }
    .top-pill-left {
        display: flex;
        align-items: center;
        gap: 8px;
        background-color: #F9FAFB;
        border: 1px solid #E5E7EB;
        padding: 0.25rem 0.7rem;
        border-radius: 8px;
        font-size: 0.82rem;
        font-weight: 600;
        color: #1F2937;
    }
    .top-pill-dot {
        color: #DC2626;
        font-weight: 800;
    }
    .top-right-group {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 0.8rem;
        color: #374151;
    }
    .status-ready {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        color: #059669;
        font-weight: 600;
    }
    .status-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: #10B981;
        display: inline-block;
    }
    .avatar-d {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: linear-gradient(135deg, #E53935, #991B1B);
        color: #FFFFFF;
        font-weight: 800;
        font-size: 0.82rem;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }

    .hero-cercha {
        background:
            radial-gradient(circle at 88% 35%, rgba(255, 255, 255, 0.12) 0%, transparent 45%),
            linear-gradient(95deg, #A91D22 0%, #C62828 50%, #8E161A 100%);
        border: 1px solid #B71C1C;
        border-radius: 12px;
        padding: 1.1rem 1.45rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 0.8rem;
        box-shadow: 0 6px 18px rgba(169, 29, 34, 0.22);
    }
    .hero-left {
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    .hero-icon-box {
        background-color: rgba(127, 29, 29, 0.55);
        border: 1px solid rgba(255, 255, 255, 0.28);
        border-radius: 10px;
        padding: 0.45rem 0.65rem;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .hero-cercha h1 {
        margin: 0 !important;
        font-size: 1.45rem !important;
        font-weight: 800 !important;
        color: #FFFFFF !important;
    }
    .hero-cercha p {
        margin: 0.2rem 0 0 0 !important;
        font-size: 0.85rem !important;
        color: #FEE2E2 !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #FFFFFF !important;
        padding: 6px 8px !important;
        border-radius: 10px !important;
        border: 1px solid #E5E7EB !important;
        margin-bottom: 0.85rem !important;
    }
    .stTabs [data-baseweb="tab"],
    .stTabs [data-baseweb="tab"] button,
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-baseweb="tab"] span,
    .stTabs [data-baseweb="tab"] div {
        background-color: #F3F4F6 !important;
        color: #111827 !important;
        opacity: 1 !important;
    }
    .stTabs [data-baseweb="tab"] {
        border: 1px solid #D1D5DB !important;
        border-radius: 7px !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        padding: 7px 14px !important;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"],
    .stTabs [data-baseweb="tab"][aria-selected="true"] button,
    .stTabs [data-baseweb="tab"][aria-selected="true"] p,
    .stTabs [data-baseweb="tab"][aria-selected="true"] span,
    .stTabs [data-baseweb="tab"][aria-selected="true"] div {
        background-color: #C62828 !important;
        color: #FFFFFF !important;
        opacity: 1 !important;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        border-color: #991B1B !important;
    }

    .sec-heading {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 1.05rem;
        font-weight: 700;
        color: #111827;
        border-left: 4px solid #C62828;
        padding-left: 8px;
        margin: 0.35rem 0 0.75rem 0;
    }

    .eq-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-bottom: 0.85rem;
    }
    @media (max-width: 1100px) {
        .eq-grid { grid-template-columns: repeat(2, 1fr); }
    }
    .eq-card {
        border-radius: 10px;
        padding: 0.9rem 1rem;
        border: 1px solid #E5E7EB;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    }
    .eq-card-1 { background: linear-gradient(135deg, #FFF5F5 0%, #FFE4E6 100%); border-color: #FECDD3; }
    .eq-card-2 { background: linear-gradient(135deg, #F0F9FF 0%, #E0F2FE 100%); border-color: #BAE6FD; }
    .eq-card-3 { background: linear-gradient(135deg, #F5F3FF 0%, #EDE9FE 100%); border-color: #DDD6FE; }
    .eq-card-4 { background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%); border-color: #FDE68A; }

    .eq-card-top {
        display: flex;
        align-items: center;
        gap: 7px;
        font-size: 0.78rem;
        font-weight: 700;
        color: #374151;
        margin-bottom: 0.4rem;
    }
    .eq-card-val {
        font-size: 1.42rem;
        font-weight: 800;
        color: #111827;
        margin-bottom: 0.45rem;
    }
    .eq-card-foot {
        font-size: 0.75rem;
        font-weight: 700;
        color: #059669;
    }

    .eq-verified-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background-color: #ECFDF5;
        border: 1px solid #A7F3D0;
        border-radius: 10px;
        padding: 0.7rem 1.05rem;
        margin-bottom: 0.85rem;
        color: #065F46;
        font-size: 0.86rem;
        font-weight: 600;
    }
    .eq-tol-badge {
        background-color: #D1FAE5;
        border: 1px solid #6EE7B7;
        color: #065F46;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
    }

    .topo-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 12px;
        margin-bottom: 0.9rem;
    }
    @media (max-width: 1100px) {
        .topo-grid { grid-template-columns: repeat(2, 1fr); }
    }
    .topo-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 0.8rem 0.95rem;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
    }
    .topo-card-label {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 0.76rem;
        font-weight: 700;
        color: #4B5563;
        margin-bottom: 0.3rem;
    }
    .topo-icon {
        color: #C62828;
        font-weight: 800;
    }
    .topo-card-val {
        font-size: 1.5rem;
        font-weight: 800;
        color: #C62828;
        line-height: 1.15;
    }

    .tabla-clara-wrap {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
    }
    .tabla-clara-wrap h4 {
        margin: 0 0 0.65rem 0;
        font-size: 0.95rem;
        font-weight: 700;
        color: #991B1B;
    }
    table.tbl-cercha {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.84rem;
        color: #1F2937;
        background-color: #FFFFFF;
    }
    table.tbl-cercha thead th {
        background-color: #FEE2E2;
        color: #7F1D1D;
        font-weight: 700;
        text-align: left;
        padding: 0.55rem 0.75rem;
        border-bottom: 2px solid #FCA5A5;
    }
    table.tbl-cercha tbody td {
        padding: 0.5rem 0.75rem;
        border-bottom: 1px solid #F3F4F6;
        color: #1F2937;
        background-color: #FFFFFF;
    }
    table.tbl-cercha tbody tr:nth-child(even) td {
        background-color: #FFF9F9;
    }
    .badge-trac {
        background-color: #DBEAFE;
        color: #1E40AF;
        padding: 2px 8px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.74rem;
    }
    .badge-comp {
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 2px 8px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.74rem;
    }
    .badge-cero {
        background-color: #F3F4F6;
        color: #374151;
        padding: 2px 8px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.74rem;
    }

    .grafico-compacto-box {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-top: 3px solid #C62828;
        border-radius: 10px;
        padding: 0.85rem 1.05rem;
        margin-top: 0.6rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.05);
    }
    .grafico-meta-bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        background-color: #FFF9F9;
        border: 1px solid #FECDD3;
        border-radius: 8px;
        padding: 0.45rem 0.75rem;
        margin-bottom: 0.65rem;
        font-size: 0.78rem;
        color: #374151;
        font-weight: 600;
    }

    .dictamen-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background-color: #ECFDF5;
        border: 1px solid #6EE7B7;
        border-radius: 10px;
        padding: 0.68rem 1.05rem;
        color: #064E3B;
        font-size: 0.85rem;
        font-weight: 700;
    }
    .dictamen-pill {
        background-color: #10B981;
        color: #FFFFFF;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
        font-weight: 800;
        font-size: 0.76rem;
        margin: 0 6px;
    }

    .stDownloadButton button {
        background-color: #C62828 !important;
        color: #FFFFFF !important;
        border: 1px solid #991B1B !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
    }
    .stDownloadButton button:hover {
        background-color: #991B1B !important;
    }
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] label {
    color: #374151 !important;
    font-weight: 700 !important;
}
[data-testid="stMetricValue"] div {
    color: #111827 !important;
    font-weight: 800 !important;
}
</style>
""", unsafe_allow_html=True)


def dibujar_cercha_compacta(nodos_raw, fuerzas, reacciones, mostrar_esfuerzos=True, mostrar_reacciones=True):
    nodos = np.array(nodos_raw, dtype=float)
    xs = nodos[:, 1]
    ys = nodos[:, 2]

    span_x = max(float(xs.max() - xs.min()), 1.0)
    span_y = max(float(ys.max() - ys.min()), 1.0)
    escala = max(span_x, span_y)

    h_apoyo = 0.056 * escala
    w_apoyo = 0.064 * escala
    l_carga = 0.145 * escala

    pad_x = max(0.22 * escala, 0.9)
    pad_y_top = max(0.30 * escala, l_carga + 0.9)
    pad_y_bot = max(0.34 * escala, h_apoyo * 2.3 + 1.0)

    xmin, xmax = xs.min() - pad_x, xs.max() + pad_x
    ymin, ymax = ys.min() - pad_y_bot, ys.max() + pad_y_top

    ancho_fig = 13.0
    alto_fig = ancho_fig * (ymax - ymin) / (xmax - xmin)
    alto_fig = min(max(alto_fig, 4.6), 8.5) + 0.7

    fig, ax = plt.subplots(figsize=(ancho_fig, alto_fig), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FCFDFE")

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, linestyle="--", linewidth=0.55, color="#E5E7EB", alpha=0.85)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=9, colors="#374151")
    ax.set_xlabel("Coordenada X (m)", fontweight="bold", color="#1F2937", fontsize=10)
    ax.set_ylabel("Coordenada Y (m)", fontweight="bold", color="#1F2937", fontsize=10)
    fig.subplots_adjust(top=0.88, bottom=0.12, left=0.07, right=0.98)

    FS_BARRA = 8.6
    FS_CARGA = 8.8
    FS_NODO = 10.5
    FS_APOYO = 8.4

    cajas_fijas = []
    segmentos = []
    info_barras = []

    for idx_b, f in enumerate(fuerzas):
        n1 = f["n1"] - 1
        n2 = f["n2"] - 1
        x1, y1 = float(nodos[n1, 1]), float(nodos[n1, 2])
        x2, y2 = float(nodos[n2, 1]), float(nodos[n2, 2])
        val = f["fuerza_kN"]
        estado = f["estado"]

        if mostrar_esfuerzos:
            if estado == "COMPRESIÓN":
                color_barra, borde_caja, fondo_caja, et = "#C62828", "#C62828", "#FFF5F5", "C"
            elif estado == "TRACCIÓN":
                color_barra, borde_caja, fondo_caja, et = "#1565C0", "#1565C0", "#EFF6FF", "T"
            else:
                color_barra, borde_caja, fondo_caja, et = "#4B5563", "#6B7280", "#F9FAFB", "0"
            texto_barra = f"B{f['barra']}: {val:+.2f} kN ({et})"
        else:
            color_barra, borde_caja, fondo_caja = "#991B1B", "#991B1B", "#FFFFFF"
            texto_barra = f"B{f['barra']}"

        ax.plot([x1, x2], [y1, y2], color=color_barra, linewidth=3.0,
                solid_capstyle="round", zorder=3)
        segmentos.append((("barra", idx_b), x1, y1, x2, y2))
        info_barras.append((idx_b, x1, y1, x2, y2, texto_barra, borde_caja, fondo_caja))

    for fila in nodos:
        id_nudo = int(fila[0])
        x, y = float(fila[1]), float(fila[2])
        ap_x, ap_y = int(fila[5]), int(fila[6])

        if ap_x == 1 and ap_y == 1:
            tri = patches.Polygon(
                [[x, y], [x - w_apoyo / 2, y - h_apoyo], [x + w_apoyo / 2, y - h_apoyo]],
                closed=True, facecolor="#FCA5A5", edgecolor="#7F1D1D", linewidth=1.8, zorder=4)
            ax.add_patch(tri)
            y_base = y - h_apoyo
            ax.plot([x - w_apoyo * 0.75, x + w_apoyo * 0.75], [y_base, y_base],
                    color="#7F1D1D", linewidth=2.2, zorder=4)
            for k_h in np.linspace(-0.55, 0.55, 5):
                ax.plot([x + k_h * w_apoyo, x + (k_h - 0.16) * w_apoyo],
                        [y_base, y_base - h_apoyo * 0.24], color="#7F1D1D", linewidth=1.2, zorder=4)
            ax.text(x + w_apoyo * 0.95, y - h_apoyo * 0.80, f"N{id_nudo} · Art.", fontsize=FS_APOYO,
                    color="#7F1D1D", fontweight="bold", ha="left", va="center", zorder=8)

        elif ap_x == 0 and ap_y == 1:
            tri = patches.Polygon(
                [[x, y], [x - w_apoyo / 2, y - h_apoyo * 0.72], [x + w_apoyo / 2, y - h_apoyo * 0.72]],
                closed=True, facecolor="#FFFFFF", edgecolor="#B91C1C", linewidth=1.8, zorder=4)
            ax.add_patch(tri)
            radio_r = h_apoyo * 0.14
            y_centro_r = y - h_apoyo * 0.72 - radio_r
            for dx_r in [-w_apoyo * 0.25, w_apoyo * 0.25]:
                circ = patches.Circle((x + dx_r, y_centro_r), radio_r,
                                      facecolor="#FEE2E2", edgecolor="#B91C1C", linewidth=1.3, zorder=4)
                ax.add_patch(circ)
            y_suelo = y_centro_r - radio_r
            ax.plot([x - w_apoyo * 0.75, x + w_apoyo * 0.75], [y_suelo, y_suelo],
                    color="#B91C1C", linewidth=2.0, zorder=4)
            ax.text(x + w_apoyo * 0.95, y - h_apoyo * 0.80, f"N{id_nudo} · Rodillo", fontsize=FS_APOYO,
                    color="#B91C1C", fontweight="bold", ha="left", va="center", zorder=8)

        elif ap_x == 1 and ap_y == 0:
            tri = patches.Polygon(
                [[x, y], [x - h_apoyo * 0.72, y + w_apoyo / 2], [x - h_apoyo * 0.72, y - w_apoyo / 2]],
                closed=True, facecolor="#FFFFFF", edgecolor="#B91C1C", linewidth=1.8, zorder=4)
            ax.add_patch(tri)
            x_pared = x - h_apoyo * 0.92
            ax.plot([x_pared, x_pared], [y - w_apoyo * 0.75, y + w_apoyo * 0.75],
                    color="#B91C1C", linewidth=2.0, zorder=4)
            ax.text(x_pared - h_apoyo * 0.2, y, f"N{id_nudo}\nRodillo", fontsize=FS_APOYO,
                    color="#B91C1C", fontweight="bold", ha="right", va="center", zorder=8)

        px0, py0 = ax.transData.transform((x - w_apoyo, y - h_apoyo * 1.6))
        px1, py1 = ax.transData.transform((x + w_apoyo, y))
        if ap_x or ap_y:
            cajas_fijas.append((min(px0, px1), min(py0, py1), max(px0, px1), max(py0, py1)))

    cajas_texto_cargas = []
    for fila in nodos:
        x, y = float(fila[1]), float(fila[2])
        cx, cy = float(fila[3]), float(fila[4])

        if abs(cx) > TOL:
            dir_x = 1.0 if cx > 0 else -1.0
            x_ini = x - dir_x * l_carga
            ax.annotate("", xy=(x, y), xytext=(x_ini, y),
                        arrowprops=dict(arrowstyle="-|>", color="#B91C1C", lw=2.4, mutation_scale=14),
                        zorder=6)
            segmentos.append((("flecha", None), x_ini, y, x, y))
            t = ax.text(x_ini, y + 0.03 * escala, f"Cx={cx:g} kN", color="#7F1D1D",
                        fontsize=FS_CARGA, fontweight="bold", ha="center", va="bottom", zorder=8,
                        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFF5F5",
                                  edgecolor="#FECDD3", lw=0.9))
            cajas_texto_cargas.append(t)

        if abs(cy) > TOL:
            dir_y = 1.0 if cy > 0 else -1.0
            y_ini = y - dir_y * l_carga
            ax.annotate("", xy=(x, y), xytext=(x, y_ini),
                        arrowprops=dict(arrowstyle="-|>", color="#B91C1C", lw=2.4, mutation_scale=14),
                        zorder=6)
            segmentos.append((("flecha", None), x, y_ini, x, y))
            y_txt = y_ini + (0.022 * escala if dir_y < 0 else -0.026 * escala)
            va_txt = "bottom" if dir_y < 0 else "top"
            t = ax.text(x, y_txt, f"Cy={cy:g} kN", color="#7F1D1D",
                        fontsize=FS_CARGA, fontweight="bold", ha="center", va=va_txt, zorder=8,
                        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFF5F5",
                                  edgecolor="#FECDD3", lw=0.9))
            cajas_texto_cargas.append(t)

    textos_reacc = []
    if mostrar_reacciones and reacciones:
        l_reacc = 0.095 * escala
        for r in reacciones:
            if abs(r["valor_kN"]) <= TOL:
                continue
            idx = r["nudo"] - 1
            x, y = float(nodos[idx, 1]), float(nodos[idx, 2])
            val = r["valor_kN"]
            if r["direccion"] == "Y":
                dir_y = 1.0 if val > 0 else -1.0
                y_start = y - dir_y * (h_apoyo * 1.35 + l_reacc)
                y_end = y - h_apoyo * 1.35
                ax.annotate("", xy=(x, y_end), xytext=(x, y_start),
                            arrowprops=dict(arrowstyle="-|>", color="#047857", lw=2.2, mutation_scale=13),
                            zorder=6)
                segmentos.append((("flecha", None), x, y_start, x, y_end))
                t = ax.text(x + 0.025 * escala, y_start, f"Ry={val:+.2f} kN", color="#065F46",
                            fontsize=FS_CARGA, fontweight="bold", ha="left", va="center", zorder=8,
                            bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF",
                                      edgecolor="#A7F3D0", lw=0.8))
                textos_reacc.append(t)
            else:
                dir_x = 1.0 if val > 0 else -1.0
                x_start = x - dir_x * (h_apoyo * 1.35 + l_reacc)
                x_end = x - h_apoyo * 1.35
                ax.annotate("", xy=(x_end, y), xytext=(x_start, y),
                            arrowprops=dict(arrowstyle="-|>", color="#047857", lw=2.2, mutation_scale=13),
                            zorder=6)
                segmentos.append((("flecha", None), x_start, y, x_end, y))
                t = ax.text(x_start, y + 0.03 * escala, f"Rx={val:+.2f} kN", color="#065F46",
                            fontsize=FS_CARGA, fontweight="bold", ha="center", va="bottom", zorder=8,
                            bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF",
                                      edgecolor="#A7F3D0", lw=0.8))
                textos_reacc.append(t)

    ax.scatter(xs, ys, s=95, facecolor="#FFFFFF", edgecolor="#7F1D1D", linewidth=2.4, zorder=7)

    leyenda = [
        patches.Patch(facecolor="#C62828", edgecolor="#C62828", label="Compresión (C) / Cargas"),
        patches.Patch(facecolor="#1565C0", edgecolor="#1565C0", label="Tracción (T)"),
        patches.Patch(facecolor="#4B5563", edgecolor="#6B7280", label="Fuerza Cero (0)"),
        patches.Patch(facecolor="#047857", edgecolor="#047857", label="Reacciones"),
    ]
    ax.legend(handles=leyenda, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=4, frameon=True, facecolor="#FFF9F9", edgecolor="#FECDD3", fontsize=9)

    fig.canvas.draw()
    rend = fig.canvas.get_renderer()

    def caja(t, margen=3.0):
        bb = t.get_window_extent(rend)
        return (bb.x0 - margen, bb.y0 - margen, bb.x1 + margen, bb.y1 + margen)

    def se_cruzan(a, b):
        return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

    for t in cajas_texto_cargas + textos_reacc:
        cajas_fijas.append(caja(t))
    for fila in nodos:
        px, py = ax.transData.transform((float(fila[1]), float(fila[2])))
        cajas_fijas.append((px - 11, py - 11, px + 11, py + 11))
    for ch in ax.texts:
        if "Art." in ch.get_text() or "Rodillo" in ch.get_text():
            cajas_fijas.append(caja(ch))

    def puntos_segmento(x1, y1, x2, y2, n=28):
        return [ax.transData.transform((x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n))
                for k in range(n + 1)]

    muestras = [(ident, puntos_segmento(x1, y1, x2, y2)) for ident, x1, y1, x2, y2 in segmentos]

    def puntos_dentro(bx, ident_propio=None):
        n = 0
        for ident, pts in muestras:
            if ident == ident_propio:
                continue
            for (px, py) in pts:
                if bx[0] <= px <= bx[2] and bx[1] <= py <= bx[3]:
                    n += 1
        return n

    def puntaje(bx, ident_propio=None, peso_lineas=1.0):
        malo = 0.0
        for fx in cajas_fijas:
            if se_cruzan(bx, fx):
                malo += 40
        malo += peso_lineas * puntos_dentro(bx, ident_propio)
        ejes = ax.get_window_extent(rend)
        if bx[0] < ejes.x0 or bx[2] > ejes.x1 or bx[1] < ejes.y0 or bx[3] > ejes.y1:
            malo += 60
        return malo

    r_nodo = 0.036 * escala
    dirs = [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 1), (0, -1), (-1, 0), (1, 0)]
    for fila in nodos:
        id_nudo = int(fila[0])
        x, y = float(fila[1]), float(fila[2])
        mejor = None
        for orden, (sx, sy) in enumerate(dirs):
            ha = "right" if sx < 0 else ("left" if sx > 0 else "center")
            va = "top" if sy < 0 else ("bottom" if sy > 0 else "center")
            t = ax.text(x + sx * r_nodo, y + sy * r_nodo, f"N{id_nudo}", fontsize=FS_NODO,
                        fontweight="bold", color="#111827", ha=ha, va=va, zorder=9,
                        bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85))
            bx = caja(t)
            p = puntaje(bx, peso_lineas=2.0) + orden * 0.3
            if mejor is None or p < mejor[0]:
                if mejor is not None:
                    mejor[1].remove()
                mejor = (p, t, bx)
            else:
                t.remove()
            if p < 0.5:
                break
        cajas_fijas.append(mejor[2])

    orden_barras = sorted(info_barras, key=lambda b: np.hypot(b[3] - b[1], b[4] - b[2]))
    off_lado = 0.045 * escala
    candidatos = []
    for t_pos in (0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74):
        for off in (0.0, off_lado, -off_lado):
            candidatos.append((t_pos, off))

    for idx_b, x1, y1, x2, y2, texto, borde, fondo in orden_barras:
        dx, dy = x2 - x1, y2 - y1
        L = max(float(np.hypot(dx, dy)), 1e-9)
        ang = float(np.degrees(np.arctan2(dy, dx)))
        if ang > 90:
            ang -= 180
        elif ang <= -90:
            ang += 180
        nx, ny = -dy / L, dx / L
        if ny < 0 or (abs(ny) < 1e-9 and nx < 0):
            nx, ny = -nx, -ny

        mejor = None
        for orden, (t_pos, off) in enumerate(candidatos):
            xm = x1 + dx * t_pos + nx * off
            ym = y1 + dy * t_pos + ny * off
            t = ax.text(xm, ym, texto, fontsize=FS_BARRA, fontweight="bold", color="#111827",
                        ha="center", va="center", rotation=ang, rotation_mode="anchor", zorder=8,
                        bbox=dict(boxstyle="round,pad=0.22", facecolor=fondo, edgecolor=borde,
                                  linewidth=1.0, alpha=0.98))
            bx = caja(t, margen=1.5)
            p = puntaje(bx, ident_propio=("barra", idx_b), peso_lineas=1.5) + orden * 0.15
            if mejor is None or p < mejor[0]:
                if mejor is not None:
                    mejor[1].remove()
                mejor = (p, t, bx)
            else:
                t.remove()
            if p < 0.4:
                break
        cajas_fijas.append(mejor[2])

    return fig


def construir_csv_resultados(res):
    buf = io.StringIO()
    buf.write("SECCION,ID,NODO_1,NODO_2,VALOR_1,VALOR_2,ESTADO\n")
    for g in res["geom"]:
        buf.write(f"GEOMETRIA,{g['barra']},{g['n1']},{g['n2']},{g['L']:.4f},{g['cos']:.6f};sen={g['sen']:.6f},\n")
    for f in res["fuerzas"]:
        buf.write(f"FUERZA_BARRA,{f['barra']},{f['n1']},{f['n2']},{f['fuerza_kN']:.4f},,{f['estado']}\n")
    for r in res["reacciones"]:
        buf.write(f"REACCION,{r['nudo']},,,{r['valor_kN']:.4f},{r['direccion']},\n")
    return buf.getvalue().encode("utf-8")


def render_bloque_geometria(resultados):
    filas_g = "".join(
        f"<tr><td>B{g['barra']}</td><td>{g['n1']}</td><td>{g['n2']}</td>"
        f"<td>{g['L']:.4f}</td><td>{g['cos']:+.6f}</td><td>{g['sen']:+.6f}</td></tr>"
        for g in resultados["geom"]
    )
    st.markdown(f"""
    <div class="tabla-clara-wrap">
        <h4>📏 Geometría de Barras (Longitudes y Cosenos Directores)</h4>
        <table class="tbl-cercha">
            <thead><tr><th>Barra</th><th>N1</th><th>N2</th><th>L (m)</th><th>cos(θ)</th><th>sen(θ)</th></tr></thead>
            <tbody>{filas_g}</tbody>
        </table>
    </div>
    """, unsafe_allow_html=True)


def render_bloque_barras(resultados):
    filas_b = ""
    for f in resultados["fuerzas"]:
        if f["estado"] == "TRACCIÓN":
            badge = '<span class="badge-trac">TRACCIÓN</span>'
        elif f["estado"] == "COMPRESIÓN":
            badge = '<span class="badge-comp">COMPRESIÓN</span>'
        else:
            badge = '<span class="badge-cero">FUERZA CERO</span>'
        filas_b += (
            f"<tr><td>B{f['barra']}</td><td>{f['n1']} → {f['n2']}</td>"
            f"<td><b>{f['fuerza_kN']:+.4f}</b></td><td>{badge}</td></tr>"
        )
    st.markdown(f"""
    <div class="tabla-clara-wrap">
        <h4>🔩 Cálculo de las Barras (kN)</h4>
        <table class="tbl-cercha">
            <thead><tr><th>Barra</th><th>Extremos</th><th>Fuerza</th><th>Estado</th></tr></thead>
            <tbody>{filas_b}</tbody>
        </table>
    </div>
    """, unsafe_allow_html=True)


def render_bloque_reacciones(resultados):
    filas_r = "".join(
        f"<tr><td>Nudo {r['nudo']}</td><td>{r['direccion']}</td>"
        f"<td><b>{r['valor_kN']:+.4f} kN</b></td></tr>"
        for r in resultados["reacciones"]
    )
    st.markdown(f"""
    <div class="tabla-clara-wrap">
        <h4>⚓ Cálculo de Reacciones</h4>
        <table class="tbl-cercha">
            <thead><tr><th>Apoyo</th><th>Eje</th><th>Reacción</th></tr></thead>
            <tbody>{filas_r}</tbody>
        </table>
    </div>
    """, unsafe_allow_html=True)


def render_bloque_equilibrio(resultados):
    eq = resultados["equilibrio"]
    st.markdown(f"""
    <div class="eq-grid">
        <div class="eq-card eq-card-1">
            <div class="eq-card-top"><span>↔</span><span>Residuo Nodal Máx. |Ax - b|</span></div>
            <div class="eq-card-val">{eq['max_residuo_nodal']:.2e} kN</div>
            <div class="eq-card-foot">✔ Convergencia alcanzada</div>
        </div>
        <div class="eq-card eq-card-2">
            <div class="eq-card-top"><span>↕</span><span>Equilibrio en X (ΣFx)</span></div>
            <div class="eq-card-val">{eq['SFx']:+.2e} kN</div>
            <div class="eq-card-foot">✔ Equilibrado</div>
        </div>
        <div class="eq-card eq-card-3">
            <div class="eq-card-top"><span>↕</span><span>Equilibrio en Y (ΣFy)</span></div>
            <div class="eq-card-val">{eq['SFy']:+.2e} kN</div>
            <div class="eq-card-foot">✔ Equilibrado</div>
        </div>
        <div class="eq-card eq-card-4">
            <div class="eq-card-top"><span>↷</span><span>Momentos en Origen (ΣMo)</span></div>
            <div class="eq-card-val">{eq['SMo']:+.2e} kN·m</div>
            <div class="eq-card-foot">✔ Equilibrado</div>
        </div>
    </div>
    <div class="eq-verified-bar">
        <div>✔ &nbsp; Equilibrio nodal y global verificados dentro de la tolerancia establecida.</div>
        <div class="eq-tol-badge">Tolerancia: {TOL} kN</div>
    </div>
    <div class="topo-grid">
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">∴</span><span>Nudos (j)</span></div>
            <div class="topo-card-val">{resultados['j']}</div>
        </div>
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">📏</span><span>Barras (m)</span></div>
            <div class="topo-card-val">{resultados['m']}</div>
        </div>
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">▲</span><span>Reacciones (r)</span></div>
            <div class="topo-card-val">{resultados['r']}</div>
        </div>
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">⇄</span><span>Grado Hiperest. (GH)</span></div>
            <div class="topo-card-val">{resultados['GH']}</div>
        </div>
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">📄</span><span>Determinante det(A)</span></div>
            <div class="topo-card-val">{resultados['det_A']:.4f}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_grafico_abajo(resultados, mostrar_colores, mostrar_reacciones):
    if "nodos" in resultados:
        n_trac = sum(1 for f in resultados["fuerzas"] if f["estado"] == "TRACCIÓN")
        n_comp = sum(1 for f in resultados["fuerzas"] if f["estado"] == "COMPRESIÓN")
        n_cero = sum(1 for f in resultados["fuerzas"] if f["estado"] == "FUERZA CERO")

        st.markdown('<div class="grafico-compacto-box">', unsafe_allow_html=True)
        st.markdown('<div class="sec-heading"><span>📐 Esquema de la Cercha (Cargas, Apoyos y Esfuerzos)</span></div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="grafico-meta-bar">
            <span>Diagrama de cuerpo libre estructural · Escala real (1:1)</span>
            <span>Tracción: <b>{n_trac}</b> · Compresión: <b>{n_comp}</b> · Fuerza cero: <b>{n_cero}</b></span>
        </div>
        """, unsafe_allow_html=True)
        fig = dibujar_cercha_compacta(
            resultados["nodos"],
            resultados["fuerzas"],
            resultados["reacciones"],
            mostrar_esfuerzos=mostrar_colores,
            mostrar_reacciones=mostrar_reacciones
        )
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.markdown('</div>', unsafe_allow_html=True)


def render_fase_1_vigas():
    st.markdown("<h1 style='text-align: center; color: #1E3A8A;'>UCACUE</h1>", unsafe_allow_html=True)
    st.markdown(
        "<h3 style='text-align: center; color: #4B5563;'>Facultad de Ingeniería - Cátedra de Estática · Fase 1: Cálculo de Vigas</h3>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    st.sidebar.markdown('<div class="sidebar-label">⚙️ Configuración de la Viga</div>', unsafe_allow_html=True)
    tipo_apoyo = st.sidebar.selectbox(
        "Selecciona el tipo de viga:",
        ["Simplemente Apoyada (Apoyo Fijo A + Apoyo Móvil B)", "Viga en Voladizo (Empotramiento en A)"],
    )
    longitud_viga = st.sidebar.number_input(
        "Longitud total de la viga L (m):", min_value=1.0, max_value=20.0, value=6.0, step=0.5
    )

    st.sidebar.markdown('<div class="sidebar-label">📌 Cargas Aplicadas</div>', unsafe_allow_html=True)
    fuerza_p = st.sidebar.number_input("Fuerza Puntual P (kN):", min_value=0.0, max_value=500.0, value=20.0, step=1.0)
    angulo_p = st.sidebar.slider("Ángulo de P (grados respecto a la horizontal):", 0, 180, 90)
    posicion_p = st.sidebar.slider(
        "Posición de la fuerza P (m desde A):", 0.0, float(longitud_viga), float(longitud_viga / 2)
    )
    carga_w = st.sidebar.number_input("Carga Distribuida w (kN/m):", min_value=0.0, max_value=100.0, value=5.0, step=0.5)

    rad = np.radians(angulo_p)
    px = fuerza_p * np.cos(rad)
    py = fuerza_p * np.sin(rad)

    if tipo_apoyo == "Simplemente Apoyada (Apoyo Fijo A + Apoyo Móvil B)":
        ax = -px
        by = ((py * posicion_p) + (carga_w * longitud_viga * (longitud_viga / 2))) / longitud_viga
        ay = py + (carga_w * longitud_viga) - by
        ma = 0.0
    else:
        ax = -px
        ay = py + (carga_w * longitud_viga)
        by = 0.0
        ma = (py * posicion_p) + (carga_w * longitud_viga * (longitud_viga / 2))

    col_grafico, col_resultados = st.columns([1.2, 1])

    with col_grafico:
        st.subheader("🎨 Diagrama de Cuerpo Libre (Esquema)")
        if tipo_apoyo == "Simplemente Apoyada (Apoyo Fijo A + Apoyo Móvil B)":
            esquema_html = f"""
            <div style="background-color: #f8fafc; padding: 30px; border-radius: 12px; border: 2px dashed #cbd5e1; text-align: center; font-family: sans-serif;">
                <p style="color: #64748b; font-size: 14px; margin-bottom: 10px;"><b>Longitud Total:</b> {longitud_viga} m</p>
                <div style="font-size: 24px; margin: 15px 0; color: #0f172a; font-weight: bold; letter-spacing: 2px;">
                    🔺════════════════════════🔵
                </div>
                <div style="display: flex; justify-content: space-between; padding: 0 10px; font-size: 14px; color: #334155;">
                    <span><b>Apoyo Fijo (A)</b><br><i>Ax, Ay</i></span>
                    <span style="color: #16a34a;"><b>Carga P:</b> {fuerza_p} kN ({angulo_p}°)</span>
                    <span><b>Apoyo Móvil (B)</b><br><i>By</i></span>
                </div>
                <p style="margin-top: 15px; color: #ea580c; font-size: 14px;"><b>Carga distribuida (w):</b> {carga_w} kN/m en toda la viga</p>
            </div>
            """
        else:
            esquema_html = f"""
            <div style="background-color: #f8fafc; padding: 30px; border-radius: 12px; border: 2px dashed #cbd5e1; text-align: center; font-family: sans-serif;">
                <p style="color: #64748b; font-size: 14px; margin-bottom: 10px;"><b>Longitud Total:</b> {longitud_viga} m</p>
                <div style="font-size: 24px; margin: 15px 0; color: #0f172a; font-weight: bold; letter-spacing: 2px;">
                    🧱══════════════════════════
                </div>
                <div style="display: flex; justify-content: space-between; padding: 0 10px; font-size: 14px; color: #334155;">
                    <span><b>Empotramiento (A)</b><br><i>Ax, Ay, Ma</i></span>
                    <span style="color: #16a34a;"><b>Carga P:</b> {fuerza_p} kN ({angulo_p}°)</span>
                    <span><b>Extremo Libre</b></span>
                </div>
                <p style="margin-top: 15px; color: #ea580c; font-size: 14px;"><b>Carga distribuida (w):</b> {carga_w} kN/m en toda la viga</p>
            </div>
            """
        st.markdown(esquema_html, unsafe_allow_html=True)
        st.info("💡 Este esquema interactivo se actualiza de forma dinámica con los valores que configures en la barra lateral.")

    with col_resultados:
        st.subheader("📊 Resultados de las Reacciones")
        st.metric(label="Reacción Horizontal en A ($A_x$)", value=f"{ax:.2f} kN")
        st.metric(label="Reacción Vertical en A ($A_y$)", value=f"{ay:.2f} kN")
        if tipo_apoyo == "Simplemente Apoyada (Apoyo Fijo A + Apoyo Móvil B)":
            st.metric(label="Reacción Vertical en B ($B_y$)", value=f"{by:.2f} kN")
        else:
            st.metric(label="Momento de Empotramiento en A ($M_A$)", value=f"{ma:.2f} kN·m")

    st.markdown("---")

    with st.expander("📖 **Ver paso a paso el cálculo de ecuaciones de equilibrio**"):
        st.markdown("### 1. Descomposición de Fuerzas")
        st.latex(rf"P_x = P \cdot \cos(\theta) = {fuerza_p} \cdot \cos({angulo_p}^\circ) = {px:.2f} \text{{ kN}}")
        st.latex(rf"P_y = P \cdot \sin(\theta) = {fuerza_p} \cdot \sin({angulo_p}^\circ) = {py:.2f} \text{{ kN}}")

        st.markdown("### 2. Sumatoria de Fuerzas en $X$ ($\sum F_x = 0$)")
        st.latex(rf"A_x + P_x = 0 \implies A_x = -({px:.2f}) = \mathbf{{{ax:.2f} \text{{ kN}}}}")

        if tipo_apoyo == "Simplemente Apoyada (Apoyo Fijo A + Apoyo Móvil B)":
            st.markdown("### 3. Sumatoria de Momentos en $A$ ($\sum M_A = 0$)")
            st.latex(rf"(P_y \cdot x_P) + \left(w \cdot L \cdot \frac{{L}}{{2}}\right) - (B_y \cdot L) = 0")
            st.latex(
                rf"({py:.2f} \cdot {posicion_p}) + \left({carga_w} \cdot {longitud_viga} \cdot \frac{{{longitud_viga}}}{{2}}\right) - (B_y \cdot {longitud_viga}) = 0"
            )
            st.latex(rf"B_y = \mathbf{{{by:.2f} \text{{ kN}}}}")

            st.markdown("### 4. Sumatoria de Fuerzas en $Y$ ($\sum F_y = 0$)")
            st.latex(rf"A_y + B_y - P_y - (w \cdot L) = 0")
            st.latex(
                rf"A_y + {by:.2f} - {py:.2f} - ({carga_w} \cdot {longitud_viga}) = 0 \implies A_y = \mathbf{{{ay:.2f} \text{{ kN}}}}")
        else:
            st.markdown("### 3. Sumatoria de Fuerzas en $Y$ ($\sum F_y = 0$)")
            st.latex(
                rf"A_y - P_y - (w \cdot L) = 0 \implies A_y = {py:.2f} + ({carga_w} \cdot {longitud_viga}) = \mathbf{{{ay:.2f} \text{{ kN}}}}")
            st.markdown("### 4. Sumatoria de Momentos en $A$ ($\sum M_A = 0$)")
            st.latex(rf"M_A - (P_y \cdot x_P) - \left(w \cdot L \cdot \frac{{L}}{{2}}\right) = 0")
            st.latex(
                rf"M_A = ({py:.2f} \cdot {posicion_p}) + \left({carga_w} \cdot {longitud_viga} \cdot \frac{{{longitud_viga}}}{{2}}\right) = \mathbf{{{ma:.2f} \text{{ kN}}\cdot\text{{m}}}}")
def render_fase_2_cerchas():
    st.sidebar.markdown('<div class="sidebar-label">Entrada de Datos</div>', unsafe_allow_html=True)
    if st.sidebar.button("📏  Geometría"):
        st.session_state.vista_cercha = "Geometría"
    if st.sidebar.button("🔩  Barras"):
        st.session_state.vista_cercha = "Barras"
    if st.sidebar.button("⚓  Reacciones"):
        st.session_state.vista_cercha = "Reacciones"
    if st.sidebar.button("⚖️  Equilibrio"):
        st.session_state.vista_cercha = "Equilibrio"

    st.sidebar.markdown('<div class="sidebar-label">Adjuntar Archivo (.txt)</div>', unsafe_allow_html=True)
    modo = st.sidebar.radio(
        "Origen:",
        ["Subir archivo .txt", "Usar cercha.txt local"],
        index=0,
        label_visibility="collapsed",
    )

    archivo_subido = None
    if modo == "Subir archivo .txt":
        archivo_subido = st.sidebar.file_uploader(
            "Adjunta tu cercha (.txt)",
            type=["txt"],
            help="Formato con *NUDOS y *BARRAS.",
        )
    else:
        st.sidebar.caption("Usando archivo local: cercha.txt")

    mostrar_colores = st.sidebar.checkbox("Colorear barras por esfuerzo", value=True)
    mostrar_reacciones = st.sidebar.checkbox("Mostrar reacciones en dibujo", value=True)

    st.markdown(f"""
    <div class="hero-cercha">
        <div class="hero-left">
            <div class="hero-icon-box">{SVG_CERCHA_ICON}</div>
            <div>
                <h1>Analizador de Cerchas Planas Isostáticas</h1>
                <p>Resuelve por equilibrio nodal (A·X = b) · Geometría, Esfuerzos Axiales, Reacciones y Verificación Global</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    resultados = None
    nombre_archivo = ""

    if modo == "Subir archivo .txt":
        if archivo_subido is not None:
            nombre_archivo = archivo_subido.name
            with tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="wb") as tmp:
                tmp.write(archivo_subido.getvalue())
                ruta_temp = tmp.name
            try:
                resultados = analizar_cercha(ruta_temp)
            finally:
                if os.path.exists(ruta_temp):
                    os.remove(ruta_temp)
        else:
            st.info(
                "Adjunta un archivo `.txt` en la barra lateral izquierda (o selecciona `Usar cercha.txt local`) para ver los cálculos y la cercha."
            )
    else:
        nombre_archivo = "cercha.txt"
        resultados = analizar_cercha("cercha.txt")

    if resultados is not None:
        if not resultados["exito"]:
            st.error(f"DETENIDO: {resultados['error']} — DICTAMEN: {resultados['dictamen']}")
        else:
            vista = st.session_state.vista_cercha
            st.caption(f"Vista activa desde menú lateral: **{vista}** · Archivo: **{nombre_archivo}**")

            if vista == "Geometría":
                st.markdown('<div class="sec-heading"><span>Geometría de Barras</span></div>', unsafe_allow_html=True)
                render_bloque_geometria(resultados)
                render_grafico_abajo(resultados, mostrar_colores, mostrar_reacciones)

            elif vista == "Barras":
                st.markdown('<div class="sec-heading"><span>Cálculo de las Barras</span></div>', unsafe_allow_html=True)
                render_bloque_barras(resultados)
                render_grafico_abajo(resultados, mostrar_colores, mostrar_reacciones)

            elif vista == "Reacciones":
                st.markdown('<div class="sec-heading"><span>Cálculo de Reacciones</span></div>', unsafe_allow_html=True)
                render_bloque_reacciones(resultados)
                render_grafico_abajo(resultados, mostrar_colores, mostrar_reacciones)

            else:
                tab_eq, tab_geom, tab_barras, tab_reacc = st.tabs([
                    "⚖️ Cálculo de Equilibrio",
                    "📏 Geometría de Barras",
                    "🔩 Cálculo de Barras",
                    "⚓ Cálculo de Reacciones",
                ])

                with tab_eq:
                    st.markdown('<div class="sec-heading"><span>Cálculo de Equilibrio Nodal y Global</span></div>', unsafe_allow_html=True)
                    render_bloque_equilibrio(resultados)

                    col_t1, col_t2 = st.columns([1.35, 1])
                    with col_t1:
                        render_bloque_barras(resultados)
                    with col_t2:
                        render_bloque_reacciones(resultados)

                    render_grafico_abajo(resultados, mostrar_colores, mostrar_reacciones)

                with tab_geom:
                    st.markdown('<div class="sec-heading"><span>Geometría de Barras</span></div>', unsafe_allow_html=True)
                    render_bloque_geometria(resultados)
                    render_grafico_abajo(resultados, mostrar_colores, mostrar_reacciones)

                with tab_barras:
                    st.markdown('<div class="sec-heading"><span>Cálculo de las Barras</span></div>', unsafe_allow_html=True)
                    render_bloque_barras(resultados)
                    render_grafico_abajo(resultados, mostrar_colores, mostrar_reacciones)

                with tab_reacc:
                    st.markdown('<div class="sec-heading"><span>Cálculo de Reacciones</span></div>', unsafe_allow_html=True)
                    render_bloque_reacciones(resultados)
                    render_grafico_abajo(resultados, mostrar_colores, mostrar_reacciones)

            col_d, col_b = st.columns([5, 1])
            with col_d:
                st.markdown(f"""
                <div class="dictamen-bar">
                    <div>✔ &nbsp; DICTAMEN: <span class="dictamen-pill">APROBADO</span> | {resultados['dictamen']} ({nombre_archivo})</div>
                </div>
                """, unsafe_allow_html=True)
            with col_b:
                st.download_button(
                    label="⬇ Exportar CSV",
                    data=construir_csv_resultados(resultados),
                    file_name=f"resultados_{os.path.splitext(nombre_archivo)[0]}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )


# --- PANEL IZQUIERDO PRINCIPAL ---
with st.sidebar:
    st.markdown("""
    <div class="ucacue-brand">
        <div class="ucacue-mark">U</div>
        <div class="ucacue-title">Universidad<br>Católica<br>de Cuenca</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Módulo</div>', unsafe_allow_html=True)
    modulos = ["Fase 1: Cálculo de vigas", "Fase 2: Cálculo de cerchas"]
    modulo_sel = st.radio(
        "Selecciona el módulo:",
        modulos,
        index=modulos.index(st.session_state.modulo_activo),
        label_visibility="collapsed",
    )
    st.session_state.modulo_activo = modulo_sel

# --- BARRA SUPERIOR ---
st.markdown(f"""
<div class="top-utility-bar">
    <div class="top-pill-left">
        <span class="top-pill-dot">▲</span>
        <span>Ingeniería Civil · UCACUE — {st.session_state.modulo_activo}</span>
    </div>
    <div class="top-right-group">
        <span class="status-ready"><span class="status-dot"></span>Sistema Listo</span>
        <span>☀</span>
        <span class="avatar-d">D</span>
    </div>
</div>
""", unsafe_allow_html=True)

# --- RENDER SEGÚN MÓDULO ---
if st.session_state.modulo_activo == "Fase 1: Cálculo de vigas":
    render_fase_1_vigas()
else:
    render_fase_2_cerchas()

# --- PIE DE BARRA LATERAL ---
with st.sidebar:
    st.markdown(f"<div style='margin-top:8px;'>{SVG_CATEDRAL}</div>", unsafe_allow_html=True)
    st.markdown('<div class="sidebar-footer-motto">Formación que<br>construye futuro</div>', unsafe_allow_html=True)