from fastapi import APIRouter
from datetime import datetime, timezone

from app.dataConfigure.models.schemas import RunRequest

router = APIRouter()


@router.get("/")
async def root():
    return {"message": "MathLite API", "status": "running"}


@router.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@router.post("/tokenize")
async def tokenize(req: RunRequest):
    from app.lexer.lexer import Lexer

    lexer = Lexer(req.source)
    tokens = lexer.tokenize()

    return {
        "tokens": [t.to_dict() for t in tokens],
        "errors": [e.to_dict() for e in lexer.errors],
    }


@router.post("/parse")
async def parse_code(req: RunRequest):
    from app.lexer.lexer import Lexer
    from app.parser.parser import Parser
    from backend.app.parser.ast import ast_to_text

    lexer = Lexer(req.source)
    tokens = lexer.tokenize()

    parser_ = Parser(tokens)
    program = parser_.parse()

    errors = [e.to_dict() for e in lexer.errors] + \
             [e.to_dict() for e in parser_.errors]

    return {
        "ast_text": ast_to_text(program),
        "ast_json": program.to_dict(),
        "errors": errors,
    }