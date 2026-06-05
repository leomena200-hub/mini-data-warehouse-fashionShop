import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine, text
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# Configurar gráficos
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("Set2")

# Conexión al Data Warehouse
db_dwh = create_engine('mysql+mysqlconnector://python_user:@localhost/tienda_dwh')

print("=" * 60)
print("📊 ANÁLISIS Y MINERÍA DE DATOS")
print("=" * 60)

# Cargar datos desde el DWH
print("\n📥 Cargando datos desde el Data Warehouse...")
fact_ventas = pd.read_sql("SELECT * FROM fact_ventas", db_dwh)
dim_producto = pd.read_sql("SELECT * FROM dim_producto", db_dwh)
dim_cliente = pd.read_sql("SELECT * FROM dim_cliente", db_dwh)
dim_tiempo = pd.read_sql("SELECT * FROM dim_tiempo", db_dwh)
dim_sucursal = pd.read_sql("SELECT * FROM dim_sucursal", db_dwh)

# Asegurar que la columna fecha sea datetime
dim_tiempo['fecha'] = pd.to_datetime(dim_tiempo['fecha'])

# Unir datos para análisis
print("🔗 Uniendo dimensiones con hechos...")
ventas_completo = fact_ventas.merge(dim_producto, on='id_producto_sk')
ventas_completo = ventas_completo.merge(dim_cliente, on='id_cliente_sk')
ventas_completo = ventas_completo.merge(dim_tiempo, on='id_tiempo_sk')
ventas_completo = ventas_completo.merge(dim_sucursal, on='id_sucursal_sk')

print(f"✅ Datos listos: {len(ventas_completo)} registros\n")

# ============================================
# 1. PRODUCTOS MÁS RENTABLES
# ============================================
print("=" * 60)
print("1️⃣ PRODUCTOS MÁS RENTABLES")
print("=" * 60)

rentabilidad_producto = ventas_completo.groupby('nombre_x').agg({
    'ganancia': 'sum',
    'total_venta': 'sum',
    'cantidad': 'sum'
}).sort_values('ganancia', ascending=False).head(10)

print("\n📦 Top 10 productos por ganancia:")
print(rentabilidad_producto[['ganancia', 'total_venta', 'cantidad']].to_string())

# Gráfico
plt.figure(figsize=(12, 6))
plt.barh(rentabilidad_producto.index, rentabilidad_producto['ganancia'], color='teal')
plt.xlabel('Ganancia ($)')
plt.title('Top 10 Productos Más Rentables')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('productos_rentables.png', dpi=100)
print("\n📁 Gráfico guardado: productos_rentables.png")

# ============================================
# 2. ESTACIONALIDAD DE VENTAS (CORREGIDO)
# ============================================
print("\n" + "=" * 60)
print("2️⃣ ESTACIONALIDAD DE VENTAS")
print("=" * 60)

# Asegurar que fecha es datetime (ya lo hicimos arriba, pero por si acaso)
ventas_completo['fecha'] = pd.to_datetime(ventas_completo['fecha'])

# Crear columna de mes_numero
ventas_completo['mes_numero'] = ventas_completo['fecha'].dt.month
ventas_completo['año'] = ventas_completo['fecha'].dt.year

ventas_mensuales = ventas_completo.groupby(['año', 'mes_numero']).agg({
    'total_venta': 'sum',
    'cantidad': 'sum'
}).reset_index()

# Mapeo de números a nombres de mes en español
meses_es = {
    1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
    5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
    9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
}
ventas_mensuales['nombre_mes'] = ventas_mensuales['mes_numero'].map(meses_es)

print("\n📅 Ventas por mes:")
for _, row in ventas_mensuales.iterrows():
    print(f"   {row['nombre_mes']}: ${row['total_venta']:,.2f}")

# Gráfico
plt.figure(figsize=(14, 6))
plt.plot(ventas_mensuales['mes_numero'], ventas_mensuales['total_venta'], 
         marker='o', linewidth=2, markersize=8, color='coral')
plt.xlabel('Mes')
plt.ylabel('Ventas ($)')
plt.title('Estacionalidad de Ventas')
plt.xticks(range(1, 13), [meses_es[i] for i in range(1, 13)], rotation=45)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('estacionalidad.png', dpi=100)
print("\n📁 Gráfico guardado: estacionalidad.png")

# ============================================
# 3. RENTABILIDAD POR CATEGORÍA
# ============================================
print("\n" + "=" * 60)
print("3️⃣ RENTABILIDAD POR CATEGORÍA")
print("=" * 60)

rentabilidad_categoria = ventas_completo.groupby('categoria').agg({
    'ganancia': 'sum',
    'total_venta': 'sum',
    'cantidad': 'sum'
}).sort_values('ganancia', ascending=False)

print("\n🏷️ Rentabilidad por categoría:")
print(rentabilidad_categoria.to_string())

# Gráfico
plt.figure(figsize=(10, 6))
rentabilidad_categoria['ganancia'].plot(kind='bar', color='skyblue', edgecolor='navy')
plt.xlabel('Categoría')
plt.ylabel('Ganancia ($)')
plt.title('Ganancia por Categoría de Producto')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('rentabilidad_categoria.png', dpi=100)
print("\n📁 Gráfico guardado: rentabilidad_categoria.png")

# ============================================
# 4. CLUSTERING DE CLIENTES (K-MEANS)
# ============================================
print("\n" + "=" * 60)
print("4️⃣ CLUSTERING DE CLIENTES CON K-MEANS")
print("=" * 60)

