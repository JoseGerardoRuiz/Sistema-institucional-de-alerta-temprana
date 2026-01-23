import os
import io
from datetime import datetime
import pandas as pd
import streamlit as st

from tablero_rendimiento_academico import mostrar_rendimiento


NOMBRE_SISTEMA = "SIAE – Sistema Institucional de Analítica Educativa"
NOMBRE_ESCUELA = "ESCUELA PRIMARIA NIÑOS HÉROES"

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
ARCHIVO = os.path.join(RUTA_BASE, "datos", "analitica", "indice_riesgo_estudiante.csv")
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")
ARCH_REPORTE_RESUMEN = os.path.join(RUTA_ANALITICA, "reporte_riesgo_resumen_SIAE.csv")
ARCH_REPORTE_TOP = os.path.join(RUTA_ANALITICA, "reporte_riesgo_top_SIAE.csv")
ARCH_REPORTE_GRUPO = os.path.join(RUTA_ANALITICA, "reporte_riesgo_por_grupo_SIAE.csv")

st.set_page_config(page_title="Alerta Temprana Escolar", layout="wide")

st.sidebar.header("📌 Configuración institucional (piloto)")

nombre_escuela = st.sidebar.text_input("Escuela", NOMBRE_ESCUELA)
ciclo_escolar = st.sidebar.text_input("Ciclo escolar", "2025–2026")
periodo = st.sidebar.text_input("Periodo / Corte", "Enero 2026")
responsable = st.sidebar.text_input("Responsable del reporte", "Coordinación Académica")
contacto = st.sidebar.text_input("Contacto (correo)", "direccion@escuela.mx")

st.sidebar.caption("Estos datos aparecen en la portada del Paquete Director.")


@st.cache_data
def cargar_datos():
    return pd.read_csv(ARCHIVO)

df = cargar_datos()

COLUMNAS_REQUERIDAS = [
    "id_estudiante", "nombre_completo", "grado", "grupo",
    "indice_riesgo", "nivel_de_riesgo"
]

faltantes = [c for c in COLUMNAS_REQUERIDAS if c not in df.columns]
if faltantes:
    st.error("Faltan columnas requeridas en el archivo de riesgo: " + ", ".join(faltantes))
    st.stop()


