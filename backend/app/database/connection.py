from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from app.core.config import Settings

engine = create_async_engine(
    Settings().database_url,
    pool_pre_ping=True,
    pool_timeout=3,
    connect_args={"timeout": 3},
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session