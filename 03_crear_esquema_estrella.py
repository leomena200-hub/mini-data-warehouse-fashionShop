import mysql.connector

config = {
    'user': 'python_user',
    'password': '',
    'host': 'localhost'
}

conn = mysql.connector.connect(**config)
cursor = conn.cursor()

cursor.execute("CREATE DATABASE IF NOT EXISTS tienda_dwh")
conn.database = "tienda_dwh"
print("✅ Base de datos 'tienda_dwh' creada")

queries = [
    """
    CREATE TABLE IF NOT EXISTS dim_producto (
        id_producto_sk INT AUTO_INCREMENT PRIMARY KEY,
        id_producto_bk INT,
        nombre VARCHAR(100),
        categoria VARCHAR(50),
        precio_unitario DECIMAL(10,2),
        costo_unitario DECIMAL(10,2)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS dim_cliente (
        id_cliente_sk INT AUTO_INCREMENT PRIMARY KEY,
        id_cliente_bk INT,
        nombre VARCHAR(100),
        email VARCHAR(100),
        segmento VARCHAR(50)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS dim_tiempo (
        id_tiempo_sk INT AUTO_INCREMENT PRIMARY KEY,
        fecha DATE,
        año INT,
        mes INT,
        dia INT,
        trimestre INT,
        nombre_mes VARCHAR(20)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS dim_sucursal (
        id_sucursal_sk INT AUTO_INCREMENT PRIMARY KEY,
        id_sucursal_bk INT,
        nombre VARCHAR(100),
        ciudad VARCHAR(100),
        pais VARCHAR(50)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS fact_ventas (
        id_venta_sk INT AUTO_INCREMENT PRIMARY KEY,
        id_producto_sk INT,
        id_cliente_sk INT,
        id_tiempo_sk INT,
        id_sucursal_sk INT,
        cantidad INT,
        precio_unitario DECIMAL(10,2),
        costo_unitario DECIMAL(10,2),
        total_venta DECIMAL(10,2),
        ganancia DECIMAL(10,2),
        FOREIGN KEY (id_producto_sk) REFERENCES dim_producto(id_producto_sk),
        FOREIGN KEY (id_cliente_sk) REFERENCES dim_cliente(id_cliente_sk),
        FOREIGN KEY (id_tiempo_sk) REFERENCES dim_tiempo(id_tiempo_sk),
        FOREIGN KEY (id_sucursal_sk) REFERENCES dim_sucursal(id_sucursal_sk)
    )
    """
]

for query in queries:
    cursor.execute(query)

print("✅ Esquema estrella creado: dim_producto, dim_cliente, dim_tiempo, dim_sucursal, fact_ventas")

cursor.close()
conn.close()