from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# Fail fast instead of hanging when the database host is unreachable
# (e.g. the /health check). Only psycopg understands connect_timeout.
_connect_args = (
    {"connect_timeout": settings.db_connect_timeout}
    if settings.database_url.startswith("postgresql")
    else {}
)

engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args=_connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
