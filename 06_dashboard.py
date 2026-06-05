import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from datetime import datetime

# Configurar página
st.set_page_config(page_title="Dashboard FashionShop", layout="wide", page_icon="📊")

# Título
st.title("📊 Dashboard de Análisis de Ventas - FashionShop")
st.markdown("---")

# Conexión a la base de datos
@st.cache_resource
def init_connection():
    return create_engine('mysql+mysqlconnector://python_user:@localhost/tienda_dwh')

engine = init_connection()

# Cargar datos (con caché para mejorar rendimiento)
@st.cache_data(ttl=3600)
def load_data():
    fact = pd.read_sql("SELECT * FROM fact_ventas", engine)
    dim_producto = pd.read_sql("SELECT * FROM dim_producto", engine)
    dim_cliente = pd.read_sql("SELECT * FROM dim_cliente", engine)
    dim_tiempo = pd.read_sql("SELECT * FROM dim_tiempo", engine)
    dim_sucursal = pd.read_sql("SELECT * FROM dim_sucursal", engine)
    
    # Unir todo para el dashboard
    df = fact.merge(dim_producto, on='id_producto_sk')
    df = df.merge(dim_cliente, on='id_cliente_sk')
    df = df.merge(dim_tiempo, on='id_tiempo_sk')
    df = df.merge(dim_sucursal, on='id_sucursal_sk')
    
    # Asegurar formato de fecha
    df['fecha'] = pd.to_datetime(df['fecha'])
    return df

df = load_data()

# Sidebar - Filtros
st.sidebar.header("🔍 Filtros")

# Filtro de fechas
fecha_min = df['fecha'].min()
fecha_max = df['fecha'].max()
rango_fechas = st.sidebar.date_input(
    "Rango de fechas",
    [fecha_min, fecha_max],
    min_value=fecha_min,
    max_value=fecha_max
)

# Filtro de sucursal
sucursales = ['Todas'] + sorted(df['ciudad'].unique().tolist())
sucursal_seleccionada = st.sidebar.selectbox("Sucursal", sucursales)

# Filtro de categoría
categorias = ['Todas'] + sorted(df['categoria'].unique().tolist())
categoria_seleccionada = st.sidebar.selectbox("Categoría", categorias)

# Aplicar filtros
df_filtrado = df.copy()
df_filtrado = df_filtrado[(df_filtrado['fecha'] >= pd.to_datetime(rango_fechas[0])) & 
                          (df_filtrado['fecha'] <= pd.to_datetime(rango_fechas[1]))]

if sucursal_seleccionada != 'Todas':
    df_filtrado = df_filtrado[df_filtrado['ciudad'] == sucursal_seleccionada]

if categoria_seleccionada != 'Todas':
    df_filtrado = df_filtrado[df_filtrado['categoria'] == categoria_seleccionada]

# KPIs principales
col1, col2, col3, col4 = st.columns(4)

with col1:
    ventas_totales = df_filtrado['total_venta'].sum()
    st.metric("💰 Ventas Totales", f"${ventas_totales:,.2f}")

with col2:
    ganancia_total = df_filtrado['ganancia'].sum()
    st.metric("📈 Ganancia Total", f"${ganancia_total:,.2f}")

with col3:
    unidades_vendidas = df_filtrado['cantidad'].sum()
    st.metric("📦 Unidades Vendidas", f"{unidades_vendidas:,.0f}")

with col4:
    transacciones = df_filtrado['id_venta_sk'].nunique()
    st.metric("🛒 Transacciones", f"{transacciones:,.0f}")

st.markdown("---")

# Gráficos en dos columnas
col1, col2 = st.columns(2)

with col1:
    st.subheader("📅 Evolución de Ventas Diarias")
    ventas_diarias = df_filtrado.groupby('fecha')['total_venta'].sum().reset_index()
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(ventas_diarias['fecha'], ventas_diarias['total_venta'], linewidth=2, color='#2E86AB')
    ax.set_xlabel("Fecha")
    ax.set_ylabel("Ventas ($)")
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    st.pyplot(fig)

with col2:
    st.subheader("🏆 Top 10 Productos Más Vendidos")
    top_productos = df_filtrado.groupby('nombre_x')['cantidad'].sum().sort_values(ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(10, 4))
    top_productos.plot(kind='barh', ax=ax, color='#A23B72')
    ax.set_xlabel("Unidades Vendidas")
    ax.set_ylabel("Producto")
    ax.invert_yaxis()
    st.pyplot(fig)

# Segunda fila de gráficos
col3, col4 = st.columns(2)

with col3:
    st.subheader("🏷️ Ventas por Categoría")
    ventas_categoria = df_filtrado.groupby('categoria')['total_venta'].sum().sort_values()
    fig, ax = plt.subplots(figsize=(10, 4))
    ventas_categoria.plot(kind='barh', ax=ax, color='#F18F01')
    ax.set_xlabel("Ventas ($)")
    ax.set_ylabel("Categoría")
    st.pyplot(fig)

with col4:
    st.subheader("🌆 Ventas por Sucursal")
    ventas_sucursal = df_filtrado.groupby('ciudad')['total_venta'].sum().sort_values()
    fig, ax = plt.subplots(figsize=(10, 4))
    ventas_sucursal.plot(kind='barh', ax=ax, color='#048A81')
    ax.set_xlabel("Ventas ($)")
    ax.set_ylabel("Ciudad")
    st.pyplot(fig)

# Tabla de datos detallada
st.markdown("---")
st.subheader("📋 Datos Detallados")
with st.expander("Ver detalles de ventas"):
    st.dataframe(df_filtrado[['fecha', 'nombre_x', 'categoria', 'ciudad', 'cantidad', 'total_venta', 'ganancia']].head(100))

st.markdown("---")
st.caption("Dashboard desarrollado para el Proyecto Mini Data Warehouse")