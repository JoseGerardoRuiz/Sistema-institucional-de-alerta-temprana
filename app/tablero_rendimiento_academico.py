import os
import io
import pandas as pd
import streamlit as st


def _elegir_archivo(ruta_real, ruta_demo):
    return ruta_real if os.path.exists(ruta_real) else ruta_demo


def _exportar_excel_rendimiento(resumen_materia, grupos_bajo, tendencia_periodo):
    def _escribir(buffer, engine):
        with pd.ExcelWriter(buffer, engine=engine) as writer:
            resumen_materia.to_excel(writer, index=False, sheet_name="Materias")
            grupos_bajo.to_excel(writer, index=False, sheet_name="Grupos")
            tendencia_periodo.to_excel(writer, index=False, sheet_name="Tendencia")

    buffer = io.BytesIO()

    # Intento 1: xlsxwriter (recomendado)
    try:
        _escribir(buffer, "xlsxwriter")
        buffer.seek(0)
        return buffer.getvalue()
    except Exception:
        # Intento 2: openpyxl (fallback)
        buffer = io.BytesIO()
        _escribir(buffer, "openpyxl")
        buffer.seek(0)
        return buffer.getvalue()



def mostrar_rendimiento(nombre_escuela, ciclo_escolar, periodo):
    st.subheader("📚 Rendimiento académico institucional")
    st.caption("Este módulo analiza desempeño por materia, grupo y periodo. Enfoque: primaria.")

    # ===== Rutas =====
    ruta_base = os.path.dirname(os.path.dirname(__file__))
    ruta_origen = os.path.join(ruta_base, "datos", "origen")
    ruta_analitica = os.path.join(ruta_base, "datos", "analitica")

    arch_cal = _elegir_archivo(
        os.path.join(ruta_origen, "calificaciones_real.csv"),
        os.path.join(ruta_origen, "calificaciones.csv"),
    )

    # ===== Carga =====
    if not os.path.exists(arch_cal):
        st.error("No se encontró el archivo de calificaciones. Ejecuta primero: python src/preparar_datos.py")
        st.stop()

    cal = pd.read_csv(arch_cal)

    # Validación mínima
    requeridas = {"id_estudiante", "periodo", "asignatura", "calificacion"}
    faltantes = sorted(list(requeridas - set(cal.columns)))
    if faltantes:
        st.error("Faltan columnas requeridas en calificaciones: " + ", ".join(faltantes))
        st.stop()

    # ===== (Opcional) Enriquecer con grado/grupo si existe el riesgo =====
    arch_riesgo = os.path.join(ruta_analitica, "indice_riesgo_estudiante.csv")
    if os.path.exists(arch_riesgo):
        df_riesgo = pd.read_csv(arch_riesgo)
        cols_meta = [c for c in ["id_estudiante", "grado", "grupo", "nombre_completo"] if c in df_riesgo.columns]
        meta = df_riesgo[cols_meta].drop_duplicates("id_estudiante")
        cal = cal.merge(meta, on="id_estudiante", how="left")

    # ===== Filtros =====
    st.markdown("### Filtros del módulo")
    col1, col2 = st.columns(2)

    periodos = ["Todos"] + sorted(cal["periodo"].dropna().unique().tolist())
    asignaturas = ["Todas"] + sorted(cal["asignatura"].dropna().unique().tolist())

    with col1:
        periodo_sel = st.selectbox("Periodo", periodos, index=0)
    with col2:
        asignatura_sel = st.selectbox("Asignatura", asignaturas, index=0)

    cal_f = cal.copy()
    if periodo_sel != "Todos":
        cal_f = cal_f[cal_f["periodo"] == periodo_sel]
    if asignatura_sel != "Todas":
        cal_f = cal_f[cal_f["asignatura"] == asignatura_sel]

    # ===== Métricas institucionales =====
    st.markdown("### Indicadores clave")
    UMBRAL_BAJO = 70

    promedio = float(cal_f["calificacion"].mean()) if len(cal_f) else 0.0
    pct_bajo = float((cal_f["calificacion"] < UMBRAL_BAJO).mean() * 100) if len(cal_f) else 0.0

    k1, k2, k3 = st.columns(3)
    k1.metric("Registros de calificación", len(cal_f))
    k2.metric("Promedio (media)", round(promedio, 2))
    k3.metric(f"% debajo de {UMBRAL_BAJO}", round(pct_bajo, 1))

    st.divider()

    # ===== 1) Materias críticas =====
    st.markdown("### Materias críticas (promedio y % debajo de umbral)")
    resumen_materia = (
        cal_f.groupby("asignatura")
        .agg(
            promedio=("calificacion", "mean"),
            pct_bajo=( "calificacion", lambda s: (s < UMBRAL_BAJO).mean() * 100),
            registros=("calificacion", "count"),
        )
        .reset_index()
    )
    resumen_materia["promedio"] = resumen_materia["promedio"].round(2)
    resumen_materia["pct_bajo"] = resumen_materia["pct_bajo"].round(1)
    resumen_materia = resumen_materia.sort_values(["pct_bajo", "promedio"], ascending=[False, True])

    st.dataframe(resumen_materia, use_container_width=True)
    if len(resumen_materia):
        st.bar_chart(resumen_materia.set_index("asignatura")[["pct_bajo"]])

    st.divider()

    # ===== 2) Grupos con bajo desempeño (si existe grado/grupo) =====
    st.markdown("### Grupos con bajo desempeño")
    if "grado" in cal_f.columns and "grupo" in cal_f.columns:
        grupos_bajo = (
            cal_f.groupby(["grado", "grupo"])
            .agg(
                promedio=("calificacion", "mean"),
                pct_bajo=("calificacion", lambda s: (s < UMBRAL_BAJO).mean() * 100),
                registros=("calificacion", "count"),
            )
            .reset_index()
        )
        grupos_bajo["promedio"] = grupos_bajo["promedio"].round(2)
        grupos_bajo["pct_bajo"] = grupos_bajo["pct_bajo"].round(1)
        grupos_bajo = grupos_bajo.sort_values(["pct_bajo", "promedio"], ascending=[False, True])

        st.dataframe(grupos_bajo, use_container_width=True)
    else:
        grupos_bajo = pd.DataFrame({"nota": ["No hay columnas grado/grupo disponibles (se llenan si existe indice_riesgo_estudiante.csv)."]})
        st.info(grupos_bajo.iloc[0, 0])

    st.divider()

    # ===== 3) Tendencia por periodo =====
    st.markdown("### Tendencia por periodo (promedio)")
    tendencia_periodo = (
        cal.groupby("periodo")
        .agg(promedio=("calificacion", "mean"))
        .reset_index()
        .sort_values("periodo")
    )
    tendencia_periodo["promedio"] = tendencia_periodo["promedio"].round(2)

    st.line_chart(tendencia_periodo.set_index("periodo")[["promedio"]])
    st.dataframe(tendencia_periodo, use_container_width=True)

    st.divider()

    # ===== Exportación =====
    st.markdown("### Exportación")
    try:
        excel_bytes = _exportar_excel_rendimiento(resumen_materia, grupos_bajo, tendencia_periodo)

        st.download_button(
            label="📥 Descargar reporte de rendimiento (Excel)",
            data=excel_bytes,
            file_name="reporte_rendimiento_academico_SIAE.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as e:
        st.error("No se pudo generar el Excel del reporte de rendimiento.")
        st.exception(e)

    st.caption(f"Escuela: {nombre_escuela} | Ciclo: {ciclo_escolar} | Corte: {periodo}")
