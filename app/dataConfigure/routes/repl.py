from fastapi import APIRouter

from app.dataConfigure.models.schemas import ReplRequest
from app.dataConfigure.pipeline import run_repl_line
from app.dataConfigure.services.repl_service import get_or_create_session, delete_session

router = APIRouter()


@router.post("/repl")
async def repl(req: ReplRequest):
    sid, interp = get_or_create_session(req.session_id)
    result = run_repl_line(req.line, interp)
    return {"session_id": sid, **result}


@router.delete("/repl/{session_id}")
async def clear_repl(session_id: str):
    delete_session(session_id)
    return {"message": "Sesión eliminada"}