from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator
from app.utils.validators import validate_isbn, validate_published_date


class BookBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    isbn: str = Field(min_length=10, max_length=20)
    published_date: date
    genre_id: int
    price: Decimal = Field(gt=0)
    copies_available: int = Field(ge=0)


    @field_validator("isbn")
    @classmethod
    def isbn_must_be_valid(cls, v: str):
        if not validate_isbn(v):
            raise ValueError("Invalid ISBN. Must match ISBN-10 or ISBN-13.")
        return v.replace("-", "").replace(" ", "")

    @field_validator("published_date")
    @classmethod
    def published_date_not_future(cls, v: date):
        if not validate_published_date(v):
            raise ValueError("published_date cannot be in the future.")
        return v


class BookCreate(BookBase):
    pass


class BookUpdate(BookBase):
    pass


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    published_date: date
    price: Decimal
    copies_available: int
    copies_sold: int
    genre_id: int

    total_revenue: Decimal

    model_config = {"from_attributes": True}