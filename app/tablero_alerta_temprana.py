import os
import pandas as pd
import streamlit as st
import io
import os



NOMBRE_SISTEMA = "SIAE – Sistema Institucional de Analítica Educativa"
NOMBRE_ESCUELA = "ESCUELA PRIMARIA NIÑOS HÉROES"


RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
ARCHIVO = os.path.join(RUTA_BASE, "datos", "analitica", "indice_riesgo_estudiante.csv")
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")
ARCH_REPORTE_RESUMEN = os.path.join(RUTA_ANALITICA, "reporte_riesgo_resumen_SIAE.csv")
ARCH_REPORTE_TOP = os.path.join(RUTA_ANALITICA, "reporte_riesgo_top_SIAE.csv")
ARCH_REPORTE_GRUPO = os.path.join(RUTA_ANALITICA, "reporte_riesgo_por_grupo_SIAE.csv")




st.set_page_config(page_title="Alerta Temprana Escolar", layout="wide")

@st.cache_data
def cargar_datos():
    return pd.read_csv(ARCHIVO)

df = cargar_datos()

def armar_excel_reporte_ejecutivo(resumen_df, top_df, grupo_df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        resumen_df.to_excel(writer, index=False, sheet_name="Resumen")
        top_df.to_excel(writer, index=False, sheet_name="Top Riesgo")
        grupo_df.to_excel(writer, index=False, sheet_name="Riesgo por Grupo")
    return buffer.getvalue()


def exportar_excel(df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="alumnos_en_riesgo")
    return buffer.getvalue()


st.title(NOMBRE_SISTEMA)
st.subheader(f"Escuela: {NOMBRE_ESCUELA}")
st.caption("Módulo: Alerta temprana de riesgo académico en educación primaria.")

st.markdown("### 📄 Reporte ejecutivo (basado en riesgo)")

col_rep1, col_rep2 = st.columns([1, 2])

with col_rep1:
    if st.button("🔄 Generar/actualizar reporte ahora"):
        # Ejecutable manual: le recordamos al usuario qué correr
        st.info("Para actualizar el reporte, ejecuta en terminal:\n\npython src/calcular_indice_riesgo.py\npython src/reporte_ejecutivo_riesgo_siae.py")

with col_rep2:
    if os.path.exists(ARCH_REPORTE_RESUMEN) and os.path.exists(ARCH_REPORTE_TOP) and os.path.exists(ARCH_REPORTE_GRUPO):
        resumen = pd.read_csv(ARCH_REPORTE_RESUMEN)
        top_riesgo = pd.read_csv(ARCH_REPORTE_TOP)
        riesgo_grupo = pd.read_csv(ARCH_REPORTE_GRUPO)

        excel_bytes = armar_excel_reporte_ejecutivo(resumen, top_riesgo, riesgo_grupo)

        st.download_button(
            label="📥 Descargar Reporte Ejecutivo SIAE (Excel)",
            data=excel_bytes,
            file_name="reporte_ejecutivo_SIAE_riesgo.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    else:
        st.warning(
            "Aún no existe el reporte ejecutivo basado en riesgo.\n\n"
            "Ejecuta:\n"
            "python src/calcular_indice_riesgo.py\n"
            "python src/reporte_ejecutivo_riesgo_siae.py"
        )

st.divider()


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


st.subheader("Alumnos en riesgo académico (priorizados)")

n = st.slider("Cantidad de alumnos a mostrar", 10, 100, 30, 10)
top = f.sort_values("indice_riesgo", ascending=False).head(n)

# Botón de exportación
excel_bytes = exportar_excel(top)

st.download_button(
    label="📥 Descargar Excel (alumnos en riesgo)",
    data=excel_bytes,
    file_name="alumnos_en_riesgo_SIAE.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)



columnas = [
    "id_estudiante", "nombre_completo", "grado", "grupo",
    "promedio_general", "porcentaje_asistencia", "porcentaje_no_entrega",
    "total_retardos", "gravedad_total",
    "indice_riesgo", "nivel_de_riesgo",
    "principales_factores"
]


st.dataframe(top[columnas], use_container_width=True)

st.caption("Sugerencia: añade una vista de detalle por estudiante para explicar el 'por qué' del riesgo (lo haremos después).")
