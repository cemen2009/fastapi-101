from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models import Film, User
from schemas import (
    FilmCreateSchema,
    FilmUpdateSchema,
    UserCreateSchema
)
from auth.security import hash_password


# Movies
async def create_film(db: AsyncSession, film: FilmCreateSchema) -> Film:

    # I don't use .model_dump() due to loose separation of DTO/ORM,
    # passing schema directly into ORM construction creates coupling:
    # if schema changes (extra field, renamed field), ORM instantiation breaks.
    # new_film = Film(**film.model_dump())

    new_film = Film(
        title=film.title,
        genre=film.genre,
        price=film.price    # noqa
    )
    db.add(new_film)

    try:
        await db.commit()   # integrity error happens here
        await db.refresh(new_film)
    except IntegrityError:
        await db.rollback()
        raise

    return new_film


async def get_film(db: AsyncSession, film_id: int) -> Film | None:
    result = await db.execute(select(Film).where(Film.id == film_id))
    film = result.scalar_one_or_none()
    return film


async def get_films(db: AsyncSession, offset: int, limit: int) -> list[Film]:
    result = await db.execute(select(Film).offset(offset).limit(limit))
    films = result.scalars().all()

    return films


async def update_film(db: AsyncSession, film_id: int, film: FilmUpdateSchema) -> Film | None:
    db_film = await get_film(db, film_id)

    if db_film is None:
        return None

    db_film.title = film.title
    db_film.genre = film.genre
    db_film.price = film.price

    try:
        await db.commit()
        await db.refresh(db_film)
    except IntegrityError:
        await db.rollback()
        raise

    return db_film


async def delete_film(db: AsyncSession, film_id: int) -> Film | None:
    result = await db.execute(select(Film).where(Film.id == film_id))
    db_film = result.scalar_one_or_none()

    if db_film is None:
        return None

    await db.delete(db_film)
    await db.commit()

    return db_film


# Users
async def create_user(db: AsyncSession, user: UserCreateSchema) -> User:
    """
    Create a new user, collecting his email, password and role.

    :param db: connection to the database
    :param user: pydantic model of a new user
    :return: ORM object of the new user
    :raises IntegrityError: if user with given email already exists
    """
    hashed = hash_password(user.password)
    db_user = User(
        email=user.email,   # noqa
        hashed_password=hashed, # save hashed password into db
        role=user.role,
    )
    db.add(db_user)

    try:
        await db.commit()
        await db.refresh(db_user)
    except IntegrityError:
        await db.rollback()
        # TODO: map to domain-specific exception (e.g. DuplicateEmailError)
        raise

    return db_user


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    normalized_email = email.strip().lower()
    result = await db.execute(select(User).where(User.email == normalized_email))
    return result.scalar_one_or_none()