def armar_excel_reporte_ejecutivo(resumen_df, top_df, grupo_df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        resumen_df.to_excel(writer, index=False, sheet_name="Resumen")
        top_df.to_excel(writer, index=False, sheet_name="Top Riesgo")
        grupo_df.to_excel(writer, index=False, sheet_name="Riesgo por Grupo")
    return buffer.getvalue()

def armar_paquete_director_excel(
    nombre_sistema,
    nombre_escuela,
    ciclo_escolar,
    periodo,
    responsable,
    contacto,
    alumnos_riesgo_df,
    resumen_df,
    top_df,
    grupo_df
):
    buffer = io.BytesIO()

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")

    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        # ===== Portada =====
        portada = pd.DataFrame({
            "campo": [
                "Sistema",
                "Escuela",
                "Ciclo escolar",
                "Periodo / Corte",
                "Responsable",
                "Contacto",
                "Fecha de generación",
                "Contenido del paquete"
            ],
            "valor": [
                nombre_sistema,
                nombre_escuela,
                ciclo_escolar,
                periodo,
                responsable,
                contacto,
                fecha,
                "Portada + Alumnos en riesgo (vista actual) + Reporte ejecutivo (riesgo)"
            ]
        })

        portada.to_excel(writer, index=False, sheet_name="Portada")


        # ===== Alumnos en riesgo (vista actual) =====
        alumnos_riesgo_df.to_excel(writer, index=False, sheet_name="Alumnos en Riesgo")

        # ===== Reporte ejecutivo (riesgo) =====
        resumen_df.to_excel(writer, index=False, sheet_name="Resumen")
        top_df.to_excel(writer, index=False, sheet_name="Top Riesgo")
        grupo_df.to_excel(writer, index=False, sheet_name="Riesgo por Grupo")

        # (Opcional) Ajustes mínimos de ancho para Portada (se ve más “director”)
        workbook = writer.book
        ws = writer.sheets["Portada"]
        ws.set_column(0, 0, 22)  # columna "campo"
        ws.set_column(1, 1, 55)  # columna "valor"

    return buffer.getvalue()

def exportar_excel(df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="alumnos_en_riesgo")
    return buffer.getvalue()

st.title(NOMBRE_SISTEMA)
st.subheader(f"Escuela: {nombre_escuela}")
st.caption("Módulo: Alerta temprana de riesgo académico en educación primaria.")
st.caption(f"Datos actualizados al: **{periodo}** | Ciclo escolar: **{ciclo_escolar}**")

tabs = st.tabs(["🚨 Alerta temprana", "📚 Rendimiento académico"])
with tabs[1]:
    mostrar_rendimiento(nombre_escuela, ciclo_escolar, periodo)



# =========================
# 1) Construimos la vista ACTUAL de alumnos (para usarla en el Paquete Director)
# =========================

with tabs[0]:

    st.subheader("Filtros")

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

    busqueda = st.text_input("🔎 Buscar por nombre o ID", "")
    if busqueda.strip():
      b = busqueda.strip().lower()
      f = f[
        f["nombre_completo"].str.lower().str.contains(b)
        | f["id_estudiante"].str.lower().str.contains(b)
    ]

    n = st.slider("Cantidad de alumnos a mostrar", 10, 100, 30, 10)

    alumnos_riesgo_vista = (
      f.sort_values("indice_riesgo", ascending=False)
      .head(n)
)
    top = alumnos_riesgo_vista  # alias por compatibilidad

    st.divider()

# =========================
# 2) Reporte Ejecutivo (basado en riesgo) + Paquete Director (arriba)
# =========================
    st.markdown("### 📄 Reporte ejecutivo (basado en riesgo)")

    col_rep1, col_rep2 = st.columns([1, 2])

    with col_rep1:
      if st.button("🔄 Generar/actualizar reporte ahora"):
        st.info("Para actualizar el reporte, ejecuta en la terminal:")
        st.code("python src/calcular_indice_riesgo.py\npython src/reporte_ejecutivo_riesgo_siae.py")

    with col_rep2:
      if (
        os.path.exists(ARCH_REPORTE_RESUMEN)
        and os.path.exists(ARCH_REPORTE_TOP)
        and os.path.exists(ARCH_REPORTE_GRUPO)
    ):
        resumen = pd.read_csv(ARCH_REPORTE_RESUMEN)
        top_riesgo = pd.read_csv(ARCH_REPORTE_TOP)
        riesgo_grupo = pd.read_csv(ARCH_REPORTE_GRUPO)

        excel_bytes_reporte = armar_excel_reporte_ejecutivo(resumen, top_riesgo, riesgo_grupo)

        st.download_button(
            label="📥 Descargar Reporte Ejecutivo SIAE (Excel)",
            data=excel_bytes_reporte,
            file_name="reporte_ejecutivo_SIAE_riesgo.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        paquete = armar_paquete_director_excel(
            NOMBRE_SISTEMA,
            nombre_escuela,
            ciclo_escolar,
            periodo,
            responsable,
            contacto,
            alumnos_riesgo_vista,
            resumen,
            top_riesgo,
            riesgo_grupo,
        )



        st.download_button(
            label="🏫 Descargar Paquete Director (Excel)",
            data=paquete,
            file_name="paquete_director_SIAE.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
      else:
        st.warning(
            "Aún no existe el reporte ejecutivo basado en riesgo.\n\n"
            "Ejecuta:\n"
            "python src/calcular_indice_riesgo.py\n"
            "python src/reporte_ejecutivo_riesgo_siae.py"
        )

    st.divider()

# =========================
# 3) KPIs
# =========================
k1, k2, k3, k4 = st.columns(4)
k1.metric("Estudiantes (vista actual)", len(f))
k2.metric("% Riesgo Alto", round((f["nivel_de_riesgo"] == "Alto").mean() * 100, 1))
k3.metric("% Riesgo Medio", round((f["nivel_de_riesgo"] == "Medio").mean() * 100, 1))
k4.metric("% Riesgo Bajo", round((f["nivel_de_riesgo"] == "Bajo").mean() * 100, 1))

st.divider()

# =========================
# 4) Exportación de alumnos en riesgo (vista actual) + tabla
# =========================
excel_bytes_alumnos = exportar_excel(top)

st.download_button(
    label="📥 Descargar Excel (alumnos en riesgo - vista actual)",
    data=excel_bytes_alumnos,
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
columnas = [c for c in columnas if c in top.columns]

st.subheader("Alumnos en riesgo académico (priorizados)")
st.dataframe(top[columnas], use_container_width=True)

st.caption("Sugerencia: añadir una vista de detalle por estudiante para explicar el 'por qué' del riesgo (siguiente mejora).")
