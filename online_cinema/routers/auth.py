from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession

from crud import get_user_by_email, create_user
from database import get_db
from schemas import UserDetailResponseSchema, UserCreateSchema, TokenSchema, UserLoginSchema
from auth.security import (
    verify_password,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    hash_password
)


router = APIRouter()


@router.post("/register", response_model=UserDetailResponseSchema)
async def register(user: Annotated[UserCreateSchema, Body()], db: AsyncSession = Depends(get_db)):
    db_user = await get_user_by_email(db, user.email)   # noqa

    # make sure there is no user with given email
    if db_user is not None:

        # Looks like when we register user we give advice for a hacker that
        # this email is already registered.
        # While during login we hide information what is wrong (email/password).
        # Is there a way to solve that problem?..
        #
        # Possible solution: Start conversation with user using that email.
        # So, in any case we send letter to him independently he's registered or not.

        raise HTTPException(status_code=400, detail="User with this email already exists.")

    return await create_user(db, user)


@router.post("/login", response_model=TokenSchema)
async def login(login_data: Annotated[UserLoginSchema, Body()], db: AsyncSession = Depends(get_db)):
    db_user = await get_user_by_email(db, login_data.email) # noqa

    # check is email registered AND is password for that account correct
    if db_user is None or not verify_password(login_data.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.email},
        expires_delta=access_token_expires
    )

    return TokenSchema(access_token=access_token, token_type="bearer")


@router.post("/rest_password")
async def reset_password(email: str, new_password: str, db: AsyncSession = Depends(get_db)):
    # that's a temporary solution, for studying purpose only
    db_user = await get_user_by_email(db, email)

    if db_user is None:
        raise HTTPException(status_code=404, detail="User with this email does not exist.")

    db_user.hashed_password = hash_password(new_password)
    await db.commit()

    return {"detail": "Password updated successfully."}
