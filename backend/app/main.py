from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import get_settings
from .db import db
from .routes import router
from .seed import seed_database


@asynccontextmanager
async def lifespan(_: FastAPI):
    await db.connect()
    await seed_database()
    yield
    await db.close()


app = FastAPI(title="SchemeFinder API", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_origin_list, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": "Please check the highlighted fields.", "errors": exc.errors()})


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "storage": "memory-demo" if db.using_memory else "mongodb"}
