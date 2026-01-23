import os
import numpy as np
import pandas as pd

# =========================
# Rutas base
# =========================
RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
RUTA_ORIGEN = os.path.join(RUTA_BASE, "datos", "origen")
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")

# =========================
# Utilidad: elegir entre real y demo
# =========================
def elegir_archivo(ruta_real, ruta_demo):
    if os.path.exists(ruta_real):
        print(f"📌 Usando datos reales: {ruta_real}")
        return ruta_real
    print(f"ℹ️ Usando datos demo: {ruta_demo}")
    return ruta_demo

# Rutas (si hay real, tomará real; si no, demo)
ARCH_ESTUDIANTES = elegir_archivo(
    os.path.join(RUTA_ORIGEN, "estudiantes_real.csv"),
    os.path.join(RUTA_ORIGEN, "estudiantes.csv"),
)
ARCH_CALIFICACIONES = elegir_archivo(
    os.path.join(RUTA_ORIGEN, "calificaciones_real.csv"),
    os.path.join(RUTA_ORIGEN, "calificaciones.csv"),
)
ARCH_ASISTENCIAS = elegir_archivo(
    os.path.join(RUTA_ORIGEN, "asistencias_real.csv"),
    os.path.join(RUTA_ORIGEN, "asistencias.csv"),
)
ARCH_INCIDENCIAS = elegir_archivo(
    os.path.join(RUTA_ORIGEN, "incidencias_real.csv"),
    os.path.join(RUTA_ORIGEN, "incidencias.csv"),
)
ARCH_ACTIVIDADES = elegir_archivo(
    os.path.join(RUTA_ORIGEN, "actividades_real.csv"),
    os.path.join(RUTA_ORIGEN, "actividades.csv"),
)

def asegurar_carpetas():
    os.makedirs(RUTA_ORIGEN, exist_ok=True)
    os.makedirs(RUTA_ANALITICA, exist_ok=True)

# =========================
# Generación de datos sintéticos (DEMO)
# =========================
def generar_datos_sinteticos(semilla=42, total_estudiantes=300):
    rng = np.random.default_rng(semilla)

    grados = rng.choice([1, 2, 3, 4, 5, 6], size=total_estudiantes, p=[0.16, 0.17, 0.17, 0.17, 0.17, 0.16])
    grupos = rng.choice(["A", "B", "C"], size=total_estudiantes, p=[0.4, 0.35, 0.25])

    estudiantes = pd.DataFrame({
        "id_estudiante": [f"E{str(i+1).zfill(4)}" for i in range(total_estudiantes)],
        "nombre_completo": [f"Estudiante {i+1}" for i in range(total_estudiantes)],
        "grado": grados,
        "grupo": grupos,
        "edad": (6 + grados + rng.integers(0, 2, size=total_estudiantes)).astype(int),
        "sexo": rng.choice(["F", "M"], size=total_estudiantes),
    })

    asignaturas_base = ["Matemáticas", "Español", "Ciencias", "Formación Cívica", "Inglés"]
    periodos = ["P1", "P2", "P3"]

    # Calificaciones: estudiante x asignatura x periodo
    filas_cal = []
    for _, row in estudiantes.iterrows():
        base = rng.normal(80, 8)  # nivel general del alumno
        # Ajuste por grado (leve)
        base += (row["grado"] - 3) * 0.5

        for periodo in periodos:
            for asig in asignaturas_base:
                ruido = rng.normal(0, 10)
                cal = np.clip(base + ruido, 40, 100)
                filas_cal.append([row["id_estudiante"], periodo, asig, float(round(cal, 1))])

    calificaciones = pd.DataFrame(filas_cal, columns=["id_estudiante", "periodo", "asignatura", "calificacion"])

    # Asistencias: 90 días por alumno aprox.
    dias = 90
    filas_asis = []
    for _, row in estudiantes.iterrows():
        # Prob de asistencia relacionada al desempeño
        prom = calificaciones[calificaciones["id_estudiante"] == row["id_estudiante"]]["calificacion"].mean()
        p_asistencia = np.clip(0.92 + (prom - 80) * 0.002, 0.75, 0.99)
        for _d in range(dias):
            asis = 1 if rng.random() < p_asistencia else 0
            # retardos solo si asistió
            retardo = 1 if (asis == 1 and rng.random() < np.clip(0.06 + (0.85 - p_asistencia), 0.01, 0.25)) else 0
            filas_asis.append([row["id_estudiante"], asis, retardo])

    asistencias = pd.DataFrame(filas_asis, columns=["id_estudiante", "asistencia", "retardo"])

    # Incidencias: pocas en primaria
    tipos = ["Conducta", "Tarea", "Respeto", "Material", "Otro"]
    filas_inc = []
    for _, row in estudiantes.iterrows():
        prom = calificaciones[calificaciones["id_estudiante"] == row["id_estudiante"]]["calificacion"].mean()
        p_inc = np.clip(0.02 + (75 - prom) * 0.0015, 0.0, 0.08)
        n = rng.poisson(lam=2) if rng.random() < p_inc else 0
        for _ in range(n):
            tipo = rng.choice(tipos)
            gravedad = int(rng.integers(1, 4))  # 1-3
            filas_inc.append([row["id_estudiante"], tipo, gravedad])

    incidencias = pd.DataFrame(filas_inc, columns=["id_estudiante", "tipo_incidencia", "nivel_gravedad"])

    # Actividades: 30 actividades por alumno
    filas_act = []
    total_acts = 30
    for _, row in estudiantes.iterrows():
        prom = calificaciones[calificaciones["id_estudiante"] == row["id_estudiante"]]["calificacion"].mean()
        p_entrega = np.clip(0.92 + (prom - 80) * 0.003, 0.65, 0.99)
        for _ in range(total_acts):
            entrega = 1 if rng.random() < p_entrega else 0
            dias_retraso = 0
            if entrega == 1 and rng.random() < 0.25:
                dias_retraso = int(rng.integers(1, 6))
            filas_act.append([row["id_estudiante"], entrega, dias_retraso])

    actividades = pd.DataFrame(filas_act, columns=["id_estudiante", "entrega", "dias_retraso"])

    return estudiantes, calificaciones, asistencias, incidencias, actividades

