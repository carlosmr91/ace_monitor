# -*- coding: utf-8 -*-
"""
Created on Thu Feb 25 16:54:21 2026

@author: juan.melendez
"""

# ============================================================
# 00) CONFIGURACIÓN (constantes del proyecto)
# ============================================================

CONFIG = {
    "cols": {
        "date": "FECHA",
        "well": "TERMINACION",
        "mes_act": "MESES ACTIVO",
        
        "qbd": "BRUTO DIARIO bpd",
        "qod": "NETA DIARIA bpd",
        "qwd": "AGUA DIARIA bpd",
        "qgd": "GAS DIARIO pcd",
        "rgad": "RGA pcb",
        
        "qbm": "BRUTO MENSUAL bbl",
        "qom": "ACEITE MENSUAL bbl",
        "qwm": "AGUA MENSUAL bbl",
        "qgm": "GAS MENSUAL cf",
        
        "nbd": "BRUTO ACUM Mbbl",
        "nod": "NETA ACUM Mbbl",
        "nwd": "AGUA ACUM Mbbl",
        "ngd": "GAS ACUM MMpc",
        
        "yac": "YACIMIENTO",
        "campo": "CAMPO",
        "lat": "XCOOR",
        "lon": "YCOOR",
        "campana":"CAMPANA",
        "arqu_pozo":"ARQU_POZO",
        
        "fecha": "FECHA",
        "pdp_aceite": "PDP_ACEITE",
        "pdnp_aceite": "PDNP_ACEITE",
        "pnd_aceite": "PND_ACEITE",
        "pb_aceite": "PB_ACEITE",
        "po_aceite": "PO_ACEITE",
        
        "pdp_gas": "PDP_GAS",
        "pdnp_gas": "PDNP_GAS",
        "pnd_gas": "PND_GAS",
        "pb_gas": "PB_GAS",
        "po_gas": "PO_GAS",
        
        "pdp_agua": "PDP_AGUA",
        "pdnp_agua": "PDNP_AGUA",
        "pnd_agua": "PND_AGUA",
        "pb_agua": "PB_AGUA",
        "po_agua": "PO_AGUA",

    },
    "files": {
        "prod": "ACE_OFM_DPROD_ENE26.csv",
        "wells": "ACE_OFM_DGENE_DIC25_PY.csv",
        "pat": "ACE_PAT25.csv",
        
    },
    "cat_campos": {
        "ALTAMIRA",
        "LIMON",
        "CACALILAO",
        "CORCOVADO",
        "EBANO CHAPACAO",
    }
}


C = CONFIG["cols"]

# ============================================================
# 01) IMPORTS + CONFIG STREAMLIT
# ============================================================

import os
import re
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go

# Debe ser el primer comando Streamlit (se protege por si es multipage)
try:
    st.set_page_config(page_title="ACE - Producción Oficial",
                       layout="wide",
                       initial_sidebar_state="expanded")
except Exception:
    pass

# ============================================================
# 02) FUNCIONES - HELPERS
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#CONFIRMA LA EXISTENCIA DEL ARCHIVO EN LA RUTA
#Busca primero en ./data y si no existe, en la carpeta del script.
def resolve_path(filename: str) -> str:

    p1 = os.path.join(BASE_DIR, "data", filename)
    if os.path.exists(p1):
        return p1
    p2 = os.path.join(BASE_DIR, filename)
    if os.path.exists(p2):
        return p2
    raise FileNotFoundError(f"No se encontró el archivo:\n- {p1}\n- {p2}")


#DETECTA EL TIPO DE SEPARADOR UTILIZADO EN LOS ARCHIVOS ORIGEN, ASI COMO DETECTAR ENCODING Y LIMPIAR COLUMNAS, GENERA EL DF ORIGEN
def read_table(path: str) -> pd.DataFrame:
    for sep in [",", ";", "\t", "|"]:
        try:
            df = pd.read_csv(path, sep=sep, encoding="utf-8", engine="python")
            if df.shape[1] > 3:  # heurística mínima
                break
        except UnicodeDecodeError:
            df = pd.read_csv(path, sep=sep, encoding="latin-1", engine="python")
            if df.shape[1] > 3:
                break
            
            if df.shape[1] <= 3:
                raise ValueError("No se pudo detectar correctamente el separador.")

    df.columns = [re.sub(r"\s+", " ", str(c).replace("\ufeff", "").strip()) for c in df.columns]
    return df


#VALIDA LA EXISTENCIA DE LAS COLUMNAS REQUERIDAS, SI FALTAN LANZA UN ERROR CON DIAGNÓSTICO
def ensure_columns(df: pd.DataFrame, cols: list[str]) -> None:

    missing = [c for c in cols if c not in df.columns]
    if missing:
        detected = ", ".join(df.columns[:60])
        raise ValueError(
            "Faltan columnas requeridas: "
            f"{missing}\n\nColumnas detectadas (primeras 60):\n{detected}"
        )
        

# ============================================================
# 2.5) CARGA DE IMAGEN (HEADER CON 2 LOGOS)
# ============================================================

import base64, mimetypes
import streamlit.components.v1 as components

def data_uri(path: str) -> str:
    mime, _ = mimetypes.guess_type(path)
    mime = mime or "application/octet-stream"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{b64}"

bg_uri    = data_uri("dep_im.png")
left_uri  = data_uri("dep_logo.png")
right_uri = data_uri("ds_logo.png")

header_html = f"""
<style>
.custom-header {{
  position: relative;
  width: 100%;
  border-radius: 14px;
  padding: 50px 120px;
  margin: 6px 0 18px 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.75), rgba(255,255,255,0.75)),
    url('{bg_uri}');
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  box-shadow: 0 4px 18px rgba(0,0,0,0.08);
  overflow: hidden; /* ✅ evita que se “salgan” cosas */
}}

.custom-header::after {{
  content:"";
  position:absolute;
  bottom:0;
  left:0;
  width:100%;
  height:4px;
  background: linear-gradient(90deg, #1f4e79, #2c7fb8);
}}

.header-inner {{
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  min-height: 120px;
}}

.logo-left {{
  position: absolute;
  left: 28px;
  top: 50%;
  transform: translateY(-50%);
}}

.logo-right {{
  position: absolute;
  right: 300px;          /* ✅ antes estaba en 200px */
  top: 50%;
  transform: translateY(-50%);
}}

.logo-left img, .logo-right img {{
  height: clamp(80px, 5vw, 70px);
  object-fit: contain;
}}

.header-text {{
  text-align: center;
}}

.header-text h1 {{
  margin: 0;
  font-size: clamp(24px, 2.6vw, 42px);
  font-weight: 800;
  text-shadow: 0 1px 2px rgba(0,0,0,0.15);
}}

.header-text h2 {{
  margin: 6px 0 0 0;
  font-size: clamp(14px, 1.4vw, 18px);
  font-weight: 700;
  text-shadow: 0 1px 2px rgba(0,0,0,0.12);
}}
</style>

<div class="custom-header">
  <div class="header-inner">
    <div class="logo-left"><img src="{left_uri}" alt="Logo izquierdo"></div>

    <div class="header-text">
      <h1>ÁREA CONTRACTUAL ÉBANO</h1>
      <h2>DEP PETRÓLEO &amp; GAS</h2>
    </div>

    <div class="logo-right"><img src="{right_uri}" alt="Logo derecho"></div>
  </div>
</div>
"""

components.html(header_html, height=200)


# ============================================================
# 03) CARGA DE DATOS
# ============================================================

def load_prod(path: str) -> pd.DataFrame:
    """Carga producción y prepara tipos (fecha y numéricos)."""
    df = read_table(path)
    ensure_columns(df, [
        C["date"], C["well"], C["mes_act"],
        C["qbm"], C["qom"], C["qwm"], C["qgm"],
        C["qbd"], C["qod"], C["qwd"], C["qgd"],
        C["rgad"],C["nbd"],C["nod"],C["nwd"],C["ngd"],        
    ])
    
    s = df[C["date"]].astype(str).str.strip()
    df[C["date"]] = pd.to_datetime(s, format="%d/%m/%Y", dayfirst=True, errors="coerce")
    if df[C["date"]].isna().mean() > 0.1:
        df[C["date"]] = pd.to_datetime(s, dayfirst=True, errors="coerce")
    
    for col in [C["mes_act"], C["qbm"], C["qom"],
                C["qwm"], C["qgm"], C["qbd"],
                C["qod"], C["qwd"], C["qgd"],
                C["rgad"],C["nbd"],C["nod"],C["nwd"],C["ngd"]]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    
    df[C["well"]] = df[C["well"]].astype(str).str.strip().str.upper()
    df = df.dropna(subset=[C["date"], C["well"]]).sort_values([C["well"], C["date"]])
    return df


