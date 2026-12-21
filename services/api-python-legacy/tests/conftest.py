import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, make_url
from sqlalchemy.orm import sessionmaker

API_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(API_DIR))

# Dedicated test database. Never fall back to DATABASE_URL: the tests run
# migrations, so a fallback would migrate whatever database the shell points at.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "").strip()

# The app imports read DATABASE_URL at import time; point them at the test
# database when one is configured.
if TEST_DATABASE_URL:
    os.environ["DATABASE_URL"] = TEST_DATABASE_URL


def _validated_test_database_url() -> str:
    if not TEST_DATABASE_URL:
        pytest.exit("TEST_DATABASE_URL is not set; refusing to run database tests", returncode=1)

    database = make_url(TEST_DATABASE_URL).database or ""
    if not database.endswith("_test"):
        pytest.exit(
            f"Refusing to run tests against database {database!r}: the database name must end with '_test'",
            returncode=1,
        )
    return TEST_DATABASE_URL


@pytest.fixture(scope="session")
def db_engine():
    url = _validated_test_database_url()

    # Ensure tables exist; running twice is a no-op.
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=str(API_DIR),
        env={**os.environ, "DATABASE_URL": url},
        check=True,
    )

    engine = create_engine(url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture(scope="session")
def session_factory(db_engine):
    return sessionmaker(bind=db_engine)


@pytest.fixture
def db(session_factory):
    session = session_factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
