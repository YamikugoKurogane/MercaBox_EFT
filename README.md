# MercaBox – Evaluación Final Transversal (BDY0101)

Solución de datos no relacionales: MongoDB Atlas + Python (PyMongo, Pandas, Flask) + Atlas Charts.

Flujo: `JSON → mercabox → Python (consultas, CRUD, etl.py) → mercabox_analitica → Atlas Charts` (y `api.py` lee de `mercabox_analitica`).

## Requisitos
Python 3.10+, cuenta gratuita en MongoDB Atlas (clúster M0).

## Configuración de Atlas (una sola vez)
1. Crear un clúster gratuito **M0**.
2. Crear un usuario de base de datos con rol de lectura y escritura (`readWriteAnyDatabase`).
3. Agregar una regla de acceso de red (*IP Access List*) con tu IP.
4. Copiar la cadena de conexión (`mongodb+srv://...`); se usará solo como variable de entorno.

## Pasos
1. Crear el entorno e instalar librerías:
   `python -m venv venv` → activarlo → `pip install -r requirements.txt`
2. Definir la cadena de conexión **sin escribirla en el código**:
   - Windows (PowerShell): `$env:MONGO_URI="mongodb+srv://USUARIO:CLAVE@HOST/"`
   - Mac/Linux: `export MONGO_URI="mongodb+srv://USUARIO:CLAVE@HOST/"`
3. Cargar los datos (carpeta `datos/` del anexo): `cd datos` → `python cargar.py` (crea la base `mercabox`: 200 clientes, 60 productos, 1.525 pedidos).
4. `python consultas.py` → Q1 a Q4
5. `python crud.py` → crear, leer, actualizar y eliminar
6. `python etl.py` → genera `mercabox_analitica.pedidos_limpios` y `detalle_ventas` (se puede repetir sin duplicar: reemplaza las colecciones en cada ejecución)
7. `python api.py` → abrir http://127.0.0.1:5000/kpis y http://127.0.0.1:5000/top-productos
8. Dashboard «MercaBox – Panel de ventas» en Atlas Charts, usando solo las colecciones de `mercabox_analitica`, con filtro por región y actualización automática (ver capturas en `capturas/`)
9. Prueba de actualización: `cd datos` → `python agregar_pedidos.py` (agrega 10 pedidos), luego volver a la raíz y `python etl.py`; comparar los KPIs antes y después.

## Archivos
| Archivo | Función |
|---|---|
| datos/cargar.py | Carga los JSON del anexo en la base `mercabox` |
| datos/agregar_pedidos.py | Prueba de actualización: agrega 10 pedidos |
| conexion.py | Conexión compartida (lee MONGO_URI) |
| consultas.py | Consultas Q1–Q4 |
| crud.py | Operaciones CRUD |
| etl.py | Extracción, transformación (T1–T6) y carga |
| api.py | API Flask (/kpis, /top-productos) |
| requirements.txt | Dependencias (pymongo, pandas, flask) |
| capturas/ | Evidencias: Atlas, scripts, API, dashboard antes y después |

## Colecciones generadas (`mercabox_analitica`)
| Colección | Un documento por | Documentos |
|---|---|---|
| pedidos_limpios | pedido (sin duplicados) | 1.500 (1.510 tras agregar los 10 pedidos) |
| detalle_ventas | ítem de un pedido «Completado» | 2.103 (2.113 tras agregar los 10 pedidos) |

> No se incluyen contraseñas ni cadenas de conexión en este repositorio (`venv/`, `__pycache__/` y archivos con credenciales están en `.gitignore`).