def load_wells(path: str) -> pd.DataFrame:
    df = read_table(path)
    ensure_columns(df, [C["well"], C["yac"], C["campana"], C["arqu_pozo"]])
    df[C["well"]] = df[C["well"]].astype(str).str.strip().str.upper()
    df = df.drop_duplicates(subset=[C["well"]])
    return df

def load_pat(path: str) -> pd.DataFrame:
    df = read_table(path)

    # Columnas requeridas mínimas (ajusta si tu PAT trae más/menos)
    ensure_columns(df, [
        C["date"],
        C["pdp_aceite"], C["pdnp_aceite"], C["pnd_aceite"], C["pb_aceite"], C["po_aceite"],
        C["pdp_gas"],    C["pdnp_gas"],    C["pnd_gas"],    C["pb_gas"],    C["po_gas"],
        C["pdp_agua"],   C["pdnp_agua"],   C["pnd_agua"],   C["pb_agua"],   C["po_agua"],
    ])

    # --- FECHA ---
    s = df[C["date"]].astype(str).str.strip()
    df[C["date"]] = pd.to_datetime(s, format="%d/%m/%Y", dayfirst=True, errors="coerce")
    if df[C["date"]].isna().mean() > 0.1:
        df[C["date"]] = pd.to_datetime(s, dayfirst=True, errors="coerce")

    # --- Numéricos ---
    num_cols = [
        C["pdp_aceite"], C["pdnp_aceite"], C["pnd_aceite"], C["pb_aceite"], C["po_aceite"],
        C["pdp_gas"],    C["pdnp_gas"],    C["pnd_gas"],    C["pb_gas"],    C["po_gas"],
        C["pdp_agua"],   C["pdnp_agua"],   C["pnd_agua"],   C["pb_agua"],   C["po_agua"],
    ]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # --- Limpieza / Orden ---
    df = df.dropna(subset=[C["date"]]).sort_values(C["date"])

    # Si por alguna razón vinieran fechas duplicadas, se conserva la última (puedes cambiar a 'sum' si aplica)
    df = df.drop_duplicates(subset=[C["date"]], keep="last")

    return df

# ============================================================
# 04) CALCULA RELACIONES ENTRE COLUMNAS
# ============================================================

#Agrega WOR y GOR (diaria) de forma segura (evita división entre 0)
def add_ratios(df: pd.DataFrame, C: dict) -> pd.DataFrame:
    out = df.copy()
    out["WOR"] = np.where(out[C["qod"]] > 0, out[C["qwd"]] / out[C["qod"]], np.nan)
    #out["GOR"] = np.where(out[C["qod"]] > 0, out[C["qgd"]] / out[C["qod"]], np.nan)
    return out

#CALCULA EL MÁXIMO DE LOS PARAMETROS SELECCIONADOS POR POZO Y GENERA UN RANKING
def well_ranking(df: pd.DataFrame, top_n: int = 10, C: dict = None) -> pd.DataFrame:
    if C is None:
        C = CONFIG["cols"]

    agg = (
        df.groupby(C["well"], as_index=False)[[C["qbd"],C["qod"],C["qwd"],C["qgd"]]]
          .max()
          .sort_values(C["qod"], ascending=False)
    )
    return agg.head(top_n)


# ============================================================
# 05) CONSTRUCCIÓN DEL DATASET FINAL (merge + normalización + auditoría)
# ============================================================

DATA_PROD  = resolve_path(CONFIG["files"]["prod"])
DATA_WELLS = resolve_path(CONFIG["files"]["wells"])

@st.cache_data(ttl=600, show_spinner="Cargando datos...")
def get_data(prod_path: str, wells_path: str) -> pd.DataFrame:
    prod  = load_prod(prod_path)
    wells = load_wells(wells_path)

    # Normaliza llave de merge
    prod[C["well"]]  = prod[C["well"]].astype(str).str.strip().str.upper()
    wells[C["well"]] = wells[C["well"]].astype(str).str.strip().str.upper()

    # Evita duplicados en catálogo
    wells = wells.drop_duplicates(subset=[C["well"]])

    # Merge con validación
    df = prod.merge(wells, on=C["well"], how="left", validate="many_to_one")

    # KPIs derivados
    df = add_ratios(df, C)

    return df

# ============================================================
# 06) APP STREAMLIT (UI)
# ============================================================

try:
    df = get_data(DATA_PROD, DATA_WELLS)
except Exception as e:
    st.error("Error cargando datos.")
    st.exception(e)
    st.stop()


# ======================================================
# 07) Sidebar & Filtro de Dataframe por yacimiento
# ======================================================

st.sidebar.header("SELECCIONA EL YACIMIENTO")

yacs = sorted(df[C["yac"]].dropna().unique())
sel_yac = st.sidebar.multiselect("YACIMIENTO:", yacs)
if not sel_yac:
    st.sidebar.caption("Sin selección → mostrando todos los yacimientos.")

dff_y = df[df[C["yac"]].isin(sel_yac)].copy() if sel_yac else df.copy()

pozo_tipo = sorted(dff_y[C["arqu_pozo"]].dropna().unique())
sel_pozo_tipo = st.sidebar.multiselect("TIPO DE POZO:", pozo_tipo)
if not sel_pozo_tipo:
    st.sidebar.caption("Sin selección → mostrando todos los tipos de pozo.")

dff = dff_y[dff_y[C["arqu_pozo"]].isin(sel_pozo_tipo)].copy() if sel_pozo_tipo else dff_y.copy()

# ✅ AQUÍ
if dff.empty:
    st.warning("No hay datos con los filtros seleccionados. Ajusta Yacimiento / Tipo de pozo.")

    
    
if dff[C["date"]].dropna().empty:
    st.warning("No hay fechas válidas (FECHA) con los filtros seleccionados.")


# ======================================================
# 08) Funciones adicionales
# ======================================================

#CALCULA EL KPI DE LOS ULTIMOS 12 MESES DE HISTORIA DE PRODUCCIÓN
def kpi_with_trend(
    label: str,
    series: pd.Series,
    unit_div: float = 1.0,
    chart_type: str = "area",
    border: bool = True
):
    s = pd.to_numeric(series, errors="coerce").dropna()

    # Garantiza últimos 12 meses reales si el índice es fecha
    if isinstance(s.index, pd.DatetimeIndex) and len(s) > 0:
        cutoff = s.index.max() - pd.DateOffset(months=12)
        s = s[s.index >= cutoff]

    s = s / unit_div
    s = s.sort_index()

    if len(s) == 0:
        value = 0.0
        delta_abs = 0.0
        delta_pct = 0.0
    elif len(s) == 1:
        value = float(s.iloc[-1])
        delta_abs = 0.0
        delta_pct = 0.0
    else:
        value = float(s.iloc[-1])
        prev = float(s.iloc[-2])
        delta_abs = value - prev
        delta_pct = (delta_abs / prev * 100) if prev != 0 else 0.0

    delta_str = f"{delta_abs:+,.2f} ({delta_pct:+.2f}%)"

    try:
        st.metric(
            label=label,
            value=round(value, 2),
            delta=delta_str,
            chart_data=s,        # Serie (idealmente con DatetimeIndex)
            chart_type=chart_type,
            border=border
        )
    except Exception:
        # Fallback universal
        st.metric(label=label, value=round(value, 2), delta=delta_str)
        st.line_chart(s, height=120)


def campana_int_str(df, camp_col="CAMPANA"):
    """Convierte CAMPANA a string sin decimales: 2013.0 -> '2013'."""
    if camp_col in df.columns:
        df[camp_col] = (
            pd.to_numeric(df[camp_col], errors="coerce")
              .astype("Int64")
              .astype(str)
        )
    return df


def style_line_centered(fig, height=290):
    """Centra visualmente la gráfica moviendo la leyenda abajo (horizontal)."""
    fig.update_layout(
        height=height,
        hovermode="x unified",
        margin=dict(l=25, r=25, t=0, b=5),  # más espacio abajo por la leyenda
        legend=dict(
            orientation="h",
            x=0.5, xanchor="center",
            y=1.3, yanchor="top",
            #title_text="Campaña"
        )
    )
    return fig


# ============================================================
# NAV: reemplazo de st.tabs() por st.radio()
# ============================================================

nav = st.radio(
    "",
    [
        "📊 HISTÓRICO",
        "🛢️ CAMPAÑAS",
        "📈 DESEMPEÑO",
        "🔎 SEGUIMIENTO POR POZO"
    ],
    horizontal=True,
    key="nav_main"
)


