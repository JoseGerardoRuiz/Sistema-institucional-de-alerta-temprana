import os
import numpy as np
import pandas as pd

# Rutas base
RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
RUTA_ORIGEN = os.path.join(RUTA_BASE, "datos", "origen")
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")

def asegurar_carpetas():
    os.makedirs(RUTA_ORIGEN, exist_ok=True)
    os.makedirs(RUTA_ANALITICA, exist_ok=True)

def generar_datos_sinteticos(semilla=42, total_estudiantes=300):
    rng = np.random.default_rng(semilla)

    # ===== Estudiantes =====
    grados = rng.integers(1, 4, size=total_estudiantes)  # Ejemplo: 1-3 (secundaria)
    grupos = rng.choice(list("ABC"), size=total_estudiantes)

    estudiantes = pd.DataFrame({
        "id_estudiante": [f"E{i:04d}" for i in range(total_estudiantes)],
        "nombre_completo": [f"Estudiante_{i:04d}" for i in range(total_estudiantes)],
        "grado": grados,
        "grupo": grupos,
        "edad": rng.integers(12, 16, size=total_estudiantes),
        "sexo": rng.choice(["F", "M"], size=total_estudiantes, p=[0.5, 0.5]),
    })

    asignaturas = ["Matematicas", "Espanol", "Ciencias", "Historia", "Ingles"]
    periodos = ["P1", "P2", "P3"]

    # ===== Calificaciones =====
    filas = []
    for ide in estudiantes["id_estudiante"]:
        base = rng.normal(75, 12)
        for per in periodos:
            for asig in asignaturas:
                ruido = rng.normal(0, 8)
                calificacion = np.clip(base + ruido + (3 if asig == "Ingles" else 0), 0, 100)
                filas.append((ide, asig, per, float(calificacion)))

    calificaciones = pd.DataFrame(
        filas, columns=["id_estudiante", "asignatura", "periodo", "calificacion"]
    )

    # ===== Asistencias (60 días hábiles) =====
    fechas = pd.date_range("2025-09-01", periods=60, freq="B")
    filas = []
    for ide in estudiantes["id_estudiante"]:
        promedio = calificaciones.loc[calificaciones["id_estudiante"] == ide, "calificacion"].mean()
        prob_asistencia = np.clip(0.85 + (promedio - 70) / 200, 0.65, 0.98)

        for f in fechas:
            asistencia = rng.random() < prob_asistencia
            retardo = bool(asistencia) and (rng.random() < (0.08 + (0.8 - prob_asistencia) * 0.15))
            filas.append((ide, str(f.date()), int(asistencia), int(retardo)))

    asistencias = pd.DataFrame(
        filas, columns=["id_estudiante", "fecha", "asistencia", "retardo"]
    )

    # ===== Incidencias =====
    tipos = ["Disrupcion", "FaltaRespeto", "Pelea"]
    filas = []
    for ide in estudiantes["id_estudiante"]:
        promedio = calificaciones.loc[calificaciones["id_estudiante"] == ide, "calificacion"].mean()
        lam = np.clip(2.5 - (promedio - 60) / 20, 0.3, 5.0)
        num_incidencias = rng.poisson(lam)

        for _ in range(num_incidencias):
            f = rng.choice(fechas)
            tipo = rng.choice(tipos, p=[0.6, 0.3, 0.1])
            gravedad = 1 if tipo == "Disrupcion" else (2 if tipo == "FaltaRespeto" else 3)
            filas.append((ide, str(pd.to_datetime(f).date()), tipo, gravedad))

    incidencias = pd.DataFrame(
        filas, columns=["id_estudiante", "fecha", "tipo_incidencia", "nivel_gravedad"]
    )

    # ===== Actividades =====
    filas = []
    for ide in estudiantes["id_estudiante"]:
        promedio = calificaciones.loc[calificaciones["id_estudiante"] == ide, "calificacion"].mean()
        prob_entrega = np.clip(0.9 + (promedio - 70) / 200, 0.6, 0.98)

        for asig in asignaturas:
            for f in rng.choice(fechas, size=12, replace=False):
                entrega = rng.random() < prob_entrega
                dias_retraso = int(max(0, rng.normal(1.5, 2.0))) if entrega and rng.random() < (1 - prob_entrega) else 0
                filas.append((ide, asig, str(pd.to_datetime(f).date()), int(entrega), dias_retraso))

    actividades = pd.DataFrame(
        filas, columns=["id_estudiante", "asignatura", "fecha", "entrega", "dias_retraso"]
    )

    return estudiantes, calificaciones, asistencias, incidencias, actividades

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

def main():
    asegurar_carpetas()

    estudiantes, calificaciones, asistencias, incidencias, actividades = generar_datos_sinteticos()

    # Guardar origen
    estudiantes.to_csv(os.path.join(RUTA_ORIGEN, "estudiantes.csv"), index=False)
    calificaciones.to_csv(os.path.join(RUTA_ORIGEN, "calificaciones.csv"), index=False)
    asistencias.to_csv(os.path.join(RUTA_ORIGEN, "asistencias.csv"), index=False)
    incidencias.to_csv(os.path.join(RUTA_ORIGEN, "incidencias.csv"), index=False)
    actividades.to_csv(os.path.join(RUTA_ORIGEN, "actividades.csv"), index=False)

    # Construir analítica
    indicadores = construir_indicadores(estudiantes, calificaciones, asistencias, incidencias, actividades)
    indicadores.to_csv(os.path.join(RUTA_ANALITICA, "indicadores_estudiante.csv"), index=False)

    print("✅ Datos generados en datos/origen/")
    print("✅ Indicadores creados en datos/analitica/indicadores_estudiante.csv")

if __name__ == "__main__":
    main()
