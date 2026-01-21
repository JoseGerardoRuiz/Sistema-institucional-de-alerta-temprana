import os
import pandas as pd
import streamlit as st

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
ARCH_REND = os.path.join(RUTA_BASE, "datos", "analitica", "rendimiento_academico.csv")
ARCH_ASIG = os.path.join(RUTA_BASE, "datos", "analitica", "resumen_asignaturas.csv")
ARCH_GRP  = os.path.join(RUTA_BASE, "datos", "analitica", "resumen_grupos.csv")

st.set_page_config(page_title="Rendimiento Académico", layout="wide")

@st.cache_data
def cargar():
    df_r = pd.read_csv(ARCH_REND)
    df_a = pd.read_csv(ARCH_ASIG)
    df_g = pd.read_csv(ARCH_GRP)
    return df_r, df_a, df_g

df, asig, grp = cargar()

st.title("📊 Tablero Institucional de Rendimiento Académico")
st.caption("Indicadores de desempeño: aprobación, reprobación, promedios y asignaturas críticas.")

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
k2.metric("% Aprobación", round(f["aprobado"].mean() * 100, 1))
k3.metric("% Reprobación", round(f["reprobado"].mean() * 100, 1))
k4.metric("Promedio", round(f["calificacion"].mean(), 1))

st.divider()

# Asignaturas críticas (a nivel del filtro actual)
st.subheader("Asignaturas críticas (menor tasa de aprobación)")
criticas = (
    f.groupby("asignatura")
    .agg(
        estudiantes=("id_estudiante", "nunique"),
        promedio=("calificacion", "mean"),
        tasa_aprobacion=("aprobado", "mean"),
        tasa_reprobacion=("reprobado", "mean"),
    )
    .reset_index()
    .sort_values(["tasa_aprobacion", "promedio"], ascending=[True, True])
)

n = st.slider("Cantidad de asignaturas a mostrar", 5, 20, 10, 1)
st.dataframe(criticas.head(n), use_container_width=True)

st.divider()

# Detalle (para auditoría institucional)
st.subheader("Detalle de calificaciones (auditoría)")
m = st.slider("Cantidad de registros (detalle)", 20, 300, 50, 10)
detalle = f.sort_values(["reprobado", "calificacion"], ascending=[False, True]).head(m)

cols = ["id_estudiante", "nombre_completo", "grado", "grupo", "periodo", "asignatura", "calificacion", "aprobado", "reprobado"]
st.dataframe(detalle[cols], use_container_width=True)

st.caption("Siguiente mejora: comparativo por grupo y tendencias por periodo (lo agregamos en v2.1).")
