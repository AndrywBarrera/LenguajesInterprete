import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, HTTPException

from app.dataConfigure.models.schemas import SaveTestRequest
from app.dataConfigure.pipeline import run_mathlite
from app.dataConfigure.core.database import get_collection

router = APIRouter()


@router.post("/tests")
async def save_test(req: SaveTestRequest):
    if not req.source.strip():
        raise HTTPException(400, "El código fuente no puede estar vacío")

    if not req.name.strip():
        raise HTTPException(400, "El nombre no puede estar vacío")

    result = run_mathlite(req.source)
    col = get_collection()

    doc = {
        "_id": str(uuid.uuid4()),
        "name": req.name,
        "description": req.description,
        "source": req.source,
        "category": req.category,
        "output": result.output,
        "errors": result.errors,
        "success": result.success,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    await col.insert_one(doc)
    return {"id": doc["_id"], "message": "Caso de prueba guardado correctamente"}


@router.get("/tests")
async def list_tests(category: Optional[str] = None, limit: int = 50):
    col = get_collection()
    query = {"category": category} if category else {}

    cursor = col.find(query).sort("created_at", -1).limit(limit)

    docs = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        docs.append(doc)

    total = await col.count_documents(query)

    return {"tests": docs, "total": total}


@router.get("/tests/{test_id}")
async def get_test(test_id: str):
    col = get_collection()
    doc = await col.find_one({"_id": test_id})

    if not doc:
        raise HTTPException(status_code=404, detail="Caso de prueba no encontrado")

    doc["_id"] = str(doc["_id"])
    return doc


@router.delete("/tests/{test_id}")
async def delete_test(test_id: str):
    col = get_collection()
    result = await col.delete_one({"_id": test_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Caso de prueba no encontrado")

    return {"message": "Caso eliminado"}