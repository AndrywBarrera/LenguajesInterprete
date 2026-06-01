from fastapi import HTTPException
import motor.motor_asyncio

from app.dataConfigure.core.config import MONGO_URI, DB_NAME, COLLECTION

# Cliente global reutilizable (Lambda lo puede reutilizar entre invocaciones)
_mongo_client: motor.motor_asyncio.AsyncIOMotorClient | None = None


def _get_client():
    """
    Obtiene o crea el cliente de MongoDB (lazy connection).
    Compatible con AWS Lambda.
    """
    global _mongo_client

    if _mongo_client is None:
        try:
            _mongo_client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
            
        except Exception:
            raise HTTPException(
                status_code=503,
                detail="No se pudo conectar a la base de datos"
            )
    print("MongoDB client initialized",_mongo_client)
    return _mongo_client


def get_collection():
    """
    Retorna la colección configurada.
    Crea la conexión si aún no existe.
    """
    client = _get_client()
    print("Accessing collection:", DB_NAME, COLLECTION)
    print("MongoDB client state:", client[DB_NAME][COLLECTION])
    return client[DB_NAME][COLLECTION]