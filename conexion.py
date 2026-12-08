"""Conexión compartida a MongoDB Atlas.

La cadena de conexión NO se escribe en el código (así no se sube al repositorio).
Se toma de la variable de entorno MONGO_URI o, si no existe, se pide por teclado.
"""
import os
from getpass import getpass

from pymongo import MongoClient


def get_client():
    uri = os.environ.get("MONGO_URI") or getpass("Cadena de conexión de Atlas: ")
    return MongoClient(uri)
