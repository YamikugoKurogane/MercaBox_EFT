"""Consultas Q1 a Q4 sobre la base mercabox (PyMongo)."""
from conexion import get_client

db = get_client()["mercabox"]

# ---------------------------------------------------------------- Q1
# Filtro + proyección: pedidos «Completado» de un cliente, solo fecha y estado.
CLIENTE = "cli_1"
print(f"\n=== Q1: pedidos Completado de {CLIENTE} (solo fecha y estado) ===")
q1 = db.pedidos.find(
    {"cliente_id": CLIENTE, "estado": "Completado"},
    {"_id": 0, "fecha": 1, "estado": 1},
)
for doc in q1:
    print(doc)

# ---------------------------------------------------------------- Q2
# $unwind de items: 5 productos con más unidades vendidas.
print("\n=== Q2: Top 5 productos por unidades vendidas ===")
q2 = db.pedidos.aggregate([
    {"$unwind": "$items"},
    {"$group": {"_id": "$items.producto_id", "unidades": {"$sum": "$items.cantidad"}}},
    {"$sort": {"unidades": -1, "_id": 1}},  # _id desempata (hay empate en 88 unidades)
    {"$limit": 5},
    {"$lookup": {"from": "productos", "localField": "_id",
                 "foreignField": "_id", "as": "prod"}},
    {"$project": {"_id": 0, "producto_id": "$_id", "unidades": 1,
                  "producto": {"$arrayElemAt": ["$prod.nombre", 0]}}},
])
for doc in q2:
    print(doc)

# ---------------------------------------------------------------- Q3
# $group: total vendido por mes (pedidos Completado).
# precio_unitario puede venir como texto en algunos ítems -> $toDouble.
print("\n=== Q3: Total vendido por mes (pedidos Completado) ===")
q3 = db.pedidos.aggregate([
    {"$match": {"estado": "Completado"}},
    {"$unwind": "$items"},
    {"$group": {
        "_id": {"$substr": ["$fecha", 0, 7]},
        "total_vendido": {"$sum": {"$multiply": [
            "$items.cantidad", {"$toDouble": "$items.precio_unitario"}]}},
    }},
    {"$sort": {"_id": 1}},
])
for doc in q3:
    print({"mes": doc["_id"], "total_vendido": round(doc["total_vendido"])})

# ---------------------------------------------------------------- Q4
# $lookup pedidos -> clientes: cantidad de pedidos por región.
# Las regiones vienen mal escritas (mayúsculas/minúsculas/espacios). MongoDB no
# convierte bien las tildes con $toLower, así que se agrupa por región sin espacios
# y luego se normaliza en Python (strip + title) sumando las variantes.
print("\n=== Q4: Pedidos por región ($lookup pedidos -> clientes) ===")
q4 = db.pedidos.aggregate([
    {"$lookup": {"from": "clientes", "localField": "cliente_id",
                 "foreignField": "_id", "as": "cliente"}},
    {"$unwind": "$cliente"},
    {"$group": {"_id": {"$trim": {"input": "$cliente.region"}},
                "pedidos": {"$sum": 1}}},
])
por_region = {}
for doc in q4:
    region = doc["_id"].strip().title()
    por_region[region] = por_region.get(region, 0) + doc["pedidos"]
for region, n in sorted(por_region.items(), key=lambda x: -x[1]):
    print({"region": region, "pedidos": n})
