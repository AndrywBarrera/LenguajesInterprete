from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.dataConfigure.core.config import ALLOWED_ORIGINS

from app.dataConfigure.routes import run, repl, tests, utils

app = FastAPI(
    title="MathLite Interpreter API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS, 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas
app.include_router(utils.router)
app.include_router(run.router)
app.include_router(repl.router)
app.include_router(tests.router)