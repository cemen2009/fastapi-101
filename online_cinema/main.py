from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends

from auth.dependencies import get_current_user
from routers import users, movies, auth
from database import engine
from models import Base
from schemas import UserDetailResponseSchema


@asynccontextmanager
async def lifespan(app: FastAPI):

    # startup code:

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # shutdown code:


app = FastAPI(lifespan=lifespan)


app.include_router(users.router)
app.include_router(movies.router)
app.include_router(auth.router)


@app.get("/me/", response_model=UserDetailResponseSchema)
async def read_me(current_user: UserDetailResponseSchema = Depends(get_current_user)):
    return current_user
