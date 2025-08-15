from decimal import Decimal

from pydantic import BaseModel, field_validator, ConfigDict, EmailStr, Field


# Films
class FilmBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Title of the film.")
    genre: str = Field(..., min_length=1, max_length=255, description="Genre of the film.")
    price: Decimal = Field(..., gt=0, description="Price of the film must be greater than 0.")


    # Those simple validators are useless, because they can be implemented
    # using pydantic.Field.
    # Use @field_validator only for more complex or cross-field logic

    # @field_validator("price")
    # def price_must_be_positive(cls, value: float):
    #     if value <= 0:
    #         raise ValueError("Price must be greater than 0.")
    #
    #     return value
    #
    # @field_validator("title", "genre")
    # def title_cannot_be_empty(cls, value: str):
    #     if len(value.strip()) == 0:
    #         raise ValueError("Title cannot be an empty string.")
    #
    #     return value


class FilmCreate(FilmBase):
    pass


class FilmRead(FilmBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Users
class UserBase(BaseModel):
    email: EmailStr = Field(..., description="Unique email of the user.")


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=64, description="Password of the user should be >=8 and <=64.")


class UserRead(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
