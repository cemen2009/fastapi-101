from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./online_cinema.db"

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    echo=True,
    future=True,
    pool_size=5,        # max number of connections in pool
    max_overflow=10,    # extra connections beyond pool_size
    pool_timeout=30,    # seconds to wait for connections before error
    pool_recycle=1800   # recycle connections after N seconds
)
SessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False, future=True)    # noqa


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
