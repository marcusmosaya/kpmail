from fastapi import Request
from fastapi.responses import JSONResponse
from datetime import datetime
import structlog

logger = structlog.get_logger()


class AppException(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


class AuthenticationException(AppException):
    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(401, detail)


class AuthorizationException(AppException):
    def __init__(self, detail: str = "Not authorized"):
        super().__init__(403, detail)


class NotFoundException(AppException):
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(404, detail)


class ValidationException(AppException):
    def __init__(self, detail: str = "Validation error"):
        super().__init__(422, detail)


async def error_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except AppException as exc:
        logger.error("app_exception", path=request.url.path, status_code=exc.status_code, detail=exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.detail, "status_code": exc.status_code},
        )
    except Exception as exc:
        logger.error("unexpected_error", path=request.url.path, error=str(exc))
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error", "status_code": 500},
        )