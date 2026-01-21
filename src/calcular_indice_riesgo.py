import os
import pandas as pd
import numpy as np

RUTA_BASE = os.path.dirname(os.path.dirname(__file__))
RUTA_ANALITICA = os.path.join(RUTA_BASE, "datos", "analitica")
ARCHIVO_INDICADORES = os.path.join(RUTA_ANALITICA, "indicadores_estudiante.csv")

def calcular_indice(fila):
    # Convertimos cada componente a "riesgo" 0..1 (1 = peor)
    riesgo_calificacion = np.clip((80 - fila["promedio_general"]) / 40, 0, 1)
    riesgo_asistencia   = np.clip((0.95 - fila["porcentaje_asistencia"]) / 0.40, 0, 1)
    riesgo_no_entrega   = np.clip(fila["porcentaje_no_entrega"] / 0.60, 0, 1)
    riesgo_retardos     = np.clip(fila["total_retardos"] / 15, 0, 1)
    riesgo_incidencias  = np.clip(fila["gravedad_total"] / 20, 0, 1)

    indice = (
        0.40 * riesgo_calificacion +
        0.25 * riesgo_asistencia +
        0.15 * riesgo_no_entrega +
        0.10 * riesgo_retardos +
        0.10 * riesgo_incidencias
    ) * 100

    return float(np.clip(indice, 0, 100))

def clasificar_nivel(indice):
    if indice >= 70:
        return "Alto"
    if indice >= 40:
        return "Medio"
    return "Bajo"
def explicar_factores(fila):
    factores = []

    # Umbrales institucionales (ajustables)
    if fila["promedio_general"] < 70:
        factores.append("Promedio bajo")
    if fila["porcentaje_asistencia"] < 0.85:
        factores.append("Baja asistencia")
    if fila["porcentaje_no_entrega"] > 0.25:
        factores.append("Alta no entrega de actividades")
    if fila["total_retardos"] >= 8:
        factores.append("Retardos frecuentes")
    if fila["gravedad_total"] >= 8:
        factores.append("Incidencias relevantes")

    if not factores:
        return "Sin alertas relevantes"

    # Mostramos máximo 3 para que sea legible
    return ", ".join(factores[:3])


def explicar_factores(fila):
    factores = []

    if fila["promedio_general"] < 70:
        factores.append("Promedio bajo")
    if fila["porcentaje_asistencia"] < 0.85:
        factores.append("Baja asistencia")
    if fila["porcentaje_no_entrega"] > 0.25:
        factores.append("Alta no entrega")
    if fila["total_retardos"] >= 8:
        factores.append("Retardos frecuentes")
    if fila["gravedad_total"] >= 8:
        factores.append("Incidencias relevantes")

    if not factores:
        return "Sin alertas relevantes"

    return ", ".join(factores[:3])


def main():
    df = pd.read_csv(ARCHIVO_INDICADORES)

    df["indice_riesgo"] = df.apply(calcular_indice, axis=1)
    df["nivel_de_riesgo"] = df["indice_riesgo"].apply(clasificar_nivel)
    df["principales_factores"] = df.apply(explicar_factores, axis=1)



    salida = os.path.join(RUTA_ANALITICA, "indice_riesgo_estudiante.csv")
    df.to_csv(salida, index=False)

    print(f"✅ Índice de riesgo listo: {salida}")

if __name__ == "__main__":
    main()
    
