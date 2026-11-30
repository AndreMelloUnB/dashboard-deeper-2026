import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from pathlib import Path
import base64
import re
import urllib.parse

# ── Config ────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Novos Voluntários – Deeper Night 2026",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Palette ───────────────────────────────────────────────────────────────────
VERDE  = "#55583A"
BEGE   = "#F0E8CB"
BEGE2  = "#E8E0C8"
AZUL   = "#6279A6"
TERRA  = "#B5451C"
ESCURO = "#2A1C13"
CLARO  = "#A9C0C2"
PALETA = [VERDE, AZUL, TERRA, CLARO, ESCURO, "#8B9E5A", "#9BB5D6", "#C98B72"]

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown(f"""<style>
  .stApp {{ background-color: {BEGE}; }}

  /* ── Sidebar ── */
  section[data-testid="stSidebar"] {{ background-color: {VERDE}; min-width: 240px; }}
  section[data-testid="stSidebar"] * {{ color: {BEGE} !important; }}
  section[data-testid="stSidebar"] input {{ color: {BEGE} !important; }}
  section[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] {{
    background-color: {TERRA} !important;
  }}

  /* ── KPI Cards ── */
  [data-testid="stMetric"] {{
    background: {BEGE}; border: 1.5px solid {VERDE};
    border-radius: 10px; padding: 14px 16px;
    box-shadow: 0 2px 10px rgba(42,28,19,0.08);
    transition: box-shadow 0.2s, transform 0.2s;
  }}
  [data-testid="stMetric"]:hover {{
    box-shadow: 0 4px 18px rgba(42,28,19,0.14);
    transform: translateY(-1px);
  }}
  [data-testid="stMetricLabel"] p {{
    color: {ESCURO} !important; font-weight: 600; font-size: 0.72rem;
    text-transform: uppercase; letter-spacing: 0.5px;
  }}
  [data-testid="stMetricValue"] {{ color: {VERDE} !important; font-size: 1.7rem !important; font-weight: 800 !important; }}
  [data-testid="stMetricDelta"] svg {{ display: none; }}
  [data-testid="stMetricDelta"] > div {{ color: {VERDE} !important; font-weight: 600; font-size: 0.72rem; }}
  [data-testid="stMetricLabel"] button,
  [data-testid="stMetricLabel"] [data-testid="stTooltipIcon"] {{
    color: {VERDE} !important; opacity: 1 !important;
  }}
  [data-testid="stMetricLabel"] button svg,
  [data-testid="stMetricLabel"] [data-testid="stTooltipIcon"] svg {{
    fill: {VERDE} !important; stroke: {VERDE} !important;
  }}

  /* ── Typography ── */
  h2, h3 {{ color: {VERDE} !important; }}
  h4 {{ color: {ESCURO} !important; font-weight: 600; }}
  hr {{ border: none !important; border-top: 1.5px solid rgba(85,88,58,0.18) !important; margin: 20px 0 !important; }}

  /* ── Tabs ── */
  [data-testid="stTabs"] [role="tablist"] {{ gap: 4px; flex-wrap: wrap; padding-bottom: 6px; align-items: center; }}
  [data-testid="stTabs"] [role="tab"] {{
    background-color: {BEGE}; border: 1.5px solid {VERDE};
    border-radius: 10px; color: {VERDE} !important;
    padding: 7px 16px; line-height: 1.4; font-weight: 600; font-size: 0.8rem;
    box-shadow: 0 2px 10px rgba(42,28,19,0.08);
    transition: box-shadow 0.2s, transform 0.2s;
  }}
  [data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
    background-color: {VERDE}; color: {BEGE} !important;
    box-shadow: 0 4px 18px rgba(85,88,58,0.3);
  }}
  [data-testid="stTabs"] [role="tab"]:hover:not([aria-selected="true"]) {{
    box-shadow: 0 4px 14px rgba(42,28,19,0.14); transform: translateY(-1px);
    background-color: rgba(240,232,203,0.9);
  }}
  [data-testid="stTabsContent"] {{
    background: {BEGE2};
    border-radius: 0 10px 10px 10px;
    padding: 20px !important;
    border: 1px solid rgba(85,88,58,0.15);
    margin-top: 0;
  }}

  /* ── Tab indicator line (remove red bar) ── */
  [data-baseweb="tab-highlight"] {{ display: none !important; }}
  [data-baseweb="tab-border"]    {{ display: none !important; }}
  [data-testid="stTabs"] [role="tab"]     {{ border-bottom: none !important; }}
  [data-testid="stTabs"] [role="tablist"] {{ border-bottom: none !important; }}

  /* ── Expanders ── */
  [data-testid="stExpander"] {{
    border: 1.5px solid rgba(85,88,58,0.28) !important;
    border-radius: 10px !important; margin-bottom: 10px;
    box-shadow: 0 1px 4px rgba(42,28,19,0.05);
    background: rgba(255,255,255,0.45);
  }}
  [data-testid="stExpander"] summary,
  [data-testid="stExpander"] > details > summary {{
    background: {BEGE2} !important;
    color: {ESCURO} !important; font-weight: 700;
    border-radius: 8px 8px 0 0;
    padding: 10px 16px;
  }}
  [data-testid="stExpander"] summary:hover,
  [data-testid="stExpander"] > details > summary:hover {{
    background: rgba(240,232,203,0.9) !important; color: {VERDE} !important;
  }}
  [data-testid="stExpander"] summary p,
  [data-testid="stExpander"] summary span,
  [data-testid="stExpander"] summary div {{ color: {ESCURO} !important; background: transparent !important; }}

  /* ── Sidebar — multiselect e text input consistentes ── */
  section[data-testid="stSidebar"] [data-baseweb="select"] > div:first-child,
  section[data-testid="stSidebar"] [data-baseweb="input"] > div {{
    background-color: rgba(240,232,203,0.14) !important;
    border-color: rgba(240,232,203,0.4) !important;
    border-radius: 6px !important;
  }}
  section[data-testid="stSidebar"] [data-baseweb="select"] input,
  section[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="input"],
  section[data-testid="stSidebar"] [data-baseweb="input"] input {{
    background: transparent !important; color: {BEGE} !important;
  }}
  section[data-testid="stSidebar"] input::placeholder {{
    color: rgba(240,232,203,0.6) !important;
  }}

  /* ── Volunteer table ── */
  .vol-table {{
    width: 100%; border-collapse: collapse;
    font-size: 0.82rem; font-family: sans-serif;
  }}
  .vol-table th {{
    background-color: {VERDE}; color: {BEGE};
    padding: 9px 12px; text-align: left;
    white-space: nowrap; position: sticky; top: 0; z-index: 10;
    font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px;
  }}
  .vol-table td {{
    padding: 7px 12px; border-bottom: 1px solid {BEGE2};
    vertical-align: top; color: {ESCURO};
  }}
  .vol-table tr:nth-child(even) {{ background-color: rgba(240,232,203,0.6); }}
  .vol-table tr:hover {{ background-color: rgba(85,88,58,0.08); transition: background 0.15s; }}
  .nome-link {{ color: {ESCURO} !important; text-decoration: underline; font-weight: 500; }}
  .nome-link:hover {{ color: {AZUL} !important; }}
  .nome-alerta {{ color: {TERRA} !important; font-weight: 700; text-decoration: underline; }}
  .nome-alerta:hover {{ color: {TERRA} !important; opacity: 0.82; }}
  .area-sim {{
    background-color: {VERDE}; color: white;
    padding: 2px 8px; border-radius: 10px;
    font-size: 0.72rem; white-space: nowrap; font-weight: 600;
  }}
  .area-nao {{ color: {CLARO}; font-size: 0.72rem; }}
  .wa-link {{ color: {AZUL}; text-decoration: none; }}
  .wa-link:hover {{ text-decoration: underline; }}
  .table-wrap {{
    overflow-x: auto; overflow-y: auto; max-height: 520px;
    border: 1.5px solid rgba(85,88,58,0.3); border-radius: 8px;
    box-shadow: 0 2px 8px rgba(42,28,19,0.06);
  }}
  .text-cell {{ max-width: 300px; white-space: normal; word-break: break-word; }}

  /* ── Chart cards ── */
  [data-testid="stPlotlyChart"] {{
    background: {BEGE};
    border: 1.5px solid {VERDE};
    border-radius: 10px; padding: 8px 6px;
    box-shadow: 0 2px 10px rgba(42,28,19,0.08);
    transition: box-shadow 0.2s, transform 0.2s;
    margin-bottom: 6px;
  }}
  [data-testid="stPlotlyChart"]:hover {{
    box-shadow: 0 4px 18px rgba(42,28,19,0.14);
    transform: translateY(-1px);
  }}

  /* ── Responsive ── */
  @media (max-width: 768px) {{
    [data-testid="stMetricValue"] {{ font-size: 1.3rem !important; }}
    [data-testid="stTabs"] [role="tab"] {{ font-size: 0.72rem; padding: 4px 10px; }}
    .vol-table {{ font-size: 0.75rem; }}
  }}
</style>""", unsafe_allow_html=True)

