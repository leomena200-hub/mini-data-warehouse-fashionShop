# Proyecto Mini Data Warehouse
## Empresa: FashionShop - Tienda de Ropa

---

## 1. Giro empresarial

FashionShop es una cadena de tiendas minoristas de ropa con presencia en 5 ciudades de España: Madrid, Barcelona, Valencia, Sevilla y Bilbao. La empresa se dedica a la venta de productos de vestimenta y accesorios, categorizados en: Camisetas, Pantalones, Chaquetas, Zapatos y Accesorios.

---

## 2. Sistemas de Información

### 2.1 ERP (Enterprise Resource Planning)

El ERP de FashionShop integra los siguientes módulos:

| Modulo | Funcionalidad |
|--------|----------------|
| Ventas | Registro de transacciones diarias por tienda, cliente, producto y vendedor |
| Inventario | Control de stock por producto, talla y color; alertas de reposicion |
| RRHH | Gestion de empleados (vendedores, supervisores, gerentes) |
| Finanzas | Facturacion, costos de productos, margenes de ganancia, rentabilidad por sucursal |

### 2.2 SCM (Supply Chain Management)

| Modulo | Funcionalidad |
|--------|----------------|
| Proveedores | Base de datos de fabricantes y distribuidores de ropa |
| Pedidos a proveedor | Ordenes de compra automaticas basadas en niveles minimos de stock |
| Logistica | Seguimiento de envios, tiempos de entrega, costos de transporte |

### 2.3 DSS (Decision Support System)

El sistema de soporte a decisiones implementado es un dashboard interactivo desarrollado con Streamlit que permite a la gerencia:

- Filtrar por periodo de tiempo, sucursal y categoria de producto
- Visualizar KPIs como ventas totales, ganancia, unidades vendidas y numero de transacciones
- Analizar tendencias a traves de graficos de evolucion de ventas diarias
- Identificar los productos mas vendidos y mas rentables
- Comparar el rendimiento entre sucursales
- Segmentar clientes mediante clustering (K-Means) para campañas de marketing personalizadas

---

## 3. Diagrama de flujo de informacion

SISTEMAS DE ORIGEN:
--------------------
[ERP]                      [SCM]                    [OTROS]
- Ventas                   - Proveedores            - Clientes
- Productos                - Pedidos                - Calendario/Tiempo
- Sucursales               - Logistica
- Empleados

      |                          |                          |
      v                          v                          v

BASE DE DATOS TRANSACCIONAL (MySQL - tienda_transaccional)
-----------------------------------------------------------
tablas: productos, clientes, sucursales, ventas

      |
      v

PROCESO ETL (Python)
--------------------
Extract -> Transform -> Load

- Extraccion de datos desde tablas transaccionales
- Limpieza y transformacion de datos
- Generacion de claves sustitutas (SK)
- Calculo de metricas (total_venta, ganancia)
- Carga al Data Warehouse

      |
      v

DATA WAREHOUSE - ESQUEMA ESTRELLA (MySQL - tienda_dwh)
-------------------------------------------------------

TABLA DE HECHOS: fact_ventas
------------------------------
- id_venta_sk (PK)
- id_producto_sk (FK)
- id_cliente_sk (FK)
- id_tiempo_sk (FK)
- id_sucursal_sk (FK)
- cantidad
- precio_unitario
- costo_unitario
- total_venta
- ganancia

DIMENSIONES:
-------------

dim_producto:                dim_cliente:
- id_producto_sk (PK)        - id_cliente_sk (PK)
- id_producto_bk             - id_cliente_bk
- nombre                     - nombre
- categoria                  - email
- precio_unitario            - segmento
- costo_unitario

dim_tiempo:                  dim_sucursal:
- id_tiempo_sk (PK)          - id_sucursal_sk (PK)
- fecha                      - id_sucursal_bk
- año                        - nombre
- mes                        - ciudad
- dia                        - pais
- trimestre
- nombre_mes

