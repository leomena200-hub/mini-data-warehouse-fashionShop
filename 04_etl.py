import pandas as pd
from sqlalchemy import create_engine, text
import warnings
warnings.filterwarnings('ignore')

print("=" * 50)
print("🚀 INICIANDO PROCESO ETL")
print("=" * 50)

db_transaccional = create_engine('mysql+mysqlconnector://python_user:@localhost/tienda_transaccional')
db_dwh = create_engine('mysql+mysqlconnector://python_user:@localhost/tienda_dwh')

print("\n📤 [EXTRACT] Extrayendo datos...")
df_ventas = pd.read_sql("SELECT * FROM ventas", db_transaccional)
df_productos = pd.read_sql("SELECT * FROM productos", db_transaccional)
df_clientes = pd.read_sql("SELECT * FROM clientes", db_transaccional)
df_sucursales = pd.read_sql("SELECT * FROM sucursales", db_transaccional)

print(f"   - Ventas: {len(df_ventas)} registros")
print(f"   - Productos: {len(df_productos)} registros")
print(f"   - Clientes: {len(df_clientes)} registros")
print(f"   - Sucursales: {len(df_sucursales)} registros")

print("\n🔄 [TRANSFORM] Transformando datos...")

# === CORRECCIÓN: renombrar columnas para que coincidan con las dimensiones ===
df_productos = df_productos.rename(columns={'id_producto': 'id_producto_bk'})
df_clientes = df_clientes.rename(columns={'id_cliente': 'id_cliente_bk'})
df_sucursales = df_sucursales.rename(columns={'id_sucursal': 'id_sucursal_bk'})

# Preparar dimensiones con claves sustitutas (SK)
df_productos['id_producto_sk'] = range(1, len(df_productos) + 1)
df_clientes['id_cliente_sk'] = range(1, len(df_clientes) + 1)
df_sucursales['id_sucursal_sk'] = range(1, len(df_sucursales) + 1)

# Convertir fechas a datetime
df_ventas['fecha_venta'] = pd.to_datetime(df_ventas['fecha_venta'])

# Crear dimensión tiempo
fechas_unicas = df_ventas['fecha_venta'].dt.date.unique()
df_tiempo = pd.DataFrame({'fecha': fechas_unicas})
df_tiempo['fecha'] = pd.to_datetime(df_tiempo['fecha'])
df_tiempo['año'] = df_tiempo['fecha'].dt.year
df_tiempo['mes'] = df_tiempo['fecha'].dt.month
df_tiempo['dia'] = df_tiempo['fecha'].dt.day
df_tiempo['trimestre'] = df_tiempo['fecha'].dt.quarter
df_tiempo['nombre_mes'] = df_tiempo['fecha'].dt.month_name()
df_tiempo['id_tiempo_sk'] = range(1, len(df_tiempo) + 1)

print(f"   - Dimensión tiempo: {len(df_tiempo)} fechas")

# Unir ventas con claves de dimensión (usando los nuevos nombres)
df_ventas = df_ventas.merge(df_productos[['id_producto_bk', 'id_producto_sk']], left_on='id_producto', right_on='id_producto_bk', how='left')
df_ventas = df_ventas.merge(df_clientes[['id_cliente_bk', 'id_cliente_sk']], left_on='id_cliente', right_on='id_cliente_bk', how='left')
df_ventas = df_ventas.merge(df_sucursales[['id_sucursal_bk', 'id_sucursal_sk']], left_on='id_sucursal', right_on='id_sucursal_bk', how='left')

# Unir con dimensión tiempo
df_ventas['fecha_venta_date'] = df_ventas['fecha_venta'].dt.date
df_tiempo['fecha_date'] = df_tiempo['fecha'].dt.date
df_ventas = df_ventas.merge(df_tiempo[['fecha_date', 'id_tiempo_sk']], left_on='fecha_venta_date', right_on='fecha_date', how='left')

# Unir precios y costos (usando el DataFrame original sin renombrar para los cálculos)
df_ventas = df_ventas.merge(df_productos[['id_producto_bk', 'precio_unitario', 'costo_unitario']], left_on='id_producto', right_on='id_producto_bk', how='left')

# Calcular métricas
df_ventas['total_venta'] = df_ventas['cantidad'] * df_ventas['precio_unitario']
df_ventas['ganancia'] = df_ventas['total_venta'] - (df_ventas['cantidad'] * df_ventas['costo_unitario'])

# Seleccionar columnas para fact_ventas
fact_ventas = df_ventas[[
    'id_producto_sk', 'id_cliente_sk', 'id_tiempo_sk', 'id_sucursal_sk',
    'cantidad', 'precio_unitario', 'costo_unitario', 'total_venta', 'ganancia'
]]

print(f"   - Tabla de hechos preparada: {len(fact_ventas)} registros")

# === CARGA ===
print("\n📥 [LOAD] Cargando datos al Data Warehouse...")

with db_dwh.connect() as conn:
    conn.execute(text("DELETE FROM fact_ventas"))
    conn.execute(text("DELETE FROM dim_producto"))
    conn.execute(text("DELETE FROM dim_cliente"))
    conn.execute(text("DELETE FROM dim_sucursal"))
    conn.execute(text("DELETE FROM dim_tiempo"))
    conn.commit()
    print("   - Tablas limpiadas")

# Cargar dimensiones (solo las columnas que existen en cada tabla)
df_productos[['id_producto_bk', 'nombre', 'categoria', 'precio_unitario', 'costo_unitario', 'id_producto_sk']].to_sql('dim_producto', con=db_dwh, if_exists='append', index=False)
df_clientes[['id_cliente_bk', 'nombre', 'email', 'segmento', 'id_cliente_sk']].to_sql('dim_cliente', con=db_dwh, if_exists='append', index=False)
df_sucursales[['id_sucursal_bk', 'nombre', 'ciudad', 'pais', 'id_sucursal_sk']].to_sql('dim_sucursal', con=db_dwh, if_exists='append', index=False)

# Para dim_tiempo, excluir la columna auxiliar
df_tiempo_load = df_tiempo.drop(columns=['fecha_date'])
df_tiempo_load.to_sql('dim_tiempo', con=db_dwh, if_exists='append', index=False)
print("   - Dimensiones cargadas")

# Cargar hechos
fact_ventas.to_sql('fact_ventas', con=db_dwh, if_exists='append', index=False)
print("   - Hechos cargados")

print("\n" + "=" * 50)
print("✅ ETL COMPLETADO EXITOSAMENTE")
print("=" * 50)

# Mostrar estadísticas
with db_dwh.connect() as conn:
    result = conn.execute(text("SELECT COUNT(*) FROM fact_ventas")).fetchone()
    print(f"   - Registros en fact_ventas: {result[0]}")
    result = conn.execute(text("SELECT SUM(total_venta) FROM fact_ventas")).fetchone()
    if result[0]:
        print(f"   - Total de ventas: ${result[0]:,.2f}")
    result = conn.execute(text("SELECT SUM(ganancia) FROM fact_ventas")).fetchone()
    if result[0]:
        print(f"   - Ganancia total: ${result[0]:,.2f}")