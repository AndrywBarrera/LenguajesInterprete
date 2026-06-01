import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from app.dataConfigure.models.schemas import RunRequest
from app.dataConfigure.pipeline import run_mathlite
from app.dataConfigure.core.database import get_collection

router = APIRouter()


@router.post("/run")
async def run_code(req: RunRequest):
    if not req.source.strip():
        raise HTTPException(status_code=400, detail="El código fuente no puede estar vacío")

    result = run_mathlite(req.source)

    try:
        col = get_collection()
        doc = {
            "_id": str(uuid.uuid4()),
            "source": req.source,
            "output": result.output,
            "errors": result.errors,
            "success": result.success,
            "tokens": result.tokens,
            "ast_text": result.ast_text,
            "category": "auto",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        print("Inserting document into MongoDB:", doc)
        await col.insert_one(doc)
    except Exception:
        pass
    print(result.to_dict())    
    return result.to_dict()