# ── RA Coordinates (DF + entorno) ─────────────────────────────────────────────
RA_COORDS = {
    "Asa Norte": (-15.753, -47.882),
    "Asa Sul": (-15.822, -47.916),
    "Asa Norte / Formosa-Go": (-15.753, -47.882),
    "Gama": (-16.014, -48.065),
    "Taguatinga": (-15.831, -48.054),
    "Samambaia": (-15.879, -48.095),
    "Samambaia Norte": (-15.864, -48.090),
    "Recanto Das Emas": (-15.912, -48.065),
    "Riacho Fundo": (-15.869, -47.990),
    "Riacho Fundo Ii": (-15.886, -48.015),
    "Cruzeiro": (-15.783, -47.952),
    "Cruzeiro Novo": (-15.795, -47.950),
    "Sobradinho": (-15.653, -47.787),
    "Sobradinho 2": (-15.627, -47.773),
    "Planaltina": (-15.617, -47.637),
    "Arapoanga": (-15.573, -47.608),
    "Park Way": (-15.882, -47.980),
    "Varjão": (-15.714, -47.882),
    "Ceilândia": (-15.820, -48.108),
    "Brazlândia": (-15.676, -48.202),
    "Lago Norte": (-15.726, -47.847),
    "Lago Sul": (-15.839, -47.873),
    "Sudoeste": (-15.793, -47.930),
    "Núcleo Bandeirante": (-15.869, -47.964),
    "Guará": (-15.818, -47.979),
    "Itapoã": (-15.698, -47.790),
    "Novo Gama": (-16.054, -48.038),
    "Novo Gama - Go (Entorno)": (-16.054, -48.038),
    "Luziânia": (-16.252, -47.950),
    "Luziânia/Go": (-16.252, -47.950),
    "Formosa": (-15.541, -47.337),
    "Valparaíso": (-16.072, -47.993),
    "Águas Claras": (-15.839, -48.025),
    "Vicente Pires": (-15.847, -48.040),
    "Arniqueira": (-15.837, -48.055),
    "Arniqueiras": (-15.837, -48.055),
    "Setor De Mansões De Sobradinho": (-15.645, -47.783),
    "São Sebastião": (-15.902, -47.785),
    "Jardim Botânico": (-15.869, -47.834),
    "Sol Nascente": (-15.797, -48.139),
}