# ============================================================
# TAB 1) HISTÓRICO  (pega TODO el contenido de with tab1:)
# ============================================================
if "HISTÓRICO" in nav:

    last_date = dff[C["date"]].max()
    df_last = dff[dff[C["date"]] == last_date].copy()

    # ======================================================
    # 1) Ventana 12 meses + series para tendencias
    # ======================================================
    start_date = last_date - pd.DateOffset(months=12)

    df_12m = dff[(dff[C["date"]] >= start_date) & (dff[C["date"]] <= last_date)].copy()

    ts_kpi = (
        df_12m.groupby(C["date"])[[C["qbd"], C["qod"], C["qwd"], C["qgd"]]]
             .sum()
             .sort_index()
    )

    pozos_ts = (
        df_12m.groupby(C["date"])[C["well"]]
             .nunique()
             .sort_index()
    )

    # ======================================================
    # 2) Visualizador de KPIs con tendencia (últimos 12 meses)
    # ======================================================

    meses_es = {
        1: "ENERO", 2: "FEBRERO", 3: "MARZO", 4: "ABRIL",
        5: "MAYO", 6: "JUNIO", 7: "JULIO", 8: "AGOSTO",
        9: "SEPTIEMBRE", 10: "OCTUBRE", 11: "NOVIEMBRE", 12: "DICIEMBRE"
    }

    fecha_txt = f"{meses_es[last_date.month]} {last_date.year}"

    st.markdown(
        f"""
        <p style="
            text-align:center;
            font-size:25px;
            font-weight:600;
            margin-bottom:10px;
        ">
            INDICADORES MENSUALES CON CORTE A {fecha_txt}
        </p>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"<p  style='font-weight:600; font-size:25px;text-align: center;'>YACIMIENTO: {' & '.join(sel_yac) if sel_yac else 'KAN-KSF & KTS'}</p>",
        unsafe_allow_html=True
    )

    c1, c2, c3, c4, c5, c6, c7 = st.columns(7)

    with c1:
        kpi_with_trend("Bruto diario (bpd)", ts_kpi[C["qbd"]], unit_div=1.0, chart_type="area")

    with c2:
        kpi_with_trend("Aceite diario (bpd)", ts_kpi[C["qod"]], unit_div=1.0, chart_type="area")

    with c3:
        kpi_with_trend("Agua diaria (bpd)", ts_kpi[C["qwd"]], unit_div=1.0, chart_type="area")

    with c4:
        kpi_with_trend("Gas diario (MM pcd)", ts_kpi[C["qgd"]], unit_div=1_000_000, chart_type="area")

    with c5:
        kpi_with_trend(
            "Porcentaje de agua (%)",
            (ts_kpi[C["qwd"]] / (ts_kpi[C["qwd"]] + ts_kpi[C["qod"]]) * 100).replace([np.inf, -np.inf], np.nan),
            chart_type="area"
        )

    with c6:
        kpi_with_trend(
            "RGA (pc/bbl)",
            (ts_kpi[C["qgd"]] / ts_kpi[C["qod"]]).replace([np.inf, -np.inf], np.nan),
            chart_type="area"
        )

    with c7:
        kpi_with_trend("Pozos activos (n)", pozos_ts, unit_div=1.0, chart_type="bar")

    # -------------------------
    # 3) Controlador de fechas
    # -------------------------
    min_d = dff[C["date"]].min().date()
    max_d = dff[C["date"]].max().date()

    dr = st.date_input(
        "Selecciona el rango de fechas:",
        value=(min_d, max_d),
        key="date_range_hist"          # ✅ clave única (muy importante)
    )

    if not isinstance(dr, tuple) or len(dr) != 2:
        st.warning("⚠️ Es necesario seleccionar un rango completo de fechas (inicio y fin).")
        st.stop()

    start, end = dr
    start_ts = pd.to_datetime(start)
    end_ts   = pd.to_datetime(end)

    df_rango = dff[
        (dff[C["date"]] >= start_ts) &
        (dff[C["date"]] <= end_ts)
    ].copy()

    # -------------------------
    # 4) Grafico de Tendencias de producción
    # -------------------------
    st.markdown(
        """
        <p style="
            text-align:center;
            font-size:25px;
            font-weight:600;
            margin-bottom:1px;
            letter-spacing:1px;
        ">
            PRODUCCIÓN HISTÓRICA & POZOS OPERANDO
        </p>
        """,
        unsafe_allow_html=True
    )

    ts_plot = (
        df_rango.groupby(C["date"], as_index=False)[[C["qod"], C["qwd"], C["qgd"]]]
               .sum()
               .sort_values(C["date"])
    )

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        row_heights=[0.65, 0.35],
        specs=[
            [{"secondary_y": True}],
            [{"secondary_y": True}]
        ]
    )

    # ======================================================
    # 6) Conteo de pozos totales, activos y cerrados
    # ======================================================
    df_rango2 = df_rango.assign(_MES=df_rango[C["date"]].dt.to_period("M").dt.to_timestamp())

    full_months = pd.date_range(
        df_rango2["_MES"].min(),
        df_rango2["_MES"].max(),
        freq="MS"
    )

    first_month = df_rango2.groupby(C["well"])["_MES"].min()
    pozos_nuevos_m = first_month.value_counts().sort_index()

    pozos_totales_m = (
        pozos_nuevos_m.reindex(full_months, fill_value=0)
                      .cumsum()
                      .ffill()
    )

    prod_flag = (
        (df_rango2[C["qod"]].fillna(0) > 0) |
        (df_rango2[C["qwd"]].fillna(0) > 0) |
        (df_rango2[C["qgd"]].fillna(0) > 0)
    )

    pozos_activos_m = (
        df_rango2.loc[prod_flag]
                .groupby("_MES")[C["well"]]
                .nunique()
                .reindex(full_months, fill_value=0)
    )

    pozos_cerrados_m = (pozos_totales_m - pozos_activos_m).clip(lower=0)
    porc_pozos_act_m = (pozos_activos_m / pozos_totales_m).replace([np.inf, -np.inf], np.nan) * 100

    fig.add_trace(
        go.Scatter(
            x=porc_pozos_act_m.index,
            y=porc_pozos_act_m,
            name="% activos",
            mode="lines",
            line=dict(color="orange", dash="solid")
        ),
        row=2, col=1, secondary_y=True
    )

    fig.add_trace(
        go.Scatter(
            x=pozos_cerrados_m.index,
            y=pozos_cerrados_m,
            name="Pozos cerrados",
            line=dict(color="darkgrey", dash="solid")
        ),
        row=2, col=1
    )

    fig.add_trace(
        go.Scatter(
            x=pozos_activos_m.index,
            y=pozos_activos_m,
            name="Pozos activos",
            line=dict(color="olivedrab", dash="solid")
        ),
        row=2, col=1
    )

    fig.add_trace(
        go.Scatter(
            x=pozos_totales_m.index,
            y=pozos_totales_m,
            name="Pozos totales",
            line=dict(color="black", dash="solid")
        ),
        row=2, col=1
    )

    # ======================================================
    # 6) Grafico de produccion (Aceite + Agua + Gas)
    # ======================================================
    fig.add_trace(
        go.Scatter(
            x=ts_plot[C["date"]],
            y=ts_plot[C["qgd"]] / 1_000_000,
            name="Gas (MMpcd)",
            mode="lines",
            line=dict(color="red", width=1)
        ),
        row=1, col=1, secondary_y=True
    )

    fig.add_trace(
        go.Scatter(
            x=ts_plot[C["date"]],
            y=ts_plot[C["qwd"]],
            name="Agua (bpd)",
            stackgroup="liquidos",
            mode="lines",
            line=dict(width=0),
            fillcolor="rgba(31,119,180,0.6)"
        ),
        row=1, col=1, secondary_y=False
    )

    fig.add_trace(
        go.Scatter(
            x=ts_plot[C["date"]],
            y=ts_plot[C["qod"]],
            name="Aceite (bpd)",
            stackgroup="liquidos",
            mode="lines",
            line=dict(width=0),
            fillcolor="rgba(44,160,44,0.6)"
        ),
        row=1, col=1, secondary_y=False
    )

    fig.update_layout(
        template="plotly_dark",
        hovermode="x unified",
        legend_title="Leyenda",
        height=550
    )

    fig.update_yaxes(title_text="Aceite - Agua (bpd)", row=1, col=1, secondary_y=False, tickformat=".0f", rangemode="tozero")
    fig.update_yaxes(title_text="Gas (MMpcd)", row=1, col=1, secondary_y=True, tickformat=".0f", rangemode="tozero")
    fig.update_yaxes(title_text="Pozos", row=2, col=1, secondary_y=False, tickformat=".0f", rangemode="tozero")
    fig.update_yaxes(title_text="% Pozos activos", row=2, col=1, secondary_y=True, tickformat=".0f", rangemode="tozero")

    st.plotly_chart(fig, width="stretch")


# ============================================================
# TAB 2) CAMPAÑAS  (pega TODO el contenido de with tab2:)
# ============================================================
elif "CAMPAÑAS" in nav:
    # --- aquí pega tu tab2 completo ---
                
    st.markdown(
    """
    <p style="
        text-align:center;
        font-size:25px;
        font-weight:600;
        margin-bottom:1px;
        letter-spacing:1px;
    ">
        COMPARATIVA POR CAMPAÑAS
    </p>
    """,
    unsafe_allow_html=True
)


    # ======================================================
    # 0) Multiselect: elegir FLUIDOS (ACEITE / AGUA / GAS)
    #    Cada fluido "mapea" a:
    #      - Perfil (diario): q*d
    #      - Mensual (para acumular): q*m
    # ======================================================
    fluid_map = {
        "ACEITE": {"perfil": C["qod"], "mensual": C["qom"], "unidad_perfil": "bpd", "unidad_acum": "bbl"},
        "AGUA":   {"perfil": C["qwd"], "mensual": C["qwm"], "unidad_perfil": "bpd", "unidad_acum": "bbl"},
        "GAS":    {"perfil": C["qgd"], "mensual": C["qgm"], "unidad_perfil": "pcd", "unidad_acum": "cf"},
    }

    sel_fluids_tab2 = st.multiselect(
        "Seleccione el fuido:",
        options=list(fluid_map.keys()),
        default=["ACEITE"],
        key="ms_fluids_tab2"
    )

    if not sel_fluids_tab2:
        st.info("Selecciona al menos un fluido para graficar.")

    else:

        # ======================================================
        # 1) Date input (robusto)
        # ======================================================
        min_d_c = dff[C["date"]].min().date()
        max_d_c = dff[C["date"]].max().date()
        
        dr_c = st.date_input(
            "Selecciona el rango de fechas:",
            value=(min_d_c, max_d_c),
            key="date_range_camp"
        )
        
        # Validación: debe ser rango (inicio, fin)
        if not isinstance(dr_c, tuple) or len(dr_c) != 2:
            st.warning("⚠️ Es necesario seleccionar un rango completo de fechas (inicio y fin).")
            st.stop()
        
        start_c, end_c = dr_c
        
        # Filtrado (mejor con timestamps que con .dt.date)
        start_ts = pd.to_datetime(start_c)
        end_ts   = pd.to_datetime(end_c)
        
        df_rango_camp = dff[
            (dff[C["date"]] >= start_ts) &
            (dff[C["date"]] <= end_ts)
        ].copy()

        # ======================================================
        # 2) Validación CAMPANA
        # ======================================================

        if C["campana"] not in df_rango_camp.columns:
            st.error("No existe la columna CAMPANA...")
            st.stop()        

        # Normaliza CAMPANA para leyenda sin decimales (1900 en vez de 1900.0)
        df_rango_camp[C["campana"]] = (
            pd.to_numeric(df_rango_camp[C["campana"]], errors="coerce")
            #.dropna()
            .astype("Int64")
            
        )
        
        # ======================================================
        # 2) Selector de ventana histórica
        # ======================================================
        modo_hist = st.radio(
            "Modo de visualización:",
            ["Histórico", "Últimos 26 años", "Últimos 10 años", "Último año", "Últimos seis meses"],
            horizontal=True,
            key="modo_hist_camp"
        )
        
        if modo_hist == "Últimos 26 años":
            cutoff = df_rango_camp[C["date"]].max() - pd.DateOffset(years=26)
            df_rango_camp = df_rango_camp[df_rango_camp[C["date"]] >= cutoff]
        
        elif modo_hist == "Últimos 10 años":
            cutoff = df_rango_camp[C["date"]].max() - pd.DateOffset(years=10)
            df_rango_camp = df_rango_camp[df_rango_camp[C["date"]] >= cutoff]
            
        elif modo_hist == "Último año":
            cutoff = df_rango_camp[C["date"]].max() - pd.DateOffset(years=1)
            df_rango_camp = df_rango_camp[df_rango_camp[C["date"]] >= cutoff]
            
        elif modo_hist == "Últimos seis meses":
            cutoff = df_rango_camp[C["date"]].max() - pd.DateOffset(months=6)
            df_rango_camp = df_rango_camp[df_rango_camp[C["date"]] >= cutoff]
    
        # ======================================================
        # PRE-AGRUPACIÓN BASE (optimización)
        # ======================================================
        base_sum = (
            df_rango_camp
            .groupby([C["date"], C["campana"]], as_index=False)
            .sum(numeric_only=True)
            .sort_values(C["date"])
        )
        
        # ======================================================
        # 3) PERFIL DE PRODUCCIÓN POR CAMPAÑA (diario)
        #    Se calcula una sola vez con las columnas necesarias
        # ======================================================
        perfil_cols = [fluid_map[f]["perfil"] for f in sel_fluids_tab2]
    
        ts_camp_perfil = base_sum[[C["date"], C["campana"]] + perfil_cols]
    
        c1, c2 = st.columns(2)
        
        c1.markdown(
        """
        <p style="
            text-align:center;
            font-size:25px;
            font-weight:600;
            margin-bottom:1px;
            letter-spacing:1px;
        ">
            PERFIL DE PRODUCCIÓN DIARIA
        </p>
        """,
        unsafe_allow_html=True
    )
    
        for f in sel_fluids_tab2:
            ycol = fluid_map[f]["perfil"]
            unidad = fluid_map[f]["unidad_perfil"]
    
            fig_prod = px.area(
                ts_camp_perfil,
                x=C["date"],
                y=ycol,
                color=C["campana"],
                labels={C["date"]: "Fecha", ycol: f"{f} ({unidad})", C["campana"]: "Campaña"},
            )
            fig_prod.update_layout(
                hovermode="x unified",
                legend_title="Campaña",
                height=290
            )
    
        with c1:
            st.plotly_chart(fig_prod, width='stretch')
        
        # =========================
        # RESUMEN PERFIL (promedio mensual) por campaña
        # =========================
        def resumen_perfil(ts_long: pd.DataFrame, ycol: str, camp_col: str, date_col: str) -> pd.DataFrame:
            tmp = ts_long[[date_col, camp_col, ycol]].copy()
            #tmp[ycol] = pd.to_numeric(tmp[ycol], errors="coerce").fillna(0)
            tmp[ycol] = pd.to_numeric(tmp[ycol], errors="coerce")
        
            last_date = tmp[date_col].max()
            prev_date = tmp.loc[tmp[date_col] < last_date, date_col].max()
        
            last_vals = tmp[tmp[date_col] == last_date].set_index(camp_col)[ycol]
            prev_vals = tmp[tmp[date_col] == prev_date].set_index(camp_col)[ycol] if pd.notna(prev_date) else pd.Series(dtype=float)
        
            base = tmp.groupby(camp_col)[ycol].agg(
                PROMEDIO="mean",
                MAXIMO="max"
            )
        
            base["ULTIMO"] = last_vals
            base["DELTA_ABS"] = base["ULTIMO"] - prev_vals.reindex(base.index).fillna(0)
            base["DELTA_%"] = np.where(
                prev_vals.reindex(base.index).fillna(0) != 0,
                base["DELTA_ABS"] / prev_vals.reindex(base.index).fillna(0) * 100,
                np.nan
            )
        
            base = base.reset_index().rename(columns={camp_col: "CAMPANA"})
            return base.sort_values("ULTIMO", ascending=False)
        
        # Convertimos a formato largo para el resumen (si seleccionas varios fluidos, hacemos uno por fluido)
        ts_perfil_long = ts_camp_perfil.melt(
            id_vars=[C["date"], C["campana"]],
            value_vars=perfil_cols,
            var_name="VARIABLE",
            value_name="VALOR"
        )
        
        with c2:
        #     #st.markdown("RESUMEN PRODUCCIÓN DIARIA")
            st.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                font-weight:600;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                RESUMEN PRODUCCIÓN DIARIA
            </p>
            """,
            unsafe_allow_html=True
        )
            
            
            
            for f in sel_fluids_tab2:
                ycol = fluid_map[f]["perfil"]
                unidad = fluid_map[f]["unidad_perfil"]
        
                res_p = resumen_perfil(
                    ts_perfil_long[ts_perfil_long["VARIABLE"] == ycol].rename(columns={"VALOR": ycol}),
                    ycol=ycol,
                    camp_col=C["campana"],
                    date_col=C["date"]
                )
                
                res_p = res_p.sort_values("ULTIMO", ascending=False)
        
                st.caption(f"{f} ({unidad})")
                st.dataframe(
                    res_p.style.format({
                        "PROMEDIO": "{:,.2f}",
                        "MAXIMO": "{:,.2f}",
                        "ULTIMO": "{:,.2f}",
                        "DELTA_ABS": "{:+,.2f}",
                        "DELTA_%": "{:+,.2f}%"
                    })
                    .applymap(
                        lambda v: "color: green" if isinstance(v, (int,float)) and v > 0 else "color: red",
                        subset=["DELTA_ABS","DELTA_%"]
                    ),
                height=220
                )
        
        st.markdown("RESUMEN PRODUCCIÓN DIARIA")

        
        
    
        # ======================================================
        # 4) PRODUCCIÓN ACUMULADA POR CAMPAÑA (mensual -> cumsum)
        #    Ojo: q*m es "mensual", y aquí lo volvemos "acumulado"
        # ======================================================
        mensual_cols = [fluid_map[f]["mensual"] for f in sel_fluids_tab2]
        
        ts_camp_mensual = base_sum[[C["date"], C["campana"]] + mensual_cols]
    

        c1.markdown(
        """
        <p style="
            text-align:center;
            font-size:25px;
            font-weight:600;
            margin-bottom:1px;
            letter-spacing:1px;
        ">
            PERFIL DE PRODUCCIÓN ACUMULADA
        </p>
        """,
        unsafe_allow_html=True
    )
    
        # Orden estable
        ts_camp_mensual_sorted = ts_camp_mensual.sort_values([C["campana"], C["date"]], kind="mergesort")
    
        for f in sel_fluids_tab2:
            ycol_m = fluid_map[f]["mensual"]
            unidad_acum = fluid_map[f]["unidad_acum"]
    
            ts_cum = ts_camp_mensual_sorted.copy()
            ts_cum[ycol_m] = ts_cum[ycol_m].fillna(0)
            ts_cum[ycol_m] = ts_cum.groupby(C["campana"])[ycol_m].cumsum()
    
            fig_cum = px.area(
                ts_cum,
                x=C["date"],
                y=ycol_m,
                color=C["campana"],
                labels={
                    C["date"]: "Fecha",
                    ycol_m: f"{f} ({unidad_acum})",
                    C["campana"]: "Campaña"
                },
            )
            fig_cum.update_layout(
                hovermode="x unified",
                legend_title="Campaña",
                height=290
            )
        
        with c1:
            st.plotly_chart(fig_cum, width='stretch')
            
        # =========================
        # RESUMEN ACUMULADO por campaña
        # =========================
        def resumen_acumulado(ts_cum: pd.DataFrame, ycol_m: str, camp_col: str, date_col: str) -> pd.DataFrame:
            # En ts_cum el ycol_m ya viene acumulado por campaña
            last_date = ts_cum[date_col].max()
            last = ts_cum[ts_cum[date_col] == last_date].groupby(camp_col)[ycol_m].max()
        
            out = last.to_frame("ACUM_RANGO")
            out["%_CONTRIB"] = out["ACUM_RANGO"] / out["ACUM_RANGO"].sum() * 100
            out = out.reset_index().rename(columns={camp_col: "CAMPANA"})
            return out.sort_values("ACUM_RANGO", ascending=False)
        
        with c2:
            #st.markdown("#### Resumen acumulado (rango seleccionado)")
            
            st.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                font-weight:600;
                margin-top:30px;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                RESUMEN PRODUCCIÓN ACUMULADA
            </p>
            """,
            unsafe_allow_html=True
        )
            
            for f in sel_fluids_tab2:
                ycol_m = fluid_map[f]["mensual"]
                unidad_acum = fluid_map[f]["unidad_acum"]
        
                # ts_cum depende del fluido, por eso lo recomputamos aquí igual que en el gráfico
                ts_cum_tmp = ts_camp_mensual_sorted.copy()
                ts_cum_tmp[ycol_m] = pd.to_numeric(ts_cum_tmp[ycol_m], errors="coerce").fillna(0)
                ts_cum_tmp[ycol_m] = ts_cum_tmp.groupby(C["campana"])[ycol_m].cumsum()
        
                res_a = resumen_acumulado(ts_cum_tmp, ycol_m=ycol_m, camp_col=C["campana"], date_col=C["date"])
        
                res_a = res_a.sort_values("ACUM_RANGO", ascending=False)  
                
                styled_df = (
                    res_a
                    .style
                    .format({
                        "ACUM_RANGO": "{:,.0f}",
                        "%_CONTRIB": "{:,.2f}%"
                    })
                    .set_table_styles([
                        {
                            "selector": "th",
                            "props": [
                                ("font-size", "50px"),
                                ("font-weight", "500"),
                                ("color", "#1f4e79"),
                                ("background-color", "#3FB3B2"),
                                ("text-align", "center")
                            ]
                        }
                    ])
                )
                
                st.dataframe(styled_df, use_container_width=True)
    
        # ======================================================
        # 5) POZOS ACTIVOS POR CAMPAÑA (sin cambios)
        # ======================================================
        prod_flag = (
            (df_rango_camp[C["qod"]].fillna(0) > 0) |
            (df_rango_camp[C["qwd"]].fillna(0) > 0) |
            (df_rango_camp[C["qgd"]].fillna(0) > 0) |
            (df_rango_camp[C["qbd"]].fillna(0) > 0)
        )
    
        df_active = df_rango_camp.loc[prod_flag].copy()
    
        wells_act_camp = (
            df_active
            .groupby([C["date"], C["campana"]])[C["well"]]
            .nunique()
            .reset_index(name="Pozos activos")
            .sort_values(C["date"])
        )
    

        c1.markdown(
        """
        <p style="
            text-align:center;
            font-size:25px;
            font-weight:600;
            margin-bottom:1px;
            letter-spacing:1px;
        ">
            PERFIL DE POZOS OPERANDO
        </p>
        """,
        unsafe_allow_html=True
    )
    
        fig_wells = px.area(
            wells_act_camp,
            x=C["date"],
            y="Pozos activos",
            color=C["campana"],
            labels={C["date"]: "Fecha", "Pozos activos": "POZOS", C["campana"]: "Campaña"},
        )
        fig_wells.update_layout(
            hovermode="x unified",
            legend_title="Campaña",
            height=290
        )
    
        with c1:
            st.plotly_chart(fig_wells, width='stretch')
            
        # =========================
        # RESUMEN POZOS ACTIVOS por campaña
        # =========================
        def resumen_pozos(wells_act: pd.DataFrame, camp_col: str, date_col: str, val_col: str) -> pd.DataFrame:
            tmp = wells_act.copy()
            last_date = tmp[date_col].max()
            prev_date = tmp.loc[tmp[date_col] < last_date, date_col].max()
        
            last_vals = tmp[tmp[date_col] == last_date].set_index(camp_col)[val_col]
            prev_vals = tmp[tmp[date_col] == prev_date].set_index(camp_col)[val_col] if pd.notna(prev_date) else pd.Series(dtype=float)
        
            base = tmp.groupby(camp_col)[val_col].agg(PROMEDIO="mean", MAXIMO="max")
            base["ULTIMO"] = last_vals
            base["DELTA_ABS"] = base["ULTIMO"] - prev_vals.reindex(base.index).fillna(0)
        
            base = base.reset_index().rename(columns={camp_col: "CAMPANA"})
            return base.sort_values("ULTIMO", ascending=False)
        
        with c2:
            
            st.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                font-weight:600;
                margin-top:33px;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                RESUMEN POZOS OPERANDO
            </p>
            """,
            unsafe_allow_html=True
        )
            
            
            res_w = resumen_pozos(wells_act_camp, camp_col=C["campana"], date_col=C["date"], val_col="Pozos activos")
            st.dataframe(
                res_w.style.format({
                    "PROMEDIO": "{:,.1f}",
                    "MAXIMO": "{:,.0f}",
                    "ACTUAL": "{:,.0f}",
                    "DELTA_ABS": "{:+,.0f}%",
                })
                .applymap(
                    lambda v: "color: green" if isinstance(v, (int,float)) and v > 0 else "color: red",
                    subset=["DELTA_ABS"]
                ),
                height=260
            )


