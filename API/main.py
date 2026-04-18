from fastapi import FastAPI
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

app = FastAPI()

# -------------------------
# CONEXIÓN A POSTGRES
# -------------------------
uid = "postgres"
pwd = "camilo"
server = "localhost"
database = "Cartera"

engine = create_engine(URL.create(
    "postgresql",
    username=uid,
    password=pwd,
    host=server,
    port=5432,
    database=database
))

# -------------------------
# ASEGURAR CONEXION
# -------------------------
@app.get("/")
def root():
    return {"message": "API conectada a PostgreSQL"}



# CLIENTES MORA POR ENTIDAD EN SU ULTIMO CORTE DISPONIBLE

@app.get("/clientes-mora-30/{codigo_entidad}")
def clientes_mora_por_entidad(codigo_entidad: int):
    query = text("""
        SELECT numero_clientes_mora_30_dias
        FROM cartera
        WHERE codigo_entidad = :codigo
        ORDER BY fecha_corte DESC
        LIMIT 1
    """)
    
    with engine.connect() as conn:
        result = conn.execute(query, {"codigo": codigo_entidad}).scalar()
    
    if result is None:
        return {"error": "Entidad no encontrada"}
    
    return {"clientes_mora_30": int(result)}


# SUMA DE CARTERA VENCIDA POR ENTIDAD EN SU ULTIMO CORTE DISPONIBLE
@app.get("/vencida/{codigo_entidad}")
def cartera_vencida_por_entidad(codigo_entidad: int):
    query = text("""
        SELECT 
            (
                COALESCE("3_vencida_1-2_meses", 0) +
                COALESCE("4_vencida_2-3_meses", 0) +
                COALESCE("5_vencida_1-3_meses", 0) +
                COALESCE("6_vencida_3-4_meses", 0) +
                COALESCE("7_vencida_>_de_4_meses", 0) +
                COALESCE("8_vencida_3-6_meses", 0) +
                COALESCE("9_vencida_+6_meses", 0) +
                COALESCE("10_vencida_1-4_meses", 0) +
                COALESCE("11_vencida_4-6_meses", 0) +
                COALESCE("12_vencida_6-12_meses", 0) +
                COALESCE("13_vencida_12-18_meses", 0) +
                COALESCE("14_vencida_>_12_meses", 0) +
                COALESCE("15_vencida_>_18_meses", 0)
            ) AS cartera_vencida
        FROM cartera
        WHERE codigo_entidad = :codigo
        ORDER BY fecha_corte DESC
        LIMIT 1
    """)
    
    with engine.connect() as conn:
        result = conn.execute(query, {"codigo": codigo_entidad}).scalar()
    
    return {"cartera_vencida": float(result or 0)}
# SUMA DE CARTERA VIGENTE POR ENTIDAD EN SU ULTIMO CORTE DISPONIBLE

@app.get("/vigente/{codigo_entidad}")
def vigente_por_entidad(codigo_entidad: int):
    query = text("""
        SELECT 
            nombreentidad,
            "2_vigente" AS total_vigente
        FROM cartera
        WHERE codigo_entidad = :codigo
        ORDER BY fecha_corte DESC
        LIMIT 1
    """)
    
    with engine.connect() as conn:
        result = conn.execute(query, {"codigo": codigo_entidad}).mappings().first()
    
    if not result:
        return {"error": "Entidad no encontrada"}
    
    return {
        "codigo_entidad": codigo_entidad,
        "nombreentidad": result["nombreentidad"],
        "vigente": float(result["total_vigente"] or 0)
    }