def get_coords(ra):
    if ra in RA_COORDS:
        return RA_COORDS[ra]
    ra_low = ra.lower()
    for key, coords in RA_COORDS.items():
        if key.lower() in ra_low or ra_low.startswith(key.lower()):
            return coords
    return (None, None)

# ── Helpers ───────────────────────────────────────────────────────────────────
def normalize_wa(raw):
    if pd.isna(raw) or str(raw).strip() in ('', 'nan', 'None'):
        return ("—", "#")
    digits = re.sub(r'\D', '', str(raw))
    if digits.startswith("55") and len(digits) > 11:
        digits = digits[2:]
    if len(digits) == 10:
        digits = digits[:2] + "9" + digits[2:]
    if len(digits) == 11:
        display = f"({digits[:2]}) {digits[2:7]}-{digits[7:]}"
        return (display, f"https://wa.me/55{digits}")
    return (str(raw).strip(), "#")

def norm_sim_nao(val):
    if pd.isna(val):
        return "Não"
    s = str(val).strip().lower()
    neg = ('não', 'nao', 'no momento n', 'não, som', 'não soment')
    if any(s.startswith(x) for x in neg):
        return "Não"
    if any(s.startswith(x) for x in ('sim', 'siim', 'acredito', 'tenho', 'em boa',
                                       'apenas', 'lidero', 'conjunto', 'participo',
                                       'ministerio', 'culto', 'atualmente',
                                       'existe', 'sou', 'meus', 'marcelo', 'lucas',
                                       'frequento', 'una org')):
        return "Sim"
    return "Sim" if len(s) > 15 else "Não informado"

def safe_str(val):
    if pd.isna(val) or str(val) in ('nan', 'None', '<NA>'):
        return "—"
    return str(val).strip()

# ── Google Sheets URL ─────────────────────────────────────────────────────────
SHEETS_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vTDyaOuEa2PnlvTtWHDOe9JJvvVyiEBaSRr87cjFoj4dPXkNyziCJt62pUODjkyhuzXS6CGNSBmlbF_"
    "/pub?output=xlsx"
)
SHEETS_VIEW_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vTDyaOuEa2PnlvTtWHDOe9JJvvVyiEBaSRr87cjFoj4dPXkNyziCJt62pUODjkyhuzXS6CGNSBmlbF_"
    "/pub"
)

AREA_COLS   = ["Quer_Louvor","Quer_Midia","Quer_Integracao","Quer_Intercessao","Quer_Artes"]
AREA_LABELS = {
    "Quer_Louvor":     "Louvor",
    "Quer_Midia":      "Mídia",
    "Quer_Integracao": "Integração",
    "Quer_Intercessao":"Intercessão",
    "Quer_Artes":      "Artes",
}

