from fastapi import Request
from fastapi.responses import JSONResponse

from exceptions import *


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    if isinstance(exc, ValidationException):
        return JSONResponse(
            status_code=422,
            content={"detail": str(exc), "type": "http_error"}
        )

    if isinstance(exc, NoTaskException):
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc), "type": "http_error"}

        )

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "type": "internal_error"}
    )
