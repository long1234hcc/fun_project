from __future__ import annotations

import os
from typing import Generator

from sqlmodel import SQLModel, Session, create_engine

# Read database URL from environment; supports Docker Compose env_file
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://admin:mysecretpassword@localhost:5432/confession_db",
)

# Create SQLModel engine for PostgreSQL
engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)


def init_db() -> None:
    """
    Initialize database tables. Import models inside the function
    to avoid circular imports at module load time.
    """
    from .models import State  # local import

    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """
    FastAPI dependency to provide a DB session.
    Usage: inject with Depends(get_session) in endpoint signatures.
    """
    with Session(engine) as session:
        yield session