# Agrupar por cliente
perfil_clientes = ventas_completo.groupby('id_cliente_sk').agg({
    'total_venta': 'sum',      # Gasto total
    'id_venta_sk': 'count',    # Frecuencia (número de compras)
    'ganancia': 'sum'          # Ganancia generada
}).rename(columns={'id_venta_sk': 'frecuencia'})

print(f"\n👥 Clientes analizados: {len(perfil_clientes)}")

# Normalizar datos para el clustering
scaler = StandardScaler()
datos_clustering = scaler.fit_transform(perfil_clientes[['total_venta', 'frecuencia']])

# Aplicar K-Means (3 clusters)
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
perfil_clientes['cluster'] = kmeans.fit_predict(datos_clustering)

# Analizar clusters
cluster_stats = perfil_clientes.groupby('cluster').agg({
    'total_venta': ['mean', 'count'],
    'frecuencia': 'mean',
    'ganancia': 'mean'
}).round(2)

print("\n📊 Estadísticas por cluster:")
print(cluster_stats)

# Interpretación automática
for cluster in range(3):
    stats = cluster_stats.loc[cluster]
    gasto_promedio = stats['total_venta']['mean']
    frecuencia_promedio = stats['frecuencia']['mean']
    
    if gasto_promedio > perfil_clientes['total_venta'].mean():
        nivel_gasto = "ALTO"
    else:
        nivel_gasto = "BAJO"
    
    if frecuencia_promedio > perfil_clientes['frecuencia'].mean():
        nivel_frecuencia = "ALTA"
    else:
        nivel_frecuencia = "BAJA"
    
    print(f"\n   Cluster {cluster}: {nivel_gasto} gasto / {nivel_frecuencia} frecuencia")
    print(f"      - {stats['total_venta']['count']} clientes")
    print(f"      - Gasto promedio: ${gasto_promedio:,.2f}")
    print(f"      - Compras promedio: {frecuencia_promedio:.1f}")

# Gráfico de clusters
plt.figure(figsize=(12, 6))
colores = {0: 'blue', 1: 'green', 2: 'red'}
for cluster in range(3):
    subset = perfil_clientes[perfil_clientes['cluster'] == cluster]
    plt.scatter(subset['total_venta'], subset['frecuencia'], 
                c=colores[cluster], label=f'Cluster {cluster}', alpha=0.6, s=50)

plt.xlabel('Gasto Total ($)')
plt.ylabel('Frecuencia de Compra')
plt.title('Segmentación de Clientes por Comportamiento')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('clustering_clientes.png', dpi=100)
print("\n📁 Gráfico guardado: clustering_clientes.png")

# ============================================
# 5. SUCURSALES MÁS RENTABLES
# ============================================
print("\n" + "=" * 60)
print("5️⃣ RENDIMIENTO POR SUCURSAL")
print("=" * 60)

rendimiento_sucursal = ventas_completo.groupby('ciudad').agg({
    'total_venta': 'sum',
    'ganancia': 'sum',
    'id_venta_sk': 'count'
}).rename(columns={'id_venta_sk': 'num_ventas'}).sort_values('ganancia', ascending=False)

print("\n🏪 Rendimiento por sucursal:")
print(rendimiento_sucursal.to_string())

# Gráfico
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
rendimiento_sucursal['ganancia'].plot(kind='bar', ax=axes[0], color='lightgreen', edgecolor='darkgreen')
axes[0].set_title('Ganancia por Sucursal')
axes[0].set_xlabel('Ciudad')
axes[0].set_ylabel('Ganancia ($)')
axes[0].tick_params(axis='x', rotation=45)

rendimiento_sucursal['num_ventas'].plot(kind='bar', ax=axes[1], color='lightcoral', edgecolor='darkred')
axes[1].set_title('Número de Ventas por Sucursal')
axes[1].set_xlabel('Ciudad')
axes[1].set_ylabel('Número de Ventas')
axes[1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('rendimiento_sucursales.png', dpi=100)
print("\n📁 Gráfico guardado: rendimiento_sucursales.png")

# ============================================
# RESUMEN FINAL
# ============================================
print("\n" + "=" * 60)
print("📋 RESUMEN DE HALLAZGOS")
print("=" * 60)

print("\n🔍 Principales conclusiones:")
print(f"   1. Producto más rentable: {rentabilidad_producto.index[0]} "
      f"(${rentabilidad_producto.iloc[0]['ganancia']:,.2f})")
print(f"   2. Categoría más rentable: {rentabilidad_categoria.index[0]} "
      f"(${rentabilidad_categoria.iloc[0]['ganancia']:,.2f})")
mes_mas_alto = ventas_mensuales.loc[ventas_mensuales['total_venta'].idxmax(), 'mes_numero']
print(f"   3. Mes con mayores ventas: {meses_es[mes_mas_alto]}")
print(f"   4. Sucursal más rentable: {rendimiento_sucursal.index[0]}")
print(f"   5. Segmentación: Se identificaron 3 grupos de clientes con diferentes patrones de compra")

print("\n" + "=" * 60)
print("✅ ANÁLISIS COMPLETADO")
print("📊 Gráficos generados: productos_rentables.png, estacionalidad.png, rentabilidad_categoria.png, clustering_clientes.png, rendimiento_sucursales.png")
print("=" * 60)