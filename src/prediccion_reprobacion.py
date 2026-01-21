import os
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, accuracy_score

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")

ARCH_REND = os.path.join(RUTA_ANALITICA, "rendimiento_academico.csv")
ARCH_IND  = os.path.join(RUTA_ANALITICA, "indicadores_estudiante.csv")

SALIDA_PRED = os.path.join(RUTA_ANALITICA, "prediccion_reprobacion.csv")

UMBRAL_APROBACION = 70

def preparar_dataset():
    df_r = pd.read_csv(ARCH_REND)
    df_i = pd.read_csv(ARCH_IND)

    # Unimos indicadores por estudiante
    df = df_r.merge(
        df_i[
            [
                "id_estudiante",
                "promedio_general",
                "porcentaje_asistencia",
                "porcentaje_no_entrega",
                "total_retardos",
                "gravedad_total",
                "dias_retraso_promedio",
            ]
        ],
        on="id_estudiante",
        how="left",
    )

    # Target institucional: reprobado (1/0)
    if "reprobado" not in df.columns:
        df["reprobado"] = (df["calificacion"] < UMBRAL_APROBACION).astype(int)

    # Limpieza mínima
    df = df.dropna(subset=["reprobado", "calificacion", "asignatura", "periodo", "grado", "grupo"])

    return df

def entrenar_modelo(df):
    # Features institucionales
    columnas_numericas = [
        "promedio_general",
        "porcentaje_asistencia",
        "porcentaje_no_entrega",
        "total_retardos",
        "gravedad_total",
        "dias_retraso_promedio",
        "brecha_aprobacion",  # ya viene en rendimiento_academico
    ]

    columnas_categoricas = [
        "asignatura",
        "periodo",
        "grado",
        "grupo",
    ]

    # Si alguna num no existe (por cambios futuros), la quitamos sin romper
    columnas_numericas = [c for c in columnas_numericas if c in df.columns]

    X = df[columnas_numericas + columnas_categoricas].copy()
    y = df["reprobado"].astype(int)

    # Split estratificado para estabilidad
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    preprocesamiento = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), columnas_categoricas),
            ("num", StandardScaler(), columnas_numericas),
        ]
    )

    modelo = LogisticRegression(
        max_iter=2000,
        class_weight="balanced",   # útil si hay menos reprobados
        solver="lbfgs"
    )

    pipeline = Pipeline(steps=[
        ("prep", preprocesamiento),
        ("modelo", modelo)
    ])

    pipeline.fit(X_train, y_train)

    # Métricas
    proba_test = pipeline.predict_proba(X_test)[:, 1]
    pred_test = (proba_test >= 0.5).astype(int)

    auc = roc_auc_score(y_test, proba_test) if len(np.unique(y_test)) > 1 else np.nan
    acc = accuracy_score(y_test, pred_test)

    return pipeline, auc, acc

def generar_predicciones(pipeline, df):
    columnas_modelo = [
        "promedio_general",
        "porcentaje_asistencia",
        "porcentaje_no_entrega",
        "total_retardos",
        "gravedad_total",
        "dias_retraso_promedio",
        "brecha_aprobacion",
        "asignatura",
        "periodo",
        "grado",
        "grupo",
    ]
    columnas_modelo = [c for c in columnas_modelo if c in df.columns]

    X_all = df[columnas_modelo].copy()
    df["prob_reprobacion"] = pipeline.predict_proba(X_all)[:, 1]

    # Semáforo institucional (ajustable)
    def nivel(p):
        if p >= 0.70:
            return "Alto"
        if p >= 0.40:
            return "Medio"
        return "Bajo"

    df["nivel_predicho"] = df["prob_reprobacion"].apply(nivel)

    # Para lectura institucional
    df["%_prob_reprobacion"] = (df["prob_reprobacion"] * 100).round(1)

    return df

def main():
    df = preparar_dataset()

    pipeline, auc, acc = entrenar_modelo(df)
    df_pred = generar_predicciones(pipeline, df)

    # Orden por mayor riesgo
    df_pred = df_pred.sort_values(["prob_reprobacion", "brecha_aprobacion"], ascending=[False, False])

    # Guardamos columnas clave
    columnas_salida = [
        "id_estudiante",
        "nombre_completo",
        "grado",
        "grupo",
        "periodo",
        "asignatura",
        "calificacion",
        "reprobado",
        "brecha_aprobacion",
        "promedio_general",
        "porcentaje_asistencia",
        "porcentaje_no_entrega",
        "total_retardos",
        "gravedad_total",
        "prob_reprobacion",
        "%_prob_reprobacion",
        "nivel_predicho",
    ]
    columnas_salida = [c for c in columnas_salida if c in df_pred.columns]

    os.makedirs(RUTA_ANALITICA, exist_ok=True)
    df_pred[columnas_salida].to_csv(SALIDA_PRED, index=False)

    print("✅ Predicción de reprobación generada:")
    print(f" - {SALIDA_PRED}")
    print("")
    print("📌 Métricas (referenciales con datos sintéticos):")
    print(f" - AUC: {auc:.3f}" if not np.isnan(auc) else " - AUC: N/A (clase única en test)")
    print(f" - Accuracy: {acc:.3f}")

if __name__ == "__main__":
    main()
