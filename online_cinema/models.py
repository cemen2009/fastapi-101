from enum import Enum

from sqlalchemy import String, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Enum as SQLAlchemyEnum


class UserRoleEnum(Enum):
    USER = "user"
    ADMIN = "admin"


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(512), unique=False, nullable=False)
    # created_at: Mapped[datetime] = mapped_column(default=datetime.now, index=False)
    # updated_at: Mapped[datetime] = mapped_column(default=datetime.now, index=False)
    # TODO: add role, according to RBAC; status (isActive/isVerified/isBanned)
    role: Mapped[UserRoleEnum] = mapped_column(SQLAlchemyEnum(UserRoleEnum), nullable=False, default=UserRoleEnum.USER)


class Film(Base):
    __tablename__ = "films"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String, nullable=False, index=True, unique=True)
    genre: Mapped[str] = mapped_column(String, nullable=False, index=True)
    price: Mapped[Numeric] = mapped_column(Numeric(10, 2), nullable=False)