# ── Data ──────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_data():
    df = pd.read_excel(SHEETS_URL, engine="openpyxl")
    cols = list(df.columns)

    col_map = {
        0: "Timestamp",    1: "Acordo",      2: "Nome",         3: "Instagram",
        4: "Email",        5: "Nascimento",   6: "WhatsApp_Raw", 7: "RA",
        8: "Estuda",       9: "Curso",       10: "Semestre",    11: "Quintas",
       12: "Turno",       13: "Religiao",    14: "Graca_Deus",  15: "Quem_Deus",
       16: "Dons_Espirito",17: "Biblia_Princ",18: "Igreja",     19: "Pastor",
       20: "Celula",      21: "Lider",       22: "Serve_Igreja",23: "Tempo_Igreja",
       24: "Relacao_Deus",25: "Conhece_Deeper",26:"Foi_Reuniao",27: "Como_Conheceu",
       28: "Foi_Voluntario",29:"O_Que_Volunt",30:"Por_Que_Deeper",31:"Expectativas",
       32: "Quer_Louvor", 33: "O_Que_Toca",  34: "Leva_Instrumento",
       35: "Quer_Midia",  36: "Areas_Midia", 37: "Criativo",    38: "Ja_Midias",
       39: "Softwares",   40: "Fluxo_Trab",  41: "Cumpre_Prazos",
       42: "Quer_Integracao",43:"Gosta_Servir",44:"Como_Serve",45:"Proativo",
       46: "Logistica",   47: "Trab_Manuais",48: "Chegar_Cedo", 49: "Ideia_Criativa",
       50: "Quer_Intercessao",51:"Rel_Biblia",52:"Rel_Espirito",
       53: "Quer_Artes",  54: "Como_Expressa",55:"Arte_Espirit",56:"Arte_Evang",
       57: "Arte_Biblica",
    }
    rename = {cols[i]: name for i, name in col_map.items() if i < len(cols)}
    df.rename(columns=rename, inplace=True)

    # Normalize RA
    df["RA"] = (df["RA"].astype(str).str.strip().str.title()
                .str.replace(r"\s*[-–]\s*(Df|DF)\s*$", "", regex=True).str.strip())

    # WhatsApp
    wa = df["WhatsApp_Raw"].apply(normalize_wa)
    df["WA_Display"] = wa.apply(lambda x: x[0])
    df["WA_Link"]    = wa.apply(lambda x: x[1])

    def _msg_link(row):
        link = row["WA_Link"]
        if link == "#": return "#"
        first = str(row["Nome"]).split()[0] if pd.notna(row["Nome"]) else ""
        msg = (f"Oiii, {first}. Tudo bem? Faço parte da liderança do Deeper "
               f"e estou aqui para saber mais sobre você! Vamos marcar a entrevista?")
        return f"{link}?text={urllib.parse.quote(msg)}"
    df["WA_MsgLink"] = df.apply(_msg_link, axis=1)

    # Normalize mixed Sim/Não columns
    for col in ("Celula","Lider","Conhece_Deeper","Foi_Reuniao","Dons_Espirito",
                "Serve_Igreja","Quintas"):
        if col in df.columns:
            df[col + "_N"] = df[col].apply(norm_sim_nao)

    # Count areas
    df["N_Areas"] = df[AREA_COLS].apply(lambda row: (row == "Sim").sum(), axis=1)

    # Map coords
    coords = df["RA"].apply(get_coords)
    df["lat"] = coords.apply(lambda c: c[0])
    df["lon"] = coords.apply(lambda c: c[1])

    return df

df_full = load_data()
last_update = datetime.now().strftime("%d/%m/%Y %H:%M")

# ── Logo ──────────────────────────────────────────────────────────────────────
logo_path = Path(__file__).parent / "logo" / "LOGO_DEEPER branca.png"
logo_b64 = ""
if logo_path.exists():
    logo_b64 = base64.b64encode(logo_path.read_bytes()).decode()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    if logo_b64:
        st.markdown(
            f'<img src="data:image/png;base64,{logo_b64}" '
            f'style="width:100%;max-width:200px;display:block;margin:0 auto 20px;"/>',
            unsafe_allow_html=True,
        )
    st.markdown(f"<h3 style='color:{BEGE};margin-top:0;'>Filtros</h3>", unsafe_allow_html=True)

    sel_areas = st.multiselect(
        "Área de atuação",
        options=list(AREA_LABELS.keys()),
        format_func=lambda x: AREA_LABELS[x],
    )
    _all_names = [None] + sorted(df_full["Nome"].dropna().astype(str).unique().tolist())
    name_search = st.selectbox(
        "Buscar por nome",
        options=_all_names,
        format_func=lambda x: "— Todos os voluntários —" if x is None else x,
    )

    st.markdown(f"<hr style='border-color:{BEGE};opacity:0.25;margin:16px 0;'/>",
                unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{CLARO};font-size:0.72rem;line-height:1.5;'>"
        f"Atualização automática a cada 5 min<br/>Última leitura: {last_update}</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<a href='{SHEETS_VIEW_URL}' target='_blank' "
        f"style='color:{CLARO};font-size:0.72rem;text-decoration:underline;'>"
        f"Abrir planilha original ↗</a>",
        unsafe_allow_html=True,
    )

# ── Filters ───────────────────────────────────────────────────────────────────
df = df_full.copy()
if sel_areas:
    mask = pd.Series(False, index=df.index)
    for a in sel_areas:
        mask = mask | (df[a] == "Sim")
    df = df[mask]
