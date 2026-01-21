import os
import pandas as pd
import streamlit as st

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
ARCHIVO = os.path.join(RUTA_BASE, "datos", "analitica", "indice_riesgo_estudiante.csv")

st.set_page_config(page_title="Alerta Temprana Escolar", layout="wide")

@st.cache_data
def cargar_datos():
    return pd.read_csv(ARCHIVO)

df = cargar_datos()

st.title("📌 Sistema Institucional de Alerta Temprana")
st.caption("Identificación de estudiantes en riesgo académico mediante indicadores institucionales.")

# Filtros
c1, c2, c3 = st.columns(3)

with c1:
    grado = st.selectbox("Grado", ["Todos"] + sorted(df["grado"].unique().tolist()))
with c2:
    grupo = st.selectbox("Grupo", ["Todos"] + sorted(df["grupo"].unique().tolist()))
with c3:
    nivel = st.selectbox("Nivel de riesgo", ["Todos", "Alto", "Medio", "Bajo"])

f = df.copy()
if grado != "Todos":
    f = f[f["grado"] == grado]
if grupo != "Todos":
    f = f[f["grupo"] == grupo]
if nivel != "Todos":
    f = f[f["nivel_de_riesgo"] == nivel]

# Indicadores clave
k1, k2, k3, k4 = st.columns(4)
k1.metric("Estudiantes", len(f))
k2.metric("% Riesgo Alto", round((f["nivel_de_riesgo"] == "Alto").mean() * 100, 1))
k3.metric("% Riesgo Medio", round((f["nivel_de_riesgo"] == "Medio").mean() * 100, 1))
k4.metric("% Riesgo Bajo", round((f["nivel_de_riesgo"] == "Bajo").mean() * 100, 1))

st.divider()

busqueda = st.text_input("🔎 Buscar por nombre o ID", "")
if busqueda.strip():
    b = busqueda.strip().lower()
    f = f[
        f["nombre_completo"].str.lower().str.contains(b)
        | f["id_estudiante"].str.lower().str.contains(b)
    ]


st.subheader("Estudiantes con mayor índice de riesgo")
n = st.slider("Cantidad de registros a mostrar", 10, 100, 30, 10)
top = f.sort_values("indice_riesgo", ascending=False).head(n)



columnas = [
    "id_estudiante", "nombre_completo", "grado", "grupo",
    "promedio_general", "porcentaje_asistencia", "porcentaje_no_entrega",
    "total_retardos", "gravedad_total",
    "indice_riesgo", "nivel_de_riesgo",
    "principales_factores"
]


st.dataframe(top[columnas], use_container_width=True)

st.caption("Sugerencia: añade una vista de detalle por estudiante para explicar el 'por qué' del riesgo (lo haremos después).")
