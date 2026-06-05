import mysql.connector
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker('es_ES')

conn = mysql.connector.connect(
    host='localhost',
    user='python_user',
    password='',
    database='tienda_transaccional'
)
cursor = conn.cursor()

print("🚀 Generando datos ficticios...")

# 1. Insertar 50 productos
print("📦 Insertando productos...")
categorias = ['Camisetas', 'Pantalones', 'Chaquetas', 'Zapatos', 'Accesorios']
for _ in range(50):
    nombre = fake.word().capitalize() + " " + random.choice(['Premium', 'Basic', 'Sport', 'Classic'])
    categoria = random.choice(categorias)
    precio = round(random.uniform(15, 150), 2)
    costo = round(precio * random.uniform(0.4, 0.7), 2)
    cursor.execute(
        "INSERT INTO productos (nombre, categoria, precio_unitario, costo_unitario) VALUES (%s, %s, %s, %s)",
        (nombre, categoria, precio, costo)
    )

# 2. Insertar 200 clientes
print("👥 Insertando clientes...")
segmentos = ['Regular', 'Premium', 'Ocasional']
for _ in range(200):
    nombre = fake.name()
    email = fake.email()
    fecha_registro = fake.date_between(start_date='-2y', end_date='today')
    segmento = random.choice(segmentos)
    cursor.execute(
        "INSERT INTO clientes (nombre, email, fecha_registro, segmento) VALUES (%s, %s, %s, %s)",
        (nombre, email, fecha_registro, segmento)
    )

# 3. Insertar 5 sucursales
print("🏢 Insertando sucursales...")
ciudades = ['Madrid', 'Barcelona', 'Valencia', 'Sevilla', 'Bilbao']
for ciudad in ciudades:
    nombre = f"FashionShop {ciudad}"
    cursor.execute(
        "INSERT INTO sucursales (nombre, ciudad, pais) VALUES (%s, %s, %s)",
        (nombre, ciudad, 'España')
    )

conn.commit()

# 4. Obtener IDs para las ventas
cursor.execute("SELECT id_cliente FROM clientes")
clientes = [row[0] for row in cursor.fetchall()]
cursor.execute("SELECT id_producto FROM productos")
productos = [row[0] for row in cursor.fetchall()]
cursor.execute("SELECT id_sucursal FROM sucursales")
sucursales = [row[0] for row in cursor.fetchall()]

# 5. Insertar 10,000 ventas
print("💵 Insertando ventas (esto tomará unos segundos)...")
start_date = datetime.now() - timedelta(days=180)
end_date = datetime.now()

for i in range(10000):
    if i % 2000 == 0:
        print(f"  Progreso: {i}/10000 ventas")
    id_cliente = random.choice(clientes)
    id_producto = random.choice(productos)
    id_sucursal = random.choice(sucursales)
    cantidad = random.randint(1, 5)
    fecha_venta = fake.date_between(start_date=start_date, end_date=end_date)
    cursor.execute(
        "INSERT INTO ventas (id_cliente, id_producto, id_sucursal, cantidad, fecha_venta) VALUES (%s, %s, %s, %s, %s)",
        (id_cliente, id_producto, id_sucursal, cantidad, fecha_venta)
    )

conn.commit()
cursor.close()
conn.close()

print("\n✅ Datos generados exitosamente!")
print("   - 50 productos")
print("   - 200 clientes")
print("   - 5 sucursales")
print("   - 10,000 ventas")