RELACIONES:
-----------
fact_ventas.id_producto_sk -----> dim_producto.id_producto_sk
fact_ventas.id_cliente_sk ------> dim_cliente.id_cliente_sk
fact_ventas.id_tiempo_sk -------> dim_tiempo.id_tiempo_sk
fact_ventas.id_sucursal_sk -----> dim_sucursal.id_sucursal_sk

      |
      v

DASHBOARD (Streamlit)
---------------------
- Filtros interactivos (fecha, sucursal, categoria)
- KPIs en tiempo real (ventas totales, ganancia, unidades, transacciones)
- Grafico de evolucion de ventas diarias
- Top 10 productos mas vendidos
- Ventas por categoria y por sucursal
- Tabla de datos detallados
- Integracion con clustering de clientes

      |
      v

TOMA DE DECISIONES (DSS)
-------------------------
La gerencia utiliza el dashboard para:
- Identificar productos y categorias mas rentables
- Detectar estacionalidad en las ventas
- Comparar rendimiento entre sucursales
- Segmentar clientes para campañas de marketing
- Optimizar inventario basado en tendencias de venta

---

## 4. Justificacion del diseño del esquema estrella

Se eligio un esquema estrella para el Data Warehouse por las siguientes razones:

### Ventajas:
1. Simplicidad de consultas: Las consultas analiticas requieren pocos JOINs
2. Rendimiento: Optimizado para lecturas y agregaciones (SUM, COUNT, AVG)
3. Mantenibilidad: Estructura facil de entender para los analistas de negocio
4. Escalabilidad: Permite agregar nuevas dimensiones sin afectar las existentes

### Dimensiones seleccionadas:

| Dimension | Justificacion |
|-----------|----------------|
| dim_producto | Permite analizar rentabilidad por producto, categoria y rango de precios |
| dim_cliente | Facilita la segmentacion de clientes y analisis de comportamiento de compra |
| dim_tiempo | Habilita analisis de estacionalidad, tendencias y comparativas temporales |
| dim_sucursal | Permite comparar rendimiento entre diferentes ubicaciones geograficas |

### Tabla de hechos:

fact_ventas contiene metricas cuantitativas que permiten:
- Calcular ingresos totales y margenes de ganancia
- Medir volumen de ventas en unidades
- Evaluar rentabilidad por cualquier combinacion de dimensiones
- Realizar analisis de cohortes y tendencias

### Relacion con la estrategia de negocio:

El diseño responde directamente a las preguntas clave de la gerencia:

| Pregunta de negocio | Componentes del DWH que la responden |
|---------------------|--------------------------------------|
| ¿Que productos generan mas ganancia? | dim_producto + fact_ventas |
| ¿Hay estacionalidad en las ventas? | dim_tiempo + fact_ventas |
| ¿Como se comportan los clientes? | dim_cliente + clustering (K-Means) |
| ¿Que sucursales rinden mejor? | dim_sucursal + fact_ventas |
| ¿Que categorias son mas rentables? | dim_producto.categoria + fact_ventas |

---

## 5. Tecnologias utilizadas

| Componente | Tecnologia | Version |
|------------|------------|---------|
| Base de datos transaccional | MySQL | 8.4 |
| Data Warehouse | MySQL | 8.4 |
| ETL | Python + pandas + SQLAlchemy | 3.14 |
| Generacion de datos ficticios | Faker | - |
| Analisis exploratorio | pandas, matplotlib, seaborn | - |
| Mineria de datos (clustering) | scikit-learn (K-Means) | - |
| Dashboard interactivo | Streamlit | - |
| Entorno de desarrollo | Visual Studio Code / Ubuntu | - |

---

## 6. Proceso ETL (Extract, Transform, Load)

### Extract (Extraccion)
- Conexion a la base de datos transaccional tienda_transaccional
- Extraccion de tablas: ventas, productos, clientes, sucursales
- Volumen de datos: 10,000 registros de ventas