# =========================
# Indicadores
# =========================
def construir_indicadores(estudiantes, calificaciones, asistencias, incidencias, actividades):
    # Indicadores de calificaciones
    ind_cal = (
        calificaciones.groupby("id_estudiante")
        .agg(
            promedio_general=("calificacion", "mean"),
            calificacion_minima=("calificacion", "min"),
        )
        .reset_index()
    )

    # Indicadores de asistencias
    ind_asis = (
        asistencias.groupby("id_estudiante")
        .agg(
            porcentaje_asistencia=("asistencia", "mean"),
            total_retardos=("retardo", "sum"),
            dias_registrados=("asistencia", "count"),
        )
        .reset_index()
    )

    # Indicadores de incidencias
    if incidencias.empty:
        ind_inc = pd.DataFrame({
            "id_estudiante": estudiantes["id_estudiante"],
            "total_incidencias": 0,
            "gravedad_total": 0
        })
    else:
        ind_inc = (
            incidencias.groupby("id_estudiante")
            .agg(
                total_incidencias=("tipo_incidencia", "count"),
                gravedad_total=("nivel_gravedad", "sum"),
            )
            .reset_index()
        )

    # Indicadores de actividades
    ind_act = (
        actividades.groupby("id_estudiante")
        .agg(
            total_actividades=("entrega", "count"),
            actividades_entregadas=("entrega", "sum"),
            dias_retraso_promedio=("dias_retraso", "mean"),
        )
        .reset_index()
    )
    ind_act["actividades_no_entregadas"] = ind_act["total_actividades"] - ind_act["actividades_entregadas"]
    ind_act["porcentaje_no_entrega"] = ind_act["actividades_no_entregadas"] / ind_act["total_actividades"]
    ind_act["dias_retraso_promedio"] = ind_act["dias_retraso_promedio"].fillna(0)

    # Unir todo
    indicadores = (
        estudiantes.merge(ind_cal, on="id_estudiante", how="left")
        .merge(ind_asis, on="id_estudiante", how="left")
        .merge(ind_inc, on="id_estudiante", how="left")
        .merge(ind_act, on="id_estudiante", how="left")
    )

    # Rellenos
    indicadores["total_incidencias"] = indicadores["total_incidencias"].fillna(0)
    indicadores["gravedad_total"] = indicadores["gravedad_total"].fillna(0)
    indicadores["dias_retraso_promedio"] = indicadores["dias_retraso_promedio"].fillna(0)

    return indicadores

