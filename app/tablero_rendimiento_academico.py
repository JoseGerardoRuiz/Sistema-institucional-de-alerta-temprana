import os
import pandas as pd
import streamlit as st
import plotly.express as px

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
ARCH_REND = os.path.join(RUTA_BASE, "datos", "analitica", "rendimiento_academico.csv")
ARCH_ASIG = os.path.join(RUTA_BASE, "datos", "analitica", "resumen_asignaturas.csv")
ARCH_GRP  = os.path.join(RUTA_BASE, "datos", "analitica", "resumen_grupos.csv")
ARCH_PER  = os.path.join(RUTA_BASE, "datos", "analitica", "resumen_periodo.csv")

UMBRAL_APROBACION = 70

st.set_page_config(page_title="Rendimiento Académico v2.1", layout="wide")

@st.cache_data
def cargar():
    df_r = pd.read_csv(ARCH_REND)
    df_a = pd.read_csv(ARCH_ASIG)
    df_g = pd.read_csv(ARCH_GRP)
    df_p = pd.read_csv(ARCH_PER)
    return df_r, df_a, df_g, df_p

df, asig, grp, per = cargar()




st.title("📊 Tablero Institucional de Rendimiento Académico (v2.1)")
st.caption("Aprobación, reprobación, tendencias por periodo, grupos y asignaturas críticas.")

# ===== Filtros =====
c1, c2, c3, c4 = st.columns(4)
with c1:
    periodo_sel = st.selectbox("Periodo", ["Todos"] + sorted(df["periodo"].unique().tolist(), key=lambda x: df.loc[df["periodo"]==x, "periodo_orden"].iloc[0]))
with c2:
    grado_sel = st.selectbox("Grado", ["Todos"] + sorted(df["grado"].unique().tolist()))
with c3:
    grupo_sel = st.selectbox("Grupo", ["Todos"] + sorted(df["grupo"].unique().tolist()))
with c4:
    asignatura_sel = st.selectbox("Asignatura", ["Todas"] + sorted(df["asignatura"].unique().tolist()))

f = df.copy()
if periodo_sel != "Todos":
    f = f[f["periodo"] == periodo_sel]
if grado_sel != "Todos":
    f = f[f["grado"] == grado_sel]
if grupo_sel != "Todos":
    f = f[f["grupo"] == grupo_sel]
if asignatura_sel != "Todas":
    f = f[f["asignatura"] == asignatura_sel]

# ===== KPIs =====
k1, k2, k3, k4 = st.columns(4)
k1.metric("Registros", len(f))
k2.metric("% Aprobación", round(f["aprobado"].mean() * 100, 1))
k3.metric("% Reprobación", round(f["reprobado"].mean() * 100, 1))
k4.metric("Promedio", round(f["calificacion"].mean(), 1))

st.divider()

# ===== Tendencias por periodo =====
st.subheader("📈 Tendencias por periodo (promedio y aprobación)")

# Construimos tendencia con el filtro actual (excepto periodo, para ver evolución)
t = df.copy()
if grado_sel != "Todos":
    t = t[t["grado"] == grado_sel]
if grupo_sel != "Todos":
    t = t[t["grupo"] == grupo_sel]
if asignatura_sel != "Todas":
    t = t[t["asignatura"] == asignatura_sel]

tend = (
    t.groupby(["periodo", "periodo_orden"])
    .agg(
        promedio=("calificacion", "mean"),
        tasa_aprobacion=("aprobado", "mean"),
        registros=("calificacion", "count"),
    )
    .reset_index()
    .sort_values("periodo_orden")
)
tend["%_aprobacion"] = tend["tasa_aprobacion"] * 100

colA, colB = st.columns(2)
with colA:
    fig1 = px.line(tend, x="periodo", y="promedio", markers=True, title="Promedio por periodo")
    st.plotly_chart(fig1, use_container_width=True)
with colB:
    fig2 = px.line(tend, x="periodo", y="%_aprobacion", markers=True, title="% Aprobación por periodo")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ===== Asignaturas críticas con semáforo =====
st.subheader("🚦 Asignaturas críticas (semáforo institucional)")

crit = (
    f.groupby("asignatura")
    .agg(
        estudiantes=("id_estudiante", "nunique"),
        promedio=("calificacion", "mean"),
        tasa_aprobacion=("aprobado", "mean"),
        tasa_reprobacion=("reprobado", "mean"),
        brecha_promedio=("brecha_aprobacion", "mean"),
    )
    .reset_index()
)

# Semáforo por tasa de aprobación (ajustable)
def semaforo(tasa_aprob):
    if tasa_aprob < 0.65:
        return "Rojo (Crítica)"
    if tasa_aprob < 0.80:
        return "Amarillo (Atención)"
    return "Verde (Estable)"

crit["semaforo"] = crit["tasa_aprobacion"].apply(semaforo)

crit = crit.sort_values(["tasa_aprobacion", "promedio"], ascending=[True, True])

n_asig = st.slider("Cantidad de asignaturas a mostrar", 5, 20, 10, 1)
st.dataframe(
    crit.head(n_asig)[
        ["asignatura", "semaforo", "estudiantes", "promedio", "tasa_aprobacion", "tasa_reprobacion", "brecha_promedio"]
    ],
    use_container_width=True
)

st.divider()

# ===== Ranking de grupos =====
st.subheader("🏫 Ranking de grupos (mejor / peor desempeño)")

g = df.copy()
if periodo_sel != "Todos":
    g = g[g["periodo"] == periodo_sel]
if grado_sel != "Todos":
    g = g[g["grado"] == grado_sel]
if asignatura_sel != "Todas":
    g = g[g["asignatura"] == asignatura_sel]

ranking = (
    g.groupby(["grado", "grupo"])
    .agg(
        estudiantes=("id_estudiante", "nunique"),
        promedio=("calificacion", "mean"),
        tasa_aprobacion=("aprobado", "mean"),
        tasa_reprobacion=("reprobado", "mean"),
    )
    .reset_index()
)
ranking["%_aprobacion"] = ranking["tasa_aprobacion"] * 100
ranking = ranking.sort_values(["%_aprobacion", "promedio"], ascending=[False, False])

col1, col2 = st.columns(2)
top_n = st.slider("Cantidad de grupos a mostrar", 3, 15, 5, 1)

with col1:
    st.markdown("**Top mejores grupos**")
    st.dataframe(ranking.head(top_n), use_container_width=True)

with col2:
    st.markdown("**Top grupos con mayor atención**")
    st.dataframe(ranking.tail(top_n).sort_values(["%_aprobacion", "promedio"], ascending=[True, True]), use_container_width=True)

st.divider()

# ===== Casos urgentes: brecha a aprobación =====
st.subheader("🧯 Casos urgentes (estudiantes más lejos del umbral de aprobación)")

urg = f.copy()
urg = urg[urg["reprobado"] == 1].copy()
urg = urg.sort_values("brecha_aprobacion", ascending=False)

n_urg = st.slider("Cantidad de casos urgentes", 10, 100, 20, 10)

cols_urg = [
    "id_estudiante", "nombre_completo", "grado", "grupo",
    "periodo", "asignatura", "calificacion", "brecha_aprobacion"
]
st.dataframe(urg.head(n_urg)[cols_urg], use_container_width=True)

st.caption("Siguiente mejora sugerida (v2.2): comparativo por docente (si hay dato), distribución por rangos y exportación a Excel/PDF.")
