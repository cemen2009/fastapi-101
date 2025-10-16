from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from auth.security import decode_token
from crud import get_user_by_email
from database import get_db
from models import UserRoleEnum
from schemas import UserDetailResponseSchema


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


async def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: AsyncSession = Depends(get_db)
):
    payload = decode_token(token)

    if payload is None:
        print("DEBUG: None payload")
        raise HTTPException(status_code=401, detail="Invalid token.")

    email = payload.get("sub")
    if email is None:
        print("DEBUG: None email")
        raise HTTPException(status_code=401, detail="Invalid token.")

    db_user = await get_user_by_email(db, email)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found.")

    # use .model_validate() instead of .from_orm(), because .from_orm() is deprecated (from pydantic v1)
    return UserDetailResponseSchema.model_validate(db_user)


async def require_admin(current_user: UserDetailResponseSchema = Depends(get_current_user)):
    if current_user.role != UserRoleEnum.ADMIN:
        raise HTTPException(status_code=403, detail="Access forbidden: admins only.")

    return current_user
