from fastapi import FastAPI

from contextlib import asynccontextmanager

from .database import create_db_and_tables
from .anuo import router as auth_router
from .router import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="Myself FastAPI", version="0.1.0", lifespan=lifespan)
app.include_router(router)
app.include_router(auth_router)