### Transform (Transformacion)
- Renombrado de columnas para estandarizacion
- Generacion de claves sustitutas (SK) para cada dimension
- Creacion de la dimension tiempo a partir de fechas unicas
- Calculo de metricas derivadas: total_venta = cantidad * precio_unitario, ganancia = total_venta - (cantidad * costo_unitario)
- Union de tablas para asignar claves foraneas correctas

### Load (Carga)
- Limpieza de tablas existentes en el Data Warehouse
- Carga de dimensiones (dim_producto, dim_cliente, dim_sucursal, dim_tiempo)
- Carga de tabla de hechos (fact_ventas)
- Verificacion de integridad referencial

---

## 7. Analisis y mineria de datos realizados

### 7.1 Analisis de productos mas rentables
- Top 10 productos por ganancia total
- Producto estrella: "Me Sport" con $54,720.05 de ganancia

### 7.2 Estacionalidad de ventas
- Mes con mayores ventas: Enero ($376,206)
- Diciembre y Marzo tambien presentan altos volumenes
- Junio muestra una caida significativa ($38,649)

### 7.3 Rentabilidad por categoria
- Categoria mas rentable: Accesorios ($230,931)
- Seguida por Camisetas ($215,487) y Chaquetas ($180,037)

### 7.4 Clustering de clientes (K-Means)
Se identificaron 3 segmentos de clientes:

| Cluster | Perfil | Clientes | Gasto promedio |
|---------|--------|----------|----------------|
| 0 | Bajo gasto / Baja frecuencia | 51 | $8,680 |
| 1 | Alto gasto / Alta frecuencia | 57 | $13,051 |
| 2 | Bajo gasto / Alta frecuencia | 92 | $10,761 |

### 7.5 Rendimiento por sucursal
- Sucursal mas rentable: Barcelona ($193,447)
- Madrid presenta el rendimiento mas bajo ($183,109)

---

## 8. Dashboard interactivo (DSS)

El dashboard desarrollado con Streamlit incluye:

### 8.1 Componentes principales
- **Sidebar de filtros**: Rango de fechas, sucursal, categoria
- **KPIs**: Ventas totales, ganancia total, unidades vendidas, transacciones
- **Graficos**:
  - Evolucion de ventas diarias (linea)
  - Top 10 productos mas vendidos (barras horizontales)
  - Ventas por categoria (barras horizontales)
  - Ventas por sucursal (barras horizontales)
- **Tabla detallada**: Datos de ventas expandibles

### 8.2 Funcionalidades DSS
- Soporte a decisiones estrategicas (que productos impulsar)
- Identificacion de sucursales con bajo rendimiento
- Segmentacion de clientes para campañas especificas
- Planificacion de inventario basada en estacionalidad

---

## 9. Conclusiones

El proyecto implementa exitosamente un Mini Data Warehouse que permite a FashionShop:

1. **Integrar** datos de multiples fuentes (ERP, SCM) en un repositorio centralizado
2. **Automatizar** el flujo ETL para mantener actualizado el Data Warehouse
3. **Visualizar** KPIs clave mediante un dashboard interactivo en Streamlit
4. **Segmentar clientes** con tecnicas de clustering (K-Means) para campañas de marketing dirigidas
5. **Identificar oportunidades** de mejora:
   - Productos mas rentables (categoria Sport)
   - Sucursales destacadas (Barcelona)
   - Patrones estacionales (Enero como mes pico)
   - Segmentos de clientes valiosos (Cluster 1: alto gasto/alta frecuencia)

El sistema de soporte a decisiones (DSS) resultante permite a la gerencia tomar decisiones basadas en datos, mejorando la rentabilidad y eficiencia operativa de la cadena de tiendas FashionShop.

---

## 10. Entregables del proyecto

| Fase | Entregable | Estado |
|------|------------|--------|
| 1 | Diseño del negocio y sistemas | Completado |
| 2 | Base de datos transaccional con datos ficticios | Completado |
| 3 | Diseño del esquema estrella | Completado |
| 4 | Proceso ETL con Python | Completado |
| 5 | Analisis y mineria de datos | Completado |
| 6 | Dashboard interactivo con Streamlit | Completado |

---