# ============================================================
# TAB 3) DESEMPEÑO
# ============================================================




elif "DESEMPEÑO" in nav:
    
    
    # --- aquí pega tu tab3 completo ---
        st.markdown(
        """
        <p style="
            text-align:center;
            font-size:25px;
            font-weight:600;
            margin-bottom:1px;
            letter-spacing:1px;
        ">
            COMPARATIVA DE PRODUCCIÓN POR CAMPAÑA
        </p>
        """,
        unsafe_allow_html=True
    )


        # ======================================================
        # 0) Multiselect: elegir FLUIDOS (ACEITE / AGUA / GAS)
        # ======================================================
        fluid_map = {
            "ACEITE": {"perfil": C["qod"], "mensual": C["qom"], "unidad_perfil": "bpd", "unidad_acum": "bbl", "label": "ACEITE"},
            "AGUA":   {"perfil": C["qwd"], "mensual": C["qwm"], "unidad_perfil": "bpd", "unidad_acum": "bbl", "label": "AGUA"},
            "GAS":    {"perfil": C["qgd"], "mensual": C["qgm"], "unidad_perfil": "pcd", "unidad_acum": "cf", "label": "GAS"},
        }
        

        sel_fluids_tab3 = st.multiselect(
            "Selecciona el fluido:",
            options=list(fluid_map.keys()),
            default=["ACEITE"],
            key="ms_fluids_tab3"
        )

        if not sel_fluids_tab3:
            st.info("Selecciona al menos un fluido para graficar.")
        
        else:

            # ======================================================
            # 1) Validaciones + pre-filtro de MESES ACTIVO
            # ======================================================
            if "CAMPANA" not in dff.columns:
                st.error(
                    "No existe la columna 'CAMPANA' en el dataframe. "
                    "Verifica que venga del archivo ACE_OFM_DGENE_DIC25_PY.csv y que el merge la incluya."
                )
        
            if C["mes_act"] not in dff.columns:
                st.error(f"No existe la columna '{C['mes_act']}' (MESES ACTIVO) en el dataframe.")
        
            # Limpieza base: mes_act válido
            df_norm = dff.copy()
            df_norm = df_norm.dropna(subset=[C["mes_act"], C["well"]])
            df_norm = df_norm[df_norm[C["mes_act"]] > 0]
        
            if df_norm.empty:
                st.warning("No hay datos normalizados (MESES ACTIVO) con los filtros seleccionados.")
                st.stop()
        
            # (Opcional pero recomendado) limitar rango de MESES ACTIVO para evitar colas enormes
            min_m = int(df_norm[C["mes_act"]].min())
            max_m = int(df_norm[C["mes_act"]].max())
        
            m_start, m_end = st.slider(
                "Selecciona el rango de meses:",
                min_value=min_m,
                max_value=max_m,
                value=(min_m, max_m),
                step=1,
                key="mes_act_range"
            )
        
            df_norm = df_norm[(df_norm[C["mes_act"]] >= m_start) & (df_norm[C["mes_act"]] <= m_end)].copy()
        
            c1, c2 = st.columns(2)   
            # ======================================================
            # 2) PERFIL NORMALIZADO POR CAMPAÑA (vs MESES ACTIVO)
            # ======================================================
        
        
            perfil_cols = [fluid_map[f]["perfil"] for f in sel_fluids_tab3]
        
            ts_norm_perfil = (
                df_norm
                .groupby([C["mes_act"], C["campana"]], as_index=False)[perfil_cols]
                .sum()
                .sort_values(C["mes_act"])
            )
            
            # ✅ Quitar decimales de leyenda
            ts_norm_perfil = campana_int_str(ts_norm_perfil, camp_col=C["campana"])
        

            c1.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                font-weight:600;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                PRODUCCIÓN DIARIA NORMALIZADA
            </p>
            """,
            unsafe_allow_html=True
        )
        
        
            for f in sel_fluids_tab3:
                ycol = fluid_map[f]["perfil"]
                unidad = fluid_map[f]["unidad_perfil"]
        
                fig_prof = px.line(
                    ts_norm_perfil,
                    x=C["mes_act"],
                    y=ycol,
                    color=C["campana"],
                    labels={C["mes_act"]: "Meses Activo", ycol: f"{f} ({unidad})", C["campana"]: "Campaña"},
                )
                fig_prof.update_layout(
                    hovermode="x unified",
                    legend_title="Campaña",
                    height=290
                )
                #c1.plotly_chart(fig_prof, width="content")
                fig_prof = style_line_centered(fig_prof, height=290)

                # ✅ IMPORTANTE: quite width="content" y use_container_width=True
                c1.plotly_chart(fig_prof, use_container_width=True)
        
            # # ======================================================
            # # 2.5) PROMEDIO DEL PERFIL NORMALIZADO POR CAMPAÑA
            # # ======================================================
                
            c2.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                font-weight:600;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                PROMEDIO DE PRODUCCIÓN DIARIA NORMALIZADA
            </p>
            """,
            unsafe_allow_html=True
        )
        
            for f in sel_fluids_tab3:
                ycol = fluid_map[f]["perfil"]
                unidad = fluid_map[f]["unidad_perfil"]
            
                # Promedio por campaña
                avg_norm = (
                    ts_norm_perfil
                    .groupby(C["campana"], as_index=False)[ycol]
                    .mean()
                )
            
                # 🔑 Fuerza eje categórico
                avg_norm["CAMPANA"] = avg_norm["CAMPANA"].astype(str)
            
                
                        # ✅ Asegura campaña como categoría SIN .0
                avg_norm["CAMPANA"] = (
                    pd.to_numeric(avg_norm["CAMPANA"], errors="coerce")
                      .astype("Int64")
                      .astype(str)
                )
        
                
                fig_avg = px.bar(
                    avg_norm,
                    x="CAMPANA",
                    y=ycol,
                    color=C["campana"],
                    
                    text=ycol,
                    labels={
                        C["campana"]: "Campaña",
                        ycol: f"{f} ({unidad})"
                    }
                )
            
                fig_avg.update_traces(
                    texttemplate="%{text:,.0f}",
                    textposition="inside",
                    width=[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5],
                )
            
                fig_avg.update_layout(
                    height=290,
                    yaxis_title=f"{f} ({unidad})",
                    xaxis_title="Campaña",
            
                    # 🔑 elimina el espacio entre barras
                    bargap=0,
                    bargroupgap=0,
            
                    # 🔑 fuerza orden categórico continuo
                    xaxis=dict(
                        type="category",
                        categoryorder="array",
                        categoryarray=avg_norm["CAMPANA"].tolist(),
                        # 🔑 CLAVES PARA ALINEAR LABELS CON LAS BARRAS
                        tickmode="array",
                        tickvals=avg_norm["CAMPANA"].tolist(),
                        ticktext=avg_norm["CAMPANA"].tolist(),
                        tickson="labels",
                        ticks="outside",
                        tickangle=0
                    ),
            
                    uniformtext_minsize=13,
                    uniformtext_mode="hide"
                )
            
                #c2.plotly_chart(fig_avg, width="content")  
                #c2.plotly_chart(fig_avg, use_container_width=True)
                fig_avg = style_line_centered(fig_avg, height=290)
                c2.plotly_chart(fig_avg, use_container_width=True)
                
        #
            # ======================================================
            # 3) ACUMULADO NORMALIZADO POR CAMPAÑA (cumsum vs MESES ACTIVO)
            #    q*m NO es acumulada: es mensual -> cumsum la vuelve acumulada
            # ======================================================
            mensual_cols = [fluid_map[f]["mensual"] for f in sel_fluids_tab3]
        
            ts_norm_mensual = (
                df_norm
                .groupby([C["mes_act"], C["campana"]], as_index=False)[mensual_cols]
                .sum()
                .sort_values(C["mes_act"])
            )
        
            c1.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                font-weight:600;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                PRODUCCIÓN ACUMULADA NORMALIZADA
            </p>
            """,
            unsafe_allow_html=True
        )

        
            ts_norm_mensual_sorted = ts_norm_mensual.sort_values(["CAMPANA", C["mes_act"]], kind="mergesort")
        
            for f in sel_fluids_tab3:
                ycol_m = fluid_map[f]["mensual"]
                unidad_acum = fluid_map[f]["unidad_acum"]
        
                ts_cum = ts_norm_mensual_sorted.copy()
                ts_cum[ycol_m] = ts_cum[ycol_m].fillna(0)
                ts_cum[ycol_m] = ts_cum.groupby(C["campana"])[ycol_m].cumsum()
        
                # ✅ Quitar decimales de leyenda
                ts_cum = campana_int_str(ts_cum, camp_col=C["campana"])
                
                fig_cum = px.line(
                    ts_cum,
                    x=C["mes_act"],
                    y=ycol_m,
                    color=C["campana"],
                    labels={
                        C["mes_act"]: "Meses Activo",
                        ycol_m: f"{f} ({unidad_acum})",
                        C["campana"]: "Campaña"
                    },
                )
                fig_cum.update_layout(
                    hovermode="x unified",
                    legend_title="Campaña",
                    height=290
                )
                #c1.plotly_chart(fig_cum, width="content")
                
                fig_cum = style_line_centered(fig_cum, height=290)
                c1.plotly_chart(fig_cum, use_container_width=True)
                
                
                # # ======================================================
                # # 2.6) PROMEDIO DEL PERFIL NORMALIZADO POR CAMPAÑA
                # # ======================================================
                    
                c2.markdown(
                """
                <p style="
                    text-align:center;
                    font-size:25px;
                    font-weight:600;
                    margin-bottom:1px;
                    letter-spacing:1px;
                ">
                    PRODUCCIÓN ACUMULADA NORMALIZADA
                </p>
                """,
                unsafe_allow_html=True
            )
        
                
                # max por campaña
                max_norm = (
                    ts_norm_mensual
                    .groupby(C["campana"], as_index=False)[ycol_m]
                    .sum()
                )
            
                # 🔑 Fuerza eje categórico
                max_norm["CAMPANA"] = max_norm["CAMPANA"].astype(str)
            
                
                        # ✅ Asegura campaña como categoría SIN .0
                max_norm["CAMPANA"] = (
                    pd.to_numeric(max_norm["CAMPANA"], errors="coerce")
                      .astype("Int64")
                      .astype(str)
                )
                
                fig_avg = px.bar(
                    max_norm,
                    x="CAMPANA",
                    y=ycol_m,
                    color=C["campana"],
                    
                    text=ycol_m,
                    labels={
                        C["campana"]: "Campaña",
                        ycol_m: f"{f} ({unidad_acum})"
                    }
                )
            
                fig_avg.update_traces(
                    texttemplate="%{text:,.0f}",
                    textposition="inside",
                    width=[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5],
                )
            
                fig_avg.update_layout(
                    height=290,
                    yaxis_title=f"{f} ({unidad_acum})",
                    xaxis_title="Campaña",
            
                    # 🔑 elimina el espacio entre barras
                    bargap=0,
                    bargroupgap=0,
            
                    # 🔑 fuerza orden categórico continuo
                    xaxis=dict(
                        type="category",
                        categoryorder="array",
                        categoryarray=max_norm["CAMPANA"].tolist(),
                        # 🔑 CLAVES PARA ALINEAR LABELS CON LAS BARRAS
                        tickmode="array",
                        tickvals=max_norm["CAMPANA"].tolist(),
                        ticktext=max_norm["CAMPANA"].tolist(),
                        tickson="labels",
                        ticks="outside",
                        tickangle=0
                    ),
            
                    uniformtext_minsize=13,
                    uniformtext_mode="hide"
                )
            
                # c2.plotly_chart(fig_avg, width="content")
                # c2.plotly_chart(fig_avg, width="content")
                
                fig_avg = style_line_centered(fig_avg, height=290)
                c2.plotly_chart(fig_avg, use_container_width=True)
               
            # ======================================================
            # 4) POZOS ACTIVOS NORMALIZADO POR CAMPAÑA (vs MESES ACTIVO)
            # ======================================================
            prod_flag = (
                (df_norm[C["qod"]].fillna(0) > 0) |
                (df_norm[C["qwd"]].fillna(0) > 0) |
                (df_norm[C["qgd"]].fillna(0) > 0) |
                (df_norm[C["qbd"]].fillna(0) > 0)
            )
        
            df_active = df_norm.loc[prod_flag].copy()
        
            wells_act_norm = (
                df_active
                .groupby([C["mes_act"], C["campana"]])[C["well"]]
                .nunique()
                .reset_index(name="Pozos activos")
                .sort_values(C["mes_act"])
            )
            
            # ✅ Quitar decimales de leyenda
            wells_act_norm = campana_int_str(wells_act_norm, camp_col=C["campana"])
        
            c1.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                font-weight:600;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                POZOS ACTIVOS NORMALIZADOS
            </p>
            """,
            unsafe_allow_html=True
        )
        
            fig_wells = px.line(
                wells_act_norm,
                x=C["mes_act"],
                y="Pozos activos",
                color=C["campana"],
                labels={C["mes_act"]: "Meses Activo", "Pozos activos": "POZOS ACTIVOS", C["campana"]: "Campaña"},
            )
            fig_wells.update_layout(
                hovermode="x unified",
                legend_title="Campaña",
                height=290
            )
            #c1.plotly_chart(fig_wells, width="content")
            fig_wells = style_line_centered(fig_wells, height=290)
            c1.plotly_chart(fig_wells, use_container_width=True)
            
            # ======================================================
            # 2.7) RATIO: (PRODUCCIÓN ACUMULADA POR CAMPAÑA) / (MÁX POZOS ACTIVOS POR CAMPAÑA)
            # ======================================================
            
            # 1) Máximo de pozos activos por campaña (dentro del rango normalizado)
            max_wells_by_camp = (
                wells_act_norm
                .groupby(C["campana"], as_index=False)["Pozos activos"]
                .max()
                .rename(columns={"Pozos activos": "MAX_POZOS_ACTIVOS"})
            )
            
            # Asegura CAMPANA como string consistente (sin .0)
            max_wells_by_camp["CAMPANA"] = (
                pd.to_numeric(max_wells_by_camp["CAMPANA"], errors="coerce")
                  .astype("Int64")
                  .astype(str)
            )
            
            # 2) Base de producción por campaña (max_norm ya existe arriba)
            ratio_df = max_norm.merge(max_wells_by_camp, on="CAMPANA", how="left")
            
            # Evita división entre 0 / NaN
            ratio_df["MAX_POZOS_ACTIVOS"] = ratio_df["MAX_POZOS_ACTIVOS"].fillna(0)
            ratio_df["RATIO"] = np.where(
                ratio_df["MAX_POZOS_ACTIVOS"] > 0,
                ratio_df[ycol_m] / ratio_df["MAX_POZOS_ACTIVOS"],
                np.nan
            )
            
            c2.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                font-weight:600;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                INDICADOR DE PRODUCCIÓN POZO-CAMPAÑA DEL PERIODO SELECCIONADO
            </p>
            """,
            unsafe_allow_html=True
        )
            
            fig_ratio = px.bar(
                ratio_df,
                x="CAMPANA",
                y="RATIO",
                color=C["campana"],
                text="RATIO",
                labels={
                    C["campana"]: "Campaña",
                    "RATIO": f"{f} / máx pozos activos ({unidad_acum}/pozo)"
                }
            )
            
            fig_ratio.update_traces(
                texttemplate="%{text:,.1f}",
                textposition="inside",
                width=[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]
            )
            
            fig_ratio.update_layout(
                height=290,
                yaxis_title=f"{f} / máx pozos activos ({unidad_acum}/pozo)",
                xaxis_title="Campaña",
                bargap=0,
                bargroupgap=0,
                xaxis=dict(
                    type="category",
                    categoryorder="array",
                    categoryarray=ratio_df["CAMPANA"].tolist(),
                    tickmode="array",
                    tickvals=ratio_df["CAMPANA"].tolist(),
                    ticktext=ratio_df["CAMPANA"].tolist(),
                    tickson="labels",
                    ticks="outside",
                    tickangle=0
                ),
                uniformtext_minsize=13,
                uniformtext_mode="hide"
            )
            
            #c2.plotly_chart(fig_ratio, width="content")
            fig_ratio = style_line_centered(fig_ratio, height=290)
            c2.plotly_chart(fig_ratio, use_container_width=True)



# ============================================================
# TAB 4) SEGUIMIENTO POR POZO
# ============================================================
elif "SEGUIMIENTO" in nav:

        c1, c2 = st.columns(2)
        
        c1.markdown(
        """
        <p style="
            text-align:center;
            font-size:25px;
            color:#6E6E6E;
            margin-bottom:1px;
            letter-spacing:1px;
        ">
            PRODUCCIÓN DIARIA
        </p>
        """,
        unsafe_allow_html=True
    )
        
        c1.subheader("")

        wells_list = sorted(dff[C["well"]].dropna().unique())

        if wells_list:
            well = c1.selectbox("Selecciona un pozo", wells_list, key="tab4_well")

            # =========================
            # 1) Data del pozo + asegurar secuencia de fechas (mensual) continua
            # =========================
            dw_raw = (
                dff[dff[C["well"]] == well]
                .copy()
                .sort_values(C["date"])
            )

            # Por si hay duplicados de fecha (sumar)
            dw_raw = (
                dw_raw.groupby(C["date"], as_index=False)[[C["qod"], C["qwd"], C["qgd"], C["qom"], C["qwm"], C["qgm"]]]
                      .sum()
                      .sort_values(C["date"])
            )

            # Asegura FECHA como mes (primer día del mes) para reindex mensual
            dw_raw[C["date"]] = dw_raw[C["date"]].dt.to_period("M").dt.to_timestamp()

            # Reindex mensual continuo (si hay cierres -> 0)
            full_months = pd.date_range(
                dw_raw[C["date"]].min(),
                dw_raw[C["date"]].max(),
                freq="MS"
            )

            dw = (
                dw_raw.set_index(C["date"])
                      .reindex(full_months)
                      .rename_axis(C["date"])
                      .reset_index()
            )

            # Llena vacíos con 0 para que NO haya trazas “raras” por gaps
            for col in [C["qod"], C["qwd"], C["qgd"], C["qom"], C["qwm"], C["qgm"]]:
                dw[col] = pd.to_numeric(dw[col], errors="coerce").fillna(0)

            # Acumulado de aceite mensual (QOM)
            dw["QOM_ACUM"] = dw[C["qom"]].cumsum()
            dw["QWM_ACUM"] = dw[C["qwm"]].cumsum()
            dw["QGM_ACUM"] = dw[C["qgm"]].cumsum()

            # =========================
            # 2) FIG2: Áreas apiladas (QOM+QWM) + eje secundario con QOM acumulado
            # =========================
            fig2 = make_subplots(
                rows=1,
                cols=1,
                shared_xaxes=True,
                specs=[[{"secondary_y": True}]]
            )

            # ACEITE (verde) - área apilada
            fig2.add_trace(
                go.Scatter(
                    x=dw[C["date"]],
                    y=dw[C["qod"]],
                    name="Qo (bpd)",
                    mode="lines",
                    stackgroup="liq",
                    line=dict(width=0),
                    fillcolor="rgba(44,160,44,0.60)",  # verde
                ),
                secondary_y=False
            )

            # AGUA (azul) - área apilada
            fig2.add_trace(
                go.Scatter(
                    x=dw[C["date"]],
                    y=dw[C["qwd"]],
                    name="Qw (bpd)",
                    mode="lines",
                    stackgroup="liq",
                    line=dict(width=0),
                    fillcolor="rgba(31,119,180,0.60)",  # azul
                ),
                secondary_y=False
            )

            # QOM acumulado (eje secundario)
            fig2.add_trace(
                go.Scatter(
                    x=dw[C["date"]],
                    y=dw["QOM_ACUM"],
                    name="Np (bbl)",
                    mode="lines",
                    line=dict(color="green", width=2),
                ),
                secondary_y=True
            )
                    
            # QWM acumulado (eje secundario)
            fig2.add_trace(
                go.Scatter(
                    x=dw[C["date"]],
                    y=dw["QWM_ACUM"],
                    name="Wp (bbl)",
                    mode="lines",
                    line=dict(color="blue", width=2),
                ),
                secondary_y=True
            )

            fig2.update_layout(
                height=380,
                hovermode="x unified",
                legend_title="Fluido",
                xaxis_title="Fecha",
                template="plotly_white"
            )

            fig2.update_yaxes(
                title_text="ACEITE - AGUA (bpd)",
                secondary_y=False,
                rangemode="tozero"
            )

            fig2.update_yaxes(
                title_text="Np - Wp (bbl)",
                secondary_y=True,
                rangemode="tozero"
            )

            
            c1.markdown(
            """
            <p style="
                text-align:center;
                font-size:25px;
                color:#6E6E6E;
                margin-bottom:1px;
                letter-spacing:1px;
            ">
                PRODUCCIÓN DIARIA
            </p>
            """,
            unsafe_allow_html=True
        )
            
        
            c1.plotly_chart(fig2, width="content")

            # =========================
            # 3) FIG3: Área GAS + eje secundario acumulado
            # =========================
            fig3 = make_subplots(
                rows=1,
                cols=1,
                specs=[[{"secondary_y": True}]]
            )
            
            # 🔴 GAS mensual (área)
            fig3.add_trace(
                go.Scatter(
                    x=dw[C["date"]],
                    y=dw[C["qgd"]],
                    name="Qg (pcd)",
                    mode="lines",
                    fill="tozeroy",
                    line=dict(color="red", width=2),
                    fillcolor="rgba(255,0,0,0.35)"
                ),
                secondary_y=False
            )
            
            # 🔵 GAS acumulado (línea)
            fig3.add_trace(
                go.Scatter(
                    x=dw[C["date"]],
                    y=dw["QGM_ACUM"],
                    name="Gp (pc)",
                    mode="lines",
                    line=dict(color="darkred", width=2)
                ),
                secondary_y=True
            )
            
            # =========================
            # Layout y ejes
            # =========================
            fig3.update_layout(
                height=380,
                hovermode="x unified",
                legend_title="Fluido",
                xaxis_title="Fecha",
                template="plotly_white"
            )
            
            fig3.update_yaxes(
                title_text="GAS (pcd)",
                secondary_y=False,
                rangemode="tozero"
            )
            
            fig3.update_yaxes(
                title_text="Gp (pc)",
                secondary_y=True,
                rangemode="tozero"
            )
            
            c1.plotly_chart(fig3, width="content")

        else:
            st.warning("No hay pozos en el filtro seleccionado.")

        # =========================
        # c2) MULTI-POZO: Perfil QOD por pozo (líneas NO apiladas)
        # =========================
        
        c2.markdown(
        """
        <p style="
            text-align:center;
            font-size:25px;
            color:#6E6E6E;
            margin-bottom:1px;
            letter-spacing:1px;
        ">
            COMPARATIVA DE PERFILES
        </p>
        """,
        unsafe_allow_html=True
    )
        
        c2.subheader("")
        
        # 1) Multiselect de pozos
        sel_wells = c2.multiselect(
            "Selecciona uno o más pozos",
            options=wells_list,
            default=[well] if wells_list and "well" in locals() else [],
            key="ms_wells_tab4"
        )
        
        if not sel_wells:
            c2.info("Selecciona al menos una terminación para visualizar el perfil.")
        else:
            # 2) Selector del eje X: MESES ACTIVO o FECHA
            x_mode = c2.radio(
                "Eje X",
                options=["MESES ACTIVO", "FECHA"],
                horizontal=True,
                key="xmode_tab4"
            )
        
            if x_mode == "MESES ACTIVO":
                xcol = C["mes_act"]
                xlabel = "Meses Activo"
                # Filtra y limpia (mes_act válido)
                df_plot = dff[dff[C["well"]].isin(sel_wells)].copy()
                df_plot = df_plot.dropna(subset=[C["mes_act"], C["qod"], C["well"]])
                df_plot = df_plot[df_plot[C["mes_act"]] > 0]
        
                # Agrega por pozo y mes_act (por si hay duplicados)
                ts = (
                    df_plot
                    .groupby([C["well"], C["mes_act"]], as_index=False)[C["qod"]]
                    .sum()
                    .sort_values([C["well"], C["mes_act"]])
                )
        
            else:  # FECHA
                xcol = C["date"]
                xlabel = "Fecha"
            
                df_plot = dff[dff[C["well"]].isin(sel_wells)].copy()
                df_plot = df_plot.dropna(subset=[C["date"], C["qod"], C["well"]])
            
                # Agrega por pozo y fecha (por si hay duplicados)
                ts_raw = (
                    df_plot
                    .groupby([C["well"], C["date"]], as_index=False)[C["qod"]]
                    .sum()
                    .sort_values([C["well"], C["date"]])
                )
            
                # -------------------------------------------------------
                # ✅ RELLENO DE GAPS: crea fechas faltantes y pone 0
                # (detecta automáticamente si el dataset es diario o mensual)
                # -------------------------------------------------------
                uniq_dates = pd.Series(sorted(ts_raw[C["date"]].unique()))
                if len(uniq_dates) >= 3:
                    diffs = uniq_dates.diff().dt.days.dropna()
                    med = diffs.median() if len(diffs) else 1
                else:
                    med = 1
            
                # Heurística: si mediana >= 25 días, lo tratamos como mensual (MS); si no, diario (D)
                freq = "MS" if med >= 25 else "D"
            
                full_dates = pd.date_range(
                    start=ts_raw[C["date"]].min(),
                    end=ts_raw[C["date"]].max(),
                    freq=freq
                )
            
                # Reindex por pozo y rellena 0
                filled_list = []
                for w, g in ts_raw.groupby(C["well"]):
                    g2 = (
                        g.set_index(C["date"])[[C["qod"]]]
                          .reindex(full_dates, fill_value=0)
                          .rename_axis(C["date"])
                          .reset_index()
                    )
                    g2[C["well"]] = w
                    filled_list.append(g2)
            
                ts = pd.concat(filled_list, ignore_index=True)

        
            # 3) Gráfico: una línea por pozo (NO apiladas)
            fig_multi = px.line(
                ts,
                x=xcol,
                y=C["qod"],
                color=C["well"],  # ✅ una curva por pozo
                labels={
                    xcol: xlabel,
                    C["qod"]: "Qo (bpd)",
                    C["well"]: "Terminación"
                }
            )
        
            fig_multi.update_layout(
                height=380,
                hovermode="x unified",
                legend_title="Pozo"
            )
        
            c2.plotly_chart(fig_multi, width="content")
            
            # ======================================================
            # ACUMULADO DE ACEITE (QOM) POR POZO SELECCIONADO
            # ======================================================
            
            # Trae QOM y vuelve a hacer el merge con ts (que ya tiene fechas completas)
            df_qom = (
                dff[dff[C["well"]].isin(sel_wells)]
                .groupby([C["well"], xcol], as_index=False)[C["qom"]]
                .sum()
            )
            
            # Merge con la grilla completa (ts) para respetar gaps = 0
            ts_qom = (
                ts[[C["well"], xcol]]
                .merge(df_qom, on=[C["well"], xcol], how="left")
            )
            
            ts_qom[C["qom"]] = ts_qom[C["qom"]].fillna(0)
            
            # Suma acumulada por pozo
            ts_qom["QOM_ACUM"] = (
                ts_qom
                .sort_values([C["well"], xcol])
                .groupby(C["well"])[C["qom"]]
                .cumsum()
            )
            
            fig_multi_acum = px.line(
                ts_qom,
                x=xcol,
                y="QOM_ACUM",
                color=C["well"],
                labels={
                    xcol: xlabel,
                    "QOM_ACUM": "Np (bbl)",
                    C["well"]: "Terminación"
                }
            )
            
            fig_multi_acum.update_layout(
                height=380,
                hovermode="x unified",
                legend_title="Pozo"
            )
            
            c2.plotly_chart(fig_multi_acum, width="content")






#agregar la RGA al desempeño de produccin
#desempeño de campañas (Np/pozos activos)
#listado de pozos campeones por campaña








