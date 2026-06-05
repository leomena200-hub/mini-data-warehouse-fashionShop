import mysql.connector
from mysql.connector import Error

# Configuración con python_user SIN CONTRASEÑA
config = {
    'user': 'python_user',
    'password': '',
    'host': 'localhost'
}

def create_connection(config, database=None):
    try:
        if database:
            conn = mysql.connector.connect(**config, database=database)
        else:
            conn = mysql.connector.connect(**config)
        print("✅ Conexión exitosa a MySQL")
        return conn
    except Error as e:
        print(f"❌ Error de conexión: {e}")
        return None

def create_database(conn):
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS tienda_transaccional")
    print("✅ Base de datos 'tienda_transaccional' lista")
    cursor.close()

def create_tables(conn):
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id_producto INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(100),
            categoria VARCHAR(50),
            precio_unitario DECIMAL(10,2),
            costo_unitario DECIMAL(10,2)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id_cliente INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(100),
            email VARCHAR(100),
            fecha_registro DATE,
            segmento VARCHAR(50)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sucursales (
            id_sucursal INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(100),
            ciudad VARCHAR(100),
            pais VARCHAR(50)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id_venta INT AUTO_INCREMENT PRIMARY KEY,
            id_cliente INT,
            id_producto INT,
            id_sucursal INT,
            cantidad INT,
            fecha_venta DATE,
            FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente),
            FOREIGN KEY (id_producto) REFERENCES productos(id_producto),
            FOREIGN KEY (id_sucursal) REFERENCES sucursales(id_sucursal)
        )
    """)
    
    print("✅ Tablas creadas: productos, clientes, sucursales, ventas")
    cursor.close()

conn = create_connection(config)
if conn:
    create_database(conn)
    conn.database = "tienda_transaccional"
    create_tables(conn)
    conn.close()
    print("\n🎉 Estructura transaccional creada exitosamente")
else:
    print("No se pudo conectar a MySQL")