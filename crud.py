"""Operaciones CRUD con PyMongo sobre mercabox."""
from datetime import datetime

from conexion import get_client

db = get_client()["mercabox"]

# ---- CREATE: crear un cliente nuevo
nuevo = {
    "_id": "cli_prueba",
    "nombre": "Cliente de Prueba",
    "email": "prueba@correo-ejemplo.com",
    "region": "Metropolitana",
    "fecha_registro": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
}
db.clientes.delete_one({"_id": nuevo["_id"]})  # permite re-ejecutar el script
res = db.clientes.insert_one(nuevo)
print("CREATE -> insertado:", res.inserted_id)

# ---- READ: leer el cliente creado
print("READ   ->", db.clientes.find_one({"_id": "cli_prueba"}))

# ---- UPDATE: actualizar el precio de un producto
antes = db.productos.find_one({"_id": "prod_1"})
nuevo_precio = round(antes["precio"] * 1.10)  # +10 %
db.productos.update_one({"_id": "prod_1"}, {"$set": {"precio": nuevo_precio}})
despues = db.productos.find_one({"_id": "prod_1"})
print(f"UPDATE -> {antes['nombre']}: precio {antes['precio']} -> {despues['precio']}")

# ---- DELETE: eliminar el cliente creado
res = db.clientes.delete_one({"_id": "cli_prueba"})
print("DELETE -> eliminados:", res.deleted_count)
print("Verificación:", db.clientes.find_one({"_id": "cli_prueba"}))
