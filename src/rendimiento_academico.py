import os
import pandas as pd
import numpy as np

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
RUTA_ORIGEN = os.path.join(RUTA_BASE, "datos", "origen")
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")

ARCH_EST = os.path.join(RUTA_ORIGEN, "estudiantes.csv")
ARCH_CAL = os.path.join(RUTA_ORIGEN, "calificaciones.csv")

def asegurar_carpetas():
    os.makedirs(RUTA_ANALITICA, exist_ok=True)

def construir_rendimiento():
    estudiantes = pd.read_csv(ARCH_EST)
    calificaciones = pd.read_csv(ARCH_CAL)

    # Unimos para tener grado/grupo
    df = calificaciones.merge(
        estudiantes[["id_estudiante", "grado", "grupo", "nombre_completo"]],
        on="id_estudiante",
        how="left"
    )

    # Reglas institucionales (ajustables)
    UMBRAL_APROBACION = 70

    df["aprobado"] = (df["calificacion"] >= UMBRAL_APROBACION).astype(int)
    df["reprobado"] = (df["calificacion"] < UMBRAL_APROBACION).astype(int)

    # KPI por registro (útil para analítica)
    df["brecha_aprobacion"] = (UMBRAL_APROBACION - df["calificacion"]).clip(lower=0)

    return df

def resumen_asignaturas(df):
    res = (
        df.groupby(["periodo", "asignatura"])
        .agg(
            estudiantes=("id_estudiante", "nunique"),
            promedio=("calificacion", "mean"),
            minimo=("calificacion", "min"),
            maximo=("calificacion", "max"),
            tasa_aprobacion=("aprobado", "mean"),
            tasa_reprobacion=("reprobado", "mean"),
            brecha_promedio=("brecha_aprobacion", "mean"),
        )
        .reset_index()
    )
    return res

def resumen_grupos(df):
    res = (
        df.groupby(["periodo", "grado", "grupo"])
        .agg(
            estudiantes=("id_estudiante", "nunique"),
            promedio=("calificacion", "mean"),
            tasa_aprobacion=("aprobado", "mean"),
            tasa_reprobacion=("reprobado", "mean"),
        )
        .reset_index()
    )
    return res

def main():
    asegurar_carpetas()

    df = construir_rendimiento()

    archivo_rend = os.path.join(RUTA_ANALITICA, "rendimiento_academico.csv")
    df.to_csv(archivo_rend, index=False)

    asig = resumen_asignaturas(df)
    archivo_asig = os.path.join(RUTA_ANALITICA, "resumen_asignaturas.csv")
    asig.to_csv(archivo_asig, index=False)

    grp = resumen_grupos(df)
    archivo_grp = os.path.join(RUTA_ANALITICA, "resumen_grupos.csv")
    grp.to_csv(archivo_grp, index=False)

    print("✅ Rendimiento académico listo:")
    print(f" - {archivo_rend}")
    print(f" - {archivo_asig}")
    print(f" - {archivo_grp}")

if __name__ == "__main__":
    main()
