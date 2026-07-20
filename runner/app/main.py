import uvicorn
from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.cache.redis_client import get_redis, close_redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db
from app.modules.users.router import router as user_router
from app.modules.events.router import router as event_router
from app.modules.registrations.router import router as registrations_router
from app.modules.results.router import router as results_router
from app.middleware.logging_requests import LoggingMiddleware
from app.middleware.exception_middleware import ExceptionMiddleware
from app.core.logging_config import setup_logging
from app.core.config import settings
from app.core.exceptions import *


@asynccontextmanager
async def lifespan(app: FastAPI):
    await get_redis()
    yield
    await close_redis()


app = FastAPI(
    title='Runner',redirect_slashes=False, lifespan=lifespan
)

setup_logging(debug=False)

app.add_middleware(ExceptionMiddleware)
app.add_middleware(LoggingMiddleware)

@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )

@app.exception_handler(ForbiddenError)
async def forbidden_handler(request: Request, exc: ForbiddenError):
    return JSONResponse(
        status_code=403,
        content={"detail": str(exc)},
    )

@app.exception_handler(BadRequestError)
async def bad_request_handler(request: Request, exc: BadRequestError):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)},
    )

@app.exception_handler(AlreadyExistsError)
async def already_exists_handler(request: Request, exc: AlreadyExistsError):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)})

app.include_router(user_router, prefix="/api/v1")
app.include_router(event_router, prefix="/api/v1")
app.include_router(registrations_router, prefix="/api/v1")
app.include_router(results_router, prefix="/api/v1")

@app.get("/db-check")
async def db_check():
    return {"db":"ok"}