if name_search:
    df = df[df["Nome"] == name_search]

# ── Header ────────────────────────────────────────────────────────────────────
logo_img = (f'<img src="data:image/png;base64,{logo_b64}" style="height:54px;object-fit:contain;"/>'
            if logo_b64 else "")
st.markdown(f"""
<div style="background:linear-gradient(135deg,{VERDE} 0%,#3d4028 100%);
            padding:20px 28px;border-radius:12px;
            display:flex;align-items:center;gap:20px;margin-bottom:20px;
            box-shadow:0 4px 16px rgba(42,28,19,0.18);">
  {logo_img}
  <div style="flex:1;">
    <h1 style="color:{BEGE};margin:0;font-size:1.5rem;font-weight:800;letter-spacing:-0.5px;line-height:1.1;">
      Novos Volunt&aacute;rios
    </h1>
    <p style="color:{CLARO};margin:5px 0 0;font-size:0.78rem;letter-spacing:0.8px;text-transform:uppercase;">
      Atualizado {last_update}
    </p>
  </div>
  <div style="text-align:right;border-left:1px solid rgba(169,192,194,0.3);padding-left:20px;">
    <div style="color:{BEGE};font-size:2.2rem;font-weight:800;line-height:1;">{len(df)}</div>
    <div style="color:{CLARO};font-size:0.72rem;text-transform:uppercase;letter-spacing:0.5px;">
      de {len(df_full)} exibidos
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Shared helpers ────────────────────────────────────────────────────────────
def kpi_row(d):
    n = len(d)
    nq = int((d["Quintas"] == "Sim").sum())
    nl = int((d["Quer_Louvor"] == "Sim").sum())
    nm = int((d["Quer_Midia"] == "Sim").sum())
    ni = int((d["Quer_Integracao"] == "Sim").sum())
    nc = int((d["Quer_Intercessao"] == "Sim").sum())
    na = int((d["Quer_Artes"] == "Sim").sum())
    c = st.columns(7)
    c[0].metric("Total",      n,  help="Total de voluntários com os filtros aplicados")
    c[1].metric("Quintas",    nq, help="Disponíveis para servir às quintas-feiras")
    c[2].metric("Louvor",     nl, help="Interessados na área de Louvor")
    c[3].metric("Mídia",      nm, help="Interessados na área de Mídia")
    c[4].metric("Integração", ni, help="Interessados na área de Integração")
    c[5].metric("Intercessão",nc, help="Interessados na área de Intercessão")
    c[6].metric("Artes",      na, help="Interessados na área de Artes")
    return nl, nm, ni, nc, na

def sim_nao_bar(d, col, title, norm=False):
    src = col + "_N" if norm and (col + "_N") in d.columns else col
    if src not in d.columns or len(d) == 0:
        return go.Figure()
    counts = d[src].value_counts().reset_index()
    counts.columns = ["Resposta", "n"]
    color_map = {"Sim": VERDE, "Não": TERRA, "Não informado": CLARO}
    fig = px.bar(counts, x="Resposta", y="n", color="Resposta",
                 color_discrete_map=color_map, text="n", title=title)
    fig.update_traces(textposition="outside")
    fig.update_layout(
        plot_bgcolor=BEGE, paper_bgcolor=BEGE, font_color=ESCURO,
        showlegend=False, xaxis_title="", yaxis_title="",
        yaxis=dict(showgrid=False, showticklabels=False),
        margin=dict(l=0, r=0, t=38, b=0), height=230,
        title=dict(x=0.5, font=dict(color=VERDE, size=12)),
    )
    return fig

def vc_bar(d, col, title, colors=None, orient="h"):
    if col not in d.columns or len(d) == 0:
        return go.Figure()
    vc = d[col].value_counts().reset_index()
    vc.columns = ["cat", "n"]
    c_seq = colors or [AZUL]
    if orient == "h":
        fig = px.bar(vc, y="cat", x="n", orientation="h", text="n",
                     color_discrete_sequence=c_seq, title=title)
        fig.update_traces(textposition="outside")
        fig.update_layout(
            plot_bgcolor=BEGE, paper_bgcolor=BEGE, font_color=ESCURO,
            xaxis=dict(showgrid=False, showticklabels=False),
            yaxis=dict(automargin=True, tickfont=dict(color=ESCURO, size=12)),
            xaxis_title="", yaxis_title="",
            margin=dict(l=10, r=60, t=38, b=0), height=230,
            title=dict(x=0.5, font=dict(color=VERDE, size=12)),
        )
    else:
        fig = px.bar(vc, x="cat", y="n", text="n",
                     color_discrete_sequence=c_seq, title=title)
        fig.update_traces(textposition="outside")
        fig.update_layout(
            plot_bgcolor=BEGE, paper_bgcolor=BEGE, font_color=ESCURO,
            yaxis=dict(showgrid=False, showticklabels=False),
            xaxis_title="", yaxis_title="",
            margin=dict(l=0, r=0, t=38, b=0), height=230,
            title=dict(x=0.5, font=dict(color=VERDE, size=12)),
        )
    return fig

def donut(d, col, title, colors=None, norm=False):
    src = col + "_N" if norm and (col + "_N") in d.columns else col
    if src not in d.columns or len(d) == 0:
        return go.Figure()
    vc = d[src].value_counts().reset_index()
    vc.columns = ["cat", "n"]
    c_seq = colors or PALETA
    fig = px.pie(vc, names="cat", values="n", hole=0.48,
                 color_discrete_sequence=c_seq, title=title)
    fig.update_traces(textinfo="label+value", textfont_size=11)
    fig.update_layout(
        plot_bgcolor=BEGE, paper_bgcolor=BEGE, font_color=ESCURO,
        showlegend=False, margin=dict(l=0, r=0, t=38, b=0), height=230,
        title=dict(x=0.5, font=dict(color=VERDE, size=12)),
    )
    return fig

def html_table(d, columns: dict):
    """Render custom HTML table. columns = {col: header}"""
    thead = "".join(f"<th>{h}</th>" for h in columns.values())
    rows = ""
    for _, row in d.iterrows():
        tds = ""
        for col in columns:
            val = row.get(col, None)
            sv  = safe_str(val)
            if col == "Nome":
                link = safe_str(row.get("WA_MsgLink", row.get("WA_Link", "#")))
                alerta = row.get("N_Areas", 0) > 2
                title_attr = ' title="Inscrito em mais de 2 areas"' if alerta else ""
                css = "nome-alerta" if alerta else "nome-link"
                if link != "#":
                    tds += f'<td><a class="{css}" href="{link}" target="_blank"{title_attr}>{sv}</a></td>'
                else:
                    tds += f'<td><span class="{css}"{title_attr}>{sv}</span></td>'
            elif col == "WA_Display":
                link = safe_str(row.get("WA_MsgLink", row.get("WA_Link", "#")))
                tds += f'<td><a class="wa-link" href="{link}" target="_blank">{sv}</a></td>'
            elif col in AREA_COLS:
                if val == "Sim":
                    tds += f'<td><span class="area-sim">✓</span></td>'
                else:
                    tds += f'<td><span class="area-nao">–</span></td>'
            else:
                tds += f'<td><span class="text-cell">{sv}</span></td>'
        rows += f"<tr>{tds}</tr>"
    return (f'<div class="table-wrap"><table class="vol-table">'
            f'<thead><tr>{thead}</tr></thead><tbody>{rows}</tbody></table></div>')

def section_header(title, subtitle=None):
    sub = (f"<span style='font-size:0.75rem;color:{CLARO};margin-left:10px;'>{subtitle}</span>"
           if subtitle else "")
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:10px;margin:16px 0 10px;'>"
        f"  <div style='width:4px;height:22px;background:{VERDE};border-radius:2px;flex-shrink:0;'></div>"
        f"  <span style='color:{VERDE};font-weight:700;font-size:1rem;'>{title}</span>{sub}"
        f"</div>",
        unsafe_allow_html=True,
    )

# ═══ TABS ════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "Visão Geral",
    "Dados",
    "Sobre Você",
    "Rel. com Deus",
    "Rel. com a Igreja",
    "Você e o Deeper",
    "Perguntas da Área",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 – VISÃO GERAL
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    nl, nm, ni, nc, na = kpi_row(df)
    st.markdown("---")

    col_a, col_m = st.columns([1, 1.3])

    with col_a:
        section_header("Áreas de Atuação")
        df_areas = pd.DataFrame({
            "Área": ["Louvor", "Mídia", "Integração", "Intercessão", "Artes"],
            "n":    [nl, nm, ni, nc, na],
        }).sort_values("n", ascending=True)
        fig_a = px.bar(df_areas, x="n", y="Área", orientation="h",
                       text="n", color_discrete_sequence=[VERDE])
        fig_a.update_traces(textposition="outside")
        fig_a.update_layout(
            plot_bgcolor=BEGE, paper_bgcolor=BEGE, font_color=ESCURO,
            xaxis=dict(showgrid=False, showticklabels=False),
            yaxis=dict(automargin=True, tickfont=dict(color=ESCURO, size=12)),
            xaxis_title="", yaxis_title="",
            margin=dict(l=10, r=60, t=10, b=10), height=270,
        )
        st.plotly_chart(fig_a, use_container_width=True)

    with col_m:
        section_header("Mapa de Voluntários")
        df_map = df.dropna(subset=["lat", "lon"])
        if len(df_map) > 0:
            ra_agg = (df_map.groupby(["RA", "lat", "lon"])
                      .size().reset_index(name="Voluntários"))
            fig_map = px.scatter_map(
                ra_agg, lat="lat", lon="lon", size="Voluntários",
                hover_name="RA",
                hover_data={"Voluntários": True, "lat": False, "lon": False},
                zoom=8.5, center={"lat": -15.80, "lon": -47.95},
                map_style="open-street-map",
                color_discrete_sequence=[TERRA],
                size_max=38, opacity=0.80,
            )
            fig_map.update_layout(
                paper_bgcolor=BEGE,
                margin=dict(l=0, r=0, t=10, b=0), height=300,
            )
            st.plotly_chart(fig_map, use_container_width=True)
            sem_mapa = len(df) - len(df_map)
            if sem_mapa:
                st.caption(f"⚠️ {sem_mapa} voluntário(s) com RA não mapeado.")
        else:
            st.info("Nenhum RA mapeado nos filtros atuais.")

    st.markdown("---")

    # Perfil acadêmico + quintas + religião
    section_header("Perfil Acadêmico")
    c1, c2, c3 = st.columns(3)
    with c1:
        ec = df["Estuda"].value_counts().reset_index()
        ec.columns = ["Instituição", "n"]
        fig = px.pie(ec, names="Instituição", values="n",
                     color_discrete_sequence=PALETA, hole=0.45, title="Onde estuda")
        fig.update_traces(textinfo="label+percent", textfont_size=10)
        fig.update_layout(paper_bgcolor=BEGE, plot_bgcolor=BEGE, font_color=ESCURO,
                          showlegend=False, margin=dict(l=0,r=0,t=38,b=0), height=240,
                          title=dict(x=0.5, font=dict(color=VERDE,size=12)))
        c1.plotly_chart(fig, use_container_width=True)
    with c2:
        sem = pd.to_numeric(df["Semestre"], errors="coerce").dropna().astype(int)
        sc = sem.value_counts().sort_index().reset_index()
        sc.columns = ["Semestre", "n"]
        fig = px.bar(sc, x="Semestre", y="n", text="n",
                     color_discrete_sequence=[AZUL], title="Semestre atual")
        fig.update_traces(textposition="outside")
        fig.update_layout(paper_bgcolor=BEGE, plot_bgcolor=BEGE, font_color=ESCURO,
                          yaxis=dict(showgrid=False, showticklabels=False),
                          xaxis_title="", yaxis_title="",
                          margin=dict(l=0,r=0,t=38,b=0), height=240,
                          title=dict(x=0.5, font=dict(color=VERDE,size=12)))
        c2.plotly_chart(fig, use_container_width=True)
    with c3:
        st.plotly_chart(donut(df, "Turno", "Turno do curso"), use_container_width=True)

    st.markdown("---")
    c4, c5 = st.columns([1, 1.5])
    with c4:
        st.plotly_chart(donut(df, "Quintas", "Disponibilidade às quintas",
                              colors=[VERDE, TERRA]), use_container_width=True)
    with c5:
        st.plotly_chart(vc_bar(df, "Religiao", "Religião", colors=[AZUL]),
                        use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 – DADOS
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    section_header("Dados")
    table_cols = {
        "Nome":             "Nome",
        "Email":            "Email",
        "WA_Display":       "WhatsApp",
        "RA":               "RA",
        "Estuda":           "Instituição",
        "Quintas":          "Quintas",
        "Igreja":           "Igreja",
        "Quer_Louvor":      "Louvor",
        "Quer_Midia":       "Mídia",
        "Quer_Integracao":  "Integração",
        "Quer_Intercessao": "Intercessão",
        "Quer_Artes":       "Artes",
    }
    st.markdown(html_table(df, table_cols), unsafe_allow_html=True)
    st.markdown(f"<p style='color:{ESCURO};font-size:0.75rem;margin-top:6px;opacity:0.6;'>"
                f"{len(df)} de {len(df_full)} voluntários</p>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{ESCURO};font-size:0.75rem;margin-top:12px;border-top:1px solid rgba(85,88,58,0.2);"
        f"padding-top:10px;opacity:0.75;'>"
        f"<strong style='color:{TERRA};'>Nomes em vermelho</strong> indicam voluntários inscritos "
        f"em <strong>mais de 2 áreas</strong> simultaneamente. "
        f"Todos os nomes são links diretos para o WhatsApp do voluntário (com mensagem de entrevista pré-preenchida).</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='margin-top:14px;'>"
        f"<a href='{SHEETS_VIEW_URL}' target='_blank' "
        f"style='color:{AZUL};font-size:0.8rem;text-decoration:underline;font-weight:600;'>"
        f"Abrir planilha original no Google Sheets ↗</a></p>",
        unsafe_allow_html=True,
    )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 – SOBRE VOCÊ
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    section_header("Dados Pessoais")
    st.markdown(html_table(df, {
        "Nome":       "Nome",
        "Nascimento": "Nascimento",
        "RA":         "RA (Moradia)",
        "Estuda":     "Onde estuda",
        "Curso":      "Curso",
        "Semestre":   "Semestre",
        "Turno":      "Turno",
        "Religiao":   "Religião",
        "Quintas":    "Disponível quintas",
        "Instagram":  "Instagram",
    }), unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 – RELACIONAMENTO COM DEUS
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    section_header("Respostas Abertas")
    st.markdown(html_table(df, {
        "Nome":         "Nome",
        "Graca_Deus":   "O que é a graça de Deus?",
        "Quem_Deus":    "Quem é Deus para você?",
        "Dons_Espirito":"Crê nos dons?",
        "Biblia_Princ": "Bíblia e princípios",
        "Relacao_Deus": "Ora e lê a Bíblia?",
    }), unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 – RELACIONAMENTO COM A IGREJA
# ══════════════════════════════════════════════════════════════════════════════
with tab5:
    section_header("Dados da Igreja")
    st.markdown(html_table(df, {
        "Nome":        "Nome",
        "Igreja":      "Igreja",
        "Pastor":      "Pastor",
        "Celula":      "Participa de célula?",
        "Lider":       "Tem líder?",
        "Serve_Igreja":"Serve na igreja?",
        "Tempo_Igreja":"Tempo na igreja",
    }), unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 6 – VOCÊ E O DEEPER
# ══════════════════════════════════════════════════════════════════════════════
with tab6:
    section_header("Respostas Abertas")
    st.markdown(html_table(df, {
        "Nome":           "Nome",
        "Conhece_Deeper": "Conhece o Deeper?",
        "Foi_Reuniao":    "Já foi à reunião?",
        "Como_Conheceu":  "Como conheceu?",
        "Foi_Voluntario": "Já foi voluntário?",
        "O_Que_Volunt":   "O que é voluntariado?",
        "Por_Que_Deeper": "Por que quer servir?",
        "Expectativas":   "Expectativas",
        "Ideia_Criativa": "Ideia criativa para o Deeper",
    }), unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 7 – PERGUNTAS DA ÁREA
# ══════════════════════════════════════════════════════════════════════════════
with tab7:
    area_defs = {
        "Louvor": {
            "col": "Quer_Louvor",
            "table": {
                "Nome":            "Nome",
                "Quer_Louvor":     "Quer servir?",
                "O_Que_Toca":      "O que toca?",
                "Leva_Instrumento":"Leva instrumento?",
            },
        },
        "Mídia": {
            "col": "Quer_Midia",
            "table": {
                "Nome":        "Nome",
                "Quer_Midia":  "Quer servir?",
                "Areas_Midia": "Áreas de mídia",
                "Criativo":    "É criativo?",
                "Ja_Midias":   "Já trabalhou com mídias?",
                "Softwares":   "Softwares",
                "Fluxo_Trab":  "Fluxo de trabalho ideal",
                "Cumpre_Prazos":"Cumpre prazos?",
            },
        },
        "Integração": {
            "col": "Quer_Integracao",
            "table": {
                "Nome":          "Nome",
                "Quer_Integracao":"Quer servir?",
                "Gosta_Servir":  "Gosta de servir?",
                "Como_Serve":    "Como serve no dia a dia?",
                "Proativo":      "É proativo?",
                "Logistica":     "Quer logística?",
                "Trab_Manuais":  "Trabalhos manuais?",
                "Chegar_Cedo":   "Pode chegar cedo?",
            },
        },
        "Intercessão": {
            "col": "Quer_Intercessao",
            "table": {
                "Nome":            "Nome",
                "Quer_Intercessao":"Quer servir?",
                "Rel_Biblia":      "Relação com a Bíblia",
                "Rel_Espirito":    "Relação com o Espírito Santo",
            },
        },
        "Artes": {
            "col": "Quer_Artes",
            "table": {
                "Nome":          "Nome",
                "Quer_Artes":    "Quer servir?",
                "Como_Expressa": "Como se expressa?",
                "Arte_Espirit":  "Arte e espiritualidade",
                "Arte_Evang":    "Arte na evangelização",
                "Arte_Biblica":  "Expressão artística bíblica",
            },
        },
    }

    # Which areas to show
    area_map_inv = {v: k for k, v in AREA_LABELS.items()}
    label_to_name = {"Quer_Louvor":"Louvor","Quer_Midia":"Mídia",
                     "Quer_Integracao":"Integração","Quer_Intercessao":"Intercessão",
                     "Quer_Artes":"Artes"}
    show_areas = [label_to_name[a] for a in sel_areas] if sel_areas else list(area_defs.keys())

    for area_name in show_areas:
        sec = area_defs[area_name]
        df_area = df[df[sec["col"]] == "Sim"]
        expanded = bool(sel_areas)

        with st.expander(f"{area_name} — {len(df_area)} voluntários", expanded=expanded):
            if len(df_area) == 0:
                st.info("Nenhum voluntário nesta área com os filtros aplicados.")
                continue
            st.markdown(html_table(df_area, sec["table"]), unsafe_allow_html=True)
