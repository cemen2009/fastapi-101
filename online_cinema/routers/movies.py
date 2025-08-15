from typing import Annotated

from fastapi import APIRouter, Path, Depends, HTTPException, Body
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from online_cinema.models import Film
from online_cinema.schemas import FilmRead, FilmCreate
from online_cinema.database import get_db


router = APIRouter()

@router.get("/movies/{film_id}", response_model=FilmRead)
async def get_film(
        film_id: Annotated[int, Path()],
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Film).where(Film.id == film_id))
    film = result.scalar_one_or_none()

    if not film:
        raise HTTPException(status_code=404, detail="Film not found")

    return film


@router.post("/movies/", response_model=FilmRead)
async def create_film(
        film: Annotated[FilmCreate, Body()],
        db: AsyncSession = Depends(get_db)
):
    new_film = Film(**film.model_dump())
    db.add(new_film)
    await db.commit()
    await db.refresh(new_film)

    return new_film
