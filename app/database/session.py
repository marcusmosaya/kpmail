from sqlalchemy.ext.asyncio import AsyncSession
from app.database.base import Base, async_session_maker, engine
import app.database.models  # Ensure all model tables are registered with Base.metadata.
from contextlib import asynccontextmanager


@asynccontextmanager
async def get_db_session() -> AsyncSession:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    await engine.dispose()
