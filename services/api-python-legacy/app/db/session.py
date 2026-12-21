from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

_DATABASE_URL = settings.database_url.get_secret_value()

# Fail fast instead of hanging when the database host is unreachable
# (e.g. the /health check). Only psycopg understands connect_timeout.
_connect_args = (
    {"connect_timeout": settings.db_connect_timeout}
    if _DATABASE_URL.startswith("postgresql")
    else {}
)

engine = create_engine(_DATABASE_URL, pool_pre_ping=True, connect_args=_connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
