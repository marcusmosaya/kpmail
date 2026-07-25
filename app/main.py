from fastapi import FastAPI
from app.config import settings
from app.core.middleware import build_middleware_stack
from app.api.router import router as api_router
from app.core.logging import configure_logging
from contextlib import asynccontextmanager
from app.database.session import init_db, close_db
from app.core.exceptions import error_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging(settings.log_level)
    await init_db()
    yield
    await close_db()


def create_app() -> FastAPI:
    app = FastAPI(
        title="KPMail API",
        description="Full-featured email server API",
        version="0.1.0",
        lifespan=lifespan,
    )
    app = build_middleware_stack(app)
    app.middleware("http")(error_middleware)
    app.include_router(api_router, prefix="/api")
    return app


app = create_app()
