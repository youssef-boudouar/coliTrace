from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    BusinessRuleException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
    SDMSException,
    UnauthorizedException
)

STATUS_BY_EXCEPTION = {
    NotFoundException: 404,
    ConflictException: 409,
    ForbiddenException: 403,
    BusinessRuleException: 422,
    UnauthorizedException: 401,
}


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(SDMSException)
    async def handle_sdms_exception(request: Request, exc: SDMSException):
        status = next(
            (code for cls, code in STATUS_BY_EXCEPTION.items() if isinstance(exc, cls)),
            500,
        )
        return JSONResponse(status_code=status, content={"detail": exc.message})