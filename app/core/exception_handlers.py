from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import (
    BusinessRuleException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
    SDMSException,
    UnauthorizedException,
    ServiceUnavailableException,
    TooManyRequestsException,
)

STATUS_BY_EXCEPTION = {
    NotFoundException: 404,
    ConflictException: 409,
    ForbiddenException: 403,
    BusinessRuleException: 422,
    UnauthorizedException: 401,
    ServiceUnavailableException: 503,
    TooManyRequestsException: 429,
}


def error_body(status: int, message: str, details: list[dict] | None = None) -> dict:
    error: dict = {"code": status, "message": message}
    if details is not None:
        error["details"] = details
    return {"error": error}


def _validation_details(exc: RequestValidationError) -> list[dict]:
    details = []
    for err in exc.errors():
        loc = [str(part) for part in err["loc"]]
        champ = ".".join(loc[1:] if len(loc) > 1 else loc)   # drop the "body"/"query" prefix
        message = err["msg"].removeprefix("Value error, ")
        details.append({"champ": champ, "message": message})
    return details


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(SDMSException)
    async def handle_sdms_exception(request: Request, exc: SDMSException):
        status = next(
            (code for cls, code in STATUS_BY_EXCEPTION.items() if isinstance(exc, cls)),
            500,
        )
        headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None
        return JSONResponse(status_code=status, content=error_body(status, exc.message), headers=headers)

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(request: Request, exc: StarletteHTTPException):
        message = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content=error_body(exc.status_code, message),
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content=error_body(422, "Données de requête invalides", _validation_details(exc)),
        )
