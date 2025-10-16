from typing import Annotated

from fastapi import (
    APIRouter,
    Path,
    Depends,
    HTTPException,
    Body,
    Query,
    Request
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from auth.dependencies import require_admin
from crud import create_film, get_films, get_film, update_film, delete_film
from online_cinema.models import Film
from online_cinema.schemas import (
    FilmDetailResponseSchema,
    FilmCreateSchema,
    FilmUpdateSchema,
    FilmListResponseSchema
)
from online_cinema.database import get_db



router = APIRouter()

@router.get("/movies/{film_id}", response_model=FilmDetailResponseSchema)
async def read_film(
        film_id: Annotated[int, Path()],
        db: AsyncSession = Depends(get_db)
):
    film = await get_film(db, film_id)

    if film is None:
        raise HTTPException(status_code=404, detail="Film not found")

    return film


@router.get("/movies/", response_model=FilmListResponseSchema)
async def list_films(
        request: Request,
        db: AsyncSession = Depends(get_db),
        page: Annotated[int, Query(ge=1)] = 1,
        per_page: Annotated[int, Query(ge=1, le=20)] = 10
):
    offset = (page - 1) * per_page

    films = await get_films(db, limit=per_page, offset=offset)

    count_result = await db.execute(select(func.count()).select_from(Film))
    total_items = count_result.scalar()
    total_pages = max((total_items + per_page - 1) // per_page, 1)

    query_base = request.url.replace_query_params(per_page=per_page)
    next_page = str(query_base.replace_query_params(per_page=per_page, page=page + 1)) if page < total_pages else None
    prev_page = str(query_base.replace_query_params(per_page=per_page, page=page - 1)) if page > 1 else None

    return {
        "items": films,
        "total_items": total_items,
        "total_pages": total_pages,
        "next_page": next_page,
        "prev_page": prev_page,
    }


@router.post("/movies/", response_model=FilmDetailResponseSchema)
async def add_film(
        film: Annotated[FilmCreateSchema, Body()],
        db: AsyncSession = Depends(get_db)
):
    try:
        new_film = await create_film(db, film)
    except IntegrityError as e:
        raise HTTPException(status_code=400, detail="Film with the same title is already exist.")

    return new_film


@router.put("/movies/{film_id}", response_model=FilmDetailResponseSchema)
async def edit_film(
        film_id: Annotated[int, Path()],
        film: FilmUpdateSchema,
        db: AsyncSession = Depends(get_db)
):
    try:
        updated_film = await update_film(db, film_id, film)
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Film with the same title is already exist.")

    if updated_film is None:
        raise HTTPException(status_code=404, detail="Film not found")

    return updated_film


@router.delete("/movies/{film_id}", response_model=FilmDetailResponseSchema)
async def remove_film(
        film_id: Annotated[int, Path()],
        db: AsyncSession = Depends(get_db),
        current_user = Depends(require_admin)
):
    deleted_film = await delete_film(db, film_id)

    if deleted_film is None:
        raise HTTPException(status_code=404, detail="Film not found")

    return deleted_film
