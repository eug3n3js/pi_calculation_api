import os
import uvicorn
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI

from services import TaskService
from exceptions import ValidationException, NoTaskException
from .exception_handler import global_exception_handler
from routers import  task_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup()
    yield
    await shutdown()


async def startup():
    TaskService.initialize()


async def shutdown():
    pass


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application instance.
    
    Returns:
        FastAPI: Configured FastAPI application with routes and exception handlers
    """
    app = FastAPI(
        lifespan=lifespan,
        docs_url="/docs",

    )
    
    app.include_router(task_router)
    app.add_exception_handler(ValidationException, global_exception_handler)
    app.add_exception_handler(NoTaskException, global_exception_handler)
    app.add_exception_handler(Exception, global_exception_handler)
    
    return app


def run_app():
    load_dotenv()
    host = os.getenv("UVICORN_HOST")
    port = int(os.getenv("UVICORN_PORT"))
    workers = int(os.getenv("UVICORN_WORKERS"))
    
    uvicorn.run(
        app="src.main:app",
        host=host,
        port=port,
        workers=workers,
    )
