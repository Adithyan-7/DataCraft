from sqlalchemy import create_engine

from app.core.config import Settings

engine = create_engine(
    Settings().database_url,
    pool_pre_ping=True,
    pool_timeout=3,
    connect_args={"connect_timeout": 3},
)
