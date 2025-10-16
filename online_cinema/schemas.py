from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    field_validator,
    ValidationInfo
)

from models import UserRoleEnum


# Films
class FilmBaseSchema(BaseModel):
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


class FilmCreateSchema(FilmBaseSchema):
    pass


class FilmUpdateSchema(FilmBaseSchema):
    pass


class FilmDetailResponseSchema(FilmBaseSchema):
    id: int

    model_config = ConfigDict(from_attributes=True)


class FilmListResponseSchema(BaseModel):
    items: list[FilmDetailResponseSchema]
    total_items: int | None
    total_pages: int | None
    next_page: HttpUrl | None
    prev_page: HttpUrl | None


# Users
class UserBaseSchema(BaseModel):
    email: EmailStr = Field(..., description="Unique email of the user.")


class UserLoginSchema(UserBaseSchema):
    password: str = Field(..., min_length=8, max_length=64, description="Password of the user should be >=8 and <=64.")

    @field_validator("email")
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class UserCreateSchema(UserLoginSchema):
    confirm_password: str = Field(..., min_length=8, max_length=64, description="Password of the user should be >=8 and <=64.")
    role: UserRoleEnum = UserRoleEnum.USER

    @field_validator("confirm_password")
    def password_match(cls, v: str, info: ValidationInfo):
        if v != info.data.get("password"):
            raise ValueError("Passwords do not match.")
        return v


class UserDetailResponseSchema(UserBaseSchema):
    id: int
    role: UserRoleEnum


    model_config = ConfigDict(from_attributes=True)


# Auth
class TokenSchema(BaseModel):
    access_token: str
    token_type: str
