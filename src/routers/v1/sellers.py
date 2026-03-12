from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.schemas.sellers import (
    IncomingSeller,
    ReturnedSeller,
    ReturnedSellerWithBooks,
    UpdateSeller,
)
from src.services.sellers import SellerService

router = APIRouter(prefix="/seller", tags=["seller"])

DBSession = Annotated[AsyncSession, Depends(get_async_session)]


@router.post("", response_model=ReturnedSeller, status_code=status.HTTP_201_CREATED)
async def create_seller(
    seller: IncomingSeller,
    session: DBSession,
):
    new_seller = await SellerService(session).add_seller(seller)
    return new_seller


@router.get("", response_model=list[ReturnedSeller])
async def get_all_sellers(session: DBSession):
    sellers = await SellerService(session).get_all_sellers()
    return sellers


@router.get("/{seller_id}", response_model=ReturnedSellerWithBooks)
async def get_single_seller(seller_id: int, session: DBSession):
    seller = await SellerService(session).get_single_seller(seller_id)

    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")

    return seller


@router.put("/{seller_id}", response_model=ReturnedSeller)
async def update_seller(
    seller_id: int,
    seller_data: UpdateSeller,
    session: DBSession,
):
    seller = await SellerService(session).update_seller(seller_id, seller_data)

    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")

    return seller


@router.delete("/{seller_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_seller(seller_id: int, session: DBSession):
    deleted = await SellerService(session).delete_seller(seller_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Seller not found")

    return Response(status_code=status.HTTP_204_NO_CONTENT)