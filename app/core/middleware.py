from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware
from app.config import settings
from fastapi import Request
import structlog

logger = structlog.get_logger()


class CORSMiddlewareCustom(CORSMiddleware):
    pass


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        logger.info(
            "request",
            method=request.method,
            path=request.url.path,
            client=request.client.host if request.client else "unknown",
        )
        response = await call_next(request)
        logger.info(
            "response",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
        )
        return response


def build_middleware_stack(app):
    app.add_middleware(
        CORSMiddlewareCustom,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(LoggingMiddleware)
    return app
