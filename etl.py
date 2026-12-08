"""ETL: mercabox -> (Pandas) -> mercabox_analitica.

Se puede ejecutar muchas veces: cada vez reemplaza las colecciones de salida
(drop + insert), por lo que nunca duplica datos.
"""
import pandas as pd

from conexion import get_client

client = get_client()
origen = client["mercabox"]
destino = client["mercabox_analitica"]

# ------------------------------------------------------------ EXTRACCIÓN
pedidos = pd.DataFrame(list(origen.pedidos.find()))
clientes = pd.DataFrame(list(origen.clientes.find()))
productos = pd.DataFrame(list(origen.productos.find()))
print(f"Extraído: pedidos={len(pedidos)} clientes={len(clientes)} productos={len(productos)}")

n_texto = sum(isinstance(i["precio_unitario"], str)
              for lista in pedidos["items"] for i in lista)  # para T3 (antes de T1)

# T1. Eliminar pedidos duplicados (mismo cliente_id y misma fecha)
n0 = len(pedidos)
pedidos = (pedidos.sort_values("_id")
           .drop_duplicates(subset=["cliente_id", "fecha"], keep="first")
           .reset_index(drop=True))
print(f"T1 duplicados: {n0} -> {len(pedidos)} pedidos ({n0 - len(pedidos)} eliminados)")

# T2. Normalizar la región (strip + title)
reg_antes = clientes["region"].nunique()
clientes["region"] = clientes["region"].str.strip().str.title()
print(f"T2 regiones: {reg_antes} -> {clientes['region'].nunique()} distintas")

# T4. Fecha de texto a fecha + mes AAAA-MM
pedidos["fecha"] = pd.to_datetime(pedidos["fecha"])
pedidos["mes"] = pedidos["fecha"].dt.strftime("%Y-%m")
clientes["fecha_registro"] = pd.to_datetime(clientes["fecha_registro"])

# T5. Desanidar items (un registro por ítem)
items = pedidos[["_id", "items"]].explode("items").reset_index(drop=True)
items = pd.concat([items["_id"], pd.json_normalize(items["items"])], axis=1)
items = items.rename(columns={"_id": "pedido_id"})

# T3. precio_unitario a número
items["precio_unitario"] = pd.to_numeric(items["precio_unitario"])
items["monto"] = items["cantidad"] * items["precio_unitario"]
print(f"T3 precios: {n_texto} precios de texto en el origen, convertidos a número ({len(items)} ítems tras T1)")

# T6. Métricas
total = items.groupby("pedido_id")["monto"].sum().rename("total")
pedidos = pedidos.rename(columns={"_id": "pedido_id"}).drop(columns=["items"])
pedidos = pedidos.merge(total, on="pedido_id", how="left")
pedidos["campana"] = pedidos["campana"].fillna("Sin campaña")
pedidos["completado"] = (pedidos["estado"] == "Completado").astype(int)

# T5 (cruce con clientes)
cli = clientes.rename(columns={"_id": "cliente_id", "nombre": "cliente_nombre"})
pedidos = pedidos.merge(
    cli[["cliente_id", "cliente_nombre", "region", "fecha_registro"]],
    on="cliente_id", how="left")
pedidos["cliente_nuevo"] = (pedidos["fecha_registro"].dt.year == 2025).astype(int)

pedidos_limpios = pedidos[[
    "pedido_id", "cliente_id", "cliente_nombre", "region", "fecha", "mes",
    "estado", "campana", "total", "completado", "cliente_nuevo"]].copy()

# T5 (cruce con productos): detalle de ítems de pedidos «Completado»
prod = productos.rename(columns={"_id": "producto_id", "nombre": "producto"})
detalle = (items
           .merge(prod[["producto_id", "producto", "categoria"]], on="producto_id", how="left")
           .merge(pedidos[["pedido_id", "mes", "region", "campana", "completado"]],
                  on="pedido_id", how="left"))
detalle = detalle[detalle["completado"] == 1]
detalle_ventas = detalle[[
    "pedido_id", "mes", "region", "campana", "producto", "categoria",
    "cantidad", "precio_unitario", "monto"]].copy()

# ------------------------------------------------------------ CARGA
pedidos_limpios["fecha"] = pedidos_limpios["fecha"].dt.to_pydatetime()
for nombre, df in [("pedidos_limpios", pedidos_limpios), ("detalle_ventas", detalle_ventas)]:
    destino[nombre].drop()
    destino[nombre].insert_many(df.to_dict("records"))
    print(f"Escrito mercabox_analitica.{nombre}: {destino[nombre].count_documents({})} documentos")

# ------------------------------------------------------------ KPIs (control)
comp = pedidos_limpios[pedidos_limpios["completado"] == 1]
print("\nKPIs de control")
print(f"K1 Ventas totales      : ${comp['total'].sum():,.0f}  (meta >= 110.000.000)")
print(f"K2 Ticket promedio     : ${comp['total'].mean():,.0f}  (meta >= 100.000)")
print(f"K3 Tasa de conversión  : {pedidos_limpios['completado'].mean()*100:.1f}%  (meta >= 80%)")
print(f"K4 Pedidos clientes nuevos: {pedidos_limpios['cliente_nuevo'].mean()*100:.1f}%  (meta >= 25%)")
