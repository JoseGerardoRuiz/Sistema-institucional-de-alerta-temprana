import os
import pandas as pd
import streamlit as st

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
ARCH_PRED = os.path.join(RUTA_BASE, "datos", "analitica", "prediccion_reprobacion.csv")

st.set_page_config(page_title="Predicción de Reprobación", layout="wide")

@st.cache_data
def cargar():
    return pd.read_csv(ARCH_PRED)

df = cargar()




st.title("🤖 Tablero Institucional de Predicción de Reprobación")
st.caption("Probabilidad estimada de reprobación por estudiante–asignatura–periodo (modelo ML interpretable).")

# Filtros
c1, c2, c3, c4 = st.columns(4)
with c1:
    periodo = st.selectbox("Periodo", ["Todos"] + sorted(df["periodo"].unique().tolist()))
with c2:
    grado = st.selectbox("Grado", ["Todos"] + sorted(df["grado"].unique().tolist()))
with c3:
    grupo = st.selectbox("Grupo", ["Todos"] + sorted(df["grupo"].unique().tolist()))
with c4:
    asignatura = st.selectbox("Asignatura", ["Todas"] + sorted(df["asignatura"].unique().tolist()))

f = df.copy()
if periodo != "Todos":
    f = f[f["periodo"] == periodo]
if grado != "Todos":
    f = f[f["grado"] == grado]
if grupo != "Todos":
    f = f[f["grupo"] == grupo]
if asignatura != "Todas":
    f = f[f["asignatura"] == asignatura]

# KPIs
k1, k2, k3, k4 = st.columns(4)
k1.metric("Registros", len(f))
k2.metric("% Predicción Alto", round((f["nivel_predicho"] == "Alto").mean() * 100, 1))
k3.metric("% Predicción Medio", round((f["nivel_predicho"] == "Medio").mean() * 100, 1))
k4.metric("Promedio Prob. Reprobación", round(f["prob_reprobacion"].mean() * 100, 1))

st.divider()

busqueda = st.text_input("🔎 Buscar por nombre o ID", "")
if busqueda.strip():
    b = busqueda.strip().lower()
    f = f[
        f["nombre_completo"].str.lower().str.contains(b)
        | f["id_estudiante"].str.lower().str.contains(b)
    ]

st.subheader("Casos priorizados (mayor probabilidad de reprobación)")
n = st.slider("Cantidad de registros a mostrar", 10, 200, 30, 10)

cols = [
    "id_estudiante", "nombre_completo", "grado", "grupo",
    "periodo", "asignatura", "calificacion", "brecha_aprobacion",
    "%_prob_reprobacion", "nivel_predicho"
]
cols = [c for c in cols if c in f.columns]

top = f.sort_values(["prob_reprobacion", "brecha_aprobacion"], ascending=[False, False]).head(n)
st.dataframe(top[cols], use_container_width=True)

st.caption("Siguiente mejora sugerida (v3.1): explicación de contribuciones (importancia de variables) y comparación reglas vs modelo.")
