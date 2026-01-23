import os
import pandas as pd

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")

ARCH_RIESGO = os.path.join(RUTA_ANALITICA, "indice_riesgo_estudiante.csv")

def main():
    if not os.path.exists(ARCH_RIESGO):
        raise FileNotFoundError(
            "No existe datos/analitica/indice_riesgo_estudiante.csv. "
            "Ejecuta antes: python src/calcular_indice_riesgo.py"
        )

    df = pd.read_csv(ARCH_RIESGO)

    # ===== Resumen ejecutivo =====
    total = int(df["id_estudiante"].nunique())

    dist = (
        df["nivel_de_riesgo"]
        .value_counts(normalize=True)
        .mul(100)
        .round(1)
        .to_dict()
    )

    resumen = pd.DataFrame({
        "indicador": [
            "Total alumnos",
            "% Riesgo Alto",
            "% Riesgo Medio",
            "% Riesgo Bajo",
            "Índice de riesgo promedio",
            "Índice de riesgo máximo",
        ],
        "valor": [
            total,
            dist.get("Alto", 0.0),
            dist.get("Medio", 0.0),
            dist.get("Bajo", 0.0),
            round(float(df["indice_riesgo"].mean()), 2),
            round(float(df["indice_riesgo"].max()), 2),
        ]
    })

    # ===== Top alumnos en riesgo (para intervención inmediata) =====
    columnas_top = [
        "id_estudiante", "nombre_completo", "grado", "grupo",
        "indice_riesgo", "nivel_de_riesgo", "principales_factores",
        "promedio_general", "porcentaje_asistencia", "porcentaje_no_entrega",
        "total_retardos", "gravedad_total"
    ]
    columnas_top = [c for c in columnas_top if c in df.columns]

    top = (
        df.sort_values(["indice_riesgo"], ascending=False)
        .head(25)
        [columnas_top]
    )

    # ===== Riesgo por grupo (para decisiones de dirección) =====
    por_grupo = (
        df.groupby(["grado", "grupo"])
        .agg(
            alumnos=("id_estudiante", "nunique"),
            indice_riesgo_promedio=("indice_riesgo", "mean"),
            pct_alto=("nivel_de_riesgo", lambda s: (s == "Alto").mean() * 100),
            pct_medio=("nivel_de_riesgo", lambda s: (s == "Medio").mean() * 100),
            pct_bajo=("nivel_de_riesgo", lambda s: (s == "Bajo").mean() * 100),
        )
        .reset_index()
    )

    por_grupo["indice_riesgo_promedio"] = por_grupo["indice_riesgo_promedio"].round(2)
    por_grupo["pct_alto"] = por_grupo["pct_alto"].round(1)
    por_grupo["pct_medio"] = por_grupo["pct_medio"].round(1)
    por_grupo["pct_bajo"] = por_grupo["pct_bajo"].round(1)

    por_grupo = por_grupo.sort_values(["pct_alto", "indice_riesgo_promedio"], ascending=[False, False])

    # ===== Guardar reportes =====
    os.makedirs(RUTA_ANALITICA, exist_ok=True)

    arch_resumen = os.path.join(RUTA_ANALITICA, "reporte_riesgo_resumen_SIAE.csv")
    arch_top = os.path.join(RUTA_ANALITICA, "reporte_riesgo_top_SIAE.csv")
    arch_grupo = os.path.join(RUTA_ANALITICA, "reporte_riesgo_por_grupo_SIAE.csv")

    resumen.to_csv(arch_resumen, index=False)
    top.to_csv(arch_top, index=False)
    por_grupo.to_csv(arch_grupo, index=False)

    print("📄 Reporte ejecutivo SIAE (basado en riesgo) generado:")
    print(" - datos/analitica/reporte_riesgo_resumen_SIAE.csv")
    print(" - datos/analitica/reporte_riesgo_top_SIAE.csv")
    print(" - datos/analitica/reporte_riesgo_por_grupo_SIAE.csv")

if __name__ == "__main__":
    main()
