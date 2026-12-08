"""API Flask: lee desde mercabox_analitica (MongoDB Atlas).

Ejecutar:  python api.py   y abrir http://127.0.0.1:5000/kpis
"""
from flask import Flask, jsonify

from conexion import get_client

app = Flask(__name__)
app.json.ensure_ascii = False  # para ver bien tildes y ñ
db = get_client()["mercabox_analitica"]


@app.get("/")
def inicio():
    return jsonify({"endpoints": ["/kpis", "/top-productos"]})


@app.get("/kpis")
def kpis():
    r = list(db.pedidos_limpios.aggregate([{"$group": {
        "_id": None,
        "ventas": {"$sum": {"$cond": [{"$eq": ["$completado", 1]}, "$total", 0]}},
        "completados": {"$sum": "$completado"},
        "pedidos": {"$sum": 1},
        "nuevos": {"$sum": "$cliente_nuevo"},
    }}]))[0]
    return jsonify({
        "ventas_totales": round(r["ventas"]),
        "ticket_promedio": round(r["ventas"] / r["completados"]),
        "tasa_conversion_pct": round(r["completados"] / r["pedidos"] * 100, 1),
        "pedidos_clientes_nuevos_pct": round(r["nuevos"] / r["pedidos"] * 100, 1),
    })


@app.get("/top-productos")
def top_productos():
    datos = db.detalle_ventas.aggregate([
        {"$group": {"_id": "$producto", "monto": {"$sum": "$monto"}}},
        {"$sort": {"monto": -1}},
        {"$limit": 5},
        {"$project": {"_id": 0, "producto": "$_id", "monto": {"$round": ["$monto", 0]}}},
    ])
    return jsonify(list(datos))


if __name__ == "__main__":
    app.run(port=5000, debug=False)
