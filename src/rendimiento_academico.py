import os
import pandas as pd
import numpy as np

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
RUTA_ORIGEN = os.path.join(RUTA_BASE, "datos", "origen")
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")

ARCH_EST = os.path.join(RUTA_ORIGEN, "estudiantes.csv")
ARCH_CAL = os.path.join(RUTA_ORIGEN, "calificaciones.csv")

UMBRAL_APROBACION = 70

def asegurar_carpetas():
    os.makedirs(RUTA_ANALITICA, exist_ok=True)

def orden_periodo(valor):
    """
    Ordena periodos tipo P1, P2, P3... Si no cumple, lo manda al final.
    """
    try:
        v = str(valor).strip().upper()
        if v.startswith("P"):
            return int(v[1:])
    except:
        pass
    return 999

def construir_rendimiento():
    estudiantes = pd.read_csv(ARCH_EST)
    calificaciones = pd.read_csv(ARCH_CAL)

    df = calificaciones.merge(
        estudiantes[["id_estudiante", "grado", "grupo", "nombre_completo"]],
        on="id_estudiante",
        how="left"
    )

    df["aprobado"] = (df["calificacion"] >= UMBRAL_APROBACION).astype(int)
    df["reprobado"] = (df["calificacion"] < UMBRAL_APROBACION).astype(int)

    # Brecha a aprobación (0 si ya aprobó)
    df["brecha_aprobacion"] = (UMBRAL_APROBACION - df["calificacion"]).clip(lower=0)

    # Orden del periodo para gráficas
    df["periodo_orden"] = df["periodo"].apply(orden_periodo)

    return df

def resumen_asignaturas(df):
    res = (
        df.groupby(["periodo", "periodo_orden", "asignatura"])
        .agg(
            estudiantes=("id_estudiante", "nunique"),
            promedio=("calificacion", "mean"),
            tasa_aprobacion=("aprobado", "mean"),
            tasa_reprobacion=("reprobado", "mean"),
            brecha_promedio=("brecha_aprobacion", "mean"),
        )
        .reset_index()
        .sort_values(["periodo_orden", "tasa_aprobacion", "promedio"], ascending=[True, True, True])
    )
    return res

def resumen_grupos(df):
    res = (
        df.groupby(["periodo", "periodo_orden", "grado", "grupo"])
        .agg(
            estudiantes=("id_estudiante", "nunique"),
            promedio=("calificacion", "mean"),
            tasa_aprobacion=("aprobado", "mean"),
            tasa_reprobacion=("reprobado", "mean"),
        )
        .reset_index()
        .sort_values(["periodo_orden", "tasa_aprobacion", "promedio"], ascending=[True, False, False])
    )
    return res

def resumen_periodo(df):
    res = (
        df.groupby(["periodo", "periodo_orden"])
        .agg(
            estudiantes=("id_estudiante", "nunique"),
            promedio=("calificacion", "mean"),
            tasa_aprobacion=("aprobado", "mean"),
            tasa_reprobacion=("reprobado", "mean"),
        )
        .reset_index()
        .sort_values("periodo_orden")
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

    per = resumen_periodo(df)
    archivo_per = os.path.join(RUTA_ANALITICA, "resumen_periodo.csv")
    per.to_csv(archivo_per, index=False)

    print("✅ Rendimiento académico v2.1 listo:")
    print(f" - {archivo_rend}")
    print(f" - {archivo_asig}")
    print(f" - {archivo_grp}")
    print(f" - {archivo_per}")

if __name__ == "__main__":
    main()
