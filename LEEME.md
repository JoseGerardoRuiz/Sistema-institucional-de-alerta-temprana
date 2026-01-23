# 📊 Plataforma Institucional de Analítica Educativa

Este proyecto implementa una plataforma completa de analítica educativa para instituciones académicas, orientada a:

- Identificación temprana de estudiantes en riesgo académico  
- Análisis de rendimiento académico institucional  
- Predicción de probabilidad de reprobación por asignatura  

Integra **ETL en Python**, **dashboards BI** y **modelos de machine learning** en un solo repositorio.

---

## 🚀 Componentes principales

### 1) Sistema de Alerta Temprana de Riesgo Escolar (v1.1)
- Índice de riesgo académico (0–100)  
- Factores explicativos del riesgo  
- Clasificación Bajo / Medio / Alto  
- Dashboard interactivo en Streamlit  

---

### 2) Tablero de Rendimiento Académico Institucional (v2.1)
- KPIs de aprobación y reprobación  
- Tendencias por periodo  
- Ranking de grupos  
- Semáforo de asignaturas críticas  
- Casos urgentes por brecha a aprobación  

---

### 3) Predicción de Reprobación por Asignatura (v3.0)
- Modelo ML (Regresión Logística)  
- Probabilidad de reprobación por estudiante–materia–periodo  
- Clasificación Bajo / Medio / Alto  
- Dashboard institucional ML  

---

## 🧠 Tecnologías utilizadas

- Python  
- pandas / NumPy  
- scikit-learn  
- Streamlit  
- Plotly  
- ETL y feature engineering  
- Git / GitHub  

---

## 📊 Arquitectura del sistema

Datos crudos (CSV)
↓
ETL en Python
↓
Indicadores institucionales
↓
Dashboards BI (Streamlit)
↓
Modelo ML (predicción de reprobación)
↓
Tablero institucional ML

yaml
Copiar código

---

## 🎯 Caso de uso institucional

Este sistema permite a una institución educativa:

- Detectar estudiantes en riesgo antes de que reprueben  
- Identificar asignaturas críticas y grupos problemáticos  
- Priorizar intervenciones académicas  
- Monitorear tendencias de desempeño  
- Tomar decisiones basadas en datos  

---

## 📌 Nota

Los datos utilizados son sintéticos pero realistas, generados únicamente con fines demostrativos.

# Sistema Institucional de Alerta Temprana de Riesgo Escolar

Este proyecto implementa un sistema de analítica educativa para la identificación temprana de estudiantes en riesgo académico, utilizando indicadores institucionales como calificaciones, asistencia, entrega de actividades e incidencias disciplinarias.

El objetivo es apoyar a directivos, orientadores y coordinadores académicos en la toma de decisiones preventivas para reducir reprobación y deserción escolar.

---

## 🎯 Objetivo del sistema

- Identificar estudiantes con alto riesgo académico.
- Priorizar casos para intervención temprana.
- Visualizar indicadores clave de desempeño escolar.
- Apoyar estrategias de tutoría y acompañamiento académico.

---

## 📁 Estructura del proyecto

alerta-temprana-escolar/
LEEME.md
dependencias.txt
.gitignore
datos/
origen/
estudiantes.csv
calificaciones.csv
asistencias.csv
incidencias.csv
actividades.csv
analitica/
indicadores_estudiante.csv
indice_riesgo_estudiante.csv
src/
preparar_datos.py
calcular_indice_riesgo.py
utilidades.py
app/
tablero_alerta_temprana.py


---

## 🧩 Flujo de datos

1. Generación de datos sintéticos realistas:
   - estudiantes
   - calificaciones
   - asistencias
   - incidencias
   - actividades

2. Construcción de indicadores institucionales por estudiante:
   - promedio general
   - porcentaje de asistencia
   - porcentaje de no entrega de actividades
   - retardos
   - incidencias

3. Cálculo del índice de riesgo académico:
   - escala 0–100
   - clasificación: Bajo / Medio / Alto

4. Visualización en dashboard institucional (Streamlit).

---

## ⚙️ Instalación y ejecución

### 1) Crear entorno virtual
```bash
python -m venv .venv

📊 Indicadores utilizados

Promedio general de calificaciones

Calificación mínima

Porcentaje de asistencia

Total de retardos

Total de incidencias

Gravedad total de incidencias

Porcentaje de no entrega de actividades

Promedio de días de retraso

🧠 Lógica del índice de riesgo

Pesos utilizados:

40% Calificaciones

25% Asistencia

15% Actividades

10% Retardos

10% Incidencias

Clasificación:

Bajo: índice < 40

Medio: 40 ≤ índice < 70

Alto: índice ≥ 70

🚀 Posibles mejoras futuras

Modelo predictivo con machine learning.

Vista de detalle por estudiante.

Histórico temporal del riesgo.

Integración con bases de datos reales.

Panel para tutores académicos.

👤 Autor

Proyecto desarrollado por:
José Gerardo Ruiz Ávila
Enfoque: Analítica educativa, BI y ciencia de datos aplicada.


HEAD
CAPTURAS DEL TABLERO

=======
---

CAPTURA DE PANTALLA


<img width="1817" height="661" alt="Captura de pantalla 2026-01-20 190942" src="https://github.com/user-attachments/assets/c71d3fe9-9c7f-4a17-9637-e1b83b95c9c7" />
<img width="1780" height="662" alt="Captura de pantalla 2026-01-20 190912" src="https://github.com/user-attachments/assets/d06a27cd-c1be-41b4-90cd-bced66ac2abc" />
