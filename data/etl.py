"""
ETL - Análisis de Cartera Financiera

Este script hace:
1. La Extracción de datos desde un CSV
2. Transformación y limpieza de los datos
3. Carga de los datos en PostgreSQL
"""

import pandas as pd 
from sqlalchemy import create_engine
from sqlalchemy.engine import URL


# -------------------------
# 1. EXTRACCIÓN
# -------------------------

# Leer archivo CSV con encoding para evitar errores de caracteres
df = pd.read_csv(
    "./data/Cartera.csv",
    low_memory=False,
    sep=",",
    encoding="ISO-8859-1"
)

# Corrección de caracteres especiales (tildes)
df = df.apply(
    lambda col: col.map(
        lambda x: x.encode('latin1').decode('utf-8') if isinstance(x, str) else x
    )
)

# Exportar a Excel (opcional, solo para validación visual)
df.to_excel("./data/salida.xlsx", index=False, engine='openpyxl')


# -------------------------
# 2. TRANSFORMACIÓN
# -------------------------

# Eliminar filas con valores nulos
df = df.dropna()

# Normalizar nombres de columnas
df.columns = (
    df.columns
    .str.lower()
    .str.replace(" ", "_")
    .str.replace(r"[()]", "", regex=True)
)

# Convertir columna de fecha
df['fecha_corte'] = pd.to_datetime(
    df['fecha_corte'],
    dayfirst=True,
    errors='coerce'
)

# Identificar columnas de dinero automáticamente
cols_dinero = [
    col for col in df.columns
    if any(keyword in col for keyword in ['saldo', 'vigente', 'vencida'])
]

# Limpiar y convertir columnas de dinero a tipo numérico
for col in cols_dinero:
    df[col] = (
        df[col]
        .astype(str)
        .str.replace('.', '', regex=False)  # eliminar separadores de miles
        .str.replace(',', '.', regex=False)  # convertir decimal
    )
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Limpiar espacios en nombres de entidades
df['nombreentidad'] = df['nombreentidad'].str.strip()


# -------------------------
# 3. CARGA
# -------------------------

# Credenciales de conexión a PostgreSQL
uid = "postgres"
pwd = "camilo"
server = "localhost"
database = "Cartera"

# Crear conexión
engine = create_engine(URL.create(
    "postgresql",
    username=uid,
    password=pwd,
    host=server,
    port=5432,
    database=database
))

# Cargar datos en la tabla cartera
df.to_sql("cartera", engine, if_exists="replace", index=False)


print("ETL finalizado.")