# =========================
# Reporte ejecutivo SIAE (basado en indicadores)
# =========================
def construir_reporte_ejecutivo(indicadores):
    total = int(indicadores["id_estudiante"].nunique())

    promedio_general = float(indicadores["promedio_general"].mean())
    asistencia_prom = float(indicadores["porcentaje_asistencia"].mean())
    no_entrega_prom = float(indicadores["porcentaje_no_entrega"].mean())

    # Umbrales institucionales (primaria) - ajustables
    UMBRAL_PROM_BAJO = 70
    UMBRAL_ASIS_BAJA = 0.85
    UMBRAL_NO_ENTREGA = 0.25

    alumnos_prom_bajo = int((indicadores["promedio_general"] < UMBRAL_PROM_BAJO).sum())
    alumnos_asis_baja = int((indicadores["porcentaje_asistencia"] < UMBRAL_ASIS_BAJA).sum())
    alumnos_no_entrega = int((indicadores["porcentaje_no_entrega"] > UMBRAL_NO_ENTREGA).sum())

    resumen = pd.DataFrame({
        "indicador": [
            "Total alumnos",
            "Promedio general (media)",
            "Asistencia promedio (media)",
            "No entrega promedio (media)",
            f"Alumnos con promedio < {UMBRAL_PROM_BAJO}",
            f"Alumnos con asistencia < {int(UMBRAL_ASIS_BAJA*100)}%",
            f"Alumnos con no entrega > {int(UMBRAL_NO_ENTREGA*100)}%",
        ],
        "valor": [
            total,
            round(promedio_general, 2),
            round(asistencia_prom, 3),
            round(no_entrega_prom, 3),
            alumnos_prom_bajo,
            alumnos_asis_baja,
            alumnos_no_entrega,
        ]
    })

    # Top atención prioritaria (regla simple por indicadores)
    # Puntaje de atención: suma ponderada de "problemas"
    puntaje = (
        (UMBRAL_PROM_BAJO - indicadores["promedio_general"]).clip(lower=0) * 1.2
        + (UMBRAL_ASIS_BAJA - indicadores["porcentaje_asistencia"]).clip(lower=0) * 100 * 0.8
        + (indicadores["porcentaje_no_entrega"] - UMBRAL_NO_ENTREGA).clip(lower=0) * 100 * 0.7
        + (indicadores["total_retardos"].fillna(0)) * 0.05
        + (indicadores["gravedad_total"].fillna(0)) * 0.10
    )

    tmp = indicadores.copy()
    tmp["puntaje_atencion"] = puntaje.round(2)

    top_atencion = (
        tmp.sort_values("puntaje_atencion", ascending=False)
        .head(20)
        [["id_estudiante", "nombre_completo", "grado", "grupo",
          "promedio_general", "porcentaje_asistencia", "porcentaje_no_entrega",
          "total_retardos", "gravedad_total", "puntaje_atencion"]]
    )

    resumen_grupos = (
        indicadores.groupby(["grado", "grupo"])
        .agg(
            alumnos=("id_estudiante", "nunique"),
            promedio=("promedio_general", "mean"),
            asistencia=("porcentaje_asistencia", "mean"),
            no_entrega=("porcentaje_no_entrega", "mean"),
        )
        .reset_index()
        .sort_values(["promedio", "asistencia"], ascending=[True, True])
    )

    return resumen, top_atencion, resumen_grupos

# =========================
# Main
# =========================
def main():
    asegurar_carpetas()

    # Detectar reales: SOLO si existen los *_real.csv
    hay_datos_reales = all([
        os.path.exists(os.path.join(RUTA_ORIGEN, "estudiantes_real.csv")),
        os.path.exists(os.path.join(RUTA_ORIGEN, "calificaciones_real.csv")),
        os.path.exists(os.path.join(RUTA_ORIGEN, "asistencias_real.csv")),
        os.path.exists(os.path.join(RUTA_ORIGEN, "incidencias_real.csv")),
        os.path.exists(os.path.join(RUTA_ORIGEN, "actividades_real.csv")),
    ])

    if hay_datos_reales:
        print("📌 Modo PILOTO REAL activado")
        estudiantes = pd.read_csv(ARCH_ESTUDIANTES)
        calificaciones = pd.read_csv(ARCH_CALIFICACIONES)
        asistencias = pd.read_csv(ARCH_ASISTENCIAS)
        incidencias = pd.read_csv(ARCH_INCIDENCIAS)
        actividades = pd.read_csv(ARCH_ACTIVIDADES)
    else:
        print("ℹ️ Modo DEMO activado (datos sintéticos)")
        estudiantes, calificaciones, asistencias, incidencias, actividades = generar_datos_sinteticos()

        # Guardar origen DEMO
        estudiantes.to_csv(os.path.join(RUTA_ORIGEN, "estudiantes.csv"), index=False)
        calificaciones.to_csv(os.path.join(RUTA_ORIGEN, "calificaciones.csv"), index=False)
        asistencias.to_csv(os.path.join(RUTA_ORIGEN, "asistencias.csv"), index=False)
        incidencias.to_csv(os.path.join(RUTA_ORIGEN, "incidencias.csv"), index=False)
        actividades.to_csv(os.path.join(RUTA_ORIGEN, "actividades.csv"), index=False)

        print("✅ Datos DEMO generados en datos/origen/")

    # Construir analítica (indicadores)
    indicadores = construir_indicadores(estudiantes, calificaciones, asistencias, incidencias, actividades)
    indicadores.to_csv(os.path.join(RUTA_ANALITICA, "indicadores_estudiante.csv"), index=False)
    print("✅ Indicadores creados en datos/analitica/indicadores_estudiante.csv")

    # Reporte ejecutivo SIAE (basado en indicadores)
    resumen, top_atencion, resumen_grupos = construir_reporte_ejecutivo(indicadores)

    resumen.to_csv(os.path.join(RUTA_ANALITICA, "reporte_resumen_SIAE.csv"), index=False)
    top_atencion.to_csv(os.path.join(RUTA_ANALITICA, "reporte_top_atencion_SIAE.csv"), index=False)
    resumen_grupos.to_csv(os.path.join(RUTA_ANALITICA, "reporte_resumen_grupos_SIAE.csv"), index=False)

    print("📄 Reportes ejecutivos SIAE generados en datos/analitica/")
    print(" - reporte_resumen_SIAE.csv")
    print(" - reporte_top_atencion_SIAE.csv")
    print(" - reporte_resumen_grupos_SIAE.csv")

if __name__ == "__main__":
    main()
