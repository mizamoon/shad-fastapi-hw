from pydantic import BaseModel

from src.schemas.books import ReturnedBook


class IncomingSeller(BaseModel):
    first_name: str
    last_name: str
    e_mail: str
    password: str


class UpdateSeller(BaseModel):
    first_name: str
    last_name: str
    e_mail: str


class ReturnedSeller(BaseModel):
    id: int
    first_name: str
    last_name: str
    e_mail: str


class ReturnedSellerWithBooks(ReturnedSeller):
    books: list[ReturnedBook]

class ReturnedAllSellers(BaseModel):
    sellers: list[ReturnedSeller]