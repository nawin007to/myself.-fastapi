"""Database engine, table initialization, and session dependency."""

import os
from collections.abc import Generator
from typing import Annotated,TypeAlias

from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

from . import model  # noqa: F401 - registers tables with SQLModel metadata


DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("Set the DATABASE_URL environment variable before starting the app")
engine = create_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True,
)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


SessionDep: TypeAlias =  Annotated[Session, Depends(get_session)]
