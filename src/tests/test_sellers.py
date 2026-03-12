import pytest
from fastapi import status
from sqlalchemy import select

from src.models.seller import Seller
from src.models.books import Book

API_V1_URL_PREFIX = "/api/v1/seller"


@pytest.mark.asyncio
async def test_create_seller(db_session, async_client):

    data = {
        "first_name": "Ivan",
        "last_name": "Ivanov",
        "e_mail": "ivan@test.com",
        "password": "123456",
    }

    response = await async_client.post(API_V1_URL_PREFIX, json=data)

    assert response.status_code == status.HTTP_201_CREATED

    result = response.json()

    assert result["first_name"] == "Ivan"
    assert result["last_name"] == "Ivanov"
    assert result["e_mail"] == "ivan@test.com"

    assert "password" not in result

    sellers = await db_session.execute(select(Seller))
    sellers = sellers.scalars().all()

    assert len(sellers) == 1


@pytest.mark.asyncio
async def test_get_sellers(db_session, async_client):

    seller = Seller(
        first_name="Ivan",
        last_name="Ivanov",
        e_mail="ivan@test.com",
        password="123456",
    )

    db_session.add(seller)
    await db_session.flush()

    response = await async_client.get(API_V1_URL_PREFIX)

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert len(data) == 1
    assert data[0]["first_name"] == "Ivan"

    assert "password" not in data[0]


@pytest.mark.asyncio
async def test_get_single_seller_with_books(db_session, async_client):

    seller = Seller(
        first_name="Ivan",
        last_name="Ivanov",
        e_mail="ivan@test.com",
        password="123456",
    )

    db_session.add(seller)
    await db_session.flush()

    book = Book(
        title="Clean Code",
        author="Robert Martin",
        year=2024,
        pages=300,
        seller_id=seller.id,
    )

    db_session.add(book)
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert data["id"] == seller.id
    assert data["first_name"] == "Ivan"

    assert "password" not in data

    assert len(data["books"]) == 1
    assert data["books"][0]["title"] == "Clean Code"


@pytest.mark.asyncio
async def test_update_seller(db_session, async_client):

    seller = Seller(
        first_name="Ivan",
        last_name="Ivanov",
        e_mail="ivan@test.com",
        password="123456",
    )

    db_session.add(seller)
    await db_session.flush()

    data = {
        "first_name": "Petr",
        "last_name": "Petrov",
        "e_mail": "petr@test.com",
    }

    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/{seller.id}",
        json=data,
    )

    assert response.status_code == status.HTTP_200_OK

    updated = await db_session.get(Seller, seller.id)

    assert updated.first_name == "Petr"
    assert updated.last_name == "Petrov"
    assert updated.e_mail == "petr@test.com"


@pytest.mark.asyncio
async def test_delete_seller(db_session, async_client):

    seller = Seller(
        first_name="Ivan",
        last_name="Ivanov",
        e_mail="ivan@test.com",
        password="123456",
    )

    db_session.add(seller)
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    result = await db_session.execute(select(Seller))
    sellers = result.scalars().all()

    assert len(sellers) == 0


@pytest.mark.asyncio
async def test_delete_seller_cascade_books(db_session, async_client):

    seller = Seller(
        first_name="Ivan",
        last_name="Ivanov",
        e_mail="ivan@test.com",
        password="123456",
    )

    db_session.add(seller)
    await db_session.flush()

    book = Book(
        title="Clean Code",
        author="Robert Martin",
        year=2024,
        pages=300,
        seller_id=seller.id,
    )

    db_session.add(book)
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    result = await db_session.execute(select(Book))
    books = result.scalars().all()

    assert len(books) == 0