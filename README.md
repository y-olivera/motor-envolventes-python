# Bioclimatic Envelope & Unit Price Engine (`motor-envolventes-python`)

Motor de cálculo y optimización multicriterio en **Python** para la evaluación técnica y económica de envolventes arquitectónicas (muros, cubiertas y fachadas). 

Integra física de la construcción (transmitancia térmica $U$, inercia térmica, aislamiento acústico $R_w$ y carbono incorporado) con análisis de precios unitarios (APU) y generación automática de listas de compra por región climática.

## Arquitectura del Proyecto
* `app/engine.py`: Núcleo matemático de cálculo térmico, acústico, ambiental y ranking multicriterio ponderado.
* `app/schemas.py`: Validación estricta de contratos de entrada y salida mediante Pydantic v2.
* `app/repository.py`: Capa de consulta relacional hacia PostgreSQL para hidratar sistemas constructivos y precios vigentes.
* `app/importers.py`: Módulo de carga masiva y actualización transaccional de catálogos y precios desde CSV/Excel.
* `app/main.py`: API REST construida con FastAPI.
* `sql/schema.sql`: Modelo relacional de materiales, capas, normativas climáticas y vigencias de precios.

## Stack Tecnológico
* **Backend & API:** Python 3.11+, FastAPI, Pydantic v2
* **Base de Datos:** PostgreSQL, SQLAlchemy 2.0, Psycopg 3
* **Procesamiento de Datos:** Pandas, OpenPyXL
